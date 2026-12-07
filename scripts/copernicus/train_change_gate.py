#!/usr/bin/env python3
"""
train_change_gate.py — B-21: detector de cambio aprendido para la puerta de la fusión.

Etiquetas: cambio real PNOA ancla → PNOA verdad (máscara de evaluación a 10 m), SOLO en sitios de calibración.
Rasgos:    fusion.change_features (Sentinel-2 + PNOA ancla; nunca la verdad).
Modelo:    regresión logística (guardada en JSON). Se compara con HistGradientBoosting solo como diagnóstico.

Validación: cruzada entre los dos pares de Fuentecén (entrena en uno, mide AUC en el otro).
Salidas:   data/st3lla_sr/eval/change_gate_{todo,solo2023,solo2020}.json  + diagnóstico en pantalla.

Uso: .venv/bin/python scripts/copernicus/train_change_gate.py
"""

import os
import sys
import json
import time

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import numpy as np  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.ensemble import HistGradientBoostingClassifier  # noqa: E402
from sklearn.metrics import roc_auc_score, average_precision_score  # noqa: E402

from evaluate import prepare, features_for, log, git_hash, EVAL_DIR  # noqa: E402
from fusion import FEATURE_NAMES, SWIR_FEATURE_NAMES, change_score, learned_change_prob  # noqa: E402

CAL_CASES = [("fuentecen", 2023, 2020), ("fuentecen", 2020, 2017)]


UNI = [FEATURE_NAMES.index("dp_pnoa_rms_s2")]   # señal única más robusta en el diagnóstico


def fit_logistic(X, y, indices=None, balanced=True):
    """Logística estandarizada. balanced=False → probabilidades calibradas (para usarlas como peso de mezcla)."""
    Xs = X if indices is None else X[:, indices]
    mu, sd = Xs.mean(axis=0), Xs.std(axis=0) + 1e-6
    clf = LogisticRegression(C=0.5, class_weight="balanced" if balanced else None, max_iter=2000).fit((Xs - mu) / sd, y)
    return {"media": mu.tolist(), "desv": sd.tolist(), "coef": clf.coef_[0].tolist(), "intercepto": float(clf.intercept_[0]),
            "indices": indices, "rasgos": FEATURE_NAMES if indices is None else [(FEATURE_NAMES + SWIR_FEATURE_NAMES)[i] for i in indices],
            "calibrada": not balanced}


def main():
    t0 = time.time()
    data = {}
    for s, t, a in CAL_CASES:
        prep = prepare(s, t, a)
        F = features_for(prep)
        data[(s, t, a)] = (F.reshape(-1, F.shape[-1]), prep["change_lr"].ravel().astype(int), prep)
        log(f"   {s} {t}/{a}: {F.shape[0] * F.shape[1]} píxeles · cambio {prep['change_lr'].mean() * 100:.1f} %")

    keys = list(data)
    print("\nAUC de cada rasgo por separado (max(AUC, 1−AUC)) en cada par:")
    for j, name in enumerate(FEATURE_NAMES):
        aucs = []
        for k in keys:
            X, y, _ = data[k]
            auc = roc_auc_score(y, X[:, j])
            aucs.append(max(auc, 1 - auc))
        print(f"   {name:16s} " + "  ".join(f"{v:.3f}" for v in aucs))

    print("\nPuerta B-18 actual (change_score, w_pnoa=0) como referencia:")
    for k in keys:
        _, y, prep = data[k]
        sc = change_score(prep["tc_tgt"], prep["anchor_lr"], prep["c_tgt"], prep["c_anc"], w_pnoa=0.0).ravel()
        print(f"   {k}: AUC {roc_auc_score(y, sc):.3f} · AP {average_precision_score(y, sc):.3f}")

    print("\nValidación cruzada entre pares (entrena en uno, prueba en el otro):")
    models = {}
    for tr, te in ((keys[0], keys[1]), (keys[1], keys[0])):
        Xtr, ytr, _ = data[tr]
        Xte, yte, _ = data[te]
        lr = fit_logistic(Xtr, ytr)
        p_lr = learned_change_prob(Xte.reshape(128, 128, -1), lr).ravel()
        gb = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, max_leaf_nodes=15,
                                            class_weight="balanced", random_state=0).fit(Xtr, ytr)
        p_gb = gb.predict_proba(Xte)[:, 1]
        print(f"   {tr[1]}→{te[1]}: logística AUC {roc_auc_score(yte, p_lr):.3f} AP {average_precision_score(yte, p_lr):.3f} · "
              f"boosting AUC {roc_auc_score(yte, p_gb):.3f} AP {average_precision_score(yte, p_gb):.3f}")
        for tag, idx in (("uni", UNI), ("full", None)):
            models[f"{tag}_solo{tr[1]}"] = fit_logistic(Xtr, ytr, idx, balanced=False)

    X_all = np.concatenate([data[k][0] for k in keys])
    y_all = np.concatenate([data[k][1] for k in keys])
    for tag, idx in (("uni", UNI), ("full", None)):
        models[f"{tag}_todo"] = fit_logistic(X_all, y_all, idx, balanced=False)
    print("\nCoeficientes (modelo completo calibrado, entrenado en ambos pares, rasgos estandarizados):")
    for n, c in sorted(zip(FEATURE_NAMES, models["full_todo"]["coef"]), key=lambda x: -abs(x[1])):
        print(f"   {n:16s} {c:+.3f}")

    for name, m in models.items():
        m.update({"entrenado_en": name, "generado": time.strftime("%Y-%m-%d %H:%M:%S"), "codigo_git": git_hash(),
                  "etiqueta": "cambio PNOA ancla→verdad a 10 m (máscara de evaluación), solo sitios de calibración"})
        with open(os.path.join(EVAL_DIR, f"change_gate_{name}.json"), "w", encoding="utf-8") as fh:
            json.dump(m, fh, indent=2, ensure_ascii=False)
    log(f"✅ {time.time() - t0:.0f}s · modelos guardados: change_gate_{{{','.join(models)}}}.json")


if __name__ == "__main__":
    main()
