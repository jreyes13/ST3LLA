#!/usr/bin/env python3
"""
ST3LLA 2.0 - Local LM Studio Bridge (`http://localhost:1234/v1/chat/completions`)
=================================================================================
Connects ST3LLA's compact numerical satellite vectors (Fuentecén vineyards, A-11
highway segments, or Brazil/Honduras/Vietnam deforestation tiles) to the local
LM Studio server without interfering with active workloads (like WINEp3dia) or
consuming external cloud tokens.

Usage:
  .venv/bin/python scripts/copernicus/lm_studio_bridge.py --context vineyard --lang es
"""

import argparse
import json
import os
import requests

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(BASE_DIR, "data", "copernicus")
LM_STUDIO_URL = "http://localhost:1234/v1"


def get_active_model():
    try:
        r0 = requests.get("http://localhost:1234/api/v0/models", timeout=3)
        if r0.status_code == 200:
            loaded = [m["id"] for m in r0.json().get("data", []) if m.get("state") == "loaded" and "embed" not in m["id"].lower()]
            if loaded:
                return loaded[0]
        r = requests.get(f"{LM_STUDIO_URL}/models", timeout=3)
        models = [m["id"] for m in r.json().get("data", []) if "embed" not in m["id"].lower()]
        return "google/gemma-4-e4b" if "google/gemma-4-e4b" in models else (models[0] if models else "google/gemma-4-e4b")
    except Exception:
        return None


def query_lm_studio(context_type="vineyard", lang="es"):
    model_id = get_active_model()
    if not model_id:
        print("⚠️ LM Studio is not reachable on http://localhost:1234/v1. Using pre-computed ST3LLA insights.")
        return

    with open(os.path.join(DATA_DIR, "usecase1_vineyards.json"), "r", encoding="utf-8") as f:
        uc1 = json.load(f)
    with open(os.path.join(DATA_DIR, "usecase2_a11_highway.json"), "r", encoding="utf-8") as f:
        uc2 = json.load(f)
    with open(os.path.join(DATA_DIR, "usecase3_deforestation.json"), "r", encoding="utf-8") as f:
        uc3 = json.load(f)

    if context_type == "vineyard":
        payload_summary = {
            "station": "Fuentecén (D.O. Ribera del Duero)",
            "vintages_2022_2025": uc1["multi_year_vintages"][-4:],
            "parcels": uc1["monitored_parcels"][:2]
        }
    elif context_type == "a11":
        payload_summary = uc2["temporal_evolution"]
    else:
        payload_summary = uc3["countries"]

    sys_prompt = (
        "Eres el motor científico de teledetección ST3LLA (integrado con TRISAT y WINE³ai). "
        "Analiza de forma concisa y rigurosa este vector numérico de Sentinel-2 y correlación sub-píxel PNOA."
        if lang == "es" else
        "You are the ST3LLA Earth Observation scientific engine (integrated with TRISAT and WINE³ai). "
        "Provide a concise, rigorous analysis of this Sentinel-2 & PNOA sub-pixel correlation numerical vector."
    )

    resp = requests.post(
        f"{LM_STUDIO_URL}/chat/completions",
        json={
            "model": model_id,
            "messages": [
                {"role": "system", "content": sys_prompt},
                {"role": "user", "content": json.dumps(payload_summary, ensure_ascii=False)}
            ],
            "max_tokens": 320,
            "temperature": 0.3
        },
        timeout=30
    )
    resp.raise_for_status()
    content = resp.json()["choices"][0]["message"]["content"]
    print(f"🧠 [LM Studio - {model_id}]:\n{content}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--context", choices=["vineyard", "a11", "deforestation"], default="vineyard")
    parser.add_argument("--lang", choices=["es", "en"], default="es")
    args = parser.parse_args()
    query_lm_studio(args.context, args.lang)
