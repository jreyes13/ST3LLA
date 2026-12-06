# Evaluación honesta · Fuentelisendo · verdad PNOA2020 · ancla PNOA2017

Generado 2026-12-06 15:06:12 · código `2e7c196` · 1.53 m/px · S2 objetivo `S2A_30TVM_20200804_0_L2A` · cambio 2017→2020: 4.4 % · fusión calibrada en: fuentecen 2023/ancla 2020, fuentecen 2020/ancla 2017

| Método | PSNR-Y | ΔPSNR vs bicúbica | SSIM-Y | PSNR-Y estable | PSNR-Y cambio | Res. efectiva FRC 0.5 (m) | FRC 1/7 (m) | Despl. (px) |
|---|---|---|---|---|---|---|---|---|
| `nearest` | 19.3 | -0.01 | 0.1504 | 19.24 | 21.02 | 13.84 | 10.5 | +1.0,+0.6 |
| `bicubic` | 19.31 | +0.00 | 0.1508 | 19.25 | 21.01 | 14.09 | 10.09 | +0.8,+0.5 |
| `sisr` | 18.92 | -0.39 | 0.1451 | 18.99 | 17.59 | 14.09 | 10.5 | +0.4,+0.3 |
| `sisr_publicado` | 18.92 | -0.39 | 0.1451 | 18.99 | 17.59 | 14.09 | 10.5 | +0.3,+0.3 |
| `sisr_color_propio` | 18.65 | -0.66 | 0.1466 | 18.72 | 17.42 | 14.35 | 10.64 | +0.6,+0.3 |
| `misr16` | 19.14 | -0.17 | 0.1483 | 19.14 | 19.1 | 14.35 | 10.79 | -2.2,+0.8 |
| `pnoa_ancla` | 22.53 | +3.22 | 0.6438 | 22.63 | 20.8 | 1.94 | 1.53 | -0.1,-0.0 |
| `refsr_honesta` | 20.71 | +1.40 | 0.5573 | 21.04 | 16.55 | 2.03 | 1.53 | -0.1,-0.0 |
| `refsr_circular` | 23.8 | +4.49 | 0.9388 | 24.83 | 16.32 | 1.53 | 1.53 | -0.0,+0.0 |
| `fusion_b18` | 22.54 | +3.23 | 0.644 | 22.63 | 20.92 | 1.94 | 1.53 | -0.1,-0.0 |
| `fusion_b21` | 22.55 | +3.24 | 0.645 | 22.63 | 21.19 | 1.94 | 1.53 | -0.1,-0.0 |
| `fusion_b23` | 22.51 | +3.20 | 0.6443 | 22.59 | 21.06 | 1.94 | 1.53 | -0.1,-0.0 |

**Notas**

- Métricas tipo cPSNR (PROBA-V): por método, mejor desplazamiento sub-píxel (≤8 px) + ajuste lineal de brillo, sobre luminancia.
- La entrada S2 se ajusta en color a la PNOA ancla (no a la verdad).
- La escena S2 objetivo se elige como la más parecida a la verdad a 10 m (el IGN solo publica el año de vuelo); igual para todos los métodos.
- Resolución efectiva = GSD equivalente por FRC (0.5 y 1/7), limitada por el muestreo de la verdad (px_m).
- refsr_circular usa la propia verdad como ancla: NO es válido, solo cuantifica la circularidad de la métrica publicada.
- fusion_b18: parámetros calibrados en OTRO par de años o sitio (ver fusion_b18_calibracion); nunca con esta verdad.
- En sitios distintos de Fuentecén, la red SISR/MISR vio esa zona en entrenamiento (no es hold-out para ellas; sí para la fusión).
