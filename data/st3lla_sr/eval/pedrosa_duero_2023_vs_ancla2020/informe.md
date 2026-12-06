# Evaluación honesta · Pedrosa Duero · verdad PNOA2023 · ancla PNOA2020

Generado 2026-12-06 15:04:42 · código `2e7c196` · 1.53 m/px · S2 objetivo `S2A_30TVM_20230720_0_L2A` · cambio 2020→2023: 13.4 % · fusión calibrada en: fuentecen 2023/ancla 2020, fuentecen 2020/ancla 2017

| Método | PSNR-Y | ΔPSNR vs bicúbica | SSIM-Y | PSNR-Y estable | PSNR-Y cambio | Res. efectiva FRC 0.5 (m) | FRC 1/7 (m) | Despl. (px) |
|---|---|---|---|---|---|---|---|---|
| `nearest` | 17.24 | -0.04 | 0.162 | 17.15 | 17.88 | 13.84 | 10.64 | +0.5,-0.1 |
| `bicubic` | 17.28 | +0.00 | 0.1664 | 17.19 | 17.93 | 13.84 | 10.64 | +0.4,-0.1 |
| `sisr` | 17.02 | -0.26 | 0.1626 | 16.97 | 17.32 | 13.6 | 10.49 | +0.3,-0.0 |
| `sisr_publicado` | 17.02 | -0.26 | 0.1625 | 16.97 | 17.32 | 13.6 | 10.49 | +0.3,-0.0 |
| `sisr_color_propio` | 16.27 | -1.01 | 0.1583 | 16.27 | 16.23 | None | None | -0.5,+0.1 |
| `misr16` | 17.14 | -0.14 | 0.1637 | 17.08 | 17.58 | 15.18 | 11.09 | -1.6,+2.3 |
| `pnoa_ancla` | 17.87 | +0.59 | 0.3977 | 18.21 | 16.12 | 10.22 | 2.12 | +0.2,-0.9 |
| `refsr_honesta` | 17.83 | +0.55 | 0.3973 | 17.87 | 17.53 | 10.22 | 2.12 | +0.2,-0.9 |
| `refsr_circular` | 20.42 | +3.14 | 0.7643 | 20.51 | 19.91 | 1.53 | 1.53 | +0.0,+0.0 |
| `fusion_b18` | 18.06 | +0.78 | 0.4029 | 18.23 | 17.11 | 11.58 | 2.12 | +0.2,-0.9 |
| `fusion_b21` | 18.15 | +0.87 | 0.4053 | 18.29 | 17.36 | 10.22 | 2.12 | +0.2,-0.9 |
| `fusion_b23` | 18.16 | +0.88 | 0.4045 | 18.29 | 17.4 | 10.22 | 2.12 | +0.2,-0.9 |

**Notas**

- Métricas tipo cPSNR (PROBA-V): por método, mejor desplazamiento sub-píxel (≤8 px) + ajuste lineal de brillo, sobre luminancia.
- La entrada S2 se ajusta en color a la PNOA ancla (no a la verdad).
- La escena S2 objetivo se elige como la más parecida a la verdad a 10 m (el IGN solo publica el año de vuelo); igual para todos los métodos.
- Resolución efectiva = GSD equivalente por FRC (0.5 y 1/7), limitada por el muestreo de la verdad (px_m).
- refsr_circular usa la propia verdad como ancla: NO es válido, solo cuantifica la circularidad de la métrica publicada.
- fusion_b18: parámetros calibrados en OTRO par de años o sitio (ver fusion_b18_calibracion); nunca con esta verdad.
- En sitios distintos de Fuentecén, la red SISR/MISR vio esa zona en entrenamiento (no es hold-out para ellas; sí para la fusión).
