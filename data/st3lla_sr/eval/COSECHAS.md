# Pilar 1b · Cosechas D.O. Ribera del Duero vs Sentinel-2 · 2026-12-07 11:57

Validación dejando un año fuera (LOYO), 2017-2026 (n = 10). Kilos: `data/st3lla_sr/ribera_harvests_oficiales.csv` (Consejo Regulador; 2026 provisional, citado por la prensa). Modelo principal fijado antes de ver resultados: kilos ~ NDVI de julio sobre la máscara de viña.

- Zona: [-4.0, 41.61, -3.765, 41.752] (≈19×15 km, 7 pueblos), rejilla de 20 m. Máscara de viña (proxy fenológico): 4854 ha; recintos SIGPAC de viñedo de Fuentecén dentro de la máscara: 29%.
- Ventanas sin dato suficiente: 2017 mayo (0% observado).

| Modelo | MAE (M kg) | RMSE | R² LOYO | MAPE |
|---|---|---|---|---|
| Trivial: media del resto de años | 17.9 | 23.4 | -0.235 | 21.0 % |
| Trivial: igual que el año anterior | 29.6 | 38.18 | -2.287 | 33.0 % |
| Trivial: tendencia lineal | 17.52 | 24.78 | -0.385 | 20.4 % |
| **Principal: NDVI de julio (lineal)** | 17.59 | 24.11 | -0.31 | 20.8 % |
| NDVI de agosto (lineal) | 19.25 | 25.49 | -0.464 | 22.5 % |
| Modelo antiguo de la web (4 variables, 1 escena) | 15.33 | 20.79 | 0.026 | 18.3 % |

| Año | Kilos (M) | NDVI mayo | NDVI julio | NDVI agosto | Predicción principal | Escenas (may/jul/ago) |
|---|---|---|---|---|---|---|
| 2017 | 55.23 | — | 0.284 | 0.289 | 106.3 | 0/4/7 |
| 2018 | 125.44 | 0.228 | 0.344 | 0.374 | 113.2 | 6/15/20 |
| 2019 | 96.53 | 0.202 | 0.294 | 0.313 | 91.3 | 18/24/22 |
| 2020 | 123.19 | 0.243 | 0.335 | 0.332 | 109.6 | 16/28/20 |
| 2021 | 109.91 | 0.232 | 0.336 | 0.341 | 111.2 | 10/27/26 |
| 2022 | 105.03 | 0.226 | 0.304 | 0.300 | 95.5 | 11/13/11 |
| 2023 | 117.62 | 0.213 | 0.317 | 0.313 | 101.0 | 8/15/11 |
| 2024 | 95.50 | 0.233 | 0.372 | 0.376 | 142.5 | 5/10/10 |
| 2025 | 129.56 | 0.259 | 0.372 | 0.357 | 126.3 | 7/23/13 |
| 2026 | 124.10 | 0.273 | 0.332 | 0.321 | 108.0 | 8/21/13 |

- Correlación de rangos (Spearman) NDVI vs kilos: julio 0.576, agosto 0.418.
- El mejor modelo trivial es «Trivial: tendencia lineal» (MAE 17.52 M kg). El modelo principal NO supera a ese modelo trivial.
- Limitaciones: 10 años; la máscara de viña es un proxy (no SIGPAC de toda la D.O.); la zona cubre una parte de la D.O. (que se extiende por Burgos, Valladolid, Soria y Segovia).
- Código `016097a`.

