#!/usr/bin/env python3
"""
calibrate_fusion.py — Calibra los parámetros de la fusión B-18 (fusion.py) en unos casos y los guarda
para evaluarlos en OTROS (validación cruzada: nunca se mide con la misma verdad con la que se calibra).

Busca en rejilla sobre: modo (hp/composite), peso de señales de cambio, umbral, rampa y α.
La rejilla incluye "sin puerta" (umbral 99): si la puerta no aporta, la calibración lo elegirá.
Objetivo: media del PSNR-Y tipo cPSNR (evaluate.score_image) sobre los casos de calibración.
Regla de selección (fijada ANTES de ver los casos de prueba, 2026-12-06): entre las combinaciones a menos de
TOL_PSNR dB de la mejor, se elige la de mayor SSIM-Y (la cima de PSNR es plana; el SSIM desempata a favor de
conservar estructura real).

Uso:
  .venv/bin/python scripts/copernicus/calibrate_fusion.py --cases fuentecen:2020:2017 --out data/st3lla_sr/eval/fusion_params_cal_2020.json
  .venv/bin/python scripts/copernicus/calibrate_fusion.py --cases fuentecen:2023:2020,fuentecen:2020:2017 --out data/st3lla_sr/eval/fusion_params_global.json
"""

import os
import sys
import json
import time
import argparse
import itertools

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import numpy as np  # noqa: E402

TOL_PSNR = 0.05
from evaluate import prepare, fusion_outputs, score_image, log, git_hash  # noqa: E402

GRID = {
    "modo": ["hp", "composite"],
    "w_pnoa": [0.0, 0.5, 1.0],
    "umbral": [0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 99.0],
    "rampa": [0.3, 0.8],
    "alfa": [0.5, 0.75, 1.0],
    "sigma_puerta": [0.8],
}


def grid():
    keys = list(GRID)
    for vals in itertools.product(*(GRID[k] for k in keys)):
        p = dict(zip(keys, vals))
        if p["modo"] == "composite" and p["alfa"] != 1.0:
            continue  # α no interviene en composite
        if p["umbral"] >= 99 and (p["rampa"] != GRID["rampa"][0] or p["w_pnoa"] != GRID["w_pnoa"][0]):
            continue  # sin puerta: rampa y pesos irrelevantes
        yield p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", required=True, help="lista sitio:verdad:ancla separada por comas")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    cases = [tuple(c.split(":")) for c in args.cases.split(",")]
    preps = [prepare(s, int(t), int(a)) for s, t, a in cases]
    combos = list(grid())
    log(f"🎛️  Calibrando B-18 en {len(cases)} caso(s) · {len(combos)} combinaciones")
    t0 = time.time()
    rows = []
    for i, p in enumerate(combos):
        scores = [score_image(fusion_outputs(prep, p)[0], prep, with_frc=False)[0] for prep in preps]
        rows.append({
            "parametros": p,
            "psnr_y": round(float(np.mean([s["psnr_y"] for s in scores])), 3),
            "ssim_y": round(float(np.mean([s["ssim_y"] for s in scores])), 4),
            "psnr_y_estable": round(float(np.mean([s["psnr_y_estable"] for s in scores])), 3),
            "psnr_y_cambio": round(float(np.mean([s["psnr_y_cambio"] for s in scores])), 3),
        })
        if (i + 1) % 25 == 0:
            log(f"   {i + 1}/{len(combos)} · mejor hasta ahora {max(r['psnr_y'] for r in rows)} dB")
    rows.sort(key=lambda r: (-r["psnr_y"], -r["ssim_y"]))
    near = [r for r in rows if r["psnr_y"] >= rows[0]["psnr_y"] - TOL_PSNR]
    best = max(near, key=lambda r: r["ssim_y"])
    out = {
        "generado": time.strftime("%Y-%m-%d %H:%M:%S"),
        "codigo_git": git_hash(),
        "calibrado_en": ", ".join(f"{s} {t}/ancla {a}" for s, t, a in cases),
        "objetivo": "media PSNR-Y (cPSNR) sobre los casos de calibración",
        "regla_seleccion": f"mayor SSIM-Y entre combinaciones a ≤{TOL_PSNR} dB del mejor PSNR-Y",
        "parametros": best["parametros"],
        "metricas_calibracion": {k: v for k, v in best.items() if k != "parametros"},
        "top10": rows[:10],
        "sin_puerta_mejor": next(r for r in rows if r["parametros"]["umbral"] >= 99),
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
    log(f"✅ {time.time() - t0:.0f}s · mejor: {best['parametros']} → PSNR-Y {best['psnr_y']} · SSIM {best['ssim_y']}")
    log(f"   mejor sin puerta: {out['sin_puerta_mejor']['parametros']['modo']} → {out['sin_puerta_mejor']['psnr_y']}")


if __name__ == "__main__":
    main()
