# Evaluación honesta · Haza Hillside · verdad PNOA2023 · ancla PNOA2020

Generado 2026-12-06 15:05:45 · código `2e7c196` · 1.53 m/px · S2 objetivo `S2A_30TVM_20230720_0_L2A` · cambio 2020→2023: 11.2 % · fusión calibrada en: fuentecen 2023/ancla 2020, fuentecen 2020/ancla 2017

| Método | PSNR-Y | ΔPSNR vs bicúbica | SSIM-Y | PSNR-Y estable | PSNR-Y cambio | Res. efectiva FRC 0.5 (m) | FRC 1/7 (m) | Despl. (px) |
|---|---|---|---|---|---|---|---|---|
| `nearest` | 17.3 | -0.02 | 0.4054 | 17.52 | 15.86 | 12.72 | 10.23 | +0.7,+0.5 |
| `bicubic` | 17.32 | +0.00 | 0.411 | 17.54 | 15.87 | 12.72 | 10.23 | +0.5,+0.3 |
| `sisr` | 16.3 | -1.02 | 0.4045 | 16.7 | 13.99 | 12.93 | 10.64 | +0.1,+0.3 |
| `sisr_publicado` | 16.3 | -1.02 | 0.4044 | 16.7 | 13.99 | 12.93 | 10.64 | +0.1,+0.2 |
| `sisr_color_propio` | 14.83 | -2.49 | 0.3962 | 15.69 | 10.98 | 14.1 | 11.1 | -0.0,+0.4 |
| `misr16` | 16.67 | -0.65 | 0.4046 | 16.97 | 14.77 | 13.37 | 10.09 | -0.1,+2.4 |
| `pnoa_ancla` | 17.35 | +0.03 | 0.5517 | 18.48 | 12.85 | 2.15 | 1.53 | -0.0,-0.0 |
| `refsr_honesta` | 16.85 | -0.47 | 0.5476 | 17.4 | 13.96 | 2.15 | 1.53 | -0.0,-0.0 |
| `refsr_circular` | 17.47 | +0.15 | 0.8157 | 18.09 | 14.33 | 1.53 | 1.53 | +0.0,+0.0 |
| `fusion_b18` | 17.94 | +0.62 | 0.5602 | 18.58 | 14.75 | 2.15 | 1.53 | -0.0,-0.0 |
| `fusion_b21` | 17.94 | +0.62 | 0.5612 | 18.45 | 15.19 | 2.15 | 1.53 | -0.0,-0.0 |
| `fusion_b23` | 17.91 | +0.59 | 0.5609 | 18.39 | 15.26 | 2.15 | 1.53 | -0.0,-0.0 |

**Notas**

- Métricas tipo cPSNR (PROBA-V): por método, mejor desplazamiento sub-píxel (≤8 px) + ajuste lineal de brillo, sobre luminancia.
- La entrada S2 se ajusta en color a la PNOA ancla (no a la verdad).
- La escena S2 objetivo se elige como la más parecida a la verdad a 10 m (el IGN solo publica el año de vuelo); igual para todos los métodos.
- Resolución efectiva = GSD equivalente por FRC (0.5 y 1/7), limitada por el muestreo de la verdad (px_m).
- refsr_circular usa la propia verdad como ancla: NO es válido, solo cuantifica la circularidad de la métrica publicada.
- fusion_b18: parámetros calibrados en OTRO par de años o sitio (ver fusion_b18_calibracion); nunca con esta verdad.
- En sitios distintos de Fuentecén, la red SISR/MISR vio esa zona en entrenamiento (no es hold-out para ellas; sí para la fusión).
