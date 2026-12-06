#!/usr/bin/env python3
"""
loso_change_gate.py — B-23: puerta de cambio entrenada con más datos, validada "leave-one-site-out".

Datos: 7 sitios (Fuentecén + 6 pueblos de la Ribera) × 3 pares de años PNOA (verdad/ancla: 2023/2020, 2020/2017,
2023/2017). No hay pares con ancla 2014: Sentinel-2 empieza en 2015.

Protocolo: para cada sitio, se entrena la puerta con los OTROS 6 sitios (sus 3 pares) y se evalúa la fusión en los 3
pares del sitio excluido. Así cada métrica es de un sitio que el modelo nunca vio.

Reglas fijadas ANTES de ver los resultados (2026-12-06):
  1. Variantes: "completo" (19 rasgos) y "sin_temporal" (17; sin temp_std_*, que exigen una pila de escenas por fecha).
  2. Producción = "sin_temporal" si su PSNR-Y medio LOSO ≥ completo − 0,05 dB; si no, "completo".
  3. Modelo de producción entrenado con los 21 casos → data/st3lla_sr/models/change_gate_prod.json.

Salidas: data/st3lla_sr/eval/LOSO.md, data/st3lla_sr/eval/loso_resultados.json, data/st3lla_sr/eval/loso/*.json

Uso: .venv/bin/python scripts/copernicus/loso_change_gate.py
"""

import os
import sys
import json
import time

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
from sklearn.metrics import roc_auc_score, average_precision_score  # noqa: E402

from evaluate import (prepare, features_for, fusion_outputs, score_image, resize, log, git_hash,  # noqa: E402
                      EVAL_DIR, BASE_DIR, SITES, HR)
from fusion import FEATURE_NAMES, learned_change_prob  # noqa: E402
from train_change_gate import fit_logistic  # noqa: E402

PAIRS = [(2023, 2020), (2020, 2017), (2023, 2017)]
VARIANTS = {
    "completo": None,
    "sin_temporal": [i for i, n in enumerate(FEATURE_NAMES) if not n.startswith("temp_std")],
}
MODELS_DIR = os.path.join(BASE_DIR, "data", "st3lla_sr", "models")
TOL = 0.05


def main():
    t0 = time.time()
    sites = sorted(SITES)
    cases = {}
    for s in sites:
        for t, a in PAIRS:
            try:
                prep = prepare(s, t, a)
            except SystemExit as e:
                log(f"   ⚠️ {s} {t}/{a}: {e}")
                continue
            F = features_for(prep)
            cases[(s, t, a)] = {"prep": prep, "X": F.reshape(-1, F.shape[-1]), "y": prep["change_lr"].ravel().astype(int)}
    log(f"📦 {len(cases)} casos · {len(sites)} sitios")

    with open(os.path.join(EVAL_DIR, "fusion_params_global.json"), encoding="utf-8") as fh:
        b18 = json.load(fh)["parametros"]
    with open(os.path.join(EVAL_DIR, "fusion_params_b21.json"), encoding="utf-8") as fh:
        b21 = json.load(fh)["parametros"]

    os.makedirs(os.path.join(EVAL_DIR, "loso"), exist_ok=True)
    rows = []
    for held in sites:
        train = [k for k in cases if k[0] != held]
        test = [k for k in cases if k[0] == held]
        X = np.concatenate([cases[k]["X"] for k in train])
        y = np.concatenate([cases[k]["y"] for k in train])
        models = {}
        for v, idx in VARIANTS.items():
            m = fit_logistic(X, y, idx, balanced=False)
            m.update({"entrenado_en": f"todos menos {held}", "variante": v})
            path = os.path.join(EVAL_DIR, "loso", f"change_gate_{v}_sin_{held}.json")
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(m, fh, ensure_ascii=False)
            models[v] = os.path.relpath(path, BASE_DIR)
            with open(os.path.join(EVAL_DIR, "loso", f"fusion_params_b23_{v}_sin_{held}.json"), "w", encoding="utf-8") as fh:
                json.dump({"calibrado_en": f"leave-one-site-out: entrenado en todos los sitios menos {held}",
                           "parametros": {"modo": "composite", "puerta": "prob", "modelo": models[v], "sigma_puerta": 0.8}},
                          fh, indent=2, ensure_ascii=False)
        for k in test:
            prep = cases[k]["prep"]
            row = {"sitio": k[0], "verdad": k[1], "ancla": k[2], "cambio_pct": round(float(prep["change"].mean() * 100), 1)}
            bic = np.clip(resize(prep["tc_tgt"], HR, Image.BICUBIC), 0, 1)
            outs = {"bicubica": bic, "pnoa_ancla": prep["anchor_hr"],
                    "b18": fusion_outputs(prep, b18)[0], "b21": fusion_outputs(prep, b21)[0]}
            for v, path in models.items():
                p = {"modo": "composite", "puerta": "prob", "modelo": path, "sigma_puerta": 0.8}
                outs[f"b23_{v}"] = fusion_outputs(prep, p)[0]
                prob = learned_change_prob(features_for(prep), json.load(open(os.path.join(BASE_DIR, path))))
                yv = cases[k]["y"]
                row[f"auc_{v}"] = round(float(roc_auc_score(yv, prob.ravel())), 3) if 0 < yv.mean() < 1 else None
                row[f"ap_{v}"] = round(float(average_precision_score(yv, prob.ravel())), 3) if 0 < yv.mean() < 1 else None
            for name, img in outs.items():
                r, _ = score_image(img, prep, with_frc=False)
                row[name] = {kk: r[kk] for kk in ("psnr_y", "ssim_y", "psnr_y_estable", "psnr_y_cambio")}
            rows.append(row)
            log(f"   {k[0]:15s} {k[1]}/{k[2]} · PNOA {row['pnoa_ancla']['psnr_y']} · B-21 {row['b21']['psnr_y']} · "
                f"B-23 {row['b23_completo']['psnr_y']} / sin_temp {row['b23_sin_temporal']['psnr_y']}")

    methods = ["bicubica", "pnoa_ancla", "b18", "b21", "b23_completo", "b23_sin_temporal"]

    def mean(name, key, subset=None):
        vals = [r[name][key] for r in (subset or rows) if r[name][key] is not None]
        return round(float(np.mean(vals)), 3)

    means = {m: {k: mean(m, k) for k in ("psnr_y", "ssim_y", "psnr_y_estable", "psnr_y_cambio")} for m in methods}
    chosen = "sin_temporal" if means["b23_sin_temporal"]["psnr_y"] >= means["b23_completo"]["psnr_y"] - TOL else "completo"

    # Modelo de producción: todos los casos
    X = np.concatenate([c["X"] for c in cases.values()])
    y = np.concatenate([c["y"] for c in cases.values()])
    prod = fit_logistic(X, y, VARIANTS[chosen], balanced=False)
    prod.update({"variante": chosen, "entrenado_en": f"{len(cases)} casos: {', '.join(sites)} × {PAIRS}",
                 "generado": time.strftime("%Y-%m-%d %H:%M:%S"), "codigo_git": git_hash(),
                 "validacion": "leave-one-site-out (ver data/st3lla_sr/eval/LOSO.md)",
                 "loso_psnr_medio": means[f"b23_{chosen}"]["psnr_y"]})
    os.makedirs(MODELS_DIR, exist_ok=True)
    with open(os.path.join(MODELS_DIR, "change_gate_prod.json"), "w", encoding="utf-8") as fh:
        json.dump(prod, fh, indent=2, ensure_ascii=False)
    with open(os.path.join(EVAL_DIR, "fusion_params_prod.json"), "w", encoding="utf-8") as fh:
        json.dump({"calibrado_en": "leave-one-site-out 7 sitios; producción con todos",
                   "parametros": {"modo": "composite", "puerta": "prob", "modelo": "data/st3lla_sr/models/change_gate_prod.json",
                                  "sigma_puerta": 0.8}}, fh, indent=2, ensure_ascii=False)

    wins = lambda a, b: sum(r[a]["psnr_y"] > r[b]["psnr_y"] for r in rows)  # noqa: E731
    losses = lambda a, b: sum(r[a]["psnr_y"] < r[b]["psnr_y"] for r in rows)  # noqa: E731
    best = f"b23_{chosen}"
    lab = {"bicubica": "Bicúbica (S2)", "pnoa_ancla": "PNOA ancla tal cual", "b18": "Fusión B-18",
           "b21": "Fusión B-21 (entrenada solo en Fuentecén)", "b23_completo": "Fusión B-23 · 19 rasgos (LOSO)",
           "b23_sin_temporal": "Fusión B-23 · 17 rasgos sin temporales (LOSO)"}
    L = [f"# B-23 · Puerta de cambio leave-one-site-out · {time.strftime('%Y-%m-%d %H:%M')}", "",
         f"{len(rows)} casos ({len(sites)} sitios × pares {', '.join(f'{t}/{a}' for t, a in PAIRS)}). En cada sitio, la puerta B-23 se entrenó "
         "con los otros 6 sitios. B-21 usa el modelo de Fuentecén (en los casos de Fuentecén es dentro de muestra).", "",
         "| Método | PSNR-Y | SSIM-Y | PSNR zona estable | PSNR zona con cambio |", "|---|---|---|---|---|"]
    for m in methods:
        L.append(f"| {lab[m]} | {means[m]['psnr_y']} | {means[m]['ssim_y']} | {means[m]['psnr_y_estable']} | {means[m]['psnr_y_cambio']} |")
    aucs = {v: round(float(np.mean([r[f'auc_{v}'] for r in rows if r[f'auc_{v}'] is not None])), 3) for v in VARIANTS}
    aps = {v: round(float(np.mean([r[f'ap_{v}'] for r in rows if r[f'ap_{v}'] is not None])), 3) for v in VARIANTS}
    L += ["", f"- AUC medio de la puerta (sitio no visto): completo {aucs['completo']} (AP {aps['completo']}) · "
              f"sin temporales {aucs['sin_temporal']} (AP {aps['sin_temporal']})",
          f"- **Variante elegida por la regla fijada:** `{chosen}`",
          f"- {lab[best]} frente a PNOA ancla en PSNR: gana {wins(best, 'pnoa_ancla')}, pierde {losses(best, 'pnoa_ancla')} de {len(rows)}",
          f"- {lab[best]} frente a B-21: gana {wins(best, 'b21')}, pierde {losses(best, 'b21')} de {len(rows)}",
          f"- {lab[best]} frente a B-18: gana {wins(best, 'b18')}, pierde {losses(best, 'b18')} de {len(rows)}", "",
          "| Caso | cambio % | PNOA ancla | B-18 | B-21 | B-23 elegida | AUC puerta |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['sitio']} {r['verdad']}/{r['ancla']} | {r['cambio_pct']} | {r['pnoa_ancla']['psnr_y']} | {r['b18']['psnr_y']} | "
                 f"{r['b21']['psnr_y']} | {r[best]['psnr_y']} | {r[f'auc_{chosen}']} |")
    by_pair = {f"{t}/{a}": {m: mean(m, "psnr_y", [r for r in rows if (r["verdad"], r["ancla"]) == (t, a)]) for m in methods}
               for t, a in PAIRS}
    L += ["", "Media de PSNR-Y por par de años:", ""] + [f"- {p}: " + " · ".join(f"{lab[m].split(' (')[0]} {v}" for m, v in d.items())
                                                       for p, d in by_pair.items()]
    with open(os.path.join(EVAL_DIR, "LOSO.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    with open(os.path.join(EVAL_DIR, "loso_resultados.json"), "w", encoding="utf-8") as fh:
        json.dump({"medias": means, "auc": aucs, "ap": aps, "elegida": chosen, "por_par": by_pair, "casos": rows},
                  fh, indent=2, ensure_ascii=False)
    print("\n".join(L))
    log(f"✅ {time.time() - t0:.0f}s · producción: data/st3lla_sr/models/change_gate_prod.json ({chosen})")


if __name__ == "__main__":
    main()
