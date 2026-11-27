# 🛰️ ST3LLA — Super-Resolución Fotográfica IA sobre Imágenes Copernicus Sentinel-2

<p align="left">
  <a href="https://st3lla.jreyes13.net"><img src="https://img.shields.io/badge/🌐_ST3LLA_Live-st3lla.jreyes13.net-738AAD?style=for-the-badge&logo=satellite&logoColor=white" alt="ST3LLA Live" /></a>
</p>

**ST3LLA** es un proyecto independiente de Observación de la Tierra e Inteligencia Artificial enfocado en explorar **el límite físico de la Super-Resolución Fotográfica True-Color** sobre imágenes satelitales abiertas de **Copernicus Sentinel-2 ($10\text{ m/px}$)**.

---

## 🔬 Arquitectura y Casos de Estudio

### 1. Laboratorio Base en Fuentecén (Ribera del Duero): Super-Resolución True-Color y Límite de la IA
- **Entrenamiento en GPU (`PyTorch MPS` — `RRDB-SRNet8x`):** Red residual densa con atención espacial y *PixelShuffle* ($\times 8$ lineal: de $10\text{ m/px}$ a $1.25\text{ m/px}$ usando las 4 bandas nativas de $10\text{ m}$ `[B04, B03, B02, B08]`), entrenada con pérdida combinada fotométrica `L1` + gradientes de borde + espectro `FFT` + consistencia física de sensor en municipios vecinos sin fuga de datos sobre Fuentecén.
- **Comparativa en Cortinillas Interactivas (*Split-Curtain*):**
  1. `Sentinel-2 True-Color Original (10 m/px)` vs `Bicúbica`.
  2. `SISR Ciego` (*Single-Image Super-Resolution* sin foto de referencia previa, mostrando el límite físico de Nyquist $\approx 2.5\text{ m}$).
  3. `MISR Multi-Temporal` (fusión sub-píxel de 8 órbitas reales despejadas).
  4. `RefSR con Puerta de Cambio` (*Change-Gated Reference Super-Resolution*), capaz de exportar la correlación aprendida a nuevas capturas de Copernicus (**Primavera Mayo 2025** y **Vendimia Septiembre 2026**).

### 2. Seguimiento de Obras Rápidas donde Google Maps No Llega (`Autovía A-11` y `Circuito F1 Madring`)
- **Circuito de Fórmula 1 `Madring` (IFEMA – Valdebebas, Madrid):** Reconstrucción en Super-Resolución True-Color de los 16 meses récord de obras desde el solar previo (`Marzo 2025`), explanación (`Octubre 2025`), construcción de *La Monumental* y boxes (`Junio 2026`) hasta el **Gran Premio de España inaugural (`Septiembre 2026`)**.
- **Autovía del Duero (`A-11`):** Evolución plurianual (`2017` $\rightarrow$ `2019` $\rightarrow$ `2023` $\rightarrow$ `2026`) desde tierras agrícolas hasta la doble calzada asfaltada.

### 3. Correlación con las Cosechas Oficiales de Uva (`D.O. Ribera del Duero` `2017–2026`)
- Cruce estadístico con validación cruzada ciega (*Leave-One-Year-Out*) entre las **10 campañas oficiales de vendimia del Consejo Regulador (`55,26 M kg` en 2017 hasta `129,56 M kg` en 2025 y `124,10 M kg` en 2026)** y 3 ventanas fenológicas anuales de Sentinel-2 (`R² = 0.642`, `MAE LOOCV = ±16,64 M kg`).

### 4. Anexo Independiente: Deforestación y Cultivo del Café (`Brasil`, `Vietnam`, `Honduras`)
- Comparativa en Super-Resolución True-Color + Radar Sentinel-1 entre café mecanizado a pleno sol (**Brasil**), monocultivo intensivo de Robusta (**Đắk Lắk, Vietnam**) y café Arábica de montaña bajo sombra (**Honduras**).

*(El catálogo histórico de tracks GPX del Camino de Santiago se conserva únicamente como archivo cartográfico legado).*

---

## 🛠️ Ejecución Local en GPU Apple Silicon

```bash
# Entrenar RRDB-SRNet8x en GPU MPS y regenerar todos los casos de uso
.venv/bin/python scripts/copernicus/train_st3lla_superres.py
.venv/bin/python scripts/copernicus/fix_colors_and_center_madring.py

# Desplegar a st3lla.jreyes13.net
./scripts/deploy_st3lla.sh
```
