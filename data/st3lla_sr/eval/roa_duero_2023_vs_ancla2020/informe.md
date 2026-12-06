# Evaluación honesta · Roa Duero · verdad PNOA2023 · ancla PNOA2020

Generado 2026-12-06 15:04:22 · código `2e7c196` · 1.53 m/px · S2 objetivo `S2A_30TVM_20230720_0_L2A` · cambio 2020→2023: 7.0 % · fusión calibrada en: fuentecen 2023/ancla 2020, fuentecen 2020/ancla 2017

| Método | PSNR-Y | ΔPSNR vs bicúbica | SSIM-Y | PSNR-Y estable | PSNR-Y cambio | Res. efectiva FRC 0.5 (m) | FRC 1/7 (m) | Despl. (px) |
|---|---|---|---|---|---|---|---|---|
| `nearest` | 17.12 | -0.11 | 0.2595 | 17.03 | 18.66 | 14.09 | 11.58 | +0.8,-0.2 |
| `bicubic` | 17.23 | +0.00 | 0.2766 | 17.13 | 18.73 | 14.09 | 11.58 | +0.8,-0.2 |
| `sisr` | 17.15 | -0.08 | 0.2755 | 17.05 | 18.81 | 14.35 | 11.58 | +1.3,-0.1 |
| `sisr_publicado` | 17.15 | -0.08 | 0.2753 | 17.05 | 18.81 | 14.35 | 11.58 | +1.3,-0.1 |
| `sisr_color_propio` | 15.03 | -2.20 | 0.26 | 14.92 | 16.77 | None | 12.31 | +1.2,-0.1 |
| `misr16` | 17.32 | +0.09 | 0.2776 | 17.23 | 18.85 | 17.18 | 12.12 | -3.0,+2.1 |
| `pnoa_ancla` | 16.86 | -0.37 | 0.3376 | 17.05 | 14.96 | 13.6 | 3.31 | -0.4,-0.9 |
| `refsr_honesta` | 17.07 | -0.16 | 0.3355 | 17.01 | 17.99 | 11.25 | 3.31 | -0.4,-0.9 |
| `refsr_circular` | 22.42 | +5.19 | 0.9422 | 22.35 | 23.5 | 1.53 | 1.53 | +0.0,+0.0 |
| `fusion_b18` | 17.03 | -0.20 | 0.343 | 17.11 | 16.11 | 13.6 | 3.31 | -0.4,-0.9 |
| `fusion_b21` | 17.07 | -0.16 | 0.3436 | 17.13 | 16.3 | 13.6 | 3.31 | -0.4,-0.9 |
| `fusion_b23` | 17.09 | -0.14 | 0.3442 | 17.16 | 16.33 | 13.6 | 3.31 | -0.4,-0.9 |

**Notas**

- Métricas tipo cPSNR (PROBA-V): por método, mejor desplazamiento sub-píxel (≤8 px) + ajuste lineal de brillo, sobre luminancia.
- La entrada S2 se ajusta en color a la PNOA ancla (no a la verdad).
- La escena S2 objetivo se elige como la más parecida a la verdad a 10 m (el IGN solo publica el año de vuelo); igual para todos los métodos.
- Resolución efectiva = GSD equivalente por FRC (0.5 y 1/7), limitada por el muestreo de la verdad (px_m).
- refsr_circular usa la propia verdad como ancla: NO es válido, solo cuantifica la circularidad de la métrica publicada.
- fusion_b18: parámetros calibrados en OTRO par de años o sitio (ver fusion_b18_calibracion); nunca con esta verdad.
- En sitios distintos de Fuentecén, la red SISR/MISR vio esa zona en entrenamiento (no es hold-out para ellas; sí para la fusión).
