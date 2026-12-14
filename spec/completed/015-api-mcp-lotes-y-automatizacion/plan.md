# Plan 015 — API, servidor MCP, cálculo por lotes y automatización

Sin código. Cada apartado dice qué RF cubre. Spec aprobada el 2026-12-12 tras la reevaluación (la propietaria pidió
seguir hasta completarla); dependencias duras comprobadas ese día (spec, «Dependencias»: I-001, I-005 e I-014 hechas;
nada de OGR-CoreBlock más allá de la `v0.1.4` fijada).

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **Catálogo de operaciones** (`api/catalog.py`): clase (`read`, `edit`, `compute`, `file`, `project`), ejemplo de cada operación, descripción de los parámetros comunes y los parámetros que son rutas (para el directorio de trabajo del MCP). Un test recorre todos los ejemplos. | Escribir los ejemplos en los docstrings: no se podrían ejecutar ni comprobar. | RF-1, RF-5, RF-6, RNF |
| **`call` sin excepciones sin tratar**: liga los argumentos con la firma (`api.argument`) y envuelve lo inesperado en `api.internal`; `error_info` da `{code, message, field, value, reason}`. | Dejarlo a cada operación: 102 sitios, y uno olvidado sería una excepción sin tratar. | RF-3 |
| **Idioma aparte** (`api/language.py`): reescribe mensajes (dicts con código, mensaje y campos) con un traductor dado, términos incluidos; `i18n.words(language)` lo da (la capa `api` no importa `i18n`). | Un parámetro `language` en cada operación: 102 firmas cambiadas y la ventana, que traduce con `tr`, no lo necesita. | RF-7 |
| **Fachada de Python** (`client.py`, `Api`, capa nueva `client`): métodos por nombre sobre su espacio de trabajo, resultado traducido, error como `ApiError` en el idioma. | Que el programador use `call(ws, "op", ...)`: funciona, pero no se descubre ni se autocompleta. | RF-1, RF-7, H3 |
| **Herramientas MCP generadas** (`mcp_server/server.py`): por cada operación, una función con la firma de la operación sin el espacio de trabajo ni los parámetros no serializables, `project_id` opcional, tipos reales (por `typing.get_type_hints`) y `Annotated[..., Field(description)]`; `MCPServer.add_tool`. | A mano, como OGR Data: 102 herramientas que se separan de la API. | RF-6, RF-8 |
| **Trabajos** (`api/jobs.py`): hilo por trabajo, estado, avance, resultado o error, cancelación por bandera; espera corta (2 s) antes de responder. Un cerrojo ordena las llamadas sobre los proyectos propios. | `asyncio` del SDK: el cálculo es síncrono y el SDK no debe bloquearse. | RF-11 |
| **Canal con la ventana** (`api/bridge.py`): `multiprocessing.connection` (tubería con nombre / socket Unix, clave HMAC), mensajes `{op, kwargs}` → `{ok, result}` o `{ok: false, error}`; fichero de descubrimiento JSON en la carpeta de ajustes (la de `OGR_SETTINGS_DIR` en los tests) con dirección, clave, pid y versión. `Router`: a la ventana si responde, si no al espacio propio. | TCP local con testigo (OGR Slip2D): abre un puerto. Ampliar el `QLocalServer` de la instancia única: el servidor MCP no puede importar Qt. | RF-9, RF-10 |
| **Lado de la ventana** (`gui/agent_bridge.py`): el `Listener` en un hilo; cada petición a una cola y una señal al hilo de la ventana, que las atiende de una en una con `call` y luego abre, cierra o refresca la ventana del proyecto; `cancel` se atiende al momento (para el cálculo en curso); `view_image` dibuja la vista con la exportación de la 011. Lo arranca `__main__`, no el controlador (los tests no abren canales sin pedirlo). | Atender en el hilo del canal: tocaría el documento de la ventana desde otro hilo. | RF-9, RF-12 |
| **Lotes** (`api/ops/batch.py`): espacio de trabajo propio, `project_open` → `compute(everything)` → `workbook_export`; resumen con `xlsx.workbook` o CSV; `cancelled` y `progress` por fichero. | Calcular sobre los proyectos abiertos: cambiaría su estado y su historial. | RF-13 a RF-16 |
| **Datos variables** (`core/automation/variables.py`): `Variable(key, text, quantity, value, used, reason)`; `variables(project)` recorre el modelo escrito con una tabla de rutas por parte; `apply(project, {key: valor interno})` escribe la parte, pone el valor y la vuelve a leer con su lector (`FieldError` con la ruta). | Llamar a las operaciones `*_set` por dato: una por grupo, con argumentos distintos; la ruta es una sola regla. | RF-17, RF-20 |
| **Lector .xlsx** (`core/report/xlsx_read.py`): `zipfile` + `xml.etree`, primera hoja (o la de nombre dado), cadenas compartidas y en línea, números, fórmulas por su valor guardado, booleanos. | `openpyxl`: una dependencia para leer celdas. | RF-19, RF-20 |
| **Automatización** (`api/ops/automation.py`): `automation_variables`, `automation_template`, `automation_run` (lee, valida por celda, calcula cada fila en un espacio propio, escribe resultados, registro y casos). | Una plantilla fija como la referencia: la spec pide elegir los datos. | RF-17 a RF-23 |
| **Ventana** (`gui/automation_window.py`, mixin; `gui/batch_dialog.py`, `gui/automation_dialog.py`): diálogos no modales; el cálculo con `run_task` (avance y Cancelar); las rutas por `questions`. | Diálogos modales: un test no puede contestarlos (AGENTS.md). | RF-13, RF-17 a RF-21, UX |
| **Orden de consola** `ogr-infrablock-mcp` en `pyproject.toml` (`ogr_infrablock.mcp_server.cli:main`). | Solo `python -m`: un cliente MCP pide una orden. | RF-8 |

## Capas y archivos

Respetando `core → api → {gui, mcp_server}` (el núcleo no importa Qt):

- `ogr_infrablock/core/automation/__init__.py`, `variables.py` — nuevos.
- `ogr_infrablock/core/report/xlsx_read.py` — nuevo.
- `ogr_infrablock/core/messages.py` — `api.argument`, `api.internal`, `batch.*`, `automation.*`, `bridge.*`.
- `ogr_infrablock/api/catalog.py`, `language.py`, `bridge.py`, `jobs.py` — nuevos.
- `ogr_infrablock/client.py` — nuevo (`Api`); `i18n/__init__.py` (`words`).
- `ogr_infrablock/api/ops/__init__.py` (`call`, nuevas operaciones), `project.py` (`project_list`), `batch.py`,
  `automation.py` — nuevos; docstrings en los `*_get`, `undo`, `redo`.
- `ogr_infrablock/mcp_server/__init__.py`, `__main__.py`, `cli.py`, `server.py`, `guide.py` — nuevos.
- `ogr_infrablock/gui/agent_bridge.py`, `automation_window.py`, `batch_dialog.py`, `automation_dialog.py` — nuevos;
  `main_window.py` (mixin), `actions.py`, `inventory.py`, `questions.py` (rutas de hoja y carpeta), `__main__.py`
  (canal).
- `ogr_infrablock/i18n/es_automation.py` — nuevo (y registro).
- `pyproject.toml` — `ogr-infrablock-mcp`.

## Modelo de datos

Ninguna parte nueva del proyecto: el formato sigue en 14.

- **Mensaje del canal**: petición `{"op": str, "kwargs": {...}}` o `{"cancel": project_id | null}` o `{"hello": 1}`;
  respuesta `{"ok": true, "result": ...}` / `{"ok": false, "error": {code, message, fields, path}}`. Bytes (un PNG)
  como `{"__bytes__": base64}`.
- **Descubrimiento**: `<ajustes>/ogr-infrablock-bridge.json` = `{"address", "authkey" (hex), "pid", "version"}`.
- **Variable**: `key` (ruta), `group`, `text` (inglés), `quantity` (o None), `value` (interno), `used`, `reason`.
- **Plantilla**: fila 1 cabeceras con unidad; fila 2 `key` y las claves; fila 3 «Project» y los valores; casos desde
  la 4.
- **Resultado de `automation_run`**: `{cases, computed, errors: [{cell, row, column, code, message}], warnings,
  skipped_rows, output, log, projects}`.
- **Resultado de `batch_run`**: `{projects: [{path, state, min_fs, min_fs_wedge, max_pressure, max_pressure_wedge,
  probability_of_failure, warnings, workbook, reason}], summary}`.

## Validación numérica

- **Externa** (regla 1): Tutorial 17 por la automatización: hoja de diez filas, distancia del freático 0 a 90 m, pozo
  de 10 m; las filas de 0 y 10 m dan el FS, las fuerzas resistente y motriz, la presión necesaria y las fuerzas de agua
  publicadas (`SHAFT_TUTORIAL`, tres decimales, como el test de la 007).
- **Igualdad** (RNF): Tutorial 01 por la API, la ventana, el MCP y el lote (libro), mismos números; hoja del eje 0° a
  90° igual al cálculo a mano de cada eje; lote de tres proyectos igual a calcular cada uno.

## Estrategia de tests

- `test_api_catalog.py`: cada operación con clase, ejemplo y docstring; los ejemplos en orden (RF-5: un paso por
  `edit`; `read` sin cambios); errores (`api.argument`, `api.internal`, `error_info` con campo y valor); idioma.
- `test_api_client.py`: la fachada (H3) y el español.
- `test_automation_variables.py`, `test_xlsx_read.py`, `test_api_automation.py` (plantilla, lectura, errores por
  celda, filas vacías, datos sin uso, a la derecha / otra hoja, casos guardados, ternas, probabilístico, Tutorial 17,
  eje 0–90°), `test_automation_timing.py`.
- `test_api_batch.py` (lote de tres, carpeta, fichero roto y de formato posterior, cancelación, resumen .xlsx y CSV).
- `test_mcp_server.py` (cliente en memoria del SDK: herramientas = operaciones, parámetros descritos, unidades,
  errores, trabajos, igualdad, `server_info`, `--version` de la orden), `test_api_jobs.py`, `test_bridge.py` (canal con
  una ventana falsa y con la ventana real: el cambio entra en su historial, dos clientes en orden, `view_image`).
- `test_automation_window.py` (menús, diálogos, lo gris y su motivo, plantilla y cálculo desde la ventana, lote
  desde la ventana, en español).
- `test_layers.py`: las capas nuevas (`client`).

## Riesgos

- El SDK `mcp` cambia de interfaz entre versiones menores: se fija `<3` y los tests usan su cliente en memoria.
- El canal en Windows: una tubería con nombre que queda de una ventana que acabó mal; el descubrimiento guarda el pid
  y una conexión que falla se descarta y se usa el espacio propio.
- Un cálculo largo por el MCP con la ventana abierta bloquea la ventana con su diálogo de avance (como un cálculo
  suyo): es lo que el usuario ve, y tiene Cancelar.

## Cambio del 2026-12-14: la automatización de OGR-CoreBlock (C-017)

Sin código. Spec, «Decisiones del cambio» (41 a 52). Dependencia dura C-017 comprobada el 2026-12-14: «Hecho» en el
roadmap de OGR-CoreBlock, versión 0.1.7, y la `v0.1.7` fijada en `pyproject.toml`.

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **Primero el contrato**: antes de tocar el servidor, `contract(server)` del núcleo sobre nuestro servidor de hoy, guardado en `tests/data/mcp_contract.json`; al final, un test que construye el servidor nuevo y lo compara con lo guardado, con las únicas diferencias permitidas escritas en el test. | Comparar a ojo o fiarse de la comprobación en seco del núcleo: no queda en la suite. | RF-8, RF-25, RNF |
| **Mensajes**: `core/messages.py` deja la maquinaria e importa la del núcleo; conserva `MESSAGES` (diccionario), `TYPE_NAMES` y los envoltorios `say`, `said_of`, `ProjectError`, `FieldError`; `CATALOGUE = Messages(MESSAGES)`. `api/report/content.py` deja de formar un `Said` a mano. | `MESSAGES = Messages(...)`: obliga a cambiar los lectores del diccionario. | RF-3, RF-7 |
| **El programa**: `api/program.py` (`PROGRAM`); `api/catalog.py` añade las tablas de rutas, de campos abiertos y de proyectos abiertos o cerrados, y `CATALOG`; `api.ops.call` llama a `automation.calls.call(PROGRAM, …)` importando `PROGRAM` dentro de la función (si no, `api.ops` y `api.program` se importarían en círculo). | Poner `PROGRAM` en `api/ops/__init__.py`: mezcla la tabla con la descripción del programa. | RF-1 a RF-3, RF-24 |
| **Servidor MCP**: `mcp_server/server.py` queda en `build_server(...)`, que llama al del núcleo y registra `language_set` y `view_image`; `mcp_server/guide.py` da `DESCRIPTION`; `mcp_server/cli.py`, una llamada a `cli.main`. | Registrar las dos herramientas propias fuera de `build_server`: los tests y la orden tendrían que acordarse de hacerlo. | RF-7 a RF-12, RF-24, RF-25 |
| **Ventana**: `gui/agent_bridge.py` queda en el adaptador `_Host`, `view_image` y `agent_bridge(app)`, que arma el `AgentBridge` del núcleo; `__main__` lo usa. | Que `InfraBlockApp` cumpla la interfaz del anfitrión: le añadiría cinco métodos que solo usa el canal. | RF-9, RF-12, RF-26, RF-27 |
| **Se borran** `api/language.py`, `api/jobs.py`, `api/bridge.py`, `tests/test_api_jobs.py`; de `test_bridge.py`, los dos tests sin ventana. `test_messages.py` se queda (spec 007, RF-22, por `gui.said`). | Conservarlos «por si acaso»: probarían el núcleo dos veces y frenarían la suite. | — |
| **Anuncio**: `server_info` (texto del núcleo), la guía del servidor y los dos README dicen que los ficheros solo se escriben dentro de la carpeta de trabajo. | Un `CHANGELOG.md` nuevo: el programa no tiene publicaciones (0.0.0). | RF-24 |

Capas: `core/messages.py` importa `ogr_coreblock.automation.messages` (sin Qt ni `mcp`: lo permite la capa `core`);
`api/program.py`, `ogr_coreblock.automation`; `mcp_server/`, `ogr_coreblock.automation.mcp`; `gui/agent_bridge.py`,
`ogr_coreblock.ui.agent_bridge`. El test de capas sigue igual: lo que prohíbe es Qt, VTK, `mcp`, `i18n` o `gui` en
`core` y `api`, y la automatización del núcleo sin Qt no los trae (C-017, RF-2).

Tests: el contrato; `check_messages` y `program_problems`; RF-24 por el cliente MCP en memoria (escribir fuera,
leer fuera, guardar sin ruta fuera, `..`); RF-26 y RF-27 con la ventana del programa (`_gui.program()`), un
`task_worker` puesto a mano como cálculo del usuario, la petición del agente desde un hilo. Los de antes que prueban
nuestras operaciones y nuestra ventana se adaptan a las importaciones nuevas sin cambiar lo que comprueban.

Riesgos:

- Un `FieldError` que llega por el canal es el del núcleo, no el nuestro: quien capture el nuestro en ese camino no
  lo ve. Hoy solo lo captura el servidor MCP, que usa el del núcleo; nuestras clases derivan de las del núcleo.
- `tests/test_mcp_server.py` se colgó una vez 9 horas y falla de vez en cuando con nuestro canal (aviso de la
  `v0.1.7`: las direcciones se repetían entre canales del mismo proceso). Con el canal del núcleo debe desaparecer: la
  validación lo repite varias veces en un mismo proceso.
