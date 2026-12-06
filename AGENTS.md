# AGENTS.md: protocolo común para agentes IA en ST3LLA

Este fichero lo leen **Gemini** (vía `GEMINI.md`) y **Claude** (vía `CLAUDE.md`). Es la única fuente
de reglas de colaboración. Idioma de trabajo: **español**.

## 1. Antes de empezar cualquier sesión

1. Lee [`docs/TRAZA.md`](docs/TRAZA.md), al menos las **últimas 3 entradas** y la sección *Estado de traspaso*.
2. Lee [`docs/00_VISION.md`](docs/00_VISION.md) si no lo has leído en esta sesión.
3. Mira [`docs/BACKLOG.md`](docs/BACKLOG.md) y comprueba que la tarea que vas a tocar no está `en curso` por otro agente.
4. Comprueba `git status` y `git log -5`: puede haber cambios del otro agente sin documentar.

## 2. Al terminar (o al pausar) la sesión

1. **Añade una entrada al final de `docs/TRAZA.md`** con la plantilla de ese fichero. Nunca edites ni borres entradas anteriores (solo se añade).
2. Actualiza el estado de las tareas tocadas en `docs/BACKLOG.md`.
3. Si cambió una métrica o se cerró un hallazgo, actualiza `docs/ESTADO.md`.
4. Reescribe la sección **Estado de traspaso** al principio de `docs/TRAZA.md` (es la única parte que se sobrescribe).

## 3. Contexto: ecosistema jreyes13.net

ST3LLA es **independiente** de TRISAT (GNSS) y WINE³ai (vino), los otros dos proyectos de jreyes13.net.
No mezcles código, datos ni objetivos entre ellos. La única dependencia es que el Control Panel de WINE³ai
lanza el pipeline de ST3LLA (ver *Rutas fijas*). El **Camino de Santiago** (`legacy/camino/`) es el origen
del proyecto: está **en pausa, no abandonado**. No lo borres ni lo muevas.

## 4. Reglas del proyecto

- **Honestidad científica (no negociable).** Sigue el protocolo de evaluación de `docs/00_VISION.md §4`.
  No publiques métricas, resoluciones ni imágenes que no se hayan medido u obtenido de verdad. Si algo es
  ilustrativo o transferido de PNOA, se etiqueta así. Un resultado negativo bien medido es válido.
- **Rutas fijas.** No renombres `scripts/copernicus/`, `scripts/copernicus/st3lla_sequential_pipeline.py`
  ni `data/st3lla_sr/`: los usa el Control Panel de WINE3ai y la web. Si hace falta, actualiza también
  `~/GitHub/WINE3ai/scripts/control_panel.py` y anótalo en la traza.
- **Producción.** `--stage deploy` y `scripts/deploy_st3lla.sh` publican en `st3lla.jreyes13.net` y
  hacen commit. Solo con permiso explícito del responsable (jreyes13).
- **Datos pesados.** No subas a git `*.pth`, `*.npz`, `*.tif`, `train_cache/`, `raw_arrays/`.
- **Commits.** Mensajes descriptivos en formato `tipo(ámbito): qué y por qué` (p. ej.
  `fix(eval): evaluar RefSR contra PNOA 2020 en vez de la referencia`). Incluye el ID de backlog (`B-02`).
- **Entorno.** Python 3.9 en `.venv/` (`requirements.txt`), GPU Apple Silicon (`mps`). LLM local en
  LM Studio (`LM_STUDIO_HOST`, por defecto `127.0.0.1:1234`).

## 5. Mapa rápido

| Necesito… | Mira |
|---|---|
| Entender el objetivo | `docs/00_VISION.md` |
| Un caso concreto | `docs/casos/0{1,2,3}_*.md` |
| Dónde está cada cosa en el código | `docs/ARQUITECTURA.md` |
| Qué está validado y qué no | `docs/ESTADO.md` |
| Qué hacer ahora | `docs/BACKLOG.md` |
| Qué hizo el otro agente | `docs/TRAZA.md` |
