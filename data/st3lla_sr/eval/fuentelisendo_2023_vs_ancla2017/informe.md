# Evaluación honesta · Fuentelisendo · verdad PNOA2023 · ancla PNOA2017

Generado 2026-12-06 15:06:18 · código `2e7c196` · 1.53 m/px · S2 objetivo `S2A_30TVM_20230717_0_L2A` · cambio 2017→2023: 8.7 % · fusión calibrada en: fuentecen 2023/ancla 2020, fuentecen 2020/ancla 2017

| Método | PSNR-Y | ΔPSNR vs bicúbica | SSIM-Y | PSNR-Y estable | PSNR-Y cambio | Res. efectiva FRC 0.5 (m) | FRC 1/7 (m) | Despl. (px) |
|---|---|---|---|---|---|---|---|---|
| `nearest` | 20.18 | -0.01 | 0.1792 | 20.19 | 20.06 | None | 10.5 | -0.3,-0.9 |
| `bicubic` | 20.19 | +0.00 | 0.1795 | 20.2 | 20.08 | None | 10.5 | -0.2,-0.7 |
| `sisr` | 18.96 | -1.23 | 0.1665 | 20.04 | 13.76 | None | None | -0.4,-0.8 |
| `sisr_publicado` | 18.96 | -1.23 | 0.1664 | 20.04 | 13.76 | None | None | -0.4,-0.8 |
| `sisr_color_propio` | 18.91 | -1.28 | 0.1686 | 19.66 | 14.66 | None | 312.81 | -0.2,-1.1 |
| `misr16` | 19.93 | -0.26 | 0.1762 | 20.07 | 18.7 | 14.35 | 10.79 | -2.9,-0.7 |
| `pnoa_ancla` | 21.21 | +1.02 | 0.451 | 21.5 | 18.99 | None | 1.9 | -0.1,-1.9 |
| `refsr_honesta` | 19.73 | -0.46 | 0.327 | 20.78 | 14.58 | None | None | -0.1,-1.9 |
| `refsr_circular` | 21.25 | +1.06 | 0.8023 | 24.66 | 12.97 | None | None | -0.0,-0.0 |
| `fusion_b18` | 21.23 | +1.04 | 0.4527 | 21.49 | 19.16 | None | 1.9 | -0.1,-1.9 |
| `fusion_b21` | 21.4 | +1.21 | 0.4598 | 21.51 | 20.37 | None | 1.9 | -0.1,-1.9 |
| `fusion_b23` | 21.42 | +1.23 | 0.4608 | 21.5 | 20.62 | None | 1.9 | -0.1,-1.9 |

**Notas**

- Métricas tipo cPSNR (PROBA-V): por método, mejor desplazamiento sub-píxel (≤8 px) + ajuste lineal de brillo, sobre luminancia.
- La entrada S2 se ajusta en color a la PNOA ancla (no a la verdad).
- La escena S2 objetivo se elige como la más parecida a la verdad a 10 m (el IGN solo publica el año de vuelo); igual para todos los métodos.
- Resolución efectiva = GSD equivalente por FRC (0.5 y 1/7), limitada por el muestreo de la verdad (px_m).
- refsr_circular usa la propia verdad como ancla: NO es válido, solo cuantifica la circularidad de la métrica publicada.
- fusion_b18: parámetros calibrados en OTRO par de años o sitio (ver fusion_b18_calibracion); nunca con esta verdad.
- En sitios distintos de Fuentecén, la red SISR/MISR vio esa zona en entrenamiento (no es hold-out para ellas; sí para la fusión).
