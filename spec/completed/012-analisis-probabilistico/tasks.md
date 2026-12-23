# Tareas 012 — Análisis probabilístico

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca `[x]` al terminarla con la suite en
verde. Una tarea cada vez (la propietaria pidió el 2026-12-11 seguir hasta completar la spec).

- [x] **T1** El anfitrión: `Analysis.default_on` y `Analysis.fingerprint`; el estampado y `state_of` con la huella del
  análisis — RF-1, RF-26
  - Hecho cuando: `test_compute.py` (casilla por defecto desmarcada, huella propia que deja desfasado solo ese análisis)
    en verde.
- [x] **T2** `Dist` y la parte `probabilistic` (lectura, escritura, rangos, rutas de error) — RF-2, RF-3, RF-6, RF-7,
  RF-26
  - Hecho cuando: `test_probabilistic_model.py` (parte y distribuciones) en verde.
- [x] **T3** Distribuciones en `joints` (juntas, tabla, propiedades, correlación), fuera de la huella del modelo — RF-4,
  RF-5, RF-8, RF-26
  - Hecho cuando: `test_probabilistic_model.py` (juntas) y `test_joints_model.py` en verde.
- [x] **T4** Formato 12: registro de `probabilistic`, casilla `probabilistic`, opciones de la vista de probabilidad,
  migración 11 → 12 y `tests/data/format_v12.ogrib` — RF-15, RF-26
  - Hecho cuando: `test_project_file.py` y `test_probabilistic_model.py` (migración, huellas) en verde.
- [x] **T5** Las variables de un proyecto (juntas con Fisher y con buzamiento y dirección, propiedades, agua,
  continuidad, bulones, gunita, tensiones, desfase) y el proyecto de una muestra — RF-4 a RF-8
  - Hecho cuando: `test_probabilistic_variables.py` en verde.
- [x] **T6** El motor en un proceso: muestras, cuñas de cada una, datos por tramo y por frente, escalado según la
  posición (`Wedge.extent_segments`), avisos; análisis «probabilistic» registrado — RF-9, RF-10, RF-12, RF-13
  - Hecho cuando: `test_probabilistic_engine.py` (variables fijas = determinista, solo φ analítico y KS, escalado según
    la posición) en verde.
- [x] **T7** Todas las combinaciones y desfase aleatorio de bulones — RF-7, RF-11
  - Hecho cuando: `test_probabilistic_engine.py` (combinaciones, submuestra, desfase uniforme) en verde.
- [x] **T8** Varios procesos, progreso y cancelar; reproducibilidad bit a bit — RF-9, RNF
  - Hecho cuando: `test_probabilistic_engine.py` (procesos = un proceso, cancelar, progreso) en verde.
- [x] **T9** Resúmenes: por tramo y frente, percentiles (FS al revés), probabilidades, muestra del percentil, valores de
  varios tramos, estadísticas con excluidas, histograma, ajuste, densidad de entrada, dispersión y regresión, más
  próxima, filas CSV — RF-10, RF-13, RF-14, RF-16, RF-18, RF-20 a RF-25
  - Hecho cuando: `test_probabilistic_results.py` en verde.
- [x] **T10** Validación con el Tutorial 07 — RNF
  - Hecho cuando: `test_probabilistic_timing.py` (cuñas medias, tramo 9, frentes, tiempo) en verde.
- [x] **T11** API: `probabilistic_get`, `probabilistic_set`, `compute(workers)`; distribuciones en `joints_set` y
  `input_data_set`; `joints_import(fisher=True)` — RF-1 a RF-8, RF-27
  - Hecho cuando: `test_api_probabilistic.py` (configuración y variables) y `test_api_joints.py` en verde.
- [x] **T12** API de resultados: `probability_view`, `probabilistic_values`, `probabilistic_scatter`,
  `probabilistic_nearest`, `probabilistic_sample`, `probabilistic_model`, `probabilistic_export` — RF-14, RF-16,
  RF-18 a RF-25, RF-27
  - Hecho cuando: `test_api_probabilistic.py` (resultados) en verde.
- [x] **T13** Ajustes del proyecto: tipo de análisis, «Sampling» y «Random Numbers» con sus motivos — RF-1 a RF-3,
  RF-11, RF-12
  - Hecho cuando: `test_probabilistic_window.py` (ajustes) en verde.
- [x] **T14** Menú «Statistics» y órdenes nuevas en la tabla de acciones e inventario; gris con su motivo; cálculo
  automático sin el probabilístico — RF-2, RF-9
  - Hecho cuando: `test_probabilistic_window.py` (menú, motivos, cálculo automático), `test_actions.py` y
    `test_inventory.py` en verde.
- [x] **T15** Juntas en «Input Data» en probabilístico: tabla con estadística, editor con distribuciones, agua y
  continuidad con su distribución, conversión editor ↔ API — RF-4, RF-5, RF-8
  - Hecho cuando: `test_probabilistic_window.py` (juntas) en verde.
- [x] **T16** Diálogo de variables de bulones, gunita y tensiones, con «Show only used» y desfase aleatorio — RF-6 a
  RF-8
  - Hecho cuando: `test_probabilistic_window.py` (diálogo de variables) en verde.
- [x] **T17** La vista de probabilidad: modo de la vista de la sección, barras, valores, frentes, selector Ctrl+0 con su
  motivo, panel (dato, percentil, resumen) — RF-14
  - Hecho cuando: `test_probabilistic_window.py` (vista) en verde.
- [x] **T18** Opciones de la vista de probabilidad (diálogo, guardadas, regla 7) — RF-15
  - Hecho cuando: `test_probabilistic_window.py` (opciones) en verde.
- [x] **T19** Elegir un tramo y la muestra elegida en todas las vistas; «Show Mean Wedges»; «Create Deterministic Model
  from Picked» — RF-16 a RF-19
  - Hecho cuando: `test_probabilistic_window.py` (tramo, muestra, cuñas medias, modelo) en verde.
- [x] **T20** Gráficas: diálogo de parámetros y ventana del histograma (estadísticas, ajuste, entrada, roturas,
  marcadores, selector de tramo) — RF-20, RF-21, RF-23
  - Hecho cuando: `test_probabilistic_window.py` (histograma) en verde.
- [x] **T21** Acumulada con lector y dispersión con regresión; doble clic que elige la muestra; «Copy Data» — RF-18,
  RF-22, RF-25
  - Hecho cuando: `test_probabilistic_window.py` (acumulada, dispersión, doble clic, copiar) en verde.
- [x] **T22** Exportar muestras y vista de probabilidad a CSV desde la ventana — RF-24
  - Hecho cuando: `test_probabilistic_window.py` (exportar) en verde.
- [x] **T23** Textos en español y roadmap — todos
  - Hecho cuando: `test_i18n.py` en verde y `spec/constitution/roadmap.md` actualizado.
- [x] **T24** Validación final — todos los RF
  - Hecho cuando: cada RF tiene su test en verde, la lista UX de la spec está marcada (capturas offscreen en los dos
    idiomas y temas) y la suite entera pasa.

**Corrección del 2026-12-12** (aviso de OGR-CoreBlock de la `v0.1.5`; spec, decisiones 41 y 42):

- [x] **T25** `histogram_data`: sin barras y con su nota si el histograma del núcleo no es válido; variable constante sin
  ajuste y con su nota; `notes` en el resultado — RF-20, RF-21 (decisiones 41, 42)
  - Hecho cuando: `test_probabilistic_results.py::test_decision41_…` y `…::test_decision42_…` en verde.
- [x] **T26** La ventana de la gráfica escribe las notas al pie; sin línea «FIT» con ajuste «none»; español de las
  notas — RF-20, RF-21 (decisiones 41, 42)
  - Hecho cuando: `test_probabilistic_window.py::test_decision42_…` y `test_i18n.py` en verde.
- [x] **T27** Validación de la corrección — RF-20, RF-21
  - Hecho cuando: la suite entera pasa y «Validación» dice la corrección.
- [x] **T28** Las casillas de la ventana de la gráfica en una tabla que ve el test de las claves, con su español —
  regla 2 (decisión 43)
  - Hecho cuando: `test_i18n.py::test_every_key_has_its_spanish_and_none_is_left_over` en verde con `OPTION_TEXTS`
    declarada (en rojo sin las tres claves).

- [x] **T29** `watch_parent` lo primero en `_start_worker` — decisión 44
  - Hecho cuando: `test_parent_watch.py` en verde (en rojo sin el cambio) y la suite entera pasa.

## Cambio del 2026-12-18 (decisión 45; R01-30 de la Revisión 01)

- [x] **T30** El grupo de `core/processes.py` en el motor del probabilístico (y en el barrido, spec 013, T21): un hilo
  de BLAS, la memoria, un proceso que falla devuelve su trabajo, «Cancelar» durante la creación, el aviso de este
  proceso solo en el diálogo de progreso, las notas del resultado — decisión 45
  - Hecho cuando: `test_processes.py`, `test_calculation_notice.py`, `test_parent_watch.py` y `test_i18n.py` en verde y
    los tests del motor sin cambios en verde.
- [x] **T31** Validación del cambio — decisión 45
  - Hecho cuando: la suite entera pasa y los guiones de la revisión dan < 0,2 GB por proceso y 80 pasadas sin parar.

Validación del cambio (2026-12-18), con la `v0.1.14` fijada, sin `--dev-core`: suite entera **Passed: 1099
Failed: 1**, dos veces. El fallo es `test_scaling_timing.py` (731 y 744 ms con un límite de 600), con la CPU al 50 %
por otras sesiones (~100 procesos de Python); falla igual en `5d9aa71`, sin este cambio (748 ms), y el cambio no toca el
escalado. Es el mismo test que la propietaria dio por bueno por la carga el 2026-12-13.

## Cambio (2) del 2026-12-18 (decisión 46; R01-02 de la Revisión 01)

- [x] **T32** `scaling.place`: los 30 centros, las rectas de los vértices, el afinado, la del determinista, las
  candidatas medidas otra vez sobre la cuña dada; una cara plana de varios tramos — decisión 46 (1 a 5)
  - Hecho cuando: `test_scaling_positions.py` da los 45 pesos de la referencia a ±1,5 % con los 30 centros y en continuo
    iguales o mayores; una rejilla de 481 no halla nada mayor; toda colocada cumple sus límites y se apoya en su tramo.
- [x] **T33** `compute_wedges(positions=True)`, `WedgeSet.positions`, `wedges_on_segment`; el determinista igual —
  decisión 46 (6, 7)
  - Hecho cuando: con una malla en el techo, la colocada en el tramo 14 cae (FS 0) y la del determinista no; sin
    `positions`, los mismos datos campo a campo.
- [x] **T34** El motor (`_extract`, `compute_sample`) y la huella — RF-12, decisión 46 (10)
  - Hecho cuando: `test_probabilistic_engine.py` (RF-12 reescrito y la huella) en verde.
- [x] **T35** `probabilistic_sample(segment)`, el tramo elegido en la ventana, la línea de la casilla y su español, el
  catálogo — RF-12, RF-16, decisión 46 (8, 9)
  - Hecho cuando: `test_api_probabilistic.py`, `test_probabilistic_window.py` y `test_i18n.py` en verde.
- [x] **T36** Validación del cambio — decisión 46
  - Hecho cuando: la suite entera pasa y los guiones de la revisión (variantes del tutorial de escalado, tutoriales de
    sostenimiento probabilístico y de combinaciones avanzadas) dan lo que pide el R01-02.

| Lo exigido (decisión 45) | Test o medida | Resultado |
|---|---|---|
| 1. Un hilo de BLAS, no en este proceso | `test_processes.py::test_rf1_the_threads_of_blas_are_limited_while_the_processes_are_created_and_given_back`, `::test_rf1_rf7_the_processes_see_one_thread_and_creating_one_never_waits_for_it`; guion de memoria de la revisión, 2000 muestras del Tutorial 07, 31 procesos: **3,6 GB, 0,12 GB por proceso** (antes 48,3 y 1,56), 12,2 y 12,4 s (antes 18,4 y 15,2) | ✓ |
| 2. Los procesos que caben en la memoria | `::test_rf2_the_processes_that_fit_in_the_free_memory`, `::test_rf2_with_no_room_for_a_group_this_process_computes_and_says_why`, `::test_rf2_the_memory_opens_fewer_processes_than_asked_and_says_so` | ✓ |
| 3. Un proceso que falla devuelve su trabajo | `::test_rf3_a_process_that_does_not_start_gives_its_work_to_the_others`, `::…_dies_halfway_…`, `::…_hangs_is_given_up_…`, `::test_rf3_rf7_processes_that_die_before_reading_their_start_do_not_stop_the_calculation`, `::test_rf3_a_creation_that_does_not_end_is_given_up_and_its_thread_woken`, `::test_rf3_a_process_of_the_sweep_that_dies_does_not_change_the_result`: todos **bit a bit** iguales al cálculo en un proceso. Guiones de la revisión con el Tutorial 14: no arranca, 28,5 s; muere, 5,6 s; se cuelga, 63,6 s (dos bloques de 30 s, y el bloque se calcula aquí) | ✓ |
| 4. «Cancelar» < 5 s, también creando | `::test_rf4_cancel_stops_within_5_s_while_a_creation_does_not_end`; `test_probabilistic_engine.py::test_rf9_the_progress_is_told_and_cancel_stops_at_once` | ✓ |
| 5. Este proceso solo lo dice, con el tiempo | `::test_rf3_rf5_when_no_process_starts_this_one_computes_and_says_so_with_the_time_left`, `::test_rf5_the_time_left_is_told_at_most_every_second_in_seconds_or_minutes`, `test_calculation_notice.py` (la línea en español bajo la barra; la ventana principal la oye); capturas offscreen en los dos idiomas y temas | ✓ |
| 6. Los procesos que no terminan se terminan | `::test_rf6_processes_that_do_not_end_are_ended_and_the_result_is_kept` | ✓ |
| 7. El proyecto no viaja en el objeto del proceso | `::test_rf1_rf7_…` (lo escrito al crear un proceso, medido: < 4096 bytes; el proyecto, > 4096); `test_parent_watch.py::test_the_processes_of_the_group_install_the_watch_first_before_their_threads_and_their_pipe` | ✓ |

En rojo sin el cambio: con el motor de `5d9aa71`, una sección de 300 vértices y cada proceso muerto al importar, el
cálculo seguía parado a los 45 s; con el cambio acaba en 18,8 s en este proceso, con sus notas. Las 80 pasadas
seguidas del guion de la revisión (Tutorial 14, 400 muestras) acabaron todas, de 5,5 a 6,3 s cada una (antes, de 9,6
a 11,6 s, y la 24.ª se quedó parada).

## Cambio del 2026-12-22 (R01-11 de la Revisión 01; decisión 50)

- [x] **T55** El motivo de las páginas del probabilístico guarda su sitio (`tests/test_text_buttons.py`,
  `test_decision50_…`) — RF-2
  - Hecho cuando: los campos de «Sampling» y «Random Numbers» no se mueven al cambiar el tipo (antes, 20 px).

## Cambio del 2026-12-23 (R01-12 de la Revisión 01; decisiones 51 a 54)

Tests en `test_analyzer_and_charts_r01_12.py`.

- [x] **T56** Los extremos de los tramos — RF-20 (decisión 51)
  - Hecho cuando: `::test_decision51_…` en verde (metros y pies).
- [x] **T57** El rótulo del eje y la casilla de las proporciones — RF-21 (decisión 52)
  - Hecho cuando: `::test_decision52_…`: las barras relativas suman 1.
- [x] **T58** Marcar arrastrando, el menú del botón derecho y la gráfica con los tramos — RF-16 (decisión 53)
  - Hecho cuando: `::test_decision53_…` en verde.
- [x] **T59** Una etiqueta por grupo — RF-14 (decisión 54)
  - Hecho cuando: `::test_decision54_…` en verde.
- [x] **T60** Validación del cambio — decisiones 51 a 54
  - Hecho cuando: la suite entera pasa (o solo tiempos, explicados).

Validado el 2026-12-23 con la `v0.1.25` fijada y sin `--dev-core`. Suite entera (en paralelo): **Passed: 1472  Failed: 0**.
En el tutorial de importación de juntas, de 43 de 85 tramos con los dos extremos iguales a ninguno, y de 85 etiquetas a 18,
ninguna tapada por otra a 1196×840 ni a 760×560.

## Validación (2026-12-11)

Dependencias duras comprobadas contra la etiqueta fijada (`v0.1.3`): C-010 y C-016c «Hecho» en OGR-CoreBlock, con su
código en la `v0.1.3` (confirmado por la propietaria el 2026-12-11); I-005, I-007 a I-011 en `spec/completed/`. La
`v0.1.4` que avisa OGR-CoreBlock no la necesita esta spec (spec, «Dependencias»).

Suite entera: **Passed: 896  Failed: 0** (en paralelo, 1 min 32 s, con los 16 tests de tiempos). En corridas anteriores
con la máquina cargada por otras sesiones falló a veces `test_scaling_timing.py::test_the_quick_start_tutorial_scaled_by_a_trace_takes_less_than_600_ms`
(spec 010); falla igual con el árbol sin esta spec (`git stash`, 2026-12-11), como vio OGR-CoreBlock al probar la `v0.1.4`.

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1 | `test_compute.py::test_an_analysis_may_be_off_by_default…`, `test_probabilistic_model.py::test_rf26_a_file_of_version_11…`, `test_probabilistic_window.py::test_rf1_rf2_rf3…`, `test_api_probabilistic.py::test_rf1_rf2_rf4_rf5…` | ✓ |
| RF-2 | `test_probabilistic_model.py::test_rf2_rf3…`, `test_probabilistic_window.py::test_rf1_rf2_rf3…`, `…::test_rf2_rf9_statistics_is_grey…` | ✓ |
| RF-3 | `test_probabilistic_engine.py::test_rf3_a_random_seed…`, `test_probabilistic_window.py::test_rf1_rf2_rf3…` | ✓ |
| RF-4 | `test_probabilistic_variables.py::test_rf4_…` (dos), `test_api_probabilistic.py::test_rf4_importing_sets…`, `test_probabilistic_window.py::test_rf4_rf5_input_data…`, `…::test_rf4_a_deterministic_input_data…` | ✓ |
| RF-5 | `test_probabilistic_variables.py::test_rf5_a_datum_that_does_not_act…`, `test_probabilistic_model.py::test_rf4_rf5…`, `test_probabilistic_window.py::test_rf4_rf5_input_data…` | ✓ |
| RF-6 | `test_probabilistic_variables.py::test_rf6_rf7…`, `…::test_rf6_the_field_stress…`, `test_probabilistic_window.py::test_rf6_rf7_rf8…` | ✓ |
| RF-7 | `test_probabilistic_engine.py::test_rf7_the_random_offset…`, `test_probabilistic_window.py::test_rf6_rf7_rf8…` | ✓ |
| RF-8 | `test_probabilistic_model.py::test_rf8_…` (tres), `test_probabilistic_variables.py::test_rf8_…`, `test_api_probabilistic.py::test_rf6_rf8…`, `test_probabilistic_window.py::test_rf8_the_dialog_of_the_stress…` | ✓ |
| RF-9 | `test_probabilistic_engine.py::test_rf9_…` (dos), `…::test_rnf_several_processes…`, `test_api_probabilistic.py::test_rf9_compute_is_not_automatic…`, `test_probabilistic_window.py::test_rf2_rf9…`, `test_window.py` (análisis largo con «Compute») | ✓ |
| RF-10 | `test_probabilistic_results.py::test_rf10_rf14…`, `test_api_probabilistic.py::test_rf10_rf14_rf16…` | ✓ |
| RF-11 | `test_probabilistic_engine.py::test_rf11_every_combination…` | ✓ |
| RF-12 | `test_probabilistic_engine.py::test_rf12_a_scaled_wedge…` | ✓ |
| RF-13 | `test_probabilistic_engine.py::test_rnf_a_sample_with_the_mean_values…`, `test_probabilistic_results.py::test_rf13_rf18…` | ✓ |
| RF-14 | `test_probabilistic_results.py::test_rf14_rf22…`, `…::test_rf10_rf14…`, `test_probabilistic_window.py::test_rf14_…` (dos) | ✓ |
| RF-15 | `test_probabilistic_window.py::test_rf15_the_options_of_the_view…` (y la regla 7: el tamaño mueve el dibujo) | ✓ |
| RF-16 | `test_api_probabilistic.py::test_rf10_rf14_rf16…`, `test_probabilistic_window.py::test_rf16_rf17…` | ✓ |
| RF-17 | `test_probabilistic_window.py::test_rf16_rf17…` | ✓ |
| RF-18 | `test_probabilistic_results.py::test_rf22_rf18…`, `test_api_probabilistic.py::test_rf18_rf19…`, `test_probabilistic_window.py::test_rf18_rf22_rf25…` | ✓ |
| RF-19 | `test_probabilistic_variables.py::test_rf19…`, `test_api_probabilistic.py::test_rf18_rf19…`, `test_probabilistic_window.py::test_rf19…` | ✓ |
| RF-20 | `test_probabilistic_results.py::test_rf20_…` (dos), `test_api_probabilistic.py::test_rf20_rf21_rf22…`, `test_probabilistic_window.py::test_rf20_rf21_rf23…` | ✓ |
| RF-21 | `test_probabilistic_results.py::test_rf20_rf21_histogram…`, `test_probabilistic_window.py::test_rf21_the_histogram_of_an_input…` | ✓ |
| RF-22 | `test_probabilistic_results.py::test_rf22_rf18…`, `test_probabilistic_window.py::test_rf18_rf22_rf25…` (y el selector de tramo en `…test_rf20_rf21_rf23…`) | ✓ |
| RF-23 | `test_probabilistic_results.py::test_rf20_rf23…`, `test_probabilistic_window.py::test_rf20_rf21_rf23…` (pie con las excluidas) | ✓ |
| RF-24 | `test_probabilistic_results.py::test_rf24…`, `test_api_probabilistic.py::test_rf24…`, `test_probabilistic_window.py::test_rf24…` | ✓ |
| RF-25 | `test_probabilistic_window.py::test_rf18_rf22_rf25…` | ✓ |
| RF-26 | `test_probabilistic_model.py` (parte, juntas, huellas, formato 12), `test_project_file.py`, `tests/data/format_v12.ogrib` | ✓ |
| RF-27 | `test_api_probabilistic.py` (todas las operaciones) | ✓ |

RNF:
- Reproducibilidad: `test_probabilistic_engine.py::test_rnf_several_processes_give_the_same_result_bit_for_bit` (1 y 3
  procesos, iguales con `==`), `…::test_rf3_a_random_seed…` (la semilla aleatoria escrita repite el cálculo).
- Analítica: `test_probabilistic_engine.py::test_rnf_a_sample_with_the_mean_values_is_the_deterministic_model` (igual que
  `_segments` de la 005); `…::test_rnf_with_only_phi_random…` (FS ∝ tan φ a 1e-9);
  `test_probabilistic_timing.py::test_with_only_phi_random…` (KS contra la transformada de la normal truncada, 1000
  muestras, p > 0,05).
- Tutorial 07 (1000 muestras, varios procesos): cuñas medias 0,691 MN estable y FS 13,258 con 0,628 MN (captura 092);
  tramo 9, media 11,339 kPa (referencia 11,29: 0,4 errores típicos), desviación 3,816 kPa (referencia 3,56: +7,2 %),
  ajuste lognormal (captura 097); frentes con probabilidad 0. Tiempo: 13,7 s en la máquina de desarrollo (RNF: < 40 s).
- Cancelar: `test_probabilistic_engine.py::test_rf9_the_progress_is_told_and_cancel_stops_at_once` (en un proceso y con
  el grupo).

UX (capturas offscreen 1366×768, inglés y español, claro y oscuro: vista de probabilidad con su panel, parámetros y
ventana del histograma, diálogo de bulones, «Sampling», «Input Data» con Fisher): todo cabe y se lee; el menú
«Estadística» y la vista, en gris con su motivo sin resultado; las cifras con su unidad y el percentil y el FS de diseño
escritos en el panel. Corregido al mirarlas: la tabla de variables no tenía alto (`setMinimumHeight`).

Hallado al implementar (regla 6, ya corregido): los procesos del grupo sobrevivían a su padre con `shutdown(wait=False)`
y retenían sus tuberías (el test con tiempo esperó 600 s); ahora se cierran al terminar y se terminan al cancelar.

Corrección del 2026-12-12 (T25–T27; spec, decisiones 41 y 42), con la `v0.1.5` fijada (commit `4140f97`): suite entera
**Passed: 1061  Failed: 0** (en paralelo, sin `--dev-core`).

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-20 (decisión 41) | `test_probabilistic_results.py::test_decision41_a_range_that_cannot_be_divided_has_no_bars_and_says_so` (`[1e17, 1e17 + 16]` del aviso de OGR-CoreBlock, con y sin roturas: sin barras ni bordes NaN, con su nota y las estadísticas; un rango que desborda, sin ajuste) | ✓ |
| RF-21 (decisión 42) | `test_probabilistic_results.py::test_decision42_values_equal_but_in_the_last_digits_have_no_fit_and_say_so` (el caso del aviso: bordes 0,2002…–1,2002…, 3 valores, 2 que fallan; con ajuste, «none» y su nota; iguales exactos, en kN y cerca de cero), `test_probabilistic_window.py::test_decision42_a_datum_the_same_in_every_sample_has_no_fit_and_the_foot_says_why` | ✓ |

La API da `notes` en `probabilistic_values` y el cliente en español las traduce (comprobado con `Api(language="es")`).
Captura offscreen en español (profundidad del tramo 13 con solo φ aleatorio): el pie dice «Todos los valores son
iguales: no se ajusta ninguna distribución» en lugar de la línea «FIT».

Hallado al validar (regla 6, sin corregir; para la propietaria):
- `best_fit` de OGR-CoreBlock `v0.1.5` lanza `ValueError: All-NaN slice encountered` con un rango que desborda
  (`[-1,5e308, 1,5e308, 0]`); aquí ya no se le llama en ese caso (decisión 41). Se avisa a OGR-CoreBlock.
- En la ventana de la gráfica, tres casillas no tienen español: «Input Distribution», «Markers» y «Sampler»
  (`gui/charts.py`, `texts`). El test de `tr()` no lo ve porque el texto llega a `tr()` por una variable
  (`tr(texts[name])`), no como literal. Es de la spec 012 desde el principio, no de esta corrección. **Corregido**
  con el OK de la propietaria (decisión 43, T28): `test_i18n.py` declara la tabla y falló sin las tres claves.

T28 (2026-12-13): suite entera **Passed: 1059  Failed: 2**, con la máquina cargada por otras sesiones (unos 160 procesos
de Python, entre ellos la suite de otro programa). Los dos fallos son tests de tiempos (`TIMED`) y no se repiten entre
corridas: en una, `test_scaling_timing.py` y `test_views_timing.py`; en la otra, `test_scaling_timing.py` y
`test_orientation_timing.py`. T28 solo cambia textos. Con la misma carga, `test_scaling_timing.py` falla igual en
`07351ce`, sin T28 (894 y 955 ms, frente a 993 y 1009 ms con T28; el límite es 600 ms). Queda repetir la suite con la
máquina libre. La propietaria los dio por buenos por la carga de la máquina (2026-12-13).

Validación del cambio (2) (2026-12-18), con la `v0.1.14` fijada, sin `--dev-core`: suite entera **Passed 1117,
Failed 3**, los tres de tiempos (`test_scaling_timing.py` ×2, `test_views_timing.py`) con ~100 procesos de Python de
otras sesiones; en una corrida anterior con menos carga pasaron, y medidos uno tras otro el árbol de `a6fd20e` (sin el
cambio) y el de ahora dan lo mismo (1110–1166 frente a 1078–1133 ms; 8,1–9,9 frente a 10,3–10,5 ms por cuña
homotética): el determinista no hace nada nuevo sin `positions`. La tabla RF → evidencia, los guiones y lo hallado
están con el R01-02 en la carpeta de la revisión.

## Cambio (3) del 2026-12-18 (decisión 46, punto 14: el dato más desfavorable)

- [x] **T37** `place` con todas las posiciones; cara plana con los 30 centros si el sitio importa; `wedges_on_segment`
  y `probabilistic_sample` con el dato; el texto de la casilla; `PLACEMENT` 2 — RF-12, RF-16, decisión 46 (14)
  - Hecho cuando: `test_scaling_positions.py` (el tramo con el FS menor y el peso mayor de lo que se apoya en él),
    `test_api_probabilistic.py`, `test_probabilistic_window.py`, `test_automation_adoption.py` y `test_i18n.py` en verde.
- [x] **T38** Validación del cambio (3) — decisión 46 (14)
  - Hecho cuando: la suite entera pasa y los guiones de la revisión dan sus números (abajo).

Validación del cambio (3): suite entera (sin `--dev-core`, en paralelo): **Passed 1116, Failed 4**, los cuatro de tiempos
(`test_scaling_timing.py` ×2: 1303 ms con límite de 600 y 13,9 ms con límite de 10; `test_views_timing.py`: 0,46 a 0,61
s con límite de 0,4; `test_start.py`: 9,4 s con límite de 5), con ~95 procesos de Python de otras sesiones. No son del
cambio: el determinista no hace nada nuevo sin `positions`, y medidos uno tras otro el árbol de `a6fd20e` y el de ahora
dan lo mismo (1058 frente a 1029 ms; 8,7 frente a 8,6 ms por cuña homotética). Conviene repetirlos con la máquina libre. Los números de los guiones
(tutorial de combinaciones avanzadas igual que la referencia; el de sostenimiento probabilístico, +21 % de presión media
y 53,7 % de FS 0, del lado seguro) están en la decisión 46, punto 14, y con el R01-02 en la carpeta de la revisión.

## Cambio del 2026-12-20 (decisión 47; R01-33 de la Revisión 01)

- [x] **T39** La tabla pasa a Fisher solo si alguna junta importada trae K; `fisher_note` y la nota en `joints_import` —
  RF-4, decisión 47 (2, 4)
  - Hecho cuando: `test_joints_import.py::test_decision47_*` y
    `test_api_probabilistic.py::test_decision47_appending_with_k_to_a_table_of_dip_and_dip_direction_says_what_stops_acting`
    en verde (en rojo antes) y el de la decisión 8 sin tocar.
- [x] **T40** El diálogo: la casilla marcada por defecto con su motivo, el resumen con la K, la línea de la nota y
  `values()` con `fisher`; el español — RF-4, decisión 47 (1, 4, 5)
  - Hecho cuando: `test_import_joints.py::test_decision47_*` en verde (en rojo antes) y los de la regla 2 en verde.
- [x] **T41** En el determinista se guarda sin tocar la huella del modelo; el tutorial de importación desde la ventana
  contra la referencia — RF-4, decisión 47 (3, 6)
  - Hecho cuando: los dos tests en verde; el del tutorial en rojo sin la casilla marcada (prueba a mano, sin guardar).
- [x] **T42** Spec (cabecera, decisión 47) y roadmap — decisión 47
  - Hecho cuando: escrito sin nombres del programa de referencia (test de la regla 9 en verde).
- [x] **T43** Validación del cambio — decisión 47
  - Hecho cuando: la suite entera pasa (o solo tiempos con la máquina cargada, explicados).

Validación del cambio del 2026-12-20 (decisión 47): suite entera (sin `--dev-core`, en paralelo, con ~107 procesos de
Python de otras sesiones): **Passed 1186, Failed 4**, los cuatro de tiempos y ajenos al cambio, que no toca ningún
cálculo (`test_scaling_timing.py` ×2: 2046 ms con límite de 1000 y 13,0 ms con límite de 10; `test_views_timing.py`:
0,57–0,58 s con límite de 0,4; `test_wedges_timing.py`, 40 vértices: 103 ms con límite de 100), los mismos que fallaban en
la validación del R01-31 con la máquina cargada. Once tests nuevos; el de la herramienta `joints_import` del servidor MCP
registra el cambio de su descripción. El tutorial de importación desde la ventana da K 78,0566055, 50,7020732 y
68,3341973 frente a 78.0566, 50.7021 y 68.3342 de la referencia (diferencia máxima 2,7e-5). La tabla RF → evidencia y las
capturas están con el R01-33 en la carpeta de la revisión.

## Cambio (2) del 2026-12-20 (decisión 48; R01-13 de la Revisión 01)

- [x] **T44** `measures` partida en llamada y lectura; `measures_many` (una llamada por disposición, la tolerancia fina
  también en lote); `Measures.core` — decisión 48 (1, 2)
  - Hecho cuando: `test_wedge_measures_batch.py` compara cada campo de la medida en lote con la de una en una (las formas
    iguales, los números a 1e-9) en las cuñas de seis proyectos, cuenta una llamada por disposición y mide como solas las
    ocho cuñas con colas de R01-03. [2026-12-21, OGR-CoreBlock `v0.1.23` fijada con la `v0.1.24` (spec 005, decisión 17,
    cambio (3) del 2026-12-21): las colas ya no necesitan el paso fino; el test mide como solas las dos cuñas que aún lo
    necesitan, la púa de la muestra 936 y la caverna con la traza de J3 limitada.]
- [x] **T45** `_Exact` con memorias y `prime`; `_exact_all` en `place` — decisión 48 (3)
  - Hecho cuando: `test_scaling_positions.py::test_decision48_place_gives_the_same_wedges_…` da lo mismo (lo decidido igual,
    los números a 1e-9) con las dos pasadas y de uno en uno en tres variantes del tutorial de escalado y un túnel circular
    de 40 vértices.
- [x] **T46** La búsqueda sin las partes que no alcanza (`_Curved.layout`); `_first_hit` de una vez — decisión 48 (4, 5)
  - Hecho cuando: `test_scaling_positions.py::test_decision48_the_search_without_the_parts_…` (lo mismo a 1e-9, de una en
    una y muchas a la vez, y quita partes); las cuñas del determinista, bit a bit.
- [x] **T47** El sostenimiento con el bloque ya medido; las muestras sin caras; los bloques del grupo de ~1 s — decisión
  48 (6, 7, 8)
  - Hecho cuando: `test_wedge_measures_batch.py::test_decision48_the_support_reads_…` (las mismas cargas, ninguna llamada
    más al núcleo); `test_probabilistic_engine.py::test_decision48_the_samples_are_computed_without_the_faces_…` (ninguna
    cara hecha, el mismo resultado) y `::test_decision48_a_block_of_the_group_…` (4, 3, 2, 1; con 3 procesos y bloques de
    una muestra, el resultado de uno).
- [x] **T48** Cuánto falta (`processes.Remaining`), sus mensajes y su español — decisión 48 (9)
  - Hecho cuando: `test_processes.py::test_decision48_the_time_left_…` (nada antes de dos bloques, segundos o minutos,
    uno por segundo como mucho, nada más al acabar), `test_probabilistic_engine.py::test_decision48_rf2_…` (el motor lo
    dice con el grupo) y `test_calculation_notice.py::test_decision48_rf2_…` (en español bajo la barra; la ventana lo
    oye).
- [x] **T49** Las llamadas al núcleo de una muestra contadas; la petición a OGR-CoreBlock; spec y roadmap — decisión 48
  - Hecho cuando: `test_wedge_measures_batch.py::test_decision48_a_sample_makes_a_fifth_fewer_calls_…` (727 → 444 y 463 →
    341 llamadas, con cota de 0,8 veces las de antes) y la regla 9 en verde.
- [x] **T50** Validación del cambio — decisión 48
  - Hecho cuando: la suite entera pasa (o solo tiempos, explicados), los resultados de antes iguales (decisión 48, 1) y
    los tiempos de antes y después escritos.

Validación del cambio (2) del 2026-12-20 (decisión 48), el 2026-12-21: suite entera (sin `--dev-core`, en paralelo, CPU
al 1 % antes de empezar): **Passed 1269, Failed 2**, los dos de tiempos y ajenos al cambio: `test_scaling_timing.py`
(el tutorial de inicio escalado por una traza: 1468 ms con límite de 1000; con el código de antes y el de después en el
mismo equipo, 1811/1850 frente a 1628/1783 ms) y `test_views_timing.py` (0,40–0,42 s con límite de 0,4; con el código de
antes falla igual, 0,41–0,44 s, y con el de después pasa solo). Doce tests nuevos.

- **El mismo resultado** (decisión 48, 1): el probabilístico de los tutoriales de la referencia del probabilístico, de
  importación de juntas, de sostenimiento probabilístico y de combinaciones avanzadas (semilla fija, 3 a 32 muestras) y
  `compute_wedges(positions=True)` de esos cuatro y de los 21 proyectos de la revisión, guardados antes del cambio: 48 de
  54 iguales bit a bit (todas las cuñas del determinista); en los otros 6 (posiciones y un probabilístico) la mayor
  diferencia relativa es 4,4e-16, y nada de lo que se decide cambia.
- **Tiempo por muestra en un proceso** (alternando el código de antes y el de después, dos veces cada uno, CPU < 7 %):

  | Tutorial de la referencia | Antes | Después | Menos |
  |---|---|---|---|
  | Sostenimiento probabilístico (15 tramos) | 3,87 s | 2,67 s | 31 % |
  | Combinaciones avanzadas (17 tramos, 4 ternas) | 3,89 s | 2,90 s | 25 % |
  | Importación de juntas (85 tramos) | 18,8 s | 14,0 s | 26 % |
  | Probabilístico, sin escalado | 72–82 ms | 70 ms | — |

- **Con el grupo de procesos** (31 procesos, las muestras del tutorial, antes y después seguidos):

  | Tutorial de la referencia | Muestras | Antes | Después | Menos |
  |---|---|---|---|---|
  | Probabilístico, sin escalado | 1000 | 7,8 s | 7,6 s | — |
  | Combinaciones avanzadas | 4000 | 708,9 s | 532,9 s | 25 % |
  | Importación de juntas | 1000 | 958,9 s | 699,2 s | 27 % |
  | Sostenimiento probabilístico | 10 000 | 1735,7 s | 1189,9 s | 31 % |

  La búsqueda en la cara sigue siendo el 55–65 % de una muestra con escalado, y la mitad de cada una de sus llamadas es
  el coste fijo del núcleo: lo que queda está pedido a OGR-CoreBlock (decisión 48, 10).

## Cambio del 2026-12-21 (decisión 49; R01-25 de la Revisión 01)

- [x] **T51** La línea bajo «Use Random Bolt Offset» y su español — decisión 49 (2)
  - Hecho cuando: `test_probabilistic_window.py::test_decision49_rf7_…` (sin mallas, con bulones sueltos y mallas de
    frente no sale; con una malla de perímetro puesta con el diálogo abierto sale al volver a él; desaparece al marcar y
    no sale al abrir con la casilla guardada marcada) y `test_i18n.py`.
- [x] **T52** La descripción de `random_bolt_offset` en el catálogo y el test de contrato del MCP — decisión 49 (3)
  - Hecho cuando: `test_automation_adoption.py` en verde con el texto nuevo comprobado.
- [x] **T53** Spec, plan y roadmap — decisión 49
  - Hecho cuando: la regla 9 en verde.
- [x] **T54** Validación del cambio — decisión 49 (1)
  - Hecho cuando: la suite entera pasa (o solo tiempos, explicados) y la comparación con la referencia está escrita.

Validación del cambio del 2026-12-21 (decisión 49): suite entera (sin `--dev-core`, en paralelo): **Passed 1269,
Failed 3**, los tres de tiempos y ajenos al cambio (`test_scaling_timing.py` ×2 y `test_views_timing.py`, con otra
suite corriendo en el equipo; corridos solos, alternando el código de antes y el de después, fallan igual: 1697/1763
frente a 1800/1703 ms, 11,2 frente a 10,3/11,6 ms por cuña, 0,45–0,49 frente a 0,44–0,50 s). Un test nuevo.

- **El desfase, con la referencia** (decisión 49, 1): las 3000 primeras muestras de sus tres corridas del tutorial de
  sostenimiento probabilístico, con las mismas entradas por muestra. Con su regla de colocación, la corrida con posición
  y desfase da FS 0 en el 34,9 % frente al 34,8 % (1045 muestras en los dos, 1 solo aquí) y la presión máxima por
  muestra a −0,005 ± 0,013 kPa (0,4 errores típicos): el desfase es el mismo, muestra a muestra. Solo desfase: −0,6
  puntos de FS 0 y −0,070 ± 0,020 kPa, la posición de las cuñas más pequeñas respecto a los bulones (ya conocida). Solo
  posición, con desfase fijo 0: FS 0 en ninguno de los dos y +0,208 ± 0,036 kPa; el ápice de toda cuña de perímetro
  está en z = 0 y una fila de bulones pasa por ese plano, donde moverla milímetros cambia si sujeta una cuña pequeña (FS
  50,2 con la fila en z = 0 y 0,210 con 0,05 m en una muestra). Con la regla entregada (decisión 46, punto 14), en
  ninguna de las 6000 muestras con posición sale menos presión, más FS o un FS 0 perdido: +21,4 % y +16,3 % de presión
  media.
- **La línea del diálogo** (decisión 49, 2): `test_probabilistic_window.py::test_decision49_rf7_…`; leída en inglés y
  español, claro y oscuro (capturas offscreen de la revisión).
- **Para la propietaria** (regla 6): una malla con su desfase por defecto (0) deja una fila de bulones en el plano del
  ápice de todas las cuñas de perímetro, donde el resultado depende de milímetros; no se cambia aquí.
