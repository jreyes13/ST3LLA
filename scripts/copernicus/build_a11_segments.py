#!/usr/bin/env python3
"""
build_a11_segments.py — Pilar 2 (B-08): catálogo de tramos de la Autovía del Duero (A-11), de Soria a Portugal.

Fuentes:
  · Estado, longitud y año de apertura de cada tramo: tabla «Tramos» de es.wikipedia «Autovía del Duero»
    (oldid 175319439, leída el 2026-12-07) y prensa para las aperturas de 2026 (ver FUENTES).
  · Trazado: OpenStreetMap (Overpass): en servicio (highway=motorway/trunk), en obras (highway=construction) y
    proyectado (highway=proposed), es decir, lo mismo que dibuja la capa Humanitaria de OSM. © colaboradores de OSM, ODbL.
    Comprobado el 2026-12-07: OSM no tiene ningún tramo proyectado de la A-11 (solo la VA-30 «en estudio»), así que
    los tramos en proyecto se dibujan como recta entre extremos y se marcan como aproximados.
  · Vuelos disponibles por tramo: se MIDE la cobertura de cada capa del WMS pnoa-historico del IGN sobre la ventana
    del tramo (fracción de píxeles con imagen). Solo se ofrecen los vuelos con cobertura ≥ 90 %. En Castilla y León
    el PNOA vuela cada 3 años (2014, 2017, 2020, 2023), por eso «el año anterior a la obra» no siempre existe.
    Caché: data/st3lla_sr/a11_cobertura_pnoa.json (se rehace con --cobertura).
  · Extremos de cada tramo: Nominatim (data/st3lla_sr/a11_geocodificado.json). Las ventanas son APROXIMADAS: se toman
    los puntos del trazado OSM más cercanos a la recta entre los dos extremos.

Salida: data/st3lla_sr/a11_segmentos.json y data/st3lla_sr/a11_trazado.js (window.ST3LLA_A11 para el Estudio).
Uso: .venv/bin/python scripts/copernicus/build_a11_segments.py [ruta_overpass.json] [--cobertura]
"""

import os
import sys
import json
import math
import time
import urllib.request
import urllib.parse
from concurrent.futures import ThreadPoolExecutor

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SR = os.path.join(BASE, "data", "st3lla_sr")
WIKI = "https://es.wikipedia.org/w/index.php?title=Autov%C3%ADa_del_Duero&oldid=175319439"
FUENTES = {
    "wiki": WIKI,
    "castrillo_2026": "https://www.diariodecastillayleon.es/burgos/260622/107529/a11-extiende-burgos-apertura-nuevo-tramo-aranda-castrillo.html",
    "osm_hot": "https://wiki.openstreetmap.org/wiki/Humanitarian_map_style",
    "tudela_quintanilla_2026": "https://www.elespanol.com/castilla-y-leon/region/valladolid/20260821/puente-inaugura-nuevos-kilometros-a-11-tudela-duero-quintanilla-provincia-valladolid/1003744359259_0.html",
}

# (id, nombre, desde, hasta, km, estado, apertura, fuentes)
# estado: servicio | obras | proyecto. apertura: año (int) o texto de previsión.
TRAMOS = [
    ("so_rabanos_mallona", "Los Rábanos – La Mallona (Soria)", "Los Rábanos, Soria", "La Mallona, Soria", 20.6, "proyecto", None, ["wiki"]),
    ("so_mallona_ventanueva", "La Mallona – Venta Nueva", "La Mallona, Soria", "Venta Nueva, Soria", 5.9, "servicio", 2019, ["wiki"]),
    ("so_ventanueva_santiuste", "Venta Nueva – Santiuste", "Venta Nueva, Soria", "Santiuste, Soria", 16.0, "servicio", 2022, ["wiki"]),
    ("so_santiuste_burgo", "Santiuste – El Burgo de Osma Este", "Santiuste, Soria", "El Burgo de Osma, Soria", 8.5, "servicio", 2019, ["wiki"]),
    ("so_burgo_sanesteban", "El Burgo de Osma – San Esteban de Gormaz", "El Burgo de Osma, Soria", "San Esteban de Gormaz, Soria", 9.2, "servicio", 2023, ["wiki"]),
    ("so_sanesteban_langa", "San Esteban de Gormaz – Langa de Duero", "San Esteban de Gormaz, Soria", "Langa de Duero, Soria", 12.8, "servicio", 2020, ["wiki"]),
    ("so_langa_aranda", "Langa de Duero – Aranda de Duero Este", "Langa de Duero, Soria", "Aranda de Duero, Burgos", 22.3, "obras", "prevista 2028-2029", ["wiki"]),
    ("bu_variante_aranda", "Variante de Aranda de Duero", "Aranda de Duero, Burgos", "Castrillo de la Vega, Burgos", 13.7, "servicio", 2015, ["wiki"]),
    ("bu_castrillo_2026", "Variante de Aranda – Castrillo de la Vega (2,4 km)", "Castrillo de la Vega, Burgos", "Castrillo de la Vega, Burgos", 2.4, "servicio", 2026, ["wiki", "castrillo_2026"]),
    ("bu_castrillo_quintanilla", "Castrillo de la Vega – Quintanilla de Arriba", "Castrillo de la Vega, Burgos", "Quintanilla de Arriba, Valladolid", 39.8, "proyecto", None, ["wiki"]),
    ("va_quintanilla_sanbernardo", "Quintanilla de Arriba – San Bernardo", "Quintanilla de Arriba, Valladolid", "San Bernardo, Valladolid", 4.0, "obras", "prevista finales de 2026", ["wiki", "tudela_quintanilla_2026"]),
    ("va_sanbernardo_olivares", "San Bernardo – Olivares de Duero", "San Bernardo, Valladolid", "Olivares de Duero, Valladolid", 10.5, "servicio", 2026, ["wiki", "tudela_quintanilla_2026"]),
    ("va_olivares_tudela", "Olivares de Duero – Tudela de Duero", "Olivares de Duero, Valladolid", "Tudela de Duero, Valladolid", 20.2, "servicio", 2026, ["wiki", "tudela_quintanilla_2026"]),
    ("va_tudela_cisterniga", "Tudela de Duero – La Cistérniga (desdoblada en 2002)", "Tudela de Duero, Valladolid", "La Cistérniga, Valladolid", 10.7, "servicio", 2002, ["wiki"]),
    ("va_ronda_sur", "Ronda Exterior Sur de Valladolid (VA-30)", "La Cistérniga, Valladolid", "Arroyo de la Encomienda, Valladolid", 9.5, "servicio", 2010, ["wiki"]),
    ("va_arroyo_tordesillas", "Arroyo de la Encomienda – Tordesillas (con la A-62)", "Arroyo de la Encomienda, Valladolid", "Tordesillas, Valladolid", 25.5, "servicio", 1989, ["wiki"]),
    ("va_tordesillas_villaester", "Tordesillas – Villaester", "Tordesillas, Valladolid", "Villaester, Valladolid", 16.9, "servicio", 2003, ["wiki"]),
    ("za_villaester_toro", "Villaester – Toro", "Villaester, Valladolid", "Toro, Zamora", 14.7, "servicio", 2004, ["wiki"]),
    ("za_toro_zamora", "Toro – Zamora Este", "Toro, Zamora", "Zamora, Zamora", 32.3, "servicio", 2005, ["wiki"]),
    ("za_ronda_norte", "Zamora Este – Ronda Norte de Zamora", "Zamora, Zamora", "Zamora, Zamora", 11.1, "servicio", 2010, ["wiki"]),
    ("za_zamora_ricobayo", "Zamora – Ricobayo", "Zamora, Zamora", "Ricobayo, Zamora", 17.2, "proyecto", None, ["wiki"]),
    ("za_ricobayo_fonfria", "Ricobayo – Fonfría", "Ricobayo, Zamora", "Fonfría, Zamora", 16.3, "proyecto", None, ["wiki"]),
    ("za_fonfria_alcanices", "Fonfría – Alcañices", "Fonfría, Zamora", "Alcañices, Zamora", 17.8, "proyecto", None, ["wiki"]),
    ("za_alcanices_portugal", "Alcañices – San Martín del Pedroso – frontera", "Alcañices, Zamora", "San Martín del Pedroso, Zamora", 16.6, "proyecto",
     "último 1,5 km en obras, prevista sept. 2027", ["wiki"]),
]


def overpass(path):
    if path and os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    q = ('[out:json][timeout:180];('
         'way["highway"~"motorway|trunk|construction|proposed"]["ref"~"(^|;)A-11($|;)"](41.3,-6.7,41.95,-2.3);'
         'way["highway"~"construction|proposed"]["construction"~"motorway|trunk"](41.3,-6.7,41.95,-2.3);'
         'way["highway"~"construction|proposed"]["proposed"~"motorway|trunk"](41.3,-6.7,41.95,-2.3);'
         ');out geom tags;')
    req = urllib.request.Request("https://overpass-api.de/api/interpreter", data=urllib.parse.urlencode({"data": q}).encode(),
                                 headers={"User-Agent": "st3lla-eo-research/0.1"})
    for i in range(5):
        try:
            return json.load(urllib.request.urlopen(req, timeout=180))
        except Exception:
            time.sleep(10 * (i + 1))
    raise SystemExit("Overpass no responde")


WMS = "https://www.ign.es/wms/pnoa-historico"
CAPAS = [f"PNOA{y}" for y in range(2004, 2025)] + ["Nacional_1981-1986", "Interministerial_1973-1986", "AMS_1956-1957"]
ORDEN = ["AMS_1956-1957", "Interministerial_1973-1986", "Nacional_1981-1986"] + [f"PNOA{y}" for y in range(2004, 2025)]


def cobertura(tramos, rehacer=False):
    """Fracción de la ventana de cada tramo con imagen en cada capa del WMS histórico (medida, no supuesta)."""
    import io
    import numpy as np
    from PIL import Image
    path = os.path.join(SR, "a11_cobertura_pnoa.json")
    cache = {} if rehacer or not os.path.exists(path) else json.load(open(path, encoding="utf-8"))

    def una(args):
        tid, bbox, capa = args
        q = dict(SERVICE="WMS", VERSION="1.3.0", REQUEST="GetMap", LAYERS=capa, STYLES="", CRS="CRS:84",
                 BBOX=",".join(map(str, bbox)), WIDTH=256, HEIGHT=128, FORMAT="image/png", TRANSPARENT="TRUE")
        req = urllib.request.Request(WMS + "?" + urllib.parse.urlencode(q), headers={"User-Agent": "st3lla-eo-research/0.1"})
        for i in range(3):
            try:
                a = np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=60).read())).convert("RGBA")).astype(int)
                vacio = (a[..., 3] < 10) | (a[..., :3] >= 248).all(-1)
                return tid, capa, round(float(1 - vacio.mean()), 3)
            except Exception:
                time.sleep(3 * (i + 1))
        return tid, capa, None

    key = lambda t: f"{t['id']}|{','.join(map(str, t['bbox']))}"
    jobs = [(t["id"], t["bbox"], c) for t in tramos if key(t) not in cache for c in CAPAS]
    if jobs:
        res = {}
        with ThreadPoolExecutor(8) as ex:
            for tid, capa, v in ex.map(una, jobs):
                res.setdefault(tid, {})[capa] = v
        for t in tramos:
            if t["id"] in res:
                cache[key(t)] = res[t["id"]]
        json.dump(cache, open(path, "w", encoding="utf-8"), indent=1)
    return {t["id"]: cache[key(t)] for t in tramos}


def encuadre(bbox, pad=0.004, ratio_min=1.0, ratio_max=2.2):
    """Ventana con margen y proporción ancho/alto (en metros) entre ratio_min y ratio_max: sin tiras finísimas."""
    k = math.cos(math.radians((bbox[1] + bbox[3]) / 2))
    x0, y0, x1, y1 = bbox[0] - pad, bbox[1] - pad, bbox[2] + pad, bbox[3] + pad
    w, h = (x1 - x0) * k, y1 - y0
    if w / h > ratio_max:
        d = (w / ratio_max - h) / 2
        y0, y1 = y0 - d, y1 + d
    elif w / h < ratio_min:
        d = (h * ratio_min - w) / 2 / k
        x0, x1 = x0 - d, x1 + d
    return [round(x0, 4), round(y0, 4), round(x1, 4), round(y1, 4)]


def anio(capa):
    return int(capa[4:]) if capa.startswith("PNOA") else int(capa.split("_")[1][:4])


def seg_dist(p, a, b):
    """Distancia (grados aprox., con corrección de coseno) de p al segmento a-b."""
    k = math.cos(math.radians(41.6))
    px, py, ax, ay, bx, by = p[0] * k, p[1], a[0] * k, a[1], b[0] * k, b[1]
    dx, dy = bx - ax, by - ay
    t = 0.0 if dx == dy == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    osm = overpass(args[0] if args else None)
    geo = json.load(open(os.path.join(SR, "a11_geocodificado.json"), encoding="utf-8"))
    lines = []
    for e in osm["elements"]:
        if e.get("tags", {}).get("highway") == "motorway_link":
            continue
        hw = e["tags"].get("highway")
        kind = "obras" if hw == "construction" else "proyecto" if hw == "proposed" else "servicio"
        pts = [(round(p["lon"], 5), round(p["lat"], 5)) for p in e["geometry"]]
        lines.append({"estado": kind, "coords": pts[::2] + ([pts[-1]] if len(pts) % 2 == 0 else [])})
    allpts = [(p, ln["estado"]) for ln in lines for p in ln["coords"]]
    rehacer = "--cobertura" in sys.argv

    out = []
    for tid, nombre, a, b, km, estado, apertura, fuentes in TRAMOS:
        A, B = geo[a], geo[b]
        pa, pb = (A[1], A[0]), (B[1], B[0])
        # proyectado: solo vale el trazado OSM «proposed»; en servicio/obras, el trazado construido o en obras
        cand = [p for p, k in allpts if (k == "proyecto") == (estado == "proyecto")]
        if a == b:  # tramo corto alrededor de un pueblo: radio de 2 km
            near = [p for p in cand if seg_dist(p, pa, pa) < 0.025]
        else:
            near = [p for p in cand if seg_dist(p, pa, pb) < 0.02]
        if len(near) >= 3:
            lons, lats = [p[0] for p in near], [p[1] for p in near]
            bbox = [min(lons + [pa[0], pb[0]]), min(lats + [pa[1], pb[1]]), max(lons + [pa[0], pb[0]]), max(lats + [pa[1], pb[1]])]
            geom = "osm (proyectado) + extremos" if estado == "proyecto" else "osm + extremos"
        else:
            bbox = [min(pa[0], pb[0]), min(pa[1], pb[1]), max(pa[0], pb[0]), max(pa[1], pb[1])]
            geom = "recta entre extremos (sin trazado en OSM)"
        bbox = encuadre(bbox)
        y = apertura if isinstance(apertura, int) else None
        out.append({"id": tid, "nombre": nombre, "desde": a.split(",")[0], "hasta": b.split(",")[0], "km": km,
                    "estado": estado, "apertura": apertura, "bbox": bbox, "geometria": geom,
                    "recta": None if geom.startswith("osm") else [list(pa), list(pb)],
                    "fuentes": [FUENTES[f] for f in fuentes]})
    cov = cobertura(out, rehacer)
    for t in out:
        c = cov[t["id"]]
        vuelos = sorted([k for k, v in c.items() if v is not None and v >= 0.9], key=ORDEN.index)
        t["vuelos"] = vuelos
        pnoa = [v for v in vuelos if v.startswith("PNOA")]
        y = t["apertura"] if isinstance(t["apertura"], int) else None
        if t["estado"] == "servicio" and y:
            # antes: último vuelo al menos 3 años antes de la apertura (antes de las obras, aprox.); si no hay, el más antiguo
            previos = [v for v in vuelos if anio(v) <= y - 3]
            antes = previos[-1] if previos else vuelos[0]
            nota = "último vuelo con 3+ años de antelación a la apertura" if previos else "no hay vuelo anterior a la obra; el más antiguo disponible"
        else:
            antes = pnoa[0] if pnoa else vuelos[0]
            nota = "primer vuelo PNOA disponible (tramo sin abrir)"
        t["comparar"] = {"antes": antes, "despues": "actual", "criterio": nota}
    total = round(sum(t["km"] for t in out), 1)
    meta = {"fuente_tabla": WIKI, "fuente_trazado": "© OpenStreetMap contributors (ODbL), Overpass, 2026-12-07",
            "nota": "Ventanas aproximadas a partir del trazado OSM y de los extremos geocodificados. Estado y años según "
                    "Wikipedia y prensa; verificar con el Ministerio de Transportes antes de usarlos como dato oficial.",
            "km_total_catalogo": total,
            "vuelos": "Cobertura medida de cada vuelo del WMS pnoa-historico (IGN) sobre la ventana de cada tramo; "
                      "solo se listan los vuelos con ≥ 90 % de la ventana cubierta.",
            "lineas": {k: sum(1 for ln in lines if ln["estado"] == k) for k in ("servicio", "obras", "proyecto")}}
    json.dump({"meta": meta, "tramos": out}, open(os.path.join(SR, "a11_segmentos.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    with open(os.path.join(BASE, "data", "a11_trazado.js"), "w", encoding="utf-8") as fh:
        fh.write("window.ST3LLA_A11 = " + json.dumps({"meta": meta, "tramos": out, "lineas": lines}, ensure_ascii=False,
                                                       separators=(",", ":")) + ";\n")
    print(f"{len(out)} tramos, {total} km; líneas OSM: {len(lines)}")
    for t in out:
        print(f"  {t['estado']:9s} {str(t['apertura'] or '—'):28s} {t['nombre'][:44]:45s} {t['geometria'][:14]:15s} "
              f"{t['comparar']['antes']:>20s}  {' '.join(v.replace('PNOA', '')[:4] for v in t['vuelos'])}")


if __name__ == "__main__":
    main()
