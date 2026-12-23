# Tareas 005 — Cuñas de perímetro y de frente

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca `[x]` al terminarla con la
suite en verde. Una tarea cada vez. Plan aprobado el 2026-12-08 (la propietaria pidió seguir hasta
completar la spec).

**Preparación**

- [x] **T1** Petición a OGR-CoreBlock (partes convexas en lote), roadmap («en curso»), nota en la spec
  010 (recibe la longitud finita) y datos de contraste en `tests/_reference.py` (sección del Tutorial 04,
  tablas por lotes de los tutoriales 01 y 04, solo números). — RNF, decisión 1
  - Hecho cuando: el prompt está en `../../Promps/`, el roadmap dice «en curso» y la suite pasa con los
    datos nuevos.

**Núcleo (sin Qt)**

- [x] **T2** `core/wedges/perimeter.py`: aristas de la pirámide de un código, cono proyectado,
  prismáticas, vértice por los dos lados, región 2D (cadena cercana, entrantes) y su triangulación. —
  RF-1, RF-2, RF-3, RF-4, RF-5
  - Hecho cuando: `test_wedges_perimeter.py` da el vértice del manual §7 a 1e-12, dos códigos
    prismáticos con las juntas por defecto en túnel horizontal, la región con la entrante del Tutorial 01
    y una esquina más cerrada que el cono sin cuña.
- [x] **T3** Disposición de partes convexas y medidas con `geometry.block`: volumen, áreas, trazas,
  persistencias, área expuesta, tramos, longitud z, altura y ángulo de vértice. — RF-10, RF-11, RF-12
  - Hecho cuando: el manual §7 (3,375 m³, 5,5114 m²) y §9 (5,208 m³, 5,103 m²), V = A·h/3 y h = r·tan β
    a 1e-12, y la geometría de las cuñas 1, 3, 6 y 8 del Tutorial 01 a 1e-9.
- [x] **T4** `core/wedges/ends.py`: código de frente, triángulo máximo (programa lineal y poda de
  entrantes), cuña de frente. — RF-8, RF-9, RF-12
  - Hecho cuando: `test_wedges_ends.py` da el triángulo exacto en un cuadrado, uno que esquiva una
    entrante y las cuñas 9 y 10 del Tutorial 01 (≥ referencia, a 1e-4).
- [x] **T5** `core/wedges/compute.py`: equilibrio en lote, modos, fuerzas, presión, fuerza de corte,
  validez, nombres, sismo, tramos, críticas y `data`; sin sección y juntas paralelas. — RF-7, RF-10,
  RF-13 a RF-20, RF-23
  - Hecho cuando: `test_wedges_compute.py` da el Tutorial 01 entero (FS, fuerzas, modos, direcciones,
    presiones a 1e-9; frentes a 1e-4), 0,042 y 0,048 MPa con FS de diseño 1,5, la simetría del círculo y
    del giro de 180°, el pozo y las cuñas no válidas con su motivo.
- [x] **T6** Análisis «wedges» registrado y formato 5 (migración y `format_v5.ogrib`); los tests de la
  001 a la 004 que suponen ningún análisis registrado. — RF-21
  - Hecho cuando: el proyecto por defecto calcula sus cuñas, el v5 vuelve byte a byte, los v1–v4 abren
    con el análisis activo y el resultado se guarda y se lee.
- [x] **T7** Tutorial 04: las diez ternas (perímetro y frentes). — RNF
  - Hecho cuando: `test_wedges_reference04.py` pasa con las tolerancias de la spec.
- [x] **T8** `core/wedges/combinations.py`: todas las ternas con cancelar y progreso, ordenar por dos
  criterios, filtrar, la más desfavorable y CSV. — RF-27 a RF-29, RF-31, RF-32
  - Hecho cuando: `test_wedges_combinations.py` da cada fila igual a la terna sola, el orden y el filtro,
    la más desfavorable y el CSV, y un cancelar que para.

**API**

- [x] **T9** `api/ops/wedges.py`: `wedges_get`, `wedge_get`, `combinations_compute`. — RF-25, RF-27
  - Hecho cuando: `test_api_wedges.py` lee las cuñas del proyecto por defecto, una cuña por su número, el
    error de un número sin cuña y las filas del analizador.

**Ventana**

- [x] **T10** Colores y campos (`wedge_colours.py`, `wedge_fields.py`), panel «Wedges», crítico en la lista
  y en la barra de estado, acciones del menú e inventario. — RF-16, RF-17, RF-22, RF-23, RF-24
  - Hecho cuando: `test_wedges_panel.py` lista las cuñas del proyecto por defecto con su color y número,
    una no válida en gris con su motivo, «Estable» en vez de un número y la de menor FS destacada.
- [x] **T11** Ventana «Wedge Information» y «Filter Wedge Info...»: tabla completa con unidades,
  copiar, filtro compartido con el panel. — RF-19, RF-22
  - Hecho cuando: `test_wedge_info.py` da la tabla en kPa y en MPa, el texto copiado y un campo quitado
    del filtro que desaparece del panel y de la tabla.
- [x] **T12** Diálogo «Combination Analyzer»: deshabilitado con tres juntas, calcular en segundo plano,
  ordenar, filtrar, estereográfica, usar con deshacer, la más desfavorable, copiar y exportar CSV,
  desfasada si cambia el modelo. — RF-26 a RF-32
  - Hecho cuando: `test_combination_analyzer.py` lo prueba con cinco juntas y el gris con tres.
- [x] **T13** Textos en español (`i18n/es_wedges.py`) y rendimiento (`test_wedges_timing.py`). — RNF
  - Hecho cuando: el test de textos pasa y el de tiempos da < 600 ms con 200 vértices y < 100 ms con 40
    (decisión 2, corregida por la propietaria el 2026-12-08).

- [x] **T14** Validación final — todos los RF
  - Hecho cuando: cada RF tiene su test en verde, la lista UX de la spec está marcada y la suite entera
    pasa.

- [x] **T15** Los avisos del panel en una zona con desplazamiento, alineados arriba y sin sitio cuando no hay —
  RF-22 (decisión 11)
  - Hecho cuando: `test_wedges_panel.py::test_decision11_…` en verde (en rojo antes del cambio: la etiqueta con
    63 px de los 89 que necesita).
- [x] **T16** Validación de la corrección — RF-22
  - Hecho cuando: la suite entera pasa y «Validación» dice la corrección.

Cambio del 2026-12-17 (decisiones 12 y 13):

- [x] **T17** El ángulo de Barton-Bandis limitado a 70° en el equilibrio, en el de las tensiones in situ y en el
  editor, y las juntas en las que actúa en los datos de la cuña — decisión 12
  - Hecho cuando: `test_barton_bandis_limit.py` da `V02` y `W32` a 1e-4 del programa de referencia (en rojo antes:
    13,76 frente a 4,80) y τ(σn) continua y no decreciente de 0 a JCS.
- [x] **T18** El panel y la tabla de información de cuñas dicen el tope, en inglés y en español — decisión 12, B11
  - Hecho cuando: `test_barton_bandis_limit.py::test_decision12_the_panel_…` en verde y el test de textos pasa.
- [x] **T19** El coeficiente de la presión de agua de la norma multiplica el agua antes del equilibrio — decisión 13
  - Hecho cuando: `test_design_water.py` da `N14` y `N16` a 1e-3 del programa de referencia (en rojo antes: 12,24
    frente a 10,24), nada cambia sin norma o con 1, y cada coeficiente que el programa usa mueve un resultado.
- [x] **T20** Validación del cambio — decisiones 12 y 13
  - Hecho cuando: la suite entera pasa y «Validación» dice el cambio.
- [x] **T21** Los números de la referencia del ejemplo de dos túneles que se cruzan y de las veinte cuñas de frente del
  tutorial de orientaciones, y sus tests en rojo — decisión 14, RF-8
  - Hecho cuando: `test_wedges_recesses.py` falla con el código anterior (117,49 frente a 232,82 m²).
- [x] **T22** La búsqueda exacta del triángulo de frente (`ends.search_face`) — decisión 14, RF-8
  - Hecho cuando: `test_wedges_recesses.py` en verde; `test_wedges_ends.py` (el oráculo de contactos a 1e-6 en
    secciones al azar, en rojo con el código anterior en 12 de 24) y `test_wedges_reference04.py` en verde.
- [x] **T23** El tope y su nota (`wedge.end_search_stopped`), en inglés y español — decisión 14
  - Hecho cuando: con un tope de 3 programas la cuña [9] lleva la nota con el %, y la cota no es menor que el óptimo.
- [x] **T24** La huella de una sección no convexa (`end_face_search`) — decisión 14, RF-21; spec 001, RF-12
  - Hecho cuando: un resultado con la huella de antes sale desfasado; una sección convexa no cambia de huella.
- [x] **T25** Tiempo y validación del cambio — decisión 14
  - Hecho cuando: las cuñas del ejemplo de los túneles en menos de 400 ms; la suite entera pasa y «Validación» dice
    el cambio.

Cambio del 2026-12-19 (decisión 15):

- [x] **T26** El tope con las tensiones in situ: la solución cerrada del tensor hidrostático y el tutorial de tensiones
  con juntas rugosas (`test_barton_bandis_limit.py`) — decisión 15
  - Hecho cuando: los dos tests en verde y en rojo con el tope quitado de `stressed_equilibrium`.
- [x] **T27** Validación del cambio — decisión 15
  - Hecho cuando: la suite entera pasa y «Validación» dice el cambio.

Cambio del 2026-12-20 (decisión 16):

- [x] **T28** El barrido de orientaciones, el probabilístico y la automatización de `N14` contra el programa de
  referencia (`test_design_water.py`) — decisión 16
  - Hecho cuando: los tres en verde y en rojo con `design_water_force` quitado de `_equilibrium`.
- [x] **T29** La equivalencia γw·u en el tutorial de tensiones con agua, con γw 1,3 y 0,7 y con el contorno drenado —
  decisión 16
  - Hecho cuando: en verde, con las tensiones in situ gobernando en alguna cuña, y en rojo con el coeficiente quitado
    del camino de las tensiones in situ.
- [x] **T30** La huella: `WATER_DESIGN` en la parte de análisis cuando el coeficiente del agua no es 1 — decisión 16;
  spec 001, RF-12
  - Hecho cuando: un resultado con la huella de antes sale desfasado (también el probabilístico y el barrido); sin
    norma, con una predefinida o con el coeficiente a 1, la huella no cambia.
- [x] **T31** Validación del cambio — decisión 16
  - Hecho cuando: la suite entera pasa y «Validación» dice el cambio.

Cambio (2) del 2026-12-20 (decisión 17, R01-03 de la Revisión 01):

- [x] **T32** Los casos de la referencia (las colas, la caverna, la muestra 936) y sus tests en rojo
  (`test_wedges_thin_parts.py`) — decisión 17
  - Hecho cuando: fallan por lo que dice la revisión (42,6 m, traza 0, `no_room`).
- [x] **T33** `measures` asienta la cuña (`FINE_TOL`, diagnóstico parte a parte, `THIN_SHARE`) — decisión 17, RF-10,
  RF-11, RF-17
  - Hecho cuando: los ocho casos de colas dan la longitud z, las trazas y las persistencias de la referencia a 1e-3.
- [x] **T34** La traza sobre el contorno de la excavación — decisión 17, RF-11
  - Hecho cuando: la caverna da 4,951 y 5,611 m, también con la junta girada ±0,001° y ±1e-6°.
- [x] **T35** Los motivos, la nota y la cuña medida en `compute.py`, `scaling.py` y `support.py` — decisión 17, RF-17
  - Hecho cuando: la muestra 936 se forma con su volumen, su FS y la nota; el límite de traza escala las cuñas de la
    caverna como la junta girada; los mensajes en inglés y español.
- [x] **T36** La huella (`WEDGE_MEASURE`) y el Tutorial 04 sin exenciones — decisión 17
  - Hecho cuando: las 51 cuñas de perímetro del Tutorial 04 a 1e-9 en volumen y 1e-6 en longitud z.
- [x] **T37** Validación del cambio — decisión 17
  - Hecho cuando: la suite entera pasa y «Validación» dice el cambio.

Cambio (3) del 2026-12-20 (decisión 18, R01-07 de la Revisión 01):

- [x] **T38** La lista como tabla (`gui/wedges_panel.py`, el menú contextual en `scaling_window.py`) y los tests que
  leían su texto — RF-22, RF-23 (decisión 18)
  - Hecho cuando: cabeceras cortas con unidad, celdas sin unidad, la línea de palabras y avisos, crítico en negrita y no
    válido en gris; sin desplazamiento lateral con los datos de partida en inglés y español; los tests de las specs
    005 a 010 que leían la lista, en verde con el mismo contenido.
- [x] **T39** Los códigos y frentes sin cuña plegados y la zona de avisos con tope — RF-22 (decisión 18)
  - Hecho cuando: cerrado por defecto con su recuento, se abre y sigue abierto tras recalcular; los demás avisos a la
    vista; la zona no pasa de seis líneas y se lee desde la primera.
- [x] **T40** Validación del cambio — decisión 18
  - Hecho cuando: la suite entera pasa y «Validación» dice el cambio.

Cambio del 2026-12-21 (decisión 19, R01-04 de la Revisión 01; el dato es de la spec 003, decisión 20):

- [x] **T41** El motivo `wedge.negligible` en `_equilibrium`, antes del equilibrio y del tamaño mínimo — RF-17
  (decisión 19)
  - Hecho cuando: las nueve cuñas que la referencia no da no son válidas con ese motivo y las tres menores que da
    siguen con su volumen a 1e-6; el umbral mueve el número (regla 7); el modelo a 1:100 con el umbral bajado da las
    mismas cuñas; la cuña escalada por debajo; el tamaño mínimo se suma.
- [x] **T42** El barrido del tutorial de orientaciones con las 14 filas de su captura (spec 013, decisión 39) — RF-17
  - Hecho cuando: `test_orientation_timing.py` afirma las 14 filas en su orden.
- [x] **T43** Validación del cambio — decisión 19
  - Hecho cuando: la suite entera pasa y «Validación» dice el cambio.

Cambio (2) del 2026-12-21 (decisión 20, R01-06 de la Revisión 01; la escalada es de la spec 010, decisión 32, y la fila
del informe de la 014, decisión 41):

- [x] **T44** `core/wedges/position.py`: el recorrido de una cara de frente (`end_slide`, convexa y con entrantes) — RF-8
  (decisión 20)
  - Hecho cuando: entre dos hastiales, el de la geometría a mano; en una esquina, ninguno; con entrantes, el medio dentro y
    fuera pasados los límites.
- [x] **T45** La cara en el medio y `Wedge.position_range` — RF-8 (decisión 20)
  - Hecho cuando: en un rectángulo las dos cuñas de frente quedan simétricas respecto de su centro y en el medio de su
    recorrido; el tutorial de truncamiento da los FS y presiones de la referencia a 1e-3.
- [x] **T46** El aviso de los bulones sueltos (`position_bolts`) — decisión 20
  - Hecho cuando: un bulón suelto en el recorrido lo enciende aunque no cruce la cuña donde se da, y fuera no (regla 7).
- [x] **T47** La huella (`wedge_position`) y los textos del panel y de «Wedge Information», en inglés y español, m y ft —
  decisión 20
  - Hecho cuando: un resultado guardado antes sale desfasado; los textos, en `test_wedge_position.py` y `test_i18n.py`.
- [x] **T48** Validación del cambio — decisión 20
  - Hecho cuando: la suite entera pasa; ninguna cuña de posición única de los lotes de la revisión cambia.

Cambio (3) del 2026-12-21 (decisión 17, corregida; OGR-CoreBlock `v0.1.23`, fijada la `v0.1.24`: spec 001, decisión 60):

- [x] **T49** Las colas con la tolerancia por defecto; el paso fino como red de seguridad — RF-10, RF-11, RF-17
  (decisión 17)
  - Hecho cuando: `test_wedges_thin_parts.py` comprueba que las ocho colas se miden con `REL_TOL` sin dejar nada fuera
    y siguen dando la referencia; la púa de la muestra 936 sigue fuera con el paso fino; el test de la decisión 46 de
    la spec 012 da los segmentos 8 a 12 del techo escalado.

Cambio del 2026-12-22 (decisión 21; Revisión 01, R01-10):

- [x] **T50** Los diez colores (`gui/wedge_colours.py`) y el contorno a 3:1 en los diseñadores — RF-24 (decisión 21)
  - Hecho cuando: `test_view3d_labels.py::test_decision21_…` (dos) en verde; en rojo con la paleta de antes.
- [x] **T51** Validación del cambio — decisión 21
  - Hecho cuando: la suite entera pasa.

## Cambio del 2026-12-23 (decisiones 22 y 23; R01-12 de la Revisión 01)

- [x] **T52** La huella de la lista y las columnas de los criterios a la vista — RF-28, RF-32 (decisión 22)
  - Hecho cuando: `test_analyzer_and_charts_r01_12.py::test_decision22_…` (tres) en verde.
- [x] **T53** Una fila por terna, en el núcleo, la API y la ventana — RF-29 (decisión 23)
  - Hecho cuando: `::test_decision23_…` (dos) da las diez filas de la referencia.
- [x] **T54** El resumen de las filas a la vista y las ternas sin cuña — RF-31 (decisión 23)
  - Hecho cuando: `::test_rf31_…` y `::test_two_parallel_joints_…` en verde.
- [x] **T55** Validación del cambio — decisiones 22 y 23
  - Hecho cuando: la suite entera pasa (o solo tiempos, explicados).

Todos los RF de la spec aparecen en alguna tarea salvo RF-6, que pasa a la spec 010 (decisión 1).
Desviación del plan: el bloque de OGR-CoreBlock y sus medidas quedaron en `core/wedges/solid.py` (las
comparten las cuñas de perímetro y de frente), anotado en el plan.

## Cambio (2) del 2026-12-23 (decisión 24; R01-14 de la Revisión 01)

- [x] **T56** Lo que el nombre del dato no dice (`Field.tip`) y dónde se enseña — RF-12 (decisión 24)
  - Hecho cuando: `test_apex_angle_r01_14.py::test_decision24_…` (dos) en verde.
- [x] **T57** Validación del cambio — decisión 24

## Cambio (3) del 2026-12-23 (decisión 25; R01-37 de la Revisión 01)

- [x] **T58** El ángulo de cada cuña (`perimeter.apex_angle`) y su huella — RF-12 (decisión 25)
  - Hecho cuando: `test_wedges_reference04.py` compara el ángulo de todas las cuñas y `test_apex_angle.py` está en verde.
- [x] **T59** El dato emergente con la definición nueva — RF-12
- [x] **T60** Validación del cambio — decisión 25

## Cambio (4) del 2026-12-23 (decisión 26; R01-15 de la Revisión 01)

- [x] **T61** La normal de una junta que no está en contacto — RF-11 (decisión 26)
  - Hecho cuando: `test_falling_with_support.py::test_decision26_a_joint_the_support_parts_has_no_normal_force` en verde.
- [x] **T62** El modo del FS que manda, con su dirección, sus fuerzas, sus bulones y su huella — RF-15 (decisión 26)
  - Hecho cuando: el resto de `test_falling_with_support.py` en verde.
- [x] **T63** Validación del cambio — decisión 26

## Cambio (5) del 2026-12-23 (decisión 27; R01-24 de la Revisión 01)

- [x] **T64** Los coeficientes del peso y del agua y las notas del resultado — RF-10, RF-11 (decisión 27)
  - Hecho cuando: peso × coeficiente y agua × coeficiente dan los del programa de referencia; sin norma no hay nota.
- [x] **T65** El panel, «Wedge Information», su filtro, la automatización, el analizador y los lotes — decisión 27
- [x] **T66** Validación del cambio — decisión 27

## Validación (2026-12-08)

Dependencias duras comprobadas otra vez contra la etiqueta fijada (`v0.1.1`, sin `--dev-core`): C-004, C-005 y
C-006 «Hecho»; I-002, I-003 e I-004 en `spec/completed/`. Suite entera: **446 pasados, 0 fallos, 0 omitidos**,
en serie (`--serial`) y en paralelo, con los 6 de tiempos al final (cuñas de 200 vértices < 600 ms y de 40 <
100 ms en un Python propio). La regla 9 y la cabecera SPDX, comprobadas también sobre los ficheros nuevos aún
sin versionar.

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1 | `test_wedges_solid` (manual §7 y §9, techo plano), `test_wedges_compute` (Tutorial 01 a 1e-9), `test_wedges_reference04` | verde |
| RF-2 | `test_wedges_perimeter` (vértice del §7 a 1e-12), `test_wedges_solid`, `test_wedges_reference04` (altura de vértice a 1e-9 en las 10 ternas) | verde |
| RF-3 | `test_wedges_perimeter` (código, dos prismáticas complementarias, esquina sin cuña), `test_wedges_compute` (códigos no formados), `test_wedges_panel` (el motivo en el panel) | verde |
| RF-4 | `test_wedges_compute` (vértices de perímetro en z = 0; frentes a cada lado) | verde |
| RF-5 | `test_wedges_perimeter` (la solera escalonada y su entrante), `test_wedges_solid` y `test_wedges_compute` (cuña 1 del Tutorial 01) | verde |
| RF-6 | pasa a la spec 010 (decisión 1), anotado en su spec | — |
| RF-7 | `test_wedges_compute` (nombres del Tutorial 01, giro de 180°, pozo) | verde |
| RF-8 | `test_wedges_ends` (código de cada frente, triángulo exacto, entrante esquivada, Tutorial 01), `test_wedges_reference04` (20 cuñas de frente) | verde |
| RF-9 | `test_wedges_ends` (longitud z nula), `test_wedges_compute` (códigos 011 y 100 de 9 y 10) | verde |
| RF-10 | `test_wedges_compute` (todos los campos del Tutorial 01), `test_wedge_info` (tabla) | verde |
| RF-11 | `test_wedges_solid` (áreas, persistencias, trazas a 1e-9), `test_wedges_compute` (fuerzas normales y resistencias) | verde |
| RF-12 | `test_wedges_perimeter` (ángulo de vértice 79,1066°), `test_wedges_solid` y `test_wedges_ends` (alturas) | verde |
| RF-13 | `test_wedges_compute` (FS, fuerzas, modos y presión del Tutorial 01; sismo) | verde |
| RF-14 | `test_wedges_compute` (presiones a 1e-9; 0,042 y 0,048 MPa con FS de diseño 1,5, pasiva) | verde |
| RF-15 | `test_wedges_compute` (modos y juntas), `test_wedge_info` (texto del modo) | verde |
| RF-16 | `test_wedges_compute` (FS infinito; nunca la crítica), `test_wedges_panel` y `test_wedge_info` («Stable»/«Estable») | verde |
| RF-17 | `test_wedges_compute` y `test_wedges_panel` (tamaño mínimo: gris con motivo) | verde |
| RF-18 | `test_wedges_compute` (juntas paralelas, sin sección) | verde |
| RF-19 | `test_wedges_compute` (coeficiente y dirección; dirección de deslizamiento), `test_wedges_panel` (texto bajo la lista) | verde |
| RF-20 | `test_wedges_compute` (tramos del Tutorial 01) | verde |
| RF-21 | `test_wedges_analysis` (registro, guardar y leer, v5 byte a byte, v4 convertido), tests de formato de las specs 001–004 | verde |
| RF-22 | `test_wedges_panel`, `test_wedge_info` (tabla, unidades kPa/MPa, copiar, filtro compartido) | verde |
| RF-23 | `test_wedges_compute` (críticas), `test_wedges_panel` (negrita, marca y barra de estado) | verde |
| RF-24 | `test_wedges_panel` (diez colores distintos, el del icono), `test_wedge_info` (cabeceras) | verde |
| RF-25 | `test_api_wedges` (`wedges_get`, `wedge_get`, rechazo sin calcular, número sin cuña) | verde |
| RF-26 | `test_combination_analyzer` (gris con motivo con tres juntas), `test_joints_window` (menú) | verde |
| RF-27 | `test_wedges_combinations` (cada fila igual a su terna sola; cancelar), `test_api_wedges`, `test_combination_analyzer` | verde |
| RF-28 | `test_combination_analyzer`, `test_api_wedges` (columnas) | verde |
| RF-29 | `test_wedges_combinations` (dos criterios, filtros), `test_combination_analyzer` | verde |
| RF-30 | `test_combination_analyzer` (estereográfica, usar con deshacer) | verde |
| RF-31 | `test_wedges_combinations`, `test_combination_analyzer` | verde |
| RF-32 | `test_combination_analyzer` (copiar, CSV, desfasada) | verde |

Validación numérica: Tutorial 01 (cuñas 1, 3, 6, 8 a 1e-9; 9 y 10 a 1e-4, iguales o mayores), Tutorial 04 (diez
ternas), manual de teoría §7 y §9, analíticas y simetrías: en verde con las tolerancias de la spec.

Lista UX, mirando capturas offscreen (`QT_QPA_FONTDIR=C:/Windows/Fonts`) en inglés y español, tema claro y
oscuro, a 1366×768: la ventana con el panel de cuñas del Tutorial 01, «Información de cuñas», «Filtrar datos de
cuñas» y el analizador con cinco juntas. Todas las casillas cumplen. En la validación se encontró y corrigió
un fallo propio: un triángulo de frente de tamaño nulo en una rama de la poda dividía por cero.

**Veredicto: completa.** La propietaria dio por buenas las capturas y las decisiones de la reevaluación el
2026-12-08 y la spec pasó a `spec/completed/`.

Corrección del 2026-12-13 (T15, T16; spec, decisión 11), con la `v0.1.5` fijada: `test_wedges_panel.py::test_decision11_…`
falló antes del cambio («the notes are cut»: 63 px de los 89 que necesitan los dos avisos a 1500×950) y pasa después; en
la misma ventana la lista recibe 88 px y la zona de avisos 68, con su barra de desplazamiento. Las capturas del README,
rehechas en inglés y español, muestran los avisos desde su primera línea. Suite entera: **Passed: 1061  Failed: 1**, en
paralelo, sin `--dev-core`. El fallo es `test_scaling_timing.py::test_the_quick_start_tutorial_scaled_by_a_trace_takes_less_than_600_ms`
(unos 820 ms en cuatro repeticiones con la máquina en reposo, también en `a8b3dd6`, antes de esta corrección, que solo
toca el panel): anomalía avisada a la propietaria (regla 6), no de esta corrección.

Investigado el mismo día a petición de la propietaria: el caso del test, medido como él (su Python, la mejor de tres) e
intercalando el núcleo instalado y los árboles de las etiquetas `v0.1.2`, `v0.1.4`, `v0.1.5` y `v0.1.6` por
`PYTHONPATH`, da entre 466 y 506 ms con todos (tres rondas): ni el núcleo ni este repositorio lo han hecho más lento
desde la validación de la 010 (~410 ms). Los 820 ms eran la carga de la máquina (unos 130 procesos de Python de otras
sesiones). Repetida la suite con la máquina más libre (CPU 15 % ocupada): **Passed: 1062  Failed: 0**, en paralelo, sin
`--dev-core`. T16 cerrada.

Cambio del 2026-12-17 (T17 a T20; spec, decisiones 12 y 13), con la `v0.1.14` fijada y sin `--dev-core`:
`test_barton_bandis_limit.py` da las cuñas válidas de `V02` y `W32` a 1e-4 del programa de referencia (medido: 1e-13 y
5e-6) (en rojo antes:
13,76 y 12,81 frente a 4,796 en `V02`; 1,658 frente a 1,586 en `W32`), τ(σn) continua y no decreciente de 1e-3 kPa a
JCS, y el tope dicho en el panel, en la tabla y en el editor, en inglés y en español. `test_design_water.py` da `N14` y
`N16` a 1e-3 (medido: 1e-6 y 3e-10; en rojo antes: 12,24 frente a 10,24), nada cambia sin norma o con el coeficiente 1, y los doce
coeficientes que el programa usa mueven un resultado. Suite entera: **Passed: 1082  Failed: 0**, en paralelo, con los
20 tests de tiempos. Fuera de este cambio: la presión necesaria de las cuñas de frente de `N16` (decisión 13).

Cambio del 2026-12-18 (T21 a T25; spec, decisión 14), con la `v0.1.14` fijada y sin `--dev-core`:
`test_wedges_recesses.py` da las cuñas de frente del ejemplo de dos túneles que se cruzan ([9] 232,8614 m² y 1038,18 m³
frente a 232,8238 y 1037,93; en rojo antes: 117,49 m²) y las veinte del tutorial de orientaciones del túnel iguales o
mayores y a 1e-3, con FS a 1e-3 y el mismo modo. `test_wedges_ends.py`: el oráculo de contactos da la misma altura de
vértice a 1e-6 (medido: 1e-14) en 24 secciones al azar (el código anterior fallaba 12); el signo de las condiciones; el
triángulo dentro de una entrante; el tope de 3 programas con su nota. Huella: un resultado guardado antes en una sección
no convexa sale desfasado; una convexa no cambia de huella. Las cuñas del ejemplo de los túneles, en unos 105 ms
(límite 400). Los Tutoriales 01 y 04, como estaban. Suite entera, tres veces en paralelo con la máquina cargada (85
procesos de Python de otras sesiones): **Passed: 1106  Failed: 3** en la última; los tres son tests de tiempos: los dos
de `test_scaling_timing.py`, que fallan igual sin este cambio (`f13766c` en un árbol aparte: 971 y 1002 ms), y
`test_views_timing.py::test_the_3d_view_is_redrawn_…`, que pasa solo. En la segunda vuelta un proceso de
`test_mcp_server.py` se quedó parado 22 min en `test_rf8_rf10_rf3_…` (sin procesos hijos) y se terminó a mano; pasó en
la primera y la tercera vuelta y en ocho corridas sueltas: anomalía avisada a la propietaria (regla 6), sin relación
vista con este cambio.

Cambio del 2026-12-19 (T26 y T27; spec, decisión 15): `test_barton_bandis_limit.py` da, con el tensor hidrostático, J = p·A·tan 70°·cos θ con p = 200 kPa (78,0° sin limitar; las tres juntas marcadas) y p·A·tan 62,0°·cos θ con 2000 kPa (sin marcas), a 1e-9; en el tutorial de tensiones con juntas rugosas, ninguna junta pasa de N·tan 70° y las marcas son las del cálculo que gobierna. Los dos, en rojo con el tope quitado de `stressed_equilibrium`. Suite entera (en paralelo, sin `--dev-core`, con la `v0.1.14` fijada y 83 procesos de Python de otras sesiones): **Passed: 1128  Failed: 3**, los tres de tiempos y ajenos al cambio, que fallan igual en un árbol aparte con `9ce0afa` sin él (`test_scaling_timing.py`: el Tutorial 01 escalado por una traza, 2206–2271 ms con límite de 1000, y la cuña homotética, 10,0–13,9 ms con límite de 10; `test_views_timing.py`: 0,44–0,56 s con límite de 0,4). Conviene repetirlos con la máquina libre.

Cambio del 2026-12-20 (T28 a T31; spec, decisión 16), con la `v0.1.19` fijada y sin `--dev-core`: `test_design_water.py`
da los FS de `N14` (agua × 1,3) del programa de referencia por el barrido de orientaciones (en 45/0, el FS mínimo
0,39971 de [9]; 0,43794 con el coeficiente a 1), por cada muestra del probabilístico con la presión de agua casi fija
(los dos frentes y la [6]) y por la automatización (las cinco cuñas válidas), a 1e-3 (medido: 1e-6); los tres, en rojo con
`design_water_force` quitado de `_equilibrium`. La equivalencia γw·u (γw 1,3 y 0,7, agua constante) y γw·γ (agua por cota
con el contorno drenado), a 1e-9 en el tutorial de tensiones con las tensiones in situ gobernando; en rojo con el
coeficiente quitado del camino de las tensiones in situ (FS con tensiones 1,3272 frente a 1,3240 en [1]). La huella: un
resultado con la de antes sale desfasado (también el probabilístico y el barrido); sin norma, con las seis predefinidas o
con el coeficiente a 1, la misma huella que antes. Suite entera (en paralelo, con ~100 procesos de Python de otras
sesiones): **Passed: 1175  Failed: 4**, los cuatro de tiempos y ajenos al cambio, que fallan igual en un árbol aparte con
`7720a42` sin él, medidos a la vez dos veces cada uno (`test_scaling_timing.py`: el Tutorial 01 escalado por una traza,
2398–2570 ms con límite de 1000, y la cuña homotética, 12,1–14,4 ms con límite de 10; `test_views_timing.py`: 0,50–0,60 s
con límite de 0,4; `test_wedges_timing.py`, 40 vértices: 110–120 ms con límite de 100). Son los mismos de las
validaciones del 2026-12-18 y 2026-12-19; conviene repetirlos con la máquina libre. Los tests de la regla 9 y de la
cabecera SPDX, en verde.

Cambio (2) del 2026-12-20 (T32 a T37; spec, decisión 17), con la `v0.1.19` fijada y sin `--dev-core`:
`test_wedges_thin_parts.py` da los ocho casos de colas del programa de referencia (longitud z, trazas y persistencias a
1e-3, medido 1e-12; antes, errores de hasta 0,88), las trazas de J3 de la caverna a 1e-9 (antes 0) y su límite al girar la
junta, el límite de traza de 2 m de J3 actuando en sus cuatro cuñas como con la junta girada, la muestra 936 formada con el
volumen y el FS de la referencia y la nota de la parte dejada fuera, y los motivos nuevos en inglés y español. El test del
Tutorial 04 sin la exención de la decisión 6 (c): las 51 cuñas de perímetro a 1e-9 en volumen y 1e-6 en longitud z.
`test_scaling_largest.py::test_decision31_next_to_a_jump_…` afirmaba un salto de la traza que era una parte perdida: pasa
a afirmar lo medido (la cuña de debajo no cumplía; la mayor que cumple, 9,5759 m³, en su límite). Suite entera (en
paralelo, con ~150 procesos de Python de otras sesiones): **Passed: 1198  Failed: 4**, tres de tiempos por la carga
(`test_scaling_timing.py` ×2 y `test_views_timing.py`, los de las validaciones anteriores; medidos antes y después en el
mismo proceso, sin diferencia sistemática) y `test_mcp_server.py::<process>`, que se quedó girando más de 25 min y se paró
a mano: la anomalía ya avisada el 2026-12-18; sus cinco tests pasan solos y pasaron en la corrida anterior. Los tests de la
regla 9 y de la cabecera SPDX, en verde. Detalle en `R01-03_tasks.md` de la revisión.

Cambio (3) del 2026-12-20 (T38 a T40; spec, decisión 18), con la `v0.1.19` fijada y sin `--dev-core`:
`test_wedges_panel.py` da los cinco datos de cada cuña del Tutorial 01 sin desplazamiento lateral en la columna más
estrecha, en inglés y en español (FS, peso y presión en columnas con la unidad en la cabecera; el modo en la línea de
debajo; un nombre largo se parte y su fila lo mide), el crítico en negrita con su marca, la no válida en gris con su
motivo, los códigos y los frentes sin cuña plegados con su recuento (cerrados al abrir, abiertos tras recalcular si el
usuario los abrió) y la zona de avisos con su tope de seis líneas. Los tests de las specs 005 a 010 que leían el texto
de la lista leen el mismo contenido en la tabla. Medido en la ventana real (letra de Windows, 1920×1009): la lista pasa
de 56 px y ninguna cuña entera a las seis enteras del Tutorial 01 en todas las vistas (el alto, decisión 56 de la spec
011). Suite entera (en paralelo, con ~135 procesos de Python de otras sesiones): **Passed: 1225  Failed: 3**, los tres de
tiempos y ajenos al cambio (`test_scaling_timing.py` ×2, `test_views_timing.py`), que fallan igual sin el cambio medidos
a la vez (detalle en `R01-07_tasks.md` de la revisión). Los tests de la regla 9 y de la cabecera SPDX, en verde.

Cambio del 2026-12-21 (T41 a T43; spec, decisión 19; el dato, spec 003, decisión 20), con la `v0.1.19` fijada y sin
`--dev-core`: `test_negligible_wedges.py` da no válidas con `wedge.negligible` las nueve cuñas de menos de 1e-4 m³ que el
programa de referencia no da en sus dos modelos de combinaciones y deja las tres menores que da con su volumen a 1e-6;
el umbral mueve el número (regla 7); el modelo de inicio a 1:100 no tiene cuñas con 1e-4 m³ y con 1e-10 tiene las mismas,
de volumen × 1e-6 y con el mismo modo y FS; una cuña escalada a 5e-5 m³ queda no válida hasta bajar el umbral; el
tamaño mínimo se suma. `test_orientation_timing.py` afirma ahora las 14 filas de la captura de la presión mínima del
tutorial de orientaciones (spec 013, decisión 39). Contra la referencia, cuña a cuña y muestra a muestra: decisión 19.
Suite entera (en paralelo): **Passed: 1291  Failed: 3**, los tres de tiempos de las validaciones anteriores
(`test_scaling_timing.py` ×2, `test_views_timing.py`), que fallan igual con el código de antes medidos alternando (detalle
en `R01-04_tasks.md` de la revisión). Los tests de la regla 9 y de la cabecera SPDX, en verde.

**Anomalía ajena hallada al validar (regla 6), no corregida:** en el tutorial de automatización probabilística del
programa de referencia, 21 cuñas de 500 muestras calculadas como casos deterministas (agua constante de 300 kPa en las
juntas; muestra 8, [3] y [6], deslizan sobre J2 con FS 0,861 y 0,867 en la referencia) salen aquí no válidas con el
motivo falso «Menor que 1e-9 m³»: su fuerza de agua sale NaN, el equilibrio de OGR-CoreBlock da `FORCE_NOT_FINITE` y
`_invalid_reason` lo toma por una cuña demasiado pequeña. Igual antes y después de este cambio. Pide una spec propia.

Cambio del 2026-12-22 (T50 y T51; spec, decisión 21), con la `v0.1.25` fijada y sin `--dev-core`:
`test_view3d_labels.py::test_decision21_no_wedge_has_a_colour_like_that_of_a_joint_or_of_another_wedge` mide la diferencia
CIEDE2000 (comprobada antes con pares publicados por Sharma, Wu y Dalal 2005) y `::test_decision21_the_outline_…` el
contraste del contorno en los dos temas. La corrida de la suite es la de la spec 011 (validación del cambio (5)).

Cambio del 2026-12-23 (T52 a T55; spec, decisiones 22 y 23), con la `v0.1.25` fijada y sin `--dev-core`:
`test_analyzer_and_charts_r01_12.py` da, con una fila por terna, las diez filas de la ventana del programa de referencia en
su tutorial de combinaciones, en el mismo orden y con sus tres decimales; la lista sigue vigente al usar una terna y queda
desfasada al cambiar una junta de fuera de ella. Suite entera (en paralelo): **Passed: 1472  Failed: 0**.

Cambio (2) del 2026-12-23 (T56 y T57; spec, decisión 24), con la `v0.1.25` fijada y sin `--dev-core`:
`test_apex_angle_r01_14.py` da a todas las cuñas de una terna el ángulo hallado a mano (√0,9 es su seno: 71,565°) y
comprueba el dato emergente en el panel, «Wedge Information» y «Filter Wedge Info»; `test_i18n.py`, su traducción. El de
la lista de la automatización no tiene un test propio. Suite entera (en paralelo): **Passed: 1505  Failed: 3**, los tres de
tiempos (`test_scaling_timing.py` ×2, `test_views_timing.py`), que fallan igual con el código de antes medidos alternando:
la cuña homotética, de 8 a 14 ms antes y de 8 a 15 ahora; la escalada por traza, 1406 a 1459 ms y 1302 a 1416; la vista 3D,
más de 500 ms en los dos.

Cambio (3) del 2026-12-23 (T58 a T60; spec, decisión 25), con la `v0.1.25` fijada y sin `--dev-core`:
`test_wedges_reference04.py` compara a 1e-9 el ángulo de todas las cuñas del tutorial de combinaciones (dos de frente, de
otra versión del programa, con la excepción escrita) y `test_apex_angle.py` las cuñas que deja el programa de referencia con
seis mínimos. Suite entera (en paralelo): **Passed: 1505  Failed: 5**, los cinco de tiempos (`test_scaling_timing.py` ×2,
`test_start.py`, `test_views_timing.py`, `test_wedges_timing.py`), que fallan igual con el código de antes medidos
alternando. El ángulo cuesta 46 µs por cuña.

Cambio (4) del 2026-12-23 (T61 a T63; spec, decisión 26), con la `v0.1.25` fijada y sin `--dev-core`:
`test_falling_with_support.py` compara a 1e-6 el FS, el modo y las fuerzas de las cuñas de perímetro del tutorial de
combinaciones con su presión de 0,047 MPa (hasta ahora solo se comparaba su geometría), y las normales de las cinco cuñas
que cambian. Suite entera (en paralelo): **Passed: 1513  Failed: 5**, los cinco de tiempos (`test_scaling_timing.py` ×2,
`test_start.py`, `test_views_timing.py`, `test_wedges_timing.py`), que fallan igual con el código de antes medidos
alternando.

Cambio (5) del 2026-12-23 (T64 a T66; spec, decisión 27), con la `v0.1.25` fijada y sin `--dev-core`:
`test_design_values_r01_24.py` compara a 1e-4 el peso × 1,35 y la fuerza motora de tres cuñas del tutorial de inicio, y el agua
× 1,3 de las tres juntas de una cuña, con los del programa de referencia; comprueba la nota (solo con norma y alguna cuña
válida; la segunda, solo con tensiones que gobiernan) y el texto en cada sitio donde sale. En 49 modelos con norma, los datos
de las cuñas son iguales a los de antes en todas sus cifras. Capturas en los dos idiomas y temas. Suite entera (en paralelo):
**Passed: 1564  Failed: 0**.
