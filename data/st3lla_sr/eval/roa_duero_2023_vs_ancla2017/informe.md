# Evaluación honesta · Roa Duero · verdad PNOA2023 · ancla PNOA2017

Generado 2026-12-06 15:04:36 · código `2e7c196` · 1.53 m/px · S2 objetivo `S2A_30TVM_20230720_0_L2A` · cambio 2017→2023: 8.3 % · fusión calibrada en: fuentecen 2023/ancla 2020, fuentecen 2020/ancla 2017

| Método | PSNR-Y | ΔPSNR vs bicúbica | SSIM-Y | PSNR-Y estable | PSNR-Y cambio | Res. efectiva FRC 0.5 (m) | FRC 1/7 (m) | Despl. (px) |
|---|---|---|---|---|---|---|---|---|
| `nearest` | 17.12 | -0.10 | 0.2595 | 17.11 | 17.23 | 14.09 | 11.58 | +0.8,-0.2 |
| `bicubic` | 17.22 | +0.00 | 0.2766 | 17.21 | 17.38 | 14.09 | 11.58 | +0.8,-0.2 |
| `sisr` | 17.17 | -0.05 | 0.2753 | 17.4 | 15.16 | 14.35 | 11.58 | +1.2,-0.1 |
| `sisr_publicado` | 17.17 | -0.05 | 0.2751 | 17.4 | 15.16 | 14.35 | 11.58 | +1.2,-0.1 |
| `sisr_color_propio` | 15.03 | -2.19 | 0.26 | 15.27 | 13.0 | None | 12.31 | +1.2,-0.1 |
| `misr16` | 17.31 | +0.09 | 0.2772 | 17.39 | 16.47 | 17.18 | 11.76 | -3.2,+2.0 |
| `pnoa_ancla` | 16.8 | -0.42 | 0.3702 | 17.57 | 12.29 | 14.35 | 3.13 | -0.4,-0.9 |
| `refsr_honesta` | 17.38 | +0.16 | 0.3664 | 17.65 | 15.11 | 12.71 | 3.13 | -0.5,-0.9 |
| `refsr_circular` | 22.54 | +5.32 | 0.9454 | 23.43 | 17.7 | 1.53 | 1.53 | +0.0,+0.0 |
| `fusion_b18` | 17.42 | +0.20 | 0.3764 | 17.67 | 15.35 | 13.6 | 3.13 | -0.5,-0.9 |
| `fusion_b21` | 17.5 | +0.28 | 0.3779 | 17.7 | 15.78 | 12.92 | 3.13 | -0.4,-0.9 |
| `fusion_b23` | 17.55 | +0.33 | 0.3786 | 17.73 | 15.95 | 12.92 | 3.13 | -0.5,-0.9 |

**Notas**

- Métricas tipo cPSNR (PROBA-V): por método, mejor desplazamiento sub-píxel (≤8 px) + ajuste lineal de brillo, sobre luminancia.
- La entrada S2 se ajusta en color a la PNOA ancla (no a la verdad).
- La escena S2 objetivo se elige como la más parecida a la verdad a 10 m (el IGN solo publica el año de vuelo); igual para todos los métodos.
- Resolución efectiva = GSD equivalente por FRC (0.5 y 1/7), limitada por el muestreo de la verdad (px_m).
- refsr_circular usa la propia verdad como ancla: NO es válido, solo cuantifica la circularidad de la métrica publicada.
- fusion_b18: parámetros calibrados en OTRO par de años o sitio (ver fusion_b18_calibracion); nunca con esta verdad.
- En sitios distintos de Fuentecén, la red SISR/MISR vio esa zona en entrenamiento (no es hold-out para ellas; sí para la fusión).
