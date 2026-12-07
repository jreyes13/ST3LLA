# Pilar 3 · Pérdida de bosque en zonas cafeteras: Sentinel-2 vs Hansen GFC · 2026-12-07 11:57

Antes = estación seca de 2020 (corte EUDR 31-12-2020); después = estación seca de 2024. Dominio: bosque a finales de 2020 según Hansen (cobertura arbórea 2000 ≥ 30 %, sin pérdida 2001-2020). Predicción fija: ΔNBR < -0.15. Verdad: pérdida Hansen 2021-2024 (GFC-2024-v1.12). Rejilla de Hansen (≈ 28 m).

| Sitio | Escenas 2020/2024 | Observado (ambos años) | Bosque 2020 (ha) | Pérdida Hansen 21-24 (ha) | Pérdida S2 (ha) | Precisión | Recall | F1 | IoU |
|---|---|---|---|---|---|---|---|---|---|
| BRA | 15/15 | 99.7 % | 6364 | 215 | 288 | 0.582 | 0.78 | 0.666 | 0.5 |
| VNM | 15/15 | 98.3 % | 3715 | 51 | 404 | 0.086 | 0.681 | 0.153 | 0.083 |
| HND | 15/10 | 100.0 % | 11502 | 744 | 631 | 0.506 | 0.429 | 0.464 | 0.302 |

Colores de la imagen de detección: verde = acierto (S2 y Hansen ven pérdida), magenta = solo S2, amarillo = solo Hansen.
F1 con otros umbrales (informativo, no se usa para elegir): BRA -0.05: 0.467, -0.1: 0.605, -0.15: 0.666, -0.2: 0.695, -0.3: 0.669; VNM -0.05: 0.066, -0.1: 0.102, -0.15: 0.153, -0.2: 0.22, -0.3: 0.323; HND -0.05: 0.361, -0.1: 0.45, -0.15: 0.464, -0.2: 0.422, -0.3: 0.246.
- Hansen detecta pérdida de cubierta arbórea con Landsat; no distingue café de pasto u otros cultivos ni es verdad de campo.
- Pendiente (B-10): radar Sentinel-1 para las zonas nubosas y validación con MapBiomas en Brasil.
- Código `016097a`.

