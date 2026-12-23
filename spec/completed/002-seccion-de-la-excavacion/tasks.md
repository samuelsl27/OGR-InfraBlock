# Tareas 002 — Sección de la excavación

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca `[x]` al terminarla con la
suite en verde. Una tarea cada vez. Plan aprobado el 2026-12-08 (la propietaria pidió seguir hasta
completar la spec).

**Núcleo (sin Qt)**

- [x] **T1** Medidas y forma canónica: área con signo, perímetro, centroide, rectángulo y diagonal,
  relativas al centro; girar a antihoraria y empezar por el vértice de menor (X, Y). — RF-1, RF-2,
  RF-20, RF-22, RNF (polígono regular)
  - Hecho cuando: `test_section_geometry.py` da el área y el perímetro del polígono regular de
    40 lados con error < 1e-12, también con centro UTM, y la forma canónica de un cuadrado horario.
- [x] **T2** Cruces y contactos: tramos no contiguos que se cortan o se tocan, contiguos que vuelven
  sobre sí; los puntos de cruce. — RF-19
  - Hecho cuando: la pajarita da su cruce calculado a mano, el ocho que se toca en un vértice se
    rechaza y un polígono de 400 vértices válido no da cruces.
- [x] **T3** Comprobación y valor `Section`: `check` con la sección canónica, notas (repetidos
  quitados, más de 400, riesgo numérico) y motivos (menos de tres, área nula, cruces, más de 2000);
  `SectionError` con los cruces; mensajes `section.*`. — RF-18–RF-22, RF-34
  - Hecho cuando: `test_section_model.py` cubre cada motivo y cada nota con su mensaje inglés.
- [x] **T4** Círculo y plantillas: segmentos por número o por longitud con mínimo 8 y aviso;
  circular, herradura y baúl; sección por defecto. — RF-8, RF-31, RF-32
  - Hecho cuando: `test_section_templates.py` contrasta las áreas analíticas, la anchura de solera y
    los segmentos ⌈n·θ/2π⌉.
- [x] **T5** Arcos: por tres puntos, por centro y ángulo, por punto final y radio (arco menor, signo
  del radio). — RF-9
  - Hecho cuando: los vértices de cada método están a distancia R del centro (< 1e-12) y empiezan y
    acaban en los puntos dados.
- [x] **T6** La sección en el proyecto y el fichero: parte `section` registrada (lectura con ruta,
  `null`), versión 2 con su conversión desde la 1, `tests/data/format_v2.ogrib`. — RF-32, RF-37
  - Hecho cuando: el ejemplo v2 vuelve byte a byte, el v1 se abre con la sección por defecto, un
    proyecto sin sección vuelve igual y un fichero con una sección que se corta se rechaza con su ruta.
- [x] **T7** Simplificar, limpiar y proyectar sobre el tramo más cercano. — RF-12, RF-16, RF-17
  - Hecho cuando: un círculo de 40 no pierde vértices con la tolerancia por defecto y sí con una
    mayor; vértices casi repetidos se unen en su punto medio; los colineales se quitan; las cuentas
    son las del test.
- [x] **T8** Tabla en texto: leer con coma, punto y coma, tabulador o espacios, cabecera, línea mala
  con su número; escribir con cabecera y unidad. — RF-6, RF-7
  - Hecho cuando: `test_coordinates.py` lee los cuatro separadores y la coma decimal, y la ida y
    vuelta en pies da los mismos metros.

**API**

- [x] **T9** Operaciones `section_get`, `section_set`, `section_template`, `section_delete`,
  `section_check`, con sus pasos con nombre y el recálculo. — RF-11, RF-15, RF-31, RF-36
  - Hecho cuando: `test_api_section.py` pone, sustituye, borra y deshace, un rechazo no cambia el
    proyecto y un análisis de prueba queda desfasado y se recalcula.
- [x] **T10** Operaciones de vértices: añadir (proyectado), mover, borrar, simplificar y limpiar. —
  RF-12–RF-14, RF-16, RF-17, RF-36
  - Hecho cuando: cada una es un paso, y borrar hasta dos vértices o mover hasta cruzar se rechaza
    sin paso.

**DXF**

- [x] **T11** Lector DXF: pares código/valor, LINE, LWPOLYLINE con abombamiento, POLYLINE/VERTEX,
  ARC, CIRCLE, 3D de cota constante, unidades, entidades no leídas, binario rechazado. — RF-27
  - Hecho cuando: `test_dxf.py` lee cada entidad de un DXF escrito en el test con sus coordenadas.
- [x] **T12** Contornos y escritura: encadenar con tolerancia, contornos cerrados, hueco de la cadena
  más larga; escribir R12; ida y vuelta; Tutorial 01 y Tutorial 04. — RF-28–RF-30, RNF
  - Hecho cuando: la ida y vuelta da los mismos vértices < 1e-9 m, el Tutorial 01 sale con sus 17
    vértices y el Tutorial 04 da un contorno cerrado (o se salta sin la carpeta privada).
- [x] **T13** Operaciones `dxf_read`, `dxf_import`, `dxf_export`. — RF-26–RF-30, RF-36
  - Hecho cuando: importar un contorno elegido es un paso «Import DXF» y exportar escribe el fichero.

**Vista**

- [x] **T14** Vista de la sección en la ventana con `OgrStatusBar`: transformación, pintado del
  contorno y los vértices, encuadre al abrir, rueda, botón central, «Encuadrar todo», coordenadas del
  cursor en la unidad del proyecto, redibujo tras cada cambio. — RF-35
  - Hecho cuando: `test_section_view.py` comprueba la ida y vuelta de la transformación, el zoom en
    torno al cursor, el encuadre y «X: … Y: …» en pies con unidades imperiales.
- [x] **T15** Rejilla: automática o dada, puntos o líneas, color, oculta bajo 4 px, preferencias del
  usuario, «Opciones de rejilla...», indicador GRID. — RF-23
  - Hecho cuando: cada opción cambia lo pintado y se recuerda entre sesiones.
- [x] **T16** Enganches: motor de OGR-GUI con la sección y lo que se dibuja, indicadores y acciones de
  «Ver» con Mayús+F9, F8 y F3; F9 sigue calculando. — RF-24
  - Hecho cuando: el punto cae en el vértice, en el tramo, en la rejilla y en ortogonal según los
    indicadores, y las teclas mueven el indicador.
- [x] **T17** «Límites de vista...». — RF-25
  - Hecho cuando: la vista contiene el rectángulo dado en los dos sentidos de la ventana.

**Órdenes y diálogos**

- [x] **T18** Marco de órdenes y «Añadir sección»: puntos por ratón y X,Y, indicación en la barra,
  letras U y C como acciones y escritas en X,Y, clic en el primer vértice, Escape, sustitución sin
  preguntar. — RF-3–RF-5, RF-11
  - Hecho cuando: `test_section_commands.py` dibuja un baúl por clics y por X,Y (absolutos,
    relativos y polares), deshace un vértice, cierra de las tres formas y Escape no cambia nada.
- [x] **T19** «Tabla de coordenadas...» con insertar, borrar, añadir, cortar, copiar, pegar,
  importar y exportar; cerrada sale de la orden. — RF-6, RF-7
  - Hecho cuando: la tabla abre con los vértices ya puestos, pegar desde una hoja da las filas y una
    tabla cerrada pone la sección del Tutorial 01.
- [x] **T20** «Círculo...»: diálogo (centro y punto o centro y radio; número o longitud) y sus pasos;
  solo antes del primer vértice. — RF-8
  - Hecho cuando: las dos definiciones y las dos conversiones dan los vértices de T4 y el mínimo de 8
    se avisa.
- [x] **T21** «Arco...»: diálogo (tres métodos, segmentos) y sus pasos; solo con un vértice. — RF-9
  - Hecho cuando: un baúl dibujado con arco por tres puntos da los vértices de la plantilla.
- [x] **T22** Lo que dice una sección rechazada: motivo en la barra, cruces marcados en la vista hasta
  el siguiente cambio, notas de RF-21 y RF-34. — RF-18, RF-19, RF-21, RF-34
  - Hecho cuando: cerrar una pajarita deja la orden abierta con la marca en el cruce y el motivo.
- [x] **T23** «Plantilla de sección...», «Borrar sección» y el proyecto sin sección (puertas con su
  motivo y texto en la vista). — RF-15, RF-31–RF-33
  - Hecho cuando: cada plantilla se pone en un paso, borrar se deshace con Ctrl+Z y cada orden que
    necesita sección dice por qué está gris.
- [x] **T24** «Añadir vértices». — RF-12
  - Hecho cuando: cada clic añade un vértice proyectado en un paso hasta Intro.
- [x] **T25** Elegir vértices (clic y ventana) y «Mover vértices» de las cuatro formas. — RF-13
  - Hecho cuando: los cuatro movimientos del test dan los vértices esperados en un paso cada uno.
- [x] **T26** «Borrar vértices». — RF-14
  - Hecho cuando: borrar dos por ventana es un paso y dejar menos de tres se rechaza.
- [x] **T27** «Simplificar contorno...» y «Limpiar geometría...». — RF-16, RF-17
  - Hecho cuando: los diálogos proponen la tolerancia por defecto en la unidad del proyecto y dicen
    cuántos vértices cambiaron.
- [x] **T28** «Importar DXF...» (vista previa, unidad, tolerancia, elección, hueco) y «Exportar
  DXF...». — RF-26–RF-30
  - Hecho cuando: un DXF con dos contornos pide cuál, uno abierto dice el hueco y exportar e importar
    deja la misma sección.

**Cierre**

- [x] **T29** Inventario, textos y la misma edición por la ventana y por la API; las claves nuevas en
  `test_i18n`. — RF-36, regla 2
  - Hecho cuando: toda acción nueva está en el inventario, toda operación la usa una acción y no falta
    ni sobra ninguna traducción.
- [x] **T30** Rendimiento: mover un vértice de una sección de 400 por la ventana en < 400 ms. — RNF
  - Hecho cuando: `test_section_timing.py` (`TIMED`) en verde.
- [x] **T31** Validación final — todos los RF
  - Hecho cuando: cada RF tiene su test en verde, la lista UX de la spec está marcada con capturas en
    los dos idiomas y temas a 1366×768, y la suite entera pasa.

## Cambio del 2026-12-20 (decisión 29; Revisión 01, R01-27)

- [x] **T32** Lo tecleado en el dibujo durante una orden, a la entrada X,Y; el foco al dibujo al empezar una orden —
  RF-3 (decisión 29)
  - Hecho cuando: `test_typing_to_entry.py` en verde: la superficie del terreno se mueve con un clic y «7,71» (en
    rojo antes), una sección se dibuja con un clic y puntos tecleados, las letras de opción siguen siendo atajos, las
    teclas con Ctrl y sin texto se quedan en el dibujo, y un campo del panel lateral conserva las suyas.
- [x] **T33** Validación del cambio: suite entera — RF-3 (decisión 29)
  - Hecho cuando: `Failed: 0` (o solo tiempos con la máquina cargada, explicados); la tabla de evidencias, en la
    validación de R01-27 de la revisión.

## Cambio del 2026-12-21 (decisiones 30–34; Revisión 01, R01-09)

- [x] **T34** Un espacio separa x e y en la entrada X,Y (`gui/point_entry.py`, `gui/status_bar.py`) y el motivo con las
  dos formas — RF-3 (decisión 30)
  - Hecho cuando: `test_typed_points.py::test_decision30_…` en verde: «264.5 303», «@13 0» dan su punto; la coma
    decimal, el punto y coma y uno o tres números se rechazan con el motivo nuevo, en inglés y en español.
- [x] **T35** Lo rechazado, seleccionado y con el foco — RF-3 (decisión 31)
  - Hecho cuando: `::test_decision31_…` en verde con eventos reales: la tecla siguiente sustituye el texto.
- [x] **T36** La vista sigue a lo que se dibuja (`SectionView.follow`) — RF-35 (decisión 32)
  - Hecho cuando: `::test_decision32_…` en verde: el primer vértice del tutorial queda a la vista a la misma escala,
    lo visible no la mueve, nunca acerca, un arco fuera la mueve.
- [x] **T37** El mensaje recortado cuando cambia su sitio, contando los rótulos con nombre — RF-3, RF-35 (decisión 33)
  - Hecho cuando: `::test_decision33_…` en verde (en rojo sin cada una de las dos partes).
- [x] **T38** El menú del botón derecho en la vista de la sección — RF-3–RF-17 (decisión 34)
  - Hecho cuando: `test_geometry_menu.py` en verde.
- [x] **T39** Validación del cambio: la sección del tutorial de inicio rápido tecleada como la da su texto; suite entera
  — todos (decisiones 30–34)
  - Hecho cuando: `test_typed_points.py::test_the_quick_start_section_typed_as_its_tutorial_gives_it` en verde (17
    vértices a 1e-9 m) y `Failed: 0` (o solo tiempos con la máquina cargada, explicados); la tabla de evidencias, en la
    validación de R01-09 de la revisión.

## Cambio del 2026-12-23 (decisiones 35–37; Revisión 01, R01-35)

- [x] **T40** La unión de las líneas por una tabla de extremos, con el mismo resultado — RF-27 (decisión 37)
- [x] **T41** `dxf_guides` y el destino «Drawing guides» del diálogo — RF-38 (decisión 35)
- [x] **T42** Los enganches a las anotaciones — RF-39 (decisión 36)
- [x] **T43** Validación del cambio (`tests/test_tracing.py`): el DXF del tutorial 06 del programa de referencia como guía,
  con sus coordenadas exactas leídas línea a línea, y calcado con el ratón, la sección con esas mismas coordenadas — RF-38,
  RF-39

## Validación (2026-12-08, `/sdd-validate`)

**Paso 0.** La única dependencia dura, I-001, está en `spec/completed/` y «Hecho» en el roadmap, con
OGR-CoreBlock `v0.1.1` fijada e instalada (no `--dev-core`).

**Suite.** `QT_QPA_PLATFORM=offscreen .venv\Scripts\python tests\_runner.py --serial`:
`Passed: 266  Failed: 0  Skipped: 0`, con los dos tests de tiempos. El del Tutorial 04 lee
`../Referencias/` y se salta, diciendo por qué, donde la carpeta privada no está (integración continua).

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1 | `test_section_view::test_screen_and_world_coordinates_go_and_come_back_with_y_up` | verde |
| RF-2 | `test_section_geometry::test_the_canonical_form_keeps_the_coordinates_as_given`, `…far_from_the_origin…` | verde |
| RF-3 | `test_section_commands::test_add_section_takes_clicks…`, `…points_typed_in_the_xy_entry…`, `…in_the_length_unit…` | verde |
| RF-4 | `test_section_commands::test_u_takes_back_the_last_vertex_from_the_menu_and_from_the_entry` | verde |
| RF-5 | `…test_add_section_takes_clicks_and_closes_with_the_letter_c`, `…a_click_on_the_first_vertex…` | verde |
| RF-6 | `test_section_commands`: tabla (abre con los vértices, pega, filas, portapapeles, importar, exportar, celda mala) | verde |
| RF-7 | `…a_closed_table_puts_the_section…`, `…an_open_table_goes_on_drawing…` | verde |
| RF-8 | `test_section_templates` (círculos) y `test_section_commands` (cuatro tests de círculo) | verde |
| RF-9 | `test_section_templates` (arcos, T5) y `test_section_commands` (cuatro tests de arco) | verde |
| RF-10 | retirado en la reevaluación (decisión 9) | — |
| RF-11 | `test_api_section::test_setting_a_section_replaces…`; «replaced» en `test_add_section_takes_clicks…` | verde |
| RF-12 | `test_api_section::test_an_added_vertex_is_projected…`; `test_section_commands::test_each_point_given_adds_a_vertex…` | verde |
| RF-13 | `test_section_commands`: elegir por clic y ventana, dos puntos, relativo, polar, a un punto, cruce | verde |
| RF-14 | `test_section_commands::test_vertices_chosen_by_window_are_deleted…`, `…fewer_than_three…` | verde |
| RF-15 | `test_api_section::test_deleting_the_section…`; `test_section_window::test_deleting_the_section_is_undone…` | verde |
| RF-16 | `test_section_geometry` (simplificar), `test_api_section`, `test_section_window::test_simplify_proposes…` | verde |
| RF-17 | `test_section_geometry` (limpiar), `test_api_section`, `test_section_window::test_clean_up_joins…` | verde |
| RF-18 | `test_section_model::test_fewer_than_three…`, `…on_a_line…`; `test_section_commands::test_too_few_vertices_in_a_table…` | verde |
| RF-19 | `test_section_geometry` (cruces, T2); `test_section_commands::test_closing_a_section_that_crosses_itself…`, `…painted…` | verde |
| RF-20 | `test_section_geometry::test_a_clockwise_square_is_turned_round…` | verde |
| RF-21 | `test_section_model::test_coordinates_four_orders_of_magnitude_apart…`; `test_section_commands::test_notes_of_an_accepted_section…` | verde |
| RF-22 | `test_section_geometry::test_the_first_vertex_is_the_least_x…`, `test_section_model::test_the_segments…numbered_from_one` | verde |
| RF-23 | `test_section_view` (rejilla: automática, oculta bajo 4 px, estilo y color pintados, indicador, diálogo en pies) | verde |
| RF-24 | `test_section_view` (enganches a vértice, tramo, rejilla, ortogonal; menú; teclas reales F8, F3, Mayús+F9; F9 calcula) | verde |
| RF-25 | `test_section_view::test_view_limits_frame_the_rectangle…`, `…start_at_what_is_shown…` | verde |
| RF-26 | `test_section_window::test_a_drawing_with_two_contours_asks…` | verde |
| RF-27 | `test_dxf` (T11: cada entidad, abombamientos, OCS, unidades, no leídos, binario) | verde |
| RF-28 | `test_dxf::test_several_closed_contours…`; `test_api_section::test_importing_the_contour_chosen…`; `test_section_window` | verde |
| RF-29 | `test_dxf::test_with_no_closed_contour_the_gap…`; `test_section_window::test_a_drawing_that_does_not_close…` | verde |
| RF-30 | `test_dxf::test_a_written_dxf_is_r12…`; `test_section_window::test_export_and_import_give_the_same_section` | verde |
| RF-31 | `test_section_templates`; `test_api_section::test_a_template_is_put_in_one_step`; `test_section_window` (plantillas) | verde |
| RF-32 | `test_section_templates::test_a_new_project_opens_a_circle…`; `test_section_model::test_the_section_is_the_second_part…` | verde |
| RF-33 | `test_section_window::test_deleting_the_section_is_undone_and_without_it…`, `…need_a_section` | verde |
| RF-34 | `test_section_model::test_repeated…`, `…more_than_the_limit…` | verde |
| RF-35 | `test_section_view` (T14: vista, encuadre, rueda, botón central, coordenadas en pies, redibujo) | verde |
| RF-36 | `test_api_section` (todas las operaciones); `test_inventory` (inventario y la misma edición por ventana y API) | verde |
| RF-37 | `test_section_model` (T6: ejemplo v2 byte a byte, v1 convertido, sin sección, sección mala en fichero) | verde |
| RNF polígono regular | `test_section_geometry::test_the_regular_polygon_of_40_sides…` (< 1e-12) | verde |
| RNF ida y vuelta DXF | `test_dxf::test_a_written_dxf…`, `test_api_section::test_exporting_and_importing_again…` (< 1e-9 m) | verde |
| RNF Tutorial 01 | tabla: `test_section_commands::test_a_closed_table_puts_the_section…`; DXF: `test_dxf::test_the_quick_start_section…` | verde |
| RNF Tutorial 04 | `test_dxf::test_the_drawing_of_the_reference_programs_tutorial_04…` (lee la referencia privada) | verde |
| RNF 400 ms | `test_section_timing` (`TIMED`; unos 45 ms en el PC de desarrollo) | verde |

**Interfaz.** Capturas offscreen a 1366×768 (`QT_QPA_FONTDIR=C:/Windows/Fonts`), en inglés y español y
en tema claro y oscuro: la ventana con la sección del Tutorial 01 y tres vértices elegidos, la vista sin
sección, el menú «Geometría» y los diálogos de plantilla, rejilla, límites, simplificar, círculo, arco,
tabla y DXF. Todo se lee entero; los números llevan su unidad; lo gris dice por qué. Detalle visto, de
OGR-GUI y no de esta spec: un botón de barra quita los tres puntos de su acción («Import...» en la tabla),
como en la 001.

**Criterios de finalización.** Todos los RF con su test en verde y la suite en verde: sí. La sección del
Tutorial 01 desde la tabla y desde un DXF: sí (tests). **Falta** la demostración a mano de las tres
formas de entrada y de edición en los dos idiomas y temas, que es de la propietaria (como en la 001).

**Veredicto: completa a falta de la demostración a mano de la propietaria.** Con su OK, la spec pasa a
«Hecho» en el roadmap y la carpeta a `spec/completed/`.

**Cierre (2026-12-08).** La propietaria dio por buenas las capturas de la validación y pidió cerrarla:
«Hecho» en el roadmap y carpeta en `spec/completed/`. Veredicto: **completa**.
