# Backlog de ST3LLA

Tareas priorizadas. Cada agente o persona que tome una tarea lo anota en [`TRAZA.md`](TRAZA.md)
(`EN CURSO` → `HECHO`) y actualiza aquí la columna **Estado**. IDs de hallazgos (H-xx) en [`ESTADO.md`](ESTADO.md).

Estados: `pendiente` · `en curso (agente)` · `hecho (fecha)` · `bloqueado (motivo)`

## P0 · Credibilidad (antes de añadir nada nuevo)

| ID | Tarea | Hallazgo | Caso | Estado |
|---|---|---|---|---|
| B-01 | Medir la resolución efectiva y sustituir los `eff_res_m` escritos a mano. Medición hecha (FRC en `evaluate.py`) y llevada al master JSON y a la web (`build_web_eval.py`, `honest_eval`) | H-01 | 1 | hecho en local (2026-12-06); falta desplegar |
| B-02 | Evaluación sin circularidad: ancla RefSR = PNOA fecha A, verdad = PNOA fecha B; sin ajustar color con la verdad; métricas separadas en zonas con y sin cambio; bicúbica siempre como base | H-02, H-03 | 1 | hecho (2026-12-06) |
| B-03 | Script de evaluación independiente (`scripts/copernicus/evaluate.py`) que produzca una tabla reproducible | H-01..03 | 1 | hecho (2026-12-06) |
| B-18 | Fusión con puerta calibrada (`fusion.py`): calibrada en Fuentecén y probada en 12 casos de 6 pueblos. +0,28 dB sobre la PNOA ancla y +0,57 dB sobre la RefSR, sin perder ningún caso en PSNR. Objetivos cumplidos: iguala a `pnoa_ancla` en zona estable y supera a `refsr_honesta` en zona con cambio | H-04 | 1, 2 | hecho v1 (2026-12-06) |
| B-21 | Mejorar la puerta de cambio: puerta aprendida (logística, 19 rasgos S2 + PNOA ancla) con la probabilidad como peso. Exhaustividad de 0,30 a 0,41 y precisión de 0,60 a 0,77; zona con cambio +0,53 dB; 12/12 casos por encima de la PNOA ancla | — | 1, 2 | hecho v1 (2026-12-06) |
| B-23 | Más datos para la puerta: *leave-one-site-out* en 7 sitios × 3 pares (21 casos). AUC 0,92 en sitio no visto; 18,54 dB (19/21 sobre la PNOA ancla) pero **casi igual que B-21**: más datos no es la palanca. Modelo de producción sin rasgos temporales. Ideas aún abiertas: rasgos SWIR (B11/B12), BSI, Sentinel-1, Prithvi/Clay | — | 1, 2 | hecho v1 (2026-12-06) |
| B-22 | Fusión en el pipeline (`fusion_runtime.py`; `stage2` sustituye `*_hybrid`, `custom` añade fusión) y en la web con etiquetas honestas y la puerta visible. Regenerado en local; **sin desplegar** | H-04 | 1, 2 | hecho en local (2026-12-06); falta desplegar con permiso de jreyes13 |
| B-24 | Puerta para obras: 5 obras reales con PNOA antes/después (15 casos) + Ribera, LOSO en 12 sitios. SWIR/BSI/NDBI no aportan (regla no cumplida); la puerta ya funciona en obras de superficie (exhaustividad 0,57). Producción reentrenada con 36 casos. Además: banco externo SEN2SRLite (ESA OpenSR) confirma el límite ≈9-10 m | H-14 | 2 | hecho v1 (2026-12-07) |
| B-25 | **Cambios lineales finos (pista de Madring, carreteras ya terminadas):** rasgos sin suavizado o de bordes a 10 m, y validar con tramos de carretera nueva con PNOA antes/después (no solo desmontes anchos) | H-14 | 2 | pendiente · **siguiente** |
| B-19 | Sustituir `estimate_subpixel_shift` por un estimador sub-píxel real (el de `evaluate.py::subpixel_shift`, verificado con error ≈0,03 px) en el pipeline; reentrenar/reevaluar MISR | H-11 | 1 | pendiente |
| B-20 | Corregir el desplazamiento de DeepMISR y la dependencia de color de la red SISR (entrenar con color S2 propio o con normalización independiente de la verdad) | H-12, H-13 | 1 | pendiente |
| B-04 | Etiquetado en la web: cada imagen marcada como *medida*, *transferida de PNOA AAAA* o *ilustración*; leyenda del mapa de puerta de cambio. Hecho en `app.html`/`index.html` (local); el anexo de café queda marcado como ilustrativo | H-04 | 1, 2 | hecho en local (2026-12-06); falta desplegar |
| B-07 | Borrar o renombrar a `*_SINTETICO_*` las tiles `deforestation_*_s2.png` y asegurarse de que ninguna página las muestra como satelitales | H-08 | 3 | hecho (2026-12-07): renombradas a `deforestation_*_SINTETICO_s2.png`; ninguna página las usa. En el servidor siguen las antiguas (rsync sin `--delete`) |

## P1 · Rigor de los casos

| ID | Tarea | Hallazgo | Caso | Estado |
|---|---|---|---|---|
| B-05 | Cosechas: publicar el R² LOOCV como cifra principal; añadir un modelo trivial de comparación (media / tendencia lineal / año anterior); avisar o excluir cuando falte una escena en vez de usar valores fijos | H-05 | 1 | hecho (2026-12-07, `harvest_eval.py`): **resultado negativo**, el NDVI de julio (MAE 17,6 M kg) no supera a la tendencia lineal (17,5). Siguiente: SIGPAC de toda la D.O. + clima de primavera (B-27) |
| B-06 | Citar fuente oficial por año de las cosechas (memorias del Consejo Regulador); mover las cifras a `data/st3lla_sr/ribera_harvests_oficiales.csv` con columna `fuente_url` | H-06 | 1 | hecho (2026-12-07): 2016-2025 del Informe Vendimia 2025 del Consejo; 2026 provisional (prensa). Correcciones: 2017 = 55,227 M kg; el récord es 2016 (133,1), no 2025 |
| B-08 | Catálogo de segmentos de la A-11 (nombre, bbox, fechas de obra, fuente) en `data/st3lla_sr/a11_segmentos.json` y bucle en stage2 | — | 2 | catálogo hecho (2026-12-07, `build_a11_segments.py`: 24 tramos Soria–Portugal, Wikipedia + prensa + OSM) y visible en el Estudio con la cortinilla PNOA. Ampliado el mismo día: vista general de toda la autovía (OSM Humanitario ↔ PNOA actual) y, por tramo, todos los vuelos con cobertura **medida** (`a11_cobertura_pnoa.json`). OSM no tiene los tramos proyectados: recta aproximada. Falta: series Sentinel-2 por tramo en stage2 |
| B-09 | Métrica objetiva de avance de obra: % de superficie de suelo desnudo/asfalto por fecha (índices BSI/NDBI + máscara), y hitos detectados en lugar de etiquetas escritas a mano | H-07 | 2 | pendiente |
| B-10 | Deforestación: series S1+S2 2020→hoy por país en zonas documentadas; validación contra Hansen GFC / MapBiomas; corte EUDR 31-12-2020; fechas S1/S2 emparejadas | H-09 | 3 | en curso: S2 2020→2024 vs Hansen hecho (2026-12-07, `coffee_eval.py`; F1 BRA 0,67 · HND 0,46 · VNM 0,15). Falta Sentinel-1 y MapBiomas |
| B-27 | Cosechas v2: máscara de viña con el SIGPAC de toda la D.O. (la máscara fenológica solo recoge el 29 % de los recintos de Fuentecén), clima de primavera (heladas, ERA5) y separar hoja de racimo; misma regla: debe ganar a la tendencia lineal en LOYO | H-05 | 1 | pendiente |

## P2 · Ingeniería

| ID | Tarea | Estado |
|---|---|---|
| B-11 | Unificar el código común en un módulo (`st3lla_core.py`: STAC, COG, PNOA, color, RefSR, métricas); renombrar `fix_colors_and_center_madring.py`; eliminar duplicados con v1 | pendiente |
| B-12 | Despliegue con usuario no root y clave dedicada; mover host/IP a variable de entorno | pendiente |
| B-13 | `deploy`: mensaje de commit con resumen de métricas y etapa, en vez de uno fijo | pendiente |
| B-14 | Semillas fijas + guardar en el master JSON la versión de código (hash git) y los parámetros de cada ejecución | pendiente |
| B-15 | Publicar los pesos `.pth` (GitHub Release o Hugging Face) para reproducibilidad | pendiente |
| B-26 | Desplazamiento BOA de Sentinel-2: `read_cog_raw_grid` resta 1000 si la mediana > 1020, pero earth-search ya lo aplica (`earthsearch:boa_offset_applied`) → puede oscurecer bandas brillantes (NIR, SWIR) en escenas desde 2022. Usar la propiedad STAC, como `harvest_eval.py` y `coffee_eval.py`, y medir el efecto en la evaluación | pendiente |
| B-16 | Camino de Santiago: retomar cuando lo decida jreyes13 (semilla en pausa; no borrar ni mover) | en pausa |
| B-17 | Separar el log de la cola secuencial de WINE3ai de `ST3LLA/logs/` | pendiente |
