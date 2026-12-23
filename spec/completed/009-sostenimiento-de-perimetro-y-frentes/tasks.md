# Tareas 009 — Sostenimiento de perímetro y de frentes

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca `[x]` al terminarla con la suite en
verde. Una tarea cada vez (la propietaria pidió el 2026-12-09 seguir hasta completar la spec).

- [x] **T1** `Support` y la parte `support` (propiedades, mallas, sueltos, capas, presiones, frentes; lectura,
  escritura, huella, claves de propiedad), `stress.pressures_as_boundary`, formato 9 con su migración y
  `tests/data/format_v9.ogrib`; mensajes `support.*` con su español — RF-31, RF-32 (datos de RF-5, RF-12, RF-13,
  RF-15–RF-18, RF-29)
  - Hecho cuando: `test_support_model.py` y `test_project_file.py` (versión 9, de la 8 a la 9) en verde.
- [x] **T2** El contorno y las mallas de perímetro: longitud de arco, proyección, tramo antihorario, posiciones con
  la normal del tramo que sigue, las cuatro orientaciones y el ángulo fuera del plano, filas — RF-5–RF-8, RF-10, RF-12
  - Hecho cuando: `test_support_layout.py` (floor(L/s)+1, vuelta entera, radial normal a 1e-12, trend/plunge
    locales, filas) en verde.
- [x] **T3** Retículas de frente, intervalos de capas y presiones, solapes, recorte por la superficie del terreno —
  RF-15, RF-17–RF-19, RF-23
  - Hecho cuando: `test_support_layout.py` (retícula, intervalos, solape, recorte) en verde.
- [x] **T4** Las cargas de cada cuña: bulones con `bolt_crossing` (truncamiento pasa, terreno no), gunita y presión
  sobre la parte cubierta de la cara expuesta, norma de diseño; `_reference.py` con el §7 y el Tutorial 03 — RF-20–
  RF-24
  - Hecho cuando: `test_wedges_support.py` (cargas: gunita entera = fórmula de la ayuda, presión parcial, bulón de
    ejemplo) en verde.
- [x] **T5** El equilibrio con sostenimiento en `compute_wedges`: activa y pasiva, ŝ, bulones, FS sin
  sostenimiento, `bolts`; frentes con su sostenimiento; agua (lote en seco) — RF-21, RF-22, RF-26, RF-30
  - Hecho cuando: `test_wedges_support.py` (§7 0,933, los doce FS del Tutorial 03, presión necesaria, presión
    activa, dos cuñas, frentes, agua, regla 7) en verde.
- [x] **T6** Tensiones: FS con tensiones y sostenimiento; presiones como condición de contorno — RF-29, RF-30
  - Hecho cuando: `test_stress_bem.py` (Lamé) y `test_wedges_support.py` (tensiones con sostenimiento, la casilla
    mueve las tensiones) en verde.
- [x] **T7** API: `support_get`, `support_properties_set`, `support_add`, `support_edit`, `support_delete`,
  `end_support_set`, `support_bolts`; borrar la sección borra el sostenimiento — RF-19, RF-28, RF-31, RF-33
  - Hecho cuando: `test_api_support.py` en verde.
- [x] **T8** Los modos de la vista y su dibujo: «Opening Section», los dos diseñadores, cuñas, bulones, gunita,
  presiones, retículas, leyenda, visibilidad de bulones; acciones de «View» y su puerta — RF-1–RF-3, RF-27
  - Hecho cuando: `test_support_window.py` (modos, motivos, dibujo sin errores en los dos temas) en verde.
- [x] **T9** Las órdenes de picar (tramo con provisional y «r», punto, perforación) y los diálogos de añadir
  (malla, suelto, capa, presión, malla y suelto de frente, gunita y presión de frentes), con la altura máxima de
  vértice — RF-4, RF-5, RF-9, RF-11–RF-13, RF-15–RF-18
  - Hecho cuando: `test_support_window.py` (cada orden deja su paso; provisional y su número; «r») en verde.
- [x] **T10** Propiedades de bulón y de gunita, editar y borrar eligiendo en el diseñador, «Bolt Information» y su
  filtro, el FS sin sostenimiento en el panel y en «Wedge Information»; la casilla en «Field Stress» — RF-25–RF-29,
  RF-31
  - Hecho cuando: `test_support_window.py` (propiedades, editar, borrar, información, casilla) y `test_actions.py`,
    `test_inventory.py`, `test_i18n.py` en verde.
- [x] **T11** Tiempos: malla de 200 bulones — RNF
  - Hecho cuando: `test_support_timing.py` en verde.
- [x] **T12** Validación final — todos los RF
  - Hecho cuando: cada RF tiene su test en verde, la lista UX de la spec está marcada y la suite entera pasa.

## Cambio del 2026-12-19 (decisiones 32 y 33)

- [x] **T13** El eje de la excavación en la eficiencia «Linear» (`BoltSet.axis`, `bolt_forces(axis=)`) — RF-21, RF-25
  (decisión 32)
  - Hecho cuando: `test_bolt_efficiency_axis.py` da la variante «Linear» a 1e-4 y la fórmula bulón a bulón a 1e-9, en
    rojo sin `axis`; en un pozo ẑ es la vertical.
- [x] **T14** El bulón que la cuña acorta — RF-21, RF-25 (decisión 33)
  - Hecho cuando: las variantes binaria y «Linear» con bulones de trend 240 y plunge 30 a 1e-4 (en rojo con la
    `v0.1.14`: 0,253), sus bulones de [6] a compresión con fuerza 0, y sin eficiencia la tracción entera.
- [x] **T15** Validación del cambio — decisiones 32 y 33
  - Hecho cuando: la suite entera pasa y «Validación» dice el cambio.

## Cambio (2) del 2026-12-20 (Revisión 01, R01-08; decisiones 34 a 39)

- [x] **T16** El cruce de un bulón en la sección (`core/support/crossing.py`, `tests/test_support_crossing.py`) —
  RF-22, RF-28 (decisión 37)
  - Hecho cuando: distingue cruza y sale, acaba dentro, en la cara de una cuña de frente y no toca ninguna; con piezas,
    mira las piezas.
- [x] **T17** La visibilidad de los diseñadores aparte, «todos» por defecto, y la cuña recortada (`app.py`,
  `support_window.py`, `support_drawing.py`, `view_panel.py`) — RF-1, RF-27 (decisiones 36 y 38)
  - Hecho cuando: los bulones que no actúan se dibujan atenuados; la vista 3D sigue con los que cortan; la cuña
    recortada por su pieza, igual que la proyección de su sólido 3D.
- [x] **T18** El dato emergente de un bulón del diseñador (`data_tips.py`) — RF-25, RF-28 (decisión 39)
  - Hecho cuando: el bulón de la imagen del tutorial da 0.083 m, 4.917 m, 0.08754 MN y 0.8754.
- [x] **T19** Los menús del diseñador y el doble clic (`support_window.py`, `scaling_window.py`, `section_view.py`) —
  RF-28 (decisión 34)
  - Hecho cuando: cada clase da editar, borrar y propiedades; fuera de todo, las órdenes del diseñador; con una orden en
    curso, no; de dos mallas superpuestas, la más cercana; el doble clic edita.
- [x] **T20** «Apply» y el aviso del bulón que no actúa (`support_dialogs.py`, `support_window.py`, `views_window.py`) —
  RF-28 (decisiones 35 y 37)
  - Hecho cuando: «Apply» en un paso, recalcula, deja el diálogo y OK no deja un paso vacío; la barra dice el caso, sin
    «Auto Compute» tras «Compute».
- [x] **T21** Validación del cambio: el tutorial de sostenimiento sin el menú «Support» tras la malla — decisiones 34 a 39
  - Hecho cuando: `test_support_direct.py::test_r01_08_the_support_tutorial_without_the_menu_support_after_the_pattern`
    da los FS de las cuatro imágenes del tutorial y la suite entera pasa.

## Cambio (3) del 2026-12-21 (Revisión 01, R01-19; decisiones 40 a 42)

- [x] **T22** La convención contra la referencia (`tests/test_bolt_orientation_sense.py`) — RF-6, RF-13, RF-15
  (decisión 40)
  - Hecho cuando: el tutorial de túneles que se cruzan y las tres variantes, a 1e-4 convertidas y distintas sin
    convertir.
- [x] **T23** La geometría del dibujo, sin Qt (`core/support/preview.py`) — RF-34 (decisión 41)
  - Hecho cuando: lo dibujado es lo calculado (malla, suelto, frentes; al añadir y al editar; la malla densa, parte de la
    misma).
- [x] **T24** El dibujo en los cuatro diálogos (`gui/bolt_preview.py`, `support_dialogs.py`, `support_window.py`) —
  RF-34 (decisión 41)
  - Hecho cuando: sigue lo tecleado, atenuado con un valor que no vale, techo y solera en un pozo, en español y en tema
    oscuro.
- [x] **T25** El dato emergente de cada ángulo y la guía del servidor MCP (`support_dialogs.py`, `es_support.py`,
  `mcp_server/guide.py`) — RF-35 (decisión 42)
  - Hecho cuando: cada ángulo dice su sentido, con el motivo delante si no vale; los textos con su español.
- [x] **T26** Validación del cambio — decisiones 40 a 42
  - Hecho cuando: la suite entera pasa y «Validación» dice el cambio.
- [x] **T27** El editor de bulones con `application=False` y los métodos de eficiencia en español
  (`gui/support_dialogs.py`, `i18n/es_report.py`) — RF-31 (decisión 43; Revisión 01, R01-28)
  - Hecho cuando: `test_support_window.py::test_decision43_…` (sin la nota, pasivo, «Coseno (tracción/corte)») y
    `test_i18n.py::test_r01_28_…` en verde.
- [x] **T28** Sin la eficiencia, el bulón en el modo F no da fuerza (OGR-CoreBlock `v0.1.24`, fijada: spec 001, decisión
  60) — RF-21, RF-25 (decisión 33, corregida)
  - Hecho cuando: `test_bolt_efficiency_axis.py` comprueba en `W11` sin eficiencia los 12 bulones de [6] en el modo F a
    0 kN y «compression», los otros 5 a 100 kN, y el FS de [6] (0,2533) por encima del de la binaria; en rojo con la
    `v0.1.19`.

RF que pasan a otras specs (decisiones 11, 27, 28 de la spec): RF-14 y la parte 3D de RF-27 (011); el resumen en el
informe de RF-26 (014).

## Cambio (6) del 2026-12-22 (Revisión 01, R01-11; decisión 44)

- [x] **T29** Las barras de los diseñadores con sus órdenes e iconos (`tests/test_toolbars_r01_11.py`) — RF-1
  - Hecho cuando: cada una solo en su diseñador, con sus órdenes, que siguen en «Support».

## Cambio (7) del 2026-12-23 (Revisión 01, R01-24; decisión 45)

- [x] **T30** La norma del proyecto en el editor de bulones y la línea de «Bolt Information»
  (`tests/test_design_values_r01_24.py`) — RF-25, RF-31

## Validación (2026-12-09)

Dependencias duras comprobadas otra vez contra la etiqueta fijada (`v0.1.2`, sin `--dev-core`): C-008 y C-016b «Hecho»
en el roadmap de OGR-CoreBlock y su código en la `v0.1.2` (la columna «Versión» dice 0.2.0: **confirmado por la
propietaria el 2026-12-09**, como en las 003, 004 y 007); I-005, I-006, I-007 e I-008 en `spec/completed/` y «Hecho» en
el roadmap. Suite entera: **689 pasados, 0 fallos, 0 omitidos**, en paralelo y en serie (`--serial`), con los 10 de
tiempos al final. La regla 9 y la cabecera SPDX, comprobadas también sobre los ficheros nuevos aún sin versionar.

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1, RF-2 | `test_support_window` (Ctrl+7 y Ctrl+8 en «View», las cuñas de perímetro [1, 3, 6, 8] y las de frente [9], [10] con su número; vuelta a la sección; dibujo en los dos temas) | verde |
| RF-3 | `test_support_window` (sin cuñas de frente o sin sección: diseñador y órdenes grises con su motivo) | verde |
| RF-4 | `test_support_window` (cada orden del menú «Support»), `test_actions`, `test_inventory`, `test_command_search` | verde |
| RF-5 | `test_support_layout` (punto fuera del contorno al más cercano), `test_support_window` (diálogo y dos puntos), `test_api_support` | verde |
| RF-6 | `test_support_layout` (radial normal a 1e-12, ángulo con X y fuera del plano, trend y plunge locales = globales menos el trend del eje), `test_wedges_support` (regla 7: cada orientación mueve el FS) | verde |
| RF-7 | `test_support_layout` (floor(L/s) + 1, antihorario, el vértice toma el tramo que sigue, vuelta entera), `test_wedges_support` (Tutorial 03) | verde |
| RF-8 | `test_support_layout` (filas desfase + k·s; desfase mayor que la separación), `test_wedges_support` (el desfase mueve el FS) | verde |
| RF-9 | `test_api_support` (altura máxima de vértice 4,997 m, la del Tutorial 01), `test_support_window` (al pie del diálogo) | verde |
| RF-10 | `test_wedges_support` (dos mallas, cada cuña con sus bulones) | verde |
| RF-11 | `test_support_window` (malla provisional de 27 bulones y su número en la orden; «r» la invierte) | verde |
| RF-12 | `test_support_layout` (sobre el contorno, normal por defecto), `test_support_window` | verde |
| RF-13 | `test_support_layout` (dirección hacia la roca de su frente), `test_wedges_support`, `test_support_window` | verde |
| RF-14 | pasa a la 011 (decisión 11); el diálogo de editar da punto, desfase y orientación | — |
| RF-15 | `test_support_layout` (retícula dentro de la sección por su punto, sin el escalón), `test_wedges_support` (solo el frente cercano), `test_support_window` | verde |
| RF-16 | `test_wedges_support` (gunita y presión en las dos cuñas de frente y en ninguna otra), `test_api_support`, `test_support_window` (leyenda) | verde |
| RF-17, RF-18 | `test_support_layout` (tramos), `test_support_window` (capa, presión de todo el perímetro) | verde |
| RF-19 | `test_support_layout` (solapes; tocarse no es solape), `test_api_support` (rechazo con cuál y dónde, también al editar), `test_support_window` (marca en la vista) | verde |
| RF-20 | `test_wedges_support` (p·A sobre la parte cubierta; activa a las activas; ninguna fuera del tramo) | verde |
| RF-21 | `test_wedges_support` (§7 del manual 0,933; los doce FS del Tutorial 03; la norma reduce el FS) | verde |
| RF-22 | `test_wedges_support` (bulón corto o al lado: sin efecto, sin datos) | verde |
| RF-23 | `test_support_layout` (corte por la superficie del terreno), `test_wedges_support` (la de truncamiento deja pasar y sale por ella a 0,5 m; la del terreno lo acorta; el plano del terreno en el techo de un pozo) | verde |
| RF-24 | `test_wedges_support` (peso γ·t·A y la mitad con media capa; trazas de junta = las de la 005; Tutorial 03 con gunita de 1 y 0,5 MPa) | verde |
| RF-25 | `test_wedges_support` (el bulón de la imagen del Tutorial 03: 0,083 m, 4,917 m, tracción, 87,5 kN, 0,8754), `test_api_support` (`support_bolts`), `test_support_window` («Bolt Information» y su filtro) | verde |
| RF-26 | `test_wedges_support` (FS sin sostenimiento = el del Tutorial 01; la presión que queda), `test_support_window` (panel: «con él, sin él») | verde |
| RF-27 | `test_support_window` (cortan, todos —27—, ninguno; «Ocultar las otras mallas») | verde |
| RF-28 | `test_api_support` (editar, borrar, deshacer; vértices movidos; borrar la sección borra lo puesto y no las propiedades), `test_support_window` (editar y borrar pulsando) | verde |
| RF-29 | `test_stress_bem` (Lamé a 2 % con 200 elementos; superposición), `test_wedges_support` (la casilla solo mueve con presiones), `test_support_window` (casilla en «Field Stress») | verde |
| RF-30 | `test_wedges_support` (activa y pasiva del §6; agua con el lote en seco; tensiones: el FS con tensiones sube con el sostenimiento) | verde |
| RF-31 | `test_support_model` (por defecto, claves, propiedades desconocidas), `test_api_support` (propiedad en uso), `test_support_window` (editor común sin activo/pasivo; lista de gunita con color) | verde |
| RF-32 | `test_support_model` (formato 9 de ida y vuelta, la versión 8 sin sostenimiento y con la casilla), `test_project_file` | verde |
| RF-33 | `test_api_support` (las siete operaciones, cada una un paso que se deshace) | verde |
| RNF tiempos | `test_support_timing` (malla de 200 bulones: añadir y editar < 400 ms con cálculo y dibujo; ~160 ms) | verde |

Capturas offscreen a 1366 × 768 (`QT_QPA_FONTDIR=C:/Windows/Fonts`), en inglés y español y en los dos temas: los dos
diseñadores con la malla, la capa y una presión del Tutorial 03 y una malla, gunita y presión de frente; los diálogos de
malla (añadir y editar), de gunita y presión de frentes, de propiedades de gunita y de bulón, «Bolt Information» y el
menú. Se leen enteros; la lista UX de la spec, marcada.

Cerrada el 2026-12-09 con el OK de la propietaria (C-008/C-016b con la `v0.1.2`, decisiones y capturas). Queda fuera de
esta spec, sin bloquear: la petición a OGR-CoreBlock de
`../../Promps/2026_12_09_infrablock_pide_coreblock_editores_de_sostenimiento.md`.

Cambio del 2026-12-19 (T13 a T15; spec, decisiones 32 y 33), con la `v0.1.19` fijada e instalada desde la etiqueta,
sin `--dev-core`: `test_bolt_efficiency_axis.py` (siete tests) da la variante «Linear» de la Revisión 01 a 1e-4 (medido
2,4e-12) y la eficiencia de cada bulón como f / (f + g) con ẑ la Z local a 1e-9 (los dos, en rojo con `axis` quitado:
2,484 frente a 2,012); en un pozo ẑ = (0, 0, 1); los tres métodos dan tres FS (regla 7); las variantes binaria y
«Linear» con bulones de trend 240 y plunge 30, a 1e-4 (medido 1,6e-14; con la `v0.1.14`, 0,253 en [6]), con sus
bulones de [6] a compresión, fuerza y eficiencia 0; sin eficiencia, su tracción entera y el FS de [6] mayor. Las 25
variantes de bulones de la Revisión 01, a 9e-10 como mucho. Suite entera (en paralelo, con la máquina al 83 % por otras
sesiones): **Passed: 1135  Failed: 4**, los cuatro de tiempos (`test_scaling_timing.py` ×2, `test_views_timing.py`,
`test_start.py`, 5,21 s con límite de 5); los de escalado y vistas fallan igual, a la vez, en una copia de `61a73aa` sin
el cambio, y ninguno pasa por los bulones.

## Validación del cambio (2) del 2026-12-20 (Revisión 01, R01-08)

Con OGR-CoreBlock `v0.1.19`, sin `--dev-core`. Suite entera (en paralelo): **Passed 1255, Failed 4**, los cuatro de
tiempos que ya fallaban antes de empezar en la misma máquina (`test_scaling_timing.py` ×2, `test_views_timing.py`, el
redibujo tras recalcular, y `test_wedges_timing.py`, 40 vértices). `test_support_timing.py` (malla de 200 bulones) pasa;
medido solo tres veces alternando con el código de antes, la edición tarda 308–412 ms con el cambio y 366–417 ms sin él.
Los tests de la regla 9, de la cabecera SPDX y de los textos, en verde. Tests nuevos: `test_support_crossing.py` (4) y
`test_support_direct.py` (15); `test_support_window.py::test_rf27_…` y `test_side_panel.py::test_decision57_…`
cambiados por la decisión 36 (la visibilidad de los diseñadores, todos por defecto).

| Decisión | Test que la cubre | Resultado |
|---|---|---|
| 34 (menús y doble clic) | `test_support_direct::test_decision34_the_menu_of_each_item_of_the_support_in_the_designer`, `::…away_from_the_support_the_menu_gives_the_commands_of_the_designer`, `::…while_a_command_picks_the_menu_leaves_the_support_alone`, `::…of_two_patterns_on_top_of_each_other_the_menu_takes_the_nearest`, `::…a_double_click_on_an_item_opens_its_dialog` | verde |
| 35 («Apply») | `::test_decision35_apply_changes_the_pattern_in_one_step_recomputes_and_leaves_the_dialog_open` (FS de la malla de 2 × 2 del tutorial con el diálogo abierto; OK sin paso vacío; gris con un dato malo), `::…every_dialog_that_edits_has_apply_and_those_that_add_do_not` | verde |
| 36 (todos los bulones) | `::test_decision36_the_designer_draws_every_bolt_the_idle_ones_faint_and_the_3d_views_keep_theirs`, `::…the_end_designer_draws_its_bolts_that_do_not_act_hollow` | verde |
| 37 (el aviso) | `test_support_crossing` (los cuatro casos y las piezas), `test_support_direct::test_decision37_the_status_bar_says_why_a_bolt_just_put_does_not_act`, `::…without_auto_compute_it_is_said_after_compute` | verde |
| 38 (la cuña recortada) | `::test_decision38_a_wedge_cut_by_a_truncation_surface_is_drawn_as_in_3d` (el tutorial de truncamiento: la [8] por su pieza, sus vértices los de la proyección del sólido 3D) | verde |
| 39 (dato emergente) | `::test_decision39_the_tip_of_a_bolt_in_the_designer_gives_a_line_for_each_wedge_it_acts_on` (0.083 m, 4.917 m, 0.08754 MN, 0.8754, Tensile: el bulón de la imagen del tutorial) | verde |
| Validación de la revisión | `::test_r01_08_the_support_tutorial_without_the_menu_support_after_the_pattern`: el tutorial de sostenimiento de perímetro sin abrir el menú «Support» después de la malla; los FS de sus cuatro imágenes a 5e-4 | verde |


## Validación del cambio (3) del 2026-12-21 (Revisión 01, R01-19)

Con OGR-CoreBlock `v0.1.19`, sin `--dev-core`. Suite entera (en paralelo): **Passed 1327, Failed 0** (antes del cambio,
1311 y un proceso de `test_mcp_server.py` colgado con la máquina cargada, que pasa solo en 5 s y en esta corrida). Los
tests de la regla 9, de la cabecera SPDX y de los textos (regla 2), en verde; los archivos nuevos, sin versionar,
revisados a mano. Tests nuevos: `test_bolt_orientation_sense.py` (6) y `test_support_preview.py` (8).

| Decisión | Test que la cubre | Resultado |
|---|---|---|
| 40 (la convención contra la referencia) | `test_bolt_orientation_sense::test_decision40_trend_and_plunge_go_from_the_head_into_the_rock`, `::…in_a_horizontal_tunnel_the_trend_of_the_axis_plus_the_local_one_is_that_of_the_bolt`, `::…the_spot_bolts_of_the_reference_keep_the_line_from_the_rock_to_the_head` (los cuatro no verticales del tutorial de túneles que se cruzan), `::…a_trend_and_plunge_of_the_reference_give_its_factors_of_safety_once_turned` (dos variantes a 1e-4; tal cual, otros FS), `::…the_out_of_plane_angle_of_the_reference_gives_its_factors_of_safety_with_its_sign_changed` | verde |
| 41 (el dibujo, RF-34) | `test_support_preview::test_decision41_the_pattern_drawn_is_the_one_computed` (cuatro orientaciones, con ángulo fuera del plano), `::…while_adding_the_pattern_goes_round_the_boundary_from_its_top`, `::…a_pattern_too_dense_to_read_draws_part_of_the_same_pattern`, `::…the_bolts_of_the_ends_drawn_are_those_computed_mirrored_at_the_far_end`, `::test_rf34_the_dialog_of_a_pattern_draws_its_bolts_with_what_is_typed` (sigue al trend, al plunge, al ángulo y a la longitud; atenuado con un valor que no vale; al editar, sus puntos), `::test_rf34_the_spot_bolt_and_the_ends_draw_theirs_and_a_shaft_names_its_roof_and_floor` | verde |
| 42 (el dato emergente, RF-35) | `::test_rf35_each_angle_says_its_positive_sense_and_the_reason_goes_first`, `::test_rf34_rf35_the_dialog_reads_in_spanish_and_paints_in_the_dark_theme`, `test_bolt_orientation_sense::test_decision42_the_agents_read_the_sense_of_the_angles_in_the_guide_of_the_server` | verde |

Capturas offscreen (`QT_QPA_FONTDIR=C:/Windows/Fonts`) de los cuatro diálogos al añadir y al editar, en túnel y en pozo,
en inglés y español y en los dos temas: el mayor, la malla al editar, 782 × 619 px, cabe en 1366 × 768. Se leen enteros.


## Validación del cambio (7) del 2026-12-23 (Revisión 01, R01-24)

Con la `v0.1.25`, sin `--dev-core`. `test_design_values_r01_24.py::test_rf3_the_bolt_editor_shows_the_factors_of_the_standard_of_the_project`
(sin norma y con el Eurocódigo 7, DA1-2: 1,1 en los tres) y `::test_decision45_bolt_information_says_the_force_is_a_design_value`,
en verde. Suite entera: la de la spec 005 (validación del cambio (5) del mismo día).
