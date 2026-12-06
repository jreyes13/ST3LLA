# Evaluación honesta · La Horra · verdad PNOA2020 · ancla PNOA2017

Generado 2026-12-06 15:05:10 · código `2e7c196` · 1.53 m/px · S2 objetivo `S2A_30TVM_20200804_0_L2A` · cambio 2017→2020: 15.9 % · fusión calibrada en: fuentecen 2023/ancla 2020, fuentecen 2020/ancla 2017

| Método | PSNR-Y | ΔPSNR vs bicúbica | SSIM-Y | PSNR-Y estable | PSNR-Y cambio | Res. efectiva FRC 0.5 (m) | FRC 1/7 (m) | Despl. (px) |
|---|---|---|---|---|---|---|---|---|
| `nearest` | 16.6 | -0.02 | 0.2211 | 16.57 | 16.77 | 13.36 | 11.09 | -0.4,+0.3 |
| `bicubic` | 16.62 | +0.00 | 0.2245 | 16.59 | 16.78 | 13.36 | 11.09 | -0.5,+0.4 |
| `sisr` | 16.32 | -0.30 | 0.2221 | 16.31 | 16.35 | 13.36 | 11.41 | -0.9,+0.7 |
| `sisr_publicado` | 16.32 | -0.30 | 0.222 | 16.31 | 16.35 | 13.36 | 11.41 | -0.9,+0.7 |
| `sisr_color_propio` | 15.58 | -1.04 | 0.2156 | 15.64 | 15.29 | None | 312.62 | -8.0,+8.0 |
| `misr16` | 16.4 | -0.22 | 0.222 | 16.38 | 16.52 | 15.79 | 11.41 | -0.7,+3.3 |
| `pnoa_ancla` | 17.28 | +0.66 | 0.3659 | 17.55 | 16.06 | None | 1.53 | +0.0,-0.0 |
| `refsr_honesta` | 17.03 | +0.41 | 0.3472 | 17.1 | 16.7 | 4.12 | 1.53 | +0.0,-0.0 |
| `refsr_circular` | 19.59 | +2.97 | 0.78 | 19.6 | 19.57 | 1.53 | 1.53 | -0.0,+0.0 |
| `fusion_b18` | 17.34 | +0.72 | 0.3598 | 17.53 | 16.45 | 10.49 | 1.53 | +0.0,-0.0 |
| `fusion_b21` | 17.36 | +0.74 | 0.3603 | 17.53 | 16.59 | 4.12 | 1.53 | -0.0,-0.1 |
| `fusion_b23` | 17.37 | +0.75 | 0.3603 | 17.53 | 16.61 | 4.12 | 1.53 | -0.0,-0.1 |

**Notas**

- Métricas tipo cPSNR (PROBA-V): por método, mejor desplazamiento sub-píxel (≤8 px) + ajuste lineal de brillo, sobre luminancia.
- La entrada S2 se ajusta en color a la PNOA ancla (no a la verdad).
- La escena S2 objetivo se elige como la más parecida a la verdad a 10 m (el IGN solo publica el año de vuelo); igual para todos los métodos.
- Resolución efectiva = GSD equivalente por FRC (0.5 y 1/7), limitada por el muestreo de la verdad (px_m).
- refsr_circular usa la propia verdad como ancla: NO es válido, solo cuantifica la circularidad de la métrica publicada.
- fusion_b18: parámetros calibrados en OTRO par de años o sitio (ver fusion_b18_calibracion); nunca con esta verdad.
- En sitios distintos de Fuentecén, la red SISR/MISR vio esa zona en entrenamiento (no es hold-out para ellas; sí para la fusión).
