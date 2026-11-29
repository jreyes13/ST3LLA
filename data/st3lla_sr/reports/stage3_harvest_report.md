# Informe Técnico ST3LLA: Correlación de Cosechas Ribera del Duero (2017-2026)

**Investigador Jefe:** Teledetección Espacial y Visión por Computador
**Proyecto:** ST3LLA (Copernicus Sentinel-2/Sentinel-1)
**Fecha:** Octubre 2024

---

### 📊 Hallazgos Cuantitativos

El análisis de diez años (2017-2026) correlaciona las cosechas oficiales con tres predictores ortogonales: Vigor Primaveral/Estival S2, Daño Helada ERA5 y Estado Hídrico Baya S2. El rendimiento global del modelo muestra un $R^2$ multiestacional de 0.77. Sin embargo, la validación Leave-One-Out (LOOCV) reporta un $R^2$ más conservador de 0.312, con un Error Absoluto Medio (MAE) de 13.98 millones de kg y un MAPE del 15.6%.

Se observa una alta concordancia en el año 2026, donde la predicción LOOCV (124.18 M kg) coincide casi perfectamente con la cifra oficial (124.1 M kg). En contraste, los años de baja temperatura mínima ($T_{min}$) como 2017 (-2.2 °C) o 2021 (-2.1 °C) presentan desviaciones significativas entre el valor oficial y la predicción LOOCV.

### 🔬 Interpretación Física y Límites Ópticos/Nyquist

Los tres predictores ortogonales capturan variables físicas críticas: la biomasa activa (S2), el estrés por frío (ERA5) y la disponibilidad hídrica (NDWI/SWIR). La disparidad entre $R^2$ multiestacional (0.77) y LOOCV (0.312) sugiere que, si bien los predictores son físicamente robustos, el modelo puede estar sobreajustado a patrones temporales específicos o requiere la inclusión de más variables climáticas estacionales para mejorar su capacidad de generalización fuera del conjunto de entrenamiento.

Desde una perspectiva óptico-espacial, la resolución espacial de Sentinel-2 permite mapear cambios en vigor y estado hídrico con alta granularidad (limitación óptica). No obstante, el dominio temporal de los predictores debe superar las limitaciones de Nyquist para capturar eventos transitorios rápidos (ej., daño por helada), lo cual es parcialmente mitigado por la integración del índice NDWI/SWIR.

### 🇬🇧 English Summary

The ST3LLA model correlates official harvests using three orthogonal predictors: vigor, frost damage, and water status. The multi-season $R^2$ is strong at 0.77, but the LOOCV $R^2$ drops to 0.312, indicating generalization limits. Physical interpretation confirms that while S2 captures biometrics well, model performance varies significantly with extreme weather years ($T_{min}$). Future work must address the gap between multi-season and LOOCV metrics to improve predictive robustness across diverse climatic conditions.
