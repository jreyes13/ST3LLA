#!/usr/bin/env python3
"""
b24_obras_gate.py — B-24: puerta de cambio que funcione también en obras (hallazgo H-14, Madring).

Datos: 7 pueblos de la Ribera + 5 obras reales con PNOA antes y después (evaluate.OBRAS), pares 2023/2020, 2020/2017 y
2023/2017. Etiqueta: cambio real PNOA ancla → PNOA verdad (máscara de evaluación a 10 m). Rasgos: solo Sentinel-2 + PNOA ancla.

Reglas fijadas ANTES de ver los resultados (2026-12-07):
  1. Variantes (misma logística que B-21/B-23):
       A = 17 rasgos de B-23 (sin temporales)
       B = A + 13 rasgos SWIR (fusion.SWIR_FEATURE_NAMES: SWIR, BSI, NDBI, cambios absolutos de reflectancia)
  2. Validación leave-one-site-out sobre los 12 sitios (se entrena con los otros 11).
  3. Se adopta B si, frente a A: (a) PSNR-Y medio en la zona con cambio de las OBRAS mejora ≥ 0,30 dB, y
     (b) el PSNR-Y medio de la RIBERA no empeora más de 0,05 dB.
  4. Referencia: el modelo de producción actual (B-23, entrenado solo en la Ribera) aplicado a las obras.
  5. Madring 2026 (sin PNOA posterior todavía) es solo una comprobación visual, no un criterio.

Salidas: data/st3lla_sr/eval/B24.md, data/st3lla_sr/eval/b24_resultados.json; si se adopta B,
data/st3lla_sr/models/change_gate_prod.json pasa a la variante B (la anterior se guarda como change_gate_prod_b23.json).

Uso: .venv/bin/python scripts/copernicus/b24_obras_gate.py
"""

import os
import sys
import json
import time
import shutil

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import numpy as np  # noqa: E402
import requests  # noqa: E402
from PIL import Image  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402

from evaluate import (prepare, features_for, score_image, resize, shift_stack, log, git_hash,  # noqa: E402
                      EVAL_DIR, BASE_DIR, SITES, OBRAS, HR, LR, CACHE_DIR)
from fusion import FEATURE_NAMES, SWIR_FEATURE_NAMES, swir_features, learned_change_prob, gated_fusion  # noqa: E402
from fix_colors_and_center_madring import read_s2_band_clean  # noqa: E402
from train_change_gate import fit_logistic  # noqa: E402

PAIRS = [(2023, 2020), (2020, 2017), (2023, 2017)]
NB = len(FEATURE_NAMES)
IDX_A = [i for i, n in enumerate(FEATURE_NAMES) if not n.startswith("temp_std")]
IDX_B = IDX_A + list(range(NB, NB + len(SWIR_FEATURE_NAMES)))
STAC_ITEM = "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/{}"
MODELS_DIR = os.path.join(BASE_DIR, "data", "st3lla_sr", "models")


def stac_item(sid):
    r = requests.get(STAC_ITEM.format(sid), timeout=30)
    r.raise_for_status()
    return r.json()


def swir_pair(prep):
    """SWIR1/SWIR2 de la escena objetivo y de la del ancla, registradas igual que sus 4 bandas (con caché)."""
    m = prep["meta"]
    path = os.path.join(CACHE_DIR, f"{m['site']}_{m['truth_year']}_{m['anchor_year']}_swir.npz")
    if os.path.exists(path):
        z = np.load(path)
        return z["new"], z["anc"]
    out = {}
    for tag, sid in (("new", m["s2_objetivo"]), ("anc", m["s2_ancla"])):
        it = stac_item(sid)
        bands = [read_s2_band_clean(it["assets"][k]["href"], prep["bbox"], it["properties"]["datetime"][:10], (LR, LR),
                                    "EPSG:32630", Image.BICUBIC) for k in ("swir16", "swir22")]
        dy, dx = prep["shifts"]["objetivo" if tag == "new" else "ancla"]
        out[tag] = shift_stack(np.stack(bands, axis=-1), dy, dx).astype(np.float32)
    np.savez_compressed(path, **out)
    return out["new"], out["anc"]


def all_features(prep):
    if "_feat_all" not in prep:
        sn, sa = swir_pair(prep)
        sw = swir_features(np.concatenate([prep["c_tgt"], sn], -1), np.concatenate([prep["c_anc"], sa], -1))
        prep["_feat_all"] = np.concatenate([features_for(prep), sw], -1)
    return prep["_feat_all"]


def fuse(prep, model):
    prob = learned_change_prob(all_features(prep), model)
    base = np.clip(resize(prep["tc_tgt"], HR, Image.BICUBIC), 0, 1)
    img, _ = gated_fusion(prep["anchor_hr"], base, None, {"modo": "composite", "sigma_puerta": 0.8}, w_lr=1.0 - prob)
    return img, prob


def main():
    t0 = time.time()
    sites = sorted(SITES)
    cases = {}
    for s in sites:
        for t, a in PAIRS:
            cpath = os.path.join(CACHE_DIR, f"{s}_{t}_{a}.npz")
            if not os.path.exists(cpath):
                log(f"   ⚠️ {s} {t}/{a}: sin datos en caché, se omite")
                continue
            prep = prepare(s, t, a)
            F = all_features(prep)
            cases[(s, t, a)] = {"prep": prep, "X": F.reshape(-1, F.shape[-1]), "y": prep["change_lr"].ravel().astype(int)}
    sites = sorted({k[0] for k in cases})
    log(f"📦 {len(cases)} casos · {len(sites)} sitios ({sum(s in OBRAS for s in sites)} obras)")

    with open(os.path.join(MODELS_DIR, "change_gate_prod.json"), encoding="utf-8") as fh:
        b23 = json.load(fh)

    rows = []
    for held in sites:
        Xtr = np.concatenate([cases[k]["X"] for k in cases if k[0] != held])
        ytr = np.concatenate([cases[k]["y"] for k in cases if k[0] != held])
        models = {"A": fit_logistic(Xtr, ytr, IDX_A, balanced=False), "B": fit_logistic(Xtr, ytr, IDX_B, balanced=False),
                  "b23": b23}
        for k in [k for k in cases if k[0] == held]:
            prep, yv = cases[k]["prep"], cases[k]["y"]
            row = {"sitio": k[0], "obra": k[0] in OBRAS, "verdad": k[1], "ancla": k[2],
                   "cambio_pct": round(float(prep["change"].mean() * 100), 1)}
            outs = {"bicubica": np.clip(resize(prep["tc_tgt"], HR, Image.BICUBIC), 0, 1), "pnoa_ancla": prep["anchor_hr"]}
            for name, m in models.items():
                outs[name], prob = fuse(prep, m)
                p = prob.ravel()
                row[f"auc_{name}"] = round(float(roc_auc_score(yv, p)), 3) if 0 < yv.mean() < 1 else None
                tp = float(((p > 0.5) & (yv == 1)).sum())
                row[f"exh_{name}"] = round(tp / max(yv.sum(), 1), 3)
                row[f"prec_{name}"] = round(tp / max((p > 0.5).sum(), 1), 3)
            for name, img in outs.items():
                r, _ = score_image(img, prep, with_frc=False)
                row[name] = {kk: r[kk] for kk in ("psnr_y", "ssim_y", "psnr_y_estable", "psnr_y_cambio")}
            rows.append(row)
            log(f"   {k[0]:18s} {k[1]}/{k[2]} · PNOA {row['pnoa_ancla']['psnr_y']} · B-23 {row['b23']['psnr_y']} · "
                f"A {row['A']['psnr_y']} · B {row['B']['psnr_y']} · cambio: bic {row['bicubica']['psnr_y_cambio']} "
                f"A {row['A']['psnr_y_cambio']} B {row['B']['psnr_y_cambio']}")

    methods = ["bicubica", "pnoa_ancla", "b23", "A", "B"]
    groups = {"obras": [r for r in rows if r["obra"]], "ribera": [r for r in rows if not r["obra"]]}

    def mean(sub, name, key):
        v = [r[name][key] for r in sub if r[name][key] is not None]
        return round(float(np.mean(v)), 3) if v else None

    def gmean(sub, key):
        v = [r[key] for r in sub if r[key] is not None]
        return round(float(np.mean(v)), 3) if v else None

    stats = {g: {m: {k: mean(sub, m, k) for k in ("psnr_y", "ssim_y", "psnr_y_estable", "psnr_y_cambio")} for m in methods}
             for g, sub in groups.items()}
    gate = {g: {m: {"auc": gmean(sub, f"auc_{m}"), "precision": gmean(sub, f"prec_{m}"), "exhaustividad": gmean(sub, f"exh_{m}")}
                for m in ("b23", "A", "B")} for g, sub in groups.items()}
    d_obras = stats["obras"]["B"]["psnr_y_cambio"] - stats["obras"]["A"]["psnr_y_cambio"]
    d_ribera = stats["ribera"]["B"]["psnr_y"] - stats["ribera"]["A"]["psnr_y"]
    adopt_b = d_obras >= 0.30 and d_ribera >= -0.05
    chosen = "B" if adopt_b else "A"

    # Modelo de producción con todos los casos (variante elegida)
    X = np.concatenate([c["X"] for c in cases.values()])
    y = np.concatenate([c["y"] for c in cases.values()])
    prod = fit_logistic(X, y, IDX_B if adopt_b else IDX_A, balanced=False)
    prod.update({"variante": "b24_" + ("swir" if adopt_b else "sin_swir"), "swir": adopt_b,
                 "rasgos": [(FEATURE_NAMES + SWIR_FEATURE_NAMES)[i] for i in (IDX_B if adopt_b else IDX_A)],
                 "entrenado_en": f"{len(cases)} casos de {len(sites)} sitios (Ribera + obras)",
                 "generado": time.strftime("%Y-%m-%d %H:%M:%S"), "codigo_git": git_hash(),
                 "validacion": "leave-one-site-out (data/st3lla_sr/eval/B24.md)"})
    prod_path = os.path.join(MODELS_DIR, "change_gate_prod.json")
    backup = os.path.join(MODELS_DIR, "change_gate_prod_b23.json")
    if not os.path.exists(backup):
        shutil.copy(prod_path, backup)
    with open(prod_path, "w", encoding="utf-8") as fh:
        json.dump(prod, fh, indent=2, ensure_ascii=False)

    lab = {"bicubica": "Bicúbica (S2)", "pnoa_ancla": "PNOA ancla tal cual", "b23": "Fusión B-23 (producción, solo Ribera)",
           "A": "Fusión A · 17 rasgos (LOSO 12 sitios)", "B": "Fusión B · 17 + 13 SWIR (LOSO 12 sitios)"}
    L = [f"# B-24 · Puerta de cambio para obras · {time.strftime('%Y-%m-%d %H:%M')}", "",
         f"{len(rows)} casos de {len(sites)} sitios ({len(groups['obras'])} de obras, {len(groups['ribera'])} de la Ribera). "
         "Leave-one-site-out: cada sitio se evalúa con una puerta entrenada en los otros 11. B-23 es el modelo de producción "
         "anterior (entrenado solo en la Ribera; en la Ribera es dentro de muestra).", ""]
    for g in ("obras", "ribera"):
        L += [f"## {g.capitalize()}", "", "| Método | PSNR-Y | SSIM-Y | PSNR zona estable | PSNR zona con cambio |", "|---|---|---|---|---|"]
        for m in methods:
            s_ = stats[g][m]
            L.append(f"| {lab[m]} | {s_['psnr_y']} | {s_['ssim_y']} | {s_['psnr_y_estable']} | {s_['psnr_y_cambio']} |")
        L += ["", "| Puerta | AUC | Precisión | Exhaustividad |", "|---|---|---|---|"]
        for m in ("b23", "A", "B"):
            q = gate[g][m]
            L.append(f"| {lab[m]} | {q['auc']} | {q['precision']} | {q['exhaustividad']} |")
        L.append("")
    L += [f"- Regla: B − A en zona con cambio de obras = **{d_obras:+.2f} dB** (hace falta ≥ +0,30) · "
          f"B − A en PSNR de la Ribera = **{d_ribera:+.3f} dB** (hace falta ≥ −0,05)",
          f"- **Variante adoptada: {chosen}** → `data/st3lla_sr/models/change_gate_prod.json` "
          "(la de B-23 queda en `change_gate_prod_b23.json`)", "",
          "| Caso | obra | cambio % | PNOA ancla | B-23 | A | B | cambio: bicúbica / A / B | exhaustividad A / B |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['sitio']} {r['verdad']}/{r['ancla']} | {'sí' if r['obra'] else ''} | {r['cambio_pct']} | {r['pnoa_ancla']['psnr_y']} | "
                 f"{r['b23']['psnr_y']} | {r['A']['psnr_y']} | {r['B']['psnr_y']} | {r['bicubica']['psnr_y_cambio']} / "
                 f"{r['A']['psnr_y_cambio']} / {r['B']['psnr_y_cambio']} | {r['exh_A']} / {r['exh_B']} |")
    with open(os.path.join(EVAL_DIR, "B24.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    with open(os.path.join(EVAL_DIR, "b24_resultados.json"), "w", encoding="utf-8") as fh:
        json.dump({"medias": stats, "puerta": gate, "delta_obras_cambio": d_obras, "delta_ribera": d_ribera,
                   "adoptada": chosen, "casos": rows}, fh, indent=2, ensure_ascii=False)
    print("\n".join(L))
    log(f"✅ {time.time() - t0:.0f}s · variante adoptada {chosen}")


if __name__ == "__main__":
    main()
