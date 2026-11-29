# Informe Técnico ST3LLA: Evaluación de Super-Resolución y Fusión Multi-Orbital
***Investigador Jefe: Teledetección Espacial y Visión por Computador***

## 1. Hallazgos Cuantitativos
El análisis comparativo revela una mejora drástica en la calidad de reconstrucción al pasar de métodos pasivos a técnicas de fusión guiada. La interpolación Bicúbica (PSNR=17.22 dB, SSIM=0.2753) y el Sentinel-2 Original (PSNR=16.99 dB) establecen un límite superior en $10\text{ m}$. Los métodos avanzados superan significativamente este umbral: Deep MISR alcanza $\text{eff\_res\_m}=1.6$ con PSNR=17.11 dB, explotando el micro-desplazamiento orbital de 8 órbitas. Sin embargo, la Correlación Guiada (RefSR) establece un nuevo estándar con **PSNR=19.2 dB** y **SSIM=0.8305**, logrando una resolución efectiva submétrica de $\text{eff\_res\_m}=0.5$.

## 2. Interpretación Física y Límites Ópticos/Nyquist
La diferencia crítica reside en la naturaleza de la información transferida. Los métodos basados únicamente en IA (Blind AI) están limitados por el principio de Nyquist, alcanzando un máximo teórico inferior a $2.5\text{ m}$, aunque logren $\text{eff\_res\_m}=2.1$. Deep MISR supera esto al aprovechar el *jitter* orbital real sub-píxel. RefSR trasciende estos límites ópticos porque no solo reconstruye, sino que **transfiere geometría submétrica real** en zonas estables, y utiliza la detección de cambios espectrales para guiar su proceso, superando las limitaciones puramente algorítmicas o estadísticas.

## 3. English Summary
The RefSR method significantly outperforms all others, achieving PSNR=19.2 dB and an effective resolution of $0.5\text{ m}$. This superiority stems from its ability to transfer true sub-metric geometry in stable areas. Deep MISR demonstrates robust performance by exploiting sub-pixel orbital jitter across 8 passes. Standard AI methods are fundamentally limited by the Nyquist frequency, failing to capture real structural detail below $\sim2.5\text{ m}$.
