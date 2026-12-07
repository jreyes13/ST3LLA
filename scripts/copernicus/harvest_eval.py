#!/usr/bin/env python3
"""
harvest_eval.py — Pilar 1b (B-05/B-06): ¿anticipa Sentinel-2 los kilos de uva de la D.O. Ribera del Duero?

Protocolo (fijado ANTES de mirar resultados; docs/00_VISION.md §4):
  · Kilos: data/st3lla_sr/ribera_harvests_oficiales.csv (fuente por año, B-06). Años 2017-2026 (no hay L2A de 2016
    en earth-search para la zona).
  · Zona: rectángulo de la Ribera burgalesa que contiene los 7 pueblos del banco (Roa, Pedrosa, La Horra, Castrillo de la
    Vega, Haza, Fuentelisendo, Fuentecén), ≈19×15 km, rejilla de 20 m (la de la SCL).
  · Para cada año y ventana (mayo, julio, agosto) se usan TODAS las escenas con <50 % de nubes; por píxel, mediana del
    NDVI de las observaciones despejadas (SCL 4-5). Nunca se rellena con valores fijos: si una ventana tiene menos del
    50 % de la máscara de viña observada, el año queda sin dato y se informa.
  · Reflectancia: se resta 1000 solo si la línea base es ≥ 04.00 y earth-search NO ha aplicado ya el desplazamiento
    (propiedad earthsearch:boa_offset_applied).
  · Máscara de viña (proxy fenológico, sin SIGPAC completo de la D.O.): mediana plurianual de NDVI en mayo < 0,40
    (descarta cereal y pinar), en julio entre 0,28 y 0,60 y en agosto entre 0,22 y 0,60 (descarta rastrojo, regadío y
    bosque). Se comprueba cuánta superficie de los 55 recintos SIGPAC de viñedo de Fuentecén cae dentro.
  · Validación dejando un año fuera (LOYO). Modelo PRINCIPAL pre-registrado: regresión lineal kilos ~ NDVI de julio
    (un solo predictor, n = 10). Secundarios: ridge con mayo+julio+agosto y las variables antiguas de la web. Se comparan
    con tres modelos triviales: media del resto de años, año anterior y tendencia lineal.

Uso:  .venv/bin/python scripts/copernicus/harvest_eval.py          (descarga con caché + informe)
      .venv/bin/python scripts/copernicus/harvest_eval.py --web    (además actualiza st3lla_master_data.json y bundle)
"""

import os
import sys
import csv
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
CSV_PATH = os.path.join(SR_DIR, "ribera_harvests_oficiales.csv")
STAC = "https://earth-search.aws.element84.com/v1/search"

ZONE = [-4.000, 41.610, -3.765, 41.752]  # lon/lat: los 7 pueblos del banco de la Ribera
EPSG = 32630                              # tesela 30TVM
RES = 20.0
YEARS = list(range(2017, 2027))
WINDOWS = {"mayo": ("05-01", "06-05"), "julio": ("06-25", "07-31"), "agosto": ("08-01", "08-31")}
MIN_COVER = 0.5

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


def grid():
    from rasterio.warp import transform_bounds
    x0, y0, x1, y1 = transform_bounds("EPSG:4326", f"EPSG:{EPSG}", *ZONE)
    x0, y0 = np.floor(x0 / RES) * RES, np.floor(y0 / RES) * RES
    x1, y1 = np.ceil(x1 / RES) * RES, np.ceil(y1 / RES) * RES
    return (x0, y0, x1, y1), (int(round((y1 - y0) / RES)), int(round((x1 - x0) / RES)))


def search(year, win):
    a, b = WINDOWS[win]
    body = {"collections": ["sentinel-2-l2a"], "bbox": ZONE, "datetime": f"{year}-{a}T00:00:00Z/{year}-{b}T23:59:59Z",
            "query": {"eo:cloud_cover": {"lt": 50}}, "limit": 50}
    for _ in range(4):
        try:
            r = requests.post(STAC, json=body, timeout=30)
            r.raise_for_status()
            feats = [f for f in r.json().get("features", []) if f["properties"].get("grid:code") == "MGRS-30TVM"]
            return sorted(feats, key=lambda f: f["properties"]["datetime"])
        except Exception:
            time.sleep(2)
    return []


def read_band(href, bounds, shape, resampling):
    import rasterio
    from rasterio.windows import from_bounds
    from rasterio.enums import Resampling
    with rasterio.open(href) as ds:
        win = from_bounds(*bounds, transform=ds.transform)
        return ds.read(1, window=win, out_shape=shape, resampling=getattr(Resampling, resampling), boundless=True,
                       fill_value=0).astype(np.float32)


def scene_ndvi(item, bounds, shape):
    p = item["properties"]
    A = item["assets"]
    with ThreadPoolExecutor(3) as ex:
        scl, red, nir = ex.map(lambda a: read_band(*a), [(A["scl"]["href"], bounds, shape, "nearest"),
                                                         (A["red"]["href"], bounds, shape, "average"),
                                                         (A["nir"]["href"], bounds, shape, "average")])
    if float(p.get("s2:processing_baseline", "0")) >= 4.0 and not p.get("earthsearch:boa_offset_applied", False):
        red, nir = red - 1000.0, nir - 1000.0
    red, nir = np.clip(red / 1e4, 0, 1), np.clip(nir / 1e4, 0, 1)
    ndvi = (nir - red) / (nir + red + 1e-6)
    ndvi[~np.isin(scl, (4, 5))] = np.nan
    return ndvi


def composite(year, win, bounds, shape):
    f = os.path.join(CACHE, f"cosechas_{year}_{win}.npz")
    if os.path.exists(f):
        z = np.load(f, allow_pickle=True)
        return z["ndvi"], list(z["ids"])
    items = search(year, win)
    stack, ids = [], []
    for it in items:
        try:
            stack.append(scene_ndvi(it, bounds, shape))
            ids.append(it["id"])
        except Exception as e:
            log(f"   ⚠️ {it['id']}: {e}")
    if stack:
        with np.errstate(all="ignore"):
            med = np.nanmedian(np.stack(stack), axis=0).astype(np.float32)
    else:
        med = np.full(shape, np.nan, np.float32)
    os.makedirs(CACHE, exist_ok=True)
    np.savez_compressed(f, ndvi=med, ids=np.array(ids))
    log(f"   {year} {win}: {len(ids)} escenas, {np.isfinite(med).mean():.0%} de la zona observada")
    return med, ids


def sigpac_mask(bounds, shape):
    """Rasteriza los 55 recintos SIGPAC de viñedo de Fuentecén a la rejilla (para comprobar la máscara)."""
    from rasterio.features import rasterize
    from rasterio.transform import from_bounds as tfb
    from rasterio.warp import transform_geom
    s = open(os.path.join(BASE_DIR, "data", "sigpac_vineyards.js"), encoding="utf-8").read()
    fc = json.loads(s[s.index("{"):s.rindex("}") + 1])
    geoms = [transform_geom("EPSG:4326", f"EPSG:{EPSG}", f["geometry"]) for f in fc["features"]]
    return rasterize([(g, 1) for g in geoms], out_shape=shape, transform=tfb(*bounds, shape[1], shape[0])).astype(bool)


def loyo(y, X=None, kind="ols", years=None, prev=None):
    n = len(y)
    pred = np.zeros(n)
    for i in range(n):
        tr = np.arange(n) != i
        if kind == "media":
            pred[i] = y[tr].mean()
        elif kind == "anterior":
            pred[i] = prev[i]
        elif kind == "tendencia":
            c = np.polyfit(years[tr], y[tr], 1)
            pred[i] = np.polyval(c, years[i])
        else:
            Xt, Xi = X[tr], X[i:i + 1]
            mu, sd = Xt.mean(0), Xt.std(0) + 1e-9
            Z, Zi = (Xt - mu) / sd, (Xi - mu) / sd
            lam = 0.0 if kind == "ols" else 1.0
            A = np.c_[np.ones(len(Z)), Z]
            R = lam * np.eye(A.shape[1])
            R[0, 0] = 0
            w = np.linalg.solve(A.T @ A + R, A.T @ y[tr])
            pred[i] = (np.c_[np.ones(1), Zi] @ w)[0]
    return pred


def metrics(y, p):
    e = p - y
    return {"mae_m_kg": round(float(np.mean(np.abs(e))), 2), "rmse_m_kg": round(float(np.sqrt(np.mean(e ** 2))), 2),
            "r2_loyo": round(float(1 - np.sum(e ** 2) / np.sum((y - y.mean()) ** 2)), 3),
            "mape_pct": round(float(np.mean(np.abs(e) / y) * 100), 1)}


def spearman(a, b):
    ra, rb = np.argsort(np.argsort(a)), np.argsort(np.argsort(b))
    return round(float(np.corrcoef(ra, rb)[0, 1]), 3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--web", action="store_true")
    args = ap.parse_args()

    rows = list(csv.DictReader(open(CSV_PATH, encoding="utf-8")))
    kilos = {int(r["año"]): int(r["kg_uva"]) / 1e6 for r in rows}
    fuente = {int(r["año"]): r for r in rows}
    bounds, shape = grid()
    log(f"Zona {ZONE} → {shape[1]}×{shape[0]} px a {RES:.0f} m")

    comp, ids = {}, {}
    for yr in YEARS:
        for w in WINDOWS:
            comp[(yr, w)], ids[(yr, w)] = composite(yr, w, bounds, shape)

    with np.errstate(all="ignore"):
        med = {w: np.nanmedian(np.stack([comp[(yr, w)] for yr in YEARS]), axis=0) for w in WINDOWS}
    vine = (med["mayo"] < 0.40) & (med["julio"] >= 0.28) & (med["julio"] <= 0.60) & \
           (med["agosto"] >= 0.22) & (med["agosto"] <= 0.60)
    sig = sigpac_mask(bounds, shape)
    recall = float(vine[sig].mean()) if sig.any() else None
    log(f"Máscara de viña: {vine.mean():.1%} de la zona ({vine.sum() * RES * RES / 1e4:.0f} ha); "
        f"recintos SIGPAC de Fuentecén dentro: {recall:.0%}" if recall is not None else "sin SIGPAC")

    feats, faltan = {}, []
    for yr in YEARS:
        for w in WINDOWS:
            v = comp[(yr, w)][vine]
            cov = float(np.isfinite(v).mean())
            feats[(yr, w)] = float(np.nanmean(v)) if cov >= MIN_COVER else None
            if cov < MIN_COVER:
                faltan.append(f"{yr} {w} ({cov:.0%} observado)")

    y = np.array([kilos[yr] for yr in YEARS])
    yrs = np.array(YEARS, float)
    prev = np.array([kilos.get(yr - 1, np.nan) for yr in YEARS])
    res = {}
    res["media"] = loyo(y, kind="media")
    res["anterior"] = loyo(y, kind="anterior", prev=prev)
    res["tendencia"] = loyo(y, kind="tendencia", years=yrs)

    def X_of(cols):
        X = np.array([[feats[(yr, c)] if feats[(yr, c)] is not None else np.nan for c in cols] for yr in YEARS], float)
        return X

    principal_ok = not np.isnan(X_of(["julio"])).any()
    if principal_ok:
        res["ndvi_julio"] = loyo(y, X_of(["julio"]), "ols")
    for w in ("mayo", "agosto"):
        if not np.isnan(X_of([w])).any():
            res[f"ndvi_{w}"] = loyo(y, X_of([w]), "ols")
    X3 = X_of(list(WINDOWS))
    if not np.isnan(X3).any():
        res["ridge_3_ventanas"] = loyo(y, X3, "ridge")

    # Variables antiguas de la web (una sola escena por ventana en 4×4 km, con valores por defecto si faltaba escena)
    master = json.load(open(os.path.join(SR_DIR, "st3lla_master_data.json"), encoding="utf-8"))
    old = {v["year"]: v for v in master.get("ribera_harvest_correlation", {}).get("vintages", [])}
    if all(yr in old for yr in YEARS):
        Xo = np.array([[old[yr]["s2_may_msavi2"], old[yr]["s2_jul_msavi2"], old[yr]["s2_sep_ndre"], old[yr]["s2_sep_ndwi"]]
                       for yr in YEARS])
        res["antiguo_web_4_variables"] = loyo(y, Xo, "ridge")

    M = {k: metrics(y, p) for k, p in res.items()}
    base = min(("media", "anterior", "tendencia"), key=lambda k: M[k]["mae_m_kg"])
    rho = {w: spearman([feats[(yr, w)] for yr in YEARS], y) for w in WINDOWS
           if all(feats[(yr, w)] is not None for yr in YEARS)}

    lab = {"media": "Trivial: media del resto de años", "anterior": "Trivial: igual que el año anterior",
           "tendencia": "Trivial: tendencia lineal", "ndvi_julio": "**Principal: NDVI de julio (lineal)**",
           "ndvi_mayo": "NDVI de mayo (lineal)", "ndvi_agosto": "NDVI de agosto (lineal)",
           "ridge_3_ventanas": "Ridge mayo + julio + agosto", "antiguo_web_4_variables": "Modelo antiguo de la web (4 variables, 1 escena)"}
    L = [f"# Pilar 1b · Cosechas D.O. Ribera del Duero vs Sentinel-2 · {time.strftime('%Y-%m-%d %H:%M')}", "",
         "Validación dejando un año fuera (LOYO), 2017-2026 (n = 10). Kilos: `data/st3lla_sr/ribera_harvests_oficiales.csv` "
         "(Consejo Regulador; 2026 provisional, citado por la prensa). Modelo principal fijado antes de ver resultados: "
         "kilos ~ NDVI de julio sobre la máscara de viña.", "",
         f"- Zona: {ZONE} (≈19×15 km, 7 pueblos), rejilla de {RES:.0f} m. Máscara de viña (proxy fenológico): "
         f"{vine.sum() * RES * RES / 1e4:.0f} ha; recintos SIGPAC de viñedo de Fuentecén dentro de la máscara: "
         f"{recall:.0%}." if recall is not None else "", f"- Ventanas sin dato suficiente: {', '.join(faltan) or 'ninguna'}.", "",
         "| Modelo | MAE (M kg) | RMSE | R² LOYO | MAPE |", "|---|---|---|---|---|"]
    for k in res:
        m = M[k]
        L.append(f"| {lab.get(k, k)} | {m['mae_m_kg']} | {m['rmse_m_kg']} | {m['r2_loyo']} | {m['mape_pct']} % |")
    L += ["", "| Año | Kilos (M) | NDVI mayo | NDVI julio | NDVI agosto | Predicción principal | Escenas (may/jul/ago) |",
          "|---|---|---|---|---|---|---|"]
    for i, yr in enumerate(YEARS):
        f3 = [feats[(yr, w)] for w in WINDOWS]
        pp = round(float(res["ndvi_julio"][i]), 1) if "ndvi_julio" in res else "—"
        L.append(f"| {yr} | {kilos[yr]:.2f} | " + " | ".join("—" if v is None else f"{v:.3f}" for v in f3) +
                 f" | {pp} | {'/'.join(str(len(ids[(yr, w)])) for w in WINDOWS)} |")
    verdict = ("supera" if "ndvi_julio" in M and M["ndvi_julio"]["mae_m_kg"] < M[base]["mae_m_kg"] else "NO supera")
    L += ["", f"- Correlación de rangos (Spearman) NDVI vs kilos: " + ", ".join(f"{w} {r}" for w, r in rho.items()) + ".",
          f"- El mejor modelo trivial es «{lab[base]}» (MAE {M[base]['mae_m_kg']} M kg). El modelo principal {verdict} a ese "
          "modelo trivial." if "ndvi_julio" in M else "- El modelo principal no se pudo evaluar (faltan ventanas).",
          "- Limitaciones: 10 años; la máscara de viña es un proxy (no SIGPAC de toda la D.O.); la zona cubre una parte de la "
          "D.O. (que se extiende por Burgos, Valladolid, Soria y Segovia).",
          f"- Código `{git_hash()}`.", ""]
    with open(os.path.join(EVAL_DIR, "COSECHAS.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    out = {"protocolo": "LOYO 2017-2026; principal = OLS kilos ~ NDVI julio en máscara de viña", "zona": ZONE,
           "mascara_viña_ha": round(float(vine.sum() * RES * RES / 1e4)), "sigpac_fuentecen_en_mascara": recall,
           "metricas": M, "mejor_trivial": base, "spearman": rho, "faltan": faltan,
           "años": [{"año": yr, "kilos_m": kilos[yr], "fuente": fuente[yr]["fuente"], "fuente_url": fuente[yr]["fuente_url"],
                     "estado": fuente[yr]["estado"], **{f"ndvi_{w}": feats[(yr, w)] for w in WINDOWS},
                     "escenas": {w: ids[(yr, w)] for w in WINDOWS},
                     **{f"pred_{k}": round(float(res[k][i]), 2) for k in res}} for i, yr in enumerate(YEARS)]}
    with open(os.path.join(EVAL_DIR, "cosechas_resultados.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
    print("\n".join(L))
    if args.web:
        update_web(master, out)


def update_web(master, out):
    sys.path.insert(0, SCRIPT_DIR)
    M = out["metricas"]
    p = M.get("ndvi_julio", {})
    b = M[out["mejor_trivial"]]
    master["ribera_harvest_correlation"] = {
        "source": "Consejo Regulador D.O.P. Ribera del Duero (Informe Vendimia 2025; 2026 provisional vía prensa)",
        "protocol_es": "Validación dejando un año fuera (2017-2026). NDVI mediano de todas las escenas despejadas sobre una "
                       "máscara de viña en 7 pueblos de la Ribera burgalesa. Comparado con modelos triviales.",
        "metrics": {"years_analyzed": len(out["años"]), "loocv_r2": p.get("r2_loyo"), "loocv_mae_million_kg": p.get("mae_m_kg"),
                    "loocv_mape_pct": p.get("mape_pct"), "best_trivial": out["mejor_trivial"],
                    "best_trivial_mae_million_kg": b["mae_m_kg"], "all": M, "spearman": out["spearman"],
                    "vine_mask_ha": out["mascara_viña_ha"], "model_features": "NDVI de julio (1 predictor)"},
        "vintages": [{"year": a["año"], "official_m_kg": round(a["kilos_m"], 2), "status": a["estado"], "source_url": a["fuente_url"],
                      "s2_may_ndvi": a["ndvi_mayo"], "s2_jul_ndvi": a["ndvi_julio"], "s2_aug_ndvi": a["ndvi_agosto"],
                      "loocv_predicted_m_kg": a.get("pred_ndvi_julio"), "trivial_predicted_m_kg": a.get(f"pred_{out['mejor_trivial']}")}
                     for a in out["años"]],
    }
    from st3lla_sequential_pipeline import save_master_and_bundle
    save_master_and_bundle(master)
    log("Web: ribera_harvest_correlation actualizado (master + bundle)")


if __name__ == "__main__":
    main()
