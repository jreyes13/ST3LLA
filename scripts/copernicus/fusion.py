#!/usr/bin/env python3
"""
fusion.py — Fusión PNOA + Sentinel-2 con puerta de cambio calibrada (backlog B-18).

Idea (docs/00_VISION.md): el detalle sub-métrico solo puede venir de una ortofoto real anterior (PNOA ancla),
y solo es válido donde el terreno no ha cambiado. Sentinel-2 de la fecha nueva sabe CÓMO ESTÁ el terreno
hoy, pero a ~10 m. Por tanto:

    salida = BAJA_FRECUENCIA(fecha nueva)  +  α · w_estable · ALTA_FRECUENCIA(PNOA ancla)        (modo "hp")
    salida = w_estable · PNOA ancla  +  (1 − w_estable) · Sentinel-2 bicúbica                    (modo "composite")

donde w_estable ∈ [0, 1] es una puerta calculada SOLO con datos disponibles sin la verdad:
    · Sentinel-2 nuevo vs PNOA ancla reducida a 10 m (¿la foto antigua sigue representando el lugar?)
    · Sentinel-2 nuevo vs Sentinel-2 del año del ancla, con NIR (mismo sensor, sensible a vegetación)

Todas las funciones son puras (numpy) para poder usarlas en el pipeline y en evaluate.py.
"""

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

LR, HR = 128, 1024

# Parámetros por defecto (se sobrescriben con los calibrados en data/st3lla_sr/eval/fusion_params_*.json)
DEFAULT_PARAMS = {
    "modo": "hp",          # "hp" (baja frecuencia S2 + detalle PNOA) o "composite"
    "w_pnoa": 0.5,         # peso de la señal S2-nuevo vs PNOA-ancla en la puntuación de cambio
    "umbral": 1.0,         # puntuación (en desviaciones típicas) a partir de la que empieza el cambio
    "rampa": 0.8,          # anchura de la transición estable → cambio
    "alfa": 1.0,           # ganancia del detalle PNOA transferido
    "sigma_puerta": 0.8,   # suavizado espacial de la puerta (píxeles de 10 m)
}


def _resize(arr, size, mode):
    if arr.ndim == 2:
        return np.array(Image.fromarray(arr.astype(np.float32)).resize((size, size), mode), dtype=np.float32)
    return np.stack([_resize(arr[..., c], size, mode) for c in range(arr.shape[-1])], axis=-1)


def _zscore(a):
    return (a - a.mean()) / (a.std() + 1e-6)


def lowpass_hr(img_hr):
    """Componente que Sentinel-2 puede ver: reducir a 10 m (área) y volver a subir (bicúbica)."""
    return _resize(_resize(img_hr, LR, Image.BOX), HR, Image.BICUBIC)


def change_score(tc_new_lr, anchor_rgb_lr, s2_new_4b=None, s2_anchor_4b=None, w_pnoa=0.5, smooth=0.7):
    """
    Puntuación de cambio por píxel de 10 m (≈ desviaciones típicas), sin usar la verdad.
      tc_new_lr      Sentinel-2 nuevo en color (128×128×3), ajustado al dominio de la PNOA ancla
      anchor_rgb_lr  PNOA ancla reducida a 128×128×3
      s2_new_4b / s2_anchor_4b  reflectancias [R, G, B, NIR] de Sentinel-2 en la fecha nueva y en el año del ancla
    """
    # (a) ¿Sigue la foto antigua describiendo el lugar? (RGB, dominio PNOA)
    a = np.sqrt(np.mean([(_zscore(gaussian_filter(tc_new_lr[..., c], smooth))
                          - _zscore(gaussian_filter(anchor_rgb_lr[..., c], smooth))) ** 2 for c in range(3)], axis=0))
    if s2_new_4b is None or s2_anchor_4b is None or w_pnoa >= 1.0:
        return a
    # (b) Mismo sensor, 4 bandas con NIR (cambios de cubierta vegetal / suelo)
    b = np.sqrt(np.mean([(_zscore(gaussian_filter(s2_new_4b[..., c], smooth))
                          - _zscore(gaussian_filter(s2_anchor_4b[..., c], smooth))) ** 2 for c in range(4)], axis=0))
    return w_pnoa * a + (1.0 - w_pnoa) * b


def stable_weight(score_lr, umbral, rampa, sigma_puerta):
    """Puerta suave: 1 = estable (usar PNOA), 0 = cambio (usar Sentinel-2). Devuelve 1024×1024."""
    w = 1.0 - np.clip((score_lr - umbral) / max(rampa, 1e-3), 0.0, 1.0)
    if sigma_puerta > 0:
        w = gaussian_filter(w, sigma_puerta)
    return np.clip(_resize(w, HR, Image.BILINEAR), 0.0, 1.0)


def gated_fusion(anchor_hr, base_hr, score_lr, params=None, w_lr=None):
    """
    anchor_hr  PNOA ancla 1024×1024×3 [0..1]
    base_hr    Sentinel-2 nuevo subido a 1024 (bicúbica o SISR), mismo dominio de color que la PNOA
    score_lr   change_score(...) 128×128
    Devuelve (imagen 1024×1024×3, w_estable 1024×1024)
    """
    p = dict(DEFAULT_PARAMS, **(params or {}))
    if w_lr is not None:  # peso de estabilidad ya calculado (p. ej. 1 − probabilidad de cambio, B-21)
        w_s = gaussian_filter(w_lr, p["sigma_puerta"]) if p["sigma_puerta"] > 0 else w_lr
        w = np.clip(_resize(w_s.astype(np.float32), HR, Image.BILINEAR), 0.0, 1.0)[..., None]
    else:
        w = stable_weight(score_lr, p["umbral"], p["rampa"], p["sigma_puerta"])[..., None]
    if p["modo"] == "composite":
        out = w * anchor_hr + (1.0 - w) * base_hr
    else:
        detail = anchor_hr - lowpass_hr(anchor_hr)
        out = lowpass_hr(base_hr) + p["alfa"] * w * detail
    return np.clip(out, 0.0, 1.0), w[..., 0]


# ============================================================================ B-21: puerta aprendida

FEATURE_NAMES = [
    "dz_R", "dz_G", "dz_B", "dz_NIR", "dz_s2_rms",          # S2 nuevo vs S2 año ancla (mismo sensor)
    "dp_R", "dp_G", "dp_B", "dp_pnoa_rms",                  # S2 nuevo (color PNOA) vs PNOA ancla reducida
    "dlum_signed",                                          # luminancia S2 nuevo − PNOA ancla (z)
    "ndvi_new", "ndvi_anc", "dndvi_abs",
    "pnoa_textura",                                         # desviación de la PNOA ancla dentro de cada píxel de 10 m
    "s2_textura",                                           # desviación local 3×3 del S2 nuevo
    "temp_std_lum", "temp_std_ndvi",                        # variabilidad a lo largo del verano nuevo (pila S2)
    "dz_s2_rms_s2", "dp_pnoa_rms_s2",                       # versiones suavizadas (σ=2) de las dos señales principales
]


def _ndvi(c):
    return (c[..., 3] - c[..., 0]) / (c[..., 3] + c[..., 0] + 1e-6)


def change_features(tc_new_lr, anchor_rgb_lr, anchor_hr, s2_new_4b, s2_anchor_4b, s2_new_stack=None, smooth=0.7):
    """Rasgos por píxel de 10 m (128×128×F) para predecir cambio, usando SOLO Sentinel-2 y la PNOA ancla."""
    g = lambda a: gaussian_filter(a, smooth)  # noqa: E731
    dz = [np.abs(_zscore(g(s2_new_4b[..., c])) - _zscore(g(s2_anchor_4b[..., c]))) for c in range(4)]
    dz_rms = np.sqrt(np.mean(np.square(dz), axis=0))
    dp = [np.abs(_zscore(g(tc_new_lr[..., c])) - _zscore(g(anchor_rgb_lr[..., c]))) for c in range(3)]
    dp_rms = np.sqrt(np.mean(np.square(dp), axis=0))
    lum_new = 0.299 * tc_new_lr[..., 0] + 0.587 * tc_new_lr[..., 1] + 0.114 * tc_new_lr[..., 2]
    lum_anc = 0.299 * anchor_rgb_lr[..., 0] + 0.587 * anchor_rgb_lr[..., 1] + 0.114 * anchor_rgb_lr[..., 2]
    dlum = _zscore(g(lum_new)) - _zscore(g(lum_anc))
    nd_new, nd_anc = g(_ndvi(s2_new_4b)), g(_ndvi(s2_anchor_4b))
    y_hr = 0.299 * anchor_hr[..., 0] + 0.587 * anchor_hr[..., 1] + 0.114 * anchor_hr[..., 2]
    k = anchor_hr.shape[0] // LR
    pnoa_tex = y_hr[: k * LR, : k * LR].reshape(LR, k, LR, k).std(axis=(1, 3))
    m = gaussian_filter(lum_new, 1.0)
    s2_tex = np.sqrt(np.clip(gaussian_filter(lum_new ** 2, 1.0) - m ** 2, 0, None))
    if s2_new_stack is not None and len(s2_new_stack) > 1:
        lums = np.stack([_zscore(0.299 * c[..., 0] + 0.587 * c[..., 1] + 0.114 * c[..., 2]) for c in s2_new_stack])
        ndvis = np.stack([_ndvi(c) for c in s2_new_stack])
        t_lum, t_nd = g(lums.std(axis=0)), g(ndvis.std(axis=0))
    else:
        t_lum = t_nd = np.zeros_like(dz_rms)
    feats = dz + [dz_rms] + dp + [dp_rms, dlum, nd_new, nd_anc, np.abs(nd_new - nd_anc), pnoa_tex, s2_tex,
                                  t_lum, t_nd, gaussian_filter(dz_rms, 2.0), gaussian_filter(dp_rms, 2.0)]
    return np.stack(feats, axis=-1).astype(np.float32)


def learned_change_prob(features, model):
    """Probabilidad de cambio con una regresión logística guardada en JSON (transparente y portable)."""
    F = features.reshape(-1, features.shape[-1])
    if model.get("indices") is not None:
        F = F[:, model["indices"]]
    X = (F - np.array(model["media"])) / np.array(model["desv"])
    z = X @ np.array(model["coef"]) + model["intercepto"]
    return (1.0 / (1.0 + np.exp(-z))).reshape(features.shape[:2]).astype(np.float32)


# ============================================================================ B-24: rasgos SWIR para obras

SWIR_FEATURE_NAMES = [
    "dz_swir1", "dz_swir2",                       # cambio relativo (z) en SWIR 1,6 y 2,2 µm
    "dabs_swir1", "dabs_swir2", "dabs_lum",       # cambio ABSOLUTO de reflectancia (el z-score esconde claro→claro)
    "bsi_new", "bsi_anc", "dbsi_abs",             # índice de suelo desnudo (BSI)
    "ndbi_new", "ndbi_anc", "dndbi_abs",          # índice de construido (NDBI)
    "dabs_rms6", "dabs_rms6_s2",                  # cambio absoluto en las 6 bandas (y suavizado σ=2)
]


def _bsi(c6):
    r, b, n, s1 = c6[..., 0], c6[..., 2], c6[..., 3], c6[..., 4]
    return ((s1 + r) - (n + b)) / ((s1 + r) + (n + b) + 1e-6)


def _ndbi(c6):
    return (c6[..., 4] - c6[..., 3]) / (c6[..., 4] + c6[..., 3] + 1e-6)


def swir_features(s2_new_6b, s2_anchor_6b, smooth=0.7):
    """Rasgos por píxel de 10 m (128×128×13) con [R, G, B, NIR, SWIR1, SWIR2] de la fecha nueva y del año del ancla.
    Pensados para obras: suelo claro → firme/hormigón claro cambia poco en z-score visible pero sí en SWIR y en BSI/NDBI."""
    g = lambda a: gaussian_filter(a, smooth)  # noqa: E731
    n6, a6 = s2_new_6b, s2_anchor_6b
    dz = [np.abs(_zscore(g(n6[..., c])) - _zscore(g(a6[..., c]))) for c in (4, 5)]
    dabs = [np.abs(g(n6[..., c]) - g(a6[..., c])) for c in range(6)]
    lum = lambda c: 0.299 * c[..., 0] + 0.587 * c[..., 1] + 0.114 * c[..., 2]  # noqa: E731
    dlum = np.abs(g(lum(n6)) - g(lum(a6)))
    bn, ba, nn, na = g(_bsi(n6)), g(_bsi(a6)), g(_ndbi(n6)), g(_ndbi(a6))
    rms6 = np.sqrt(np.mean(np.square(dabs), axis=0))
    feats = dz + [dabs[4], dabs[5], dlum, bn, ba, np.abs(bn - ba), nn, na, np.abs(nn - na), rms6, gaussian_filter(rms6, 2.0)]
    return np.stack(feats, axis=-1).astype(np.float32)
