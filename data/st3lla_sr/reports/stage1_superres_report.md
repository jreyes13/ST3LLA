# Informe Técnico ST3LLA: Evaluación de Super-Resolución en el Límite de Nyquist

**Investigador Jefe:** [Su Nombre/ST3LLA Lead]
**Fecha:** 2024
**Asunto:** Comparativa de Métodos de Mejora Espacial (Sentinel-2) vs. Restricciones Ópticas.

---

### 📊 Hallazgos Cuantitativos

El análisis comparativo revela una clara jerarquía en la calidad de reconstrucción espacial. Los métodos puramente matemáticos o basados en IA sin referencia externa, como Bicúbica ($\text{PSNR}=17.22 \text{ dB}$) y CleanRRDB-8B ($\text{PSNR}=17.31 \text{ dB}$), mejoran marginalmente el PSNR respecto al original (16.99 dB) pero fallan en capturar la estructura real de Fuentecén.

El rendimiento óptimo se alcanza con **Correlación Guiada con Puerta de Cambio (RefSR)**, logrando un $\text{PSNR}$ superior de $19.77 \text{ dB}$ y un coeficiente $\text{SSIM}=0.8854$. Este método reduce la resolución efectiva a $0.5 \text{ m}$. Por el contrario, forzar una GAN más allá del límite óptico (PatchGAN) resulta en una degradación de la calidad ($\text{PSNR}=16.81 \text{ dB}$) y la introducción de artefactos visibles.

### 🔬 Interpretación Física y Límites Ópticos/Nyquist

Los resultados confirman que el escalamiento espacial efectivo está intrínsecamente limitado por las propiedades físicas del sensor Sentinel-2. Los métodos avanzados (MISR, CleanRRDB) demuestran capacidad para mejorar la resolución hasta $1.7 \text{ m}$ o $2.2 \text{ m}$, explotando fenómenos como el micro-desplazamiento orbital sub-píxel.

Sin embargo, RefSR supera estas limitaciones al no intentar *inventar* información de alta frecuencia; en su lugar, transfiere la geometría submétrica real en zonas estables y solo recurre a IA pura cuando detecta un cambio espectral significativo. Esto demuestra que el límite físico (Nyquist) exige una estrategia híbrida: **transferencia geométrica basada en evidencia** sobre la mera reconstrucción algorítmica.

### 🇬🇧 English Summary

The analysis confirms that pure AI super-resolution methods struggle near the Nyquist limit, often introducing artifacts or failing to capture true structure.
RefSR significantly outperforms all tested techniques ($\text{PSNR}=19.77 \text{ dB}$), achieving a $0.5 \text{ m}$ effective resolution.
This superior performance is attributed to its hybrid approach: transferring real sub-metric geometry where possible.
The findings underscore that physical constraints dictate the need for evidence-based fusion over pure algorithmic reconstruction.
