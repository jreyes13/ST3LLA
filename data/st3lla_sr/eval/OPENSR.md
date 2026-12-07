# Banco externo: SEN2SRLite (ESA OpenSR) con el protocolo ST3LLA · 2026-12-07 09:01

21 casos de la Ribera (7 pueblos × 3 pares PNOA). Verdad = PNOA de otro año. SEN2SR recibe Sentinel-2 a 10 m nativos (R, G, B, NIR) y devuelve 2,5 m; se colorea con la PNOA ancla igual que los demás métodos y se puntúa con el mismo cPSNR (desplazamiento y ganancia por método). Resolución efectiva: FRC (mediana; umbral 1/7 y 0,5). 

| Método | PSNR-Y | SSIM-Y | PSNR zona con cambio | FRC 1/7 | FRC 0,5 |
|---|---|---|---|---|---|
| Bicúbica (rejilla 128 del banco) | 17.551 | 0.248 | 18.217 | 10.6 m | 13.4 m |
| Bicúbica desde 10 m nativos | 17.541 | 0.248 | 18.193 | 9.2 m | 12.7 m |
| SISR ST3LLA (publicada) | 17.07 | 0.243 | 16.774 | 10.6 m | 13.5 m |
| **SEN2SRLite RGBN ×4 (ESA OpenSR)** | 17.516 | 0.247 | 18.148 | 8.7 m | 12.3 m |
| PNOA ancla (referencia, otra familia) | 18.179 | 0.435 | 15.702 | 1.8 m | 7.1 m |

- SEN2SRLite supera a la bicúbica desde 10 m nativos en PSNR-Y en **0/21** casos.
- Generado con código `220d182`. Modelo: tacofoundation/sen2sr · SEN2SRLite/NonReference_RGBN_x4 (Hugging Face).

