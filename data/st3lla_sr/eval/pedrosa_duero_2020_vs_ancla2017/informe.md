# Evaluación honesta · Pedrosa Duero · verdad PNOA2020 · ancla PNOA2017

Generado 2026-12-06 15:04:49 · código `2e7c196` · 1.53 m/px · S2 objetivo `S2A_30TVM_20200804_0_L2A` · cambio 2017→2020: 8.8 % · fusión calibrada en: fuentecen 2023/ancla 2020, fuentecen 2020/ancla 2017

| Método | PSNR-Y | ΔPSNR vs bicúbica | SSIM-Y | PSNR-Y estable | PSNR-Y cambio | Res. efectiva FRC 0.5 (m) | FRC 1/7 (m) | Despl. (px) |
|---|---|---|---|---|---|---|---|---|
| `nearest` | 15.51 | -0.02 | 0.1476 | 15.37 | 17.25 | 14.09 | 10.93 | +0.6,+0.5 |
| `bicubic` | 15.53 | +0.00 | 0.1496 | 15.39 | 17.28 | 14.34 | 10.93 | +0.5,+0.4 |
| `sisr` | 15.31 | -0.22 | 0.1473 | 15.21 | 16.5 | 14.09 | 11.09 | +0.4,+0.1 |
| `sisr_publicado` | 15.31 | -0.22 | 0.1473 | 15.21 | 16.5 | 14.09 | 11.09 | +0.4,+0.1 |
| `sisr_color_propio` | 14.76 | -0.77 | 0.1443 | 14.74 | 14.97 | None | None | -0.1,+0.8 |
| `misr16` | 15.37 | -0.16 | 0.1474 | 15.26 | 16.67 | 17.18 | 10.93 | -1.1,+2.5 |
| `pnoa_ancla` | 16.94 | +1.41 | 0.4081 | 16.99 | 16.37 | 2.38 | 1.53 | -0.1,+0.1 |
| `refsr_honesta` | 16.53 | +1.00 | 0.3782 | 16.47 | 17.12 | 2.38 | 1.53 | -0.1,+0.1 |
| `refsr_circular` | 24.26 | +8.73 | 0.978 | 24.46 | 22.63 | 1.53 | 1.53 | +0.0,+0.0 |
| `fusion_b18` | 16.96 | +1.43 | 0.4011 | 16.97 | 16.88 | 2.38 | 1.53 | -0.1,+0.1 |
| `fusion_b21` | 16.96 | +1.43 | 0.3963 | 16.94 | 17.21 | 2.38 | 1.53 | -0.1,+0.1 |
| `fusion_b23` | 16.95 | +1.42 | 0.3938 | 16.92 | 17.23 | 2.38 | 1.53 | -0.1,+0.1 |

**Notas**

- Métricas tipo cPSNR (PROBA-V): por método, mejor desplazamiento sub-píxel (≤8 px) + ajuste lineal de brillo, sobre luminancia.
- La entrada S2 se ajusta en color a la PNOA ancla (no a la verdad).
- La escena S2 objetivo se elige como la más parecida a la verdad a 10 m (el IGN solo publica el año de vuelo); igual para todos los métodos.
- Resolución efectiva = GSD equivalente por FRC (0.5 y 1/7), limitada por el muestreo de la verdad (px_m).
- refsr_circular usa la propia verdad como ancla: NO es válido, solo cuantifica la circularidad de la métrica publicada.
- fusion_b18: parámetros calibrados en OTRO par de años o sitio (ver fusion_b18_calibracion); nunca con esta verdad.
- En sitios distintos de Fuentecén, la red SISR/MISR vio esa zona en entrenamiento (no es hold-out para ellas; sí para la fusión).
