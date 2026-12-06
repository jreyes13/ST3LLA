# Evaluación honesta · Castrillo Vega · verdad PNOA2023 · ancla PNOA2017

Generado 2026-12-06 15:05:38 · código `2e7c196` · 1.53 m/px · S2 objetivo `S2A_30TVM_20230720_0_L2A` · cambio 2017→2023: 21.0 % · fusión calibrada en: fuentecen 2023/ancla 2020, fuentecen 2020/ancla 2017

| Método | PSNR-Y | ΔPSNR vs bicúbica | SSIM-Y | PSNR-Y estable | PSNR-Y cambio | Res. efectiva FRC 0.5 (m) | FRC 1/7 (m) | Despl. (px) |
|---|---|---|---|---|---|---|---|---|
| `nearest` | 17.27 | -0.04 | 0.2756 | 16.95 | 18.75 | 12.72 | 10.64 | +0.5,-0.4 |
| `bicubic` | 17.31 | +0.00 | 0.2822 | 16.99 | 18.78 | 12.72 | 10.5 | +0.5,-0.4 |
| `sisr` | 16.93 | -0.38 | 0.2775 | 16.7 | 17.92 | 13.14 | 10.22 | +0.4,-0.5 |
| `sisr_publicado` | 16.93 | -0.38 | 0.2775 | 16.7 | 17.92 | 13.14 | 10.22 | +0.4,-0.5 |
| `sisr_color_propio` | 15.95 | -1.36 | 0.271 | 15.94 | 15.98 | None | 312.84 | -0.1,-0.5 |
| `misr16` | 17.09 | -0.22 | 0.2775 | 16.82 | 18.33 | 14.9 | 10.64 | -1.2,+1.5 |
| `pnoa_ancla` | 17.22 | -0.09 | 0.3877 | 17.58 | 16.1 | 14.9 | 2.54 | -0.3,-1.0 |
| `refsr_honesta` | 17.44 | +0.13 | 0.3813 | 17.28 | 18.13 | 12.93 | 2.54 | -0.3,-0.9 |
| `refsr_circular` | 19.91 | +2.60 | 0.7871 | 19.96 | 19.75 | 1.53 | 1.53 | +0.0,-0.0 |
| `fusion_b18` | 17.52 | +0.21 | 0.3846 | 17.52 | 17.51 | 14.62 | 2.54 | -0.3,-1.0 |
| `fusion_b21` | 17.66 | +0.35 | 0.3866 | 17.56 | 18.05 | 14.62 | 2.54 | -0.3,-1.0 |
| `fusion_b23` | 17.66 | +0.35 | 0.386 | 17.55 | 18.11 | 14.62 | 2.54 | -0.3,-1.0 |

**Notas**

- Métricas tipo cPSNR (PROBA-V): por método, mejor desplazamiento sub-píxel (≤8 px) + ajuste lineal de brillo, sobre luminancia.
- La entrada S2 se ajusta en color a la PNOA ancla (no a la verdad).
- La escena S2 objetivo se elige como la más parecida a la verdad a 10 m (el IGN solo publica el año de vuelo); igual para todos los métodos.
- Resolución efectiva = GSD equivalente por FRC (0.5 y 1/7), limitada por el muestreo de la verdad (px_m).
- refsr_circular usa la propia verdad como ancla: NO es válido, solo cuantifica la circularidad de la métrica publicada.
- fusion_b18: parámetros calibrados en OTRO par de años o sitio (ver fusion_b18_calibracion); nunca con esta verdad.
- En sitios distintos de Fuentecén, la red SISR/MISR vio esa zona en entrenamiento (no es hold-out para ellas; sí para la fusión).
