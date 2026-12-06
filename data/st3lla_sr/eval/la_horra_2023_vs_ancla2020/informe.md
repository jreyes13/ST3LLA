# Evaluación honesta · La Horra · verdad PNOA2023 · ancla PNOA2020

Generado 2026-12-06 15:05:03 · código `2e7c196` · 1.53 m/px · S2 objetivo `S2A_30TVM_20230720_0_L2A` · cambio 2020→2023: 18.0 % · fusión calibrada en: fuentecen 2023/ancla 2020, fuentecen 2020/ancla 2017

| Método | PSNR-Y | ΔPSNR vs bicúbica | SSIM-Y | PSNR-Y estable | PSNR-Y cambio | Res. efectiva FRC 0.5 (m) | FRC 1/7 (m) | Despl. (px) |
|---|---|---|---|---|---|---|---|---|
| `nearest` | 17.83 | -0.04 | 0.2571 | 17.49 | 19.8 | 13.59 | 11.41 | -0.3,+0.4 |
| `bicubic` | 17.87 | +0.00 | 0.264 | 17.53 | 19.83 | 13.36 | 11.25 | -0.5,+0.4 |
| `sisr` | 17.43 | -0.44 | 0.2605 | 17.19 | 18.75 | 13.36 | 11.41 | -1.1,+0.5 |
| `sisr_publicado` | 17.43 | -0.44 | 0.2605 | 17.19 | 18.75 | 13.36 | 11.41 | -1.1,+0.5 |
| `sisr_color_propio` | 16.68 | -1.19 | 0.2561 | 16.53 | 17.47 | None | 312.62 | -2.5,+0.9 |
| `misr16` | 17.61 | -0.26 | 0.2608 | 17.32 | 19.22 | 14.89 | 11.41 | -0.9,+2.8 |
| `pnoa_ancla` | 18.3 | +0.43 | 0.4244 | 18.63 | 17.06 | None | 1.75 | +0.1,-0.7 |
| `refsr_honesta` | 18.2 | +0.33 | 0.418 | 18.05 | 18.99 | 3.36 | 1.75 | +0.1,-0.7 |
| `refsr_circular` | 20.45 | +2.58 | 0.7886 | 20.37 | 20.81 | 1.53 | 1.53 | -0.0,+0.0 |
| `fusion_b18` | 18.7 | +0.83 | 0.4311 | 18.74 | 18.49 | 3.35 | 1.75 | +0.1,-0.7 |
| `fusion_b21` | 18.81 | +0.94 | 0.4339 | 18.73 | 19.16 | 3.35 | 1.75 | +0.1,-0.7 |
| `fusion_b23` | 18.84 | +0.97 | 0.4358 | 18.74 | 19.31 | 3.35 | 1.75 | +0.1,-0.7 |

**Notas**

- Métricas tipo cPSNR (PROBA-V): por método, mejor desplazamiento sub-píxel (≤8 px) + ajuste lineal de brillo, sobre luminancia.
- La entrada S2 se ajusta en color a la PNOA ancla (no a la verdad).
- La escena S2 objetivo se elige como la más parecida a la verdad a 10 m (el IGN solo publica el año de vuelo); igual para todos los métodos.
- Resolución efectiva = GSD equivalente por FRC (0.5 y 1/7), limitada por el muestreo de la verdad (px_m).
- refsr_circular usa la propia verdad como ancla: NO es válido, solo cuantifica la circularidad de la métrica publicada.
- fusion_b18: parámetros calibrados en OTRO par de años o sitio (ver fusion_b18_calibracion); nunca con esta verdad.
- En sitios distintos de Fuentecén, la red SISR/MISR vio esa zona en entrenamiento (no es hold-out para ellas; sí para la fusión).
