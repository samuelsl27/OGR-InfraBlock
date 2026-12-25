# OGR InfraBlock

Programa de la suite OpenGeoRock de estabilidad de **cuñas en excavaciones subterráneas** (túnel de eje cualquiera o pozo vertical) formadas por tres familias de juntas: cuñas de perímetro y de frente, FS, presión de sostenimiento necesaria, sostenimiento, agua, sismo, tensiones in situ, probabilístico y orientación óptima del túnel.

Paquete instalable `ogr-infrablock`, paquete de importación `ogr_infrablock`. Usa
**OGR-CoreBlock** (`ogr-coreblock`, núcleo compartido de bloques de roca) por
una etiqueta fijada, y la apariencia común de **OGR-GUI** (`ogr-gui`). No
depende de `ogr-core`.

Autor y titular del copyright: Samuel Sáez López (UPCT). Licencia
AGPL-3.0-or-later.

> Este archivo es el **contrato de trabajo** con cualquier agente de IA. Se lee
> antes de cada acción, junto con la constitución (`spec/constitution/`), la de
> OGR-CoreBlock (`../../CoreBlock/OGR-CoreBlock/spec/constitution/`) y la spec
> activa. Si algo aquí contradice lo que parece razonable, gana este archivo — y
> si de verdad está mal, dilo antes de saltártelo.

---

## Stack

- **Lenguaje**: Python 3.11+, todo Python (ADR-0001 de OGR-CoreBlock).
- **Núcleo de bloques**: `ogr-coreblock` por etiqueta (`pyproject.toml`), nunca
  editable desde el árbol de OGR-CoreBlock.
- **GUI**: PySide6 (Qt 6) sobre `ogr_ui` y los widgets de `ogr_coreblock.ui`;
  3D con VTK (pyvista/pyvistaqt); gráficas con matplotlib.
- **Numérico**: NumPy, SciPy.
- **Agentes**: servidor MCP con el SDK `mcp` (extra `[mcp]`).
- **Tests**: el runner de OGR-CoreBlock (`ogr_coreblock.testing`) por `tests/_runner.py` (spec 001), sin pytest.
- **Formato de proyecto**: JSON puro, extensión `.ogrib`, con los resultados del análisis (spec 001).

## Comandos

Todo con el intérprete del `.venv` del repositorio (`.venv\Scripts\python`).

```bash
python -m pip install -e ".[mcp]"                     # instalar en editable, una vez
QT_QPA_PLATFORM=offscreen python tests/_runner.py     # toda la suite (la puerta de cada tarea)
python -m ogr_infrablock                              # abrir la aplicación
```

En PowerShell: `$env:QT_QPA_PLATFORM='offscreen'; .venv\Scripts\python tests\_runner.py`.

**Publicar una versión** (spec 016): la versión está solo en `ogr_infrablock/__init__.py` y sus notas en
`docs/changelog/CHANGELOG_vX.Y.Z.md`. `python -m pip install -e ".[build]"` y `python packaging/build.py` construyen los
instaladores de este sistema en `build/release/`; `packaging/check_installers.py --scope user` los instala, comprueba y
quita. La suite entera en verde aquí antes de la etiqueta `vX.Y.Z`; con ella, el workflow `release` construye y comprueba
los cinco instaladores y publica. A mano (`workflow_dispatch`) hace lo mismo sin publicar.

Cada corrida empieza con `tree:` y `shared:`; se niega con el código 2 si el
núcleo no es la versión fijada en `pyproject.toml` (hoy la `v0.1.27`), y si no
hay núcleo lo dice, con cómo seguir, y sale con el mismo código.

**Contra el árbol del núcleo** (para probar un cambio de OGR-CoreBlock que aún
no tiene etiqueta; nunca vale como evidencia de una versión):

```bash
PYTHONPATH=../../CoreBlock/OGR-CoreBlock QT_QPA_PLATFORM=offscreen python tests/_runner.py --dev-core
PYTHONPATH=../../CoreBlock/OGR-CoreBlock python -m ogr_infrablock
```

En PowerShell: `$env:QT_QPA_PLATFORM='offscreen'; $env:PYTHONPATH='..\..\CoreBlock\OGR-CoreBlock';
.venv\Scripts\python tests\_runner.py --dev-core`. El runner dice `DEV CORE` antes del primer
test y después de los totales.

El runner es el de OGR-CoreBlock (`ogr_coreblock.testing.runner`; `tests/_runner.py` solo dice
qué es este repositorio): en
paralelo por defecto, en serie cada 100 commits (`--serial`, `--parallel`,
`-j N`), los tests de tiempos (`TIMED`) al final y solos.

## Estructura

| Ruta | Contenido |
|---|---|
| `ogr_infrablock/core/section/` | Sección de la excavación, superficies (specs 002, 006) |
| `ogr_infrablock/core/excavation/` | Eje, longitud, túnel o pozo (spec 003) |
| `ogr_infrablock/core/joints/` | Juntas y combinaciones (spec 004) |
| `ogr_infrablock/core/wedges/` | Cuñas de perímetro y de frente (spec 005) |
| `ogr_infrablock/core/stress/` | Tensiones in situ por elementos de contorno (spec 008) |
| `ogr_infrablock/core/water/, core/support/` | Agua y sostenimiento (specs 007, 009) |
| `ogr_infrablock/core/probabilistic/` | Probabilístico (spec 012) |
| `ogr_infrablock/core/orientation/` | Orientación del túnel: barrido del eje, datos, expresiones de usuario (spec 013) |
| `ogr_infrablock/core/linear.py` | Los programas lineales de las cuñas, en un único hilo que no termina (spec 005, decisión 28) |
| `ogr_infrablock/core/processes.py` | El grupo de procesos del probabilístico y del barrido de orientaciones: hilos de BLAS, memoria, un proceso que falla, «Cancelar» (spec 012, decisión 45) |
| `ogr_infrablock/core/report/` | Resumen del proyecto, ajustes del informe y hoja de cálculo (.xlsx) propia (spec 014); el informe lo arma `api/report/` |
| `ogr_infrablock/core/automation/` | Variables de la automatización desde hoja de cálculo: rutas en el modelo escrito (spec 015) |
| `ogr_infrablock/core/project/` | Modelo por secciones, fichero `.ogrib`, huellas, deshacer y anfitrión del cálculo (`compute.py`: cada análisis se registra allí) (spec 001) |
| `ogr_infrablock/core/messages.py` | Mensajes del núcleo como plantillas inglesas; la ventana los traduce (spec 001) |
| `ogr_infrablock/api/` | Operaciones con nombre sin ventana, su catálogo, lotes y automatización (spec 015); `program.py`, el programa tal como lo ve la automatización de OGR-CoreBlock (C-017: llamada, trabajos y canal con la ventana son del núcleo). No importa PySide6, `gui`, `i18n` ni `mcp` |
| `ogr_infrablock/client.py` | La API desde Python con los mensajes traducidos (`Api(language=...)`, spec 015) |
| `ogr_infrablock/mcp_server/` | Servidor MCP (`ogr-infrablock-mcp`), el de OGR-CoreBlock (C-017): una herramienta por operación de la API; con la ventana abierta, trabaja en ella; solo escribe dentro de su carpeta de trabajo (spec 015). Aquí, su descripción y sus herramientas propias |
| `ogr_infrablock/i18n/` | Diccionarios `es_*.py` y traductor, sin Qt |
| `ogr_infrablock/gui/` | Ventana PySide6, diálogos y vistas; `actions.py` es la tabla de toda acción y menú, `inventory.py` su operación de la API |
| `packaging/` | Instaladores de Windows, macOS y Linux, y su comprobación (spec 016) |
| `tests/` | `test_<area>.py`, funciones `test_*` sin argumentos |
| `spec/constitution/` | Misión, principios, stack, guía de interfaz y roadmap |
| `spec/features/NNN-nombre/` | Specs en curso: `spec.md`, `plan.md`, `tasks.md`; `000-plantilla/` |
| `spec/completed/NNN-nombre/` | Specs terminadas y validadas |
| `.claude/skills/` | Las fases del flujo SDD como *skills* |

Capas en un solo sentido: `core → api → {gui, mcp_server, client}`; el núcleo no
importa Qt ni VTK. Lo que es igual en un talud y en un túnel **no se escribe
aquí**: se pide a OGR-CoreBlock (abajo).

Fuera del repositorio, en la carpeta del contenedor: `../Referencias/`
(bibliografía, análisis del programa de referencia, ejemplos y casos de
verificación: nunca se publica) y `../../Promps/` (prompts de desarrollo).

---

## Relación con OGR-CoreBlock

1. **El código de `ogr_coreblock` se cambia solo en OGR-CoreBlock.** Lo que este
   programa necesita del núcleo se pide por escrito (un prompt en
   `../../Promps/`); no se edita ni se copia aquí.
2. **Se fija una etiqueta** (`ogr-coreblock @ git+…@vX.Y.Z` en `pyproject.toml`)
   y se sube a propósito, en un commit propio, avisando para que OGR-CoreBlock
   corrija su `docs/consumidores.md`.
3. El `.venv` lleva el núcleo instalado desde esa etiqueta, nunca en modo
   editable.

---

## Flujo SDD

Metodología [hello-sdd](https://github.com/mouredev/hello-sdd), como el resto
de la suite. Cada paso deja su artefacto en el repo y **termina esperando la
aprobación explícita de la propietaria**.

| # | Fase | Artefacto | Skill | Regla clave |
|---|---|---|---|---|
| 0 | Constitución | `spec/constitution/*.md` | — | Cambia poco y solo con OK |
| 1 | Especificación | `spec/features/NNN-x/spec.md` | `/sdd-spec` | Qué y por qué; RF en EARS; sin código ni stack |
| 2 | Clarificación | Lista de dudas, luego `spec.md` corregido | `/sdd-clarify` | Solo detecta |
| 3 | Plan | `plan.md` | `/sdd-plan` | Sin código; cada decisión con su alternativa descartada y sus RF |
| 4 | Tareas | `tasks.md` | `/sdd-tasks` | ≤ 30 min, en orden, con RF y «Hecho cuando» |
| 5 | Implementación | Código + tests | `/sdd-implement Tn` | **Una tarea**, tests primero, suite en verde, marcar `[x]` y **parar** |
| 6 | Validación | Informe RF → test → resultado | `/sdd-validate` | Veredicto con evidencia; si queda completa, a `spec/completed/` |
| 7 | Cambio | Diff de `spec.md` | `/sdd-spec` | **Primero la spec**, luego el código |

`/ux-review` revisa una pantalla o diálogo contra la guía de interfaz.

Al empezar una feature, actualiza `spec/constitution/roadmap.md`; al
terminarla, márcala hecha allí. Numeración única para `spec/features/` y
`spec/completed/`; el código cita las specs por número.

---

## Reglas

Las de la suite (de OGR Slip2D y OGR Data), aplicadas a este programa.

### 1. El trabajo numérico se valida contra algo EXTERNO

Un caso publicado, una solución cerrada, un caso de verificación o el programa
de referencia con su captura en `../Referencias/` (que no se nombra, regla 9).
**Nunca** una instantánea de lo que el código imprime hoy.

### 2. Todo texto visible pasa por `tr()`

Con su entrada en `ogr_infrablock/i18n/es_*.py`; un test falla si un texto no pasa
por `tr()`, si le falta el español o si una clave sobra.

### 3. Toda acción es alcanzable desde un menú

Y desde el buscador de órdenes; la barra de herramientas, el panel lateral y el
menú contextual son atajos. Lo deshabilitado dice por qué.

### 4. Cabecera de licencia

Todo archivo Python, y todo YAML de la integración continua, empieza por las
dos líneas de la suite (spec 001, RF-3; como OGR-CoreBlock y OGR SupraBlock):

```
# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
```

### 5. Los tests no filtran estado

Idioma, tema, unidades, ajustes, semillas, cachés: lo que un test cambia, lo
restaura. Los ajustes del programa salen de un único punto aislable en los
tests.

### 6. Las anomalías se reportan ANTES de corregirlas

### 7. Ningún ajuste puede no hacer nada

Si añades una opción, añade el test que demuestra que **mueve el número**.

### 8. La interfaz cumple la guía de interfaz

[`spec/constitution/guia-de-interfaz.md`](spec/constitution/guia-de-interfaz.md),
que concreta la de Block (OGR-CoreBlock) y la base de OGR-GUI.

### 9. Ninguna referencia a la empresa del programa de referencia ni a sus productos

Regla de la propietaria (2026-11-24), como en OGR Data. Ni la empresa ni sus
programas ni sus formatos de fichero se nombran en el código, los comentarios,
la interfaz, los datos, los tests, las specs ni la documentación. Sus manuales
se **leen** en `../Referencias/`, **no se citan**: las fórmulas se citan por su
fuente científica original. Donde haga falta, «el programa de referencia». Lo
comprobará un test sobre todo archivo versionado (spec 001).

Las palabras ordinarias de la geotecnia que coinciden con el nombre de un
programa («dip», «dips», «slide», «sliding»…) están permitidas en cualquier
forma (decisión de la propietaria del 2026-12-06): la regla prohíbe los
nombres de la empresa y de sus programas como nombres propios y sus
extensiones de fichero.

### 10. Las dependencias de una spec se comprueban antes de cada fase

Regla de la propietaria (2026-12-06). Cada spec tiene una sección
«Dependencias» con las specs que necesita, si cada una es **dura** o
**blanda** y cuándo cuenta como hecha. Antes de **cualquier** fase del flujo
SDD de esa spec (clarificación, plan, tareas, implementación, validación):

1. Se comprueba cada dependencia **dura**:
   - **de este repositorio**: su carpeta está en `spec/completed/` y
     `spec/constitution/roadmap.md` la marca «Hecho»;
   - **de OGR-CoreBlock**: el roadmap de OGR-CoreBlock
     (`../../CoreBlock/OGR-CoreBlock/spec/constitution/roadmap.md`) la marca
     «Hecho» **y** la etiqueta de `ogr-coreblock` que fija `pyproject.toml` es
     la versión que la incluye o una posterior (la columna «Versión» de ese
     roadmap). Probar contra el árbol del núcleo (`--dev-core`) sirve para
     avanzar, nunca para dar una dependencia por hecha;
   - las tres partes de C-016 (a, b, c) cuentan por separado, cada una con su
     línea en el roadmap de OGR-CoreBlock.
2. Si falta alguna dura, **no se empieza**: se avisa a la propietaria con la
   lista de lo que falta (spec, repositorio y qué le falta para contar como
   hecha). Solo ella puede decidir seguir igualmente; si lo decide, se apunta
   en la sección «Dependencias» con la fecha.
3. Una **blanda** no bloquea: se sigue sin ella y el plan dice cómo se
   conecta cuando llegue.
4. **Antes del plan, la spec se reevalúa** con `/sdd-clarify` contra el código
   y las specs de las que depende tal como están ese día: el software avanza y
   lo que se escribió en borrador puede haber quedado atrás (nombres,
   unidades, interfaces, decisiones nuevas). La fecha queda en la línea
   «Última reevaluación» de su sección «Dependencias». Si después cambia
   alguna dependencia (se termina, se modifica o sale una etiqueta nueva del
   núcleo), se reevalúa otra vez antes de seguir.

El mapa de todas las dependencias está en el roadmap de Block
(`../../00_ROADMAP.md` desde la carpeta del repositorio; no se versiona). Si
no coincide con la sección «Dependencias» de una spec, se avisa antes de
seguir.

---

## Forma de trabajar

- **Antes de una tarea no trivial, propón un plan y espera el OK.**
- **Una tarea a la vez.** Al terminar, di qué cambiaste y qué probaste.
- **Si no estás seguro al 80 %, pregunta. No inventes**, sobre todo en
  fórmulas.
- **Sé escéptico con lo que te piden.** Si algo huele mal, dilo.
- Commit y push solo cuando la propietaria lo pida.

## Al terminar cualquier tarea

1. Ejecuta la suite entera y confirma `Failed: 0`.
2. Marca la tarea `[x]` en su `tasks.md`.
3. Di qué RF cubre, qué probaste y qué falta por probar.
4. Para. No empieces la siguiente.

## No hagas

- **No implementes nada que no esté en una spec aprobada.**
- **No reescribas aquí lo que es de OGR-CoreBlock**: pídelo.
- **No instales dependencias sin preguntar** (licencia compatible con AGPL).
- **No uses `pytest`**.
- **No abras diálogos modales en código que ejecute un test.**
- **No cambies el formato de proyecto** sin actualizar antes su spec; los
  ficheros viejos deben seguir abriendo.
- **No toques los tests de validación** para hacer pasar un cambio.
- **No añadas telemetría ni llamadas de red.**
- **No cambies `LICENSE`** ni las cabeceras SPDX sin pedirlo.
- **No copies texto de manuales comerciales** (`../Referencias/`).

## Convenciones de código

- Comentarios que explican **por qué**; la spec que motiva un bloque se cita.
- Docstrings en funciones públicas, **con la referencia de toda fórmula**.
- Nombres en inglés en el código; español solo en `i18n/` y en `spec/`.
- Unidades internas: kN, kPa, m, kN/m³, grados (las de OGR-CoreBlock); la
  conversión a la unidad de pantalla, solo en la interfaz.
- Desplegables con valor guardado: texto traducido, valor en `itemData`.

---

© 2026 Samuel Sáez López — UPCT — AGPL-3.0-or-later
