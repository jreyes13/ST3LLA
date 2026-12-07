#!/usr/bin/env python3
"""
build_a11_segments.py — Pilar 2 (B-08): catálogo de tramos de la Autovía del Duero (A-11), de Soria a Portugal.

Fuentes:
  · Estado, longitud y año de apertura de cada tramo: tabla «Tramos» de es.wikipedia «Autovía del Duero»
    (oldid 175319439, leída el 2026-12-07) y prensa para las aperturas de 2026 (ver FUENTES).
  · Trazado: OpenStreetMap (Overpass, ways con ref A-11: motorway y construction=motorway), © colaboradores de OSM, ODbL.
  · Extremos de cada tramo: Nominatim (data/st3lla_sr/a11_geocodificado.json). Las ventanas son APROXIMADAS: se toman
    los puntos del trazado OSM más cercanos a la recta entre los dos extremos.

Salida: data/st3lla_sr/a11_segmentos.json y data/st3lla_sr/a11_trazado.js (window.ST3LLA_A11 para el Estudio).
Uso: .venv/bin/python scripts/copernicus/build_a11_segments.py [ruta_overpass.json]
"""

import os
import sys
import json
import math
import time
import urllib.request
import urllib.parse

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SR = os.path.join(BASE, "data", "st3lla_sr")
WIKI = "https://es.wikipedia.org/w/index.php?title=Autov%C3%ADa_del_Duero&oldid=175319439"
FUENTES = {
    "wiki": WIKI,
    "castrillo_2026": "https://www.diariodecastillayleon.es/burgos/260622/107529/a11-extiende-burgos-apertura-nuevo-tramo-aranda-castrillo.html",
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
    q = ('[out:json][timeout:120];(way["highway"~"motorway|trunk|construction|proposed"]["ref"~"(^|;)A-11($|;)"]'
         '(41.3,-6.7,41.95,-2.3);way["construction"~"motorway|trunk"]["ref"~"A-11"](41.3,-6.7,41.95,-2.3););out geom tags;')
    req = urllib.request.Request("https://overpass-api.de/api/interpreter", data=urllib.parse.urlencode({"data": q}).encode(),
                                 headers={"User-Agent": "st3lla-eo-research/0.1"})
    for i in range(5):
        try:
            return json.load(urllib.request.urlopen(req, timeout=180))
        except Exception:
            time.sleep(10 * (i + 1))
    raise SystemExit("Overpass no responde")


def seg_dist(p, a, b):
    """Distancia (grados aprox., con corrección de coseno) de p al segmento a-b."""
    k = math.cos(math.radians(41.6))
    px, py, ax, ay, bx, by = p[0] * k, p[1], a[0] * k, a[1], b[0] * k, b[1]
    dx, dy = bx - ax, by - ay
    t = 0.0 if dx == dy == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def main():
    osm = overpass(sys.argv[1] if len(sys.argv) > 1 else None)
    geo = json.load(open(os.path.join(SR, "a11_geocodificado.json"), encoding="utf-8"))
    lines = []
    for e in osm["elements"]:
        if e.get("tags", {}).get("highway") == "motorway_link":
            continue
        kind = "obras" if e["tags"].get("highway") == "construction" else "servicio"
        pts = [(round(p["lon"], 5), round(p["lat"], 5)) for p in e["geometry"]]
        lines.append({"estado": kind, "coords": pts[::2] + ([pts[-1]] if len(pts) % 2 == 0 else [])})
    allpts = [(p, ln["estado"]) for ln in lines for p in ln["coords"]]

    out = []
    for tid, nombre, a, b, km, estado, apertura, fuentes in TRAMOS:
        A, B = geo[a], geo[b]
        pa, pb = (A[1], A[0]), (B[1], B[0])
        if a == b:  # tramo corto alrededor de un pueblo: radio de 2 km
            near = [p for p, _ in allpts if seg_dist(p, pa, pa) < 0.025]
        else:
            near = [p for p, _ in allpts if seg_dist(p, pa, pb) < 0.02]
        if near and estado != "proyecto":
            lons, lats = [p[0] for p in near], [p[1] for p in near]
            bbox = [min(lons + [pa[0], pb[0]]), min(lats + [pa[1], pb[1]]), max(lons + [pa[0], pb[0]]), max(lats + [pa[1], pb[1]])]
            geom = "osm + extremos"
        else:
            bbox = [min(pa[0], pb[0]), min(pa[1], pb[1]), max(pa[0], pb[0]), max(pa[1], pb[1])]
            geom = "recta entre extremos (sin trazado en OSM)"
        pad = 0.004
        bbox = [round(bbox[0] - pad, 4), round(bbox[1] - pad, 4), round(bbox[2] + pad, 4), round(bbox[3] + pad, 4)]
        y = apertura if isinstance(apertura, int) else None
        if estado == "servicio" and y:
            antes = f"PNOA{max(2004, y - 3)}" if y - 3 >= 2004 else "Interministerial_1973-1986" if y < 2004 else "PNOA2004"
            if y <= 2005:
                antes = "Nacional_1981-1986"
        elif estado == "obras":
            antes = "PNOA2017"
        else:
            antes = "PNOA2008"
        out.append({"id": tid, "nombre": nombre, "desde": a.split(",")[0], "hasta": b.split(",")[0], "km": km,
                    "estado": estado, "apertura": apertura, "bbox": bbox, "geometria": geom,
                    "comparar": {"antes": antes, "despues": "actual"},
                    "fuentes": [FUENTES[f] for f in fuentes]})
    total = round(sum(t["km"] for t in out), 1)
    meta = {"fuente_tabla": WIKI, "fuente_trazado": "© OpenStreetMap contributors (ODbL), Overpass, 2026-12-07",
            "nota": "Ventanas aproximadas a partir del trazado OSM y de los extremos geocodificados. Estado y años según "
                    "Wikipedia y prensa; verificar con el Ministerio de Transportes antes de usarlos como dato oficial.",
            "km_total_catalogo": total}
    json.dump({"meta": meta, "tramos": out}, open(os.path.join(SR, "a11_segmentos.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    with open(os.path.join(BASE, "data", "a11_trazado.js"), "w", encoding="utf-8") as fh:
        fh.write("window.ST3LLA_A11 = " + json.dumps({"meta": meta, "tramos": out, "lineas": lines}, ensure_ascii=False,
                                                       separators=(",", ":")) + ";\n")
    print(f"{len(out)} tramos, {total} km; líneas OSM: {len(lines)}")
    for t in out:
        print(f"  {t['estado']:9s} {str(t['apertura'] or '—'):28s} {t['nombre']:52s} {t['bbox']} {t['geometria'][:3]}")


if __name__ == "__main__":
    main()
