# Tareas 015 — API, servidor MCP, cálculo por lotes y automatización

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca `[x]` al terminarla con la suite en
verde. Una tarea cada vez (la propietaria pidió el 2026-12-12 seguir hasta completar la spec).

- [x] **T1** `call` sin excepciones sin tratar (`api.argument`, `api.internal`), `error_info`, `project_list`,
  docstrings de los `*_get`, `undo`, `redo` — RF-1, RF-3
  - Hecho cuando: `test_api_catalog.py` (errores) en verde.
- [x] **T2** Catálogo de operaciones: clase y ejemplo de cada una; el recorrido de los ejemplos — RF-1, RF-2, RF-5, RNF
  - Hecho cuando: `test_api_catalog.py` (ejemplos, un paso por `edit`, `read` sin cambios) en verde.
- [x] **T3** Idioma (`api/language.py`, `i18n.words`) y fachada `Api` (`client.py`, capa `client`) — RF-7, H3
  - Hecho cuando: `test_api_client.py` en verde.
- [x] **T4** Lector .xlsx propio y lectura de CSV — RF-19, RF-20
  - Hecho cuando: `test_xlsx_read.py` en verde.
- [x] **T5** Datos variables: catálogo del proyecto, valores en las unidades del proyecto, `apply` con validación — RF-17
  - Hecho cuando: `test_automation_variables.py` en verde.
- [x] **T6** `automation_variables`, `automation_template` (.xlsx y CSV) — RF-17, RF-18
  - Hecho cuando: `test_api_automation.py` (plantilla) en verde.
- [x] **T7** `automation_run`: lectura, errores por celda, filas vacías, datos sin uso, resultados a la derecha o en
  otra hoja, registro — RF-19, RF-20
  - Hecho cuando: `test_api_automation.py` (cálculo y registro; eje 0–90°) en verde.
- [x] **T8** Casos guardados, probabilístico por fila, todas las ternas; Tutorial 17 — RF-21, RF-22, RF-23, RNF
  - Hecho cuando: `test_api_automation.py` (esos casos y el Tutorial 17) y `test_automation_timing.py` en verde.
- [x] **T9** `batch_run`: cola de ficheros y carpetas, libro por proyecto, resumen .xlsx y CSV, errores, cancelación —
  RF-13 a RF-16
  - Hecho cuando: `test_api_batch.py` en verde.
- [x] **T10** Trabajos (`api/jobs.py`) — RF-11
  - Hecho cuando: `test_api_jobs.py` en verde.
- [x] **T11** Canal con la ventana, lado del cliente y del servidor sin Qt (`api/bridge.py`): descubrimiento, clave,
  `Router` — RF-9, RF-10
  - Hecho cuando: `test_bridge.py` (con un servidor de prueba) en verde.
- [x] **T12** Servidor MCP: herramientas generadas, guía, `server_info`, `language_set`, trabajos, `view_image`, orden
  de consola — RF-6, RF-8, RF-10, RF-11, RF-12
  - Hecho cuando: `test_mcp_server.py` en verde.
- [x] **T13** Lado de la ventana del canal (`gui/agent_bridge.py`) y arranque en `__main__` — RF-9, RF-12, RF-5
  - Hecho cuando: `test_bridge.py` (con la ventana real: historial, dos clientes, imagen, cierre) en verde.
- [x] **T14** Ventana: «Batch Compute...» (diálogo, cola, avance, registro) — RF-13 a RF-16, UX
  - Hecho cuando: `test_automation_window.py` (lotes) en verde.
- [x] **T15** Ventana: «Automate from Spreadsheet...» (datos, plantilla, cálculo, opciones, registro) — RF-17 a RF-23, UX
  - Hecho cuando: `test_automation_window.py` (automatización) en verde.
- [x] **T16** Igualdad API / ventana / MCP / lotes (Tutorial 01); capas; i18n — RF-4, RNF
  - Hecho cuando: `test_api_equality.py`, `test_layers.py`, `test_i18n.py` en verde.
- [x] **T17** Capturas offscreen (EN claro, ES oscuro) de los dos diálogos y revisión UX; roadmap
  - Hecho cuando: las capturas se leen enteras a 1366×768 y lo corregido está hecho.

Cambio del 2026-12-14 (spec, decisiones 41 a 52; plan, «Cambio del 2026-12-14»), con la `v0.1.7` fijada:

- [x] **T18** Guardar el contrato de las herramientas de hoy (`tests/data/mcp_contract.json`) — RNF (contrato)
  - Hecho cuando: el JSON está escrito con el servidor de antes del cambio (106 herramientas y la guía).
- [x] **T19** Mensajes sobre el núcleo (`core/messages.py`), `mcp.outside_workdir` con su español, el informe sin
  `Said` a mano — RF-3, RF-7, RF-24
  - Hecho cuando: `test_automation_adoption.py::test_decision43…` (`check_messages`) en verde y la suite entera pasa.
- [x] **T20** El programa (`api/program.py`), el catálogo con rutas, campos abiertos y proyectos (`CATALOG`), `call`
  del núcleo; `client.py` con `translate` y `error_info` del núcleo — RF-1 a RF-3, RF-7, RF-24
  - Hecho cuando: `test_automation_adoption.py::test_decision44_46…` (`program_problems` y el reparto de rutas) en
    verde y la suite entera pasa.
- [x] **T21** Servidor MCP y orden sobre el núcleo; fuera `api/jobs.py` — RF-7 a RF-12, RF-24, RF-25
  - Hecho cuando: `test_mcp_server.py` adaptado y `test_automation_adoption.py::test_rf24…` en verde.
- [x] **T22** El contrato comparado — RF-25, RNF
  - Hecho cuando: `test_automation_adoption.py::test_decision47…` en verde: solo difieren `openWorldHint` y el texto
    de las cuatro herramientas del servidor.
- [x] **T23** Lado de la ventana sobre el núcleo (`gui/agent_bridge.py`, `__main__`); fuera `api/bridge.py` —
  RF-9, RF-12, RF-26, RF-27
  - Hecho cuando: `test_bridge.py` adaptado y `test_automation_adoption.py::test_rf26_rf27…` en verde.
- [x] **T24** Borrar `api/language.py` y los tests de la maquinaria; capas — RNF
  - Hecho cuando: ningún módulo importa las copias borradas y `test_layers.py` está en verde.
- [x] **T25** Anuncio: guía del servidor, README en los dos idiomas, `AGENTS.md` (estructura) — RF-24
  - Hecho cuando: los textos dicen que los ficheros solo se escriben dentro de la carpeta de trabajo y la suite pasa.
- [x] **T26** `test_mcp_server.py` y `test_bridge.py` repetidos en un mismo proceso — RNF (riesgo del plan)
  - Hecho cuando: 20 vueltas seguidas sin fallo ni cuelgue.
- [x] **T27** Validación del cambio, roadmap y respuesta en el aviso de OGR-CoreBlock — todos
  - Hecho cuando: la suite entera pasa, «Validación» dice el cambio y la demostración manual (R14) queda apuntada.

### Cambio del 2026-12-20 (Revisión 01, R01-29; decisiones 53 a 58)

- [x] **T28** Las marcas de uso y lo que hay que activar (`core/automation/variables.py`, `automation.use.*`) —
  RF-17, RF-20 (decisiones 53, 55, 56)
  - Hecho cuando: `test_automation_variables.py` en verde: cada motivo con su acción en los dos idiomas; el
    coeficiente sísmico local, el peso del agua sin agua y los datos que el modo no usa, bien (en rojo antes).
- [x] **T29** La ejecución: un valor no aplicado rechaza su fila (`api/ops/automation.py`) — RF-19, RF-20 (decisiones
  53, 54)
  - Hecho cuando: el tutorial de automatización con «Sin agua» da tres filas rechazadas y «Errors found: 3»; con agua
    constante, sin errores y los FS y presiones publicados; un valor igual al del proyecto pasa en silencio.
- [x] **T30** `automation_variables(all_combinations=)` con `action`, los textos de las herramientas, la guía del MCP y
  el contrato — RF-17, RF-25 (decisiones 56, 58)
  - Hecho cuando: el contrato admite solo los dos textos y el argumento nuevos.
- [x] **T31** El diálogo: leyenda, ayuda, aviso de la plantilla, cursiva de todas las ternas — RF-17, UX (decisión 57)
  - Hecho cuando: `test_automation_window.py` en verde en inglés y en español.
- [x] **T32** Spec, roadmap y la evidencia de la revisión — todos
  - Hecho cuando: el test de la regla 9 en verde.
- [x] **T33** Validación del cambio — RF-17 a RF-25
  - Hecho cuando: suite entera `Failed: 0` (o solo tiempos explicados) y la tabla de abajo escrita.
- [x] **T34** Los nombres del lote y de la automatización por el traductor (`api/ops/batch.py`, `automation.py`,
  `gui/batch_dialog.py`) — RF-13, RF-19 (decisión 59; Revisión 01, R01-28)
  - Hecho cuando: `test_api_batch.py::test_decision59_…` y `test_api_automation.py::test_decision59_…` en verde y el
    contrato del servidor MCP igual (`test_automation_adoption.py`, `test_mcp_server.py`).

## Validación (2026-12-12)

Dependencias duras comprobadas: I-001, I-005 e I-014 en `spec/completed/` y «Hecho» en el roadmap; nada de
OGR-CoreBlock más allá de la `v0.1.4` fijada (spec, «Dependencias»).

Suite entera: **Passed: 1058  Failed: 0** tras T16, con el equipo en reposo. En las corridas
siguientes, con el equipo cargado por otras sesiones (otras suites de la suite OpenGeoRock en marcha a la vez, CPU
compartida), fallaron solo tests de tiempos: el escalado de la 010 (`test_scaling_timing.py`, ya señalado en la
decisión 38 de la 014: falla igual sin esta spec, que no toca el cálculo de cuñas), el arranque y el redibujo 3D;
solos, el arranque y el 3D pasan. Última corrida, con todo lo de T17 (la CPU al 99 % por otras sesiones: el runner bajó a 1 proceso, 15 min 21 s): **Passed: 1054  Failed: 4**, los cuatro de tiempos (los dos del escalado de la 010, el redibujo 3D y las cuñas de 40 vértices); ningún otro test falla. Al cerrar la spec, con la máquina libre (15 procesos, 1 min 44 s): **Passed: 1058  Failed: 0**, los 20 de tiempos incluidos.

| RF | Tests | Resultado |
|---|---|---|
| RF-1 | `test_api_catalog.py::test_rf1_every_operation_says_what_it_does`, `…::test_rf1_the_open_projects_are_listed`, `…::test_decision6_every_operation_has_its_kind_and_an_example…` (102 operaciones con clase, ejemplo y docstring; el recorrido de todos los ejemplos funciona), `test_api_client.py::test_h3…` | ✓ |
| RF-2 | el recorrido del catálogo (cálculo, combinaciones, barrido, probabilístico, informe, exportaciones, lotes, automatización), `test_api_batch.py`, `test_api_automation.py` | ✓ |
| RF-3 | `test_api_catalog.py::test_rf3_an_argument…`, `…::test_rf3_a_value_refused_gives_its_field_its_value_and_why`, `…::test_rf3_an_unexpected_failure…`, `test_mcp_server.py::test_rf8_rf10_rf3…` (`[código] mensaje; field: …`), `test_bridge.py` (el error vuelve con su campo) | ✓ |
| RF-4 | `test_api_equality.py` (Tutorial 01: las cuñas por la API, la ventana, el MCP y el libro del lote, iguales) | ✓ |
| RF-5 | `test_api_catalog.py::test_decision6…` (cada `edit` del recorrido, un paso; cada `read`, nada), `test_bridge.py::test_rf9_rf5_rf12…` (el cambio del MCP en el historial de la ventana; Ctrl+Z lo deshace) | ✓ |
| RF-6 | `test_mcp_server.py::test_rf8_every_operation…` (la línea de unidades en cada herramienta), la guía | ✓ |
| RF-7 | `test_api_client.py::test_rf7_rf3…` (errores y mensajes de un resultado en español; el inglés no cambia), `test_mcp_server.py::test_rf8_rf10_rf3…` (`language_set`) | ✓ |
| RF-8 | `test_mcp_server.py::test_rf8_every_operation_has_its_tool…` (herramientas = operaciones + 6 propias; cada parámetro descrito; anotaciones), `…::test_decision12_the_command…` | ✓ |
| RF-9 | `test_bridge.py` (canal con clave, descubrimiento, fichero viejo, dos clientes en orden, la ventana real), `test_mcp_server.py::test_rf9_rf12…` | ✓ |
| RF-10 | `test_mcp_server.py::test_rf8_rf10_rf3…` y `…::test_rf9_rf12…` (`server_info`: servidor o ventana, carpeta, idioma, proyectos) | ✓ |
| RF-11 | `test_api_jobs.py`, `test_mcp_server.py::test_rf11…` (trabajo con estado y resultado; un probabilístico de 100 000 muestras cancelado para y deja los resultados como estaban) | ✓ |
| RF-12 | `test_bridge.py::test_rf9_rf5_rf12…` (PNG de la estereográfica dibujado por la ventana, que vuelve a su vista; una vista que no se puede mostrar dice por qué), `test_mcp_server.py::test_rf9_rf12…` (la imagen como contenido MCP), `…::test_rf8_rf10_rf3…` (sin ventana, dice que la dibuja la ventana) | ✓ |
| RF-13 | `test_api_batch.py::test_rf13_rf14_rf15_rnf…`, `…::test_rf13_a_cancelled_batch…`, `test_automation_window.py::test_rf13_to_rf16…` | ✓ |
| RF-14 | `test_api_batch.py::test_rf13_rf14_rf15_rnf…` (libro en `<nombre>/<nombre>.xlsx`; los ficheros, byte a byte, sin cambios) | ✓ |
| RF-15 | el mismo (FS mínimo y presión máxima con su cuña, iguales a calcular cada proyecto; unidad de cada proyecto), CSV en español en `…::test_rf16…` | ✓ |
| RF-16 | `test_api_batch.py::test_rf16…` (JSON roto y formato 999: «No se abrió» con el motivo de la 001; el lote sigue) | ✓ |
| RF-17 | `test_automation_variables.py`, `test_api_automation.py::test_rf17…`, `test_automation_window.py::test_rf17…` (en cursiva y con su motivo lo que no se usa) | ✓ |
| RF-18 | `test_api_automation.py::test_rf18…` (cabecera con unidad del proyecto, fila de claves, caso «Project»; .xlsx y CSV; en español) | ✓ |
| RF-19 | `test_api_automation.py::test_rf19_rnf…` (eje de 0° a 90°: cada fila igual al cálculo a mano), `…::test_rf19_the_results_in_another_sheet…`, `test_automation_window.py::test_rf17_to_rf19…` | ✓ |
| RF-20 | `test_api_automation.py::test_rf20…` (vacía, no numérica, fuera de rango por celda; fila vacía saltada; columna sin dato; dato sin uso; registro en inglés y en español) | ✓ |
| RF-21 | `test_api_automation.py::test_rf21…` (cada caso abre con su valor y su resultado al día) | ✓ |
| RF-22 | `test_api_automation.py::test_rf22…` (probabilidad de rotura por tramo y frente igual a un probabilístico a mano con el mismo valor) | ✓ |
| RF-23 | `test_api_automation.py::test_rf23…` (5 juntas: 10 ternas por caso; la fila 1-4-5 igual al cálculo a mano; con 3 juntas no hace nada y la ventana la pone gris con su motivo) | ✓ |

RNF:
- Validación externa (regla 1; decisión 3): el Tutorial 17 rehecho con una hoja (distancia del freático de 0 a 90 m,
  pozo de 10 m): las filas de 0 y 10 m dan el FS, las fuerzas resistente y motriz, la presión necesaria y las tres
  fuerzas de agua de las cuatro cuñas publicados, a media unidad del tercer decimal
  (`test_api_automation.py::test_criterion…`); cada fila, lo que da el proyecto con esa distancia.
- Igualdad: API, ventana, MCP y lote iguales (RF-4); hoja del eje 0°–90° y lote de tres proyectos iguales al cálculo a
  mano.
- Rendimiento: 100 filas deterministas del Tutorial 01 en ~4,5 s con el equipo en reposo (`test_automation_timing.py`,
  < 30 s; 18,7 s con el equipo cargado).
- Capas: `test_layers.py` con la capa `client` nueva; la API no importa Qt, `mcp` ni `i18n`; el servidor MCP no importa
  la ventana.
- Documentación: cada operación con su docstring, su clase y su ejemplo ejecutado (`api/catalog.py`); la guía corta y
  la entera del servidor; `README.md` y `README.es.md`.

UX (capturas offscreen de los dos diálogos, inglés claro y español oscuro, vacíos y tras calcular): todo se lee; las
acciones están en «File»/«Archivo» y «Analysis»/«Análisis» y en el buscador de órdenes; lo gris dice por qué (cola
vacía, sin datos elegidos, sin hoja, hoja que no está, sin resultados de cuña, «otra hoja» con un CSV, «todas las
ternas» con tres juntas, «Automatizar» sin sección); cada dato con su unidad (columna «Unidad», cabeceras de la
plantilla y de los resultados); el cálculo con el diálogo de avance de la ventana y Cancelar que para (escribe lo
hecho). Corregido al mirarlas: el diálogo de automatización pasaba de 768 px de alto (ahora la lista de resultados y
las opciones van a la derecha, el registro a 130 px; un test comprueba que los dos caben en 1366×728 en los dos
idiomas); los nombres de los datos salían cortados (el divisor empieza en 560/440); «1 errors found» pasa a «Errors
found: 1»; el texto de ayuda del resumen del lote no cabía (ahora es su ayuda emergente).

Hallado al implementar (regla 6): nada del programa de referencia que corregir. Dos decisiones de la reevaluación se
ajustaron al implementar y quedan escritas en la spec: los resultados de la automatización con todas sus cifras
(decisión 28) y la capa `client` para el idioma, porque la capa `api` no importa los diccionarios (decisiones 8, 9,
40).

## Validación del cambio del 2026-12-14

Con la `v0.1.7` fijada (`bac9e8c`) y el `.venv` instalado desde la etiqueta, sin `--dev-core`.

| RF / decisión | Test | Resultado |
|---|---|---|
| RF-24 | `test_automation_adoption.py::test_rf24…` por el cliente MCP en memoria: escribir fuera, con `..`, un lote de una carpeta de fuera y una exportación fuera se rechazan con `mcp.outside_workdir`; un proyecto de fuera se abre; guardarlo sin ruta se rechaza; fuera solo queda el fichero que puso el test | ✓ |
| RF-25, decisión 47 | `test_automation_adoption.py::test_decision47…`: las 108 herramientas y la guía, comparadas con el contrato guardado antes del cambio (T18): esquemas iguales, anotaciones iguales más `openWorldHint` falso, textos iguales salvo `server_info`, `job_get`, `job_cancel` y `job_list` | ✓ |
| RF-26, RF-27 | `test_automation_adoption.py::test_rf26_rf27…` con la ventana del programa y un cálculo del usuario simulado (su `task_worker`): la petición del agente espera sin tocar el modelo; su cancelar no para el cálculo del usuario y la petición responde `compute.cancelled`; al acabar el cálculo del usuario, la siguiente se ejecuta. Con nuestra copia de antes fallaba (el cancelar paraba el cálculo del usuario) | ✓ |
| RF-10 | `test_mcp_server.py` (`workdir` resuelta en `server_info` y en la ruta guardada) | ✓ |
| Decisión 43 | `test_automation_adoption.py::test_decision43…` (`check_messages` vacío, una sola fuente de plantillas, nuestros errores son los del núcleo) | ✓ |
| Decisiones 44, 46 | `test_automation_adoption.py::test_decision44_46…` (`program_problems` vacío; cada parámetro de ruta, leído o escrito, nunca los dos) | ✓ |
| RF-1 a RF-12 de antes | `test_api_catalog.py`, `test_api_client.py`, `test_api_equality.py`, `test_mcp_server.py`, `test_bridge.py`, adaptados a las importaciones nuevas sin cambiar lo que comprueban | ✓ |

- Riesgo del plan (T26): `test_mcp_server.py`, `test_bridge.py` y el de RF-26/RF-27, 20 vueltas seguidas en un mismo
  proceso: 140 pasados, ningún fallo ni cuelgue (con nuestro canal, OGR-CoreBlock vio fallar el de la ventana de 2 a 3
  veces de cada 4).
- Suite entera (en paralelo, con los de tiempos): **Passed: 1059  Failed: 4**. Los cuatro son de tiempos y no vienen
  del cambio, que no toca el cálculo: el tutorial escalado por una traza (1220 ms de 600), la cuña homotética (15 ms
  de 10), la vista 3D tras un cambio (510–550 ms de 400) y las cuñas de 40 vértices. Sueltos, en `bac9e8c` (el pin,
  sin el cambio) en un árbol aparte, fallan igual dos veces seguidas (1254 y 1343 ms; 15,4 y 11,7 ms; 554–620 ms;
  126–131 ms): la carga de la máquina, como en el aviso de la `v0.1.6`. Sin los de tiempos: 1043 pasados, 0 fallos.
- Capas: `test_layers.py` en verde; `core/messages.py` importa `ogr_coreblock.automation.messages` (sin Qt ni `mcp`).
- Borrados: `api/language.py`, `api/jobs.py`, `api/bridge.py`, `tests/test_api_jobs.py` y los dos tests de
  `test_bridge.py` sin ventana (los prueba el núcleo); `test_messages.py` se queda (spec 007, RF-22).
- **Demostración manual** del diálogo de progreso pedido por un agente, con su Cancelar (C-017, R14; decisión 51):
  la hizo la propietaria con la ventana abierta y la dio por buena el 2026-12-14 («todo ok»).

**Veredicto: el cambio cumple RF-24 a RF-27 y conserva RF-1 a RF-23.** La propietaria dio el OK al cambio, a sus
decisiones y a los cuatro tests de tiempos (commit `2531611`), y a la demostración manual el 2026-12-14.

## Validación del cambio del 2026-12-20 (Revisión 01, R01-29)

Con la `v0.1.19` fijada, sin `--dev-core`. Suite entera en paralelo: **Passed 1171, Failed 3**, los tres de tiempos y
ajenos al cambio (no toca el cálculo): el tutorial escalado por una traza, la vista 3D tras un cambio y las cuñas de 40
vértices (104 ms de 100). Sueltos: el tercero pasa; los otros dos fallan igual con el código de antes del cambio en un
árbol aparte (`e66f090`) en ese mismo momento (2035 ms y 0,43–0,48 s): la carga de la máquina.

| RF / decisión | Test | Resultado |
|---|---|---|
| RF-19, RF-20, decisión 53 | `test_api_automation.py::test_r01_29_rf1…` (el tutorial de automatización con «Sin agua»: tres filas rechazadas con lo que hay que activar, «Errors found: 3», en los dos idiomas) y `::test_r01_29_validation…` (con agua constante, los FS y presiones que publica la referencia, y cada fila igual a calcularla a mano) | ✓ |
| RF-20, decisión 54 | `test_api_automation.py::test_r01_29_rf2…` (un valor no aplicado es siempre un error; el del proyecto pasa en silencio; columna sin clave, nota) y `::test_rf20…` | ✓ |
| RF-17, decisiones 53, 55, 56 | `test_automation_variables.py::test_decision53…`, `::test_decision55…` (tres), `::test_decision56…`; `test_api_automation.py::test_r01_29_decision56…` | ✓ |
| Decisión 57 (UX) | `test_automation_window.py::test_r01_29_rf3…`, `::test_r01_29_decision56…`; `test_steady_dialogs.py` | ✓ |
| RF-25, decisión 58 | `test_automation_adoption.py::test_decision47…` (solo los dos textos y el argumento nuevos), `test_api_automation.py::test_r01_29_decision58…` | ✓ |

Detalle, evidencia externa y guion de antes y después: `Referencias/Revision/2026-12-13_Revision_01/05_specs/Completadas/R01-29_tasks.md`
(fuera del repositorio).

