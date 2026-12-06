#!/usr/bin/env python3
"""
summarize_eval.py — Agrega todos los data/st3lla_sr/eval/*/resultados.json en data/st3lla_sr/eval/RESUMEN.md.

Separa los casos de PRUEBA (sitios/pares no usados para calibrar la fusión B-18) de los de CALIBRACIÓN.
"""

import os
import sys
import glob
import json
import time

import numpy as np
from PIL import Image

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
EVAL_DIR = os.path.join(os.path.dirname(os.path.dirname(SCRIPT_DIR)), "data", "st3lla_sr", "eval")
METHODS = ["bicubic", "sisr_publicado", "misr16", "pnoa_ancla", "refsr_honesta", "fusion_b18", "fusion_b21", "fusion_b23",
           "refsr_circular"]
LABEL = {
    "bicubic": "Bicúbica", "sisr_publicado": "SISR publicado", "misr16": "MISR 16", "pnoa_ancla": "PNOA ancla",
    "refsr_honesta": "RefSR honesta", "fusion_b18": "Fusión B-18", "fusion_b21": "Fusión B-21", "fusion_b23": "**Fusión B-23 (LOSO)**", "refsr_circular": "RefSR circular ⚠️",
}


def mean(xs):
    xs = [x for x in xs if x is not None]
    return round(sum(xs) / len(xs), 3) if xs else None


def main():
    reports = []
    for p in sorted(glob.glob(os.path.join(EVAL_DIR, "*", "resultados.json"))):
        with open(p, encoding="utf-8") as fh:
            r = json.load(fh)
        if not any(x["metodo"] == "fusion_b18" for x in r["resultados"]):
            continue
        cal = r.get("fusion_b18_calibracion") or ""
        site = r["zona"]["sitio"]
        pair = f"{r['verdad'][4:8]}/{r['ancla'][4:8]}"
        # Prueba = sitio no usado para calibrar B-18/B-21 (Fuentecén). B-23 es leave-one-site-out: siempre fuera de muestra.
        r["_test"] = site not in cal
        r["_case"] = f"{r['zona']['nombre']} {pair}"
        r["_m"] = {x["metodo"]: x for x in r["resultados"]}
        d = os.path.dirname(p)
        mp = os.path.join(d, "mascara_cambio.png")
        r["_gates"] = {}
        for tag in ("b18", "b21", "b23"):
            gp = os.path.join(d, f"fusion_{tag}_puerta_cambio.png")
            if os.path.exists(gp) and os.path.exists(mp):
                g = np.array(Image.open(gp).convert("L")) > 127
                m = np.array(Image.open(mp).convert("L")) > 127
                tp = float((g & m).sum())
                r["_gates"][tag] = (tp / max(g.sum(), 1), tp / max(m.sum(), 1))
        reports.append(r)
    if not reports:
        sys.exit("No hay evaluaciones con fusion_b18")

    lines = [f"# Resumen de evaluaciones honestas · {time.strftime('%Y-%m-%d %H:%M')}", "",
             "Generado por `scripts/copernicus/summarize_eval.py`. Métricas tipo cPSNR sobre luminancia a ~1,5 m/px "
             "contra una PNOA independiente (ver `docs/00_VISION.md §4`).", ""]
    for title, subset in (("Casos de PRUEBA (no usados para calibrar)", [r for r in reports if r["_test"]]),
                          ("Casos de CALIBRACIÓN (dentro de muestra, optimistas)", [r for r in reports if not r["_test"]])):
        if not subset:
            continue
        lines += [f"## {title} · {len(subset)} casos", "",
                  "| Caso | cambio % | " + " | ".join(LABEL[m] for m in METHODS if any(m in x["_m"] for x in subset)) + " |",
                  "|---|---|" + "---|" * len([m for m in METHODS if any(m in x["_m"] for x in subset)])]
        for r in subset:
            cells = [f"{r['_m'][m]['psnr_y']} / {r['_m'][m]['ssim_y']:.3f}" if m in r["_m"] else "—" for m in METHODS]
            cells = [c for c, m in zip(cells, METHODS) if any(m in x["_m"] for x in subset)]
            lines.append(f"| {r['_case']} | {r['zona_cambio_pct']} | " + " | ".join(cells) + " |")
        lines += ["", "**Medias (PSNR-Y / SSIM-Y · PSNR zona estable · PSNR zona con cambio):**", ""]
        for m in METHODS:
            ms = [r["_m"][m] for r in subset if m in r["_m"]]
            if ms:
                lines.append(f"- {LABEL[m]}: {mean([x['psnr_y'] for x in ms])} / {mean([x['ssim_y'] for x in ms])} · "
                             f"estable {mean([x['psnr_y_estable'] for x in ms])} · cambio {mean([x['psnr_y_cambio'] for x in ms])}")
        f, p, rs = "fusion_b18", "pnoa_ancla", "refsr_honesta"
        wins_p = sum(r["_m"][f]["psnr_y"] > r["_m"][p]["psnr_y"] for r in subset)
        wins_ps = sum(r["_m"][f]["ssim_y"] > r["_m"][p]["ssim_y"] for r in subset)
        wins_r = sum(r["_m"][f]["psnr_y"] > r["_m"][rs]["psnr_y"] for r in subset)
        for tag in ("b18", "b21", "b23"):
            gs = [r["_gates"][tag] for r in subset if tag in r.get("_gates", {})]
            if gs:
                lines.append(f"- Puerta {tag.upper()} frente al cambio real PNOA→PNOA: precisión {mean([g[0] for g in gs]):.2f}, "
                             f"exhaustividad {mean([g[1] for g in gs]):.2f} (umbral 0,5)")
        if all("fusion_b21" in r["_m"] for r in subset):
            b21p = sum(r["_m"]["fusion_b21"]["psnr_y"] > r["_m"][p]["psnr_y"] for r in subset)
            b21s = sum(r["_m"]["fusion_b21"]["ssim_y"] > r["_m"][p]["ssim_y"] for r in subset)
            b21b = sum(r["_m"]["fusion_b21"]["psnr_y"] > r["_m"][f]["psnr_y"] for r in subset)
            b21c = sum(r["_m"]["fusion_b21"]["psnr_y"] < r["_m"][p]["psnr_y"] for r in subset)
            lines.append(f"- **B-21** gana a PNOA ancla en PSNR en **{b21p}/{len(subset)}** (pierde en {b21c}), en SSIM en "
                         f"**{b21s}/{len(subset)}**; gana a B-18 en PSNR en **{b21b}/{len(subset)}**.")
        if all("fusion_b23" in r["_m"] for r in subset):
            w = sum(r["_m"]["fusion_b23"]["psnr_y"] > r["_m"][p]["psnr_y"] for r in subset)
            w21 = sum(r["_m"]["fusion_b23"]["psnr_y"] > r["_m"]["fusion_b21"]["psnr_y"] for r in subset)
            lines.append(f"- **B-23** gana a PNOA ancla en PSNR en **{w}/{len(subset)}**; gana a B-21 en **{w21}/{len(subset)}**.")
        lines += ["", f"Fusión B-18 gana a PNOA ancla en PSNR en **{wins_p}/{len(subset)}** casos y en SSIM en "
                      f"**{wins_ps}/{len(subset)}**; gana a RefSR honesta en PSNR en **{wins_r}/{len(subset)}**.", ""]
    lines += ["⚠️ `RefSR circular` usa la propia verdad como ancla: solo sirve para cuantificar la inflación de la métrica publicada.", ""]
    out = os.path.join(EVAL_DIR, "RESUMEN.md")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
