#!/usr/bin/env python3
"""
evaluate.py — Evaluación honesta de super-resolución en Fuentecén (backlog B-01, B-02, B-03).

Protocolo (docs/00_VISION.md §4):
  * Verdad de referencia  = PNOA del año `--truth-year` (por defecto 2023), NUNCA usada como entrada.
  * Ancla de RefSR        = PNOA del año `--anchor-year` (por defecto 2020), fecha distinta a la verdad.
  * Entrada               = Sentinel-2 L2A del verano del año de la verdad (misma época de vuelo).
  * Color de entrada      = Sentinel-2 ajustado en media/desviación a la PNOA ANCLA (como se entrenó la
                            red, pero sin mirar la verdad). Variante `sisr_color_propio` sin ajuste.
  * Escena objetivo       = pasada S2 del verano de la verdad más parecida a ella a 10 m (aproxima la
                            fecha de vuelo, que el IGN solo publica por año). Igual para todos los métodos.
  * Métricas (tipo cPSNR del reto PROBA-V) = por método: mejor desplazamiento sub-píxel (≤ 8 px a 1,5 m)
                            + ajuste lineal de brillo (ganancia + offset) contra la verdad, sobre
                            luminancia. Mide detalle espacial, no color ni geolocalización. Se reporta
                            el desplazamiento encontrado y el PSNR RGB bruto sin ajustes.
  * Zonas                 = estable / con cambio, según la diferencia PNOA ancla vs PNOA verdad.
  * Resolución efectiva   = medida con Fourier Ring Correlation (FRC) contra la verdad (B-01).

Métodos comparados:
  nearest, bicubic                 líneas base sin IA
  sisr, sisr_publicado             red RRDB (sin / con el realce de nitidez usado en la web)
  sisr_color_propio                red RRDB con color S2 sin ajustar (sensibilidad al dominio de color)
  misr16                           DeepMISR con 16 pasadas del mismo verano
  pnoa_ancla                       "no hacer nada": enseñar la PNOA antigua tal cual
  refsr_honesta                    RefSR con ancla PNOA antigua (lo que se puede hacer de verdad)
  refsr_circular                   RefSR con la propia verdad como ancla (reproduce la métrica publicada)
  fusion_b18                       Fusión con puerta de cambio calibrada (fusion.py), si se pasa --fusion-params

Uso:
  .venv/bin/python scripts/copernicus/evaluate.py                       # 2023 vs ancla 2020
  .venv/bin/python scripts/copernicus/evaluate.py --truth-year 2020 --anchor-year 2017
  .venv/bin/python scripts/copernicus/evaluate.py --site la_horra --fusion-params data/st3lla_sr/eval/fusion_params_global.json

No modifica el master JSON ni la web. Escribe en data/st3lla_sr/eval/.
"""

import os
import sys
import json
import math
import time
import argparse
import subprocess
import warnings

warnings.filterwarnings("ignore")

import numpy as np
import torch
from PIL import Image
from scipy.ndimage import gaussian_filter, shift as sp_shift

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from train_st3lla_superres import (  # noqa: E402
    BASE_DIR, DATA_DIR, DEVICE, BBOX_FCN_CORE, TRAIN_BBOXES,
    search_s2_scenes, fetch_pnoa_rgb,
)
from fix_colors_and_center_madring import (  # noqa: E402
    fetch_clean_4band, natural_daylight_rgb, structural_refsr,
)
from st3lla_sequential_pipeline import (  # noqa: E402
    load_best_sisr_model, infer_sisr, ST3LLA_DeepMISR16_SRNet8x,
)
from fusion import DEFAULT_PARAMS, change_score, gated_fusion, change_features, learned_change_prob  # noqa: E402

EVAL_DIR = os.path.join(DATA_DIR, "eval")
CACHE_DIR = os.path.join(EVAL_DIR, "cache")
CHANGE_Z = 1.0  # umbral (desv. típicas) de la máscara de cambio de EVALUACIÓN (PNOA ancla vs verdad)
LR, HR = 128, 1024
PUBLISHED_SISR_BOOST = 0.20  # crisp_boost usado en la etapa `calibrate` (imagen publicada)


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


# ----------------------------------------------------------------------------- utilidades

def to_y(rgb):
    return 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]


def resize(arr, size, mode):
    """Resize float [0..1] HxW o HxWxC con PIL por canal (sin cuantizar a 8 bits)."""
    if arr.ndim == 2:
        return np.array(Image.fromarray(arr.astype(np.float32)).resize((size, size), mode), dtype=np.float32)
    return np.stack([resize(arr[..., c], size, mode) for c in range(arr.shape[-1])], axis=-1)


def shift_stack(arr, sy, sx):
    return np.stack([sp_shift(arr[..., c], shift=(sy, sx), order=3, mode="nearest") for c in range(arr.shape[-1])], axis=-1)


def subpixel_shift(ref, mov, max_shift):
    """Correlación cruzada (ventana de Hann) con refinamiento parabólico sobre índices circulares,
    válido también para desplazamientos < 0,5 px. Devuelve (dy, dx) a aplicar a `mov` para alinearlo con `ref`."""
    h0, w0 = ref.shape
    win = np.outer(np.hanning(h0), np.hanning(w0))
    f1 = np.fft.fft2((ref - ref.mean()) * win)
    f2 = np.fft.fft2((mov - mov.mean()) * win)
    corr = np.real(np.fft.ifft2(f1 * np.conj(f2)))
    h, w = corr.shape
    py, px = np.unravel_index(np.argmax(corr), corr.shape)

    def para(cm, c0, cp):
        den = cm - 2 * c0 + cp
        return 0.5 * (cm - cp) / den if abs(den) > 1e-12 else 0.0

    dy = py + para(corr[(py - 1) % h, px], corr[py, px], corr[(py + 1) % h, px])
    dx = px + para(corr[py, (px - 1) % w], corr[py, px], corr[py, (px + 1) % w])
    dy = dy - h if dy > h / 2 else dy
    dx = dx - w if dx > w / 2 else dx
    return float(np.clip(dy, -max_shift, max_shift)), float(np.clip(dx, -max_shift, max_shift))


def best_match_scene(cubes, ref_lr_y):
    """Escena cuya luminancia a 10 m correlaciona más con la referencia (aproxima la fecha de vuelo)."""
    scores = [np.corrcoef(to_y(np.clip(c[..., :3] * 3, 0, 1)).ravel(), ref_lr_y.ravel())[0, 1] for _, c in cubes]
    i = int(np.argmax(scores))
    return i, [round(float(x), 3) for x in scores]


def pixel_size_m(bbox, n):
    lon0, lat0, lon1, lat1 = bbox
    latc = math.radians((lat0 + lat1) / 2)
    w = (lon1 - lon0) * 111_320.0 * math.cos(latc)
    h = (lat1 - lat0) * 110_574.0
    return (w / n + h / n) / 2.0


def git_hash():
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=BASE_DIR,
                              capture_output=True, text=True).stdout.strip()
    except Exception:
        return "desconocido"


def fit_linear(y_out, y_ref):
    """Ajuste ganancia+offset por mínimos cuadrados (normalización radiométrica de evaluación)."""
    a, b = np.polyfit(y_out.ravel(), y_ref.ravel(), 1)
    return np.clip(a * y_out + b, 0.0, 1.0), float(a), float(b)


def ssim_map(g1, g2, sigma=1.5):
    mu1, mu2 = gaussian_filter(g1, sigma), gaussian_filter(g2, sigma)
    s11 = gaussian_filter(g1 * g1, sigma) - mu1 ** 2
    s22 = gaussian_filter(g2 * g2, sigma) - mu2 ** 2
    s12 = gaussian_filter(g1 * g2, sigma) - mu1 * mu2
    c1, c2 = 0.01 ** 2, 0.03 ** 2
    return ((2 * mu1 * mu2 + c1) * (2 * s12 + c2)) / ((mu1 ** 2 + mu2 ** 2 + c1) * (s11 + s22 + c2))


def psnr(a, b, mask=None):
    d = (a - b) ** 2
    mse = float(d[mask].mean()) if mask is not None else float(d.mean())
    return round(10.0 * math.log10(1.0 / max(mse, 1e-10)), 2)


def frc_curve(a, b, n_rings=None):
    """Fourier Ring Correlation entre dos imágenes 2D (con ventana de Hann). Devuelve (f [ciclos/px], frc)."""
    h, w = a.shape
    win = np.outer(np.hanning(h), np.hanning(w))
    fa = np.fft.fftshift(np.fft.fft2((a - a.mean()) * win))
    fb = np.fft.fftshift(np.fft.fft2((b - b.mean()) * win))
    yy, xx = np.indices((h, w))
    r = np.hypot(yy - h / 2, xx - w / 2)
    n_rings = n_rings or h // 2
    ring = np.minimum((r / (h / 2) * n_rings).astype(int), n_rings)
    num = np.bincount(ring.ravel(), (fa * np.conj(fb)).real.ravel(), minlength=n_rings + 1)
    da = np.bincount(ring.ravel(), (np.abs(fa) ** 2).ravel(), minlength=n_rings + 1)
    db = np.bincount(ring.ravel(), (np.abs(fb) ** 2).ravel(), minlength=n_rings + 1)
    frc = num / np.sqrt(da * db + 1e-12)
    f = (np.arange(n_rings + 1) + 0.5) / n_rings * 0.5
    return f[1:n_rings], frc[1:n_rings]


def frc_resolution(f, frc, px_m, thr):
    """Primera frecuencia donde la FRC (suavizada) cae por debajo de `thr` → resolución efectiva.
    Se expresa como GSD equivalente = px_m / (2·f): una imagen limpia de N m/px da ≈ N m."""
    sm = np.convolve(np.pad(frc, 2, mode="edge"), np.ones(5) / 5, mode="valid")
    if sm[0] < thr:
        return None  # no alcanza el umbral ni a escala gruesa
    below = np.where(sm < thr)[0]
    f_cut = f[below[0]] if len(below) else f[-1]
    return round(px_m / (2.0 * f_cut), 2)


# ----------------------------------------------------------------------------- Sentinel-2

def clean_summer_scenes(bbox, year, k, max_cloud=8.0):
    scenes = search_s2_scenes(bbox, f"{year}-06-01T00:00:00Z/{year}-09-30T23:59:59Z", max_cloud=max_cloud, limit=60)
    # una escena por fecha (evita duplicados de procesado)
    seen, uniq = set(), []
    for s in scenes:
        d = s["properties"]["datetime"][:10]
        if d not in seen:
            seen.add(d)
            uniq.append(s)
    return uniq[: k + 6]  # margen para descartar nubes locales


def fetch_valid_cubes(scenes, bbox, k):
    """Descarga cubos 4 bandas y descarta los que tienen nubes/sombra locales (azul anómalo)."""
    cubes = []
    for s in scenes:
        try:
            c = fetch_clean_4band(s, bbox, out_shape=(LR, LR))
        except Exception as e:
            log(f"   ⚠️ {s['id']}: error de descarga ({e}); se omite")
            continue
        cubes.append((s, c))
        if len(cubes) >= k + 4:
            break
    blues = np.array([np.percentile(c[..., 2], 95) for _, c in cubes])
    med = np.median(blues)
    valid = [(s, c) for (s, c), b in zip(cubes, blues) if b < med * 1.6]
    dropped = [s["id"] for (s, _), b in zip(cubes, blues) if b >= med * 1.6]
    if dropped:
        log(f"   🌥️ Descartadas por nubes locales: {dropped}")
    return valid[:k]


# ----------------------------------------------------------------------------- sitios

SITES = {"fuentecen": ("Fuentecén (núcleo)", BBOX_FCN_CORE)}
SITES.update({name.lower(): (name.replace("_", " "), bb) for name, bb in TRAIN_BBOXES})


def _bbox(lat, lon, dlat=0.007, dlon=0.0092):
    return [round(lon - dlon, 5), round(lat - dlat, 5), round(lon + dlon, 5), round(lat + dlat, 5)]


# B-24: obras reales con PNOA antes y después (caso 2). Elegidas por cambio PNOA 2017→2023 y revisión visual.
OBRAS = {
    "obra_berrocales": ("Los Berrocales (urbanización, Madrid)", _bbox(40.385, -3.555)),
    "obra_valdebebas_n": ("Valdebebas norte (edificación, Madrid)", _bbox(40.492, -3.615)),
    "obra_ahijones": ("Los Ahijones (movimiento de tierras, Madrid)", _bbox(40.400, -3.575)),
    "obra_valdecarros": ("Valdecarros (urbanización, Madrid)", _bbox(40.355, -3.610)),
    "obra_a11_olivares": ("A-11 Olivares de Duero (carretera nueva)", _bbox(41.635, -4.430)),
}
SITES.update(OBRAS)


# ----------------------------------------------------------------------------- preparación (con caché)

def prepare(site, truth_year, anchor_year, misr_orbits=16, refresh=False):
    """Descarga (o lee de caché) verdad, ancla y Sentinel-2, y deja todo registrado y en color.
    Caché: data/st3lla_sr/eval/cache/<site>_<verdad>_<ancla>.npz (ignorado por git)."""
    name, bbox = SITES[site]
    os.makedirs(CACHE_DIR, exist_ok=True)
    cpath = os.path.join(CACHE_DIR, f"{site}_{truth_year}_{anchor_year}.npz")
    if os.path.exists(cpath) and not refresh:
        z = np.load(cpath, allow_pickle=False)
        meta = json.loads(str(z["meta"]))
        truth, anchor_hr, tgt_cubes, c_anc = z["truth"], z["anchor_hr"], z["tgt_cubes"], z["c_anc"]
    else:
        log(f"⬇️  Descargando {name}: PNOA{truth_year} (verdad), PNOA{anchor_year} (ancla) y Sentinel-2…")
        truth = fetch_pnoa_rgb(bbox, size=HR, historic_layer=f"PNOA{truth_year}")
        anchor_hr = fetch_pnoa_rgb(bbox, size=HR, historic_layer=f"PNOA{anchor_year}")
        for lab, im in (("verdad", truth), ("ancla", anchor_hr)):
            if im.std() < 0.02:
                raise SystemExit(f"PNOA {lab} vacía en {name} ({truth_year}/{anchor_year})")
        tgt = fetch_valid_cubes(clean_summer_scenes(bbox, truth_year, misr_orbits), bbox, misr_orbits)
        anc = fetch_valid_cubes(clean_summer_scenes(bbox, anchor_year, 3), bbox, 3)
        if not tgt or not anc:
            raise SystemExit(f"Sin escenas Sentinel-2 válidas en {name}")
        truth_lr_y = resize(to_y(truth), LR, Image.BICUBIC)
        anchor_lr_y = to_y(np.clip(resize(anchor_hr, LR, Image.BICUBIC), 0, 1))
        i_t, sc_t = best_match_scene(tgt, truth_lr_y)
        tgt.insert(0, tgt.pop(i_t))
        i_a, _ = best_match_scene(anc, anchor_lr_y)   # elegido con la PNOA ANCLA, no con la verdad
        tgt_cubes = np.stack([c for _, c in tgt]).astype(np.float32)
        c_anc = anc[i_a][1].astype(np.float32)
        meta = {
            "site": site, "nombre": name, "bbox": bbox, "truth_year": truth_year, "anchor_year": anchor_year,
            "s2_objetivo": tgt[0][0]["id"], "s2_ancla": anc[i_a][0]["id"],
            "pila_misr": [s["id"] for s, _ in tgt], "correlacion_escenas_vs_verdad": sc_t,
        }
        np.savez_compressed(cpath, truth=truth.astype(np.float32), anchor_hr=anchor_hr.astype(np.float32),
                            tgt_cubes=tgt_cubes, c_anc=c_anc, meta=json.dumps(meta))

    truth_lr_y = resize(to_y(truth), LR, Image.BICUBIC)
    anchor_lr = np.clip(resize(anchor_hr, LR, Image.BICUBIC), 0, 1)
    anchor_lr_y = to_y(anchor_lr)

    # Registro de entrada (solo geometría): S2 objetivo→verdad, S2 ancla→PNOA ancla
    c_tgt = tgt_cubes[0]
    sy, sx = subpixel_shift(truth_lr_y, to_y(np.clip(c_tgt[..., :3] * 3, 0, 1)), max_shift=2.0)
    c_tgt = shift_stack(c_tgt, sy, sx)
    ay, ax = subpixel_shift(anchor_lr_y, to_y(np.clip(c_anc[..., :3] * 3, 0, 1)), max_shift=2.0)
    c_anc = shift_stack(c_anc, ay, ax)
    meta["registro_px_10m"] = {"dy": round(sy, 3), "dx": round(sx, 3)}
    shifts = {"objetivo": (sy, sx), "ancla": (ay, ax)}

    # Color: S2 ajustado a la PNOA ANCLA (nunca a la verdad)
    tc_tgt = natural_daylight_rgb(c_tgt, ref_rgb_128=anchor_lr)

    # Máscara de cambio de EVALUACIÓN (PNOA ancla vs PNOA verdad). Nunca la usa ningún método.
    za, zt = gaussian_filter(anchor_lr_y, 1.0), gaussian_filter(truth_lr_y, 1.0)
    za, zt = (za - za.mean()) / (za.std() + 1e-6), (zt - zt.mean()) / (zt.std() + 1e-6)
    change_lr = np.abs(za - zt) > CHANGE_Z
    change = resize(change_lr.astype(np.float32), HR, Image.NEAREST) > 0.5

    return {
        "meta": meta, "bbox": bbox, "px_m": pixel_size_m(bbox, HR),
        "truth": truth, "y_truth": to_y(truth), "anchor_hr": anchor_hr, "anchor_lr": anchor_lr,
        "tgt_cubes": tgt_cubes, "c_tgt": c_tgt, "c_anc": c_anc, "tc_tgt": tc_tgt,
        "tc_own": natural_daylight_rgb(c_tgt, ref_rgb_128=None),
        "tc_anc": natural_daylight_rgb(c_anc, ref_rgb_128=anchor_lr),
        "change": change,
        "shifts": shifts,  # registro aplicado a S2 objetivo y ancla (para leer otras bandas igual de alineadas)
        "change_lr": change_lr,  # SOLO para evaluación y para entrenar el detector en sitios de calibración
    }


# ----------------------------------------------------------------------------- métodos

_MODELS = {}


def _sisr_model():
    if "sisr" not in _MODELS:
        _MODELS["sisr"] = load_best_sisr_model()
    return _MODELS["sisr"]


def _misr(prep, k=16):
    w_path = os.path.join(DATA_DIR, "st3lla_deep_misr16.pth")
    if not os.path.exists(w_path):
        return None, 0
    if "misr" not in _MODELS:
        net = ST3LLA_DeepMISR16_SRNet8x(in_ch=4, nf=64, nb=6).to(DEVICE)
        net.load_state_dict(torch.load(w_path, map_location=DEVICE))
        net.eval()
        _MODELS["misr"] = net
    tc_tgt, seq = prep["tc_tgt"], []
    for i, c in enumerate(prep["tgt_cubes"][:k]):
        if i == 0:
            c, tc_k = prep["c_tgt"], tc_tgt
        else:
            ky, kx = subpixel_shift(to_y(tc_tgt), to_y(np.clip(c[..., :3] * 3, 0, 1)), max_shift=2.0)
            c = shift_stack(c, ky, kx)
            tc_k = natural_daylight_rgb(c, ref_rgb_128=tc_tgt)
        nir = c[..., 3]
        nir_n = np.clip((nir - np.percentile(nir, 2)) / (np.percentile(nir, 98) - np.percentile(nir, 2) + 1e-5), 0, 1)
        seq.append(np.concatenate([tc_k, nir_n[..., None]], axis=-1).astype(np.float32))
    used = len(seq)
    while len(seq) < 16:
        seq.append(seq[0])
    with torch.no_grad():
        t = torch.from_numpy(np.stack(seq[:16]).transpose(0, 3, 1, 2)).unsqueeze(0).to(DEVICE)
        out = _MODELS["misr"](t).squeeze(0).cpu().numpy().transpose(1, 2, 0)
    return np.clip(out, 0, 1), used


def registered_stack(prep, k=8):
    """Pila S2 del verano nuevo registrada sobre la escena objetivo (rasgos de variabilidad temporal)."""
    ref = to_y(np.clip(prep["c_tgt"][..., :3] * 3, 0, 1))
    out = [prep["c_tgt"]]
    for c in prep["tgt_cubes"][1:k]:
        dy, dx = subpixel_shift(ref, to_y(np.clip(c[..., :3] * 3, 0, 1)), max_shift=2.0)
        out.append(shift_stack(c, dy, dx))
    return out


def features_for(prep):
    """Rasgos de cambio B-21 (solo Sentinel-2 + PNOA ancla). Se cachean en el propio `prep`."""
    if "_features" not in prep:
        prep["_features"] = change_features(prep["tc_tgt"], prep["anchor_lr"], prep["anchor_hr"],
                                            prep["c_tgt"], prep["c_anc"], registered_stack(prep))
    return prep["_features"]


_GATE_MODELS = {}


def _gate_model(path):
    if path not in _GATE_MODELS:
        full = path if os.path.isabs(path) else os.path.join(BASE_DIR, path)
        with open(full, encoding="utf-8") as fh:
            _GATE_MODELS[path] = json.load(fh)
    return _GATE_MODELS[path]


def fusion_outputs(prep, params):
    """Salidas de la fusión B-18/B-21 con unos parámetros dados (sin verdad).
    params["puerta"] = "umbral" (B-18, por defecto) o "prob" (B-21: peso = 1 − P(cambio) de un modelo JSON)."""
    p = dict(DEFAULT_PARAMS, **(params or {}))
    base = np.clip(resize(prep["tc_tgt"], HR, Image.BICUBIC), 0, 1)
    if p.get("puerta") == "prob":
        prob = learned_change_prob(features_for(prep), _gate_model(p["modelo"]))
        return gated_fusion(prep["anchor_hr"], base, None, p, w_lr=1.0 - prob)
    score = change_score(prep["tc_tgt"], prep["anchor_lr"], prep["c_tgt"], prep["c_anc"], w_pnoa=p["w_pnoa"])
    return gated_fusion(prep["anchor_hr"], base, score, p)


def run_methods(prep, fusion_params=None, include_heavy=True, extra_fusions=None):
    tc_tgt, nir = prep["tc_tgt"], prep["c_tgt"][..., 3]
    outs, info = {}, {}
    outs["nearest"] = resize(tc_tgt, HR, Image.NEAREST)
    outs["bicubic"] = np.clip(resize(tc_tgt, HR, Image.BICUBIC), 0, 1)
    if include_heavy:
        model, info["modelo_sisr"] = _sisr_model()
        outs["sisr"] = infer_sisr(model, tc_tgt, nir, crisp_boost=0.0)
        outs["sisr_publicado"] = infer_sisr(model, tc_tgt, nir, crisp_boost=PUBLISHED_SISR_BOOST)
        outs["sisr_color_propio"] = infer_sisr(model, prep["tc_own"], nir, crisp_boost=0.0)
        m, info["orbitas_misr_reales"] = _misr(prep)
        if m is not None:
            outs["misr16"] = m
    outs["pnoa_ancla"] = prep["anchor_hr"]
    if include_heavy:
        outs["refsr_honesta"], _ = structural_refsr(tc_tgt, prep["tc_anc"], prep["anchor_hr"], outs["sisr_publicado"], allow_seasonal_recolor=True)
        outs["refsr_circular"], _ = structural_refsr(tc_tgt, tc_tgt, prep["truth"], outs["sisr_publicado"], allow_seasonal_recolor=True)
    if fusion_params is not None:
        outs["fusion_b18"], w = fusion_outputs(prep, fusion_params)
        info["fusion_estable_pct"] = round(float(w.mean() * 100), 1)
        info["_w_fusion"] = w
    for name, (params, _label) in (extra_fusions or {}).items():
        outs[name], w = fusion_outputs(prep, params)
        info[f"{name}_estable_pct"] = round(float(w.mean() * 100), 1)
        info[f"_w_{name}"] = w
    return outs, info


# ----------------------------------------------------------------------------- métricas

def score_image(img, prep, with_frc=True):
    y_truth, change = prep["y_truth"], prep["change"]
    stable = ~change
    my, mx = subpixel_shift(y_truth, to_y(img), max_shift=8.0)
    img_al = np.clip(shift_stack(img, my, mx), 0, 1)
    y_fit, a, b = fit_linear(to_y(img_al), y_truth)
    sm = ssim_map(y_fit, y_truth)
    r = {
        "psnr_rgb_sin_ajuste": psnr(np.clip(img, 0, 1), prep["truth"]),
        "psnr_y": psnr(y_fit, y_truth),
        "ssim_y": round(float(sm.mean()), 4),
        "psnr_y_estable": psnr(y_fit, y_truth, stable),
        "ssim_y_estable": round(float(sm[stable].mean()), 4),
        "psnr_y_cambio": psnr(y_fit, y_truth, change) if change.any() else None,
        "ssim_y_cambio": round(float(sm[change].mean()), 4) if change.any() else None,
        "ajuste_lineal": {"ganancia": round(a, 3), "offset": round(b, 3)},
        "desplazamiento_px": {"dy": round(my, 2), "dx": round(mx, 2)},
    }
    curve = None
    if with_frc:
        f, frc = frc_curve(y_fit, y_truth)
        r["res_efectiva_m_frc050"] = frc_resolution(f, frc, prep["px_m"], 0.5)
        r["res_efectiva_m_frc0143"] = frc_resolution(f, frc, prep["px_m"], 1 / 7)
        curve = (f, frc)
    return r, curve


def evaluate(site, truth_year, anchor_year, fusion_params=None, fusion_label=None, save=True, refresh=False, extra_fusions=None):
    t0 = time.time()
    prep = prepare(site, truth_year, anchor_year, refresh=refresh)
    meta = prep["meta"]
    log(f"🔬 {meta['nombre']} · verdad PNOA{truth_year} · ancla PNOA{anchor_year} · {prep['px_m']:.2f} m/px · "
        f"cambio real {prep['change'].mean() * 100:.1f} %")
    outs, info = run_methods(prep, fusion_params, extra_fusions=extra_fusions)
    w_fusion = info.pop("_w_fusion", None)
    w_extra = {k[3:]: info.pop(k) for k in [k for k in info if k.startswith("_w_")]}

    results, curves, f_axis = [], {}, None
    for name, img in outs.items():
        r, curve = score_image(img, prep)
        r = {"metodo": name, **r}
        results.append(r)
        if curve:
            f_axis = curve[0]
            curves[name] = [round(float(v), 4) for v in curve[1]]
    base = next(r for r in results if r["metodo"] == "bicubic")
    for r in results:
        r["delta_psnr_y_vs_bicubica"] = round(r["psnr_y"] - base["psnr_y"], 2)
        r["delta_ssim_y_vs_bicubica"] = round(r["ssim_y"] - base["ssim_y"], 4)

    report = {
        "generado": time.strftime("%Y-%m-%d %H:%M:%S"),
        "codigo_git": git_hash(),
        "protocolo": "docs/00_VISION.md §4",
        "zona": {"sitio": site, "nombre": meta["nombre"], "bbox": prep["bbox"], "px_m": round(prep["px_m"], 3), "tamano_px": HR},
        "verdad": f"PNOA{truth_year} (IGN WMS pnoa-historico)",
        "ancla": f"PNOA{anchor_year}",
        "sentinel2": {k: meta[k] for k in ("s2_objetivo", "s2_ancla", "pila_misr", "correlacion_escenas_vs_verdad", "registro_px_10m")},
        **info,
        "fusion_b18_parametros": fusion_params,
        "fusion_b18_calibracion": fusion_label,
        "fusiones_extra": {k: {"parametros": v[0], "calibracion": v[1]} for k, v in (extra_fusions or {}).items()},
        "zona_cambio_pct": round(float(prep["change"].mean() * 100), 1),
        "notas": [
            "Métricas tipo cPSNR (PROBA-V): por método, mejor desplazamiento sub-píxel (≤8 px) + ajuste lineal de brillo, sobre luminancia.",
            "La entrada S2 se ajusta en color a la PNOA ancla (no a la verdad).",
            "La escena S2 objetivo se elige como la más parecida a la verdad a 10 m (el IGN solo publica el año de vuelo); igual para todos los métodos.",
            "Resolución efectiva = GSD equivalente por FRC (0.5 y 1/7), limitada por el muestreo de la verdad (px_m).",
            "refsr_circular usa la propia verdad como ancla: NO es válido, solo cuantifica la circularidad de la métrica publicada.",
            "fusion_b18: parámetros calibrados en OTRO par de años o sitio (ver fusion_b18_calibracion); nunca con esta verdad.",
            "En sitios distintos de Fuentecén, la red SISR/MISR vio esa zona en entrenamiento (no es hold-out para ellas; sí para la fusión).",
        ],
        "resultados": results,
        "frc": {"f_ciclos_px": [round(float(v), 4) for v in f_axis] if f_axis is not None else [], "curvas": curves},
    }

    if save:
        out_dir = os.path.join(EVAL_DIR, f"{site}_{truth_year}_vs_ancla{anchor_year}")
        os.makedirs(out_dir, exist_ok=True)
        for name, img in outs.items():
            Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out_dir, f"{name}.jpg"), quality=92)
        Image.fromarray((prep["truth"] * 255).astype(np.uint8)).save(os.path.join(out_dir, "verdad.jpg"), quality=92)
        Image.fromarray((prep["change"] * 255).astype(np.uint8)).save(os.path.join(out_dir, "mascara_cambio.png"))
        if w_fusion is not None:
            Image.fromarray(((1 - w_fusion) * 255).astype(np.uint8)).save(os.path.join(out_dir, "fusion_b18_puerta_cambio.png"))
        for k, w in w_extra.items():
            Image.fromarray(((1 - w) * 255).astype(np.uint8)).save(os.path.join(out_dir, f"{k}_puerta_cambio.png"))
        with open(os.path.join(out_dir, "resultados.json"), "w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=2, ensure_ascii=False)
        lines = [
            f"# Evaluación honesta · {meta['nombre']} · verdad PNOA{truth_year} · ancla PNOA{anchor_year}",
            "",
            f"Generado {report['generado']} · código `{report['codigo_git']}` · {prep['px_m']:.2f} m/px · "
            f"S2 objetivo `{meta['s2_objetivo']}` · cambio {anchor_year}→{truth_year}: {report['zona_cambio_pct']} %"
            + (f" · fusión calibrada en: {fusion_label}" if fusion_label else ""),
            "",
            "| Método | PSNR-Y | ΔPSNR vs bicúbica | SSIM-Y | PSNR-Y estable | PSNR-Y cambio | Res. efectiva FRC 0.5 (m) | FRC 1/7 (m) | Despl. (px) |",
            "|---|---|---|---|---|---|---|---|---|",
        ]
        for r in results:
            lines.append(f"| `{r['metodo']}` | {r['psnr_y']} | {r['delta_psnr_y_vs_bicubica']:+.2f} | {r['ssim_y']} | "
                         f"{r['psnr_y_estable']} | {r['psnr_y_cambio']} | {r['res_efectiva_m_frc050']} | {r['res_efectiva_m_frc0143']} | "
                         f"{r['desplazamiento_px']['dy']:+.1f},{r['desplazamiento_px']['dx']:+.1f} |")
        lines += ["", "**Notas**", ""] + [f"- {n}" for n in report["notas"]]
        with open(os.path.join(out_dir, "informe.md"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
        print("\n".join(lines[4:]).split("\n\n**Notas**")[0])
        log(f"✅ {time.time() - t0:.0f}s → {os.path.relpath(out_dir, BASE_DIR)}/")
    return report


def main():
    ap = argparse.ArgumentParser(description="Evaluación honesta de SR / fusión (B-02, B-03, B-18)")
    ap.add_argument("--site", default="fuentecen", choices=sorted(SITES))
    ap.add_argument("--truth-year", type=int, default=2023)
    ap.add_argument("--anchor-year", type=int, default=2020)
    ap.add_argument("--fusion-params", help="JSON con parámetros calibrados de la fusión B-18 (calibrate_fusion.py)")
    ap.add_argument("--fusion", action="append", default=[],
                    help="fusión adicional nombre=ruta.json (repetible), p. ej. fusion_b21=data/st3lla_sr/eval/fusion_params_b21.json")
    ap.add_argument("--refresh", action="store_true", help="ignorar la caché y volver a descargar")
    args = ap.parse_args()
    fp, label = None, None
    if args.fusion_params:
        with open(args.fusion_params, encoding="utf-8") as fh:
            d = json.load(fh)
        fp, label = d["parametros"], d.get("calibrado_en")
    extra = {}
    for item in args.fusion:
        name, path = item.split("=", 1)
        with open(path, encoding="utf-8") as fh:
            d = json.load(fh)
        extra[name] = (d["parametros"], d.get("calibrado_en"))
    evaluate(args.site, args.truth_year, args.anchor_year, fp, label, refresh=args.refresh, extra_fusions=extra)


if __name__ == "__main__":
    main()
