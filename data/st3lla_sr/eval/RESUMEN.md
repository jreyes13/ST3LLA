# Resumen de evaluaciones honestas · 2026-12-06 15:10

Generado por `scripts/copernicus/summarize_eval.py`. Métricas tipo cPSNR sobre luminancia a ~1,5 m/px contra una PNOA independiente (ver `docs/00_VISION.md §4`).

## Casos de PRUEBA (no usados para calibrar) · 18 casos

| Caso | cambio % | Bicúbica | SISR publicado | MISR 16 | PNOA ancla | RefSR honesta | Fusión B-18 | Fusión B-21 | **Fusión B-23 (LOSO)** | RefSR circular ⚠️ |
|---|---|---|---|---|---|---|---|---|---|---|
| Castrillo Vega 2020/2017 | 14.4 | 16.44 / 0.240 | 15.99 / 0.235 | 16.25 / 0.236 | 16.72 / 0.366 | 16.62 / 0.357 | 17.0 / 0.366 | 17.0 / 0.364 | 17.0 / 0.364 | 19.04 / 0.778 |
| Castrillo Vega 2023/2017 | 21.0 | 17.31 / 0.282 | 16.93 / 0.278 | 17.09 / 0.278 | 17.22 / 0.388 | 17.44 / 0.381 | 17.52 / 0.385 | 17.66 / 0.387 | 17.66 / 0.386 | 19.91 / 0.787 |
| Castrillo Vega 2023/2020 | 22.5 | 17.39 / 0.283 | 17.03 / 0.279 | 17.18 / 0.278 | 18.3 / 0.538 | 18.42 / 0.512 | 19.04 / 0.554 | 19.37 / 0.558 | 19.4 / 0.558 | 20.1 / 0.787 |
| Fuentelisendo 2020/2017 | 4.4 | 19.31 / 0.151 | 18.92 / 0.145 | 19.14 / 0.148 | 22.53 / 0.644 | 20.71 / 0.557 | 22.54 / 0.644 | 22.55 / 0.645 | 22.51 / 0.644 | 23.8 / 0.939 |
| Fuentelisendo 2023/2017 | 8.7 | 20.19 / 0.179 | 18.96 / 0.166 | 19.93 / 0.176 | 21.21 / 0.451 | 19.73 / 0.327 | 21.23 / 0.453 | 21.4 / 0.460 | 21.42 / 0.461 | 21.25 / 0.802 |
| Fuentelisendo 2023/2020 | 2.6 | 20.22 / 0.180 | 20.18 / 0.178 | 19.95 / 0.176 | 21.32 / 0.460 | 21.34 / 0.449 | 21.32 / 0.460 | 21.43 / 0.462 | 21.43 / 0.463 | 27.94 / 0.970 |
| Haza Hillside 2020/2017 | 9.8 | 19.05 / 0.411 | 18.04 / 0.407 | 18.72 / 0.408 | 19.34 / 0.492 | 18.59 / 0.483 | 19.7 / 0.496 | 19.76 / 0.496 | 19.78 / 0.496 | 20.07 / 0.820 |
| Haza Hillside 2023/2017 | 11.8 | 17.8 / 0.413 | 16.72 / 0.407 | 17.22 / 0.408 | 17.9 / 0.470 | 17.07 / 0.473 | 17.66 / 0.484 | 17.89 / 0.488 | 17.88 / 0.488 | 17.99 / 0.815 |
| Haza Hillside 2023/2020 | 11.2 | 17.32 / 0.411 | 16.3 / 0.404 | 16.67 / 0.405 | 17.35 / 0.552 | 16.85 / 0.548 | 17.94 / 0.560 | 17.94 / 0.561 | 17.91 / 0.561 | 17.47 / 0.816 |
| La Horra 2020/2017 | 15.9 | 16.62 / 0.225 | 16.32 / 0.222 | 16.4 / 0.222 | 17.28 / 0.366 | 17.03 / 0.347 | 17.34 / 0.360 | 17.36 / 0.360 | 17.37 / 0.360 | 19.59 / 0.780 |
| La Horra 2023/2017 | 22.9 | 17.72 / 0.263 | 17.31 / 0.260 | 17.43 / 0.259 | 17.86 / 0.391 | 17.91 / 0.382 | 18.18 / 0.395 | 18.23 / 0.389 | 18.24 / 0.389 | 20.25 / 0.789 |
| La Horra 2023/2020 | 18.0 | 17.87 / 0.264 | 17.43 / 0.261 | 17.61 / 0.261 | 18.3 / 0.424 | 18.2 / 0.418 | 18.7 / 0.431 | 18.81 / 0.434 | 18.84 / 0.436 | 20.45 / 0.789 |
| Pedrosa Duero 2020/2017 | 8.8 | 15.53 / 0.150 | 15.31 / 0.147 | 15.37 / 0.147 | 16.94 / 0.408 | 16.53 / 0.378 | 16.96 / 0.401 | 16.96 / 0.396 | 16.95 / 0.394 | 24.26 / 0.978 |
| Pedrosa Duero 2023/2017 | 11.1 | 17.12 / 0.165 | 16.89 / 0.161 | 16.94 / 0.161 | 17.74 / 0.348 | 17.59 / 0.332 | 17.85 / 0.346 | 17.85 / 0.341 | 17.86 / 0.341 | 20.21 / 0.766 |
| Pedrosa Duero 2023/2020 | 13.4 | 17.28 / 0.166 | 17.02 / 0.163 | 17.14 / 0.164 | 17.87 / 0.398 | 17.83 / 0.397 | 18.06 / 0.403 | 18.15 / 0.405 | 18.16 / 0.405 | 20.42 / 0.764 |
| Roa Duero 2020/2017 | 8.5 | 16.13 / 0.185 | 15.6 / 0.179 | 16.18 / 0.189 | 17.21 / 0.409 | 17.38 / 0.395 | 17.77 / 0.417 | 17.96 / 0.419 | 18.0 / 0.420 | 21.87 / 0.946 |
| Roa Duero 2023/2017 | 8.3 | 17.22 / 0.277 | 17.17 / 0.275 | 17.31 / 0.277 | 16.8 / 0.370 | 17.38 / 0.366 | 17.42 / 0.376 | 17.5 / 0.378 | 17.55 / 0.379 | 22.54 / 0.945 |
| Roa Duero 2023/2020 | 7.0 | 17.23 / 0.277 | 17.15 / 0.275 | 17.32 / 0.278 | 16.86 / 0.338 | 17.07 / 0.336 | 17.03 / 0.343 | 17.07 / 0.344 | 17.09 / 0.344 | 22.42 / 0.942 |

**Medias (PSNR-Y / SSIM-Y · PSNR zona estable · PSNR zona con cambio):**

- Bicúbica: 17.653 / 0.251 · estable 17.551 · cambio 18.309
- SISR publicado: 17.182 / 0.247 · estable 17.225 · cambio 16.828
- MISR 16: 17.436 / 0.248 · estable 17.377 · cambio 17.638
- PNOA ancla: 18.264 / 0.434 · estable 18.737 · cambio 15.792
- RefSR honesta: 17.983 / 0.413 · estable 18.114 · cambio 16.942
- Fusión B-18: 18.514 / 0.438 · estable 18.698 · cambio 17.128
- Fusión B-21: 18.605 / 0.438 · estable 18.709 · cambio 17.678
- **Fusión B-23 (LOSO)**: 18.614 / 0.438 · estable 18.704 · cambio 17.76
- RefSR circular ⚠️: 21.088 / 0.845 · estable 21.523 · cambio 18.941
- Puerta B18 frente al cambio real PNOA→PNOA: precisión 0.61, exhaustividad 0.30 (umbral 0,5)
- Puerta B21 frente al cambio real PNOA→PNOA: precisión 0.80, exhaustividad 0.42 (umbral 0,5)
- Puerta B23 frente al cambio real PNOA→PNOA: precisión 0.78, exhaustividad 0.46 (umbral 0,5)
- **B-21** gana a PNOA ancla en PSNR en **17/18** (pierde en 1), en SSIM en **12/18**; gana a B-18 en PSNR en **14/18**.
- **B-23** gana a PNOA ancla en PSNR en **16/18**; gana a B-21 en **11/18**.

Fusión B-18 gana a PNOA ancla en PSNR en **16/18** casos y en SSIM en **14/18**; gana a RefSR honesta en PSNR en **16/18**.

## Casos de CALIBRACIÓN (dentro de muestra, optimistas) · 3 casos

| Caso | cambio % | Bicúbica | SISR publicado | MISR 16 | PNOA ancla | RefSR honesta | Fusión B-18 | Fusión B-21 | **Fusión B-23 (LOSO)** | RefSR circular ⚠️ |
|---|---|---|---|---|---|---|---|---|---|---|
| Fuentecén (núcleo) 2020/2017 | 10.9 | 16.27 / 0.215 | 15.84 / 0.212 | 16.08 / 0.212 | 16.77 / 0.390 | 16.43 / 0.348 | 17.05 / 0.398 | 16.87 / 0.358 | 16.87 / 0.358 | 18.88 / 0.771 |
| Fuentecén (núcleo) 2023/2017 | 17.7 | 17.25 / 0.232 | 16.68 / 0.227 | 16.98 / 0.228 | 17.26 / 0.371 | 17.14 / 0.356 | 17.57 / 0.367 | 17.71 / 0.366 | 17.71 / 0.366 | 19.3 / 0.769 |
| Fuentecén (núcleo) 2023/2020 | 13.5 | 17.31 / 0.233 | 16.69 / 0.227 | 17.05 / 0.229 | 18.98 / 0.568 | 18.11 / 0.522 | 19.57 / 0.575 | 19.78 / 0.576 | 19.75 / 0.577 | 19.3 / 0.768 |

**Medias (PSNR-Y / SSIM-Y · PSNR zona estable · PSNR zona con cambio):**

- Bicúbica: 16.943 / 0.227 · estable 16.84 · cambio 17.66
- SISR publicado: 16.403 / 0.222 · estable 16.413 · cambio 16.45
- MISR 16: 16.703 / 0.223 · estable 16.65 · cambio 17.09
- PNOA ancla: 17.67 / 0.443 · estable 18.247 · cambio 15.163
- RefSR honesta: 17.227 / 0.409 · estable 17.32 · cambio 16.757
- Fusión B-18: 18.063 / 0.447 · estable 18.273 · cambio 16.893
- Fusión B-21: 18.12 / 0.433 · estable 18.22 · cambio 17.49
- **Fusión B-23 (LOSO)**: 18.11 / 0.433 · estable 18.207 · cambio 17.49
- RefSR circular ⚠️: 19.16 / 0.769 · estable 19.37 · cambio 18.247
- Puerta B18 frente al cambio real PNOA→PNOA: precisión 0.56, exhaustividad 0.30 (umbral 0,5)
- Puerta B21 frente al cambio real PNOA→PNOA: precisión 0.80, exhaustividad 0.50 (umbral 0,5)
- Puerta B23 frente al cambio real PNOA→PNOA: precisión 0.76, exhaustividad 0.52 (umbral 0,5)
- **B-21** gana a PNOA ancla en PSNR en **3/3** (pierde en 0), en SSIM en **1/3**; gana a B-18 en PSNR en **2/3**.
- **B-23** gana a PNOA ancla en PSNR en **3/3**; gana a B-21 en **0/3**.

Fusión B-18 gana a PNOA ancla en PSNR en **3/3** casos y en SSIM en **2/3**; gana a RefSR honesta en PSNR en **3/3**.

⚠️ `RefSR circular` usa la propia verdad como ancla: solo sirve para cuantificar la inflación de la métrica publicada.
