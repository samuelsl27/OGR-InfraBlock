# Tareas 004 — Juntas y combinaciones

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca `[x]` al terminarla con la
suite en verde. Una tarea cada vez. Plan aprobado el 2026-12-08 (la propietaria pidió seguir hasta
completar la spec).

**Núcleo (sin Qt)**

- [x] **T1** Parte `joints`: `Joint`, `JointProperty`, `Joints`, valores por defecto, lectura con ruta
  (rangos de los parámetros del núcleo, dip, dip direction normalizada, terna, claves, nombres, colores,
  propiedad que no existe o en uso), escritura, huella de la terna; mensajes nuevos. — RF-1–RF-5, RF-7,
  RF-8, RF-32
  - Hecho cuando: `test_joints_model.py` da los valores por defecto de la 001, rechaza cada valor malo
    por su ruta y la huella no cambia con una junta sin usar, un nombre, un color o un modelo no elegido.
- [x] **T2** Formato 4: registrar la parte, conversión 3 → 4, `tests/data/format_v4.ogrib`; tests de la
  001, 002 y 003 que comparan con el ejemplo actual. — RF-32
  - Hecho cuando: el v4 vuelve byte a byte y el v1, v2 y v3 se abren con las juntas por defecto y se
    guardan como el v4.
- [x] **T3** Ternas: cuenta, lista lexicográfica, paso con vuelta, juntas paralelas. — RF-12, RF-13,
  RF-29
  - Hecho cuando: `test_joints_combinations.py` da C(5, 3) = 10 con su lista, C(10, 3) = 120, el paso
    desde una terna desordenada y en el final, y las paralelas a 5e-5° sí y a 1e-3° no.
- [x] **T4** `wedge_joints` y `design_wedge_joints`. — RF-14, RF-15, RF-30
  - Hecho cuando: `test_joints_calculation.py` da el tetraedro analítico de la terna (otra terna, otro
    volumen; una junta sin usar, el mismo), τ de Mohr-Coulomb y de Barton-Bandis a 1e-12 y la norma
    DA1-C2 en la resistencia.
- [x] **T5** Importación: leer (texto de datos o CSV), planos a importar (familias con y sin Terzaghi,
  planos sueltos, del usuario, repetidos) y juntas resultantes (sustituir, añadir, menos de tres);
  mensajes de los motivos del núcleo. — RF-27
  - Hecho cuando: `test_joints_import.py` da la media de Fisher de una familia simétrica, la ponderada de
    dos polos por Terzaghi a 1e-9°, los repetidos fuera o dentro, y cada motivo con su línea.

**API**

- [x] **T6** `joints_get`, `joints_set`, `joints_combination`; pasos, recálculo, rechazos sin cambio,
  propiedad en uso. — RF-8, RF-13, RF-29, RF-31
  - Hecho cuando: `test_api_joints.py` fija y deshace cada cosa, un rechazo no cambia el proyecto, la
    terna siguiente recorre las diez de cinco juntas y un análisis de prueba queda desfasado solo si
    cambia la terna.
- [x] **T7** `input_data_set` (excavación y juntas en un paso), `joints_import_read`, `joints_import`.
  — RF-27, RF-31
  - Hecho cuando: el test da un solo paso «Input data» con eje y juntas cambiados, lee un fichero sin
    proyecto y lo importa en un paso «Import joints».

**Ventana**

- [x] **T8** Pestaña «Orientaciones de juntas»: tabla, terna con colores e intercambio, flechas y
  contador, nota de paralelas y de terna rehecha, juntas sin usar, estereográfica con el eje. — RF-1,
  RF-4–RF-6, RF-9–RF-13, RF-29
  - Hecho cuando: `test_joints_tab.py` cubre cada orden y la estereográfica tiene los planos, colores y
    eje esperados tras cada cambio.
- [x] **T9** Pestaña «Propiedades de junta» y el diálogo entero: editor con `used`, la tabla con las
  propiedades al día, Aceptar en gris con motivo, un paso «Input data». — RF-7, RF-8, RF-33
  - Hecho cuando: aceptar con eje, juntas y una propiedad nueva cambiados da un paso, y borrar una propiedad
    en uso está gris con su motivo.
- [x] **T10** Menú «Juntas» (acciones, inventario, mezcla), órdenes de terna con su motivo, barra de
  estado. — RF-6, RF-13, RF-33, RF-34
  - Hecho cuando: `test_joints_window.py` abre cada pestaña desde el menú y el buscador, cambia de terna
    desde el menú y la barra de estado dice las tres juntas con su color.
- [x] **T11** Diálogo «Importar juntas». — RF-27
  - Hecho cuando: `test_import_joints.py` lee un fichero sintético, muestra su resumen y lo importa en un
    paso con cada opción.
- [x] **T12** Español de todo lo nuevo; prueba de tiempos de la estereográfica. — RNF
  - Hecho cuando: los tests de textos pasan y `test_joints_timing.py` da < 100 ms con 30 juntas.

**Cierre**

- [x] **T13** Anotar en las specs 005, 011 y 012 lo que reciben; petición a OGR-CoreBlock del color de
  fila; roadmap. — decisiones 1, 3, 7, 13, 15
  - Hecho cuando: las specs lo dicen y el prompt está en `../../Promps/`.
- [x] **T14** Validación final — todos los RF
  - Hecho cuando: cada RF tiene su test en verde, la lista UX de la spec está marcada con capturas en los
    dos idiomas y temas, y la suite entera pasa.

Cambio del 2026-12-23 (Revisión 01, R01-23; plan y tareas en la revisión, `05_specs/Completadas/R01-23_*.md`):

- [x] **T15** Lo que resiste una junta que se abre, en forma cerrada — RF-35 (decisión 16)
  - Hecho cuando: `test_tensile_strength.py` (una cuña que cae, las que deslizan y con tensiones in situ) en verde.
- [x] **T16** La nota bajo la resistencia a tracción y bajo d, en inglés y en español — RF-35 (decisión 16)
  - Hecho cuando: `test_tensile_strength.py` (el editor) y `test_i18n.py` en verde.

Cambio del 2026-12-25 (decisión 17; OGR-CoreBlock `v0.1.31`):

- [x] **T17** Lo que se dice de los ficheros de las versiones 7 y 9 (`tests/test_joints_import.py`,
  `tests/test_api_joints.py`, `tests/test_import_joints.py`) — RF-27 (decisión 17)
  - Hecho cuando: un proyecto de la versión 7 y un fichero de resultados sintético se importan; cada motivo, aviso y
    clave nuevos tienen su texto en inglés y en español, sin caer en el genérico; una versión que falta se dice sin un
    hueco; el resultado de la API es JSON estricto.

Cambio (2) del 2026-12-25 (decisión 18):

- [x] **T18** La nota de una familia sin plano medio dice su motivo (`tests/test_joints_import.py`,
  `tests/test_api_joints.py`) — RF-27 (decisión 18)
  - Hecho cuando: los tres motivos salen cada uno con su texto, en inglés y en español, y sin pesos la familia de un peso
    que no vale tiene su plano medio.

Todos los RF de la spec aparecen en alguna tarea salvo RF-16 a RF-26 y RF-28, que pasan a otras specs
(decisiones 1 y 3).

## Validación (2026-12-08)

Suite entera contra OGR-CoreBlock `v0.1.1` instalado (sin `--dev-core`): **395 pasados, 0 fallos, 0
omitidos**, en paralelo y en serie (`--serial`), con los 4 de tiempos al final. Editar una orientación con 30
juntas redibuja la estereográfica en ≈ 25 ms (límite 100 ms).

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1 | `test_joints_tab`: tabla, añadir, borrar, pegar por el modelo; `test_input_data`: aceptar es un paso «Input data» y se deshace | verde |
| RF-2 | `test_joints_model`: valores por defecto de la tabla de la 001; `test_joints_tab`: proyecto nuevo | verde |
| RF-3 | `test_joints_model`: 360 → 0, −10 → 350, 725 → 5; `test_joints_tab`: 370 → 10 en la celda; `test_joints_import`: importadas normalizadas | verde |
| RF-4 | `test_joints_tab`: 95° no se escribe; `test_joints_model`, `test_api_joints`: rechazo por ruta sin cambiar el proyecto | verde |
| RF-5 | `test_joints_tab`: la terna sigue a sus juntas al borrar filas y vuelve a 1-2-3 con su nota; `test_joints_window`: J1… en la barra de estado | verde |
| RF-6 | `test_joints_tab`: color por número (`BLOCK_PALETTE`), selectores y estereográfica; `test_joints_window`: barra de estado. Color en la cabecera de fila de la tabla: pedido a OGR-CoreBlock (decisión 7) | verde |
| RF-7 | `test_input_data`: propiedad nueva con el editor común asignada a J4; `test_joints_calculation`: la propiedad mueve τ | verde |
| RF-8 | `test_input_data`: borrar una propiedad en uso, gris con su motivo; `test_api_joints`, `test_joints_model`: qué juntas la usan | verde |
| RF-9 | `test_joints_tab`: planos con número y orientación, eje con trazo radial; `test_input_data`: el eje sigue a «General» | verde |
| RF-10 | `test_joints_tab`: redibujo tras editar; `test_joints_timing` (< 100 ms con 30 juntas) | verde |
| RF-11 | `test_joints_tab`: sin usar en gris discontinuo y ocultables | verde |
| RF-12 | `test_joints_tab`: tres selectores, intercambio al elegir una junta de otro | verde |
| RF-13 | `test_joints_combinations`: C(5,3) = 10, C(10,3) = 120, orden, paso y vuelta; `test_joints_tab`: flechas y «Combinación k de N»; `test_joints_window`, `test_api_joints`: un paso cada una, grises con su motivo con tres juntas | verde |
| RF-14 | `test_joints_calculation`: otra terna, otro volumen; una junta sin usar, el mismo; `test_api_joints`: solo la terna deja desfasado | verde |
| RF-15 | `test_joints_calculation`: orden de los papeles con su número | verde |
| RF-16 a RF-26 | pasan a la 005 (decisión 1), anotados en su spec | — |
| RF-27 | `test_joints_import` (Fisher, Terzaghi, planos, usuario, repetidos, sustituir y añadir, motivos); `test_api_joints`; `test_import_joints` (diálogo, en inglés y español) | verde |
| RF-28 | pasa a la 012 (decisión 3), anotado en su spec | — |
| RF-29 | `test_joints_combinations`: 5e-5° sí, 1e-3° no, vertical con sus dos direcciones; `test_joints_tab`, `test_api_joints`: se dice | verde |
| RF-30 | `test_joints_calculation`: tetraedro analítico, τ de Mohr-Coulomb y Barton-Bandis a 1e-12, DA1-C2 | verde |
| RF-31 | `test_api_joints` (12 tests) | verde |
| RF-32 | `test_joints_model`: v4 byte a byte, v1–v3 convertidos, huella solo de la terna | verde |
| RF-33 | `test_joints_window`: menú, buscador, pestañas desde el menú, en español; `test_input_data`: Aceptar en gris con motivo | verde |
| RF-34 | `test_joints_window`: las tres juntas de la terna en su color y orden | verde |

Lista UX, mirando capturas offscreen (`QT_QPA_FONTDIR=C:/Windows/Fonts`) en inglés y español, tema claro y
oscuro: la ventana a 1366×768 con la barra de estado, «Datos de entrada» en «Orientaciones de juntas» (cinco
juntas del Tutorial 15, terna 1-3-5) y en «Propiedades de junta», «Importar juntas» con un fichero
sintético y el menú «Juntas». Todas las casillas cumplen. En la validación se encontró y corrigió un fallo
propio: el motivo de una fila omitida salía en inglés en la interfaz en español (`Said.as_dict` lleva ahora
los mensajes anidados; test `test_import_joints`).

La propietaria dio por buenas las capturas y las decisiones de la reevaluación el 2026-12-08 y la spec
pasó a `spec/completed/`.

## Validación del cambio del 2026-12-23 (Revisión 01, R01-23)

Suite entera: **1526 pasados, 1 fallo**, de tiempos (`test_scaling_timing`, la escalada por traza: 1083 ms, límite 1000);
con el código de antes, alternando en la misma máquina, falla también. Contra OGR-CoreBlock `v0.1.25`.
Repetida el mismo día con el cambio de la spec 008 (decisión 29): 1533 pasados, 0 fallos.

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-35 | `test_tensile_strength` (la nota en inglés y en español, en los tres modelos, y tras teclear; una cuña que cae y las que deslizan, en forma cerrada; con tensiones in situ, el corte en las tres juntas), `test_i18n` | verde |

## Validación del cambio del 2026-12-25 (OGR-CoreBlock `v0.1.31`, decisión 17)

Suite entera: en la validación del mismo día de la spec 001.

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-27 | `test_joints_import` (la versión 7 da lo mismo que la 8; las medias de un fichero de resultados con sus pesos, en forma cerrada; versión que no se lee o que falta, fichero dañado, avisos por polo; todo motivo, código y clave que el núcleo puede dar tiene su texto), `test_api_joints` (JSON estricto, sin NaN), `test_import_joints` (en español), `test_i18n` | verde |

Los ficheros de los tests son sintéticos. Aparte, con los de `Referencias/` de los tres repositorios: 67 proyectos y 3
ficheros de resultados leídos (uno con 7 familias, todas con su plano medio, y 303 planos), y la respuesta de la API, JSON
estricto, con los pesos y sin ellos.

## Validación del cambio (2) del 2026-12-25 (decisión 18)

Suite entera, en serie y sin `--dev-core`: **Passed: 1620  Failed: 4**, los cuatro de tiempos (`test_scaling_timing` ×2,
`test_views_timing` y `test_wedges_timing`), con otro programa ocupando unos 14 núcleos. Alternados con el código de antes
bajo esa carga, los de escalado y el de vistas fallan también con él; el de las cuñas de 40 vértices (límite 100 ms) da 106
ahora y dio 109 con el código de antes en la corrida en serie del mismo día. El cambio no toca el cálculo.

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-27 | `test_joints_import::test_decision18_…` (los tres motivos; en rojo antes del cambio), `test_api_joints` (la nota en la API), `test_i18n` | verde |
