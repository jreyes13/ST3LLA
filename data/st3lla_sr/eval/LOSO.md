# B-23 · Puerta de cambio leave-one-site-out · 2026-12-06 15:03

21 casos (7 sitios × pares 2023/2020, 2020/2017, 2023/2017). En cada sitio, la puerta B-23 se entrenó con los otros 6 sitios. B-21 usa el modelo de Fuentecén (en los casos de Fuentecén es dentro de muestra).

| Método | PSNR-Y | SSIM-Y | PSNR zona estable | PSNR zona con cambio |
|---|---|---|---|---|
| Bicúbica (S2) | 17.551 | 0.248 | 17.449 | 18.217 |
| PNOA ancla tal cual | 18.179 | 0.435 | 18.667 | 15.702 |
| Fusión B-18 | 18.45 | 0.439 | 18.637 | 17.094 |
| Fusión B-21 (entrenada solo en Fuentecén) | 18.536 | 0.438 | 18.64 | 17.651 |
| Fusión B-23 · 19 rasgos (LOSO) | 18.54 | 0.438 | 18.633 | 17.715 |
| Fusión B-23 · 17 rasgos sin temporales (LOSO) | 18.542 | 0.438 | 18.633 | 17.721 |

- AUC medio de la puerta (sitio no visto): completo 0.919 (AP 0.707) · sin temporales 0.92 (AP 0.711)
- **Variante elegida por la regla fijada:** `sin_temporal`
- Fusión B-23 · 17 rasgos sin temporales (LOSO) frente a PNOA ancla en PSNR: gana 19, pierde 2 de 21
- Fusión B-23 · 17 rasgos sin temporales (LOSO) frente a B-21: gana 11, pierde 5 de 21
- Fusión B-23 · 17 rasgos sin temporales (LOSO) frente a B-18: gana 16, pierde 4 de 21

| Caso | cambio % | PNOA ancla | B-18 | B-21 | B-23 elegida | AUC puerta |
|---|---|---|---|---|---|---|
| castrillo_vega 2023/2020 | 22.5 | 18.3 | 19.04 | 19.37 | 19.4 | 0.95 |
| castrillo_vega 2020/2017 | 14.4 | 16.72 | 17.0 | 17.0 | 17.0 | 0.898 |
| castrillo_vega 2023/2017 | 21.0 | 17.22 | 17.52 | 17.66 | 17.66 | 0.914 |
| fuentecen 2023/2020 | 13.5 | 18.98 | 19.57 | 19.78 | 19.75 | 0.939 |
| fuentecen 2020/2017 | 10.9 | 16.77 | 17.05 | 16.87 | 16.87 | 0.928 |
| fuentecen 2023/2017 | 17.7 | 17.26 | 17.57 | 17.71 | 17.71 | 0.927 |
| fuentelisendo 2023/2020 | 2.6 | 21.32 | 21.32 | 21.43 | 21.43 | 0.98 |
| fuentelisendo 2020/2017 | 4.4 | 22.53 | 22.54 | 22.55 | 22.51 | 0.921 |
| fuentelisendo 2023/2017 | 8.7 | 21.21 | 21.23 | 21.4 | 21.42 | 0.978 |
| haza_hillside 2023/2020 | 11.2 | 17.35 | 17.94 | 17.94 | 17.91 | 0.958 |
| haza_hillside 2020/2017 | 9.8 | 19.34 | 19.7 | 19.76 | 19.78 | 0.897 |
| haza_hillside 2023/2017 | 11.8 | 17.9 | 17.66 | 17.89 | 17.88 | 0.918 |
| la_horra 2023/2020 | 18.0 | 18.3 | 18.7 | 18.81 | 18.84 | 0.902 |
| la_horra 2020/2017 | 15.9 | 17.28 | 17.34 | 17.36 | 17.37 | 0.85 |
| la_horra 2023/2017 | 22.9 | 17.86 | 18.18 | 18.23 | 18.24 | 0.886 |
| pedrosa_duero 2023/2020 | 13.4 | 17.87 | 18.06 | 18.15 | 18.16 | 0.875 |
| pedrosa_duero 2020/2017 | 8.8 | 16.94 | 16.96 | 16.96 | 16.95 | 0.902 |
| pedrosa_duero 2023/2017 | 11.1 | 17.74 | 17.85 | 17.85 | 17.86 | 0.866 |
| roa_duero 2023/2020 | 7.0 | 16.86 | 17.03 | 17.07 | 17.09 | 0.895 |
| roa_duero 2020/2017 | 8.5 | 17.21 | 17.77 | 17.96 | 18.0 | 0.966 |
| roa_duero 2023/2017 | 8.3 | 16.8 | 17.42 | 17.5 | 17.55 | 0.961 |

Media de PSNR-Y por par de años:

- 2023/2020: Bicúbica 17.803 · PNOA ancla tal cual 18.426 · Fusión B-18 18.809 · Fusión B-21 18.936 · Fusión B-23 · 19 rasgos 18.94 · Fusión B-23 · 17 rasgos sin temporales 18.94
- 2020/2017: Bicúbica 17.05 · PNOA ancla tal cual 18.113 · Fusión B-18 18.337 · Fusión B-21 18.351 · Fusión B-23 · 19 rasgos 18.353 · Fusión B-23 · 17 rasgos sin temporales 18.354
- 2023/2017: Bicúbica 17.801 · PNOA ancla tal cual 17.999 · Fusión B-18 18.204 · Fusión B-21 18.32 · Fusión B-23 · 19 rasgos 18.329 · Fusión B-23 · 17 rasgos sin temporales 18.331
