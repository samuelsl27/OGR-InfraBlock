# Plan 001 — Ventana, proyecto y esqueleto

Sin código. Cada apartado dice qué RF cubre. Spec aprobada el 2026-12-07 (reevaluada ese día). El
diseño es el de S-001 de OGR SupraBlock (plan aprobado el mismo día), por decisión de la
propietaria: aquí se dice lo que es igual en una línea y lo que cambia con detalle.

**Paso 0, dependencias (regla 10).**
- **Duras que faltan:**
  - la etiqueta `v0.1.0` de OGR-CoreBlock (C-001 y C-012 ya están «Hecho»);
  - las dos peticiones de S-001 del 2026-12-07, que citan esta spec: `ogr_coreblock.testing` y el
    buscador de órdenes de OGR-GUI.
- La propietaria decidió seguir el 2026-12-07 (sección «Dependencias» de la spec). Se trabaja contra
  el árbol del núcleo (`--dev-core`), que no vale como evidencia.
- RF-1, RF-2 y RF-28 quedan sin dar por hechos hasta que lleguen sus piezas, y la spec no se cierra
  sin la `v0.1.0` fijada.
- Blandas: ninguna (C-009 pasó a I-003).

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **El modelo es un valor inmutable** (dataclasses congeladas) hecho de **secciones registradas**. Cada sección da su nombre en el fichero, sus valores por defecto, su lectura con validación (ruta del campo y motivo), su escritura, lo que no entra en la huella y la versión del formato en que apareció. La 001 registra `settings`; la 002 añadirá `section`, la 003 `axis`, la 004 `joints`, etc. | Un diccionario libre: cada spec validaría a su manera y los errores no dirían la ruta. Una clase con todo el modelo: la 001 tendría que conocer la sección y las juntas (decisión 13). | RF-5, RF-6, RF-9 |
| **Deshacer por instantáneas del modelo inmutable**: pares (nombre, modelo), hasta 200, ir a cualquier punto. «Modificado» compara la huella del documento con la guardada. | Órdenes con `do`/`undo`: cada spec escribiría la inversa de cada edición. Una bandera «sucio»: no ve que deshacer volvió al estado guardado (decisión 30). | RF-15, RF-18 |
| **Dos huellas SHA-256 del JSON canónico**: la **del modelo** (sin unidades, nombres, colores ni visualización; cada sección declara lo suyo) decide si un resultado está desfasado; la **del documento** (todo lo que se guarda salvo los resultados) decide «modificado». Los resultados no entran en ninguna: calcular nunca modifica el proyecto. | Una sola huella: cambiar de unidades dejaría desfasados los resultados, o no marcaría el proyecto (decisión 5). Que calcular marque el proyecto, como el programa de referencia en el probabilístico: lo señala su análisis de interfaz como fallo. | RF-12, RF-15, RF-19 |
| **Anfitrión del cálculo en `core`**: un registro de análisis, vacío en la 001 (clave, nombre como clave de `tr()`, si puede tardar y `compute(modelo, cancelado, progreso) → resultado JSON`); el motor calcula los activos, recoge el error de cada uno aparte y sella cada resultado con la huella del modelo y las versiones del programa y de OGR-CoreBlock. | Que cada spec (005, 008, 012) conecte su cálculo a la ventana: tres maneras de marcar desfasados y de guardarlos. | RF-12, RF-19, RF-21, RF-27 |
| **El núcleo no escribe textos**: plantillas inglesas con campos en un catálogo (`core/messages.py`); la API las devuelve en inglés y la ventana las traduce con `tr()`; el test de textos recorre el catálogo. | Mensajes en español en el núcleo: el principio 5 de Block lo prohíbe. | RF-8, RF-9, RF-21, RF-32 |
| **Fichero** `.ogrib`: JSON con `allow_nan=False`, `ensure_ascii=False`, sangría 2, salto final, claves en el orden fijo del código; no finitos de los resultados como `"inf"`, `"-inf"`, `"nan"`; versión entera desde 1 con una conversión por versión; lo desconocido se rechaza nombrándolo. | `sort_keys`: se leería peor. `jsonschema`: dependencia nueva para lo que ya hacen las lecturas. Ignorar lo desconocido: pierde datos (decisión 27). | RF-6–RF-9 |
| **Guardado atómico** (temporal en la misma carpeta y `os.replace`) y, para RF-11, el SHA-256 de los bytes leídos o escritos comparado con lo que hay en disco al guardar. | La fecha de modificación: OneDrive la cambia sin cambiar el contenido. Un vigilante continuo: más piezas (decisión 21). | RF-10, RF-11 |
| **La API es un espacio de trabajo con proyectos abiertos y operaciones con nombre** (`project_new`, `project_open`, `project_save`, `project_close`, `project_validate`, `project_summary`, `settings_get`, `settings_set`, `compute`, `history`, `history_go_to`, `undo`, `redo`) que devuelven diccionarios; la ventana las llama; un inventario dice qué operación usa cada acción o por qué es solo de la interfaz. | Que la ventana edite el modelo directamente: dos caminos que acaban distintos. | RF-35 |
| **Una ventana por proyecto dentro de un proceso**, con un controlador (`gui/app.py`) que guarda documentos y ventanas: abre, activa, sale y rehace las ventanas al cambiar de idioma. Las vistas de un proyecto (011) irán dentro de su ventana. | Ventana MDI con documentos y vistas mezclados (programa de referencia): dos niveles de documentos (decisión 9). | RF-13, RF-16, RF-33 |
| **Instancia única con `QLocalServer`/`QLocalSocket`** (tubería con nombre en Windows), nombre con un hash del usuario, mensaje JSON de rutas absolutas, 2 s de espera. | Un puerto TCP local: es red. `QSharedMemory`: no lleva el mensaje. | RF-13, RF-14 |
| **Idioma sin reiniciar rehaciendo las ventanas** (como OGR Data y S-001): `ogr_ui.i18n.set_language`, y cada ventana se cierra sin preguntar y se abre otra con el mismo documento, historial, geometría y barras. El tema, al momento con `ogr_ui.themes.apply_theme`. | Retraducir widget a widget: se rompe con cada texto nuevo. Reiniciar: contra lo que pide la spec (decisión 16). | RF-33 |
| **Acciones declaradas en una tabla** (clave, texto inglés, atajo, menú, botón de barra, separador, casilla) de la que salen los menús, la barra y el inventario; atajos `Qt.WindowShortcut` añadidos a la ventana; una puerta (`gate`) deshabilita con su motivo y deja la pista de lo que hace cuando está habilitada. | Crear cada acción a mano: una acción olvidada fuera de un menú es lo que vigila la regla 3. | RF-17, RF-29–RF-31, RF-34 |
| **Barra de estado**: `ogr_ui.widgets.status_bar.ElidingStatusBar`, con el estado del cálculo, las notas de los análisis y huecos con nombre que llenan otras specs (`status_slot("joints")` de la 004, `status_slot("min_fs")` de la 005…). | `OgrStatusBar`: es la del dibujo CAD; la sección (002) la usará en su vista, no en la ventana. | RF-32 |
| **Ajustes del proyecto**: árbol de páginas desde un registro (`PAGES`), la 001 trae «Unidades» y «Análisis»; una página sin campos no se muestra; el diálogo edita una copia y al aceptar hace un paso «Ajustes del proyecto». Ctrl+J. | Un diálogo fijo con todas las páginas: cada spec lo tocaría (decisión 15). | RF-23–RF-26 |
| **Valores por defecto del usuario, cálculo automático y recientes** en `ogr_ui.Preferences` (QSettings aislable con `OGR_SETTINGS_DIR`): claves `project_defaults` (JSON de unidades y `settings`), `auto_compute` y `recent_files` (8). La API sin ventana usa los de fábrica salvo que se le pasen. | En el proyecto: son del usuario (decisión 5). Un fichero propio: otro sitio que aislar (regla 5). | RF-5, RF-17, RF-20, RF-26 |
| **Segundo plano**: cada análisis dice si puede tardar; los que sí, con `ogr_ui.background.run_task` (progreso y Cancelar); los demás, en línea. Cancelar deja el resultado anterior desfasado. | Todo en segundo plano: un diálogo que parpadea en cada edición rápida. | RF-22 |
| **Runner común sin copia** (cambio del 2026-12-07, T30): `tests/_runner.py` fino que llama a `ogr_coreblock.testing.runner.cli` con `own=("ogr_infrablock",)`, `shared=("ogr_coreblock",)`, `pinned` leído del `pyproject.toml` y `label="ogr-infrablock"`. El runner abre con `tree:` y `shared:`, se niega con el código 2 si mediría otro árbol u otra versión, y con `--dev-core` dice `DEV CORE` antes y después de los totales. Si el núcleo no se puede importar, el envoltorio lo dice y sale con ese mismo código 2. La regla 9 y la cabecera, de `ogr_coreblock.testing.rule9` y `.header`. (Antes: el `tests/_runner.py` y el `tests/test_rule9.py` del árbol del núcleo, solo con `--dev-core`.) | Copiar `_suite.py` (≈ 700 líneas) y la lista de la regla 9 (decisión 1). | RF-1, RF-2 |
| **Entorno**: `.venv` con el mismo Python (3.12) y las mismas versiones que el de OGR SupraBlock (las dependencias que declara el núcleo: `numpy`, `scipy`, `matplotlib`, `PySide6`, `pyvista`, `pyvistaqt`, `ogr-gui@v0.2.0`, y `mcp`); el programa con `pip install --no-deps -e .` mientras la etiqueta `v0.1.0` no existía, con el núcleo solo por `PYTHONPATH` (`--dev-core`); desde T32 (2026-12-08), `pip install -e ".[mcp]"` con la `v0.1.0` instalada desde su etiqueta. | El núcleo en editable: lo prohíbe `AGENTS.md`. Desde una rama: «nunca una rama». | RF-1 |
| **El buscador de órdenes no se escribe aquí**: llega de OGR-GUI. Mientras, no hay entrada «Buscar orden...» (la spec prohíbe entradas «llegará más tarde»). Cuando llegue se conecta a la tabla de acciones y a los motivos. | Uno provisional: copia por adelantado de una pieza común. | RF-28 |

**Cambio del 2026-12-23 (R01-34, RF-38 a RF-41).** La regla en `core/project/properties.py`, sin Qt ni API; las dos
operaciones en `api/ops/properties.py`; el diálogo en `gui/import_properties.py`, que enseña los datos con las filas del
informe (`api/report/content.property_rows`). El modelo y el formato del fichero no cambian.

## Capas y archivos

Respetando `core → api → {gui, mcp_server}`. `core` no importa Qt, VTK, `ogr_ui`, `ogr_coreblock.ui`
ni `ogr_coreblock.units`.

- `ogr_infrablock/__init__.py`: `__version__`, una sola vez (el `pyproject.toml` la lee).
- `ogr_infrablock/core/messages.py`: el catálogo de plantillas inglesas. RF-8, RF-9, RF-21, RF-32.
- `ogr_infrablock/core/project/`:
  - `sections.py`: registro de secciones y la sección `settings` (análisis activos). RF-5, RF-6, RF-23.
  - `model.py`: el modelo inmutable y el proyecto por defecto con los valores del usuario. RF-5.
  - `fileformat.py`: el `.ogrib` (envoltorio, versión, conversiones, no finitos, rechazos con ruta,
    escritura canónica y atómica, huella de los bytes). RF-6–RF-11.
  - `fingerprint.py`: las dos huellas. RF-12, RF-15, RF-19.
  - `history.py`: el historial de instantáneas. RF-18.
  - `document.py`: un documento (modelo, historial, ruta, huellas, resultados y su estado). RF-11,
    RF-15.
  - `compute.py`: el registro de análisis y el motor. RF-12, RF-19, RF-21, RF-22, RF-27.
- `ogr_infrablock/api/`: `workspace.py` (RF-13), `ops/project.py`, `ops/settings.py`,
  `ops/compute.py`, `ops/history.py` y `ops/__init__.py` con `OPERATIONS` y `call` (RF-35);
  `units.py`, la frontera de las unidades con `ogr_coreblock.units` (RF-25).
- `ogr_infrablock/__main__.py` y `ogr_infrablock/gui/`:
  - `app.py`: arranque, preferencias, tema e idioma, controlador de ventanas, salida y
    reconstrucción por idioma. RF-5, RF-13, RF-16, RF-17, RF-20, RF-26, RF-33.
  - `single_instance.py`: servidor y cliente locales. RF-14.
  - `actions.py`: la tabla de acciones, menús y puertas. RF-17, RF-29, RF-31, RF-34.
  - `main_window.py`: menús, barra, barra de estado, recientes, cálculo y preguntas. RF-15, RF-17,
    RF-19–RF-22, RF-30–RF-32.
  - `questions.py`: las preguntas modales, sustituibles en los tests. RF-10, RF-11, RF-15, RF-16.
  - `project_settings.py`: el diálogo, el registro de páginas y «Por defecto...». RF-23–RF-27.
  - `history_dialog.py`: el historial y el desplegable de deshacer. RF-18.
  - `inventory.py`: acción → operación de la API, o motivo de que sea solo de la interfaz. RF-35.
- `ogr_infrablock/i18n/`: `__init__.py` (`spanish()` e `install()`), `es_messages.py`,
  `es_window.py`, `es_project.py`. RF-3, RF-33.
- `ogr_infrablock/mcp_server/`: nada en esta spec (spec 015).
- `tests/`: `_runner.py`, `_shared.py` (regla 9 del núcleo), `_fakes.py` (análisis de prueba),
  `_gui.py` (programa con preferencias aisladas y preguntas contestadas), `data/format_v1.ogrib` y un
  `test_<área>.py` por área.
- `pyproject.toml`: licencia SPDX, `setuptools>=77`, versión dinámica; la fijación `v0.1.0` se queda.
- `AGENTS.md`: regla 4 con dos líneas, la estructura con `core/project/compute.py` y los comandos
  con `--dev-core`.

## Modelo de datos

El fichero, versión 1:

```
{
  "format": "ogrib",
  "format_version": 1,
  "written_by": {"program": "0.0.0", "ogr_coreblock": "0.1.0"},
  "units": "metric_kpa",
  "model": {
    "settings": {"analyses": {}}
  },
  "results": {
    "<análisis>": {"model_fingerprint": "…", "program": "…", "ogr_coreblock": "…", "data": {…}}
  }
}
```

- `units` es `UnitSystem.key` de OGR-CoreBlock 012; los valores del modelo, en unidades internas.
- `analyses` solo admite análisis registrados (en la 001, ninguno: `{}`; los tests registran los
  suyos). Cuando la 005 registre los suyos subirá la versión con su conversión (se añaden activos).
- Compatibilidad: cada spec que añade una sección sube la versión y registra su conversión (la
  sección que falta toma sus valores por defecto) y su fichero de ejemplo en `tests/data/`. Un
  fichero de versión posterior, de otro formato, con una clave desconocida o sin una obligatoria se
  rechaza nombrándola.
- No se guardan el historial, los decimales, la visualización, el cálculo automático ni los
  recientes.

## Validación numérica

Esta spec no tiene fórmulas propias.

- **Unidades (RF-25):** la conversión y la escritura son de OGR-CoreBlock 012, validada contra NIST
  SP 811. Aquí se comprueba que el programa las usa, con números del túnel: 5 m → «5.00 m» en
  métrico y «16.40 ft» en imperial (5 / 0,3048 = 16,4042); 27 kN/m³ → «171.88 lbs/ft³» en psf
  (27 / 0,1570874638462 = 171,880); 100 kPa → «0.10 MPa» (la cohesión por defecto en las unidades
  del programa de referencia). Tolerancia: el texto exacto con los decimales por defecto.
- **Proyecto por defecto (RF-5):** la 001 solo comprueba sus ajustes (unidades kPa, análisis
  activos); cada sección la contrasta su spec con la captura 001 y las notas de sesión.
- **Idempotencia:** abrir y guardar el ejemplo de la versión 1 da los mismos bytes (identidad, no una
  instantánea de un número).

## Estrategia de tests

Runner propio, sin pytest; todo con `QT_QPA_PLATFORM=offscreen` y sin diálogos modales que esperen
(el runner común los bloquea y aísla los ajustes).

- **Esqueleto** (`test_runner.py`, `test_package.py`, `test_rules.py`, `test_layers.py`): el
  envoltorio sin núcleo con `testing` falla y dice cómo seguir, con `--dev-core` corre y lo dice dos
  veces; la versión escrita una vez; la regla 9 sobre los archivos versionados y con un nombre
  prohibido de prueba; las dos líneas de cabecera; las capas, con un paquete falso que debe fallar;
  nada nombra `ogr_core`.
- **Fichero** (`test_sections.py`, `test_project_file.py`, sin Qt): ajustes y sus rechazos; ida y
  vuelta byte a byte; el ejemplo de la versión 1; `"inf"` en los resultados; rechazos con su ruta;
  conversión desde una versión 0 construida en el test; escritura atómica; ruta con «ñ»; solo
  lectura; fichero cambiado en disco.
- **Historial y huellas** (`test_history.py`): 200 pasos; volver al guardado; unidades fuera de la
  huella del modelo; un historial por documento; calcular no modifica.
- **Cálculo** (`test_compute.py`, análisis de prueba registrados solo en el test y quitados al
  acabar, regla 5): activos, fallo aislado, desfasados por huella o versión, cancelación.
- **API** (`test_api.py`, `test_units.py`): cada operación; ya abierto; resultados desfasados al
  abrir; valores por defecto del usuario; rechazos; los textos de «Validación numérica».
- **Ventana** (`test_actions.py`, `test_window.py`, `test_project_settings.py`,
  `test_single_instance.py`): menús en el orden de RF-31 sin vacíos, `menus.unreachable` y
  `menus.silent_disabled` vacíos, Archivo completo, «Abrir la carpeta» con su motivo, recientes,
  preguntas al cerrar y al salir con la respuesta puesta por el test, ya abierto, atajos con el foco
  en otro widget y tras un diálogo, barra de estado, cálculo automático y F9, segundo plano con
  Cancelar, ajustes (páginas, vacía oculta, todos desmarcados, imperial, un paso, Escape, 1366×768
  en los dos idiomas, «Por defecto...»), instancia única.
- **Idioma y tema** (`test_i18n.py`): `ogr_ui.testing.texts` (`counted`, `ghost_exceptions`,
  `missing_translations`) sobre el código, el catálogo y las acciones; `install()` no cambia claves
  de OGR-GUI; cambio a español en vivo con el mismo documento e historial; tema oscuro sin rehacer;
  se recuerdan los dos; el test los deja como estaban.
- **API e interfaz** (`test_inventory.py`): toda acción en el inventario, toda operación citada
  existe, ningún motivo vacío, la misma edición por la API y por la ventana da el mismo documento.
- **Rendimiento** (test de tiempos): un proceso nuevo, offscreen, con una variable de entorno de
  prueba que cierra el programa al mostrar la primera ventana, tarda < 5 s.
- **Regla 7:** unidades (el número escrito cambia), casillas de análisis (uno desmarcado no se
  calcula), cálculo automático (sin él no se recalcula), «Por defecto...» (un proyecto nuevo sale con
  lo guardado).

**UX:** B1 (arranque con el proyecto por defecto), B2 (recalcula y redibuja la barra de estado), B5
(estado del cálculo), B6 (motivos), B7 (tabla de acciones, atajos de ventana, test de foco), B8
(Escape en el diálogo de ajustes cierra solo un editor abierto), B9 (deshacer, sin otra instancia),
B12 (unidades), 1366×768 (`ogr_ui.dialog_size.open_at_content_size` y un test en los dos idiomas).

Textos nuevos en `i18n/es_window.py`, `es_project.py` y `es_messages.py`.

## Riesgos

- **Dependencias que no llegan.** Si `ogr_coreblock.testing` o el buscador de OGR-GUI tardan, la spec
  se queda sin cerrar con todo lo demás hecho; lo provisional vale solo con `--dev-core`. El
  buscador llega por tres pasos (OGR-GUI publica, OGR-CoreBlock sube su `[gui]` y etiqueta, este
  programa sube la suya).
- **Dos copias del mismo diseño (OGR SupraBlock y OGR InfraBlock).** Proyecto, fichero, historial,
  huellas, anfitrión del cálculo, instancia única y controlador de ventanas son casi iguales en los
  dos programas (≈ 2000 líneas). Decisión de la propietaria del 2026-12-07: escribirlos aquí. Si al
  llegar las specs 002–005 de los dos programas siguen iguales, se propondrá una spec de
  OGR-CoreBlock que los aloje (principio 4 de Block, «lo común, una vez»).
- **El registro de la corrida en serie** del runner común se anota en el git de la carpeta de tests:
  se comprueba en la primera tarea que va al `.git` de este repositorio.
- **Instancia única en macOS y Linux** (socket huérfano): `QLocalServer.removeServer` antes de
  escuchar; solo se prueba en la CI.
- **Rehacer la ventana al cambiar de idioma** puede dejar referencias Qt colgadas: `deleteLater` y la
  limpieza de ventanas del runner.
- **Secciones que aún no existen** (sección, eje, juntas): hasta la 002–004 el proyecto por defecto
  solo tiene ajustes. B1 se cumple del todo cuando llega la última sección del proyecto por defecto.
