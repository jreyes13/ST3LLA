#!/usr/bin/env python3
"""
coffee_eval.py — Pilar 3 (B-10, primer paso): pérdida de bosque en zonas cafeteras con Sentinel-2 a resolución nativa,
validada contra Hansen Global Forest Change (GFC-2024-v1.12). Sin super-resolución y sin imágenes sintéticas.

Protocolo (fijado ANTES de ver resultados; docs/00_VISION.md §4):
  · Sitios y estación seca: los tres del anexo (BRA Rondônia, VNM Đắk Lắk, HND Olancho), bbox de st3lla_master_data.json.
  · Corte EUDR: 31-12-2020. Antes = estación seca de 2020; después = estación seca de 2024 (último año de Hansen v1.12).
  · Rejilla: la de Hansen (0,00025° ≈ 28 m). Por píxel, mediana de las observaciones despejadas (SCL 4-5) de hasta 15
    escenas con < 60 % de nubes por ventana.
  · Dominio evaluado: bosque a finales de 2020 según Hansen (treecover2000 ≥ 30 % y sin pérdida 2001-2020).
  · Predicción: pérdida si ΔNBR (2024 − 2020) < −0,15 (umbral fijo, no ajustado). Verdad: Hansen lossyear 21-24.
  · Métricas: precisión, exhaustividad (recall), F1 e IoU. La curva con otros umbrales se informa, no se usa para elegir.
  · Limitación: Hansen es otro producto satelital (Landsat), no verdad de campo; mide pérdida de cubierta arbórea, no café.

Uso: .venv/bin/python scripts/copernicus/coffee_eval.py [--web]
"""

import os
import sys
import json
import time
import argparse
import subprocess
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import requests

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(os.path.dirname(SCRIPT_DIR))
SR_DIR = os.path.join(BASE_DIR, "data", "st3lla_sr")
EVAL_DIR = os.path.join(SR_DIR, "eval")
CACHE = os.path.join(EVAL_DIR, "cache")
TILES = os.path.join(SR_DIR, "tiles")
STAC = "https://earth-search.aws.element84.com/v1/search"
GFC = "https://storage.googleapis.com/earthenginepartners-hansen/GFC-2024-v1.12/Hansen_GFC-2024-v1.12_{layer}_{tile}.tif"
THR = -0.15
SEASON = {"BRA": ("06-01", "09-30"), "VNM": ("01-01", "04-30"), "HND": ("02-01", "04-30")}
YEARS = (2020, 2024)
MAX_SCENES = 15

os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
os.environ.setdefault("CPL_VSIL_CURL_ALLOWED_EXTENSIONS", ".tif")
os.environ.setdefault("AWS_NO_SIGN_REQUEST", "YES")


def log(m):
    print(f"[{time.strftime('%H:%M:%S')}] {m}", flush=True)


def git_hash():
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=BASE_DIR, text=True).strip()
    except Exception:
        return "?"


def gfc_tile(lat, lon):
    import math
    la = math.ceil(lat / 10) * 10
    lo = math.floor(lon / 10) * 10
    return f"{abs(la):02d}{'N' if la >= 0 else 'S'}_{abs(lo):03d}{'E' if lo >= 0 else 'W'}"


def grid(bbox):
    from rasterio.transform import from_origin
    r = 0.00025
    x0, y1 = np.floor(bbox[0] / r) * r, np.ceil(bbox[3] / r) * r
    w, h = int(round((np.ceil(bbox[2] / r) * r - x0) / r)), int(round((y1 - np.floor(bbox[1] / r) * r) / r))
    return from_origin(x0, y1, r, r), (h, w)


def read_hansen(layer, bbox, transform, shape):
    import rasterio
    from rasterio.windows import Window
    t = gfc_tile(bbox[3], bbox[0])
    with rasterio.open("/vsicurl/" + GFC.format(layer=layer, tile=t)) as ds:
        col = int(round((transform.c - ds.transform.c) / ds.transform.a))
        row = int(round((transform.f - ds.transform.f) / ds.transform.e))
        return ds.read(1, window=Window(col, row, shape[1], shape[0]), boundless=True, fill_value=0)


def search(bbox, year, season):
    a, b = season
    body = {"collections": ["sentinel-2-l2a"], "bbox": bbox, "datetime": f"{year}-{a}T00:00:00Z/{year}-{b}T23:59:59Z",
            "query": {"eo:cloud_cover": {"lt": 60}}, "limit": 100}
    for _ in range(4):
        try:
            r = requests.post(STAC, json=body, timeout=30)
            r.raise_for_status()
            f = r.json().get("features", [])
            return sorted(f, key=lambda x: x["properties"]["eo:cloud_cover"])[:MAX_SCENES]
        except Exception:
            time.sleep(3)
    return []


def warp_band(href, transform, shape, nearest=False):
    import rasterio
    from rasterio.vrt import WarpedVRT
    from rasterio.enums import Resampling
    with rasterio.open(href) as src:
        with WarpedVRT(src, crs="EPSG:4326", transform=transform, width=shape[1], height=shape[0],
                       resampling=Resampling.nearest if nearest else Resampling.average, nodata=0) as vrt:
            return vrt.read(1).astype(np.float32)


def scene(item, transform, shape):
    p, A = item["properties"], item["assets"]
    keys = ["scl", "red", "green", "blue", "nir", "swir22"]
    with ThreadPoolExecutor(6) as ex:
        arr = dict(zip(keys, ex.map(lambda k: warp_band(A[k]["href"], transform, shape, k == "scl"), keys)))
    off = 1000.0 if float(p.get("s2:processing_baseline", "0")) >= 4.0 and not p.get("earthsearch:boa_offset_applied", False) else 0.0
    ok = np.isin(arr["scl"], (4, 5))
    out = {}
    for k in keys[1:]:
        v = np.clip((arr[k] - off) / 1e4, 0, 1)
        v[~ok] = np.nan
        out[k] = v
    return out


def composite(code, bbox, year, transform, shape):
    f = os.path.join(CACHE, f"cafe_{code}_{year}.npz")
    if os.path.exists(f):
        z = np.load(f)
        return {k: z[k] for k in z.files if k != "n"}, int(z["n"])
    items = search(bbox, year, SEASON[code])
    stacks = {k: [] for k in ("red", "green", "blue", "nir", "swir22")}
    n = 0
    for it in items:
        try:
            s = scene(it, transform, shape)
            for k in stacks:
                stacks[k].append(s[k])
            n += 1
        except Exception as e:
            log(f"   ⚠️ {it['id']}: {e}")
    with np.errstate(all="ignore"):
        comp = {k: np.nanmedian(np.stack(v), 0).astype(np.float32) if v else np.full(shape, np.nan, np.float32)
                for k, v in stacks.items()}
    os.makedirs(CACHE, exist_ok=True)
    np.savez_compressed(f, n=n, **comp)
    log(f"   {code} {year}: {n} escenas, {np.isfinite(comp['nir']).mean():.0%} observado")
    return comp, n


def truecolor(c):
    from PIL import Image
    rgb = np.dstack([c["red"], c["green"], c["blue"]])
    rgb = np.nan_to_num(rgb, nan=0.0)
    rgb = np.clip(rgb / 0.18, 0, 1) ** (1 / 1.6)
    return Image.fromarray((rgb * 255).astype(np.uint8))


def scores(pred, truth, dom):
    p, t = pred & dom, truth & dom
    tp, fp, fn = int((p & t).sum()), int((p & ~t).sum()), int((~p & t).sum())
    prec = tp / (tp + fp) if tp + fp else None
    rec = tp / (tp + fn) if tp + fn else None
    f1 = 2 * prec * rec / (prec + rec) if prec and rec else 0.0
    return {"precision": None if prec is None else round(prec, 3), "recall": None if rec is None else round(rec, 3),
            "f1": round(f1, 3), "iou": round(tp / (tp + fp + fn), 3) if tp + fp + fn else None, "tp": tp, "fp": fp, "fn": fn}


def main():
    from PIL import Image
    ap = argparse.ArgumentParser()
    ap.add_argument("--web", action="store_true")
    args = ap.parse_args()
    master = json.load(open(os.path.join(SR_DIR, "st3lla_master_data.json"), encoding="utf-8"))
    sites = master["coffee_deforestation_annex"]
    res, L = [], [f"# Pilar 3 · Pérdida de bosque en zonas cafeteras: Sentinel-2 vs Hansen GFC · {time.strftime('%Y-%m-%d %H:%M')}", "",
                  "Antes = estación seca de 2020 (corte EUDR 31-12-2020); después = estación seca de 2024. Dominio: bosque a "
                  "finales de 2020 según Hansen (cobertura arbórea 2000 ≥ 30 %, sin pérdida 2001-2020). Predicción fija: "
                  f"ΔNBR < {THR}. Verdad: pérdida Hansen 2021-2024 (GFC-2024-v1.12). Rejilla de Hansen (≈ 28 m).", "",
                  "| Sitio | Escenas 2020/2024 | Observado (ambos años) | Bosque 2020 (ha) | Pérdida Hansen 21-24 (ha) | Pérdida S2 (ha) | Precisión | Recall | F1 | IoU |",
                  "|---|---|---|---|---|---|---|---|---|---|"]
    for c in sites:
        code, bbox = c["code"], c["bbox"]
        transform, shape = grid(bbox)
        log(f"{code}: {shape[1]}×{shape[0]} px")
        tc = read_hansen("treecover2000", bbox, transform, shape)
        ly = read_hansen("lossyear", bbox, transform, shape)
        forest20 = (tc >= 30) & ~((ly >= 1) & (ly <= 20))
        truth = (ly >= 21) & (ly <= 24)
        comp = {}
        nsc = {}
        for y in YEARS:
            comp[y], nsc[y] = composite(code, bbox, y, transform, shape)
        nbr = {y: (comp[y]["nir"] - comp[y]["swir22"]) / (comp[y]["nir"] + comp[y]["swir22"] + 1e-6) for y in YEARS}
        d = nbr[2024] - nbr[2020]
        obs = np.isfinite(d)
        dom = forest20 & obs
        pred = np.nan_to_num(d, nan=0.0) < THR
        s = scores(pred, truth, dom)
        curve = {str(t): scores(np.nan_to_num(d, nan=0.0) < t, truth, dom)["f1"] for t in (-0.05, -0.10, -0.15, -0.20, -0.30)}
        pix_ha = (0.00025 * 111320) * (0.00025 * 111320 * np.cos(np.radians(np.mean(bbox[1::2])))) / 1e4
        row = {"code": code, "scenes": nsc, "observed_pct": round(float(obs.mean()) * 100, 1),
               "forest2020_ha": round(float(forest20.sum() * pix_ha)), "hansen_loss_ha": round(float((truth & forest20).sum() * pix_ha)),
               "hansen_loss_observed_ha": round(float((truth & dom).sum() * pix_ha)),
               "s2_loss_ha": round(float((pred & dom).sum() * pix_ha)), **s, "f1_por_umbral": curve}
        res.append(row)
        L.append(f"| {code} | {nsc[2020]}/{nsc[2024]} | {row['observed_pct']} % | {row['forest2020_ha']} | {row['hansen_loss_ha']} | "
                 f"{row['s2_loss_ha']} | {s['precision']} | {s['recall']} | {s['f1']} | {s['iou']} |")
        # Imágenes reales para el Estudio: S2 2020, S2 2024 y comparación detección/Hansen
        key = c["key"]
        size = (720, int(720 * shape[0] / shape[1]))
        truecolor(comp[2020]).resize(size, Image.BICUBIC).save(os.path.join(TILES, f"{key}_s2_2020.jpg"), quality=90)
        truecolor(comp[2024]).resize(size, Image.BICUBIC).save(os.path.join(TILES, f"{key}_s2_2024.jpg"), quality=90)
        base = np.array(truecolor(comp[2024])).astype(np.float32) * 0.55
        ov = base.copy()
        tp, fp, fn = pred & truth & dom, pred & ~truth & dom, ~pred & truth & dom
        ov[tp] = [40, 220, 90]
        ov[fp] = [235, 60, 200]
        ov[fn] = [250, 200, 40]
        Image.fromarray(ov.clip(0, 255).astype(np.uint8)).resize(size, Image.NEAREST).save(
            os.path.join(TILES, f"{key}_deteccion_vs_hansen.jpg"), quality=90)
        row["tiles"] = {"s2_2020": f"data/st3lla_sr/tiles/{key}_s2_2020.jpg", "s2_2024": f"data/st3lla_sr/tiles/{key}_s2_2024.jpg",
                        "deteccion": f"data/st3lla_sr/tiles/{key}_deteccion_vs_hansen.jpg"}
    L += ["", "Colores de la imagen de detección: verde = acierto (S2 y Hansen ven pérdida), magenta = solo S2, amarillo = solo Hansen.",
          f"F1 con otros umbrales (informativo, no se usa para elegir): " +
          "; ".join(f"{r['code']} " + ", ".join(f"{k}: {v}" for k, v in r["f1_por_umbral"].items()) for r in res) + ".",
          "- Hansen detecta pérdida de cubierta arbórea con Landsat; no distingue café de pasto u otros cultivos ni es verdad de campo.",
          "- Pendiente (B-10): radar Sentinel-1 para las zonas nubosas y validación con MapBiomas en Brasil.",
          f"- Código `{git_hash()}`.", ""]
    with open(os.path.join(EVAL_DIR, "CAFE.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    with open(os.path.join(EVAL_DIR, "cafe_resultados.json"), "w", encoding="utf-8") as fh:
        json.dump({"umbral_dnbr": THR, "sitios": res}, fh, indent=2, ensure_ascii=False)
    print("\n".join(L))
    if args.web:
        sys.path.insert(0, SCRIPT_DIR)
        from st3lla_sequential_pipeline import save_master_and_bundle
        byc = {r["code"]: r for r in res}
        for c in master["coffee_deforestation_annex"]:
            r = byc.get(c["code"])
            if r:
                c["hansen_eval"] = {k: r[k] for k in ("scenes", "observed_pct", "forest2020_ha", "hansen_loss_ha", "s2_loss_ha",
                                                      "precision", "recall", "f1", "iou")}
                c.update({"s2_2020": r["tiles"]["s2_2020"], "s2_2024": r["tiles"]["s2_2024"], "deteccion_vs_hansen": r["tiles"]["deteccion"]})
        save_master_and_bundle(master)


if __name__ == "__main__":
    main()
