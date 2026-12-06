# Evaluación honesta · Fuentelisendo · verdad PNOA2023 · ancla PNOA2020

Generado 2026-12-06 15:06:05 · código `2e7c196` · 1.53 m/px · S2 objetivo `S2A_30TVM_20230717_0_L2A` · cambio 2020→2023: 2.6 % · fusión calibrada en: fuentecen 2023/ancla 2020, fuentecen 2020/ancla 2017

| Método | PSNR-Y | ΔPSNR vs bicúbica | SSIM-Y | PSNR-Y estable | PSNR-Y cambio | Res. efectiva FRC 0.5 (m) | FRC 1/7 (m) | Despl. (px) |
|---|---|---|---|---|---|---|---|---|
| `nearest` | 20.21 | -0.01 | 0.1794 | 20.31 | 17.62 | None | 10.5 | -0.3,-0.9 |
| `bicubic` | 20.22 | +0.00 | 0.1799 | 20.32 | 17.64 | None | 10.5 | -0.2,-0.7 |
| `sisr` | 20.18 | -0.04 | 0.1783 | 20.27 | 17.76 | 14.35 | 10.5 | -0.4,-0.8 |
| `sisr_publicado` | 20.18 | -0.04 | 0.1783 | 20.27 | 17.76 | 14.35 | 10.5 | -0.4,-0.8 |
| `sisr_color_propio` | 18.91 | -1.31 | 0.1686 | 19.23 | 13.33 | None | 312.81 | -0.2,-1.1 |
| `misr16` | 19.95 | -0.27 | 0.1765 | 20.1 | 16.43 | 14.35 | 10.79 | -3.1,-0.7 |
| `pnoa_ancla` | 21.32 | +1.10 | 0.4597 | 21.55 | 16.6 | None | 1.8 | +0.1,-1.6 |
| `refsr_honesta` | 21.34 | +1.12 | 0.4485 | 21.47 | 18.05 | 3.07 | 1.8 | +0.1,-1.6 |
| `refsr_circular` | 27.94 | +7.72 | 0.9697 | 28.36 | 21.39 | 1.53 | 1.53 | -0.0,-0.0 |
| `fusion_b18` | 21.32 | +1.10 | 0.4602 | 21.55 | 16.66 | None | 1.8 | +0.1,-1.6 |
| `fusion_b21` | 21.43 | +1.21 | 0.4624 | 21.57 | 18.07 | None | 1.8 | +0.1,-1.6 |
| `fusion_b23` | 21.43 | +1.21 | 0.4629 | 21.56 | 18.16 | None | 1.8 | +0.1,-1.6 |

**Notas**

- Métricas tipo cPSNR (PROBA-V): por método, mejor desplazamiento sub-píxel (≤8 px) + ajuste lineal de brillo, sobre luminancia.
- La entrada S2 se ajusta en color a la PNOA ancla (no a la verdad).
- La escena S2 objetivo se elige como la más parecida a la verdad a 10 m (el IGN solo publica el año de vuelo); igual para todos los métodos.
- Resolución efectiva = GSD equivalente por FRC (0.5 y 1/7), limitada por el muestreo de la verdad (px_m).
- refsr_circular usa la propia verdad como ancla: NO es válido, solo cuantifica la circularidad de la métrica publicada.
- fusion_b18: parámetros calibrados en OTRO par de años o sitio (ver fusion_b18_calibracion); nunca con esta verdad.
- En sitios distintos de Fuentecén, la red SISR/MISR vio esa zona en entrenamiento (no es hold-out para ellas; sí para la fusión).
