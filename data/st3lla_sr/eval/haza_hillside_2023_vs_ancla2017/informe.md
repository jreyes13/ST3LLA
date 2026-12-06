# Evaluación honesta · Haza Hillside · verdad PNOA2023 · ancla PNOA2017

Generado 2026-12-06 15:05:58 · código `2e7c196` · 1.53 m/px · S2 objetivo `S2A_30TVM_20230720_0_L2A` · cambio 2017→2023: 11.8 % · fusión calibrada en: fuentecen 2023/ancla 2020, fuentecen 2020/ancla 2017

| Método | PSNR-Y | ΔPSNR vs bicúbica | SSIM-Y | PSNR-Y estable | PSNR-Y cambio | Res. efectiva FRC 0.5 (m) | FRC 1/7 (m) | Despl. (px) |
|---|---|---|---|---|---|---|---|---|
| `nearest` | 17.77 | -0.03 | 0.4056 | 17.66 | 18.71 | 12.72 | 10.23 | +0.7,+0.5 |
| `bicubic` | 17.8 | +0.00 | 0.4131 | 17.69 | 18.73 | 12.72 | 10.23 | +0.5,+0.3 |
| `sisr` | 16.72 | -1.08 | 0.4067 | 16.66 | 17.17 | 12.93 | 10.64 | +0.2,+0.2 |
| `sisr_publicado` | 16.72 | -1.08 | 0.4066 | 16.66 | 17.17 | 12.93 | 10.64 | +0.2,+0.2 |
| `sisr_color_propio` | 14.83 | -2.97 | 0.3962 | 14.88 | 14.44 | 14.1 | 11.1 | -0.0,+0.4 |
| `misr16` | 17.22 | -0.58 | 0.4077 | 17.1 | 18.22 | 13.15 | 10.09 | -0.5,+2.6 |
| `pnoa_ancla` | 17.9 | +0.10 | 0.4699 | 18.88 | 13.92 | 4.06 | 1.53 | -0.2,-0.0 |
| `refsr_honesta` | 17.07 | -0.73 | 0.4727 | 17.06 | 17.17 | 4.22 | 1.53 | -0.1,+0.0 |
| `refsr_circular` | 17.99 | +0.19 | 0.8152 | 17.98 | 18.1 | 1.53 | 1.53 | +0.0,+0.0 |
| `fusion_b18` | 17.66 | -0.14 | 0.4843 | 17.88 | 16.27 | 4.06 | 1.53 | -0.2,-0.0 |
| `fusion_b21` | 17.89 | +0.09 | 0.488 | 17.99 | 17.19 | 4.06 | 1.53 | -0.2,-0.0 |
| `fusion_b23` | 17.88 | +0.08 | 0.4878 | 17.98 | 17.2 | 4.06 | 1.53 | -0.2,-0.0 |

**Notas**

- Métricas tipo cPSNR (PROBA-V): por método, mejor desplazamiento sub-píxel (≤8 px) + ajuste lineal de brillo, sobre luminancia.
- La entrada S2 se ajusta en color a la PNOA ancla (no a la verdad).
- La escena S2 objetivo se elige como la más parecida a la verdad a 10 m (el IGN solo publica el año de vuelo); igual para todos los métodos.
- Resolución efectiva = GSD equivalente por FRC (0.5 y 1/7), limitada por el muestreo de la verdad (px_m).
- refsr_circular usa la propia verdad como ancla: NO es válido, solo cuantifica la circularidad de la métrica publicada.
- fusion_b18: parámetros calibrados en OTRO par de años o sitio (ver fusion_b18_calibracion); nunca con esta verdad.
- En sitios distintos de Fuentecén, la red SISR/MISR vio esa zona en entrenamiento (no es hold-out para ellas; sí para la fusión).
