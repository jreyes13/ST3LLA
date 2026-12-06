# Evaluación honesta · Haza Hillside · verdad PNOA2020 · ancla PNOA2017

Generado 2026-12-06 15:05:51 · código `2e7c196` · 1.53 m/px · S2 objetivo `S2A_30TVM_20200804_0_L2A` · cambio 2017→2020: 9.8 % · fusión calibrada en: fuentecen 2023/ancla 2020, fuentecen 2020/ancla 2017

| Método | PSNR-Y | ΔPSNR vs bicúbica | SSIM-Y | PSNR-Y estable | PSNR-Y cambio | Res. efectiva FRC 0.5 (m) | FRC 1/7 (m) | Despl. (px) |
|---|---|---|---|---|---|---|---|---|
| `nearest` | 19.01 | -0.04 | 0.4017 | 19.03 | 18.84 | 12.72 | 10.79 | +0.7,+0.3 |
| `bicubic` | 19.05 | +0.00 | 0.4108 | 19.07 | 18.87 | 12.72 | 10.64 | +0.5,+0.3 |
| `sisr` | 18.04 | -1.01 | 0.4072 | 18.23 | 16.64 | 13.37 | 10.64 | +0.2,+0.1 |
| `sisr_publicado` | 18.04 | -1.01 | 0.4071 | 18.23 | 16.64 | 13.37 | 10.64 | +0.2,+0.1 |
| `sisr_color_propio` | 16.36 | -2.69 | 0.4009 | 16.72 | 14.02 | 14.1 | 11.42 | -0.4,+0.4 |
| `misr16` | 18.72 | -0.33 | 0.4081 | 18.76 | 18.43 | 13.37 | 9.72 | -0.7,+2.5 |
| `pnoa_ancla` | 19.34 | +0.29 | 0.4922 | 20.36 | 14.71 | 3.66 | 1.53 | -0.1,-0.0 |
| `refsr_honesta` | 18.59 | -0.46 | 0.4834 | 18.86 | 16.72 | 3.68 | 1.53 | -0.1,-0.0 |
| `refsr_circular` | 20.07 | +1.02 | 0.8198 | 20.43 | 17.75 | 1.53 | 1.53 | +0.0,+0.0 |
| `fusion_b18` | 19.7 | +0.65 | 0.4963 | 20.02 | 17.51 | 3.66 | 1.53 | -0.1,-0.0 |
| `fusion_b21` | 19.76 | +0.71 | 0.4962 | 20.02 | 17.92 | 3.66 | 1.53 | -0.1,-0.0 |
| `fusion_b23` | 19.78 | +0.73 | 0.4962 | 20.02 | 18.07 | 3.66 | 1.53 | -0.1,-0.0 |

**Notas**

- Métricas tipo cPSNR (PROBA-V): por método, mejor desplazamiento sub-píxel (≤8 px) + ajuste lineal de brillo, sobre luminancia.
- La entrada S2 se ajusta en color a la PNOA ancla (no a la verdad).
- La escena S2 objetivo se elige como la más parecida a la verdad a 10 m (el IGN solo publica el año de vuelo); igual para todos los métodos.
- Resolución efectiva = GSD equivalente por FRC (0.5 y 1/7), limitada por el muestreo de la verdad (px_m).
- refsr_circular usa la propia verdad como ancla: NO es válido, solo cuantifica la circularidad de la métrica publicada.
- fusion_b18: parámetros calibrados en OTRO par de años o sitio (ver fusion_b18_calibracion); nunca con esta verdad.
- En sitios distintos de Fuentecén, la red SISR/MISR vio esa zona en entrenamiento (no es hold-out para ellas; sí para la fusión).
