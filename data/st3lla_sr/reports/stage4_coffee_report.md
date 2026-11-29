# Informe Técnico ST3LLA: Monitoreo de Deforestación y Sistemas Cafetaleros

## 📊 Hallazgos Cuantitativos
El análisis comparativo entre Brasil (BRA), Vietnam (VNM) y Honduras (HND) revela patrones divergentes en la presión antrópica sobre los ecosistemas. La tasa anual de pérdida forestal (`loss_pct_yr`) es significativamente más alta en HND con un 1.21%, superando a VNM (0.86%) y BRA (0.3%).

En términos de vigor vegetal, el Índice de Vegetación Normalizado (RVI) muestra que HND presenta el valor más alto (0.895), sugiriendo una alta biomasa residual o un tipo de cobertura diferente al observado en VNM (0.84). Respecto a la coherencia vertical SAR ($\text{vh\_vv\_db}$), VNM registra el valor más negativo (-6.31 dB), lo que indica la mayor variabilidad estructural superficial entre los tres sitios analizados, mientras que BRA mantiene una estabilidad intermedia (-6.09 dB).

## 🔬 Interpretación Física y Límites Ópticos/Nyquist
La disparidad en las tasas de pérdida ($\text{loss\_pct\_yr}$) subraya la heterogeneidad de los regímenes de uso del suelo; el alto RVI de HND, combinado con una alta tasa de deforestación, sugiere procesos rápidos de conversión agrícola intensiva.

Desde la perspectiva SAR/Óptica combinada, la variación en $\text{vh\_vv\_db}$ es crítica: un valor más negativo implica que las características físicas superficiales (estructura del dosel o humedad) cambian drásticamente con el tiempo o la estación. Estos cambios sugieren una perturbación estructural significativa, lo cual puede estar relacionado con los límites de Nyquist al capturar transiciones abruptas entre coberturas forestales y cafetaleras. La capacidad de ST3LLA para detectar estas variaciones en escalas espaciales finas es fundamental para mapear el frente de deforestación.

## 🇬🇧 English Summary
The analysis reveals varying deforestation pressures, with Honduras (1.21%) showing the highest annual loss rate among the three sites. Vietnam exhibits the lowest SAR vertical coherence (-6.31 dB), indicating high structural variability in its coffee systems. Brazil maintains the most stable land cover (0.3% loss). ST3LLA successfully integrates S2/S1 data to quantify these diverse rates and monitor rapid landscape transitions.
