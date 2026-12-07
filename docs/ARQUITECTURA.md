# Arquitectura de ST3LLA

## 1. Vista general

```
 Fuentes externas                    Pipeline (Python, local, Apple Silicon MPS)          Salidas                    Web
 ─────────────────                   ───────────────────────────────────────────          ───────                    ───
 Element84 STAC  (Sentinel-2 L2A) ─┐
 Planetary Computer (Sentinel-1) ──┤   scripts/copernicus/
 IGN WMS (PNOA actual + histórico) ┼─► st3lla_sequential_pipeline.py ──────────────► data/st3lla_sr/          ──► app.html
 SIGPAC OGC API                    │     stage1 · calibrate · stage2 · stage3 ·          st3lla_master_data.json     (lee data/st3lla_sr_bundle.js)
 Open-Meteo (ERA5)                 │     stage4 · custom · deploy                        tiles/*.jpg|png        ──► index.html
 LM Studio local (Gemma) ──────────┘                                                     reports/stage*.md          (enlaza tiles directamente)
                                                                                         *.pth (no en git)
                                                                                     data/st3lla_sr_bundle.js
```

## 2. Pipeline activo (`scripts/copernicus/`)

> Nombre de carpeta **fijo**: el Control Panel de WINE3ai (`~/GitHub/WINE3ai/scripts/control_panel.py`)
> lanza `scripts/copernicus/st3lla_sequential_pipeline.py` y lee `data/st3lla_sr/...`. Si se renombra,
> hay que actualizar ese panel.

| Fichero | Rol real |
|---|---|
| `st3lla_sequential_pipeline.py` | **Orquestador.** CLI `--stage`. DeepMISR-16, discriminador PatchGAN, etapas 1-5, `custom`, `deploy` (hace `git commit` + `deploy_st3lla.sh`). Escribe master JSON + bundle + informes. |
| `train_st3lla_superres.py` | **Librería base + fases v2.** Constantes (`BASE_DIR`, `DATA_DIR`, BBoxes, `DEVICE`), búsqueda STAC, lectura COG, PNOA, alineación sub-píxel, modelo `ST3LLA_RRDB_SRNet8x`, métricas PSNR/SSIM, `OFFICIAL_RIBERA_HARVESTS`. También ejecutable (fases 1-4 antiguas). |
| `fix_colors_and_center_madring.py` | **Librería de color y RefSR** pese al nombre: `read_s2_band_clean`, `fetch_clean_4band`, `natural_daylight_rgb`, `structural_refsr`, `run_sr_inference`. También ejecutable (re-render de Madring). |
| `evaluate.py` | **Evaluación honesta** (B-02/B-03): verdad PNOA ≠ ancla, métricas cPSNR/SSIM por zonas, resolución efectiva por FRC. `--site` (Fuentecén + 6 pueblos vecinos), `--truth-year`, `--anchor-year`, `--fusion-params`. Caché de descargas en `data/st3lla_sr/eval/cache/` (no en git). Escribe `data/st3lla_sr/eval/<sitio>_<verdad>_vs_ancla<año>/`. No toca el master JSON. |
| `fusion.py` | **Fusión B-18/B-21** (librería): puerta por umbral (`change_score`, `stable_weight`) o aprendida (`change_features`, `learned_change_prob`), y fusión PNOA ancla + S2 (`gated_fusion`, modos `composite` / `hp`). |
| `train_change_gate.py` | B-21: diagnóstico de señales de cambio (AUC) y entrenamiento de la puerta logística con el cambio real PNOA→PNOA de los sitios de calibración → `data/st3lla_sr/eval/change_gate_*.json`. |
| `calibrate_fusion.py` | Calibra los parámetros de la fusión en unos casos (rejilla + regla de selección fijada de antemano) → `data/st3lla_sr/eval/fusion_params_*.json`. |
| `summarize_eval.py` | Agrega todos los `eval/*/resultados.json` en `data/st3lla_sr/eval/RESUMEN.md`, separando prueba y calibración. |
| `make_comparison.py` | Panel visual `comparativa.jpg` de una carpeta de evaluación. |
| `loso_change_gate.py` | B-23: entrena la puerta *leave-one-site-out* (7 sitios × 3 pares), escribe `eval/LOSO.md`, `eval/loso/*.json` y el modelo de producción `data/st3lla_sr/models/change_gate_prod.json`. |
| `fusion_runtime.py` | B-22: `fuse_capture()` aplica la fusión a cualquier captura nueva sin verdad (elige la PNOA anterior, S2 del año del ancla, puerta de producción). Lo usan `stage2` y `custom`. |
| `b24_obras_gate.py` | B-24: puerta con obras reales (`evaluate.OBRAS`) y rasgos SWIR (`fusion.swir_features`), LOSO en 12 sitios → `eval/B24.md`; reentrena `models/change_gate_prod.json`. |
| `opensr_eval.py` | Banco externo: SEN2SRLite (ESA OpenSR) con nuestro protocolo. `export`/`score` con `.venv`, `run` con `.venv-opensr` (Python 3.11) → `eval/OPENSR.md`. |
| `harvest_eval.py` | Pilar 1b (B-05/B-06): NDVI de viña (todas las escenas despejadas, 7 pueblos) vs kilos de `ribera_harvests_oficiales.csv`, LOYO contra modelos triviales → `eval/COSECHAS.md`; `--web` actualiza `ribera_harvest_correlation`. |
| `build_a11_segments.py` | Pilar 2 (B-08): 24 tramos de la A-11 (Wikipedia + prensa + OSM + Nominatim) → `data/st3lla_sr/a11_segmentos.json` y `data/a11_trazado.js` (mapa del Estudio). Mide qué vuelos del WMS pnoa-historico cubren cada tramo (caché `a11_cobertura_pnoa.json`, `--cobertura` para rehacer). |
| `coffee_eval.py` | Pilar 3 (B-10, primer paso): pérdida de bosque 2020→2024 con Sentinel-2 (ΔNBR) validada contra Hansen GFC → `eval/CAFE.md` y tiles reales; `--web` las lleva al anexo del café. |
| `build_web_eval.py` | Lleva a la web solo lo medido: `fuentecen_sr.honest_eval` (tabla de 21 casos) y las fusiones de Fuentecén de mayo 2025 / sept 2026. No despliega. |
| `lm_studio_bridge.py` | Utilidad CLI: pide un boletín al LLM local sobre una sección del master JSON. |

Dependencias de import: `st3lla_sequential_pipeline` → `train_st3lla_superres` + `fix_colors_and_center_madring` → `train_st3lla_superres`.

### Etapas

| Etapa | Qué hace | Escribe |
|---|---|---|
| `stage1 [--mode ultra\|fast]` | Corpus de 52 sectores vecinos → entrena RRDB 8× (+PatchGAN) y DeepMISR-16 → evalúa en Fuentecén | `.pth`, `fcn_*` tiles, `fuentecen_sr` |
| `calibrate` | Mezcla física/GAN anti-grano, padding por reflexión, re-evaluación | `fcn_*`, `levels_benchmark` |
| `stage2` | Series de obra A-11 y Madring (raw / SISR / híbrido) | `a11_*`, `madring_*`, `*_evolution` |
| `stage3` | ERA5 + índices S2 → RidgeCV LOOCV contra cosechas oficiales | `ribera_harvest_correlation` |
| `stage4` | S2 + S1 RTC en Brasil, Vietnam, Honduras | `*_coffee_*`, `coffee_deforestation_annex` |
| `custom` | Par de fechas en lat/lon arbitrarios | tiles con `--name` |
| `deploy` | Regenera bundle, `git add/commit`, `deploy_st3lla.sh` | producción |

Cada etapa pide un informe en Markdown al LLM local (LM Studio, `LM_STUDIO_HOST`, por defecto
`127.0.0.1:1234`) y lo guarda en `data/st3lla_sr/reports/` y en el master JSON.

## 3. Pipeline v1 (`scripts/legacy_v1/`), conservado como referencia

`fetch_fuentecen_copernicus.py` → `pixel_correlator.py` → `run_full_pipeline.py` (Sprints 1-3: unmixing
Ridge/GBM/MLP, SIGPAC, A-11 SWIR, SAR) → `analyze_use_cases.py` (incluye las **tiles sintéticas** de
deforestación). Escriben en `data/copernicus/` y `data/copernicus_bundle.js` (que la web ya no carga).
**Siguen vigentes dos salidas:** `data/sigpac_vineyards.js` (capa de viñedos en `app.html`) y
`data/copernicus/tiles/deforestation_*_sar.png` (respaldo `existing_sar` si falta el SAR de stage4).

## 4. Web

- `index.html`: portada 3×3 que enlaza tiles concretos y `app.html?tab=…`.
- `app.html`: Leaflet + comparador de cortinillas. Pestañas: Fuentecén, Madring, A-11, Cosechas, Café,
  Legado: Camino. Carga `data/st3lla_sr_bundle.js` (`window.…` con el master JSON),
  `data/sigpac_vineyards.js` y `data/routes_geojson.js`.
- Sitio estático: no hay backend.

## 5. Despliegue

`scripts/deploy_st3lla.sh`: `rsync` de `index.html app.html README.md assets data` al VPS IONOS
(excluye `.pth`, `.npz`, `raw_arrays`, `train_cache`) y `chown` remoto. Se conecta como `root` (ver `B-12`).

## 6. Semilla: Camino de Santiago (`legacy/camino/`)

Origen del proyecto. **En pausa, no abandonado**: se retomará más adelante, así que no se borra ni se
mueve a otro repositorio sin que lo pida jreyes13. La pestaña "Legado: Camino" de `app.html` se mantiene.


GPX (~96 MB), proyectos QGIS y scripts de descarga/conversión. Los scripts se ejecutan desde cualquier
sitio (hacen `chdir` a `legacy/camino/`). `generate_catalog.py` escribe el catálogo en
`legacy/camino/data/` y `routes_geojson.js` en `data/` (lo usa la web).

## 7. Datos que no están en git

`*.pth` (pesos, ~75 MB), `*.npz`, `data/st3lla_sr/train_cache/`, `data/copernicus/raw_arrays/`, `logs/`,
`.venv/`. Se regeneran ejecutando el pipeline (stage1 tarda ~75 min en ultra).

## 8. Deuda técnica conocida

- Funciones duplicadas entre v1 y v2 (búsqueda STAC, lectura COG, `normalize_rgb`, RefSR ×2).
- Nombres de fichero que no reflejan su rol (`fix_colors_and_center_madring.py` es una librería).
- Sin tests ni semillas fijas; `generated_at` es la única marca de versión de los datos.
- `deploy` hace commits automáticos con el mismo mensaje.

→ Ver `B-11` en [`BACKLOG.md`](BACKLOG.md).
