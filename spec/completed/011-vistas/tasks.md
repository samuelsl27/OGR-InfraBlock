# Tareas 011 — Vistas

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca `[x]` al terminarla con la suite en
verde. Una tarea cada vez (la propietaria pidió el 2026-12-11 seguir hasta completar la spec).

- [x] **T1** Las caras de cada cuña en el resultado «wedges» (`measures` y `Wedge.faces`) — RF-6, RF-24
  - Hecho cuando: `test_views_scene.py` (caras de cada clase; Tutorial 01: volúmenes y áreas libres de la referencia
    desde los polígonos) en verde.
- [x] **T2** La escena 3D en el núcleo: tramo dibujado, tubo, superficies extruidas, cuñas colocadas (frentes en sus
  extremos), direcciones de separación, bulones (los que actúan y todos) — RF-6, RF-10–RF-14
  - Hecho cuando: `test_views_scene.py` (vértices en z = 0, frentes en los extremos, cuña [8] hacia abajo, cuña estable
    por su cara, bulones atados y todos) en verde.
- [x] **T3** La parte `views` (opciones y anotaciones), formato 11 con su migración y `tests/data/format_v11.ogrib`;
  medidas de una anotación; mensajes con su español — RF-19, RF-21, RF-25
  - Hecho cuando: `test_views_model.py` y `test_project_file.py` en verde.
- [x] **T4** API: `views_get`, `display_set`, `annotation_add`, `annotation_edit`, `annotation_delete`,
  `annotations_shown`; `wedge_face_pressures` y `wedge_water_get` — RF-17, RF-19, RF-21, RF-24
  - Hecho cuando: `test_api_views.py` en verde.
- [x] **T5** El selector: pila central, acciones de «View» Ctrl+1…Ctrl+6, desplegable de la barra, gris con su motivo,
  creación perezosa; la página «Vista 3D» con sus datos (colores, nombres, filtradas, recortes, título del pozo) —
  RF-1, RF-2, RF-6, RF-9, RF-11
  - Hecho cuando: `test_views_window.py` (selector) y `test_view3d_pages.py` (datos de la Vista 3D) en verde.
- [x] **T6** El panel de la vista: visibilidad de cuñas y de bulones (con modo de rotura), traslación (deslizador,
  rueda, volver), órdenes de cámara («Previous View», cuatro vistas y cada una, «Reset Rotation», «North Up») y menú
  contextual de una cuña (ocultar, mostrar, escalar) — RF-7, RF-12–RF-14
  - Hecho cuando: `test_view3d_pages.py` (visibilidad, bulones, traslación de la cuña [8], cámaras, menú) en verde.
- [x] **T7** Coordenadas del cursor en los paneles ortogonales; datos emergentes (modo y textos) en 3D y en 2D —
  RF-8, RF-18
  - Hecho cuando: `test_view3d_pages.py` (coordenadas) y `test_views_window.py` (datos emergentes) en verde.
- [x] **T8** «Cuña a cuña», «Cuñas de frente» y «Frontal y perspectiva», con cámaras enlazadas — RF-10, RF-11
  - Hecho cuando: `test_view3d_pages.py` (una perspectiva por cuña, datos debajo, enlace, frentes, gris sin frentes)
    en verde.
- [x] **T9** La estereográfica: juntas, eje, campos y arrastre editan las juntas en un paso — RF-4, RF-5
  - Hecho cuando: `test_views_window.py` (estereográfica) en verde.
- [x] **T10** Opciones de visualización: diálogo, escala de grises en todas las vistas, «Defaults»; regla 7 — RF-9,
  RF-19
  - Hecho cuando: `test_views_window.py` (opciones) en verde.
- [x] **T11** Contornos de tensión y de agua sobre las caras de junta, leyenda y «Contour Options» — RF-17
  - Hecho cuando: `test_view3d_pages.py` (contornos) en verde.
- [x] **T12** Medir longitudes y ángulos en 3D — RF-16
  - Hecho cuando: `test_view3d_pages.py` (medida) en verde.
- [x] **T13** Animación — RF-15
  - Hecho cuando: `test_view3d_pages.py` (animación) en verde.
- [x] **T14** Reglas de la sección; el pintado y el toque de las anotaciones; las órdenes de las herramientas — RF-3,
  RF-20
  - Hecho cuando: `test_annotations_window.py` (reglas, cada herramienta) en verde.
- [x] **T15** Editar anotaciones: elegir, mover, cambiar un punto, formato, copiar, ocultar, mostrar todas, borrar,
  imagen que falta y volver a enlazarla — RF-21
  - Hecho cuando: `test_annotations_window.py` (edición) en verde.
- [x] **T16** Exportar y copiar la vista activa (PNG/SVG, escala) — RF-22
  - Hecho cuando: `test_views_window.py` (exportar y copiar) en verde.
- [x] **T17** Ventanas de vista y «Move Spot Bolts...» — RF-13, RF-23
  - Hecho cuando: `test_views_window.py` (ventana de vista, bulones sueltos) en verde.
- [x] **T18** Tiempos y petición a OGR-CoreBlock — RNF
  - Hecho cuando: `test_views_timing.py` en verde y la petición escrita en `../../Promps/`.

Cambio del 2026-12-11 (RF-2, RF-13, RF-16, RF-18; decisiones 41 a 48 de la spec), pedido por la propietaria tras
cerrarla, con OGR-CoreBlock `v0.1.3`. Spec, plan y tareas redactados el 2026-12-11; la propietaria pidió implementarlas
todas hasta terminar.

- [x] **T19** Las cámaras con `set_camera` y los datos con `set_data(..., keep_cameras)`. El encuadre solo vuelve si
  cambia lo que se encuadra: tubo, superficies y cuñas dibujadas (decisión 41) — RF-7, RF-10, RF-15
  - Hecho cuando: `test_view3d_pages.py` en verde, con los tests de cámara de siempre («Reset Rotation», «North Up»,
    cámaras enlazadas, animación) por `set_camera`, un bulón editado que no vuelve a encuadrar y otra sección que sí.
- [x] **T20** El dato emergente de un bulón en 3D y los bulones que se eligen (decisión 45) — RF-18
  - Hecho cuando: `test_view3d_pages.py` (el texto de un bulón con «Min», «Max» y «None»; el de un bulón que actúa,
    con su cuña y su modo) en verde.
- [x] **T21** El bulón suelto movido, en el núcleo: `local_trend_plunge`, `spot_segments` y `moved_spot_bolt`
  (decisión 42) — RF-13
  - Hecho cuando: `test_views_scene.py` en verde con las soluciones cerradas del plan: traslación a lo largo del eje,
    «normal» a «trend y plunge», el final a un punto conocido, el espejo del frente lejano, el bulón de frente fuera
    de la sección y la inversa de `local_direction`.
- [x] **T22** El modo «Move Spot Bolts» con asas: capa `spots`, asas de cabeza y final, lectura en vivo, soltar en
  un paso, cancelar, Escape. La orden marcable y «Edit Spot Bolts...» con la lista (decisión 42) — RF-13
  - Hecho cuando: `test_view3d_pages.py` (capa y asas solo en el modo; `handle_moved` no da datos;
    `handle_released` cambia el bulón y se deshace; un bulón de frente fuera de la sección vuelve con su mensaje) y
    `test_views_window.py` (las dos órdenes en «View» y en el buscador, grises sin bulones sueltos) en verde.
- [x] **T23** El menú contextual de un bulón suelto en 3D: mover, editar y borrar (decisión 43) — RF-13
  - Hecho cuando: `test_views_window.py` (las tres entradas sobre un bulón suelto, ninguna sobre uno de malla;
    borrar en un paso que se deshace) en verde.
- [x] **T24** La medida con asas A, B y C: lectura en vivo, el punto al soltar, el clic sobre un asa que no pone
  otro punto, las componentes ΔX, ΔY y ΔZ (decisión 44) — RF-16
  - Hecho cuando: `test_views_scene.py` (componentes) y `test_view3d_pages.py` (asas con dos y tres puntos, soltar
    mueve el punto sin encuadrar, cancelar deja la lectura de antes) en verde.
- [x] **T25** El enganche de la medida por clases: las tres órdenes en «View» y en el menú contextual mientras se
  mide, para las asas y para los clics (decisión 44) — RF-16
  - Hecho cuando: `test_views_scene.py` (`snap_points` por clase), `test_view3d_pages.py` (con las cuñas apagadas, el
    clic y el asa no se enganchan a una cuña: regla 7) y `test_views_window.py` (órdenes en los menús) en verde.
- [x] **T26** Los nombres de panel con el eje a 70° o más (decisión 47) — RF-2
  - Hecho cuando: `test_view3d_pages.py` (a 75° el alzado se llama «Side»/«Perfil»; a 30°, como antes; el idioma
    cambia el nombre sin encuadrar) en verde.
- [x] **T27** Validación del cambio: textos, acciones e inventario, capturas offscreen de las asas, la respuesta a
  OGR-CoreBlock con el resultado — todos los RF del cambio
  - Hecho cuando: la suite entera pasa con OGR-CoreBlock `v0.1.3`, la tabla «Validación del cambio del 2026-12-11»
    está escrita y la sección «Respuesta de OGR InfraBlock» del aviso de OGR-CoreBlock dice el commit y el resultado.

## Validación

2026-12-11, suite entera en verde: **823 tests, 0 fallos** (`QT_QPA_PLATFORM=offscreen .venv\Scripts\python
tests\_runner.py`, 48 s, 14 de tiempos al final), contra OGR-CoreBlock `v0.1.2`. 65 tests nuevos de esta spec.

**Anomalía (regla 6), no de esta spec:** `test_scaling_timing.py::test_the_quick_start_tutorial_scaled_by_a_trace_takes_less_than_600_ms`
falló en una corrida anterior de la suite el mismo día (pasa solo y en la última corrida). Medido hoy en este equipo el mismo cálculo **sin** los cambios de esta spec
(`git stash` de `solid.py` y `compute.py`): 563–596 ms; con ellos, 549–558 ms (las caras de cada cuña se leen solo al
escribir el resultado). La 010 lo midió en ~400 ms el 2026-12-09: el margen de su umbral de 600 ms se ha estrechado
en el equipo, no por esta spec. No se ha tocado el test; queda para la propietaria (subir el umbral o mirar el equipo).

| RF | Test | Resultado |
|---|---|---|
| RF-1 | `test_views_window` (cada vista una acción de «View» con Ctrl+1…Ctrl+8 y una entrada del desplegable; ninguna vista 3D hecha al empezar; elegir una la muestra, marca su acción y el desplegable; un diseñador vuelve a la vista de la sección; una orden de dibujo la trae al frente) | verde |
| RF-2 | `test_view3d_pages` («Plan», «Perspective», «Front», «Side» / «Planta», «Perspectiva», «Alzado», «Perfil») | verde |
| RF-3 | `test_annotations_window` (las reglas marcan el paso de la rejilla, escriben con 60 px o más entre valores y en la unidad del proyecto, también en pies) | verde |
| RF-4 | `test_views_window` (juntas de la combinación en su color y editables, la cuarta gris discontinua; el eje con su trazo y su cruz; sin juntas sin usar y en igual área con las opciones) | verde |
| RF-5 | `test_views_window` (un campo y un arrastre cambian la junta en un paso «Joint orientation» que recalcula y se deshace) | verde |
| RF-6 | `test_views_scene` (Tutorial 01: volúmenes, áreas en la excavación y áreas de junta de la referencia desde los polígonos que se dibujan; vértices en z = 0, frentes en sus extremos, tubo de la excavación), `test_view3d_pages` (cuñas en su color con su número, filtrada en gris, «3s» escalada, sin sección o sin resultado dice por qué, el pozo lo dice; los colores no reencuadran y la geometría sí; pinta con OpenGL) | verde |
| RF-7 | `test_view3d_pages` («North Up», «Reset Rotation», «Previous View», cada vista sola, cuatro vistas; grises fuera de una vista 3D con su motivo) | verde |
| RF-8 | `test_view3d_pages` (X, Z en planta; X, Y en alzado; Z, Y en perfil, en el foco del panel y un píxel al lado; nada en perspectiva) | verde |
| RF-9 | `test_view3d_pages` (caras de junta en el color de su junta con la opción; caras de recorte en gris) | verde |
| RF-10 | `test_view3d_pages` (una perspectiva por cuña con su encabezado «Roof [8] — FS 0.000» y sus datos; cámaras enlazadas y desenlazadas) | verde |
| RF-11 | `test_views_window` («Cuñas de frente» gris con su motivo sin cuñas de frente, «Frontal y perspectiva» no), `test_view3d_pages` (las dos de frente con la excavación; alzado y perspectiva con la visibilidad del panel) | verde |
| RF-12 | `test_view3d_pages` (todas, perímetro, frente, FS < diseño, ninguna, elegidas; ocultar una desde su menú; las mismas en «View»; «Scale Wedge Roof [8]...» abre el escalado con ella) | verde |
| RF-13 | `test_views_scene` (los que actúan atados a su cuña, también los de los frentes; todos a lo largo del túnel dibujado), `test_view3d_pages` (visibilidad cortando, todos, ninguno y por modo de rotura), `test_views_window` («Move Spot Bolts...»: la lista, su diálogo de la 009 y el bulón movido en 3D) | verde |
| RF-14 | `test_view3d_pages` (el deslizador; **la cuña [8] separada al máximo se mueve la diagonal por (0, 0, −1)**; Mayús+rueda 10 %, Ctrl+rueda 1 %; volver a su sitio) | verde |
| RF-15 | `test_view3d_pages` (no modal; salen al máximo y vuelven; la perspectiva gira y la planta no; Escape cierra y deja la separación de antes) | verde |
| RF-16 | `test_views_scene` (longitud, trend/plunge, ángulo y coordenadas locales con soluciones cerradas), `test_view3d_pages` (tres clics a 3 px de vértices de la cuña [8] se enganchan a ellos; el texto, el segmento en la vista; Escape termina) | verde |
| RF-17 | `test_api_views` (presión constante igual en todos los triángulos y su fuerza la del resultado; por cota, γw (h − y) en cada centro), `test_view3d_pages` (contornos de agua sobre las caras de junta que se mueven con su cuña, leyenda, triángulos; tensiones solo con el campo en uso y en las de perímetro; rango fijado de «Contour Options») | verde |
| RF-18 | `test_view3d_pages` (máx., mín. y ninguno en una cuña en 3D; vértice de la sección y cuña de un diseñador en 2D) | verde |
| RF-19 | `test_views_model`, `test_api_views` (un paso que no deja desfasados los resultados y se deshace), `test_views_window` (color y opacidad de la excavación, tamaño de los bulones de frente, gris en todas las vistas y de vuelta; «Defaults» para los proyectos nuevos y los del programa) | verde |
| RF-20 | `test_annotations_window` (cada herramienta con sus puntos, polilínea y polígono con Intro, lápiz arrastrando, texto con su diálogo, en un diseñador en el diseñador; grises en 3D; imagen centrada con su proporción; el texto de las cotas) | verde |
| RF-21 | `test_annotations_window` (elegir con un clic, mover arrastrando, cambiar un punto; formato, copia, ocultar, mostrar todas, borrar con Supr y deshacer; menú y doble clic; imagen que falta marcada y vuelta a enlazar, ruta relativa primero), `test_api_views`, `test_views_model` | verde |
| RF-22 | `test_views_window` (PNG a 2× y 3×, SVG de la sección y de la estereográfica, copiar al portapapeles; una vista 3D solo PNG, con su tamaño a 2×) | verde |
| RF-23 | `test_views_window` (otra ventana del proyecto con sus vistas y sus controles; sigue el modelo; su separación propia; en «Window»; se cierra con el proyecto) | verde |
| RF-24 | `test_views_scene` (las caras de cada clase en el resultado, las de recorte con su origen), `test_api_views` | verde |
| RF-25 | `test_views_model` (formato 11 de ida y vuelta, la 10 abre con las opciones por defecto; nada cambia la huella del modelo), `test_project_file` y las pruebas de versión de las specs anteriores, ahora contra `format_v11.ogrib` | verde |
| RNF | `test_views_timing`: una imagen de la vista 3D con seis cuñas, la excavación y 510 bulones, **6–8 ms** (< 33 ms); redibujar tras recalcular, **~110 ms** (< 400 ms); `test_start`: la primera ventana en menos de 5 s, sin cargar VTK | verde |

Capturas offscreen de cada vista con el Tutorial 01 (con una malla de bulones, una cota y un texto), en inglés y español y
en los temas claro y oscuro: 28 imágenes, para la revisión de la propietaria (no se versionan).

Falta, para cerrar: la demostración manual con pantalla (girar, separar, medir, anotar, exportar), la confirmación de C-014
y C-015 con la `v0.1.2` y la revisión de las decisiones 1 a 40 (las marcadas **[SIN FUENTE]**).

## Validación del cambio del 2026-12-11 (RF-2, RF-13, RF-16, RF-18)

Contra OGR-CoreBlock `v0.1.3`, instalada desde la etiqueta. Hay 14 tests nuevos y uno cambiado:
`test_rf13_edit_spot_bolts_lists_them_and_opens_their_dialog`, que antes se llamaba
`test_rf13_move_spot_bolts_lists_them_and_opens_their_dialog`, porque la lista pasa a «Edit Spot Bolts...». Las
reglas no se ofrecen (decisión 46) y no tienen test: no hay nada que probar.

Suite entera, 2026-12-11:
- **Sin los tests de tiempos** (`--skip-timed`): **823 pasados, 0 fallos**, 14 omitidos.
- **Entera:** 834 pasados y 3 fallos, los tres de tiempos y de otras specs:
  - `test_scaling_timing`, los dos (1114 ms frente a 600; 14,9 ms frente a 10);
  - `test_boundaries_timing` (403 ms frente a 400). Repetido solo, pasa.

  Los de esta spec pasan (`test_views_timing`: la imagen 3D por debajo de 33 ms y el redibujo por debajo de 400 ms).
  `test_scaling_timing` también falla en el commit `6127a56` sin este cambio (1128 ms y 994 ms, medido el mismo día
  con `git stash`). Esa mañana pasaba con la máquina libre (823 de 823). El cambio no toca el escalado: es la carga
  del equipo (un servidor local de modelos de lenguaje abierto; OGR-CoreBlock vio lo mismo). La serie de tiempos queda
  para repetirla con la máquina libre.

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-2 (nombres con el eje empinado) | `test_view3d_pages::test_change_rf2_from_70_degrees_of_plunge_the_front_is_named_side_and_the_plan_keeps_its_name`: a 75°, el alzado se llama «Side»/«Perfil» y la planta conserva su nombre; el idioma no vuelve a encuadrar; a 69°, como antes; un pozo, siempre | verde |
| RF-7 (cámaras, decisión 41) | `test_view3d_pages::test_change_rf13_editing_a_bolt_keeps_the_cameras_and_the_cameras_are_set_through_the_view` y los de siempre: «Reset Rotation», «North Up», cámaras enlazadas y animación, ahora por `set_camera` | verde |
| RF-13 (bulones sueltos con asas) | En `test_views_scene` (soluciones cerradas): `test_change_the_local_trend_and_plunge_of_a_direction_undo_local_direction`, `test_change_a_spot_bolt_moved_by_its_head_is_translated_and_keeps_its_direction_and_length`, `test_change_a_spot_bolt_moved_by_its_end_takes_that_trend_plunge_and_length` y `test_change_an_end_spot_bolt_moves_on_its_face_and_the_far_end_is_mirrored_back`. En `test_view3d_pages`: `test_change_rf13_move_spot_bolts_puts_a_red_head_and_a_blue_end_on_each_spot_bolt`, `test_change_rf13_letting_a_handle_go_moves_the_spot_bolt_in_one_step_and_dragging_gives_no_data` y `test_change_rf13_the_menu_of_a_spot_bolt_moves_edits_and_deletes_it`. En `test_views_window`: `test_rf13_edit_spot_bolts_lists_them_and_opens_their_dialog` | verde |
| RF-16 (medida con asas y enganche) | `test_views_scene::test_change_a_measure_gives_the_components_along_the_local_axes_and_snaps_by_class`; en `test_view3d_pages`: `test_change_rf16_the_points_of_a_measure_have_handles_that_move_them_and_the_readout_follows` y `test_change_rf16_rule7_turning_off_the_snap_to_the_wedges_moves_the_point_a_click_takes` (regla 7); `test_views_window::test_change_rule3_the_snap_of_the_measure_is_a_submenu_of_view_and_in_the_menu_of_a_3d_view_while_measuring` | verde |
| RF-18 (dato emergente de un bulón en 3D) | `test_view3d_pages::test_change_rf18_a_bolt_in_3d_has_its_data_tip_as_the_mode_says_and_can_be_chosen`: «Max», «Min» y «None» | verde |
| Reglas 2, 3 y 9 | `test_i18n`, `test_actions`, `test_inventory` y `test_rules`, con las órdenes nuevas en «View», en el buscador y en el inventario | verde |

**Capturas offscreen** (fuera del repositorio), con el Tutorial 01, un bulón suelto de perímetro y otro de frente, en
inglés y español y en tema claro y oscuro:
- asas de los bulones: la cabeza roja y el final azul, en los cuatro paneles;
- medida A-B-C: A roja, B gris y C azul, con la lectura en español («Componentes A→B: ΔX …»);
- eje de 80°: el alzado se rotula «Perfil».

Un hallazgo durante las capturas, ya corregido en la spec (decisión 44): con el color de selección del tema claro, el
asa de B se confundía con la azul del final, así que pasa a gris.

La revisión con pantalla (arrastrar de verdad las asas con el ratón) queda para la propietaria, como la de la spec.
Los arrastres de los tests emiten las señales de OGR-CoreBlock (`handle_moved` y `handle_released`); OGR-CoreBlock
prueba en su suite el gesto del ratón que las emite.

Un detalle de OGR-CoreBlock visto en las capturas en español, que no es de este cambio: el rótulo «ARRIBA» del cubo de
orientación y de los ejes no cabe en su caja.

Cambio del 2026-12-11 (2) (RF-6; decisiones 49 a 52), con OGR-CoreBlock `v0.1.4`, pedido por la propietaria tras su
aviso.

- [x] **T28** Las reglas en los datos de la vista 3D: ejes locales, origen y unidad; encendidas solo con plunge ≤ 5° o
  ≥ 85° — RF-6
  - Hecho cuando: `test_view3d_pages.py` (los ejes son los de `scene.frame`, la unidad la del proyecto, `show_rulers`
    con plunge 0, 90 y no con 30) en verde.
- [x] **T29** La orden «Rulers in Orthogonal Views» en «View», gris con su motivo; regla 7; inventario y textos — RF-6
  - Hecho cuando: `test_views_window.py` (la orden apaga y enciende las reglas de cada vista, gris fuera de 3D y con un
    eje inclinado, con su motivo), `test_actions.py`, `test_inventory.py` y `test_i18n.py` en verde.
- [x] **T30** Validación del cambio y respuesta a OGR-CoreBlock — RF-6
  - Hecho cuando: la suite entera en verde, capturas en los dos idiomas y temas, y la respuesta escrita en el aviso.

Cambio del 2026-12-17 (decisión 54):

- [x] **T31** Las vistas con `frame="all"` y «Encuadrar todo» en el menú contextual — RF-7 (decisión 54)
  - Hecho cuando: `test_view3d_pages.py` y `test_views_window.py` en verde con el encuadre nuevo.
- [x] **T32** Validación del cambio — RF-7
  - Hecho cuando: la suite entera en verde.

Cambio del 2026-12-20 (Revisión 01, R01-26; decisión 55):

- [x] **T33** Los tests de repintado en la ventana (`tests/test_view3d_repaint.py`): las cuatro páginas 3D, los tres
  escalados de la revisión, el panel lateral, el clic, varios cambios seguidos, una página detrás y la ventana de
  vistas — RF-6, RF-10, RF-11, RF-14, RF-19, RF-23 (decisión 55)
  - Hecho cuando: los siete tests en verde con la `v0.1.19` y, con el defecto del núcleo puesto en memoria (prueba a
    mano, sin guardar), los de datos, opciones, cambios seguidos y ventana de vistas en rojo.
- [x] **T34** Validación del cambio — RF-6
  - Hecho cuando: la suite entera en verde.

Cambio (2) del 2026-12-20 (Revisión 01, R01-07; decisiones 56 a 58):

- [x] **T35** El alto de los paneles: el de la vista a la medida de su página, el del eje fijo, las casillas de
  «Chosen Wedges» solo con esa elección (`gui/view_panel.py`, `axis_panel.py`, `wedges_panel.py`), con
  `tests/test_side_panel.py` — decisión 56
  - Hecho cuando: en la sección el panel de la vista mide su línea; en 3D no pasa de su contenido y lo devuelve al
    salir; en 1366×697 la lista conserva su mínimo; cuatro cuñas del Tutorial 01 enteras a 1920×1009 en todas las vistas.
- [x] **T36** Las opciones de los diseñadores y la visibilidad de cuñas en el de perímetro (`view_panel.py`,
  `views_window.py`, `support_window.py`, `support_drawing.py`) — RF-12, RF-13 (decisión 57)
  - Hecho cuando: ocultar una cuña la quita del diseñador de perímetro; el desplegable de frentes cambia el de frentes;
    el submenú de «View» habilitado en el de perímetro.
- [x] **T37** El reparto recordado (`main_window.py`, `app.py`) — decisión 58
  - Hecho cuando: una ventana nueva toma el ancho y los paneles ocultos de la última cerrada; el cambio de idioma los
    conserva; un estado ilegible se ignora.
- [x] **T38** Validación del cambio — RF-12, RF-13
  - Hecho cuando: la suite entera en verde.

Cambio (3) del 2026-12-20 (Revisión 01, R01-08; decisiones 59 a 62):

- [x] **T39** Los datos del bulón que actúa y la gunita en la escena (`core/views/scene.py`), los diagramas y las
  intersecciones (`core/views/diagrams.py`), con `tests/test_views_scene.py` y `tests/test_bolt_diagrams.py` —
  RF-13, RF-18 (decisiones 60 a 62)
  - Hecho cuando: el anclaje mecánico horizontal y el Swellex del tutorial con «stripping, tensile, pullout» en forma
    cerrada; la gunita con la capa más interior, hacia el hueco, a lo largo del túnel.
- [x] **T40** La gunita, los diagramas y las cruces en las vistas 3D, sus dos órdenes, las casillas y la leyenda
  (`view3d_pages.py`, `views_window.py`, `view_panel.py`, `actions.py`), con `tests/test_view3d_support.py` — RF-13
  (decisiones 60 y 61)
  - Hecho cuando: los datos de la vista los llevan, atados a su cuña; órdenes y panel a la par; gris con la escala de
    grises; las órdenes grises fuera de 3D con su motivo.
- [x] **T41** El menú y el doble clic de todo bulón y su dato emergente (`view3d_input.py`, `views_window.py`,
  `data_tips.py`) — RF-13, RF-18 (decisiones 59 y 62)
  - Hecho cuando: el menú de un bulón de la malla edita, borra y da sus propiedades y los diagramas; el doble clic sobre
    él lo edita y fuera maximiza; el dato emergente con 0.083 m, 4.917 m, 0.08754 MN y 0.8754.
- [x] **T42** Validación del cambio — RF-13, RF-18
  - Hecho cuando: la suite entera en verde.
- [x] **T43** Las aristas de las cuñas con contornos (`gui/view3d_pages.py`, `wedge_edges`) — RF-17 (decisión 63;
  Revisión 01, R01-28)
  - Hecho cuando: `test_view3d_pages.py::test_decision63_…` (dos) en verde.
- [x] **T44** Los nombres de las vistas de un eje empinado y de la planta de un pozo, sin rótulo arriba — RF-2
  (decisión 64)
  - Hecho cuando: `test_view3d_pages.py::test_change_rf2_from_70_degrees_…` y `::test_the_3d_view_without_a_section_…`
    en verde, en inglés y en español.
- [x] **T45** El vértice de cada cuña en la escena (`WedgeSolid.apex`) y su número junto a él (`gui/view3d_local.py`) —
  RF-26 (decisión 65; Revisión 01, R01-10)
  - Hecho cuando: `test_view3d_labels.py::test_decision65_…` en verde, a menos de 20 px en las cuatro vistas.
- [x] **T46** Los contornos sin luz, lo que rodea a las cuñas en líneas y las aristas de todas — RF-17 (decisión 66)
  - Hecho cuando: `test_view3d_contours.py::test_decision66_…` (tres) en verde.
- [x] **T47** «Fit Legend to Central Range» en el panel y en «View ▸ Contours», su nota y sus motivos — RF-27 (decisión 67)
  - Hecho cuando: `test_view3d_contours.py::test_decision67_…` en verde; la casilla mueve la leyenda (regla 7).
- [x] **T48** El test de la cuña entera en «Multi Perspective» — RF-2 (decisión 68)
  - Hecho cuando: `test_view3d_labels.py::test_decision68_…` en verde.
- [x] **T49** Validación del cambio — RF-17, RF-26, RF-27
- [x] **T50** Las caras sin valores en gris mientras hay contornos — RF-17 (decisión 69)

Cambio (6) del 2026-12-23 (Revisión 01, R01-35):

- [x] **T51** La semejanza, la caja y el tamaño del fichero en el núcleo; `image_scale` — RF-28 (decisión 70)
- [x] **T52** El giro y el formato 18 — RF-28 (decisión 71)
- [x] **T53** Pintar y tocar la imagen girada, debajo de la sección y leída una vez — RF-28 (decisiones 72 a 74)
- [x] **T54** La orden «Scale Image...» y su diálogo — RF-28 (decisión 70)
- [x] **T55** Validación del cambio (`tests/test_tracing.py`): la sección del tutorial 06 del programa de referencia,
  dibujada girada en una imagen y calcada con el ratón, a menos de un píxel de sus coordenadas — RF-28
  - Hecho cuando: `test_view3d_contours.py::test_decision69_…` en verde (en rojo con los colores de antes).

Cambio (7) del 2026-12-24 (OGR-CoreBlock `v0.1.27`):

- [x] **T56** `label_point` y `flat_fields` del núcleo, sin `gui/view3d_local.py` — RF-17, RF-26 (decisión 75)
  - Hecho cuando: `test_view3d_labels.py::test_decision65_…` y `::test_decision75_…` y
    `test_view3d_contours.py::test_decision66_…` en verde.
- [x] **T57** Validación del cambio, en la de la spec 001 (T69) — RF-17, RF-26

## Validación del cambio del 2026-12-11 (2)

Con OGR-CoreBlock `v0.1.4` (fijada en `4449d97`). Suite entera: **Passed: 899  Failed: 0** (3 tests nuevos).

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-6 (reglas en los ejes locales; decisiones 49, 50) | `test_view3d_pages::test_change2_rf6_the_rulers_take_the_local_axes_the_unit_of_the_project_and_only_a_level_or_vertical_axis`: ejes de `scene.frame` llamados X, Y, Z, origen 0, unidad del proyecto (m y ft), encendidas con plunge 0, 4° y en un pozo, apagadas con 30° | verde |
| RF-6 (la orden; decisión 51; reglas 3 y 7) | `test_views_window::test_change2_rule3_rule7_the_rulers_are_an_order_of_view_grey_with_its_reason`: gris fuera de 3D y con 30° con su motivo; apagarla quita las reglas | verde |
| RF-6, RF-7 (las cámaras siguen el trend; decisión 53) | `test_view3d_pages::test_change2_the_front_looks_along_the_axis_and_turns_with_it_so_every_orthogonal_panel_has_its_rulers` | verde |

Capturas offscreen (fuera del repositorio) del Tutorial 01 (trend 45, plunge 0) en inglés y español, claro y oscuro: la
planta numera X abajo (250–290 m) y Z a la izquierda creciendo hacia abajo; el alzado mira a lo largo del túnel y numera
X e Y con las cifras de la sección (264,5–277,5 m, 303–320 m); el perfil numera Z creciendo hacia la izquierda e Y. Lo
mismo que la barra de estado (RF-8).

## Validación del cambio del 2026-12-20 (Revisión 01, R01-26)

Con OGR-CoreBlock `v0.1.19`, instalada desde la etiqueta (el arreglo llegó en la `v0.1.10`), sin `--dev-core`. Ningún
archivo de `ogr_infrablock/` cambia; siete tests nuevos.

Suite entera (en paralelo, con unos 99 procesos de Python de otras sesiones en la máquina): **Passed 1145, Failed 1**.
El fallo es de tiempos y ajeno al cambio, que no toca código: `test_scaling_timing.py::test_the_quick_start_tutorial_scaled_by_a_trace_takes_less_than_1000_ms`
(1559 ms; solo, tres veces, 1487–1938 ms). Es el mismo que fallaba con la máquina cargada en las validaciones de R01-17
y R01-36. Conviene repetirlo con la máquina libre. Los tests de la regla 9 y de la cabecera SPDX, en verde.

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-6, RF-10, RF-11 (un resultado nuevo en cada página 3D) | `test_view3d_repaint::test_decision55_a_new_result_is_painted_in_each_3d_page_without_the_mouse` (las cuatro páginas, dos escalados seguidos: datos nuevos, al menos un repintado y todo lo pintado es lo nuevo; uno solo, salvo «Multi Perspective», que admite el de Qt) y `::test_decision55_the_painted_wedges_are_those_of_the_wedge_panel` (escalado a 4, 3 y 2 m: las cuñas pintadas son las de la escena, un repintado cada vez, tres dibujos distintos) | verde |
| RF-14, RF-19 (opciones) | `::test_decision55_the_options_of_the_side_panel_are_painted_at_once` (separación 0,6 y opacidad 0,6: un repintado con las opciones nuevas) | verde |
| RF-6 (elegir una cuña) | `::test_decision55_a_wedge_chosen_with_the_mouse_is_painted_chosen` | verde |
| RF-6 (varios cambios, una página detrás) | `::test_decision55_several_changes_in_a_row_paint_once` (escalado, separación y opacidad en la misma vuelta: un repintado con todo), `::test_decision55_a_page_not_in_front_paints_the_new_result_when_shown` (ninguno detrás de la sección; al enseñarla, las cuñas de la escena) | verde |
| RF-23 (ventana de vistas) | `::test_decision55_a_window_of_views_paints_the_new_result` | verde |

Con `_stale()` de OGR-CoreBlock sin su `update()` en memoria (el defecto de la `v0.1.3` a la `v0.1.9`), fallan cinco de
los siete; pasan el del clic (el gesto del ratón repinta por su cuenta) y el de la página detrás (Qt la pinta entera al
enseñarla), como en el test del núcleo.

## Validación del cambio (2) del 2026-12-20 (Revisión 01, R01-07)

Con OGR-CoreBlock `v0.1.19`, sin `--dev-core`. Trece tests nuevos en `tests/test_side_panel.py`. Suite entera (en
paralelo, con unos 135 procesos de Python de otras sesiones): **Passed 1225, Failed 3**, los tres de tiempos y ajenos al
cambio: `test_scaling_timing.py` ×2 y `test_views_timing.py::test_the_3d_view_is_redrawn_after_a_change_that_recomputes_in_less_than_400_ms`
(0,44–0,51 s); repetidos solos tres veces con el cambio y tres sin él, alternando, fallan igual o más sin él (el
redibujo, dos de tres sin el cambio y ninguna con él). Rehacer la tabla de cuñas cuesta 5 ms por recálculo (antes 2).
Los tests de la regla 9, de la cabecera SPDX y de los textos, en verde.

| Decisión | Test que la cubre | Resultado |
|---|---|---|
| 56 (alto de los paneles) | `test_side_panel::test_decision56_in_the_section_the_panel_of_the_view_is_its_line_and_the_list_takes_the_rest`, `::…in_3d_the_panel_of_the_view_is_as_tall_as_its_page_and_gives_it_back` (cuatro cuñas enteras o más a 1920×1009), `::…the_boxes_of_the_chosen_wedges_appear_only_with_chosen_wedges`, `::…the_triangles_and_the_options_of_the_contours_appear_only_with_a_contour`, `::…in_a_short_window_the_list_keeps_its_least_and_the_panel_of_the_view_scrolls`, `::…the_panel_of_the_axis_is_as_tall_as_its_fields`, `::…a_floating_panel_of_the_view_changes_view_without_failing`; sin el tope, tres en rojo | verde |
| 57 (diseñadores, RF-12, RF-13) | `::test_decision57_the_perimeter_designer_offers_and_draws_the_wedges_and_the_bolts_chosen`, `::…the_end_designer_offers_its_end_wedges_and_the_bolts`, `::…in_spanish_the_designers_read_in_spanish`; sin la visibilidad en `build_scene`, el primero en rojo | verde |
| 58 (reparto recordado) | `::test_decision58_a_new_window_takes_the_panels_as_the_last_one_closed_left_them`, `::…a_new_language_keeps_the_panels_of_the_window`, `::…a_state_that_does_not_read_leaves_the_panels_as_they_start`; sin guardar al cerrar, el primero en rojo | verde |

Medido en la ventana real con la letra de Windows (guion de la revisión, Tutorial 01 a 1920×1009, inglés y español):
antes, el panel de la vista 567 px y la lista 56 px en todas las vistas, ninguna cuña entera; después, las seis enteras
en todas (3D: panel de la vista 340 px, lista 293 px). Una ventana de 1100×700 ya no crece de alto por el panel de la
vista: `test_section_view.py::test_style_and_colour_change_what_is_painted` buscaba un píxel #ff0000 exacto de la
rejilla, que con la vista a su alto cae entre píxeles y sale suavizado; mira ahora el tono (con la rejilla sin color,
ninguno).

## Validación del cambio (3) del 2026-12-20 (Revisión 01, R01-08)

Con OGR-CoreBlock `v0.1.19`, sin `--dev-core`; la misma corrida de la suite que la spec 009 (**Passed 1255, Failed 4**,
los cuatro de tiempos que ya fallaban antes del cambio).
Tests nuevos: `test_bolt_diagrams.py` (5), `test_view3d_support.py` (5) y dos en `test_views_scene.py`.

| Decisión | Test que la cubre | Resultado |
|---|---|---|
| 59 (menú y doble clic en 3D) | `test_view3d_support::test_decision59_the_menu_of_a_bolt_of_a_pattern_in_3d_edits_deletes_and_gives_its_properties`, `::…a_double_click_on_a_bolt_opens_its_dialog_and_elsewhere_maximizes_the_panel`; `test_view3d_pages::test_change_rf13_the_menu_of_a_spot_bolt_moves_edits_and_deletes_it` sigue | verde |
| 60 (diagramas e intersecciones) | `test_bolt_diagrams` (anclaje mecánico horizontal; el Swellex del tutorial: «stripping, tensile, pullout» y su capacidad en forma cerrada min(P + B·x, T, B·(L − x)); corte constante; la dirección; la cruz), `test_view3d_support::test_decision60_…` (capas atadas a su cuña, órdenes y panel a la par, leyenda, gris, grises fuera de 3D) | verde |
| 61 (gunita) | `test_views_scene::test_decision61_the_shotcrete_is_the_stretch_covered_with_the_innermost_layer_moved_into_the_opening`, `test_view3d_support::test_decision61_…` | verde |
| 62 (dato emergente) | `test_views_scene::test_decision62_…`, `test_support_direct::test_decision62_the_tip_of_a_bolt_in_3d_gives_its_length_in_the_wedge_anchorage_force_and_efficiency` | verde |

## Validación del cambio (5) del 2026-12-22, hecha el 2026-12-23 (Revisión 01, R01-10)

Con OGR-CoreBlock `v0.1.25`, sin `--dev-core`. Suite entera: **Passed 1456, Failed 4**, los cuatro de tiempos y con el equipo cargado por
otras sesiones (50–60 % de los 32 núcleos): la cuña homotética (12,9 ms, límite 10), el tutorial 01 escalado (1369 ms,
límite 1000), las cuñas de 40 vértices (119 ms, límite 100) y la vista 3D redibujada (0,55 s, límite 0,40). Con el código
de antes congelado (`git archive HEAD`), alternando en el mismo momento, fallan los cuatro igual: 11,4–12,3 ms,
1330–1390 ms, 106–117 ms y 0,52–0,53 s. En los tres primeros la diferencia está dentro de lo que varían las corridas; el
redibujo cuesta unos 25 ms más (un 4 %), por el halo y por buscar qué vértices quedan tapados.

**Repetida el 2026-12-23 con la decisión 69** (caras sin valores en gris): **Passed 1461, Failed 0** (`-j 8`), también los
cuatro de tiempos de arriba.

| Decisión | Test que la cubre | Resultado |
|---|---|---|
| 65 (número junto al vértice) | `test_view3d_labels::test_decision65_…`: los diez números, a menos de 20 px en las cuatro vistas; separada, escalada, oculta o fuera del panel; vértice tapado; diez en un punto; el halo pintado; `::test_the_local_copy_is_still_needed_…` | verde |
| 66 (contornos sin luz) | `test_view3d_contours::test_decision66_a_face_with_contours_is_painted_with_the_exact_colour_of_its_value_in_the_legend` (el color del píxel contra el del valor del triángulo que se ve en él: 341 de 370, el resto bajo una línea), `::…nothing_has_light_the_surroundings_are_lines…`, `::…every_wedge_has_its_edges…` | verde |
| 67 (rango central) | `test_view3d_contours::test_decision67_…`: el cálculo por área en un caso a mano; la casilla y la orden, la nota y los motivos | verde |
| 68 (cuña entera) | `test_view3d_labels::test_decision68_…` | verde |
| 69 (sin valores, en gris) | `test_view3d_contours::test_decision69_…`: con los triángulos o sin ellos y con los colores de junta; al quitar los contornos vuelven los colores | verde |

Contra el exterior (regla 1): el número junto al vértice es donde lo pone el programa de referencia en sus capturas; en
los seis modelos de la revisión, los de todas las cuñas en las cuatro vistas quedan a 11 px o menos de su vértice (antes,
de 5 a 275 px y varios sin número).
