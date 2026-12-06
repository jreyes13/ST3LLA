# Evaluación honesta · La Horra · verdad PNOA2023 · ancla PNOA2017

Generado 2026-12-06 15:05:17 · código `2e7c196` · 1.53 m/px · S2 objetivo `S2A_30TVM_20230720_0_L2A` · cambio 2017→2023: 22.9 % · fusión calibrada en: fuentecen 2023/ancla 2020, fuentecen 2020/ancla 2017

| Método | PSNR-Y | ΔPSNR vs bicúbica | SSIM-Y | PSNR-Y estable | PSNR-Y cambio | Res. efectiva FRC 0.5 (m) | FRC 1/7 (m) | Despl. (px) |
|---|---|---|---|---|---|---|---|---|
| `nearest` | 17.69 | -0.03 | 0.2579 | 17.53 | 18.3 | 13.59 | 11.41 | -0.2,+0.4 |
| `bicubic` | 17.72 | +0.00 | 0.2631 | 17.56 | 18.32 | 13.36 | 11.41 | -0.5,+0.4 |
| `sisr` | 17.31 | -0.41 | 0.2597 | 17.23 | 17.59 | 13.36 | 11.58 | -0.9,+0.5 |
| `sisr_publicado` | 17.31 | -0.41 | 0.2597 | 17.23 | 17.59 | 13.36 | 11.58 | -0.9,+0.5 |
| `sisr_color_propio` | 16.68 | -1.04 | 0.2561 | 16.74 | 16.49 | None | 312.62 | -2.5,+0.9 |
| `misr16` | 17.43 | -0.29 | 0.2594 | 17.3 | 17.87 | 15.18 | 11.58 | -0.7,+2.5 |
| `pnoa_ancla` | 17.86 | +0.14 | 0.3909 | 18.33 | 16.58 | None | None | +0.0,-0.9 |
| `refsr_honesta` | 17.91 | +0.19 | 0.3824 | 17.93 | 17.85 | 10.78 | 1.53 | +0.0,-0.8 |
| `refsr_circular` | 20.25 | +2.53 | 0.7892 | 20.34 | 19.96 | 1.53 | 1.53 | -0.0,+0.0 |
| `fusion_b18` | 18.18 | +0.46 | 0.3952 | 18.37 | 17.59 | 10.63 | 1.53 | +0.0,-0.8 |
| `fusion_b21` | 18.23 | +0.51 | 0.3893 | 18.33 | 17.91 | 10.63 | 1.53 | +0.0,-0.8 |
| `fusion_b23` | 18.24 | +0.52 | 0.3894 | 18.32 | 17.98 | 10.63 | 1.53 | +0.0,-0.8 |

**Notas**

- Métricas tipo cPSNR (PROBA-V): por método, mejor desplazamiento sub-píxel (≤8 px) + ajuste lineal de brillo, sobre luminancia.
- La entrada S2 se ajusta en color a la PNOA ancla (no a la verdad).
- La escena S2 objetivo se elige como la más parecida a la verdad a 10 m (el IGN solo publica el año de vuelo); igual para todos los métodos.
- Resolución efectiva = GSD equivalente por FRC (0.5 y 1/7), limitada por el muestreo de la verdad (px_m).
- refsr_circular usa la propia verdad como ancla: NO es válido, solo cuantifica la circularidad de la métrica publicada.
- fusion_b18: parámetros calibrados en OTRO par de años o sitio (ver fusion_b18_calibracion); nunca con esta verdad.
- En sitios distintos de Fuentecén, la red SISR/MISR vio esa zona en entrenamiento (no es hold-out para ellas; sí para la fusión).
