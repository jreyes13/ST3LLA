# Evaluación honesta · Pedrosa Duero · verdad PNOA2023 · ancla PNOA2017

Generado 2026-12-06 15:04:56 · código `2e7c196` · 1.53 m/px · S2 objetivo `S2A_30TVM_20230720_0_L2A` · cambio 2017→2023: 11.1 % · fusión calibrada en: fuentecen 2023/ancla 2020, fuentecen 2020/ancla 2017

| Método | PSNR-Y | ΔPSNR vs bicúbica | SSIM-Y | PSNR-Y estable | PSNR-Y cambio | Res. efectiva FRC 0.5 (m) | FRC 1/7 (m) | Despl. (px) |
|---|---|---|---|---|---|---|---|---|
| `nearest` | 17.1 | -0.02 | 0.1616 | 17.04 | 17.62 | 13.36 | 10.64 | +0.6,-0.0 |
| `bicubic` | 17.12 | +0.00 | 0.1645 | 17.06 | 17.66 | 13.6 | 10.64 | +0.5,-0.1 |
| `sisr` | 16.89 | -0.23 | 0.1612 | 16.85 | 17.27 | 13.36 | 10.64 | +0.3,+0.0 |
| `sisr_publicado` | 16.89 | -0.23 | 0.1612 | 16.85 | 17.27 | 13.36 | 10.64 | +0.3,+0.0 |
| `sisr_color_propio` | 16.27 | -0.85 | 0.1583 | 16.27 | 16.24 | None | None | -0.5,+0.1 |
| `misr16` | 16.94 | -0.18 | 0.1614 | 16.9 | 17.28 | 15.48 | 11.09 | -1.4,+2.1 |
| `pnoa_ancla` | 17.74 | +0.62 | 0.3485 | 17.94 | 16.43 | 12.71 | 2.1 | +0.0,-0.9 |
| `refsr_honesta` | 17.59 | +0.47 | 0.3315 | 17.58 | 17.61 | 12.31 | 2.1 | +0.1,-0.9 |
| `refsr_circular` | 20.21 | +3.09 | 0.766 | 20.23 | 20.06 | 1.53 | 1.53 | +0.0,+0.0 |
| `fusion_b18` | 17.85 | +0.73 | 0.3462 | 17.94 | 17.2 | 12.51 | 2.1 | +0.1,-0.9 |
| `fusion_b21` | 17.85 | +0.73 | 0.3409 | 17.93 | 17.29 | 12.51 | 2.1 | +0.1,-0.9 |
| `fusion_b23` | 17.86 | +0.74 | 0.3405 | 17.93 | 17.4 | 12.51 | 2.11 | +0.1,-0.9 |

**Notas**

- Métricas tipo cPSNR (PROBA-V): por método, mejor desplazamiento sub-píxel (≤8 px) + ajuste lineal de brillo, sobre luminancia.
- La entrada S2 se ajusta en color a la PNOA ancla (no a la verdad).
- La escena S2 objetivo se elige como la más parecida a la verdad a 10 m (el IGN solo publica el año de vuelo); igual para todos los métodos.
- Resolución efectiva = GSD equivalente por FRC (0.5 y 1/7), limitada por el muestreo de la verdad (px_m).
- refsr_circular usa la propia verdad como ancla: NO es válido, solo cuantifica la circularidad de la métrica publicada.
- fusion_b18: parámetros calibrados en OTRO par de años o sitio (ver fusion_b18_calibracion); nunca con esta verdad.
- En sitios distintos de Fuentecén, la red SISR/MISR vio esa zona en entrenamiento (no es hold-out para ellas; sí para la fusión).
