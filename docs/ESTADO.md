# Estado del proyecto y hallazgos

> Última revisión: **2026-12-07 09:15** (B-24 obras + banco externo ESA OpenSR, Claude). Antes: 2026-12-06 (B-23, B-22). Datos:
> `st3lla_master_data.json` regenerado en local el 2026-12-06 (stage2 + `build_web_eval.py`), **no desplegado**. Actualiza este documento cuando cambie una métrica o se cierre un hallazgo, y anótalo en `TRAZA.md`.

## 1. Métricas vigentes

### Super-resolución en Fuentecén (`levels_benchmark`) · ⚠️ RETIRADO de la web el 2026-12-06

Ahora está en `fuentecen_sr.levels_benchmark_retirado` del master JSON. La web muestra `fuentecen_sr.honest_eval`
(21 casos, ver B-23 más abajo). Se conserva aquí como registro:

| ID | Nivel | PSNR (dB) | SSIM | `eff_res_m` publicado | ¿Medido? |
|---|---|---|---|---|---|
| `raw_10m` | Sentinel-2 bruto | 16,99 | 0,2537 | 10 | — |
| `bicubic` | Bicúbica | 17,22 | 0,2753 | 10 | — |
| `sisr` | IA 1 imagen (CleanRRDB-8B) | 17,25 | 0,2734 | 2,2 | ❌ escrito a mano |
| `misr` | Deep MISR 16 órbitas | 17,17 | 0,2728 | 1,7 | ❌ escrito a mano |
| `refsr` | RefSR (sep-2026) | 19,50 | 0,8877 | 0,5 | ❌ y métrica circular |
| `gan_limit` | PatchGAN puro | 16,79 | 0,2443 | 2,1 | ❌ |

**Lectura:** hoy, ninguna técnica sin referencia supera de forma significativa a la bicúbica. Esto es en sí
un hallazgo valioso sobre el límite, pero la web lo presenta como mejoras de 10 m → 2,2 m / 1,7 m.

### Cosechas Ribera del Duero (B-05/B-06, 2026-12-07 · `eval/COSECHAS.md`)

NDVI mediano de todas las pasadas despejadas sobre una máscara de viña (proxy fenológico, 4.854 ha en 7 pueblos) frente a
los kilos oficiales (Consejo Regulador; 2026 provisional). Validación dejando un año fuera, 2017-2026.

| Modelo | MAE (M kg) | R² LOYO |
|---|---|---|
| Tendencia lineal (mejor trivial) | 17,52 | −0,39 |
| Media del resto de años | 17,90 | −0,24 |
| **NDVI de julio (principal, pre-registrado)** | **17,59** | **−0,31** |
| Modelo antiguo de la web (1 escena, valores por defecto) | 15,33 | 0,03 |

**Lectura:** resultado negativo. Con 10 años, el vigor de la viña no anticipa la cosecha mejor que una tendencia; 2024
(helada → mucha hoja, poco racimo) es el gran error. Las cifras anteriores (R² 0,312 LOOCV, 0,77 en muestra) quedan
retiradas: usaban kilos sin fuente y valores fijos cuando faltaba escena (2017 mayo).

### Pérdida de bosque en zonas cafeteras (B-10, 2026-12-07 · `eval/CAFE.md`)

Sentinel-2 2020→2024 (ΔNBR < −0,15, umbral fijo) en bosque de 2020 según Hansen, contra la pérdida Hansen 2021-2024.

| Sitio | Precisión | Recall | F1 |
|---|---|---|---|
| Brasil (Rondônia) | 0,58 | 0,78 | 0,67 |
| Honduras (Olancho) | 0,51 | 0,43 | 0,46 |
| Vietnam (Đắk Lắk) | 0,09 | 0,68 | 0,15 |

En Vietnam S2 marca 8 veces más pérdida que Hansen: el «bosque» de 2020 incluye plantaciones (café, caucho) que se podan
o replantan. Hansen es otro producto satelital, no verdad de campo.

### Evaluación honesta de Fuentecén (B-02/B-03, 2026-12-06)

Script: `scripts/copernicus/evaluate.py` · resultados en `data/st3lla_sr/eval/<par>/` (`informe.md`, `resultados.json`, imágenes).
Protocolo: verdad = PNOA de un año, ancla RefSR = PNOA de otro año, S2 del mismo verano, color ajustado a la
PNOA **ancla**, métricas tipo cPSNR (PROBA-V) sobre luminancia, a 1,53 m/px. Se repitió con dos pares de años.

| Método | PSNR-Y 2023 (ancla 2020) | SSIM-Y | PSNR-Y 2020 (ancla 2017) | SSIM-Y | Res. efectiva FRC 1/7 |
|---|---|---|---|---|---|
| Bicúbica (base) | 17,31 | 0,233 | 16,27 | 0,215 | 10,6 – 10,8 m |
| SISR publicado | 16,69 (−0,62) | 0,227 | 15,84 (−0,43) | 0,212 | 9,8 – 10,4 m |
| MISR 16 pasadas | 17,05 (−0,26) | 0,229 | 16,08 (−0,19) | 0,212 | 10,6 – 11,3 m |
| PNOA ancla tal cual ("no hacer nada") | 18,98 (+1,67) | 0,568 | 16,77 (+0,50) | 0,390 | 1,5 – 2,0 m |
| RefSR honesta (ancla ≠ verdad) | 18,11 (+0,80) | 0,522 | 16,42 (+0,15) | 0,347 | 1,5 – 2,0 m |
| RefSR circular (ancla = verdad, como la publicada) | 19,30 | **0,768** | 18,88 | **0,771** | 1,5 m |

Por zonas (2023 vs 2020; 13,5 % del área cambió): en zona **estable**, PNOA ancla 19,73 > RefSR 18,13; en
zona **con cambio**, RefSR 18,02 > PNOA ancla 15,91.

**Conclusiones (el límite medido):**
1. **Solo con Sentinel-2, el muro está en ≈10 m.** Ni SISR ni MISR superan a la bicúbica; la resolución
   efectiva medida es 10-11 m, no 2,2 / 1,7 m como se publica.
2. **Todo el detalle sub-métrico viene de la ortofoto de referencia** y solo es fiable donde nada cambió.
3. **La métrica publicada de RefSR está inflada por la circularidad**: SSIM 0,77 frente a 0,35-0,52 real.
4. **La RefSR actual estropea las zonas estables** (pierde ~1,6 dB frente a mostrar la PNOA tal cual) y solo
   aporta en las zonas con cambio. → Hay margen claro: una fusión que **conserve la ortofoto donde no hay
   cambio y use Sentinel-2 donde sí** superaría a ambos. Ese es el algoritmo a desarrollar (B-18).

### Fusión B-18: PNOA ancla + Sentinel-2 con puerta de cambio (2026-12-06)

Algoritmo en `scripts/copernicus/fusion.py`: donde una puerta calculada **solo con Sentinel-2** (S2 nuevo vs S2
del año del ancla, 4 bandas con NIR) no ve cambio, se conserva la PNOA ancla; donde sí, se usa Sentinel-2.
Parámetros calibrados en los 2 pares de Fuentecén (`fusion_params_global.json`, regla de selección fijada
antes de ver la prueba) y evaluados en **12 casos de prueba**: 6 pueblos vecinos × 2 pares de años, nunca vistos.
Detalle completo: [`data/st3lla_sr/eval/RESUMEN.md`](../data/st3lla_sr/eval/RESUMEN.md).

| Media en 12 casos de prueba | PSNR-Y | SSIM-Y | PSNR zona estable | PSNR zona con cambio |
|---|---|---|---|---|
| Bicúbica (S2) | 17,53 | 0,245 | 17,43 | **18,22** |
| SISR publicado | 17,11 | 0,241 | 17,10 | 17,00 |
| MISR 16 | 17,33 | 0,243 | 17,27 | 17,55 |
| PNOA ancla tal cual | 18,34 | 0,449 | 18,79 | 15,83 |
| RefSR honesta (actual) | 18,05 | 0,431 | 18,15 | 17,04 |
| **Fusión B-18** | **18,62** | **0,453** | **18,81** | 17,10 |
| RefSR circular ⚠️ (inválida) | 21,45 | 0,859 | — | — |

- La fusión **no pierde en ningún caso** frente a la PNOA ancla en PSNR (11 victorias y 1 empate, en Fuentelisendo 2023 con un 2,6 % de cambio). Gana en SSIM en 10/12 casos y a la RefSR actual en 10/12. Ganancia media: +0,28 dB sobre la PNOA ancla y +0,57 dB sobre la RefSR.
- En zona estable iguala a la PNOA (18,81 frente a 18,79): **no estropea lo que no cambió**, justo lo que fallaba en la RefSR.
- **Su punto débil es la puerta.** Solo detecta el 30 % del cambio real (exhaustividad 0,30, precisión 0,60). En zona con cambio queda en 17,10 frente a 18,22 de la bicúbica, así que hay hasta ~1 dB más por ganar si se mejora la detección (B-21).
- Roa 2023/2020 es el único caso en que la bicúbica supera a todos los métodos con PNOA: la foto de 2020 envejeció mal ahí.

### B-21: puerta de cambio aprendida (2026-12-06)

Diagnóstico en Fuentecén (AUC por señal, validación cruzada entre pares): la señal más robusta es **"¿la PNOA ancla
sigue describiendo lo que ve hoy Sentinel-2?"** (S2 nuevo vs PNOA ancla reducida, AUC 0,91/0,92), mejor que S2 vs S2
(0,91/0,77), que era la que usaba B-18. Nueva puerta: regresión logística sobre 19 rasgos (`fusion.change_features`;
solo S2 + PNOA ancla), entrenada con el cambio real PNOA→PNOA **solo en Fuentecén**. Su **probabilidad calibrada se usa
como peso de mezcla**, así que no hay umbrales que ajustar. Se eligió entre 4 puertas por PSNR en validación cruzada (regla
fijada antes de la prueba) y se congeló (`fusion_params_b21.json`, `change_gate_full_todo.json`).

| Media en 12 casos de prueba | PSNR-Y | SSIM-Y | Zona estable | Zona con cambio | Precisión puerta | Exhaustividad puerta |
|---|---|---|---|---|---|---|
| PNOA ancla tal cual | 18,34 | 0,449 | 18,79 | 15,83 | — | — |
| Fusión B-18 | 18,62 | 0,453 | 18,81 | 17,10 | 0,60 | 0,30 |
| **Fusión B-21** | **18,70** | **0,454** | **18,81** | **17,63** | **0,77** | **0,41** |
| Bicúbica (referencia en zona con cambio) | 17,53 | 0,245 | 17,43 | 18,22 | — | — |

- B-21 **gana a la PNOA ancla en PSNR en 12 de 12** casos y **no es peor que B-18 en ninguno** (9 victorias, 3 empates). SSIM: 9/12 frente a la PNOA ancla (3 derrotas ≤0,012).
- Ganancia en la zona con cambio: +0,53 dB sobre B-18; aún quedan ~0,6 dB hasta la bicúbica (exhaustividad 0,41).
- Con solo 2 pares para entrenar, un modelo de *boosting* no generaliza mejor que la logística; más datos de entrenamiento es la palanca siguiente (B-23).

### B-23: puerta leave-one-site-out con 21 casos (2026-12-06)

Datos: 7 sitios × 3 pares PNOA (2023/2020, 2020/2017 y el nuevo 2023/2017; no hay pares con ancla 2014 porque
Sentinel-2 empieza en 2015). Para cada sitio, la puerta se entrena con los otros 6 y se evalúa en el excluido
(`loso_change_gate.py` → `data/st3lla_sr/eval/LOSO.md`). Reglas fijadas antes: variante sin rasgos temporales si su PSNR
LOSO queda a ≤0,05 dB de la completa.

| Media de 21 casos (sitio no visto) | PSNR-Y | SSIM-Y | Zona estable | Zona con cambio | FRC 1/7 (mediana) |
|---|---|---|---|---|---|
| Bicúbica (S2) | 17,55 | 0,248 | 17,45 | **18,22** | 10,6 m |
| SISR publicada | 17,07 | 0,243 | — | 16,77 | 10,6 m |
| MISR 16 órbitas | 17,33 | 0,245 | — | 17,56 | 10,8 m |
| PNOA ancla tal cual | 18,18 | 0,435 | 18,67 | 15,70 | 1,8 m |
| Fusión B-18 | 18,45 | 0,439 | 18,64 | 17,09 | — |
| Fusión B-21 (solo Fuentecén) | 18,54 | 0,438 | 18,64 | 17,65 | — |
| **Fusión B-23 (17 rasgos, LOSO)** | **18,54** | 0,438 | 18,63 | 17,72 | 1,8 m |

- Puerta en un sitio no visto: **AUC 0,92**, AP 0,71; precisión 0,78 y exhaustividad 0,46 (umbral 0,5).
- B-23 gana a la PNOA ancla en 19/21 casos (pierde en Fuentelisendo 2020/2017 y Haza 2023/2017 por ≤0,03 dB).
- **Más datos casi no mejoran** (+0,006 dB sobre B-21): la logística de B-21 ya generaliza entre pueblos. El cuello de botella
  es la exhaustividad de la puerta (~la mitad del cambio real sin detectar): en zona con cambio la fusión sigue 0,5 dB por
  debajo de Sentinel-2 solo.
- Variante elegida: **sin rasgos temporales** (18,542 frente a 18,540): más simple para el pipeline.
- Modelo de producción (21 casos): `data/st3lla_sr/models/change_gate_prod.json`.

### B-22: fusión en el pipeline y en la web (2026-12-06, local, sin desplegar)

- `fusion_runtime.py::fuse_capture` aplica la fusión a cualquier captura nueva: ancla = PNOA más reciente **anterior** a la
  captura (año ≤, o año − 1 si la captura es antes de septiembre), S2 del verano del ancla para la puerta, todo registrado
  sobre la PNOA ancla. Lo usan `stage2` (sustituye a `*_hybrid`) y `custom` (solo donde hay PNOA).
- Madring y A-11 cubiertos por PNOA 2017, 2020 y 2023. Madring usa PNOA 2023 (antes de las obras).
- **H-14 (nuevo):** en Madring la puerta, entrenada en la Ribera, **no detecta buena parte del circuito** (suelo claro →
  asfalto/hormigón claro): en sep-2026 marca solo un 7,5 % como cambio y la fusión tapa parte del trazado con la PNOA 2023.
  La web usa Sentinel-2 real en el modo de evolución y avisa del problema. → B-24.

### Banco externo: SEN2SRLite de ESA OpenSR (2026-12-07)

Modelo oficial de super-resolución de la ESA (proyecto OpenSR, Φ-lab; `SEN2SRLite/NonReference_RGBN_x4`, 10 m → 2,5 m) en los
mismos 21 casos y con el mismo protocolo (`opensr_eval.py` → `data/st3lla_sr/eval/OPENSR.md`). Recibe Sentinel-2 a 10 m nativos
(156 px por sitio, ventanas de 128 px), color en el dominio de la PNOA ancla como el resto.

| Media de 21 casos | PSNR-Y | SSIM-Y | Zona con cambio | FRC 1/7 | FRC 0,5 |
|---|---|---|---|---|---|
| Bicúbica desde 10 m nativos | 17,54 | 0,248 | 18,19 | 9,2 m | 12,7 m |
| SISR ST3LLA (publicada) | 17,07 | 0,243 | 16,77 | 10,6 m | 13,5 m |
| **SEN2SRLite (ESA)** | 17,52 | 0,247 | 18,15 | 8,7 m | 12,3 m |

- SEN2SRLite **no supera a la bicúbica en PSNR en ninguno de los 21 casos** (−0,03 dB de media); en FRC gana ~0,5 m (bordes
  algo más nítidos). A la vista: no aparece ninguna casa ni calle que no esté ya en Sentinel-2.
- Confirma de forma independiente el límite de ST3LLA: **con Sentinel-2 solo no hay detalle real por debajo de ~9-10 m**.
  La versión completa SEN2SR (Mamba) exige CUDA y no se ha probado.
- Entorno aparte: `.venv-opensr` (Python 3.11), modelo en `data/st3lla_sr/opensr_models/` (ambos ignorados por git).

### B-24: puerta de cambio con obras reales (2026-12-07)

5 obras con PNOA 2017/2020/2023 (`evaluate.OBRAS`: Los Berrocales, Valdebebas norte, Los Ahijones, Valdecarros y la A-11 en
Olivares de Duero) × 3 pares = 15 casos, más los 21 de la Ribera. LOSO sobre 12 sitios (`b24_obras_gate.py` → `eval/B24.md`).

| Obras (15 casos, sitio no visto) | PSNR-Y | Zona con cambio | AUC puerta | Precisión | Exhaustividad |
|---|---|---|---|---|---|
| Bicúbica | 18,63 | **18,24** | — | — | — |
| PNOA ancla | 18,35 | 16,24 | — | — | — |
| B-23 (solo Ribera) | **19,00** | 17,81 | 0,889 | 0,82 | 0,57 |
| A · 17 rasgos (LOSO 12 sitios) | 18,99 | 17,81 | 0,891 | 0,82 | 0,58 |
| B · A + 13 SWIR/BSI/NDBI | 18,98 | 17,80 | 0,887 | 0,81 | 0,57 |

- **SWIR no aporta** (−0,02 dB en zona con cambio de obras; regla fijada: hacía falta +0,30) → se adopta A.
- **La puerta sí funciona en obras de superficie**: la entrenada solo en la Ribera ya detecta el 57 % del cambio en obras
  (más que en la Ribera, 52 %) y la fusión gana a la PNOA ancla y a la bicúbica en PSNR global.
- Producción: `models/change_gate_prod.json` = A entrenada con los 36 casos (B-23 guardada en `change_gate_prod_b23.json`).
- **H-14 reinterpretado:** en Madring falla la **pista** (cinta de 12-15 m ≈ 1 píxel de S2), no la obra en general. Es un
  cambio lineal fino que la puerta a 10 m diluye. → B-25.

## 2. Hallazgos abiertos

| ID | Severidad | Hallazgo | Dónde | Tarea |
|---|---|---|---|---|
| H-01 | 🔴 Alta | `eff_res_m` (2,1 / 1,6 / 2,2 / 1,7 / 0,5 m) son constantes escritas a mano. **Medido el 2026-12-06: SISR/MISR ≈ 10-11 m** **Web corregida en local** (tabla `honest_eval`), pendiente de desplegar | `st3lla_sequential_pipeline.py` (~l. 487-496, 892-896) | B-01 |
| H-02 | 🔴 Alta | RefSR usa la PNOA `fcn_gt` como referencia **y** se evalúa contra esa misma PNOA → SSIM 0,89 circular. **Cuantificado el 2026-12-06: SSIM real 0,35-0,52.** Cifra circular retirada de la web en local, pendiente de desplegar | `st3lla_sequential_pipeline.py` (~l. 831, 869-886) | B-02 |
| H-03 | 🟠 Media | En la evaluación "a ciegas" el color de la entrada se ajusta con la verdad (`ref_rgb_128=fcn_gt_128`) | mismo bloque | B-02 |
| H-04 | 🟠 Media | Las imágenes `*_hybrid` / RefSR de fechas nuevas son textura PNOA antigua recoloreada; en la web parecen fotos reales de esa fecha. (La fusión B-18 tampoco es una foto de la fecha nueva: debe etiquetarse como "PNOA AAAA donde no hay cambio + Sentinel-2 donde sí") | `structural_refsr`, `app.html`, `index.html` | B-04 |
| H-05 | 🟠 Media | Regresión de cosechas con 10 observaciones; se destaca el R² en muestra; no hay modelo trivial de comparación; valores por defecto silenciosos si falta escena. **Cerrado el 2026-12-07** (`harvest_eval.py`): sin valores por defecto y contra triviales → no gana | `train_st3lla_superres.py::run_phase3…`, `run_stage3` | B-05 |
| H-06 | 🟠 Media | Cifras "oficiales" de cosecha escritas a mano sin fuente por año (verificar 2025-2026). **Cerrado el 2026-12-07**: CSV con fuente por año; 2017 y el «récord» de 2025 corregidos | `OFFICIAL_RIBERA_HARVESTS` | B-06 |
| H-07 | 🟡 Baja | Etiquetas de hitos de obra (Madring/A-11) narrativas, no detectadas | `st3lla_sequential_pipeline.py::run_stage2` | B-09 |
| H-08 | 🔴 Alta | Tiles de deforestación v1 **sintéticas** (seno + ruido) guardadas como `deforestation_*_s2.png`. **Renombradas a `*_SINTETICO_*` el 2026-12-07**; el anexo usa ahora imágenes Sentinel-2 reales 2020/2024 | `scripts/legacy_v1/analyze_use_cases.py` | B-07 |
| H-09 | 🟡 Baja | Desfase de fechas S2/S1 en el caso café (Brasil: S2 2024-09, S1 2025-12) | `run_stage4` | B-10 |
| H-10 | 🟡 Baja | README antiguo citaba R² 0,642 / MAE 16,64 (desactualizado). **Corregido** en la reestructuración del 2026-12-06 | `README.md` | — |
| H-11 | 🟠 Media | `estimate_subpixel_shift` no resuelve desplazamientos sub-píxel: devuelve 0 por debajo de ~0,5 px y redondea al entero los mayores (1,5 → 2,0). El "co-registro sub-píxel" de MISR y de la alineación S2↔PNOA del entrenamiento no ha funcionado | `train_st3lla_superres.py::estimate_subpixel_shift` | B-19 |
| H-12 | 🟠 Media | La salida de DeepMISR-16 está desplazada ~1,5-2 px a 1,5 m (≈3 m) respecto a la verdad, de forma consistente en ambos pares | `ST3LLA_DeepMISR16_SRNet8x` / pila de entrada | B-20 |
| H-14 | 🟠 Media (caso 2) | La puerta no detecta cambios lineales finos (≈1 píxel de S2): en Madring 2026 la fusión oculta parte de la pista. En obras de superficie sí funciona (B-24: 57 % del cambio, AUC 0,89) | `fusion_runtime.py`, `change_gate_prod.json` | B-25 |
| H-15 | 🟠 Media | `sigpac_vineyards.js` llevaba rendimiento, grado Baumé e IPT por parcela calculados con una fórmula sobre MSAVI (`legacy_v1/run_full_pipeline.py`), no medidos. La web no los mostraba. **Retirados el 2026-12-07.** La clasificación vaso/espaldera tampoco está validada | `data/sigpac_vineyards.js` | — |
| H-16 | 🟠 Media | Corrección BOA heurística (mediana > 1020 → −1000) aunque earth-search ya la aplica: posible sesgo en NIR/SWIR desde 2022 | `train_st3lla_superres.py::read_cog_raw_grid`, `fix_colors…::read_s2_band_clean` | B-26 |
| H-17 | 🟡 Baja | Serie A-11 (Castrillo de la Vega): la etiqueta «2025 · Puesta en servicio» era falsa; el tramo de 2,4 km abrió el 22-06-2026. **Etiquetas sustituidas por fecha + estado documentado el 2026-12-07** | `st3lla_master_data.json::a11_evolution` | B-09 |
| H-13 | 🟡 Baja | La red SISR depende de recibir color ajustado a una PNOA: con el color propio de S2 pierde 1,6 dB frente a la bicúbica | entrenamiento `align_s2_to_pnoa` | B-20 |

## 3. Lo que sí está bien

- División de entrenamiento por municipios vecinos sin ver Fuentecén (buena idea anti-fuga).
- La idea de alinear S2↔PNOA antes de entrenar (aunque el estimador actual no resuelve sub-píxel, H-11).
- Se mantiene una capa "límite GAN" para mostrar los artefactos: buena pedagogía del límite.
- Sin secretos en el código; tokens de Planetary Computer pedidos en tiempo de ejecución.
- Informes por etapa generados localmente (sin coste de nube).
