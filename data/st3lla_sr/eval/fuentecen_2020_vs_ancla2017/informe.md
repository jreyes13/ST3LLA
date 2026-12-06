# Evaluación honesta · Fuentecén (núcleo) · verdad PNOA2020 · ancla PNOA2017

Generado 2026-12-06 15:04:09 · código `2e7c196` · 1.53 m/px · S2 objetivo `S2A_30TVM_20200903_0_L2A` · cambio 2017→2020: 10.9 % · fusión calibrada en: fuentecen 2023/ancla 2020, fuentecen 2020/ancla 2017

| Método | PSNR-Y | ΔPSNR vs bicúbica | SSIM-Y | PSNR-Y estable | PSNR-Y cambio | Res. efectiva FRC 0.5 (m) | FRC 1/7 (m) | Despl. (px) |
|---|---|---|---|---|---|---|---|---|
| `nearest` | 16.25 | -0.02 | 0.2116 | 16.29 | 15.96 | 12.93 | 10.79 | +0.7,+0.1 |
| `bicubic` | 16.27 | +0.00 | 0.215 | 16.31 | 15.97 | 12.93 | 10.79 | +0.5,+0.1 |
| `sisr` | 15.84 | -0.43 | 0.2117 | 15.87 | 15.57 | 14.35 | 10.36 | +0.5,-0.0 |
| `sisr_publicado` | 15.84 | -0.43 | 0.2116 | 15.88 | 15.57 | 14.35 | 10.36 | +0.5,-0.1 |
| `sisr_color_propio` | 14.72 | -1.55 | 0.2044 | 14.93 | 13.28 | None | 10.5 | +0.6,+0.0 |
| `misr16` | 16.08 | -0.19 | 0.2123 | 16.14 | 15.68 | 15.19 | 11.26 | -1.5,+1.6 |
| `pnoa_ancla` | 16.77 | +0.50 | 0.3904 | 17.25 | 14.09 | 13.37 | 2.02 | -0.1,-0.2 |
| `refsr_honesta` | 16.43 | +0.16 | 0.3483 | 16.49 | 15.94 | 12.32 | 2.03 | -0.1,-0.2 |
| `refsr_circular` | 18.88 | +2.61 | 0.7708 | 18.98 | 18.11 | 1.53 | 1.53 | +0.0,-0.0 |
| `fusion_b18` | 17.05 | +0.78 | 0.3981 | 17.29 | 15.45 | 13.15 | 2.02 | -0.1,-0.2 |
| `fusion_b21` | 16.87 | +0.60 | 0.3581 | 17.03 | 15.75 | 13.15 | 2.04 | -0.1,-0.2 |
| `fusion_b23` | 16.87 | +0.60 | 0.3579 | 17.02 | 15.76 | 13.15 | 2.04 | -0.1,-0.2 |

**Notas**

- Métricas tipo cPSNR (PROBA-V): por método, mejor desplazamiento sub-píxel (≤8 px) + ajuste lineal de brillo, sobre luminancia.
- La entrada S2 se ajusta en color a la PNOA ancla (no a la verdad).
- La escena S2 objetivo se elige como la más parecida a la verdad a 10 m (el IGN solo publica el año de vuelo); igual para todos los métodos.
- Resolución efectiva = GSD equivalente por FRC (0.5 y 1/7), limitada por el muestreo de la verdad (px_m).
- refsr_circular usa la propia verdad como ancla: NO es válido, solo cuantifica la circularidad de la métrica publicada.
- fusion_b18: parámetros calibrados en OTRO par de años o sitio (ver fusion_b18_calibracion); nunca con esta verdad.
- En sitios distintos de Fuentecén, la red SISR/MISR vio esa zona en entrenamiento (no es hold-out para ellas; sí para la fusión).
