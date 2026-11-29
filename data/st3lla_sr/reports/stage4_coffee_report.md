# Informe Técnico ST3LLA: Monitoreo de Deforestación y Sistemas Cafetaleros

**Proyecto:** ST3LLA (Sentinel-2 Super-Res + Sentinel-1 SAR)
**Tema:** Degradación del Uso del Suelo en América Latina y Asia.

---

### 📊 Hallazgos Cuantitativos

El análisis comparativo de los tres sitios revela patrones divergentes de degradación. Honduras (HND) presenta la tasa anual de pérdida más alta registrada ($\mathbf{1.21\%}$), acompañada por el índice vegetativo remoto (RVI) más alto ($\mathbf{0.895}$). Por contraste, Vietnam (VNM) exhibe una tasa de pérdida significativa ($\mathbf{0.86\%}$) y el RVI más bajo ($\mathbf{0.84}$), sugiriendo un estrés biótico severo. Brasil (BRA) muestra la menor tasa de pérdida anual ($\mathbf{0.3\%}$), con un RVI intermedio ($\mathbf{0.864}$).

En términos de polarimetría SAR, los valores $\text{VH}-\text{VV}_{\text{dB}}$ varían notablemente: HND registra el valor menos negativo ($\mathbf{-5.81 \text{ dB}}$), mientras que VNM presenta la mayor atenuación estructural ($\mathbf{-6.31 \text{ dB}}$).

### 🔬 Interpretación Física y Límites Ópticos/Nyquist

La correlación entre una alta tasa de pérdida (ej., HND) y un RVI elevado sugiere que el proceso de deforestación no es uniforme, sino que puede estar asociado a la conversión de sistemas agroforestales complejos. El valor $\text{VH}-\text{VV}_{\text{dB}}$ actúa como un indicador sensible de la estructura del dosel; valores menos negativos (más cercanos a 0 dB) indican una mayor complejidad estructural o diferente geometría de dispersión, lo cual es consistente con el patrón observado en HND.

Desde la perspectiva de adquisición de datos, la super-resolución espectral de S2 permite mapear cambios sutiles en la biomasa que son críticos para diferenciar entre deforestación total y degradación parcial (ej., sistemas cafetaleros). Sin embargo, dado que se monitorean tasas anuales ($\text{loss\_pct\_yr}$), el análisis debe considerar los límites del muestreo temporal de Nyquist. La variabilidad observada en la pérdida requiere una alta frecuencia de revisita para capturar transiciones rápidas y evitar subestimar la tasa real de cambio estructural.

### 🇬🇧 English Summary

The analysis reveals diverse deforestation patterns across the three regions. Honduras shows the highest annual loss ($\mathbf{1.21\%}$) paired with a high RVI ($\mathbf{0.895}$). Vietnam exhibits severe biotic stress, indicated by the lowest RVI ($\mathbf{0.84}$). The $\text{VH}-\text{VV}_{\text{dB}}$ metric correlates structural complexity; less negative values (e.g., HND at $\mathbf{-5.81 \text{ dB}}$) suggest complex canopy structures. Monitoring rapid change requires careful consideration of the Nyquist sampling limit to accurately capture annual loss rates.
