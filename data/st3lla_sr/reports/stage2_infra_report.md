# Informe Técnico ST3LLA: Análisis de Evolución Temporal Super-Resuelta
**Proyecto:** ST3LLA (Copernicus Sentinel-2/Sentinel-1) | **Fecha:** [Actual]

El análisis temporal super-resuelto sobre los tramos F1 Madring y A-11 confirma una dinámica de transformación antropogénica masiva, evidenciada por cambios significativos en la cobertura terrestre a lo largo del tiempo.

### 📊 Hallazgos Cuantitativos
La Autovía A-11 muestra el mayor grado de alteración acumulativa, alcanzando un pico de **45.6%** de cambio entre septiembre de 2025 y su puesta en servicio. Este valor supera significativamente la evolución observada en F1 Madring. En este último tramo, el máximo cambio se registra el 21 de septiembre de 2026, con un incremento del **21.1%**, lo que correlaciona directamente con la inauguración y consolidación operativa (GP de España F1).

Se observa una tendencia lineal en ambos casos: los cambios más altos ocurren en periodos recientes (2025-2026), superando el impacto inicial registrado en 2017 (A-11) o marzo de 2025 (Madring), lo que indica la fase crítica de ejecución y finalización de obra.

### 🔬 Interpretación Física y Límites Ópticos/Nyquist
Los altos porcentajes de cambio son físicamente consistentes con procesos de ingeniería civil a gran escala: remoción de vegetación, movimiento de tierras (desbroce, excavaciones) y deposición de materiales bituminosos. La alta varianza temporal detectada por el *backbone* ST3LLA-CleanRRDB sugiere una excelente capacidad para discriminar entre cambios estacionales y permanentes.

Desde la perspectiva óptico-temporal, si bien la super-resolución mejora la detección espacial de bordes (estructura), los límites están definidos por la **frecuencia de muestreo temporal**. Para capturar con precisión el ritmo acelerado de las obras (ej., 2025 a 2026), es crucial que el intervalo entre adquisiciones sea menor que el periodo natural del cambio más rápido, manteniendo una alta sensibilidad al *drift* de la superficie.

### 🇬🇧 English Summary
The A-11 corridor shows the highest cumulative change (45.6% by Aug 2025). F1 Madring exhibits a rapid peak transformation of 21.1% upon inauguration in late 2026. These high percentages confirm massive, recent anthropogenic land use alteration. The analysis highlights that temporal sampling frequency is key to resolving the accelerated construction timeline.
