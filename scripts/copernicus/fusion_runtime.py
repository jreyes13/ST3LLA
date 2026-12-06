#!/usr/bin/env python3
"""
fusion_runtime.py — B-22: la fusión validada (PNOA ancla + Sentinel-2 con puerta de cambio aprendida) para
CUALQUIER captura nueva, sin verdad. La usan el pipeline (stage2, custom) y puede usarse a mano.

Qué hace con una escena Sentinel-2 nueva:
  1. Elige como ancla la PNOA más reciente anterior a la captura (la que de verdad existía entonces).
     Si no hay ninguna desde 2015 (Sentinel-2 no existía antes), usa la más antigua posterior y lo marca.
  2. Descarga Sentinel-2 del verano del año del ancla (mismo sensor, para la puerta) y lo registra sobre la PNOA.
  3. Registra la escena nueva sobre la PNOA ancla, la colorea en el dominio de la PNOA ancla (nunca con datos futuros).
  4. P(cambio) por píxel de 10 m con el modelo logístico de producción (data/st3lla_sr/models/change_gate_prod.json).
  5. Imagen = (1 − P)·PNOA ancla + P·Sentinel-2 bicúbica. Devuelve también la puerta para mostrarla.

Lo que sale NO es una foto nueva a 25 cm: es la PNOA antigua donde Sentinel-2 dice que nada cambió, y Sentinel-2
(≈10 m) donde sí. Métricas medidas: docs/ESTADO.md (B-21, B-23).
"""

import os
import sys
import json

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

from train_st3lla_superres import BASE_DIR, search_s2_scenes, fetch_pnoa_rgb, log  # noqa: E402
from fix_colors_and_center_madring import fetch_clean_4band, natural_daylight_rgb  # noqa: E402
from fusion import change_features, learned_change_prob, gated_fusion, HR, LR  # noqa: E402

PROD_MODEL = os.path.join(BASE_DIR, "data", "st3lla_sr", "models", "change_gate_prod.json")
FALLBACK_MODEL = os.path.join(BASE_DIR, "data", "st3lla_sr", "eval", "change_gate_full_todo.json")
S2_FIRST_YEAR = 2015
_PNOA_CACHE = {}


# ----------------------------------------------------------------------------- utilidades (como en evaluate.py, sin torch)

def _to_y(rgb):
    return 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]


def _resize(arr, size, mode):
    if arr.ndim == 2:
        return np.array(Image.fromarray(arr.astype(np.float32)).resize((size, size), mode), dtype=np.float32)
    return np.stack([_resize(arr[..., c], size, mode) for c in range(arr.shape[-1])], axis=-1)


def _subpixel_shift(ref, mov, max_shift=2.0):
    """(dy, dx) que lleva `mov` sobre `ref`: correlación cruzada con ventana de Hann + parábola (igual que evaluate.py)."""
    h, w = ref.shape
    win = np.outer(np.hanning(h), np.hanning(w))
    corr = np.real(np.fft.ifft2(np.fft.fft2((ref - ref.mean()) * win) * np.conj(np.fft.fft2((mov - mov.mean()) * win))))
    py, px = np.unravel_index(np.argmax(corr), corr.shape)

    def para(cm, c0, cp):
        den = cm - 2 * c0 + cp
        return 0.5 * (cm - cp) / den if abs(den) > 1e-12 else 0.0

    dy = py + para(corr[(py - 1) % h, px], corr[py, px], corr[(py + 1) % h, px])
    dx = px + para(corr[py, (px - 1) % w], corr[py, px], corr[py, (px + 1) % w])
    dy, dx = (dy - h if dy > h / 2 else dy), (dx - w if dx > w / 2 else dx)
    return float(np.clip(dy, -max_shift, max_shift)), float(np.clip(dx, -max_shift, max_shift))


def _shift(arr, dy, dx):
    from scipy.ndimage import shift as sp_shift
    return np.stack([sp_shift(arr[..., c], (dy, dx), order=3, mode="nearest") for c in range(arr.shape[-1])], axis=-1)


def load_gate_model(path=None):
    path = path or (PROD_MODEL if os.path.exists(PROD_MODEL) else FALLBACK_MODEL)
    with open(path, encoding="utf-8") as fh:
        m = json.load(fh)
    m["_path"] = os.path.relpath(path, BASE_DIR)
    return m


# ----------------------------------------------------------------------------- PNOA ancla

def pnoa_layer(bbox, year, size=HR):
    """PNOA histórica de un año (None si no cubre la zona). Con caché en memoria."""
    key = (tuple(bbox), year, size)
    if key not in _PNOA_CACHE:
        try:
            im = fetch_pnoa_rgb(bbox, size=size, historic_layer=f"PNOA{year}")
            _PNOA_CACHE[key] = im if im.std() > 0.02 and (im.mean(axis=-1) < 0.98).mean() > 0.9 else None
        except Exception:
            _PNOA_CACHE[key] = None
    return _PNOA_CACHE[key]


def choose_anchor(bbox, capture_year, first=2004, last=2025):
    """Año PNOA ancla: el más reciente ≤ año de la captura y ≥ 2015; si no, el más antiguo ≥ 2015 (posterior)."""
    for y in range(min(capture_year, last), S2_FIRST_YEAR - 1, -1):
        if pnoa_layer(bbox, y, size=64) is not None:
            return y, False
    for y in range(max(capture_year + 1, S2_FIRST_YEAR), last + 1):
        if pnoa_layer(bbox, y, size=64) is not None:
            return y, True
    return None, False


def _summer_cube(bbox, year, ref_lr_y, epsg, k=4):
    """Escena Sentinel-2 del verano `year` más parecida a la referencia (la PNOA ancla), ya registrada."""
    scs = search_s2_scenes(bbox, f"{year}-06-01T00:00:00Z/{year}-09-30T23:59:59Z", max_cloud=8.0, limit=20)
    best, best_c = None, -2.0
    seen = set()
    for s in scs:
        d = s["properties"]["datetime"][:10]
        if d in seen:
            continue
        seen.add(d)
        try:
            c = fetch_clean_4band(s, bbox, out_shape=(LR, LR), default_epsg=epsg)
        except Exception:
            continue
        cc = float(np.corrcoef(_to_y(np.clip(c[..., :3] * 3, 0, 1)).ravel(), ref_lr_y.ravel())[0, 1])
        if cc > best_c:
            best, best_c = (s, c), cc
        if len(seen) >= k:
            break
    return best


# ----------------------------------------------------------------------------- fusión de una captura

def fuse_capture(bbox, scene, capture_date, model=None, epsg="EPSG:32630", s2_new=None, stack_scenes=None):
    """
    bbox          [lon_min, lat_min, lon_max, lat_max]
    scene         escena STAC de Sentinel-2 (la captura nueva)
    capture_date  "AAAA-MM-DD" de la captura. Ancla = PNOA de un año ≤ el de la captura; si la captura es anterior a
                  septiembre, ≤ año − 1 (los vuelos PNOA son de junio-agosto: así nunca se usa una foto posterior).
    s2_new        cubo 128×128×4 ya descargado de `scene` (opcional)
    stack_scenes  otras escenas del mismo periodo (solo si el modelo usa rasgos temporales)
    Devuelve dict con: imagen (1024×1024×3), puerta (P(cambio) 128×128), cambio_pct, pnoa_ancla_año, ancla_posterior,
    s2_ancla_id, modelo; o None si no hay PNOA ancla utilizable (la imagen se queda solo con Sentinel-2).
    """
    model = model or load_gate_model()
    y, m = int(capture_date[:4]), int(capture_date[5:7])
    anchor_year, posterior = choose_anchor(bbox, y if m >= 9 else y - 1)
    if anchor_year is None:
        log(f"   ⚠️ Sin PNOA ≥ {S2_FIRST_YEAR} en la zona: no hay fusión posible")
        return None
    anchor_hr = pnoa_layer(bbox, anchor_year)
    anchor_lr = np.clip(_resize(anchor_hr, LR, Image.BICUBIC), 0, 1)
    anchor_lr_y = _to_y(anchor_lr)

    anc = _summer_cube(bbox, anchor_year, anchor_lr_y, epsg)
    if anc is None:
        log(f"   ⚠️ Sin Sentinel-2 limpio en verano {anchor_year}: no hay fusión posible")
        return None
    s_anc, c_anc = anc
    c_new = s2_new if s2_new is not None else fetch_clean_4band(scene, bbox, out_shape=(LR, LR), default_epsg=epsg)

    # Registro geométrico de ambas escenas sobre la PNOA ancla (lo único disponible sin verdad)
    dy, dx = _subpixel_shift(anchor_lr_y, _to_y(np.clip(c_new[..., :3] * 3, 0, 1)))
    c_new = _shift(c_new, dy, dx)
    ay, ax = _subpixel_shift(anchor_lr_y, _to_y(np.clip(c_anc[..., :3] * 3, 0, 1)))
    c_anc = _shift(c_anc, ay, ax)
    tc_new = natural_daylight_rgb(c_new, ref_rgb_128=anchor_lr)

    stack = None
    uses_temporal = model.get("indices") is None or any(n.startswith("temp_std") for n in model.get("rasgos", []))
    if uses_temporal and stack_scenes:
        stack = [c_new]
        ref = _to_y(np.clip(c_new[..., :3] * 3, 0, 1))
        for s in stack_scenes[:7]:
            if s["id"] == scene["id"]:
                continue
            try:
                c = fetch_clean_4band(s, bbox, out_shape=(LR, LR), default_epsg=epsg)
            except Exception:
                continue
            ky, kx = _subpixel_shift(ref, _to_y(np.clip(c[..., :3] * 3, 0, 1)))
            stack.append(_shift(c, ky, kx))

    feats = change_features(tc_new, anchor_lr, anchor_hr, c_new, c_anc, stack)
    prob = learned_change_prob(feats, model)
    base = np.clip(_resize(tc_new, HR, Image.BICUBIC), 0, 1)
    img, _ = gated_fusion(anchor_hr, base, None, {"modo": "composite", "sigma_puerta": 0.8}, w_lr=1.0 - prob)
    return {
        "imagen": img, "puerta": prob, "cambio_pct": round(float((prob > 0.5).mean() * 100), 1),
        "pnoa_ancla_año": anchor_year, "ancla_posterior": posterior, "s2_ancla_id": s_anc["id"],
        "modelo": model.get("_path"), "temporal": stack is not None and len(stack) > 1,
    }


def gate_overlay(img, prob, alpha=0.55):
    """Imagen fusionada con la puerta encima en magenta: magenta = Sentinel-2 (cambio), sin teñir = PNOA ancla."""
    p = np.clip(_resize(prob.astype(np.float32), img.shape[0], Image.BILINEAR), 0, 1)[..., None]
    magenta = np.array([0.93, 0.28, 0.60], dtype=np.float32)
    return np.clip(img * (1 - alpha * p) + magenta * alpha * p, 0, 1)
