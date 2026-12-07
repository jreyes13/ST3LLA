#!/usr/bin/env python3
"""
build_web_eval.py — B-22/B-01/B-04: lleva a la web SOLO lo medido.

1. Agrega las evaluaciones honestas (data/st3lla_sr/eval/*/resultados.json que incluyan fusion_b23) en una tabla:
   PSNR-Y, SSIM-Y, PSNR en zona con cambio y resolución efectiva FRC (umbral 1/7, mediana), por método.
2. Genera la fusión PNOA anterior + Sentinel-2 de Fuentecén para las capturas que ya enseña la web
   (mayo 2025 y septiembre 2026) con el modelo de producción, y su puerta.
3. Escribe todo en st3lla_master_data.json / data/st3lla_sr_bundle.js (fuentecen_sr.honest_eval y files.*).
   Las cifras antiguas (levels_benchmark, medidas de forma circular) pasan a levels_benchmark_retirado.

No despliega nada. Uso: .venv/bin/python scripts/copernicus/build_web_eval.py
"""

import os
import sys
import glob
import json
import time

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import numpy as np  # noqa: E402

from st3lla_sequential_pipeline import load_master_json, save_master_and_bundle  # noqa: E402
from train_st3lla_superres import BBOX_FCN_CORE, search_s2_scenes, save_rgb_img, log, BASE_DIR  # noqa: E402
from fusion_runtime import fuse_capture, gate_overlay, load_gate_model  # noqa: E402

EVAL_DIR = os.path.join(BASE_DIR, "data", "st3lla_sr", "eval")
METHODS = [
    ("bicubic", "Sentinel-2 bicúbica (10 m)"),
    ("sisr_publicado", "IA de 1 imagen (SISR, la publicada)"),
    ("misr16", "IA de 16 órbitas (MISR)"),
    ("pnoa_ancla", "PNOA anterior tal cual"),
    ("fusion_b23", "Fusión PNOA anterior + Sentinel-2 con puerta (B-23)"),
]


def aggregate():
    rows = []
    for p in sorted(glob.glob(os.path.join(EVAL_DIR, "*", "resultados.json"))):
        with open(p, encoding="utf-8") as fh:
            r = json.load(fh)
        m = {x["metodo"]: x for x in r["resultados"]}
        if "fusion_b23" in m:
            rows.append((r, m))
    if not rows:
        sys.exit("No hay evaluaciones con fusion_b23: ejecuta antes loso_change_gate.py y evaluate.py --fusion fusion_b23=…")
    sites = sorted({r["zona"]["sitio"] for r, _ in rows})
    out = []
    for key, name in METHODS:
        ms = [m[key] for _, m in rows if key in m]
        mean = lambda k: round(float(np.mean([x[k] for x in ms if x[k] is not None])), 2)  # noqa: E731
        frc = [x["res_efectiva_m_frc0143"] for x in ms if x["res_efectiva_m_frc0143"] is not None]
        res = f"{np.median(frc):.1f} m" if frc else "—"
        if key in ("pnoa_ancla", "fusion_b23"):
            res += " (detalle de la PNOA, 0,25 m nativos, solo donde no hay cambio)"
        out.append({"id": key, "name_es": name, "psnr_y": mean("psnr_y"), "ssim_y": round(float(np.mean([x["ssim_y"] for x in ms])), 3),
                    "psnr_y_cambio": mean("psnr_y_cambio"), "eff_res_es": res, "n": len(ms)})
    # Banco externo (opensr_eval.py): SEN2SRLite de ESA OpenSR, mismo protocolo y mismos 21 casos
    op = os.path.join(EVAL_DIR, "opensr_resultados.json")
    nat_bic = "—"
    if os.path.exists(op):
        with open(op, encoding="utf-8") as fh:
            oc = [c["sen2sr_lite"] for c in json.load(fh)["casos"]]
        frc = [c["res_efectiva_m_frc0143"] for c in oc if c["res_efectiva_m_frc0143"] is not None]
        with open(op, encoding="utf-8") as fh:
            nb = [c["bicubica_10m_nativa"]["res_efectiva_m_frc0143"] for c in json.load(fh)["casos"]]
        nat_bic = f"{np.median([v for v in nb if v is not None]):.1f} m"
        out.insert(3, {"id": "sen2sr_lite", "name_es": "IA de la ESA (SEN2SRLite, OpenSR) · 10 m → 2,5 m",
                       "psnr_y": round(float(np.mean([c["psnr_y"] for c in oc])), 2),
                       "ssim_y": round(float(np.mean([c["ssim_y"] for c in oc])), 3),
                       "psnr_y_cambio": round(float(np.mean([c["psnr_y_cambio"] for c in oc])), 2),
                       "eff_res_es": f"{np.median(frc):.1f} m" if frc else "—", "n": len(oc)})
    by = {o["id"]: o for o in out}
    wins = sum(m["fusion_b23"]["psnr_y"] > m["pnoa_ancla"]["psnr_y"] for _, m in rows)
    note = (f"Media de <strong>{len(rows)} casos</strong> ({len(sites)} pueblos de la Ribera × pares de años PNOA 2023/2020, 2020/2017 "
            f"y 2023/2017). La verdad es una PNOA de otro año que ningún método ve; la puerta de la fusión se entrenó "
            f"<em>sin</em> el pueblo evaluado (leave-one-site-out). cPSNR sobre luminancia a ~1,5 m/px. Resolución efectiva: "
            f"FRC con umbral 1/7, mediana. Detalle: <code>data/st3lla_sr/eval/LOSO.md</code>.")
    summary = (f"🔬 [Fuentecén · límite medido]:\nCon Sentinel-2 solo, la resolución efectiva se queda en "
               f"{by['bicubic']['eff_res_es']} (bicúbica), {by['sisr_publicado']['eff_res_es']} (SISR) y "
               f"{by['misr16']['eff_res_es']} (MISR 16 órbitas)"
               + (f" y {by['sen2sr_lite']['eff_res_es']} con el modelo de la ESA (SEN2SRLite, frente a {nat_bic} de su bicúbica desde 10 m nativos, sin ganar en PSNR)" if "sen2sr_lite" in by else "")
               + ": la IA no inventa detalle real por debajo de ~10 m. "
               f"La fusión con la PNOA anterior da {by['fusion_b23']['psnr_y']} dB frente a {by['pnoa_ancla']['psnr_y']} dB de la PNOA "
               f"sin más ({wins}/{len(rows)} casos mejores), y en las zonas que cambiaron {by['fusion_b23']['psnr_y_cambio']} dB "
               f"frente a {by['pnoa_ancla']['psnr_y_cambio']} dB (aún por debajo de Sentinel-2 solo, {by['bicubic']['psnr_y_cambio']} dB: "
               f"la puerta solo detecta ~la mitad del cambio real).")
    return {"rows": out, "note_es": note, "summary_es": summary, "casos": len(rows), "sitios": sites,
            "generado": time.strftime("%Y-%m-%d %H:%M:%S")}


def scene_by_id(bbox, sid, date):
    scs = search_s2_scenes(bbox, f"{date}T00:00:00Z/{date}T23:59:59Z", max_cloud=100.0, limit=10)
    return next((s for s in scs if s["id"] == sid), scs[0] if scs else None)


def fuentecen_tiles(master):
    fs = master["fuentecen_sr"]
    model = load_gate_model()
    out = {}
    for key, tag, suffix in (("spring_2025", "may25", "may2025"), ("harvest_2026", "sep26", "sep2026")):
        sc_meta = fs.get("export_scenes", {}).get(key)
        if not sc_meta:
            continue
        sc = scene_by_id(BBOX_FCN_CORE, sc_meta["id"], sc_meta["date"])
        if sc is None:
            log(f"   ⚠️ No se encuentra {sc_meta['id']}")
            continue
        d = sc_meta["date"]
        stack = search_s2_scenes(BBOX_FCN_CORE, f"{d[:7]}-01T00:00:00Z/{d[:7]}-28T23:59:59Z",
                                 max_cloud=10.0, limit=8)
        fus = fuse_capture(BBOX_FCN_CORE, sc, d, model=model, stack_scenes=stack)
        if fus is None:
            continue
        f_img, f_gate = f"fcn_fusion_{suffix}.jpg", f"fcn_fusion_gate_{suffix}.jpg"
        save_rgb_img(fus["imagen"], f_img)
        save_rgb_img(gate_overlay(fus["imagen"], fus["puerta"]), f_gate)
        fs["files"][f"fusion_{tag}"] = f"data/st3lla_sr/tiles/{f_img}"
        fs["files"][f"gate_{tag}"] = f"data/st3lla_sr/tiles/{f_gate}"
        out[tag] = {k: fus[k] for k in ("cambio_pct", "pnoa_ancla_año", "ancla_posterior", "s2_ancla_id", "modelo", "temporal")}
        log(f"   ✓ Fuentecén {d}: PNOA{fus['pnoa_ancla_año']} + S2 · cambio {fus['cambio_pct']} %")
    fs["fusion_exports"] = out


def main():
    master = load_master_json()
    fs = master["fuentecen_sr"]
    fs["honest_eval"] = aggregate()
    if "levels_benchmark" in fs:
        fs["levels_benchmark_retirado"] = {
            "motivo": "Medido contra la misma PNOA usada como referencia o sin protocolo (ver docs/ESTADO.md H-01..H-04)",
            "datos": fs.pop("levels_benchmark")}
    fuentecen_tiles(master)
    save_master_and_bundle(master)
    print(json.dumps(fs["honest_eval"], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
