# 🛰️ ST3LLA — ¿Hasta dónde puede llegar la IA con Copernicus?

<p align="left">
  <a href="https://st3lla.jreyes13.net"><img src="https://img.shields.io/badge/🌐_ST3LLA_Live-st3lla.jreyes13.net-738AAD?style=for-the-badge&logo=satellite&logoColor=white" alt="ST3LLA Live" /></a>
</p>

**ST3LLA** es un laboratorio independiente de Observación de la Tierra que busca **el límite real de la
inteligencia artificial** para obtener imágenes "casi reales" a partir de satélites abiertos.

> **Hipótesis central.** Si correlacionamos una **imagen aérea real** (ortofoto PNOA, 0,25 m/px) con las
> **imágenes de Copernicus Sentinel-2** (10 m/px) del mismo lugar, podemos aprender una relación que,
> aplicada a **cada nueva captura de Copernicus**, produzca una imagen real o muy cercana a la real,
> y saber con honestidad **dónde deja de funcionar**.

📖 Visión completa y protocolo de evaluación: [`docs/00_VISION.md`](docs/00_VISION.md)

---

## Ecosistema jreyes13.net

ST3LLA es uno de tres **proyectos independientes** publicados en [jreyes13.net](https://jreyes13.net):

| Proyecto | Tema |
|---|---|
| **TRISAT** | GNSS |
| **WINE³ai** | Vino |
| **ST3LLA** | Copernicus + IA (este repositorio) |

Cada uno tiene su propio repositorio y su propia web. El único punto de contacto técnico es que el
*Control Panel* de WINE³ai puede lanzar el pipeline de ST3LLA en su cola nocturna.

**Origen.** ST3LLA nació como visor del **Camino de Santiago**. Esa semilla germinó y evolucionó hacia
la Observación de la Tierra. El Camino no se descarta: queda **en pausa** en `legacy/camino/` y en la
pestaña "Legado: Camino" de la web, y se retomará en algún momento.

## Los tres casos de prueba

| # | Caso | Pregunta | Documento |
|---|------|----------|-----------|
| 1 | **Fuentecén → Ribera del Duero** | ¿Recupera la IA el detalle real de un pueblo conocido? ¿Explica el satélite la cosecha de uva de toda la D.O. año a año? | [`docs/casos/01_fuentecen_ribera.md`](docs/casos/01_fuentecen_ribera.md) |
| 2 | **Obras: A-11 y Madring** | ¿Podemos seguir obras rápidas (autovía, circuito F1) donde la ortofoto oficial no llega a tiempo? | [`docs/casos/02_obras_a11_madring.md`](docs/casos/02_obras_a11_madring.md) |
| 3 | **Deforestación en zonas cafeteras** | ¿Distinguimos la deforestación ligada al café en Brasil, Vietnam y Honduras con óptico + radar? | [`docs/casos/03_deforestacion_cafe.md`](docs/casos/03_deforestacion_cafe.md) |

**Fuentecén es el pilar.** Es el entorno de pruebas donde se conoce la verdad del terreno; los otros dos
casos solo heredan lo que se haya validado allí.

---

## Estructura del proyecto

```
ST3LLA/
├── index.html · app.html        Web pública (portada + comparador de cortinillas)
├── assets/                      Logos y marca
├── data/                        ⚠️ Rutas fijas: las usa la web y el Control Panel de WINE3ai
│   ├── st3lla_sr/               Datos activos: master JSON, tiles, informes, pesos .pth (no en git)
│   ├── st3lla_sr_bundle.js      Bundle que carga app.html
│   ├── sigpac_vineyards.js      55 parcelas de viñedo SIGPAC (generado por legacy_v1)
│   ├── routes_geojson.js        Rutas del Camino (pestaña "Legado")
│   └── copernicus/              Salidas del pipeline v1 (solo algunos SAR siguen enlazados)
├── scripts/
│   ├── copernicus/              ✅ PIPELINE ACTIVO (v2) — ver docs/ARQUITECTURA.md
│   ├── legacy_v1/               Pipeline v1 (Sprints 1-3), conservado como referencia
│   └── deploy_st3lla.sh         Publicación en st3lla.jreyes13.net
├── legacy/camino/               🌱 Semilla: Camino de Santiago (GPX, QGIS, scripts). En pausa, se retomará
├── docs/                        Visión, casos, arquitectura, estado, backlog y TRAZA
├── AGENTS.md                    Protocolo común para agentes IA (Claude, Gemini)
├── GEMINI.md · CLAUDE.md        Puntos de entrada de cada agente (importan AGENTS.md)
└── requirements.txt
```

## Documentación

| Documento | Para qué |
|-----------|----------|
| [`docs/00_VISION.md`](docs/00_VISION.md) | Objetivo, hipótesis, qué es físicamente posible y cómo se mide |
| [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md) | Pipeline, flujo de datos, web, despliegue, dependencias externas |
| [`docs/ESTADO.md`](docs/ESTADO.md) | Métricas actuales y hallazgos de la auditoría (qué está validado y qué no) |
| [`docs/BACKLOG.md`](docs/BACKLOG.md) | Tareas priorizadas con ID, para humanos y agentes |
| [`docs/TRAZA.md`](docs/TRAZA.md) | **Registro cronológico** de sesiones, decisiones y cambios (Claude ↔ Gemini ↔ jreyes13) |

## Ejecución local (Apple Silicon)

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt

# Pipeline activo por etapas (también lo lanza el Control Panel de WINE3ai)
.venv/bin/python scripts/copernicus/st3lla_sequential_pipeline.py --stage stage1   # Fuentecén SR
.venv/bin/python scripts/copernicus/st3lla_sequential_pipeline.py --stage stage2   # A-11 + Madring
.venv/bin/python scripts/copernicus/st3lla_sequential_pipeline.py --stage stage3   # Cosechas Ribera
.venv/bin/python scripts/copernicus/st3lla_sequential_pipeline.py --stage stage4   # Café / deforestación
.venv/bin/python scripts/copernicus/st3lla_sequential_pipeline.py --stage custom --lat 40.47 --lon -3.62 --date1 2025-03-01 --date2 2026-09-01 --name MiObra

# Publicar
./scripts/deploy_st3lla.sh
```

> ⚠️ `--stage deploy` hace `git commit` automático y publica en producción.

## Fuentes de datos

Copernicus Sentinel-2 L2A y Sentinel-1 RTC (vía Microsoft Planetary Computer / Element84 STAC) ·
PNOA (IGN/CNIG, WMS) · SIGPAC · ERA5 (Open-Meteo) · Consejo Regulador D.O. Ribera del Duero.

Licencia: ver [`LICENSE`](LICENSE).
