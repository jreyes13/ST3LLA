# 00 · Visión de ST3LLA

## 1. La idea en una frase

Encontrar **el límite real de la IA** para convertir cada nueva imagen gratuita de Copernicus
(Sentinel-2, 10 m/px, cada ~5 días) en una imagen **real o muy cercana a la real**, aprendiendo de la
correlación con una **imagen aérea de alta resolución** (PNOA, 0,25 m/px, cada ~2-3 años).

## 2. Hipótesis de trabajo

1. Una ortofoto PNOA y una escena Sentinel-2 del mismo lugar y época están **correlacionadas**: cada
   píxel de 10 m de Sentinel-2 es (aproximadamente) la media de 40×40 píxeles PNOA.
2. Si aprendemos esa relación en un sitio conocido (**Fuentecén**), podemos **transferirla** a fechas
   nuevas en las que solo hay Sentinel-2.
3. Donde el terreno **no ha cambiado** desde la ortofoto, la imagen resultante puede ser casi real.
   Donde **sí ha cambiado** (obra nueva, cosecha, tala), la IA solo puede aportar lo que Sentinel-2
   realmente midió, y eso es lo que define **el límite**.

## 3. Qué es físicamente posible (y qué no)

Esto no es pesimismo, es el marco que hace que los resultados sean creíbles.

| Técnica | De dónde sale el detalle | Límite esperado | Uso honesto |
|---|---|---|---|
| **Bicúbica** | De ningún sitio (interpolación) | 10 m | Línea base obligatoria |
| **SISR** (1 imagen, red neuronal) | De lo que la red "imagina" a partir de patrones aprendidos | Apenas mejora la información real; el detalle extra es *plausible*, no *medido* | Mejora visual; nunca presentarlo como resolución medida |
| **MISR** (varias pasadas) | De los desplazamientos sub-píxel entre órbitas | Ganancia real pero modesta (≈ ×2 en el mejor caso) | El único camino a detalle *medido* sin referencia |
| **RefSR** (con ortofoto de referencia) | De la **ortofoto PNOA** anterior | Muy alto donde no hay cambio; **0 donde hay cambio** | Es "PNOA reciclada + color de la fecha nueva". Debe etiquetarse así |

**El "límite de la IA" que buscamos** es precisamente cuantificar, por zona y por tipo de cambio,
cuánto detalle es **medido**, cuánto es **transferido** de la referencia y cuánto es **inventado**.

## 4. Protocolo de evaluación (obligatorio para cualquier métrica publicada)

1. **Verdad de referencia independiente.** Se evalúa contra una ortofoto PNOA de **fecha distinta** a
   la que se usa como referencia (ancla) para RefSR. Nunca contra la misma imagen.
2. **Sin fugas.** La verdad de referencia no puede usarse para ajustar color, histograma ni
   alineación de la entrada.
3. **Línea base siempre.** Toda métrica se publica junto a la de la bicúbica. Si no la supera, se dice.
4. **Separar zonas.** Métricas por separado en zonas *sin cambio* y *con cambio* (máscara de cambio).
5. **Resolución efectiva medida, no declarada.** Se calcula (p. ej. con curva MTF / respuesta en
   frecuencia o test de bordes) o no se publica.
6. **Validación cruzada honesta** en modelos de regresión (cosechas): se reporta el R² *fuera de
   muestra* (LOOCV) como cifra principal, junto con un modelo trivial de comparación.
7. **Etiquetado en la web**: cada imagen indica si es *medida*, *transferida de PNOA AAAA* o *ilustración*.

## 5. Cómo encajan los tres casos

```
          ┌─────────────────────────────────────────────┐
          │  CASO 1 · FUENTECÉN (laboratorio de verdad)  │
          │  Se valida el método contra PNOA conocida    │
          └───────────────┬─────────────────────────────┘
                          │ método validado + límites conocidos
        ┌─────────────────┼──────────────────────────┐
        ▼                 ▼                          ▼
  Ribera del Duero   CASO 2 · OBRAS             CASO 3 · DEFORESTACIÓN
  (cosecha por año)  A-11 por segmentos,        Café en Brasil, Vietnam,
  escala regional    Madring, cualquier obra    Honduras (óptico + radar)
                     → mucho cambio: el         → sin PNOA: el caso más
                       límite de RefSR            difícil, depende de MISR
                                                  y de Sentinel-1
```

## 6. Criterio de éxito

ST3LLA tiene éxito si puede afirmar, con números reproducibles:

- "En zonas sin cambio, la imagen de una fecha nueva se parece a la real con PSNR/SSIM X frente a Y de la bicúbica."
- "En zonas con cambio, la ganancia real es Z; por debajo de N m, el detalle es inventado."
- "El satélite explica un R² fuera de muestra de W de la variación anual de la cosecha de la D.O."

Un resultado negativo bien medido también es un éxito: **es el límite que buscamos.**
