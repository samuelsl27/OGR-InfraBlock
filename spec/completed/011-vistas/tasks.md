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
