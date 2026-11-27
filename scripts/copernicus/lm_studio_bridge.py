#!/usr/bin/env python3
"""
ST3LLA — Standalone Local LM Studio Bridge (`http://127.0.0.1:1234`)
====================================================================
100% Independent ST3LLA project. Queries the currently loaded model in LM Studio
(e.g. `google/gemma-4-e4b`) without unloading VRAM or spending online tokens.
"""

import argparse
import json
import os
import re
import requests

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MASTER_JSON = os.path.join(BASE_DIR, "data", "st3lla_sr", "st3lla_master_data.json")
LM_STUDIO_HOST = os.environ.get("LM_STUDIO_HOST", "127.0.0.1:1234")


def get_active_model():
    try:
        r0 = requests.get(f"http://{LM_STUDIO_HOST}/api/v0/models", timeout=3)
        if r0.status_code == 200:
            loaded = [
                m["id"] for m in r0.json().get("data", [])
                if m.get("state") == "loaded" and "embed" not in m["id"].lower()
            ]
            if loaded:
                return loaded[0]
        r = requests.get(f"http://{LM_STUDIO_HOST}/v1/models", timeout=3)
        models = [m["id"] for m in r.json().get("data", []) if "embed" not in m["id"].lower()]
        return "google/gemma-4-e4b" if "google/gemma-4-e4b" in models else (models[0] if models else None)
    except Exception:
        return None


def query_lm_studio(context_type="fuentecen", lang="es"):
    model_id = get_active_model()
    if not model_id:
        print(f"⚠️ LM Studio no accesible en http://{LM_STUDIO_HOST}.")
        return

    with open(MASTER_JSON, "r", encoding="utf-8") as f:
        master = json.load(f)

    mapping = {
        "fuentecen": master.get("fuentecen_sr", {}).get("levels_benchmark", []),
        "madring": master.get("madring_evolution", {}).get("frames", []),
        "a11": master.get("a11_evolution", {}).get("frames", []),
        "harvests": master.get("ribera_harvest_correlation", {}),
        "coffee": master.get("coffee_deforestation_annex", []),
    }
    payload_summary = mapping.get(context_type, mapping["fuentecen"])

    sys_prompt = (
        "Eres el motor científico de teledetección y super-resolución satelital del proyecto independiente ST3LLA. "
        "Analiza con rigor físico estos resultados numéricos reales de Copernicus Sentinel-2."
        if lang == "es" else
        "You are the Earth Observation and Super-Resolution engine of the independent ST3LLA project. "
        "Provide a rigorous physical analysis of these real Copernicus Sentinel-2 results."
    )

    resp = requests.post(
        f"http://{LM_STUDIO_HOST}/v1/chat/completions",
        json={
            "model": model_id,
            "messages": [
                {"role": "system", "content": sys_prompt},
                {"role": "user", "content": json.dumps(payload_summary, ensure_ascii=False)},
            ],
            "max_tokens": 950,
            "temperature": 0.25,
        },
        timeout=120,
    )
    resp.raise_for_status()
    msg = resp.json()["choices"][0]["message"]
    content = re.sub(r"<think>[\s\S]*?</think>", "", (msg.get("content") or "")).strip()
    print(f"🧠 [LM Studio - {model_id}]:\n{content}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--context", choices=["fuentecen", "madring", "a11", "harvests", "coffee"], default="fuentecen")
    parser.add_argument("--lang", choices=["es", "en"], default="es")
    args = parser.parse_args()
    query_lm_studio(args.context, args.lang)
