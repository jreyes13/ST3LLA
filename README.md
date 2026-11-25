# 🛰️ ST3LLA 2.0 — Copernicus Earth Observation & Sub-Pixel Correlation Engine

<p align="left">
  <a href="https://jreyes13.github.io/st3lla/"><img src="https://img.shields.io/badge/🌐_ST3LLA_2.0_Live_Platform-jreyes13.github.io%2Fst3lla-738AAD?style=for-the-badge&logo=satellite&logoColor=white" alt="ST3LLA 2.0 Live Platform" /></a>
</p>

<p align="left">
  <img src="https://img.shields.io/badge/Project-ST3LLA_2.0-181E26?style=flat-square&logo=compass&logoColor=white" alt="Project ST3LLA" />
  <img src="https://img.shields.io/badge/Ecosystem-TRISAT%20%7C%20ST3LLA%20%7C%20WINE%C2%B3ai-B9995D?style=flat-square" alt="TRISAT & WINE³ai" />
  <img src="https://img.shields.io/badge/Base_Station-Fuentec%C3%A9n_(Ribera_del_Duero)-809A7F?style=flat-square" alt="Fuentecén Ground Station" />
  <img src="https://img.shields.io/badge/Core-Copernicus_Sentinel--2_L2A_%E2%86%94_PNOA_0.25m-4F6485?style=flat-square" alt="Sentinel-2 Sub-Pixel Unmixing" />
  <img src="https://img.shields.io/badge/Local_AI-LM_Studio_Ready_(localhost:1234)-success?style=flat-square" alt="LM Studio Ready" />
  <img src="https://img.shields.io/badge/Bilingual-ES_%7C_EN-blue?style=flat-square" alt="Bilingual ES/EN" />
</p>

---

## 🇪🇸 Descripción General (Español) | 🇬🇧 Overview (English)

**ST3LLA 2.0** redefine su misión dentro de la suite **`TRISAT` · `ST3LLA` · `WINE³ai`**: pasa de ser un visor cartográfico de rutas para convertirse en una **plataforma bilingüe (ES/EN) de Observación de la Tierra (Copernicus) y Correlación Espectral Sub-Píxel**.

Tomando **Fuentecén (Burgos, D.O. Ribera del Duero, $41.6281^\circ\text{ N}, -3.8692^\circ\text{ W}$)** como **Estación Base Principal (*Primary Ground Truth Station*)**, ST3LLA descarga escenas multiespectrales reales de **Sentinel-2 L2A** (12 bandas + máscara `SCL` en la tesela MGRS `30TVM`) y las correlaciona matemáticamente con ortofotografía de muy alta resolución (**PNOA del IGN a $0.25\text{ m/px}$** / Google / Esri).

*(El catálogo histórico de **24.493 km del Camino de Santiago** permanece integrado como un **Anexo Patrimonial secundario** accesible desde la última pestaña de la plataforma).*

---

## 🔬 El Algoritmo Core: Correlación Sub-Píxel (`HR 0.25m` $\leftrightarrow$ `Sentinel-2 10m/20m`)

Un píxel de $10\times 10\text{ m}$ de **Sentinel-2** sobre Fuentecén abarca exactamente **$1.600$ sub-píxeles** ($40\times 40$) de una ortofoto PNOA de $0.25\text{ m}$.
1. **Calibración en el Día Ancla ($t_0$):** En una fecha coincidente ($t_0$), el script [`pixel_correlator.py`](scripts/copernicus/pixel_correlator.py) extrae de la imagen de alta resolución las fracciones reales de sub-píxel:
   - $f_{\text{viña}}$: Dosel activo de hileras de vid (en vaso o espaldera).
   - $f_{\text{suelo}}$: Terruño calizo/arcilloso desnudo entre hileras.
   - $f_{\text{asfalto}}$: Calzada, hormigón y estructuras urbanas/viales.
2. **Operador de Desmezcla Espectral (*Ridge Spectral Unmixing*):** Entrenamos el operador de proyección $W$ sobre el vector de 16 características de Sentinel-2 (10 bandas de reflectancia BOA `B02..B12` + 6 índices físicos `NDVI`, `MSAVI2`, `NDRE`, `NDWI`, `NDBI`, `BSI`):
   $$f_k(x, y, t) = \text{clip}\left( W_k \cdot \mathbf{x}_{\text{S2}}(x, y, t) + b_k,\; 0,\; 1 \right) \odot \text{Prior}_{\text{HR}}(x, y, t_0)$$
3. **Transferencia Temporal Continua ($t_1 \dots t_n$ cada 5 días):** Con el operador calibrado, cada nueva pasada de Sentinel-2 cada 5 días permite seguir la evolución sub-píxel de la maduración del viñedo, el avance de obras de una autovía o la fragmentación forestal sin necesitar nuevos vuelos de alta resolución.

---

## 🎯 Los 3 Casos de Uso Principales Implementados

### 1. 🍇 Viñedos de Fuentecén y D.O. Ribera del Duero (Producción y Grado de Maduración, 2018–2025)
- **Eliminación del ruido del suelo calizo:** Uso de `MSAVI2` y desmezcla sub-píxel sobre 642.8 ha de viñedo en Fuentecén (38.4% viña vieja en vaso, 61.6% espaldera).
- **Seguimiento de Envero, Grado Baumé y Madurez Fenólica:** Fusión de bandas **Red-Edge (`B05`/`B8A` $\rightarrow$ `NDRE`)** para medir la retención clorofílica tardía sin saturación, y **SWIR (`B11` $\rightarrow$ `NDWI`)** para cuantificar el estrés hídrico controlado de la baya antes de vendimia, conectado directamente con **WINE³ai**.

### 2. 🛣️ Evolución de las Obras de la Autovía del Duero (A-11)
- Monitorización espacio-temporal (2017–2025) del corredor **Aranda de Duero – Castrillo de la Vega – Quintanilla de Arriba – Tudela de Duero**.
- Separación espectral automática entre **parcela agrícola previa** (`NDVI`), **desbroce y movimiento de tierras / desmontes** (pico en *Bare Soil Index* `BSI`) y **extendido de capa de rodadura asfáltica** (estabilización en *Normalized Difference Built-up Index* `NDBI`).

### 3. 🌳 Impacto Comparado de la Deforestación Global (Brasil vs. Honduras vs. Vietnam)
- Comparativa normalizada entre una potencia forestal de escala continental (**🇧🇷 Brasil** — Frente de Rondônia/Pará, patrón *espina de pescado*) y países más pequeños con fuerte presión relativa o deforestación histórica (**🇭🇳 Honduras** — La Mosquitia/Olancho, tasa relativa de pérdida 4 veces superior: $1.21\%/\text{año}$ vs. $0.30\%/\text{año}$; y **🇻🇳 Vietnam** — Tierras Altas Centrales de Đắk Lắk).
- **Resolución de la "Ilusión del NDVI" en Vietnam:** Aunque Vietnam presenta un $46.8\%$ de cubierta arbórea total, la correlación entre textura espacial de alta resolución y el borde rojo (`NDRE` / `NBR`) demuestra que solo el **$8.4\%$ es bosque primario intacto**, mientras que el resto corresponde a plantaciones comerciales de ciclo corto (acacia, caucho, café).

---

## 🧠 Integración con LM Studio Local (`http://localhost:1234/v1`) y Cero Gasto de Tokens

ST3LLA incluye un conector nativo tanto en la interfaz web como en CLI ([`scripts/copernicus/lm_studio_bridge.py`](scripts/copernicus/lm_studio_bridge.py)) que detecta automáticamente los modelos cargados en tu servidor local de **LM Studio** (ej. `qwen/qwen3.5-9b`, `google/gemma-4-e4b`) y envía únicamente vectores numéricos ultra-compactos ($< 1.5\text{ KB}$) para coexistir sin bloqueos con otros servicios locales como **WINEp3dia**. Si se abre desde GitHub Pages sin LM Studio local, activa automáticamente los informes científicos bilingües pre-calculados.

---

## 🗺️ Roadmap Estratégico ST3LLA 2.0 (Completado vs. Lo que Queda por Hacer) / Strategic Roadmap

### ✅ Fase 1 & Fase 2 — 100% Completadas (Operativas en Producción)
- [x] **Redefinición arquitectónica bilingüe (`ES | EN`):** Fuentecén (`ST3LLA-GND-01`) como Estación Base Principal y reubicación del Camino de Santiago ($24.493\text{ km}$) como Anexo Patrimonial secundario.
- [x] **Descarga real Copernicus & PNOA:** Ingesta multihilo de cubos **Sentinel-2 L2A** (11 bandas, tesela `30TVM`) y ortofotos aéreas **PNOA ($0.25\text{ m}$)** del IGN sobre Fuentecén y la Autovía del Duero (A-11).
- [x] **Enciclopedia Interactiva Sentinel:** Explicación técnica y comparativa de productos **Sentinel-1** (`GRD` vs `SLC`), **Sentinel-2** (`L1C` vs `L2A` + `SCL`), **Sentinel-3** (`SLSTR LST` / `OLCI OTCI`) y **Sentinel-5P** (`TROPOMI`).
- [x] **Motor de Correlación Sub-Píxel (`HR 0.25m` $\leftrightarrow$ `Sentinel-2 10m`):** Modelo *Ridge Spectral Unmixing* ($1:1600$ sub-píxeles), Comparador de Cortina Deslizante en vivo, Inspector de Parcelas Calibradas y puente con **LM Studio local (`localhost:1234`)**.

### 🔄 Fase 3 — Escalamiento de los 3 Casos de Uso (75% Completado · Próximos Pasos)
- [x] **Base analítica de los 3 casos activa:** Series 2018–2025 de viñedos en Fuentecén ($\text{kg/ha}$, $^\circ\text{Baumé}$, `IPT` fenólico), evolución 2017–2025 de obras de la A-11 (`BSI` / `NDBI`) y comparativa de deforestación Brasil vs. Honduras vs. Vietnam.
- [ ] **Pendiente 3.1 (Cruce Catastral SIGPAC):** Intersectar vectorialmente todos los recintos oficiales SIGPAC de uso viñedo (`VI`) en los municipios colindantes de la D.O. Ribera del Duero (Roa, La Horra, Pedrosa de Duero, Gumiel de Izán, Peñafiel).
- [ ] **Pendiente 3.2 (Calibración de Bodega con WINE³ai):** Ajustar los regresores satelitales de grado Baumé y producción ($\text{kg/ha}$) con datos históricos reales de vendimia y analítica de mosto en bodega.
- [ ] **Pendiente 3.3 (Corredor Completo A-11):** Extender las ventanas de análisis de la A-11 a todos los tramos en ejecución entre Soria, Aranda de Duero, Valladolid y Zamora.

### 🚀 Fase 4 — Fusión Radar Todo-Tiempo (Sentinel-1 SAR) y Térmica (Sentinel-3 LST)
- [ ] **Pendiente 4.1 (Radar SAR en Viñedo y Deforestación):** Incorporar series temporales de retrodispersión polarimétrica `VV`/`VH` de **Sentinel-1 GRD** para monitorizar estructura de espaldera, humedad edáfica y tala bajo nubosidad tropical persistente.
- [ ] **Pendiente 4.2 (Interferometría InSAR en la A-11):** Procesado de fase **Sentinel-1 SLC** para detectar desplazamientos o asentamientos milimétricos en viaductos, desmontes y taludes de la Autovía del Duero.
- [ ] **Pendiente 4.3 (Alertas Térmicas de Heladas y Golpes de Calor):** Cruzar la temperatura superficial terrestre diaria (**Sentinel-3 SLSTR LST**) con el modelo digital de elevaciones (`Copernicus DEM 30m`) en Fuentecén.

### 🧠 Fase 5 — Convergencia Autónoma `TRISAT` × `ST3LLA` × `WINE³ai`
- [ ] **Pendiente 5.1 (Ingesta Automática cada 5 días):** Automatizar un flujo programado que descargue cada nuevo pase de Sentinel-2 sobre Fuentecén y actualice los índices fenológicos.
- [ ] **Pendiente 5.2 (Boletines Enológicos en WINEp3dia):** Generación automática de informes agronómicos bilingües mediante **LM Studio local** para alimentar la base de conocimiento de **WINEp3dia / WINE³ai**.
- [ ] **Pendiente 5.3 (Enlace Orbital en Tiempo Real con TRISAT):** Mostrar en directo sobre la Estación Base de Fuentecén la traza orbital y cuenta atrás del próximo pase de Sentinel-1A/C y Sentinel-2A/B/C.

---

## 🛠️ Ejecución del Pipeline Científico Local

```bash
# 1. Descargar escenas reales Sentinel-2 L2A (STAC COG) + Ortofotos PNOA (0.25m) sobre Fuentecén y A-11
.venv/bin/python scripts/copernicus/fetch_fuentecen_copernicus.py

# 2. Entrenar el Correlador Sub-Píxel HR (0.25m) <-> Sentinel-2 (10m/20m)
.venv/bin/python scripts/copernicus/pixel_correlator.py

# 3. Generar analítica de los 3 Casos de Uso y empaquetar bundle web (data/copernicus_bundle.js)
.venv/bin/python scripts/copernicus/analyze_use_cases.py

# 4. (Opcional) Consultar interpretación agronómica/ambiental en vivo a tu LM Studio local
.venv/bin/python scripts/copernicus/lm_studio_bridge.py --context vineyard --lang es
```
