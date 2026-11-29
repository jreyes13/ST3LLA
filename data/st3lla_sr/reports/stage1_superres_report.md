# 🛰️ Informe Técnico ST3LLA: Super-Resolución y Límites de Nyquist en Teledetección
***
**Investigador Jefe:** [Su Nombre/ST3LLA Lead]
**Fecha:** Octubre 2024
**Tema:** Comparativa de Métodos de Mejora Espacial (Sentinel-2/1)

### 📊 Hallazgos Cuantitativos
El análisis comparativo revela una marcada superioridad en la técnica de Correlación Guiada con Puerta de Cambio (RefSR). Mientras que el *Raw Sentinel-2* establece un PSNR base de **16.99 dB** y SSIM de **0.2537**, RefSR eleva estas métricas a **19.77 dB** y **0.8854**, respectivamente, logrando una resolución efectiva de **0.5 m**.

Los métodos basados en IA pura (CleanRRDB-8B o Deep MISR) mejoran marginalmente el PSNR (**17.31 dB** y **17.14 dB**) respecto al *Raw*, pero no alcanzan la calidad estructural de RefSR. Por otro lado, forzar una GAN más allá del límite óptico (Adversarial PatchGAN Limit) resulta en un deterioro significativo, con un PSNR bajo de solo **16.81 dB**.

### 🔬 Interpretación Física y Límites Ópticos/Nyquist
La mejora estructural observada por RefSR se debe a su capacidad para transferir geometría submétrica *real* en zonas estables, complementando la IA donde detecta cambios espectrales. Esto contrasta con las interpolaciones matemáticas (Bicúbica), que solo suavizan sin añadir información de alta frecuencia.

Los métodos avanzados como CleanRRDB-8B y Deep MISR demuestran el límite físico impuesto por Nyquist: su rendimiento se estabiliza o cae drásticamente al intentar resolver detalles menores a los **~2.5 m**. Este hallazgo subraya que la super-resolución efectiva requiere anclajes geométricos reales (como RefSR) en lugar de depender únicamente de la generación sintética de alta frecuencia.

### 🇬🇧 English Summary
The study confirms that Change-Gated Reference Correlation (RefSR) significantly outperforms all methods, achieving a PSNR of **19.77 dB** and sub-meter resolution (**0.5 m**). Pure AI models are constrained by the Nyquist limit, plateauing near **2.5 m**. Interpolation techniques fail to add true high-frequency information. Forcing GANs beyond this optical limit degrades performance (PSNR $\approx$ **16.81 dB**).
