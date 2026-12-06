# Evaluación honesta · Castrillo Vega · verdad PNOA2020 · ancla PNOA2017

Generado 2026-12-06 15:05:31 · código `2e7c196` · 1.53 m/px · S2 objetivo `S2A_30TVM_20200824_1_L2A` · cambio 2017→2020: 14.4 % · fusión calibrada en: fuentecen 2023/ancla 2020, fuentecen 2020/ancla 2017

| Método | PSNR-Y | ΔPSNR vs bicúbica | SSIM-Y | PSNR-Y estable | PSNR-Y cambio | Res. efectiva FRC 0.5 (m) | FRC 1/7 (m) | Despl. (px) |
|---|---|---|---|---|---|---|---|---|
| `nearest` | 16.41 | -0.03 | 0.2345 | 16.31 | 17.08 | 12.32 | 10.22 | +0.6,-0.3 |
| `bicubic` | 16.44 | +0.00 | 0.2399 | 16.34 | 17.1 | 12.32 | 10.09 | +0.5,-0.2 |
| `sisr` | 15.99 | -0.45 | 0.2353 | 16.1 | 15.4 | 12.51 | 10.09 | +0.4,-0.5 |
| `sisr_publicado` | 15.99 | -0.45 | 0.2353 | 16.1 | 15.4 | 12.51 | 10.09 | +0.4,-0.5 |
| `sisr_color_propio` | 15.27 | -1.17 | 0.2309 | 15.56 | 13.84 | 173.8 | 10.22 | +0.3,-0.4 |
| `misr16` | 16.25 | -0.19 | 0.2363 | 16.2 | 16.51 | 12.93 | 10.64 | -1.3,+1.4 |
| `pnoa_ancla` | 16.72 | +0.28 | 0.3659 | 17.03 | 15.21 | 14.35 | 2.33 | -0.4,-0.5 |
| `refsr_honesta` | 16.62 | +0.18 | 0.3566 | 16.8 | 15.64 | 10.22 | 2.32 | -0.2,-0.5 |
| `refsr_circular` | 19.04 | +2.60 | 0.7778 | 19.52 | 16.95 | 1.53 | 1.53 | +0.0,-0.0 |
| `fusion_b18` | 17.0 | +0.56 | 0.3662 | 17.06 | 16.66 | 14.35 | 2.33 | -0.4,-0.5 |
| `fusion_b21` | 17.0 | +0.56 | 0.3645 | 17.05 | 16.74 | 14.35 | 2.33 | -0.4,-0.5 |
| `fusion_b23` | 17.0 | +0.56 | 0.3641 | 17.04 | 16.76 | 14.35 | 2.33 | -0.4,-0.5 |

**Notas**

- Métricas tipo cPSNR (PROBA-V): por método, mejor desplazamiento sub-píxel (≤8 px) + ajuste lineal de brillo, sobre luminancia.
- La entrada S2 se ajusta en color a la PNOA ancla (no a la verdad).
- La escena S2 objetivo se elige como la más parecida a la verdad a 10 m (el IGN solo publica el año de vuelo); igual para todos los métodos.
- Resolución efectiva = GSD equivalente por FRC (0.5 y 1/7), limitada por el muestreo de la verdad (px_m).
- refsr_circular usa la propia verdad como ancla: NO es válido, solo cuantifica la circularidad de la métrica publicada.
- fusion_b18: parámetros calibrados en OTRO par de años o sitio (ver fusion_b18_calibracion); nunca con esta verdad.
- En sitios distintos de Fuentecén, la red SISR/MISR vio esa zona en entrenamiento (no es hold-out para ellas; sí para la fusión).
