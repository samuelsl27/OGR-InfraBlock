# Tareas 007 — Agua en las juntas

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca `[x]` al terminarla con la suite en
verde. Una tarea cada vez (la propietaria pidió el 2026-12-08 seguir hasta completar la spec).

- [x] **T1** `WaterPressure` y la parte `water` (`PressureGrid`, duplicados), `JointProperty.water` con su
  lectura, escritura y huella; formato 7 con su migración y `tests/data/format_v7.ogrib`; mensajes `water.*` con
  su español — RF-1 (datos), RF-19, RF-21
  - Hecho cuando: `test_water_model.py` y `test_project_file.py` (versión 7, de la 6 a la 7) en verde.
- [x] **T2** La interpolación: los siete métodos, el secundario y la cuenta de puntos — RF-12, RF-13
  - Hecho cuando: `test_water_interpolation.py` (campo lineal, caso cerrado de la placa delgada, Chugh a mano,
    lineal por cota, secundarios) en verde.
- [x] **T3** El campo de presión de cada propiedad: lineal o función, conversión de alturas, γw, presión nula en
  el contorno, pozo, superficie, plano, notas de lo que no aplica y del plunge — RF-2–RF-5, RF-7, RF-8, RF-14,
  RF-16, RF-17
  - Hecho cuando: `test_water_pressure.py` (presiones en puntos, notas) en verde.
- [x] **T4** Los polígonos de las juntas en `solid.measures` y las fuerzas de agua por cuña (`core/wedges/water.py`)
  con los analíticos — RF-6
  - Hecho cuando: `test_water_pressure.py` (analíticos de fuerza 1e-12 y presión nula 1e-4) en verde.
- [x] **T5** El agua en `compute_wedges`: `active`, `JointFace.water_force`, lote en seco y `water_raises_fs`,
  notas; `_reference.py` con el Tutorial 17 — RF-6, RF-8, RF-9 (datos), RF-17, RF-18 (datos)
  - Hecho cuando: `test_wedges_water.py` (Tutorial 17 en sus tres capturas y en seco, recorte sin agua, cuñas
    de frente, notas) en verde.
- [x] **T6** API: `water` en las propiedades de `joints_set`/`input_data_set`; `read_table` de N columnas;
  `water_grid_get`, `water_grid_set`, `water_grid_read`, `water_grid_export` — RF-11, RF-20, RF-21
  - Hecho cuando: `test_api_water.py` y `test_coordinates.py` en verde.
- [x] **T7** La página «Water Pressure» del editor de propiedades en «Input Data» (tipos por modo con su motivo,
  campos, nota) y la conversión `extra["water"]` — RF-1, RF-5
  - Hecho cuando: `test_water_window.py` (página) y `test_input_data.py` en verde.
- [x] **T8** La tabla de coordenadas con columnas y magnitudes; el diálogo «Water Pressure Grid...», la acción en
  «Analysis» y su inventario — RF-10, RF-11, RF-21
  - Hecho cuando: `test_water_window.py` (diálogo: tipo y unidades, pegar, importar, duplicados, aplicar y
    deshacer) y `test_actions.py`, `test_inventory.py`, `test_coordinates.py` en verde.
- [x] **T9** La vista dibuja la malla; «View → Water Grid Values» como preferencia — RF-15
  - Hecho cuando: `test_water_window.py` (vista: triángulos y valores con su unidad) en verde.
- [x] **T10** «Water raises its factor of safety» en el panel y en «Wedge Information»; la fuerza de agua por
  junta a la vista — RF-9, RF-18
  - Hecho cuando: `test_water_window.py` (panel e información) en verde.
- [x] **T11** Tiempos: malla de 1000 puntos con la placa delgada local — RNF
  - Hecho cuando: `test_water_timing.py` en verde.
- [x] **T12** Validación final — todos los RF
  - Hecho cuando: cada RF tiene su test en verde, la lista UX de la spec está marcada y la suite entera pasa.

Cambio del 2026-12-09 (RF-22, decisión 23 de la spec), pedido por la propietaria tras cerrarla:

- [x] **T13** `Said.as_dict` con `"terms"` y `said_of` que los rehace términos — RF-22
  - Hecho cuando: `test_messages.py` en verde.
- [x] **T14** Los avisos del agua en español en el panel; validación del cambio — RF-22
  - Hecho cuando: `test_water_window.py` (avisos de RF-17 en español) en verde y la suite entera pasa.

Cambio del 2026-12-21 (Revisión 01, R01-20; plan y tareas en la revisión, `05_specs/Completadas/R01-20_*.md`):

- [x] **T15** El modelo: `drained`, solo Chugh modificado, fichero 16 y huella — RF-23, RF-24 (decisiones 24, 25)
  - Hecho cuando: `test_water_drained.py` (muestra 15 → 16, huella, rechazo por la ruta) y las pruebas de formato con
    `tests/data/format_v16.ogrib` en verde.
- [x] **T16** El contorno en la interpolación — RF-23 (decisión 24)
  - Hecho cuando: `test_water_drained.py` (equiespaciado, igual con 36 y 360 lados, presión nula con los tres tipos,
    el punto medido se queda, caché) en verde.
- [x] **T17** El cálculo: el contorno en las de perímetro sin d/D, la malla sin él con d/D en las de frente, la
  tolerancia — RF-23, RF-25 (decisiones 26, 27)
  - Hecho cuando: `test_water_drained.py` (presión de las caras, frente igual a «por cota» con presión nula a 1e-9,
    sin la casilla como antes) en verde.
- [x] **T18** Validación contra la solución cerrada del túnel circular drenado — RF-23, RF-24 (decisión 28)
  - Hecho cuando: `test_water_drained.py` (condiciones del campo; < 15 % y ninguna junta < −25 % con la casilla,
    > +100 % sin ella) en verde.
- [x] **T19** API (`water_grid_set(drained)`, `water_at`), catálogo, guía MCP e informe — RF-23, RF-24, RF-27
  (decisiones 29, 30)
  - Hecho cuando: `test_water_drained.py` (API e informe), `test_api_catalog.py` y `test_mcp_server.py` en verde.
- [x] **T20** El diálogo de la malla: la casilla, los métodos en gris, la nota — RF-24, RF-26 (decisión 29)
  - Hecho cuando: `test_water_window.py` (casilla, gris con su motivo, nota en inglés y en español) en verde.
- [x] **T21** La presión en la vista — RF-27 (decisión 29)
  - Hecho cuando: `test_water_window.py` (acción en «View», gris con su motivo, imagen y leyenda, nada dentro de la
    excavación, se apaga) en verde.

Cambio del 2026-12-23 (Revisión 01, R01-21; plan y tareas en la revisión, `05_specs/Completadas/R01-21_*.md`):

- [x] **T22** El reparto de «Presión nula en el contorno» contra la filtración de solución cerrada — RF-28 (decisión 31)
  - Hecho cuando: `test_water_drained.py` (`decision31`: condiciones de la solución; más agua que la filtración en las
    cuñas menos altas que el ancho del túnel; menos en una más alta) en verde.
- [x] **T23** El dato emergente, en inglés y en español — RF-28 (decisión 31)
  - Hecho cuando: `test_water_window.py` (`decision31`) y `test_i18n.py` en verde.
- [x] **T24** La distancia al contorno, más rápida e idéntica — RNF rendimiento (decisión 32)
  - Hecho cuando: `test_water_pressure.py` (`decision32`: igual bit a bit que midiendo todos los lados) en verde y todos
    los proyectos de la revisión dan el mismo resultado que antes.

RF que pasan a otras specs (decisión 17 de la spec): los contornos 3D de RF-15 (011), las notas en el informe de
RF-13 (014).

## Validación (2026-12-08)

Dependencias duras comprobadas otra vez contra la etiqueta fijada (`v0.1.2`, sin `--dev-core`): C-006 y C-007 «Hecho»
en el roadmap de OGR-CoreBlock y su código en la etiqueta (C-007 con la `v0.1.2` por la decisión de la propietaria
para las specs 003 y 004, **confirmada por ella para esta el 2026-12-08**); I-005 e I-006 en `spec/completed/` y «Hecho» en
el roadmap. Suite entera: **566 pasados, 0 fallos, 0 omitidos**, en paralelo y en serie (`--serial`), con los 8 de
tiempos al final. La regla 9 y la cabecera SPDX, comprobadas también sobre los ficheros nuevos aún sin versionar.

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1 | `test_water_model` (tipos, datos de todos, «Sin agua» por defecto), `test_water_pressure` (tipo del otro modo), `test_water_window` (página, tipos grises con su motivo en túnel y en pozo) | verde |
| RF-2 | `test_water_pressure` (constante en puntos; fuerza u·A a 1e-12), `test_wedges_water` (u·A en cada junta de cada cuña) | verde |
| RF-3 | `test_water_pressure` (γw·(zw − y); fuerza bajo el freático y cortada por él, 15 γw, a 1e-12), `test_wedges_water` (subir el freático 1 m suma γw·A en cada junta) | verde |
| RF-4 | `test_water_pressure` (línea piezométrica: techo, voladizo, anillo, horizontal fuera; del terreno y, sin ella, de truncamiento) | verde |
| RF-5 | `test_water_pressure` (cuña de techo del §7: integral cerrada γw·A·(a/3 − h/6), error 1,3e-5), `test_water_model`, `test_water_window` (casilla solo en sus tipos; al proyecto) | verde |
| RF-6 | `test_water_pressure` (exacta en lineales; polígonos de cada junta = su área), `test_wedges_water` (ni caras de recorte ni libres) | verde |
| RF-7 | `test_water_pressure` (nota por encima de 5°, ninguna a 5° ni sin tipos de la sección; la presión no cambia con el plunge) | verde |
| RF-8 | `test_water_pressure` (profundidad bajo el frente de techo, z₀ de cada cuña, plano del terreno o de truncamiento), `test_wedges_water` (Tutorial 17) | verde |
| RF-9 | `test_wedges_water` (dato del resultado), `test_api_water`, `test_water_window` («Joint Water Force» en «Wedge Information») | verde |
| RF-10 | `test_water_model` (parte `water`), `test_api_water`, `test_water_window` (menú, buscador, diálogo, unidad por tipo, un paso que se deshace) | verde |
| RF-11 | `test_coordinates` (tres columnas), `test_api_water` (leer y exportar), `test_water_window` (pegar, importar y exportar en las unidades del proyecto) | verde |
| RF-12 | `test_water_interpolation` (campo lineal en seis métodos a 1e-9, placa delgada cerrada a 1e-12, local con 10 vecinos, Chugh y Chugh modificado a mano, Shepard a mano, lineal por cota) | verde |
| RF-13 | `test_water_interpolation` (secundarios fuera de la envolvente, un punto, puntos alineados), `test_wedges_water` (nota con N de M puntos) | verde |
| RF-14 | `test_water_pressure` (presión de poro, altura total y de presión) | verde |
| RF-15 | `test_water_window` (triángulos, valores con su unidad según la preferencia, «Zoom All»); el 3D pasa a la 011 | verde (2D) |
| RF-16 | `test_water_pressure` (γw de la spec 003 cambia la presión; la constante no lo usa) | verde |
| RF-17 | `test_water_pressure` (sin superficie, superficie que no encaja, malla vacía, pozo sin longitud, sin plano, otro modo), `test_wedges_water` (notas en el resultado) | verde |
| RF-18 | `test_wedges_water` (techo que cae en seco y el agua sujeta: FS 0 → 0,637), `test_water_window` (panel e información) | verde |
| RF-19 | `test_water_model` (v7 byte a byte, v6 y v1 convertidas con «Sin agua»), `test_project_file` y los de formato de las specs 001–006 | verde |
| RF-20 | `test_api_water` (agua en `joints_set`, parcial con valores por defecto, error por su ruta; operaciones de la malla) | verde |
| RF-21 | `test_water_model`, `test_api_water` (rechazo con las filas), `test_water_window` (OK gris diciendo las filas) | verde |
| RNF rendimiento | `test_water_timing` (malla de 1000 puntos, placa delgada local: girar el eje ~79 ms, cambiar la malla ~85 ms, < 400 ms) | verde |

Validación numérica: Tutorial 17 del programa de referencia reproducido en **todos** los números de sus tres capturas
con agua (FS, fuerzas resistente y motora, presión necesaria y las doce fuerzas de agua por junta) y en seco, a media
unidad de la última cifra publicada (`test_wedges_water`); analíticos de la fuerza a 1e-12 y de la presión nula en el
contorno a 1,3e-5 (`test_water_pressure`); interpolación contra soluciones cerradas (`test_water_interpolation`).
La presión nula en el contorno no tiene número de la referencia (decisión 6): queda validada solo contra su integral
cerrada.

Lista UX, mirando capturas offscreen (`QT_QPA_FONTDIR=C:/Windows/Fonts`) en inglés y español, tema claro y oscuro,
a 1366×768: la ventana con la malla y sus valores y el panel («The water raises its factor of safety»), la página
«Water Pressure» de las propiedades, el diálogo de la malla y «Wedge Information» con las fuerzas de agua y la fila
«Water and FS». Todas las casillas cumplen:

- [x] La acción está en un menú y en el buscador de órdenes.
- [x] Lo deshabilitado dice por qué.
- [x] Cada número lleva su unidad.
- [x] Cambiar un dato recalcula y redibuja.
- [x] Las entradas numéricas seleccionan al entrar y validan en línea.
- [x] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro.

Anomalía de la spec 002 (regla 6), arreglada a petición de la propietaria (2026-12-08): los botones de la tabla de
coordenadas salían en inglés («OK», «Cancel») con el programa en español; ahora pasan por `tr()` en la tabla, y la de
la malla los hereda (`test_section_commands`, botones en español).

**Veredicto: completa.** La propietaria dio por buenas las capturas y las decisiones de la reevaluación el
2026-12-08 y la spec pasó a `spec/completed/`.

## Validación del cambio del 2026-12-09 (RF-22)

Suite entera: **758 pasados, 0 fallos**, contra OGR-CoreBlock `v0.1.2`.

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-22 | `test_messages` (los términos van y vuelven por `as_dict` y `said_of`, también anidados; sin términos no hay clave; un mensaje escrito antes queda como estaba), `test_water_window` (el aviso de un tipo de pozo en un túnel, entero en español en el panel; la API da el inglés y `"terms"`) | verde |

El test de la ventana falla sin el arreglo («… es para a vertical shaft …») y pasa con él. El arreglo alcanza a todo
mensaje con términos que cruza la API (por ejemplo `surface.none`, `compute.failed`); la spec 010 ya había evitado el
término en su filtro con un mensaje por modo, que se queda así.


## Validación del cambio del 2026-12-21 (Revisión 01, R01-20)

Suite entera: **1344 pasados, 2 fallos**, los dos de tiempos sin malla de agua (`test_scaling_timing`, 1602 ms con límite
de 1000; `test_views_timing`, 0,46 s con 0,4) y con la máquina al 54 % por otras sesiones; contra el árbol de antes,
alternando, tardan lo mismo. Contra OGR-CoreBlock `v0.1.19`.

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-23 | `test_water_drained` (contorno equiespaciado a 1 m con 36 y 360 lados, presión nula en él con los tres tipos, el punto medido se queda, caché; fichero 15 → 16 y huella; la solución cerrada de la decisión 28: 9,1 % con la casilla, +1007 % sin ella) | verde |
| RF-24 | `test_water_drained` (los otros seis métodos rechazados por la ruta del método, modelo, fichero y API), `test_water_window` (al marcar, Chugh modificado y los demás en gris con su motivo) | verde |
| RF-25 | `test_water_drained` (las de perímetro sin d/D, a 1e-9; las de frente como «por cota» con presión nula en el contorno, a 1e-9; sin la casilla, como antes) | verde |
| RF-26 | `test_water_window` (la nota y el riesgo, en inglés y en español) | verde |
| RF-27 | `test_water_drained` (`water_at`, el informe), `test_water_window` (la acción en «View», en gris con su motivo, la imagen, la leyenda, nada dentro de la excavación), `test_api_catalog`, `test_automation_adoption` | verde |

La filtración de la revisión por el camino del programa (fuera del repositorio): 5,2 a 14,0 % con la casilla en las cuatro
combinaciones de agua y puntos, de 89 a 412 % sin ella. Lista UX con capturas offscreen en inglés y español, claro y
oscuro, a 1366×768 (el diálogo y la ventana con la presión): todas las casillas cumplen, y marcar la casilla no mueve el
diálogo (decisión 53 de la 001).

## Validación del cambio del 2026-12-23 (Revisión 01, R01-21)

Suite entera: **1515 pasados, 7 fallos**, los siete de tiempos y sin agua; con el código de antes, alternando en la misma
máquina cargada, fallan también. Contra OGR-CoreBlock `v0.1.25`.

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-28 | `test_water_window` (el dato emergente, en inglés y en español), `test_water_drained` (contra la filtración de solución cerrada: más agua en las cuñas menos altas que el ancho del túnel, menos en una de 2,8 anchos), `test_i18n` | verde |

## Validación de la decisión 32 (2026-12-23)

Suite entera: **1519 pasados, 4 fallos**, los cuatro de tiempos y sin agua (escalado, vista 3D y sección de 40 vértices),
que ya fallaban antes del cambio. Contra OGR-CoreBlock `v0.1.25`.

`test_water_pressure` (`decision32`): la distancia, igual bit a bit que midiendo todos los lados. Fuera del repositorio, los
256 proyectos de la revisión con el contorno drenado: el resultado entero (4624 fuerzas de agua, 618 cuñas con un FS finito,
presiones, modos, notas) y las presiones de las caras de las vistas, idénticos con el código de antes y el de ahora; el
tiempo sumado, de 1317 a 556 s. Lo que queda es sobre todo la integración por subdivisión de OGR-CoreBlock.
