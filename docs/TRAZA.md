# TRAZA de ST3LLA

Registro cronológico de sesiones, decisiones y cambios entre **jreyes13**, **Gemini** y **Claude**.

**Reglas:** solo se **añade** al final (nunca se edita una entrada anterior). La única sección que se
reescribe es *Estado de traspaso*. Protocolo completo en [`../AGENTS.md`](../AGENTS.md).

---

## Estado de traspaso (reescribir al final de cada sesión)

- **Última actualización:** 2026-12-07 09:15 · Claude
- **Rama / commit base:** `main` @ `595e4c7` + corrección de `deploy_st3lla.sh`. B-24/OpenSR **desplegado** el 2026-12-07 (sin push a GitHub todavía).
- **Qué funciona:** todo lo anterior + `b24_obras_gate.py` (12 sitios, 36 casos en caché, SWIR en caché) y `opensr_eval.py` (SEN2SRLite en `.venv-opensr`).
- **Qué se sabe ya:** con Sentinel-2 solo no hay detalle real por debajo de ~9-10 m, ni con nuestras redes ni con el modelo de la ESA (SEN2SRLite: 0/21 casos por encima de la bicúbica). La fusión con la PNOA anterior es lo único que gana (18,54 frente a 18,18 dB). La puerta funciona en obras de superficie (exhaustividad 0,57) y SWIR no la mejora.
- **Qué no está validado:** cambios lineales finos (pista de Madring, H-14 → B-25). Las imágenes desplegadas de Madring/A-11 se hicieron con la puerta B-23; la de producción es ahora la de B-24 (casi idéntica).
- **Siguiente paso recomendado:** B-25 (cambios lineales) o los casos 1 y 3 (cosechas B-05/B-06, café B-10). Antes, commit y, si jreyes13 quiere, despliegue (la web local añade la fila de la ESA y la nota de Madring corregida).
- **Regla para no hacer trampas:** validar en sitios no vistos (LOSO); reglas de selección fijadas antes de ver la prueba.
- **No tocar sin avisar:** rutas de `scripts/copernicus/` y `data/st3lla_sr/` (Control Panel de WINE3ai). Despliegue solo con permiso explícito de jreyes13.
- **Preguntas abiertas para jreyes13:** carreteras o pistas nuevas con PNOA antes y después (para B-25); zonas de café concretas; datos de producción por municipio.

---

## Plantilla de entrada

```markdown
### AAAA-MM-DD HH:MM · <agente: Gemini | Claude | jreyes13> · <título corto>
- **Objetivo:** qué se pidió / qué se buscaba
- **Backlog:** B-xx (estado antes → después)
- **Cambios:** ficheros tocados y qué se hizo (una línea por fichero relevante)
- **Resultados / métricas:** números nuevos (con baseline), o "sin cambios"
- **Decisiones:** qué se decidió y por qué
- **Problemas / dudas:** lo que quedó abierto
- **Commit(s):** hash o "sin commit"
- **Siguiente paso:** lo que debería hacer el próximo agente
```

---

## Historial

### 2026-09-27 → 2026-11-08 · (reconstruido de git) · Origen: visor del Camino de Santiago
- **Cambios:** catálogo GPX del Camino (Francés, Norte, Primitivo, Plata, rutas europeas), visor Leaflet, tema oscuro, renombrado a **ST3LLA** (`ff1c440`, 2026-11-07).
- **Commits:** `df8a179` … `4607cb7`. Incluye un commit titulado "Gemini update" (`4ba8d91`, 2026-10-17).

### 2026-11-18 → 2026-11-19 · (reconstruido de git) · Tema claro/oscuro y marca
- **Commits:** `a6cbf8b`, `70e8e85`, `5ec9981` (logo triquetra).

### 2026-11-25 · (reconstruido de git) · ST3LLA 2.0: giro a Observación de la Tierra
- **Cambios:** plataforma Copernicus con correlación sub-píxel (pipeline v1, ahora `scripts/legacy_v1/`); portada 3×3 `index.html` + `app.html`.
- **Commits:** `b37eff8`, `31f96de`.

### 2026-11-27 · (reconstruido de git) · Sprints 1-3 y estudio SR independiente
- **Cambios:** SR con 3 modelos (Ridge/GBM/MLP), 55 parcelas SIGPAC, serie A-11, fusión SAR S1, boletines con LM Studio (Gemma `google/gemma-4-e4b`); después, estudio SR PyTorch MPS (`train_st3lla_superres.py`) con Fuentecén, Madring, A-11, cosechas y café; primera ejecución del pipeline secuencial desde el Control Panel.
- **Commits:** `2a1617e`, `e769edd`, `dc44265`, `17f3ec4`.

### 2026-11-29 · (reconstruido de git) · Pipeline Ultra-GPU y cortinilla SAR
- **Cambios:** 6 ejecuciones de `--stage deploy` con commit automático (mismo mensaje): DeepMISR-16, PatchGAN, recalibración anti-grano, cortinilla SAR del café. Master JSON final: 2026-11-29 23:06.
- **Resultados:** ver `ESTADO.md §1` (SISR 17,25 dB vs bicúbica 17,22 dB; cosechas R² LOOCV 0,312).
- **Commits:** `b8d3d05`, `ddf8fe9`, `625a03f`, `d4d4315`, `9d0ca87`, `2e7c196`.

### 2026-12-06 · Claude · Auditoría del proyecto
- **Objetivo:** analizar el estado de ST3LLA a petición de jreyes13.
- **Resultados:** la SR sin referencia no supera a la bicúbica; `eff_res_m` está escrita a mano; la métrica de RefSR es circular (se evalúa contra su propia PNOA de referencia); las tiles de deforestación v1 son sintéticas; la regresión de cosechas tiene R² LOOCV 0,31 con 10 años.
- **Decisiones:** registrar los hallazgos H-01..H-10 en `docs/ESTADO.md` y convertirlos en backlog antes de añadir funcionalidades.
- **Commit(s):** sin commit (solo análisis).

### 2026-12-06 · Claude · Reestructuración y documentación para colaboración
- **Objetivo:** reorganizar el proyecto según la visión de jreyes13 (límite de la IA con PNOA + Copernicus; 3 casos: Fuentecén→Ribera, obras A-11/Madring, deforestación café) y dejarlo documentado para que Gemini pueda colaborar.
- **Cambios:**
  - `GPX/`, `QGIS/`, 5 scripts del Camino → `legacy/camino/` (`git mv`); `routes.geojson` y `routes_catalog.json` → `legacy/camino/data/`.
  - Scripts del Camino: `chdir` a `legacy/camino/` en `__main__`; `generate_catalog.py` sigue escribiendo `data/routes_geojson.js` para la web (verificado: salida idéntica).
  - Pipeline v1 (`run_full_pipeline`, `analyze_use_cases`, `fetch_fuentecen_copernicus`, `pixel_correlator`) → `scripts/legacy_v1/` (misma profundidad, rutas `BASE_DIR` intactas).
  - `scripts/copernicus/` (pipeline activo) y `data/` **sin tocar** (los usa el Control Panel de WINE3ai y la web).
  - Nuevos: `requirements.txt`, `AGENTS.md`, `GEMINI.md`, `CLAUDE.md`, `docs/00_VISION.md`, `docs/casos/0{1,2,3}_*.md`, `docs/ARQUITECTURA.md`, `docs/ESTADO.md`, `docs/BACKLOG.md`, `docs/TRAZA.md`.
  - `README.md` reescrito (visión, casos, estructura, métricas ya no citadas en el README).
  - `.gitignore`: `**/.DS_Store`, se quita el duplicado de `__pycache__/`.
- **Resultados / métricas:** sin cambios (no se ha re-ejecutado el pipeline).
- **Decisiones:** no renombrar ni refactorizar el código activo todavía (B-11) para no romper el Control Panel ni los resultados publicados; primero, credibilidad (P0).
- **Problemas / dudas:** ver *Estado de traspaso*.
- **Commit(s):** sin commit, pendiente de revisión.
- **Siguiente paso:** B-02 + B-03.

### 2026-12-06 · Claude · Aclaración del ecosistema y del papel del Camino
- **Objetivo:** dejar por escrito el contexto que dio jreyes13.
- **Decisiones:** ST3LLA, TRISAT (GNSS) y WINE³ai (vino) son proyectos **independientes** de jreyes13.net. El Camino de Santiago es la **semilla** de ST3LLA: en pausa y se retomará; no se borra ni se mueve a otro repositorio.
- **Cambios:** `README.md` (sección *Ecosistema* y origen), `AGENTS.md` (§3 contexto), `docs/ARQUITECTURA.md` §6, `docs/BACKLOG.md` B-16 → `en pausa`.
- **Commit(s):** sin commit.
- **Siguiente paso:** B-02 + B-03.

### 2026-12-06 · Claude · Evaluación honesta de Fuentecén (B-02, B-03; B-01 medido)
- **Objetivo:** medir sin circularidad cuánto detalle real aporta cada técnica, siguiendo `00_VISION.md §4`.
- **Backlog:** B-02 pendiente → hecho · B-03 pendiente → hecho · B-01 pendiente → en curso (medido, falta web) · nuevos B-18, B-19, B-20.
- **Cambios:**
  - Nuevo `scripts/copernicus/evaluate.py`: verdad PNOA año X ≠ ancla PNOA año Y; S2 del verano de X (escena más parecida a la verdad a 10 m, aproxima la fecha de vuelo); color ajustado a la PNOA **ancla**; métricas tipo cPSNR (PROBA-V: mejor desplazamiento sub-píxel + ajuste lineal de brillo) sobre luminancia; zonas estable/cambio; resolución efectiva por FRC. Estimador de desplazamiento propio (`subpixel_shift`) verificado con desplazamientos sintéticos (error ≈0,03 px).
  - Salidas: `data/st3lla_sr/eval/fuentecen_2023_vs_ancla2020/` y `fuentecen_2020_vs_ancla2017/` (`informe.md`, `resultados.json`, imágenes por método, máscara de cambio).
  - Docs: `ESTADO.md` (§1 evaluación honesta, H-01/H-02 cuantificados, H-11..H-13), `BACKLOG.md`, `casos/01_fuentecen_ribera.md`, `ARQUITECTURA.md`.
- **Resultados / métricas:** cobertura PNOA en Fuentecén: 2014, 2017, 2020, 2023. Bicúbica 17,31 dB · SISR 16,69 · MISR 17,05 · PNOA ancla tal cual 18,98 · RefSR honesta 18,11 · RefSR circular 19,30 (par 2023/2020); mismo orden en 2020/2017. Resolución efectiva FRC 1/7: S2 solo ≈10-11 m; con PNOA ≈1,5-2 m. SSIM RefSR circular 0,77 vs honesta 0,35-0,52.
- **Decisiones:** no cambiar la web todavía; primero mejorar el algoritmo (B-18), después publicar cifras medidas (B-01/B-04). Adoptar el protocolo cPSNR para todas las evaluaciones futuras.
- **Problemas / dudas:** (1) `estimate_subpixel_shift` del pipeline no resuelve sub-píxel (H-11). (2) DeepMISR sale desplazado ~3 m (H-12). (3) La red SISR depende del color ajustado a PNOA (H-13). (4) El IGN solo da el año de vuelo; la escena S2 se elige por parecido (ligera dependencia de la verdad en la **selección de fecha**, igual para todos los métodos).
- **Commit(s):** sin commit.
- **Siguiente paso:** B-18: puerta de cambio calibrada solo con S2; objetivo: superar 19,73 dB (PNOA ancla) en zona estable y 18,02 dB (RefSR) en zona con cambio, en ambos pares.

### 2026-12-06 · Claude · B-18: fusión PNOA + Sentinel-2 con puerta de cambio calibrada
- **Objetivo:** primer algoritmo que convierta la correlación "foto aérea real ↔ Copernicus" en una mejora medida (visión de jreyes13).
- **Backlog:** B-18 pendiente → hecho v1 · nuevos B-21 (mejorar puerta), B-22 (llevar a pipeline/web).
- **Cambios:**
  - Nuevo `scripts/copernicus/fusion.py`: `change_score` (S2 nuevo vs PNOA ancla reducida y/o S2 nuevo vs S2 del año del ancla con NIR), `stable_weight`, `gated_fusion` (modos `composite` / `hp`).
  - `evaluate.py` refactorizado: `prepare` (con caché `.npz` en `data/st3lla_sr/eval/cache/`, ignorada por git), `run_methods`, `score_image`, `evaluate`; `--site` (Fuentecén + 6 pueblos de `TRAIN_BBOXES`), `--fusion-params`. Verificado: reproduce exactamente los números anteriores.
  - Nuevos `calibrate_fusion.py` (rejilla de 148 combinaciones; regla fijada **antes** de ver la prueba: mayor SSIM entre las que quedan a ≤0,05 dB del mejor PSNR), `summarize_eval.py` y `make_comparison.py`.
  - Salidas: `data/st3lla_sr/eval/fusion_params_{global,cal_fcn2020,cal_fcn2023}.json`, 14 carpetas de casos con `comparativa_b18.jpg`, `RESUMEN.md`.
  - Docs: `ESTADO.md` (sección B-18 y H-04), `BACKLOG.md`, `casos/01`, `casos/02`, `ARQUITECTURA.md`.
- **Resultados / métricas:** cobertura PNOA en los 6 pueblos: 2014, 2017, 2020, 2023. Validación cruzada entre pares de Fuentecén: 19,60 frente a 18,98 (PNOA ancla) en 2023 y 16,85 frente a 16,77 en 2020. Parámetros globales: `composite`, puerta S2↔S2 (w_pnoa 0), umbral 1,25, rampa 0,3. **Prueba (12 casos no vistos):** fusión 18,62 / 0,453, PNOA ancla 18,34 / 0,449, RefSR 18,05 / 0,431, bicúbica 17,53 / 0,245. Frente a la PNOA ancla en PSNR: 11 victorias y 1 empate, ninguna derrota. En zona estable 18,81 frente a 18,79; en zona con cambio 17,10 frente a 15,83 de la PNOA (la bicúbica llega a 18,22). Puerta: precisión 0,60, exhaustividad 0,30.
- **Decisiones:** modo `composite` (gana siempre a `hp`); calibrar en Fuentecén y probar en los pueblos vecinos como protocolo fijo; no publicar todavía en la web.
- **Problemas / dudas:** la puerta pierde el 70 % del cambio real; Roa 2023 es el único caso en que la bicúbica gana a todo lo que usa PNOA; la fusión sigue sin ser una "foto de la fecha nueva" y debe etiquetarse así (H-04).
- **Commit(s):** sin commit.
- **Siguiente paso:** B-21: mejorar la exhaustividad de la puerta sin perder precisión; medir con `summarize_eval.py` en los 12 casos de prueba (sin recalibrar con ellos).

### 2026-12-06 · Claude · B-21: puerta de cambio aprendida
- **Objetivo:** subir la exhaustividad de la puerta de B-18 (0,30) sin perder precisión ni zona estable.
- **Backlog:** B-21 pendiente → hecho v1 · nuevo B-23 · B-22 actualizado para usar B-21.
- **Cambios:**
  - `fusion.py`: `FEATURE_NAMES`, `change_features` (19 rasgos solo de S2 + PNOA ancla), `learned_change_prob` (logística en JSON) y `gated_fusion(..., w_lr=...)`.
  - `evaluate.py`: `registered_stack`, `features_for`, puerta `"prob"` en `fusion_outputs`, `--fusion nombre=params.json` repetible, `change_lr` en `prep` (solo para evaluar y entrenar en calibración).
  - Nuevo `train_change_gate.py` (diagnóstico de AUC y modelos `change_gate_{uni,full}_{solo2023,solo2020,todo}.json`).
  - `summarize_eval.py` (columna B-21, precisión/exhaustividad de cada puerta) y `make_comparison.py` (→ `comparativa.jpg` con B-18 y B-21).
  - `fusion_params_b21.json` (parámetros congelados). `.gitignore`: se versiona `comparativa.jpg`.
- **Resultados / métricas:**
  - Diagnóstico en Fuentecén (AUC por par): S2 vs PNOA ancla 0,90/0,91 (versión suavizada 0,91/0,92); S2 vs S2 0,91/0,77; logística con 19 rasgos en validación cruzada 0,84/0,93; *boosting* 0,89/0,93.
  - Validación cruzada de 4 puertas en Fuentecén (PSNR medio): B-18 18,225; umbral S2-vs-PNOA 18,140; probabilidad con 1 rasgo 18,255; **probabilidad con 19 rasgos 18,320** (elegida).
  - Prueba en 12 casos: B-21 18,70/0,454 frente a B-18 18,62/0,453 y PNOA ancla 18,34/0,449. Zona con cambio 17,63 (B-18: 17,10); zona estable 18,81. Puerta: precisión 0,77, exhaustividad 0,41. Frente a la PNOA ancla: 12/12 en PSNR, 9/12 en SSIM. Frente a B-18: 9 victorias y 3 empates.
- **Decisiones:** usar la probabilidad calibrada como peso de mezcla (mínimo error cuadrático esperado) en lugar de umbrales; mantener la logística en JSON (transparente) frente al *boosting*; no recalibrar con los pueblos de prueba.
- **Problemas / dudas:** el modelo solo ha visto 2 pares (Fuentecén). Roa 2023 sigue siendo el único caso en que la bicúbica supera a todo. El SSIM baja levemente frente a la PNOA en 3 casos de 2020/2017.
- **Commit(s):** sin commit.
- **Siguiente paso:** B-23 (*leave-one-site-out* con 7 sitios para entrenar con más datos sin contaminar la prueba) o B-22 (llevar B-21 al pipeline y a la web).

### 2026-12-06 15:20 · Claude · B-23 (leave-one-site-out) y B-22 (fusión en pipeline y web honesta)
- **Objetivo:** "dale con todo": más datos para la puerta con validación por sitio no visto, y llevar la fusión al pipeline y a la web sin cifras falsas.
- **Backlog:** B-23 pendiente → hecho v1; B-22 pendiente → hecho en local; B-01 en curso → hecho en local; B-04 pendiente → hecho en local; B-24 nuevo (siguiente).
- **Cambios:**
  - `scripts/copernicus/loso_change_gate.py` (nuevo): LOSO 7 sitios × 3 pares; `eval/LOSO.md`, `eval/loso_resultados.json`, `eval/loso/*.json`, `models/change_gate_prod.json`, `eval/fusion_params_prod.json`.
  - `scripts/copernicus/fusion_runtime.py` (nuevo): `fuse_capture()` + `gate_overlay()`; ancla = PNOA anterior a la captura.
  - `scripts/copernicus/st3lla_sequential_pipeline.py`: `build_dense_infra_series` usa la fusión en vez de `nir_edge_guided_refsr` (`*_fusion.jpg`, `*_fusion_gate.jpg`, metadatos `fusion`); `run_custom_coords` añade fusión donde hay PNOA.
  - `scripts/copernicus/build_web_eval.py` (nuevo): `honest_eval` en el master JSON, fusiones de Fuentecén may-2025/sep-2026, `levels_benchmark` → `levels_benchmark_retirado`.
  - `scripts/copernicus/summarize_eval.py`: añade B-23; prueba/calibración por sitio.
  - `app.html`, `index.html`: métricas medidas, etiquetas honestas (fusión, puerta, SISR "ilustrativa" en café, legado marcado), modo Puerta en Madring/A-11, evolución temporal con S2 real, aviso H-14.
  - Datos regenerados en local: 21 carpetas `eval/*`, `RESUMEN.md`, tiles de Madring/A-11 (`stage2`) y de Fuentecén, master JSON y bundle.
  - `docs/ESTADO.md`, `docs/BACKLOG.md`, `docs/ARQUITECTURA.md`.
- **Resultados / métricas:** 21 casos, sitio no visto: bicúbica 17,55 · SISR 17,07 · MISR 17,33 · PNOA ancla 18,18 · B-21 18,54 · **B-23 18,54** dB; zona con cambio B-23 17,72 (bicúbica 18,22). AUC puerta 0,92, precisión 0,78, exhaustividad 0,46. FRC 1/7: S2 solo ≈10,6–10,8 m.
- **Decisiones:** variante sin rasgos temporales (regla fijada: a ≤0,05 dB de la completa); en la web la evolución de obras se muestra con S2 real porque la fusión puede ocultar obras (H-14).
- **Problemas / dudas:** H-14 (Madring); la puerta deja ~la mitad del cambio sin detectar.
- **Commit(s):** rama `st3lla-fusion-honesta` (`087d35b`, `b80b51e` y el commit de pipeline/web). **Sin desplegar.**
- **Siguiente paso:** B-24; revisión de jreyes13 → commit → despliegue con permiso.

### 2026-12-07 · Claude · Despliegue de la web honesta
- **Objetivo:** publicar la web con métricas medidas (B-01, B-04, B-22), con permiso explícito de jreyes13.
- **Backlog:** B-01, B-04 y B-22: hecho en local → desplegado.
- **Cambios:** `scripts/deploy_st3lla.sh` (rsync de index.html, app.html, README.md, assets, data). `main` @ `220d182` subido a GitHub por jreyes13 desde GitHub Desktop.
- **Resultados / métricas:** verificado por HTTP que index.html, app.html, el bundle (`honest_eval`) y las fusiones responden 200, y que ya no aparecen SSIM 0,878 ni «Nyquist ~2.5».
- **Commit(s):** esta entrada, sin commit.
- **Siguiente paso:** B-24 (puerta de cambio para obras, H-14).

### 2026-12-07 09:15 · Claude · B-24 (puerta con obras reales) y banco externo ESA OpenSR
- **Objetivo:** arreglar H-14 (Madring) y comparar con lo que hace la ESA en super-resolución de Sentinel-2.
- **Backlog:** B-24 pendiente → hecho v1; B-25 nuevo (siguiente).
- **Cambios:**
  - `scripts/copernicus/evaluate.py`: sitios `OBRAS` (5 obras) y `prep["shifts"]` (registro para leer más bandas).
  - `scripts/copernicus/fusion.py`: `swir_features` (13 rasgos SWIR/BSI/NDBI/cambio absoluto).
  - `scripts/copernicus/b24_obras_gate.py` (nuevo), `scripts/copernicus/opensr_eval.py` (nuevo), `train_change_gate.py` (nombres de rasgos SWIR).
  - `scripts/copernicus/build_web_eval.py`: fila SEN2SRLite en `honest_eval`; `app.html`: nota de Madring corregida (cambio lineal fino).
  - `data/st3lla_sr/models/change_gate_prod.json` reentrenado (A, 36 casos); copia `change_gate_prod_b23.json`.
  - `.gitignore`: `.venv-opensr/`, `data/st3lla_sr/opensr_models/`. Python 3.11 instalado con Homebrew.
- **Resultados / métricas:** obras (15 casos, sitio no visto): B-23 19,00 dB frente a 18,35 de la PNOA y 18,63 de la bicúbica; exhaustividad de la puerta 0,57. SWIR −0,02 dB (rechazado). SEN2SRLite: 17,52 dB frente a 17,54 de la bicúbica nativa (0/21), FRC 8,7 frente a 9,2 m.
- **Decisiones:** variante A (regla fijada); H-14 pasa a "cambio lineal fino" (B-25).
- **Commit(s):** sin commit. **Sin desplegar.**
- **Siguiente paso:** B-25 o casos 1/3.

### 2026-12-07 · Claude · Despliegue de B-24/OpenSR y corrección del script de despliegue
- **Objetivo:** commit y despliegue de B-24 y del banco ESA OpenSR (permiso explícito de jreyes13).
- **Cambios:** commit `595e4c7` en `main`; despliegue con `scripts/deploy_st3lla.sh`. Verificado por HTTP: fila de la ESA en el bundle y nota de Madring nueva.
- **Problema:** el rsync solo excluía `*.npz`/`*.pth`; subió al servidor `data/st3lla_sr/eval/cache/*.npy` (42 ficheros, ~140 MB, datos públicos de Sentinel-2) y `data/st3lla_sr/opensr_models/` (7,5 MB, modelo público). No hay nada privado, pero sobra.
- **Corrección:** `deploy_st3lla.sh` excluye ahora `*.npy`, `eval/cache` y `opensr_models`. Los ficheros ya subidos siguen en el servidor hasta que jreyes13 autorice borrarlos.
- **Commit(s):** este cambio, ver siguiente commit.

