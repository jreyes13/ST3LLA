# Caso 1 · Fuentecén → Ribera del Duero

## Objetivo

1. **Fuentecén (pilar).** Usar el pueblo de referencia (Burgos, Ribera del Duero) como laboratorio con
   verdad de terreno conocida para medir qué técnica de super-resolución (SISR, MISR, RefSR) acerca
   más una imagen Sentinel-2 a la ortofoto real, y dónde está el límite.
2. **Escalar a la Ribera.** Con lo aprendido, correlacionar la **producción oficial de uva de toda la
   D.O. Ribera del Duero por campaña** con indicadores satelitales (vigor, estado hídrico, helada).

## Zona y datos

| Elemento | Valor |
|---|---|
| BBox núcleo Fuentecén | `[-3.8785, 41.6215, -3.8595, 41.6355]` |
| BBox zona de viñedo | `[-3.8950, 41.6150, -3.8450, 41.6550]` |
| Sentinel-2 | Tile `30TVM`, bandas B02, B03, B04, B08 (10 m) |
| Referencia aérea | PNOA máxima actualidad (IGN WMS) + PNOA histórico 2017 |
| Parcelas | 55 recintos de viñedo SIGPAC → `data/sigpac_vineyards.js` |
| Cosechas | 10 campañas 2017-2026 (M kg, ha inscritas), escritas a mano en `train_st3lla_superres.py` (`OFFICIAL_RIBERA_HARVESTS`) |
| Clima | ERA5 vía Open-Meteo (heladas abril-mayo, GDD, lluvia tardía) |
| Entrenamiento SR | 52 sectores de municipios vecinos (sin ver Fuentecén) |

## Código

- `scripts/copernicus/st3lla_sequential_pipeline.py --stage stage1` → entrenamiento + evaluación SR.
- `--stage calibrate` → recalibración anti-grano (mezcla física/GAN).
- `--stage stage3` → correlación de cosechas (S2 + ERA5, RidgeCV, LOOCV).
- Modelos: `ST3LLA_RRDB_SRNet8x` (`train_st3lla_superres.py`), `ST3LLA_DeepMISR16_SRNet8x` (secuencial).
- RefSR: `structural_refsr` (`fix_colors_and_center_madring.py`).

## Estado actual (29-11-2026)

| Nivel | PSNR | SSIM | Lectura honesta |
|---|---|---|---|
| Sentinel-2 bruto | 16,99 | 0,254 | — |
| Bicúbica | 17,22 | 0,275 | Línea base |
| SISR | 17,25 | 0,273 | **No supera a la bicúbica** |
| MISR 16 órbitas | 17,17 | 0,273 | **No supera a la bicúbica** |
| RefSR | 19,50 | 0,888 | **Métrica circular** (ver ESTADO.md H-02) |

Cosechas: R² en muestra 0,77 · **R² LOOCV 0,31** · MAE LOOCV ±13,98 M kg (MAPE 15,6 %).

### Evaluación honesta (2026-12-06)

Con verdad PNOA independiente (`evaluate.py`, pares 2023/2020 y 2020/2017): SISR y MISR **no superan a la
bicúbica** (resolución efectiva medida ≈ 10-11 m); el detalle sub-métrico solo llega desde la PNOA de
referencia, y la RefSR actual rinde menos que mostrar la PNOA antigua tal cual en zonas sin cambio. Detalle
en [`../ESTADO.md`](../ESTADO.md). Cobertura PNOA de Fuentecén: **2014, 2017, 2020, 2023**.

### Fusión B-18 (2026-12-06)

Primer algoritmo que mejora de forma medida a "enseñar la ortofoto antigua": conserva la PNOA donde Sentinel-2
no ve cambio y usa Sentinel-2 donde sí. Calibrado en Fuentecén y validado en 6 pueblos vecinos × 2 pares de años:
+0,28 dB de media sobre la PNOA ancla, sin perder ningún caso. Su límite actual es la detección de cambio (solo el 30 %
del cambio real). Ver `ESTADO.md` y `data/st3lla_sr/eval/RESUMEN.md`.

### B-21: puerta aprendida (2026-12-06)

Con una puerta de cambio aprendida en Fuentecén (probabilidad usada como peso), la fusión supera a la PNOA ancla en
**12 de 12** casos de prueba (+0,36 dB de media) y mejora la zona con cambio en +0,53 dB respecto a B-18.

## Problemas conocidos

Ver [`../ESTADO.md`](../ESTADO.md): H-01 (resolución efectiva declarada), H-02 (RefSR evaluada contra su
propia referencia), H-03 (fuga de color desde la verdad), H-05 (regresión con 10 años), H-06 (cifras de
cosecha sin fuente citada).

## Siguientes pasos

**`B-23` (más datos para la puerta, siguiente)**, `B-22` (fusión al pipeline y a la web), `B-01` y `B-04` (llevar las métricas medidas a la web), `B-19`, `B-20`, `B-05`, `B-06` en [`../BACKLOG.md`](../BACKLOG.md).

## Preguntas abiertas

- ~~¿Qué fechas PNOA existen?~~ Resuelto: 2014, 2017, 2020, 2023 (el IGN solo publica el año, no el día de vuelo).
- ¿Hay datos de producción **por municipio o por parcela** (no solo D.O. total)? Permitiría pasar de 10 puntos a cientos.
