# Caso 3 · Deforestación en zonas productoras de café

## Objetivo

El caso más complejo: detectar y comparar la **deforestación asociada al café** en tres modelos
productivos muy distintos, combinando **óptico (Sentinel-2)** y **radar (Sentinel-1)**, que atraviesa
nubes, algo clave en el trópico.

| País | Zona | Modelo productivo |
|---|---|---|
| 🇧🇷 Brasil | Rondônia / frontera cafetalera | Café a pleno sol, mecanizado, desbroces geométricos grandes |
| 🇻🇳 Vietnam | Đắk Lắk (Tierras Altas Centrales) | Monocultivo intensivo de Robusta, mosaico agroforestal |
| 🇭🇳 Honduras | Montaña | Arábica bajo sombra, fragmentación difusa |

**Por qué es el más difícil:** no hay ortofoto PNOA, así que no existe RefSR. La resolución depende de
MISR y de Sentinel-1, y la nubosidad tropical limita las escenas ópticas limpias.

## Código y datos

- `st3lla_sequential_pipeline.py --stage stage4` → tiles reales S2 (`*_coffee_raw10m.png`,
  `*_coffee_sr_tc.jpg`) y S1 RTC (`*_coffee_s1_sar.jpg`) + índices de radar (RVI, VH/VV).
- Sección `coffee_deforestation_annex` de `data/st3lla_sr/st3lla_master_data.json`.

## Estado y problemas conocidos

- ⚠️ El pipeline v1 (`scripts/legacy_v1/analyze_use_cases.py::generate_deforestation_pattern_tile`)
  generó **imágenes sintéticas** (`data/copernicus/tiles/deforestation_*_s2.png`) dibujadas con
  funciones seno y ruido. **No son satelitales.** La web actual usa las tiles reales de stage4, pero los
  ficheros sintéticos siguen en el repo. → `H-08`, `B-07`
- Una sola fecha por país: **no hay serie temporal**, así que aún no se mide deforestación (que es un cambio
  en el tiempo), solo el estado actual. → `B-10`
- Desfase de fechas entre óptico y radar (p. ej. Brasil: S2 sep-2024, S1 dic-2025). → `H-09`
- Falta una verdad de referencia: Global Forest Watch / Hansen GFC, MapBiomas (Brasil), o la línea
  base de la normativa europea EUDR (31-12-2020). → `B-10`

## Siguientes pasos

1. Elegir para cada país un área con deforestación documentada y comprobable.
2. Construir series S1+S2 desde 2020 (fecha de corte del reglamento EUDR) hasta hoy.
3. Validar contra Hansen GFC / MapBiomas, con métricas de detección (precisión/exhaustividad) por año.
