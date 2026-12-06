# Evaluación honesta · Fuentecén (núcleo) · verdad PNOA2023 · ancla PNOA2020

Generado 2026-12-06 15:04:01 · código `2e7c196` · 1.53 m/px · S2 objetivo `S2A_30TVM_20230720_0_L2A` · cambio 2020→2023: 13.5 % · fusión calibrada en: fuentecen 2023/ancla 2020, fuentecen 2020/ancla 2017

| Método | PSNR-Y | ΔPSNR vs bicúbica | SSIM-Y | PSNR-Y estable | PSNR-Y cambio | Res. efectiva FRC 0.5 (m) | FRC 1/7 (m) | Despl. (px) |
|---|---|---|---|---|---|---|---|---|
| `nearest` | 17.27 | -0.04 | 0.2261 | 17.04 | 19.1 | 14.09 | 10.64 | +0.1,+0.1 |
| `bicubic` | 17.31 | +0.00 | 0.2325 | 17.08 | 19.14 | 14.09 | 10.64 | -0.1,+0.1 |
| `sisr` | 16.68 | -0.63 | 0.2272 | 16.56 | 17.62 | 14.09 | 9.84 | -0.3,-0.1 |
| `sisr_publicado` | 16.69 | -0.62 | 0.2271 | 16.56 | 17.62 | 14.09 | 9.84 | -0.3,-0.1 |
| `sisr_color_propio` | 15.74 | -1.57 | 0.2211 | 15.79 | 15.41 | 223.5 | 10.64 | -0.4,-0.1 |
| `misr16` | 17.05 | -0.26 | 0.2289 | 16.87 | 18.37 | 15.19 | 10.64 | -1.4,+2.0 |
| `pnoa_ancla` | 18.98 | +1.67 | 0.5678 | 19.73 | 15.91 | 2.12 | 1.53 | -0.0,-0.0 |
| `refsr_honesta` | 18.11 | +0.80 | 0.5218 | 18.13 | 18.02 | 2.13 | 1.53 | -0.0,-0.0 |
| `refsr_circular` | 19.3 | +1.99 | 0.7682 | 19.35 | 19.04 | 1.53 | 1.53 | -0.0,+0.0 |
| `fusion_b18` | 19.57 | +2.26 | 0.5752 | 19.77 | 18.45 | 2.12 | 1.53 | -0.0,-0.0 |
| `fusion_b21` | 19.78 | +2.47 | 0.5762 | 19.85 | 19.3 | 2.12 | 1.53 | -0.0,-0.0 |
| `fusion_b23` | 19.75 | +2.44 | 0.5765 | 19.83 | 19.27 | 2.12 | 1.53 | -0.0,-0.0 |

**Notas**

- Métricas tipo cPSNR (PROBA-V): por método, mejor desplazamiento sub-píxel (≤8 px) + ajuste lineal de brillo, sobre luminancia.
- La entrada S2 se ajusta en color a la PNOA ancla (no a la verdad).
- La escena S2 objetivo se elige como la más parecida a la verdad a 10 m (el IGN solo publica el año de vuelo); igual para todos los métodos.
- Resolución efectiva = GSD equivalente por FRC (0.5 y 1/7), limitada por el muestreo de la verdad (px_m).
- refsr_circular usa la propia verdad como ancla: NO es válido, solo cuantifica la circularidad de la métrica publicada.
- fusion_b18: parámetros calibrados en OTRO par de años o sitio (ver fusion_b18_calibracion); nunca con esta verdad.
- En sitios distintos de Fuentecén, la red SISR/MISR vio esa zona en entrenamiento (no es hold-out para ellas; sí para la fusión).
