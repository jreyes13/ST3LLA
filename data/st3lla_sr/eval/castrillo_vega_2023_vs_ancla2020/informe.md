# Evaluación honesta · Castrillo Vega · verdad PNOA2023 · ancla PNOA2020

Generado 2026-12-06 15:05:23 · código `2e7c196` · 1.53 m/px · S2 objetivo `S2A_30TVM_20230720_0_L2A` · cambio 2020→2023: 22.5 % · fusión calibrada en: fuentecen 2023/ancla 2020, fuentecen 2020/ancla 2017

| Método | PSNR-Y | ΔPSNR vs bicúbica | SSIM-Y | PSNR-Y estable | PSNR-Y cambio | Res. efectiva FRC 0.5 (m) | FRC 1/7 (m) | Despl. (px) |
|---|---|---|---|---|---|---|---|---|
| `nearest` | 17.34 | -0.05 | 0.2755 | 16.76 | 20.3 | 12.72 | 10.64 | +0.5,-0.4 |
| `bicubic` | 17.39 | +0.00 | 0.2831 | 16.81 | 20.33 | 12.93 | 10.5 | +0.5,-0.4 |
| `sisr` | 17.03 | -0.36 | 0.2785 | 16.55 | 19.31 | 12.93 | 10.22 | +0.3,-0.5 |
| `sisr_publicado` | 17.03 | -0.36 | 0.2785 | 16.55 | 19.31 | 12.93 | 10.22 | +0.3,-0.5 |
| `sisr_color_propio` | 15.95 | -1.44 | 0.271 | 15.74 | 16.77 | None | 312.84 | -0.1,-0.5 |
| `misr16` | 17.18 | -0.21 | 0.2784 | 16.64 | 19.77 | 14.62 | 10.64 | -1.1,+1.3 |
| `pnoa_ancla` | 18.3 | +0.91 | 0.5378 | 18.9 | 16.68 | 2.58 | 1.53 | +0.0,-0.2 |
| `refsr_honesta` | 18.42 | +1.03 | 0.5117 | 18.11 | 19.71 | 2.58 | 1.53 | +0.0,-0.2 |
| `refsr_circular` | 20.1 | +2.71 | 0.7869 | 19.87 | 21.01 | 1.53 | 1.53 | +0.0,-0.0 |
| `fusion_b18` | 19.04 | +1.65 | 0.5542 | 19.05 | 19.03 | 2.58 | 1.53 | +0.0,-0.2 |
| `fusion_b21` | 19.37 | +1.98 | 0.5585 | 19.16 | 20.17 | 2.58 | 1.53 | +0.0,-0.2 |
| `fusion_b23` | 19.4 | +2.01 | 0.5577 | 19.16 | 20.33 | 2.58 | 1.53 | +0.0,-0.2 |

**Notas**

- Métricas tipo cPSNR (PROBA-V): por método, mejor desplazamiento sub-píxel (≤8 px) + ajuste lineal de brillo, sobre luminancia.
- La entrada S2 se ajusta en color a la PNOA ancla (no a la verdad).
- La escena S2 objetivo se elige como la más parecida a la verdad a 10 m (el IGN solo publica el año de vuelo); igual para todos los métodos.
- Resolución efectiva = GSD equivalente por FRC (0.5 y 1/7), limitada por el muestreo de la verdad (px_m).
- refsr_circular usa la propia verdad como ancla: NO es válido, solo cuantifica la circularidad de la métrica publicada.
- fusion_b18: parámetros calibrados en OTRO par de años o sitio (ver fusion_b18_calibracion); nunca con esta verdad.
- En sitios distintos de Fuentecén, la red SISR/MISR vio esa zona en entrenamiento (no es hold-out para ellas; sí para la fusión).
