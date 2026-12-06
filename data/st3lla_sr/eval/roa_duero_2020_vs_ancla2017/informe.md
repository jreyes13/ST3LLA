# Evaluación honesta · Roa Duero · verdad PNOA2020 · ancla PNOA2017

Generado 2026-12-06 15:04:29 · código `2e7c196` · 1.53 m/px · S2 objetivo `S2A_30TVM_20200804_0_L2A` · cambio 2017→2020: 8.5 % · fusión calibrada en: fuentecen 2023/ancla 2020, fuentecen 2020/ancla 2017

| Método | PSNR-Y | ΔPSNR vs bicúbica | SSIM-Y | PSNR-Y estable | PSNR-Y cambio | Res. efectiva FRC 0.5 (m) | FRC 1/7 (m) | Despl. (px) |
|---|---|---|---|---|---|---|---|---|
| `nearest` | 16.06 | -0.07 | 0.176 | 15.97 | 17.17 | 17.57 | 12.71 | -0.0,-0.1 |
| `bicubic` | 16.13 | +0.00 | 0.1855 | 16.04 | 17.25 | 17.57 | 12.71 | +0.2,-0.1 |
| `sisr` | 15.6 | -0.53 | 0.1791 | 15.6 | 15.62 | 17.57 | 12.92 | +0.1,-0.2 |
| `sisr_publicado` | 15.6 | -0.53 | 0.179 | 15.6 | 15.62 | 17.57 | 12.92 | +0.1,-0.2 |
| `sisr_color_propio` | 14.24 | -1.89 | 0.1704 | 14.31 | 13.58 | None | 104.24 | +0.1,+0.3 |
| `misr16` | 16.18 | +0.05 | 0.1887 | 16.13 | 16.77 | 17.97 | 13.14 | -3.7,+2.0 |
| `pnoa_ancla` | 17.21 | +1.08 | 0.4088 | 18.08 | 12.53 | 3.73 | 1.53 | -0.1,+0.0 |
| `refsr_honesta` | 17.38 | +1.25 | 0.3945 | 17.6 | 15.55 | 3.73 | 1.53 | -0.1,+0.0 |
| `refsr_circular` | 21.87 | +5.74 | 0.9455 | 22.43 | 18.23 | 1.53 | 1.53 | -0.0,-0.0 |
| `fusion_b18` | 17.77 | +1.64 | 0.4172 | 18.22 | 14.65 | 3.71 | 1.53 | -0.1,+0.0 |
| `fusion_b21` | 17.96 | +1.83 | 0.4195 | 18.25 | 15.71 | 3.71 | 1.53 | -0.1,+0.0 |
| `fusion_b23` | 18.0 | +1.87 | 0.4201 | 18.26 | 15.9 | 3.71 | 1.53 | -0.1,+0.0 |

**Notas**

- Métricas tipo cPSNR (PROBA-V): por método, mejor desplazamiento sub-píxel (≤8 px) + ajuste lineal de brillo, sobre luminancia.
- La entrada S2 se ajusta en color a la PNOA ancla (no a la verdad).
- La escena S2 objetivo se elige como la más parecida a la verdad a 10 m (el IGN solo publica el año de vuelo); igual para todos los métodos.
- Resolución efectiva = GSD equivalente por FRC (0.5 y 1/7), limitada por el muestreo de la verdad (px_m).
- refsr_circular usa la propia verdad como ancla: NO es válido, solo cuantifica la circularidad de la métrica publicada.
- fusion_b18: parámetros calibrados en OTRO par de años o sitio (ver fusion_b18_calibracion); nunca con esta verdad.
- En sitios distintos de Fuentecén, la red SISR/MISR vio esa zona en entrenamiento (no es hold-out para ellas; sí para la fusión).
