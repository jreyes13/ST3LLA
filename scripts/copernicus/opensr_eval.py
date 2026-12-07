#!/usr/bin/env python3
"""
opensr_eval.py — Banco externo: SEN2SRLite (ESA OpenSR, RGBN ×4, 10 m → 2,5 m) en nuestros 21 casos de la Ribera,
con EXACTAMENTE el mismo protocolo que el resto de métodos (docs/00_VISION.md §4): verdad = PNOA de otro año, cPSNR sobre
luminancia con desplazamiento y ganancia por método, zonas estable/cambio y FRC.

Tres pasos, porque SEN2SR exige Python ≥ 3.10 y el proyecto usa 3.9:
  1. export  (.venv)         S2 objetivo a 10 m NATIVOS (≈156 px por sitio, no la rejilla de 128), mismo registro → cache/*_s2nativo.npy
  2. run     (.venv-opensr)  SEN2SRLite NonReference_RGBN_x4 → cache/*_sen2sr.npy
  3. score   (.venv)         color como los demás métodos (dominio de la PNOA ancla), 1024 px, métricas → eval/OPENSR.md

Uso:
  .venv/bin/python scripts/copernicus/opensr_eval.py export
  .venv-opensr/bin/python scripts/copernicus/opensr_eval.py run
  .venv/bin/python scripts/copernicus/opensr_eval.py score
"""

import os
import sys
import glob
import json
import time

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(os.path.dirname(SCRIPT_DIR))
CACHE = os.path.join(BASE_DIR, "data", "st3lla_sr", "eval", "cache")
MODEL_DIR = os.path.join(BASE_DIR, "data", "st3lla_sr", "opensr_models", "SEN2SRLite_RGBN_x4")
PAIRS = [(2023, 2020), (2020, 2017), (2023, 2017)]
RIBERA = ["castrillo_vega", "fuentecen", "fuentelisendo", "haza_hillside", "la_horra", "pedrosa_duero", "roa_duero"]


def export():
    sys.path.insert(0, SCRIPT_DIR)
    import numpy as np
    from PIL import Image
    from evaluate import prepare, pixel_size_m, shift_stack, HR, LR
    from b24_obras_gate import stac_item
    from fix_colors_and_center_madring import read_s2_band_clean
    for s in RIBERA:
        for t, a in PAIRS:
            out = os.path.join(CACHE, f"{s}_{t}_{a}_s2nativo.npy")
            if os.path.exists(out):
                continue
            prep = prepare(s, t, a)
            n = int(round(HR * pixel_size_m(prep["bbox"], HR) / 10.0))
            it = stac_item(prep["meta"]["s2_objetivo"])
            bands = [read_s2_band_clean(it["assets"][k]["href"], prep["bbox"], it["properties"]["datetime"][:10], (n, n),
                                        "EPSG:32630", Image.BICUBIC) for k in ("red", "green", "blue", "nir")]
            dy, dx = prep["shifts"]["objetivo"]
            cube = shift_stack(np.stack(bands, -1), dy * n / LR, dx * n / LR).astype(np.float32)
            np.save(out, cube)
            print(f"{s} {t}/{a}: {n}×{n} px a 10 m", flush=True)


def run():
    import numpy as np
    import torch
    import mlstac
    dev = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
    try:
        model = mlstac.load(MODEL_DIR).compiled_model(device=dev)
    except Exception:
        dev = torch.device("cpu")
        model = mlstac.load(MODEL_DIR).compiled_model(device=dev)
    for f in sorted(glob.glob(os.path.join(CACHE, "*_s2nativo.npy"))):
        out = f.replace("_s2nativo.npy", "_sen2sr.npy")
        x = np.load(f).transpose(2, 0, 1)
        n, T, k = x.shape[1], 128, 4  # el modelo trabaja en ventanas de 128 px a 10 m → 512 px a 2,5 m
        acc = np.zeros((4, n * k, n * k), np.float32)
        cnt = np.zeros((1, n * k, n * k), np.float32)
        for r0 in sorted({0, n - T}):
            for c0 in sorted({0, n - T}):
                X = torch.nan_to_num(torch.from_numpy(x[:, r0:r0 + T, c0:c0 + T].copy()).float().to(dev))
                with torch.no_grad():
                    y = model(X[None]).squeeze(0).cpu().numpy()
                acc[:, r0 * k:(r0 + T) * k, c0 * k:(c0 + T) * k] += y
                cnt[:, r0 * k:(r0 + T) * k, c0 * k:(c0 + T) * k] += 1
        y = (acc / cnt).transpose(1, 2, 0)
        np.save(out, y.astype(np.float32))
        print(os.path.basename(out), y.shape, f"({dev})", flush=True)


def score():
    sys.path.insert(0, SCRIPT_DIR)
    import numpy as np
    from PIL import Image
    from evaluate import prepare, score_image, resize, log, git_hash, EVAL_DIR, HR, _sisr_model, PUBLISHED_SISR_BOOST
    from st3lla_sequential_pipeline import infer_sisr
    from fix_colors_and_center_madring import natural_daylight_rgb
    model, _ = _sisr_model()
    rows = []
    for s in RIBERA:
        for t, a in PAIRS:
            f = os.path.join(CACHE, f"{s}_{t}_{a}_sen2sr.npy")
            if not os.path.exists(f):
                continue
            prep = prepare(s, t, a)
            nat = np.load(os.path.join(CACHE, f"{s}_{t}_{a}_s2nativo.npy"))
            sr = np.load(f)
            ref = prep["anchor_lr"]  # mismo dominio de color que el resto de métodos (PNOA ancla, nunca la verdad)
            outs = {
                "bicubica_128": np.clip(resize(prep["tc_tgt"], HR, Image.BICUBIC), 0, 1),
                "bicubica_10m_nativa": np.clip(resize(natural_daylight_rgb(nat, ref), HR, Image.BICUBIC), 0, 1),
                "sisr_st3lla": infer_sisr(model, prep["tc_tgt"], prep["c_tgt"][..., 3], crisp_boost=PUBLISHED_SISR_BOOST),
                "sen2sr_lite": np.clip(resize(natural_daylight_rgb(sr, ref), HR, Image.BICUBIC), 0, 1),
                "pnoa_ancla": prep["anchor_hr"],
            }
            row = {"sitio": s, "verdad": t, "ancla": a}
            for name, img in outs.items():
                r, _ = score_image(img, prep, with_frc=True)
                row[name] = {k: r[k] for k in ("psnr_y", "ssim_y", "psnr_y_cambio", "res_efectiva_m_frc0143", "res_efectiva_m_frc050")}
            if s == "fuentecen" and (t, a) == (2023, 2020):
                d = os.path.join(EVAL_DIR, "fuentecen_2023_vs_ancla2020")
                Image.fromarray((outs["sen2sr_lite"] * 255).astype(np.uint8)).save(os.path.join(d, "sen2sr_lite.jpg"), quality=92)
            rows.append(row)
            log(f"   {s:15s} {t}/{a} · bic {row['bicubica_10m_nativa']['psnr_y']} · SEN2SR {row['sen2sr_lite']['psnr_y']} "
                f"({row['sen2sr_lite']['res_efectiva_m_frc0143']} m) · SISR {row['sisr_st3lla']['psnr_y']}")
    names = ["bicubica_128", "bicubica_10m_nativa", "sisr_st3lla", "sen2sr_lite", "pnoa_ancla"]
    lab = {"bicubica_128": "Bicúbica (rejilla 128 del banco)", "bicubica_10m_nativa": "Bicúbica desde 10 m nativos",
           "sisr_st3lla": "SISR ST3LLA (publicada)", "sen2sr_lite": "**SEN2SRLite RGBN ×4 (ESA OpenSR)**",
           "pnoa_ancla": "PNOA ancla (referencia, otra familia)"}

    def m(n, k):
        v = [r[n][k] for r in rows if r[n][k] is not None]
        return (round(float(np.mean(v)), 3) if "psnr" in k or "ssim" in k else round(float(np.median(v)), 1)) if v else None

    L = [f"# Banco externo: SEN2SRLite (ESA OpenSR) con el protocolo ST3LLA · {time.strftime('%Y-%m-%d %H:%M')}", "",
         f"{len(rows)} casos de la Ribera (7 pueblos × 3 pares PNOA). Verdad = PNOA de otro año. SEN2SR recibe Sentinel-2 a 10 m "
         "nativos (R, G, B, NIR) y devuelve 2,5 m; se colorea con la PNOA ancla igual que los demás métodos y se puntúa con el mismo "
         "cPSNR (desplazamiento y ganancia por método). Resolución efectiva: FRC (mediana; umbral 1/7 y 0,5). ", "",
         "| Método | PSNR-Y | SSIM-Y | PSNR zona con cambio | FRC 1/7 | FRC 0,5 |", "|---|---|---|---|---|---|"]
    for n in names:
        L.append(f"| {lab[n]} | {m(n, 'psnr_y')} | {m(n, 'ssim_y')} | {m(n, 'psnr_y_cambio')} | {m(n, 'res_efectiva_m_frc0143')} m | "
                 f"{m(n, 'res_efectiva_m_frc050')} m |")
    w = sum(r["sen2sr_lite"]["psnr_y"] > r["bicubica_10m_nativa"]["psnr_y"] for r in rows)
    L += ["", f"- SEN2SRLite supera a la bicúbica desde 10 m nativos en PSNR-Y en **{w}/{len(rows)}** casos.",
          f"- Generado con código `{git_hash()}`. Modelo: tacofoundation/sen2sr · SEN2SRLite/NonReference_RGBN_x4 (Hugging Face).", ""]
    with open(os.path.join(EVAL_DIR, "OPENSR.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    with open(os.path.join(EVAL_DIR, "opensr_resultados.json"), "w", encoding="utf-8") as fh:
        json.dump({"casos": rows}, fh, indent=2, ensure_ascii=False)
    print("\n".join(L))


if __name__ == "__main__":
    {"export": export, "run": run, "score": score}[sys.argv[1]]()
