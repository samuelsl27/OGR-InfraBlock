# Tareas 003 — Eje de la excavación y modo de análisis

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca `[x]` al terminarla con la
suite en verde. Una tarea cada vez. Plan aprobado el 2026-12-08 (la propietaria pidió seguir hasta
completar la spec).

**Núcleo (sin Qt)**

- [x] **T1** Partes `analysis` y `excavation`: valores, valores por defecto, lectura con ruta (rangos,
  elecciones, norma por clave o del usuario), escritura, huella sin lo que no actúa, `axis_of`;
  mensajes nuevos. — RF-1, RF-6, RF-7, RF-8, RF-12, RF-14, RF-16–RF-20, RF-23, RF-27
  - Hecho cuando: `test_excavation_model.py` da los valores por defecto de la tabla de la 001, rechaza
    cada valor malo por su ruta y la huella no cambia con un dato apagado.
- [x] **T2** Formato 3: registrar las partes, conversión 2 → 3, `tests/data/format_v3.ogrib`; tests
  de la 001 y la 002 que comparan con el ejemplo actual. — RF-27
  - Hecho cuando: el v3 vuelve byte a byte, el v1 y el v2 se abren con los valores por defecto y se
    guardan como el v3.
- [x] **T3** Ejes y puntos al global. — RF-2, RF-3, RF-8
  - Hecho cuando: `test_excavation_frame.py` da X E, Y arriba, Z S con trend 0 (manual §7), Y hacia el
    trend en pozo y el punto de una rampa de 15° por la fórmula, a 1e-12.
- [x] **T4** Nombres por sector, por rumbo y de frente. — RF-9, RF-10, RF-11
  - Hecho cuando: `test_excavation_naming.py` cubre cada sector y cada límite de la ayuda, plunge 70,
    el rumbo en pozo con trend 30 y la dirección nula.
- [x] **T5** Sismo y peso de la roca para el equilibrio. — RF-17, RF-19, RF-20
  - Hecho cuando: `test_excavation_calculation.py` da el FS analítico con k hacia abajo dado de las
    cuatro formas (con y sin cohesión), k = 0 sin efecto y «deslizamiento» con dirección `None`.
- [x] **T6** Norma y FS de diseño: factores, argumentos de cálculo, juntas de cálculo, agua de
  cálculo; presión necesaria con el FS de diseño. — RF-16, RF-23, RF-24
  - Hecho cuando: el deslizamiento plano da el FS de EN 1997-1 con sin norma, DA1-C2 y DA2, y la
    presión necesaria lleva el FS al de diseño.
- [x] **T7** Longitud, peso del agua y tamaño mínimo. — RF-12, RF-13, RF-17, RF-18
  - Hecho cuando: la homotecia limita la extensión a L, p = γw·(h − z) y el tamaño mínimo da su motivo
    en cada límite y ninguno apagado.

**API**

- [x] **T8** `excavation_get`, `excavation_set`; `settings_get`/`settings_set` con modo, frentes, FS y
  norma; pasos, recálculo, rechazos sin cambio, plunge en pozo. — RF-4, RF-6, RF-8, RF-26, RF-28
  (valores por defecto en `project_new`)
  - Hecho cuando: `test_api_excavation.py` fija y deshace cada grupo, un rechazo no cambia el proyecto
    y un análisis de prueba queda desfasado y se recalcula.

**Ventana**

- [x] **T9** Acciones «Datos de entrada...» (Ctrl+D) y «Panel del eje», inventario, mezcla
  `ExcavationWindow`; panel del eje con flechas de 1° y 10°, trend normalizado, plunge en línea, pozo
  con motivo. — RF-4, RF-5, RF-6, RF-8
  - Hecho cuando: `test_axis_panel.py` da un paso por flecha, 10° con Mayús, −1 → 359, plunge 95
    rechazado con motivo, pozo deshabilitado con su texto y un análisis de prueba recalculado.
- [x] **T10** Diálogo «Datos de entrada». — RF-12, RF-17–RF-20, RF-25
  - Hecho cuando: `test_input_data.py` abre con Ctrl+D, cambia longitud, pesos, sismo (los cuatro
    modos) y tamaño mínimo en un paso, y Aceptar queda en gris con el motivo ante un valor malo.
- [x] **T11** Páginas «Excavación» y «Diseño» de los ajustes; fábrica; valores por defecto del usuario
  con la parte `analysis`. — RF-7, RF-14, RF-16, RF-23, RF-24, RF-28
  - Hecho cuando: `test_project_settings.py` cambia modo, frentes, FS y norma (DA2 y una del usuario)
    en un paso, la nota de sobrediseño aparece y un proyecto nuevo recibe los valores por defecto.
- [x] **T12** Español de todo lo nuevo; prueba de tiempos del panel. — RNF
  - Hecho cuando: los tests de textos pasan y `test_excavation_timing.py` da < 400 ms.

**Cierre**

- [x] **T13** Anotar en las specs 005 y 011 lo que reciben; aviso a OGR-CoreBlock de su columna
  «Versión»; roadmap. — decisiones 1, 11, 12, 16
  - Hecho cuando: las specs 005 y 011 lo dicen y el prompt está en `../../Promps/`.
- [x] **T14** Validación final — todos los RF
  - Hecho cuando: cada RF tiene su test en verde, la lista UX de la spec está marcada con capturas en
    los dos idiomas y temas, y la suite entera pasa.

Todos los RF de la spec aparecen en alguna tarea salvo RF-15, RF-21 y RF-22, que pasan a otras specs
(decisiones 1, 11 y 12).

## Cambio del 2026-12-21 (R01-04 de la Revisión 01; decisión 20)

- [x] **T15** El dato `negligible_volume`, su huella y el formato 15 con su conversión y su muestra — RF-29
  - Hecho cuando: un fichero 14 abre con 1e-4 m³ y sus resultados desfasados; la muestra `format_v15.ogrib`; los tests
    de formato de las specs 001 a 014 comparan con ella.
- [x] **T16** La API, el catálogo, la guía del MCP, la automatización, el informe y el cuadro de «Datos de entrada» —
  RF-29
  - Hecho cuando: cada uno lo lee y lo cambia en la unidad del sistema, en inglés y en español; el contrato del MCP lo
    admite.
- [x] **T17** Validación del cambio — RF-29
  - Hecho cuando: la suite entera pasa y «Validación» dice el cambio.

## Cambio del 2026-12-22 (R01-11 de la Revisión 01; decisión 21)

- [x] **T18** «Datos de entrada» no modal, con «Apply» y que sigue al modelo (`tests/test_input_data_apply.py`) — RF-25
  - Hecho cuando: no es modal; «Apply» hace un paso y recalcula con el diálogo abierto; un cambio del eje en el panel
    lo rehace con el eje nuevo; su propio «Apply» no lo rehace.
- [x] **T19** El FS de diseño en «General» y en `input_data_set`; guía y contrato del MCP — RF-25
  - Hecho cuando: el campo enseña y cambia `design_fs` en el paso «Input data»; la API lo toma; la nota con una norma.
- [x] **T20** El tutorial del pozo de la referencia con «Apply» y validación del cambio — RF-25
  - Hecho cuando: el FS de sus capturas y de su fichero terminado tras los «Apply»; la suite entera pasa.

## Cambio del 2026-12-23 (R01-14 de la Revisión 01; decisión 22)

- [x] **T21** El dato emergente del ángulo de vértice mínimo y la ayuda de `excavation_set` — RF-18
  - Hecho cuando: `test_apex_angle_r01_14.py::test_decision22_…` (dos) en verde.
- [x] **T22** Validación del cambio — RF-18

## Cambio (2) del 2026-12-23 (R01-37 de la Revisión 01; decisión 23)

- [x] **T23** El mínimo compara el ángulo de cada cuña; dato emergente y ayuda de `excavation_set` — RF-18
  - Hecho cuando: `test_apex_angle.py::test_decision25_decision23_…` y `::test_decision23_…` en verde.
- [x] **T24** Validación del cambio — RF-18

## Cambio (3) del 2026-12-23 (R01-23 de la Revisión 01; decisión 24)

- [x] **T25** Los datos emergentes de «General» se quedan al teclear — RF-18, RF-25, RF-29
  - Hecho cuando: `test_input_data.py::test_decision24_…` y los de los ángulos de los bulones en verde.

## Cambio (4) del 2026-12-23 (R01-24 de la Revisión 01; decisión 25)

- [x] **T26** A qué se aplica cada coeficiente, en «Diseño» — RF-23
  - Hecho cuando: los quince textos salen en inglés y español y un test comprueba que lo que dicen es verdad.
- [x] **T27** Validación del cambio — RF-23

## Validación (2026-12-08)

Suite entera contra OGR-CoreBlock `v0.1.1` instalado (sin `--dev-core`): **318 pasados, 0 fallos, 0
omitidos**, en paralelo y en serie (`--serial`), con los 3 de tiempos al final. Un paso de la flecha
del panel tarda ≈ 3 ms (límite 400 ms).

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1 | `test_excavation_model`: valores por defecto; `test_api_excavation`: leer | verde |
| RF-2 | `test_excavation_frame`: trend N (manual §7), rampa y pozo por la fórmula | verde |
| RF-3 | `test_excavation_frame`: punto a x·X + y·Y + z·Z; cota = y con plunge 0 | verde |
| RF-4 | `test_axis_panel`: un paso por flecha y recálculo; `test_api_excavation`: paso «Tunnel axis» y desfasado | verde |
| RF-5 | `test_axis_panel`: Mayús 10°, −1 → 359, 725 → 5 | verde |
| RF-6 | `test_axis_panel`: 95 dicho en línea y no aplicado; `test_excavation_model`, `test_api_excavation`: rechazo por ruta | verde |
| RF-7 | `test_project_settings`: página «Excavación»; `test_api_excavation`: `settings_set(mode=…)` | verde |
| RF-8 | `test_axis_panel`, `test_input_data`: plunge gris con su motivo; `test_api_excavation`, `test_excavation_model`: 90° y el del túnel vuelve | verde |
| RF-9 | `test_excavation_naming`: cada sector y límite de la ayuda | verde |
| RF-10 | `test_excavation_naming`: rumbos en pozo, trend 30, plunge 70 | verde |
| RF-11 | `test_excavation_naming`: 9 y 10, cercano/lejano y techo/fondo | verde |
| RF-12 | `test_input_data`, `test_api_excavation`, `test_excavation_calculation` (sin límite) | verde |
| RF-13 | `test_excavation_calculation`: homotecia limitada a L (OGR-CoreBlock 013) | verde |
| RF-14 | `test_project_settings`, `test_api_excavation`: casilla de cuñas de frente | verde |
| RF-15 | pasa a 009 (RF-3) y 011 (RF-11) | — |
| RF-16 | `test_excavation_calculation`: presión necesaria con el FS de diseño (1,5 y 2); `test_project_settings` | verde |
| RF-17 | `test_excavation_calculation`: W = γV y p = γw(h − z); `test_input_data` | verde |
| RF-18 | `test_excavation_calculation`: motivo de cada límite, apagado; `test_input_data` | verde |
| RF-19 | `test_excavation_calculation`: FS analítico con sismo; k = 0 sin efecto | verde |
| RF-20 | `test_excavation_calculation`: las cuatro formas y la suma vectorial; `test_input_data`: campos de cada forma | verde |
| RF-21 | pasa a la 005 | — |
| RF-22 | pasa a una spec posterior (roadmap, «Pendiente sin spec») | — |
| RF-23 | `test_project_settings`: DA2 y una norma del usuario guardada; `test_excavation_model`: lectura por clave | verde |
| RF-24 | `test_excavation_calculation`: FS de EN 1997-1 sin norma, DA1-C2 y DA2; sismo y agua por su factor; nota de sobrediseño | verde |
| RF-25 | `test_input_data`: Ctrl+D, un paso, Aceptar en gris con motivo, unidades del proyecto | verde |
| RF-26 | `test_api_excavation` (8 tests) | verde |
| RF-27 | `test_excavation_model`: v3 byte a byte, v1 y v2 convertidos, huella sin lo que no actúa | verde |
| RF-28 | `test_project_settings`, `test_api_excavation`: valores por defecto con la parte `analysis` | verde |

Lista UX, mirando capturas offscreen a 1366×768 (`QT_QPA_FONTDIR=C:/Windows/Fonts`) en inglés y
español, tema claro y oscuro: ventana con el panel en rampa (45/15) y en pozo, «Datos de entrada» con
un valor malo, y las páginas «Excavación» y «Diseño». Todas las casillas cumplen. La propietaria dio
por buenas las capturas el 2026-12-08 y la spec pasó a `spec/completed/`.

Cambio del 2026-12-21 (T15 a T17; decisión 20, R01-04 de la Revisión 01), con la `v0.1.19` fijada y sin `--dev-core`:
`test_negligible_wedges.py` lee, escribe y rechaza por su ruta el volumen de una cuña despreciable, lo lleva en la huella,
abre un fichero de la versión 14 con 1e-4 m³ y sus resultados desfasados, y lo cambia por la API (un paso «Input data»),
la automatización (variable siempre en uso, en inglés y en español) y lo dice en el informe (m³ y ft³);
`test_input_data.py` el cuadro, activo con el tamaño mínimo desmarcado y en la unidad del sistema;
`test_automation_adoption.py` el parámetro nuevo de `excavation_set`; los tests de formato de las specs 001 a 014
comparan con la muestra `format_v15.ogrib`. Suite entera: **Passed: 1291  Failed: 3**, de tiempos y ajenos (spec 005,
validación del mismo día).

Cambio del 2026-12-23 (T21 y T22; decisión 22, R01-14 de la Revisión 01), con la `v0.1.25` fijada y sin `--dev-core`:
`test_apex_angle_r01_14.py` comprueba que un mínimo 0,01° por debajo del ángulo de la terna no quita ninguna cuña y uno
0,01° por encima las quita todas, también la del techo, que cae, y el dato emergente del campo. Suite entera: la de la spec
005 (validación del cambio (2) del mismo día).

Cambio (2) del 2026-12-23 (T23 y T24; decisión 23, R01-37 de la Revisión 01), con la `v0.1.25` fijada y sin `--dev-core`:
`test_apex_angle.py` da, con dos ternas y mínimos de 20°, 30°, 44,9° y 45,1°, las mismas cuñas válidas que el programa de
referencia. Suite entera: la de la spec 005 (validación del cambio (3) del mismo día).

Cambio (3) del 2026-12-23 (T25; decisión 24, hallado en la R01-23 de la Revisión 01), con la `v0.1.25` fijada y sin
`--dev-core`: `test_input_data.py` comprueba que los datos emergentes del FS de diseño, el ángulo de vértice mínimo y el
volumen despreciable siguen tras teclear un valor bueno, uno malo y tras ponerlo el programa. Suite entera: la de la spec
008 (validación del cambio del mismo día).

Cambio (4) del 2026-12-23 (T26 y T27; decisión 25, R01-24 de la Revisión 01), con la `v0.1.25` fijada y sin `--dev-core`:
`test_design_values_r01_24.py` comprueba los quince textos en los dos idiomas, que los tres que dicen no aplicarse a nada son los
que no mueven ningún resultado (`test_design_water.py::test_rule7_…`), y lo que dicen del peso de la gunita y de las
presiones. Suite entera: la de la spec 005 (validación del cambio (5) del mismo día).
