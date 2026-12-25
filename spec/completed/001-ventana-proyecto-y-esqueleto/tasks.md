# Tareas 001 — Ventana, proyecto y esqueleto

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca
`[x]` al terminarla con la suite en verde. Una tarea cada vez.

Hasta T32, sin la `v0.1.0` de OGR-CoreBlock, la suite se corrió con el núcleo del árbol
(`--dev-core`; decisión de la propietaria del 2026-12-07). En PowerShell:
`$env:QT_QPA_PLATFORM='offscreen'; $env:PYTHONPATH='..\..\CoreBlock\OGR-CoreBlock'; .venv\Scripts\python tests\_runner.py --dev-core`.
Desde T32 (2026-12-08) se corre con el núcleo fijado e instalado, sin `--dev-core`; desde T31, la
`v0.1.1` (con `ogr-gui` v0.2.1).

La propietaria pidió el 2026-12-07 seguir de la spec a la implementación en la misma sesión: las
tareas se hacen una tras otra, cada una con la suite en verde antes de la siguiente.

## Esqueleto y reglas

- [x] **T1** Entorno y runner provisional — RF-1
  - Hace: `.venv` con las versiones del de OGR SupraBlock; `pip install --no-deps -e .`; licencia SPDX
    y versión dinámica en `pyproject.toml`; `tests/_runner.py` envoltorio fino; `tests/test_package.py`
    (`__version__` igual a los metadatos); `tests/test_runner.py`.
  - Tests primero: sin `--dev-core` y sin `ogr_coreblock.testing`, código 1 y dice cómo seguir; con
    `--dev-core` corre y lo dice antes y después de los totales.
  - Hecho cuando: la suite con `--dev-core` da `Failed: 0` en serie y en paralelo, y el registro de la
    serie está en el `.git` de este repositorio.

- [x] **T2** Regla 9 y cabecera de licencia — RF-2, RF-3
  - Hace: `tests/_shared.py` (la regla 9 del árbol del núcleo, provisional) y `tests/test_rules.py`;
    la regla 4 de `AGENTS.md` con las dos líneas; la cabecera de dos líneas en todo `.py`.
  - Tests primero: un archivo temporal con un nombre prohibido (armado a partir de fragmentos) falla
    y dice su línea; uno con una sola línea de cabecera falla.
  - Hecho cuando: los tests están en verde sobre el repositorio y fallan con los archivos de prueba.

- [x] **T3** Paquetes y capas — RF-4
  - Hace: `core/`, `core/project/`, `api/`, `api/ops/`, `gui/`, `i18n/`, `mcp_server/` con su
    cabecera, y `tests/test_layers.py` (código y `sys.modules` de un proceso nuevo; `ogr_core`).
  - Tests primero: un paquete falso que importa PySide6 desde `core` y `gui` desde `api` falla
    nombrando módulo e importación.
  - Hecho cuando: `test_layers` está en verde.

## Proyecto y fichero (sin Qt)

- [x] **T4** Catálogo de mensajes y sección de ajustes — RF-6, RF-9, RF-23, RF-24
  - Hace: `core/messages.py`; `core/project/sections.py` (registro y `settings` con los análisis
    activos, lectura con ruta, escritura, por defecto, todos desmarcados rechazado).
  - Tests primero: `test_sections` (por defecto, ida y vuelta, desconocido, falta, tipo, todos
    desmarcados, valores del usuario, plantillas y `Term`).
  - Hecho cuando: `test_sections` está en verde.

- [x] **T5** Fichero `.ogrib` versión 1 — RF-6, RF-7
  - Hace: `core/project/model.py`, `core/project/compute.py` (registro y `Result`, lo que necesita el
    fichero), `core/project/fileformat.py` (escritura y lectura) y `tests/data/format_v1.ogrib`.
  - Tests primero: el ejemplo abre y da los mismos bytes; ida y vuelta con resultados; un FS infinito
    va y vuelve; el fichero es JSON estricto.
  - Hecho cuando: `test_project_file` (versión 1) está en verde.

- [x] **T6** Rechazos y conversión de versiones — RF-8, RF-9
  - Tests primero: un rechazo por caso con su ruta y su motivo (JSON roto, no texto, otro formato,
    versión posterior, versión no entera, clave desconocida, clave que falta, unidades, resultado de
    un análisis no registrado, no finito en los datos y en los resultados); versión 0 construida en
    el test convertida con los valores por defecto, y sin conversión registrada, rechazada.
  - Hecho cuando: `test_project_file` (rechazos y conversión) está en verde.

- [x] **T7** Guardado atómico y fichero cambiado en disco — RF-10, RF-11
  - Tests primero: un fallo provocado deja el fichero anterior y ningún temporal; ruta con «ñ» y
    espacios; solo lectura dice por qué; un cambio de contenido (no de fecha) se ve.
  - Hecho cuando: `test_project_file` (guardado) está en verde.

- [x] **T8** Huellas, historial y documento — RF-15, RF-18, RF-19
  - Hace: `fingerprint.py`, `history.py`, `document.py`.
  - Tests primero: el paso 201 tira el más viejo; deshacer, rehacer, ir a un punto; volver al
    guardado deja sin cambios; unidades fuera de la huella del modelo; historiales independientes;
    guardar resultados no modifica.
  - Hecho cuando: `test_history` está en verde.

- [x] **T9** Anfitrión del cálculo — RF-12, RF-19, RF-21, RF-22, RF-27
  - Hace: el motor de `compute.py` y el estado de cada resultado en `document.py`.
  - Tests primero (con `_fakes.py`): solo los activos; un fallo aislado; desfasado por huella, por
    versión del programa o del núcleo; cancelado deja el anterior desfasado.
  - Hecho cuando: `test_compute` está en verde.

## API

- [x] **T10** Espacio de trabajo y operaciones — RF-5, RF-12, RF-13, RF-26, RF-35
  - Hace: `api/workspace.py`, `api/ops/` y `OPERATIONS`.
  - Tests primero: la tabla; nuevo calculado o no; valores del usuario (y los no válidos ignorados);
    ajustes, guardar, abrir, ya abierto; resultados de otra huella desfasados y recalculados si se
    pide; rechazos; cambiado en disco; deshacer, rehacer, historial; calcular a demanda.
  - Hecho cuando: `test_api` está en verde.

- [x] **T11** Unidades en la frontera — RF-25
  - Hace: `api/units.py`.
  - Tests primero: 5 m → «5.00 m» y «16.40 ft»; 27 kN/m³ → «171.88 lbs/ft³»; 100 kPa → «0.10 MPa»;
    cambiar de sistema no toca valores internos, se deshace y no deja desfasados los resultados.
  - Hecho cuando: `test_units` está en verde.

## Interfaz

- [x] **T12** Base de idiomas — RF-3
  - Hace: `i18n/__init__.py` y `es_messages.py`; `tests/test_i18n.py` con `ogr_ui.testing.texts`.
  - Tests primero: una plantilla del catálogo sin español hace fallar el test; `install()` no cambia
    claves de OGR-GUI.
  - Hecho cuando: `test_i18n` (catálogo) está en verde.

- [x] **T13** Tabla de acciones — RF-29, RF-31, RF-34
  - Hace: `gui/actions.py`.
  - Tests primero: toda acción tiene menú y clave única; orden de RF-31 y ningún menú vacío; una
    puerta cerrada pone el motivo y una abierta la pista.
  - Hecho cuando: `test_actions` está en verde.

- [x] **T14** Ventana principal y arranque — RF-3, RF-5, RF-30, RF-31
  - Hace: `__main__.py`, `gui/app.py`, `gui/main_window.py`, `gui/questions.py`; `tests/_gui.py`.
  - Tests primero: la ventana abre con el proyecto por defecto; `menus.unreachable` y
    `menus.silent_disabled` vacíos; menús Archivo, Editar, Ver, Análisis, Ventana y Ayuda; «Acerca
    de» con las tres versiones.
  - Hecho cuando: `test_window` (arranque y menús) está en verde.

- [x] **T15** Menú Archivo — RF-9, RF-10, RF-11, RF-17
  - Tests primero: «Abrir la carpeta» deshabilitada con su motivo y luego abre la carpeta; un fichero
    roto deja los otros abiertos y dice el campo; cambiado en disco pregunta; sin permiso dice por qué
    y ofrece Guardar como.
  - Hecho cuando: `test_window` (Archivo) está en verde.

- [x] **T16** Recientes — RF-17
  - Tests primero: el noveno tira el más viejo; uno borrado se quita y se dice; están en
    `OGR_SETTINGS_DIR`.
  - Hecho cuando: `test_window` (recientes) está en verde.

- [x] **T17** Varios proyectos, cerrar y salir — RF-13, RF-15, RF-16
  - Tests primero: el mismo fichero dos veces deja una ventana; «Ventana» lista los proyectos; un
    cambio de visualización o deshacer hasta el guardado no preguntan; calcular no pregunta; salir con
    Cancelar en el segundo deja los dos abiertos.
  - Hecho cuando: `test_window` (proyectos) está en verde.

- [x] **T18** Instancia única — RF-14
  - Hace: `gui/single_instance.py` y el arranque que la usa.
  - Tests primero: servidor y cliente del mismo test se pasan dos rutas; con un servidor que no
    contesta, el cliente devuelve «abrir aquí» antes de 2,5 s; sin servidor, enseguida.
  - Hecho cuando: `test_single_instance` está en verde.

- [x] **T19** Deshacer en la ventana — RF-18
  - Hace: textos con el nombre del paso, desplegable junto a Deshacer, «Editar > Historial...» no modal.
  - Tests primero: el nombre del paso; el desplegable vuelve a un punto; sin pasos, deshabilitado con
    su motivo; el historial va y vuelve.
  - Hecho cuando: `test_window` (deshacer) está en verde.

- [x] **T20** Cálculo en la ventana y barra de estado — RF-19–RF-22, RF-32
  - Tests primero: sin cálculo automático, «Resultados sin calcular» y F9 calcula; al volver a
    marcarlo recalcula; un error se dice en la barra; uno largo en segundo plano y Cancelar deja el
    anterior desfasado; un hueco con nombre para otra spec.
  - Hecho cuando: `test_window` (cálculo) está en verde.

- [x] **T21** Diálogo de ajustes del proyecto — RF-23, RF-24, RF-25, RF-27
  - Hace: `gui/project_settings.py` (Ctrl+J).
  - Tests primero: sin análisis no hay página Análisis; dos desmarcados no se aceptan y se dice;
    imperial cambia la lista de unidades; aceptar hace un paso; Escape en un editor abierto cierra
    solo el editor; cabe en 1366×768 en inglés y en español.
  - Hecho cuando: `test_project_settings` está en verde.

- [x] **T22** «Por defecto...» — RF-5, RF-26
  - Tests primero: guardar imperial como defecto hace que un proyecto nuevo salga en imperial;
    restaurar vuelve a `metric_kpa` y olvida lo guardado; el test deja las preferencias como estaban.
  - Hecho cuando: `test_project_settings` (por defecto) está en verde.

- [x] **T23** Órdenes sin depender del foco — RF-34
  - Tests primero: con el foco en un widget hijo y tras cerrar el diálogo de ajustes, Ctrl+Z y Ctrl+Y
    actúan; todo atajo es de ventana y está en la ventana.
  - Hecho cuando: `test_window` (foco) está en verde.

- [x] **T24** Idioma y tema sin reiniciar — RF-33
  - Tests primero: cambiar a español rehace la ventana con el mismo documento e historial y los menús
    en español; el tema oscuro se aplica sin rehacer; una sesión nueva arranca en español y oscuro; el
    test deja idioma y tema como estaban.
  - Hecho cuando: `test_i18n` (cambio en vivo) está en verde.

- [x] **T25** Textos en español completos — RF-3
  - Hace: `es_window.py` y `es_project.py` completos.
  - Tests primero: `missing_translations` de las claves de `tr()`, de las acciones y del catálogo,
    vacío; `ghost_exceptions` vacío; «Deshacer: Ajustes del proyecto» en español.
  - Hecho cuando: `test_i18n` (español completo) está en verde.

- [x] **T26** Inventario de la API — RF-35
  - Hace: `gui/inventory.py`.
  - Tests primero: toda acción en el inventario; toda operación citada existe; ningún motivo vacío; la
    misma edición por la API y por la ventana da el mismo documento.
  - Hecho cuando: `test_inventory` está en verde.

- [x] **T27** Rendimiento del arranque — RNF
  - Tests primero: el test de tiempos, < 5 s.
  - Hecho cuando: está en verde en la fase final del runner.

- [x] **T28** Documentación del repositorio — RF-1
  - Hace: `AGENTS.md` (estructura, comandos con `--dev-core`), `tests/README.md`, `README.md` y
    `README.es.md` (cómo arrancar).
  - Hecho cuando: los comandos de `AGENTS.md` funcionan tal como están escritos y la suite está en
    verde.

- [x] **T29** Demostración manual — RF-5, RF-13–RF-18, RF-33
  - Hace: capturas del flujo nuevo → ajustes → guardar → abrir otro → deshacer, en los dos idiomas y
    los dos temas, a 1366×768.
  - Hecho cuando: las capturas están en el informe de la tarea y la propietaria las ha visto.
  - Hecha el 2026-12-07: la propietaria vio y aceptó las capturas (ventana, ajustes e historial; cada
    menú en inglés con tema claro y en español con tema oscuro).

## Esperan a las piezas pedidas y a la etiqueta

- [x] **T30** Runner y regla 9 desde `ogr_coreblock.testing` — RF-1, RF-2
  - Hace: `tests/_runner.py` llama a `runner.cli` con `own`, `shared`, `pinned` (del `pyproject.toml`)
    y `label="ogr-infrablock"`; si el núcleo no se importa, lo dice y sale con el código 2. La regla 9
    y la cabecera, de `ogr_coreblock.testing.rule9` y `.header`; `_shared.py` queda con la raíz.
  - Tests primero: la configuración dice lo que es el repositorio; con `--dev-core`, `tree:` de este
    repositorio y `DEV CORE` antes del primer test y después de los totales; sin `--dev-core`, un
    núcleo que no es el fijado se niega con el código 2 sin correr nada; sin núcleo, código 2 y cómo
    seguir.
  - Hecho cuando: la suite está en verde sin leer nada de `tests/` de OGR-CoreBlock.
  - Hecha el 2026-12-07 contra el árbol del núcleo (`1fd1c74`, `--dev-core`): 94 tests en verde en
    paralelo y en serie. El registro de la serie se llama ahora `ogr-infrablock-serial-run.json`.

- [x] **T31** Buscador de órdenes — RF-28, RF-29, RF-34
  - Hace: conectarlo a la tabla de acciones y a los motivos; «Ver > Buscar orden...», Ctrl+K y botón.
  - Tests primero: «calculo» encuentra «Calcular» en español y «compute» en inglés; un reciente
    aparece; una deshabilitada sale con su motivo y no se ejecuta; Escape cierra solo el buscador;
    responde tras cerrar un diálogo.
  - Hecho cuando: `test_command_search` está en verde.
  - Hecha el 2026-12-08. Primero se subió la fijación a OGR-CoreBlock `v0.1.1`, compatible, que trae
    `ogr-gui` v0.2.1; en el `.venv` se reinstalaron solo esos dos paquetes (`--no-deps`), con
    `pip check` limpio. La acción es la de `ogr_ui.command_search.install` (texto, Ctrl+K de la
    ventana, *tooltip*): la tabla de acciones la declara (`find_command`, «Ver» y barra) y la ventana
    la toma en lugar de crearla; cada acción propia lleva su clave inglesa en `tr_key`. El inventario
    la marca como solo de la interfaz. `test_command_search`: 5 tests; la suite, **100 pasados, 0
    fallos, 0 saltados**, en serie y en paralelo, sin `--dev-core`.

- [x] **T32** Fijar la `v0.1.0` de OGR-CoreBlock — RF-1
  - Hace: `pip install -e ".[mcp]"` normal, la suite sin `--dev-core`, y avisar a OGR-CoreBlock para su
    `docs/consumidores.md`.
  - Hecho cuando: la suite está en verde sin `--dev-core` y la fila de consumidores está pedida.
  - Hecha el 2026-12-08. `pyproject.toml` ya fijaba `v0.1.0`; el `.venv` tiene `ogr-coreblock` 0.1.0 de
    esa etiqueta (`5f81f42`) y `ogr-gui` 0.2.0, sin editable, y `pip check` limpio. Suite sin
    `PYTHONPATH` ni `--dev-core`: **95 pasados, 0 fallos, 0 saltados**, en serie y en paralelo. Los
    tests del runner ya no dependen del árbol del núcleo: el que comprueba la negativa usa una copia
    del núcleo con otra versión, y el de un núcleo sin `ogr_coreblock.testing`, uno inventado. Uno
    nuevo comprueba la corrida con el núcleo fijado, sin aviso `DEV CORE`. Fila de consumidores
    pedida en `../../Promps/2026_12_08_infrablock_avisa_coreblock_consumidores_v0.1.1.md`.

- [x] **T33** Validación final — todos los RF
  - Hecho cuando: cada RF tiene su test en verde, la lista UX de la spec está marcada y la suite
    entera pasa con la etiqueta fijada (no con `--dev-core`).
  - Validación del 2026-12-08 (`/sdd-validate`), con OGR-CoreBlock `v0.1.1` instalada. Se añadieron tests
    para tres huecos de cobertura: los atajos de RF-17, la barra de herramientas de RF-30 y el motivo de
    una entrada deshabilitada en la barra de estado al pasar el puntero (RF-29). Dos anomalías
    avisadas y corregidas el mismo día con el OK de la propietaria:
    - **RF-16**: salir no cancelaba el cálculo en marcha. Ahora `exit` cancela el cálculo en marcha antes de preguntar, y
      una ventana cerrada mientras calcula se cierra cuando el cálculo ha parado
      (`test_exit_cancels_the_calculation_running_then_asks_and_closes_when_it_has_stopped`).
    - **RF-33**: el icono del buscador no seguía al tema cambiado en vivo (negro sobre la barra
      oscura). Ahora la ventana lo rehace al cambiar de tema (`test_the_icons_follow_a_theme_changed_live`);
      se ha avisado a OGR-GUI (`../../Promps/2026_12_08_infrablock_avisa_ogr_gui_icono_del_buscador_y_tema.md`).
    El mismo día, con las respuestas de la propietaria: las entradas que abren un diálogo pasan a «...»
    (spec, claves de `tr()` y español; un test lo comprueba en todos los menús); el botón del buscador
    de la barra lleva texto; la demostración manual y los menús de RF-31 (decisión 18) quedan dados
    por buenos. Avisado OGR SupraBlock
    (`../../Promps/2026_12_08_infrablock_avisa_suprablock_tres_puntos_y_buscador.md`).
    Suite final: **105 pasados, 0 fallos y 0 saltados**, en serie y en paralelo, con OGR-CoreBlock
    `v0.1.1` instalada. Veredicto: **completa**.

## Cambio del 2026-12-17 (decisiones 47 y 48)

- [x] **T34** Fijar OGR-CoreBlock `v0.1.14` (en un commit propio) y pasar la suite sin `--dev-core` — todos
  - Hecho cuando: `test_runner.py` comprueba la fijación nueva y la suite pasa con el núcleo instalado desde la etiqueta.
- [x] **T35** `StatusLabel` en los rótulos de la barra de estado — RF-21, RF-27, RF-32 (decisión 47)
  - Hecho cuando: `test_window.py::test_a_long_text_on_the_status_bar_does_not_widen_the_window` en verde.
- [x] **T36** `fit_columns` en las siete tablas — B11 (decisión 48)
  - Hecho cuando: `test_columns.py` en verde en los dos idiomas (en rojo antes en dos tablas).

## Cambio del 2026-12-19 (decisiones 49 a 51)

- [x] **T37** Fijar OGR-CoreBlock `v0.1.19` (en un commit propio), el extra `[mcp]` por debajo de la 2.4, y pasar la suite
  sin `--dev-core` — todos (decisión 49)
  - Hecho cuando: `test_runner.py` comprueba la fijación nueva y la suite pasa con el núcleo instalado desde la etiqueta.
- [x] **T38** Las páginas «Water Pressure» y «Joint Structure» no guardan un número fuera de rango — las páginas de las specs 007 (RF-1) y 010 (RF-1) (decisión 50)
  - Hecho cuando: `test_value_boxes_out_of_range.py` en verde (en rojo antes: −5 y −2 dentro de la propiedad).
- [x] **T39** Sin `follow_theme`: la lupa sigue al tema con OGR-GUI 0.2.4 — RF-33 (decisión 51)
  - Hecho cuando: `test_i18n.py::test_the_icons_follow_a_theme_changed_live` en verde sin `follow_theme`.

## Cambio del 2026-12-20 (decisiones 52 y 53; Revisión 01, R01-27)

- [x] **T40** El test de las celdas con eventos reales en las tablas de la ventana — B8 (decisión 52)
  - Hecho cuando: `test_typed_cells.py` en verde con la `v0.1.19`, y en rojo con la selección aplazada de antes.
- [x] **T41** `gui/steady_dialogs.py` y `FormDialog` sobre él — UX (decisión 53)
  - Hecho cuando: los formularios no cambian de tamaño ni mueven OK al vaciar un número o marcar una casilla (en rojo
    antes).
- [x] **T42** «Input Data», el analizador, «Shotcrete Properties» y los `EditorDialog` que crea este programa, y el
  recorrido de todos los diálogos de la ventana — UX (decisión 53)
  - Hecho cuando: `test_steady_dialogs.py` en verde (en rojo antes en los diálogos de la tabla de la decisión 53).
- [x] **T43** Validación del cambio: suite entera — B8, UX (decisiones 52 y 53)
  - Hecho cuando: `Failed: 0` (o solo tiempos con la máquina cargada, explicados); la tabla de evidencias, en la
    validación de R01-27 de la revisión.

## Cambio (2) del 2026-12-20 (decisión 54; Revisión 01, R01-05)

- [x] **T44** `api/units.decimals_of` y su uso en `write` y `number` — RF-25 (decisión 54)
  - Hecho cuando: los tests de la decisión 54 de `test_units.py` en verde (en rojo antes) y los que fijaban dos
    decimales en MPa corregidos con la tabla (`test_units.py`, `test_report_content.py`).
- [x] **T45** La ventana: `units()` con los decimales del sistema; el diálogo de estadísticas con `units.text` — RF-25
  (decisión 54)
  - Hecho cuando: `test_decimals_by_unit.py` en verde (en rojo antes: `window.units()` y el diálogo de estadísticas).
- [x] **T46** Esta spec, la nota de la 011 (decisión 37), el roadmap y la petición a OGR-CoreBlock — RF-25 (decisión 54)
  - Hecho cuando: escrito sin nombres del programa de referencia (test de la regla 9 en verde).
- [x] **T47** Validación del cambio: suite entera — RF-25 (decisión 54)
  - Hecho cuando: `Failed: 0` (o solo tiempos con la máquina cargada, explicados); la tabla de evidencias, en la
    validación de R01-05 de la revisión.
- [x] **T48** `gui/theme.py` (estilo intermedio, hoja de la ventana, esquema) y `gui/status_bar.py`; el arranque y el
  cambio de tema por ellos; `tests/_gui.py` devuelve estilo y esquema — RF-33 (decisión 55)
  - Hecho cuando: con `windows11` y `Fusion` y en los dos temas, flecha, fila elegida y pestaña a 3:1, rótulos apagados
    a 4,5:1 con borde (`test_theme_r01_28.py`); sin el estilo, sin flecha.
- [x] **T49** `MainWindow.apply_theme_colours` en cada cambio de tema — RF-33 (decisión 56)
  - Hecho cuando: ningún color del tema anterior en una ventana con sus páginas visitadas y una ventana de vistas, y las
    coordenadas a 4,5:1.
- [x] **T50** `project_new(tr)` y la ventana que lo pasa — RF-5, RF-33 (decisión 57)
  - Hecho cuando: en español, «Propiedad de junta 1»… sin modificar; en inglés y sin traductor, como siempre; un nombre
    del usuario, intacto.
- [x] **T51** `shown_colour` en diseñadores, bulones 3D y barras; el test del ancho en 1280 px — RF-32, RF-33
  (decisiones 58 y 59)
  - Hecho cuando: los colores por defecto a 3:1 en los dos lienzos al dibujarse y el dato intacto; el ancho mínimo con
    todo largo en español ≤ 1280 (y > 1280 con un rótulo corriente).
- [x] **T52** Esta spec, las 006, 009, 011 y 015, el roadmap y las peticiones a OGR-GUI y OGR-CoreBlock; validación —
  decisiones 55 a 59
  - Hecho cuando: suite entera `Failed: 0` (o solo tiempos con la máquina cargada, explicados) y escrito sin nombres
    del programa de referencia (test de la regla 9 en verde).

## Cambio (2) del 2026-12-21 (decisión 60; OGR-CoreBlock `v0.1.24`)

- [x] **T53** Fijar OGR-CoreBlock `v0.1.24` y reinstalar el entorno desde la etiqueta — todos (decisión 60)
  - Hecho cuando: `pyproject.toml` y `test_runner.py` dicen la `0.1.24`; el `.venv` lleva `ogr-coreblock` 0.1.24 y
    `ogr-gui` 0.2.6, no editables; README y `AGENTS.md` dicen la versión fijada.
- [x] **T54** Fuera `gui/steady_dialogs.py` (la pieza común de OGR-GUI y `EditorDialog`) y la copia del esquema de color
  de `gui/theme.py` — UX, RF-33 (decisiones 53, 55 y 60)
  - Hecho cuando: `test_steady_dialogs.py` en verde sin cambiarlo; `test_theme_r01_28.py` comprueba que el tema dice su
    esquema a través de OGR-GUI.
- [x] **T55** Validación del cambio, con los tests de las specs 005 (T49) y 009 (T28): suite entera — decisión 60
  - Hecho cuando: `Failed: 0` sin `--dev-core` (o solo tiempos con la máquina cargada, explicados).

## Cambio del 2026-12-22 (decisión 61; OGR-CoreBlock `v0.1.25`, OGR-GUI 0.2.7)

- [x] **T56** Fijar OGR-CoreBlock `v0.1.25`, reinstalar el entorno desde la etiqueta y quitar las copias locales de
  OGR-GUI (`gui/point_entry.py`, `gui/status_bar.py`, el estilo y la hoja de `gui/theme.py`, las dos claves de
  `i18n/es_section.py`); `apply_saved_look` llama a `ogr_ui.themes.install_style` y los tests a `remove_style` — UX,
  RF-33; spec 002, RF-3, RF-35 (decisión 61; decisión 55; spec 002, decisiones 30, 31 y 33)
  - Hecho cuando: `pyproject.toml`, `test_runner.py`, `AGENTS.md` y los README dicen la `0.1.25`; el `.venv` lleva
    `ogr-coreblock` 0.1.25 y `ogr-gui` 0.2.7, no editables; `test_typed_points.py` y `test_theme_r01_28.py` en verde
    sobre lo de OGR-GUI; suite entera `Failed: 0` sin `--dev-core` (o solo tiempos con la máquina cargada, explicados).

- [x] **T57** La ventana colocada con `window_places` y recordada al cerrar; «Cascade», «Tile Side by Side» y «Tile
  Stacked» en «Window» (`tests/test_windows_r01_11.py`) — RF-13 (decisión 62)
  - Hecho cuando: desde una maximizada sale maximizada; desde una normal, su tamaño y desplazada; la geometría vuelve
    en otro controlador; el mosaico no solapa y cabe en la pantalla.
- [x] **T58** Formato 17 con la vista guardada, la API y la ventana (`tests/test_saved_view.py`,
  `tests/data/format_v17.ogrib`) — RF-6 a RF-8 (decisión 63)
  - Hecho cuando: un fichero de la 16 abre en la sección; guardado en 3D abre en 3D; cambiar de vista no modifica; una
    clave desconocida se rechaza por su ruta.
- [x] **T59** «View» en submenús (`ActionSpec.submenu`, `tests/test_view_menu.py`) — RF-31 (decisión 64)
  - Hecho cuando: ≤ 20 por nivel en los dos idiomas; cada acción una vez en el árbol; el buscador con su ruta.
- [x] **T60** Iconos de la suite en la barra, rehechos al cambiar el tema (`tests/test_toolbars_r01_11.py`) — RF-30
  (decisión 65)
  - Hecho cuando: los ocho botones con icono en los dos temas; la barra cabe en 1280 px.
- [x] **T61** Las carpetas de los diálogos de archivo y el nombre con otra extensión (`tests/test_windows_r01_11.py`) —
  RF-10, RF-17 (decisión 66)
  - Hecho cuando: con el proyecto guardado en una carpeta, los diálogos empiezan allí; «plano.dxf» escribe
    `plano.dxf.ogrib` y pregunta si existe.
- [x] **T62** El borde de los botones de texto (`gui/text_buttons.py`, `tests/test_text_buttons.py`) — UX (decisión 67)
  - Hecho cuando: los botones de texto de «Input Data» a 3:1 en los dos temas; los de la barra y las flechas, sin él.
- [x] **T63** Validación del cambio (con los de las specs 003, 009, 010 y 012): suite entera — decisiones 62 a 67
  - Hecho cuando: `Failed: 0` (o solo tiempos con la máquina cargada, explicados).

- [x] **T64** Las propiedades de otro proyecto en el núcleo, con sus mensajes (`tests/test_properties_import.py`) — RF-38
  a RF-40 (decisiones 68 a 70)
  - Hecho cuando: sin respuesta a un nombre ocupado se rechaza; sustituir conserva clave, sitio y uso; las distribuciones
    van con su propiedad; se leen los ficheros de los formatos 1 a 17.
- [x] **T65** Las dos operaciones de la API, su catálogo y el contrato — RF-41 (decisión 71)
  - Hecho cuando: un paso que se deshace; leer y rechazar no cambian nada.
- [x] **T66** El diálogo y su acción en «File» (`tests/test_properties_import_window.py`) — RF-38 a RF-40
  - Hecho cuando: los avisos salen antes de importar; lo gris dice por qué; el tamaño y «Import» no se mueven.
- [x] **T67** Validación del cambio: suite entera y caso externo — RF-38 a RF-41
  - Hecho cuando: el FS publicado del tutorial de sostenimiento, con las propiedades llevadas de MPa a kPa y al revés;
    `Failed: 0`.

## Cambio del 2026-12-24 (decisión 72; OGR-CoreBlock `v0.1.27`, OGR-GUI 0.2.8)

- [x] **T68** Fijar OGR-CoreBlock `v0.1.27`, reinstalar el entorno desde la etiqueta y adaptar `test_i18n.py` y
  `test_probabilistic_window.py` — UX, RF-33 (decisión 72)
  - Hecho cuando: `pyproject.toml`, `test_runner.py`, `AGENTS.md` y los README dicen la `0.1.27`; el `.venv` lleva
    `ogr-coreblock` 0.1.27 y `ogr-gui` 0.2.8, no editables; el informe de la API sigue en español.
- [x] **T69** Validación del cambio, con el de la spec 011 (T56 y T57): suite entera — decisión 72
  - Hecho cuando: `Failed: 0` sin `--dev-core` (o solo tiempos con la máquina cargada, explicados).

## Cambio (2) del 2026-12-24 (decisión 73; icono de la aplicación)

- [x] **T70** El icono en `gui/app_icon.py`, la aplicación y las ventanas, y sus archivos en el paquete
  (`tests/test_app_icon.py`) — decisión 73
  - Hecho cuando: cada archivo existe y carga con su tamaño; la aplicación, la ventana de proyecto, la de vistas y un
    diálogo tienen el icono; el paquete lleva todos los archivos. La suite entera, al fusionar la rama.

## Cambio (3) del 2026-12-24 (decisión 74; menú «Ayuda»)

- [x] **T71** «Help Topics» (F1) abre la documentación en el idioma de la interfaz (`tests/test_help_menu.py`) — RF-31
  - Hecho cuando: la acción está en «Help», en el inventario y en el buscador; cada idioma abre su página; sin navegador, la
    barra de estado da la dirección; ningún test abre un navegador.
- [x] **T72** «About OGR InfraBlock» como el de OGR Slip2D (`tests/test_help_menu.py`) — RF-31
  - Hecho cuando: el diálogo dice sus datos en los dos idiomas, con el icono de la aplicación o sin él, y sus textos se
    leen a 4,5:1 en los dos temas, también si el tema cambia con el diálogo abierto.

## Cambio del 2026-12-25 (decisión 75; OGR-CoreBlock `v0.1.31`, OGR-GUI 0.2.11)

- [x] **T73** Fijar OGR-CoreBlock `v0.1.31`, reinstalar el entorno desde la etiqueta y quitar `gui/text_buttons.py`
  (`tests/test_text_buttons.py`, `tests/test_view3d_pages.py`) — UX (decisión 75)
  - Hecho cuando: `pyproject.toml`, `test_runner.py`, `AGENTS.md` y los README dicen la `0.1.31`; el `.venv` lleva
    `ogr-coreblock` 0.1.31 y `ogr-gui` 0.2.11, no editables; los botones de texto tienen su borde a 3:1 en los dos temas
    sin la copia local; arrastrar hacia abajo en la vista 3D levanta el ojo, y hacia arriba lo baja.
- [x] **T74** Validación del cambio, con el de la spec 004 (T17): suite entera — decisión 75
  - Hecho cuando: `Failed: 0` sin `--dev-core` (o solo tiempos con la máquina cargada, explicados).

## Cambio (2) del 2026-12-25 (decisión 76; OGR-CoreBlock `v0.1.32`)

- [x] **T75** Ninguna institución en el cuadro, los instaladores, los README ni las cabeceras (`tests/test_help_menu.py`,
  `tests/test_packaging.py`) — RF-3, RF-31
  - Hecho cuando: ningún texto del cuadro ni de los instaladores nombra a la universidad, y cada archivo empieza por la
    cabecera que da la `v0.1.32` de OGR-CoreBlock.

## Cobertura

| RF | Tareas |
|---|---|
| RF-1 | T1, T28, T30, T32 |
| RF-2 | T2, T30 |
| RF-3 | T2, T12, T14, T25, T75 |
| RF-4 | T3 |
| RF-5 | T10, T14, T22, T50 |
| RF-6 | T4, T5 |
| RF-7 | T5 |
| RF-8 | T6 |
| RF-9 | T4, T6, T15 |
| RF-10, RF-11 | T7, T15 |
| RF-12 | T9, T10 |
| RF-13 | T10, T17 |
| RF-14 | T18 |
| RF-15 | T8, T17 |
| RF-16 | T17 |
| RF-17 | T15, T16 |
| RF-18 | T8, T19 |
| RF-19 | T8, T9, T20 |
| RF-20 | T20 |
| RF-21, RF-22 | T9, T20 |
| RF-23, RF-24 | T4, T21 |
| RF-25 | T11, T21, T44–T47 |
| RF-26 | T10, T22 |
| RF-27 | T9, T21 |
| RF-28 | T31 |
| RF-29 | T13, T31 |
| RF-30 | T14 |
| RF-31 | T13, T14, T71, T72, T75 |
| RF-32 | T20, T51 |
| RF-33 | T24, T48–T52 |
| RF-34 | T13, T23, T31 |
| RF-35 | T10, T26 |
| RF-38 a RF-41 | T64 a T67 |

## Notas de la implementación (2026-12-07)

- T1–T28 hechas con la suite en verde contra el árbol del núcleo (`--dev-core`): 92 tests, en
  paralelo y en serie; el registro de la serie está en el `.git` de este repositorio. No valen como
  evidencia de versión hasta T32.
- **Anomalía (regla 6), T18.** Con el diseño de S-001, el programa nuevo esperaba la respuesta del
  abierto con una sola espera larga; en Windows una tubería con nombre sin bucle de eventos en ese
  lado solo mueve sus bytes dentro de una espera, y la respuesta llegaba a 1,5 s de los 2 s (el test
  de la instancia única fallaba dentro del mismo proceso). Corregido aquí con esperas cortas de
  20 ms (la respuesta llega en ≈ 0,25 s). El mismo código está en OGR SupraBlock, sin commit: se le
  avisa.
- **T21.** En la plataforma sin pantalla de los tests las letras son cajas y la pantalla mide 800 px:
  el test de 1366×768 compara lo que pide el contenido, no el tamaño con que abre. Con las fuentes de
  Windows el diálogo pide 480 × 244 en inglés y 541 × 248 en español.
- **T29.** Capturas hechas sin pantalla con las fuentes de Windows (ventana y ajustes en inglés con
  tema claro, en español con tema oscuro, e historial): falta que la propietaria las vea y que se
  recorra el flujo a mano, también abrir un fichero desde el explorador con el programa abierto.
  La propietaria las aceptó el 2026-12-07; la captura del menú «File» se rehízo con las fuentes.

## Validación del cambio del 2026-12-23 (T64 a T67; R01-34)

Con la `v0.1.25` instalada desde la etiqueta y sin `--dev-core`: **Passed: 1484  Failed: 0**, con los 21 de tiempos.
12 tests nuevos (`test_properties_import.py` y `test_properties_import_window.py`). Externo (regla 1): los tres FS
publicados del tutorial de sostenimiento, a menos de 0,0005, con las propiedades llevadas de un proyecto en MPa a otro en
kPa y al revés. En una corrida anterior, un proceso de `test_mcp_server.py` se quedó dando vueltas en un test que no usa
nada de este cambio; no se ha repetido en diez corridas más de ese archivo y la causa está sin averiguar. La tabla de
evidencias, en la validación de R01-34 de la revisión.

## Validación del cambio (2) del 2026-12-22 (T57 a T63; R01-11)

Con la `v0.1.25` instalada desde la etiqueta y sin `--dev-core`: **Passed: 1441  Failed: 0**, con los 21 de tiempos.
Repetida al final con el equipo cargado por otras sesiones: 1438 y 3 de tiempos (escalado, la vista 3D redibujada y las
cuñas de 40 vértices), que fallan igual en ese momento con el código de antes congelado. 48 tests nuevos (siete
archivos); los que miraban el primer nivel de «View», el formato 16 o la barra de texto, al árbol de «View», a la
muestra `format_v17.ogrib` y al icono. La tabla de evidencias, en la validación de R01-11 de la revisión.

## Validación del cambio del 2026-12-22 (T56; OGR-CoreBlock `v0.1.25`, OGR-GUI 0.2.7)

Antes de tocar nada, la suite con el árbol de OGR-GUI 0.2.7 por delante: **Passed: 1390  Failed: 3**, los tres
centinelas que avisaban de que había llegado (el espacio de la entrada, el sitio del mensaje y la marca de la pestaña
sin la hoja propia). Con la `v0.1.25` instalada desde la etiqueta (`ogr-coreblock` 0.1.25, `ogr-gui` 0.2.7; `pip check`
sin problemas), las copias quitadas y sin `--dev-core`: **Passed: 1393  Failed: 0**, con los 21 de tiempos. Una corrida
anterior, con unos 90 procesos de Python de otras sesiones, dio 4 de tiempos (escalado ×2, la vista 3D redibujada y las
cuñas de 40 vértices: los de siempre con el equipo cargado) y `test_runner.py` con la versión de antes, corregida. Los
tests de R01-09 (`test_typed_points.py`) y de R01-28 (`test_theme_r01_28.py`) miden lo mismo sobre OGR-GUI: el punto
con espacio y su motivo en los dos idiomas, lo rechazado seleccionado con eventos reales, el mensaje recortado cuando
crece o se va la petición de la orden, las flechas y la fila elegida a 3:1 con `windows11` y `Fusion`, la marca de la
pestaña a 3:1 (y la de al lado sin ella, con el mismo alto), los rótulos apagados a 4,5:1 con borde y ningún color del
tema anterior tras cambiarlo. Visto de paso (regla 6): `test_decision55_a_numeric_field_…` falla si antes, en el mismo
proceso, se abrió una ventana del programa (el botón de `windows11` sin pantalla mide 0 px); igual con la copia de
antes; es el primero de su archivo y en la suite no ha fallado.

## Validación del cambio (2) del 2026-12-24 (T70)

Solo los archivos de tests afectados, sin `--dev-core`; **la suite entera queda para después de fusionar**. En verde:
`test_app_icon.py` (5), `test_i18n.py`, `test_rules.py`, `test_layers.py`, `test_package.py`, `test_window.py`,
`test_views_window.py`, `test_windows_r01_11.py`, `test_theme_r01_28.py`, `test_toolbars_r01_11.py` y
`test_single_instance.py`. `test_start.py` (la primera ventana en menos de 5 s) falla con el equipo cargado, con el
cambio (9,07 y 5,65 s) y sin él (12,12 y 7,48 s), alternados. El paquete construido lleva los 13 archivos. Sin
comprobar en pantalla: la barra de tareas de Windows.

## Validación del cambio (3) del 2026-12-24 (T71 y T72)

Solo los archivos de tests afectados, sin `--dev-core`; **la suite entera queda para después de fusionar**. En verde:
`test_help_menu.py` (9), `test_i18n.py`, `test_actions.py`, `test_inventory.py`, `test_window.py`,
`test_command_search.py`, `test_steady_dialogs.py` (que ahora recorre también «About»), `test_rules.py`,
`test_view_menu.py`, `test_text_buttons.py`, `test_theme_r01_28.py`, `test_toolbars_r01_11.py`, `test_package.py` y
`test_single_instance.py`. `test_start.py` (la primera ventana en menos de 5 s) falló una vez corrido a la vez que otros
(9,51 s) y pasó solo; alternado tres veces, 8,1, 4,5 y 4,8 s antes y 4,4, 5,9 y 4,9 s ahora. El diálogo, visto en capturas
en los dos idiomas y los dos temas. Sin comprobar: que el navegador se abre de verdad al pulsar F1.

## Validación del cambio del 2026-12-25 (T73 y T74; spec 004, T17; OGR-CoreBlock `v0.1.31`)

Con la `v0.1.31` instalada desde la etiqueta (`ogr-coreblock` 0.1.31, `ogr-gui` 0.2.11, `mcp` 2.3.0; `pip check` sin
problemas) y sin `--dev-core`:

- En paralelo: **Passed: 1623  Failed: 0**, con los 21 de tiempos.
- En serie, que tocaba por los 100 commits: **Passed: 1620  Failed: 3**, los tres de tiempos (el escalado por traza,
  1160 ms con límite de 1000; la vista 3D redibujada, 0,55 s con límite de 0,40; las cuñas de 40 vértices, 109 ms con
  límite de 100). Solos, los dos primeros fallaron en tres repeticiones seguidas. Después, alternando tres veces el código
  y el núcleo de antes (`6a6e7ca`, `v0.1.27`) con los de ahora: ahora, los dos bien las tres veces; antes, el escalado
  falla en una (1097 ms). Es la carga del equipo.

- **El giro**, con eventos de ratón sobre la vista de cuñas 3D de la ventana, fuera de pantalla: arrastrando 60 px hacia
  abajo, el lado cercano baja y el ojo mira más desde arriba; hacia arriba, lo contrario. Control: con el sentido de antes,
  el test falla.
- **El borde de los botones de texto**, medido en la ventana, «Datos de entrada» y los ajustes, en los dos temas: ninguno
  por debajo de 3:1 (el de la distribución, 4,0:1 en claro y 4,1:1 en oscuro).

Anomalía, corregida el mismo día (spec 004, decisión 18): con «Ponderado», una familia cuyos polos no tienen todos un peso válido no tiene plano medio, y al
importarla la nota dice que «no tiene polos» (`import.set_without_mean`). Ya pasaba con una línea de muestreo sin
orientación.

## Validación del cambio del 2026-12-24 (T68 y T69; spec 011, T56 y T57; OGR-CoreBlock `v0.1.27`)

Con la `v0.1.27` instalada desde la etiqueta (`ogr-coreblock` 0.1.27, `ogr-gui` 0.2.8, `mcp` 2.3.0; `pip check` sin
problemas) y sin `--dev-core`. **Hecha por partes, no en una sola corrida**: 1564 pruebas y ningún fallo que venga del cambio.

- Suite con `-j 16`: 1538 bien y 0 fallos; no terminó, porque `test_mcp_server.py` se quedó parado y hubo que cortarla.
- `test_mcp_server.py`, aparte: sus 5 pruebas, bien. **Se atasca a veces**: con este cambio, en la suite y en 1 de 8
  repeticiones; con el código y el núcleo de antes (`HEAD` y `v0.1.25`), en 1 de 29. La pila de uno de los atascos está en el
  arranque de un hilo (`threading.Thread.start`, desde `anyio`, desde `mcp`). La causa de fondo, sin averiguar.
- Las 21 de tiempos, de una en una y con otras tres suites en el equipo: 20 bien y 1 fallo, la vista 3D redibujada
  (0,42 s, límite 0,40). Alternada cuatro veces con el código de antes: las dos versiones fallan en las dos primeras
  (0,56–0,60 s antes, 0,54–0,59 s ahora) y pasan en las dos últimas. Es la carga del equipo.

Control de la decisión 75: sin `label_point` en los bloques de los contornos, `test_view3d_labels.py::test_decision75_…` falla.

## Validación del cambio (2) del 2026-12-21 (T53 a T55; OGR-CoreBlock `v0.1.24`)

Antes de tocar nada, con la `v0.1.19`: **Passed: 1362  Failed: 4**, los cuatro de tiempos (escalado ×2, la vista 3D
redibujada y las cuñas de 40 vértices) con el equipo ocupado. Con la `v0.1.24` instalada desde la etiqueta
(`ogr-coreblock` 0.1.24, `ogr-gui` 0.2.6, `mcp` 2.3.0; `pip check` sin problemas) y sin `--dev-core`: **Passed: 1367
Failed: 0**, con los 21 de tiempos. Los tests que cambian con el núcleo, en rojo con la `v0.1.24` antes del cambio y en
verde después: `test_wedges_thin_parts.py` (las colas, medidas con la tolerancia por defecto; el paso fino sigue en la
púa de la muestra 936), `test_wedge_measures_batch.py::test_decision48_a_wedge_with_a_part_that_fails_…` (las cuñas que
aún necesitan el paso fino), `test_probabilistic_engine.py::test_rf12_…` (el techo escalado en los segmentos 8 a 12) y
`test_bolt_efficiency_axis.py::test_decision33_without_the_efficiency_a_bolt_in_mode_f_…` (12 bulones de [6] en el modo F
a 0 kN). `test_steady_dialogs.py`, sin cambiarlo, en verde con la pieza común; `test_theme_r01_28.py`, con el esquema de
OGR-GUI; `test_runner.py` comprueba la `0.1.24`. Sin caso de la referencia para el FS de [6] de `W11` sin eficiencia
(0,2533).

## Validación del cambio del 2026-12-21 (T48 a T52; R01-28)

Con la `v0.1.19` instalada desde la etiqueta y sin `--dev-core`: **Passed: 1364  Failed: 2**, los dos de tiempos
(`test_scaling_timing.py` y `test_wedges_timing.py`) con unos 96 procesos de otras sesiones en el equipo; fallan igual
con `HEAD` congelado en la misma máquina, y el cambio no toca el cálculo. Tests nuevos: `test_theme_r01_28.py` (13) y
los de las specs 006, 009, 011 y 015. Medido en la ventana en Windows con el criterio de WCAG 2.1: flechas de 0 a 25–27
píxeles a 3:1 con `windows11`, casilla en oscuro de 1,34 a 6,09, marca de la pestaña de 1,53 y 1,27 a 4,70 y 3,98,
marca de la fila elegida de 2,50 a 6,77 en oscuro, rótulos apagados de 4,04 y 4,08 a 6,80 y 8,02, coordenadas tras
cambiar de tema de 1,27 a 7,30 y ningún color del tema anterior, bulones de 2,49 a 3,02. La tabla de evidencias, en la
validación de R01-28 de la revisión.

## Validación del cambio (2) del 2026-12-20 (T44 a T47; R01-05)

Con la `v0.1.19` instalada desde la etiqueta y sin `--dev-core`: **Passed: 1211  Failed: 0**, con los tests de tiempos.
`test_units.py` (cinco tests de la decisión 54) y `test_decimals_by_unit.py` (tres), en rojo antes y en verde después;
tres aserciones que fijaban dos decimales en MPa, corregidas con la tabla (`test_units.py`, `test_report_content.py`).
La tabla de evidencias, en la validación de R01-05 de la revisión.

## Validación del cambio del 2026-12-19 (T37 a T39)

Con la `v0.1.19` instalada desde la etiqueta (`ogr-coreblock` 0.1.19, `ogr-gui` 0.2.5, `mcp` 2.3.0; `pip check` sin
problemas) y sin `--dev-core`. Antes de tocar nada más que la fijación: **Passed: 1130  Failed: 1** (tiempos:
`test_scaling_timing.py`, 1289 ms con límite de 1000). Después de T37 a T39 y del cambio de la spec 009 (T13 a T15):
**Passed: 1135  Failed: 4**, los cuatro de tiempos con la máquina al 83 % por otras sesiones (escalado ×2, la vista 3D
redibujada y el arranque, 5,21 s con límite de 5); los de escalado y vistas fallan igual en una copia de `61a73aa`
corrida a la vez. `test_runner.py` comprueba la `0.1.19`; `test_value_boxes_out_of_range.py`, en rojo antes (−5 kPa y
−2 m dentro de la propiedad) y en verde después; `test_i18n.py::test_the_icons_follow_a_theme_changed_live`, en verde
sin `follow_theme`; `test_columns.py`, en verde; el contrato MCP, en verde con `mcp` 2.3.0. Conviene repetir los de
tiempos con la máquina libre.
