# Caso 2 · Desarrollo urbanístico y obras (A-11, Madring, cualquier obra)

## Objetivo

Seguir la evolución de **obras rápidas** con cada pasada de Sentinel-2, donde la ortofoto oficial o
Google Maps llegan con meses o años de retraso:

1. **Autovía del Duero (A-11)**: toda la autovía, **por segmentos**, año a año.
2. **Circuito Madring** (IFEMA-Valdebebas, Madrid): de solar a Gran Premio de España en ~16 meses.
3. **Cualquier obra famosa** mediante coordenadas y fechas (`--stage custom`).

Este caso es la **prueba de estrés de RefSR**: aquí casi todo cambia, así que la referencia PNOA deja de
servir justo donde está lo interesante. Debe mostrar con claridad qué píxeles son *medidos* y cuáles
*transferidos*.

## Zonas actuales

| Sitio | BBox | Fotogramas |
|---|---|---|
| A-11 (un único tramo cerca de Fuentecén) | `[-3.808, 41.633, -3.776, 41.652]` | 2017, 2019, 2021, 2023, 2025, 2026 |
| Madring | `[-3.6355, 40.4615, -3.6045, 40.482]` | mar-25, may-25, ago-25, oct-25, feb-26, abr-26, jun/jul-26, sep-26 |

Por fotograma se generan `*_raw10m.png`, `*_sisr.jpg` y `*_hybrid.jpg` en `data/st3lla_sr/tiles/`.

## Código

- `st3lla_sequential_pipeline.py --stage stage2` → `build_dense_infra_series(...)`.
- `--stage custom --lat --lon --date1 --date2 --name` → cualquier obra.
- Versión anterior: `train_st3lla_superres.py::process_infrastructure_site`.

## Estado y problemas conocidos

- Solo hay **un tramo** de la A-11; falta el catálogo de segmentos (Tordesillas–Valladolid,
  Quintanilla–Olivares, Langa–Aranda, Aranda–Burgos/Soria…). → `B-08`
- Las **etiquetas narrativas** de cada fotograma ("Talud de La Monumental", "Asfaltado y escapatorias")
  están escritas a mano; no las detecta el algoritmo. → `H-07`
- Las imágenes `*_hybrid` mezclan textura de la PNOA de referencia con color Sentinel-2; deben
  etiquetarse como transferidas. → `H-04`, `B-04`
- No hay métrica objetiva de avance de obra (superficie de suelo removido / asfalto por fecha). → `B-09`

## Relación con B-18

La fusión B-18 (validada en la Ribera) es el sustituto natural de las imágenes `*_hybrid`: en una obra, la puerta
debería marcar la obra como cambio y mostrarla a la resolución real de Sentinel-2, sin pegar encima la textura de
la ortofoto antigua. Antes hay que mejorar la detección de cambio (B-21), porque aquí el cambio es la norma. → `B-22`

## Preguntas abiertas

- ¿Qué segmentos de la A-11 interesan y con qué fechas de inicio/fin de obra?
- ¿Qué otras obras "famosas" se quieren añadir como casos fijos?
