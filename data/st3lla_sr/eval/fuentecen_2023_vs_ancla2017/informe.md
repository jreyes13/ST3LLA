# Evaluación honesta · Fuentecén (núcleo) · verdad PNOA2023 · ancla PNOA2017

Generado 2026-12-06 15:04:15 · código `2e7c196` · 1.53 m/px · S2 objetivo `S2A_30TVM_20230720_0_L2A` · cambio 2017→2023: 17.7 % · fusión calibrada en: fuentecen 2023/ancla 2020, fuentecen 2020/ancla 2017

| Método | PSNR-Y | ΔPSNR vs bicúbica | SSIM-Y | PSNR-Y estable | PSNR-Y cambio | Res. efectiva FRC 0.5 (m) | FRC 1/7 (m) | Despl. (px) |
|---|---|---|---|---|---|---|---|---|
| `nearest` | 17.22 | -0.03 | 0.2263 | 17.09 | 17.84 | 14.09 | 10.64 | +0.1,+0.1 |
| `bicubic` | 17.25 | +0.00 | 0.232 | 17.13 | 17.87 | 14.09 | 10.64 | -0.0,+0.1 |
| `sisr` | 16.68 | -0.57 | 0.2271 | 16.8 | 16.16 | 14.09 | 9.84 | -0.2,-0.0 |
| `sisr_publicado` | 16.68 | -0.57 | 0.2271 | 16.8 | 16.16 | 14.09 | 9.84 | -0.2,-0.0 |
| `sisr_color_propio` | 15.74 | -1.51 | 0.2211 | 16.1 | 14.37 | 223.5 | 10.64 | -0.4,-0.1 |
| `misr16` | 16.98 | -0.27 | 0.2281 | 16.94 | 17.22 | 15.19 | 10.64 | -1.8,+1.9 |
| `pnoa_ancla` | 17.26 | +0.01 | 0.371 | 17.76 | 15.49 | 14.62 | 2.84 | -0.2,-0.3 |
| `refsr_honesta` | 17.14 | -0.11 | 0.356 | 17.34 | 16.31 | 12.93 | 2.84 | -0.2,-0.3 |
| `refsr_circular` | 19.3 | +2.05 | 0.7691 | 19.78 | 17.59 | 1.53 | 1.53 | -0.0,+0.0 |
| `fusion_b18` | 17.57 | +0.32 | 0.367 | 17.76 | 16.78 | 14.62 | 2.84 | -0.2,-0.3 |
| `fusion_b21` | 17.71 | +0.46 | 0.3659 | 17.78 | 17.42 | 14.09 | 2.84 | -0.3,-0.3 |
| `fusion_b23` | 17.71 | +0.46 | 0.3659 | 17.77 | 17.44 | 14.09 | 2.84 | -0.3,-0.3 |

**Notas**

- Métricas tipo cPSNR (PROBA-V): por método, mejor desplazamiento sub-píxel (≤8 px) + ajuste lineal de brillo, sobre luminancia.
- La entrada S2 se ajusta en color a la PNOA ancla (no a la verdad).
- La escena S2 objetivo se elige como la más parecida a la verdad a 10 m (el IGN solo publica el año de vuelo); igual para todos los métodos.
- Resolución efectiva = GSD equivalente por FRC (0.5 y 1/7), limitada por el muestreo de la verdad (px_m).
- refsr_circular usa la propia verdad como ancla: NO es válido, solo cuantifica la circularidad de la métrica publicada.
- fusion_b18: parámetros calibrados en OTRO par de años o sitio (ver fusion_b18_calibracion); nunca con esta verdad.
- En sitios distintos de Fuentecén, la red SISR/MISR vio esa zona en entrenamiento (no es hold-out para ellas; sí para la fusión).
