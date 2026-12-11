# Plan 011 — Vistas

Sin código. Cada apartado dice qué RF cubre. Spec aprobada el 2026-12-11 tras la reevaluación (la propietaria pidió
seguir hasta completarla); dependencias duras comprobadas ese día (spec, «Dependencias»: C-014 y C-015 con la
`v0.1.2`, confirmadas por la propietaria el 2026-12-11 como en las 003, 004, 007, 009 y 010; I-005 hecha; las blandas 006 a 010, hechas).

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **Las caras de la cuña en el resultado** (`core/wedges/solid.py`): `measures` guarda, además, los polígonos de todas las caras del bloque de OGR-CoreBlock (`water.face_polygons`) salvo las particiones, cada uno con su semiespacio; `compute_wedges` los escribe en `Wedge.faces` como `{"kind": "joint" \| "free" \| "clip", "joint": n \| None, "clip": origen \| None, "points": [[x, y, z]…]}` globales. | Rehacer las cuñas al dibujar: el escalado tarda hasta 400 ms y repetiría el cálculo; guardar solo el vértice y la región (lo que hay): no da la cara 3D de una cuña recortada ni de una de frente. | RF-6, RF-24 |
| **La escena 3D en el núcleo** (`core/views/scene.py`, sin Qt): de un proyecto y su resultado «wedges», el tramo de túnel dibujado (z local de las cuñas de perímetro con su margen), el tubo de la excavación (caras de los tramos de la sección extruidos), las superficies 006 extruidas, cada cuña colocada (las de frente desplazadas a su extremo) con sus caras, su clase y su dirección de separación (la del resultado o la normal media de su cara libre), y los bulones (los que actúan, con su cuña y su clave; todos, de las mallas, los sueltos y los frentes); y las ayudas de la medida (vértices para enganchar, longitud, trend/plunge, ángulo, coordenadas locales). | Hacerlo en la ventana: no se podría probar sin Qt ni usar desde la API (spec 015). | RF-6, RF-10–RF-14, RF-16 |
| **Las vistas 3D con `View3DWidget`** (`gui/view3d_pages.py`): una función hace `View3DData` de la escena (bloques con color, nombre «8»/«8s», color por cara —junta, cara libre, recorte gris—, dirección, datos rápidos; superficies; segmentos de bulones atados a su cuña; campos de contornos), y cuatro páginas: `Wedges3DPage` (cuatro paneles), `MultiPage` (una perspectiva por cuña, rejilla de hasta cuatro columnas, título con FS, datos debajo, cámaras enlazadas), `EndsPage` (dos perspectivas) y `FrontPerspectivePage` (alzado y perspectiva lado a lado). La geometría solo se vuelve a dar a la vista (y a encuadrar) cuando cambia; lo demás conserva las cámaras. | Un widget 3D propio: OGR-CoreBlock ya lo da (C-015). Una sola instancia con disposición de cuatro para todo: no hay disposición de dos ni de ocho. | RF-2, RF-6, RF-7, RF-9–RF-11 |
| **Selector** (`gui/views_window.py`, mixin): el área central es un `QStackedWidget` con la vista de la sección (y sus modos de la 009) y las páginas, creadas la primera vez (VTK tarda); cada vista es una acción marcable de «View» (Ctrl+1…Ctrl+8) y una entrada del desplegable de la barra, gris con su motivo; `set_view(key)` cambia de página y, en la sección, de modo. | Pestañas: el selector de la referencia es un desplegable y Ctrl+n; las pestañas competirían con las del proyecto. | RF-1, RF-11 |
| **Panel de la vista** (`gui/view_panel.py`): un panel acoplable cuyo contenido cambia con la vista: visibilidad de cuñas (desplegable y casillas), bulones (desplegable y modo de rotura), traslación (deslizador −100…100 %, caja, botón de volver), contornos (desplegable de lo que se dibuja, triángulos), cámaras enlazadas (cuña a cuña) y la lectura de la medida. Los controles de OGR-CoreBlock bajo la vista se ocultan en la ventana principal. | Poner todo en la vista 3D: la referencia lo tiene en el panel lateral («Sidebar»). | RF-12–RF-14, RF-16, RF-17 |
| **Coordenadas, medida y rueda**: un filtro de eventos sobre el lienzo de cada vista 3D: en el movimiento, las coordenadas locales del punto bajo el cursor en los paneles ortogonales (con `camera.ray` y los ejes locales de la 003); con Mayús/Ctrl, la rueda cambia la separación; en la medida, el clic toma el punto (vértice proyectado a 10 px, si no la cara de cuña con `canvas.block_at`, si no el plano por el centro). La medida se dibuja como `Segments3D`. | Pedirlo a OGR-CoreBlock primero: la cámara y la proyección ya son públicas; lo que no se puede (arrastrar asas) va a la petición. | RF-8, RF-14, RF-16 |
| **Cámaras** (`gui/view3d_pages.py`): «Reset Rotation», «North Up», el enlace de «Cuña a cuña», la animación y conservar el encuadre al redibujar cambian la cámara que devuelve `canvas.camera(key)` copiando en ella otra (`camera.standard`, `camera.orbit`), y guardan la anterior en su historia (`canvas.history(key)`). | Cambiar la orientación de los datos (`front_trend`): mueve todos los paneles. | RF-7, RF-10, RF-15 |
| **Estereográfica** (`StereonetPage`): `StereonetWidget` con las juntas (las de la combinación editables y en su color, las demás grises discontinuas si la opción lo dice) y el eje; sus campos a la derecha; `plane_edited` → `joints_set` en un paso «Joint orientation»; la proyección de las opciones. | Reutilizar la pestaña de «Datos de entrada»: edita una copia del diálogo, no el proyecto. | RF-4, RF-5 |
| **Contornos**: la ventana pide a la API los triángulos de cada cara de junta (`wedge_stress_get` para tensiones; `wedge_water_get` para el agua, nuevo: la presión de la 007 en los centros de la malla de muestreo de la 008, con la presión nula en el contorno donde la propiedad lo dice, en `core/wedges/water.py`); cada cara con contorno es un bloque más de la vista, sin nombre, con la dirección de su cuña (se mueve con ella) y un campo por cara; la cuña se dibuja entonces sin sus caras de junta. Ajustes con `ContourSettings` y «Contour Options...» de OGR-GUI. | Un campo sobre la cuña entera: pintaría también sus caras libres. Una superficie de contexto: no se mueve con la cuña. | RF-17 |
| **Opciones de visualización y anotaciones en el proyecto** (`core/views/model.py`): una parte `views` (formato 11) con `display` (`Display`: color y opacidad de la excavación, colores de junta, juntas sin usar, proyección, tamaño de bulón del frente, escala de grises) y `annotations` (tupla de `Annotation`: clase, vista, puntos, texto, estilo, decimales, imagen con ruta absoluta y relativa, oculta); huella del modelo vacía; lectura con rutas de error. | Opciones como preferencia del usuario: la referencia las guarda con el fichero (RF-19); anotaciones fuera del fichero: se perderían al enviarlo. | RF-19, RF-21, RF-25 |
| **API** (`api/ops/views.py`): `views_get`, `display_set` («Display options»), `annotation_add` («Add annotation»), `annotation_edit` («Edit annotation»), `annotation_delete` («Delete annotations»), `annotations_shown` («Show annotations»/«Hide annotations»); `wedge_water_get` en `api/ops/water.py`. | — | RF-17, RF-19, RF-21, RF-24 |
| **Anotaciones en la vista 2D** (`gui/annotations.py`): pintar cada anotación de la vista activa (sección o diseñador) con su estilo y su texto, sus puntos de control si está elegida y el marco de una imagen que falta; tocarla (distancia a su trazo o dentro de su relleno, en píxeles); una orden de dibujo por herramienta sobre las de la 002 (`Command`: n puntos, o puntos y Enter, o arrastre del lápiz); elegir, mover y cambiar un punto con el ratón sin orden en marcha; diálogo «Format» no modal con «Apply»; menú contextual; cada cambio por la API. | Un editor de dibujo de terceros: no hay ninguno con licencia compatible en la suite, y las anotaciones deben guardarse en coordenadas del modelo. | RF-20, RF-21 |
| **Reglas de la sección** (`gui/section_view.py`): dos bandas pintadas sobre la vista con marcas en el paso de la rejilla y su valor en la unidad de longitud que le da la ventana. | Ejes de matplotlib: la vista es un `QPainter`. | RF-3 |
| **Datos emergentes** (`gui/data_tips.py`): el texto de una cuña, un bulón, un vértice o una anotación según el modo (`DataTipMode` de OGR-GUI, preferencia del usuario en «View → Data Tips»); en 3D va en `Block3D.tip`; en 2D, la ventana lo enseña al mover el cursor. | — | RF-18 |
| **Exportar y copiar** (`gui/export.py`): la imagen de la vista activa a una escala (1× a 4×): la sección se pinta en un `QPainter` escalado (PNG) o en `QSvgGenerator` (SVG); la estereográfica con su `save_image`; una página 3D compone cada lienzo con `render_image` a su tamaño escalado y las etiquetas de datos encima. | Capturar la pantalla: no da la escala elegida ni el SVG. | RF-22 |
| **Animación** (`gui/animation_dialog.py`): un diálogo no modal con dos botones y dos velocidades; un `QTimer` de 30 ms mueve la separación (0 → 100 % → 0) y gira la cámara de perspectiva (`camera.orbit`); al cerrarse vuelve la separación de antes. | Un hilo: el redibujo es de Qt. | RF-15 |
| **Ventanas de vista** (`gui/view_window.py`): una `QMainWindow` hija de la del proyecto con su desplegable de las vistas que solo muestran, las mismas páginas (con los controles de OGR-CoreBlock bajo cada vista), su barra de estado y su refresco desde la ventana del proyecto; «Window» las lista. | MDI: descartado en la 001 (decisión 9). | RF-23 |
| **Mover bulones sueltos**: «Move Spot Bolts...» abre una lista no modal de los bulones sueltos de perímetro y de frente con su punto, desfase, orientación y longitud; «Edit...» abre el diálogo de la 009 (`edit_support_item`). | Asas en 3D: OGR-CoreBlock no elige segmentos (petición, decisión 36). | RF-13 |

## Capas y archivos

Respetando `core → api → {gui, mcp_server}` (el núcleo no importa Qt):

- `ogr_infrablock/core/wedges/solid.py`, `compute.py` — las caras de cada cuña en el resultado; `all_shapes`.
- `ogr_infrablock/core/wedges/water.py` — `wedge_face_pressures`.
- `ogr_infrablock/core/views/__init__.py`, `model.py` (la parte `views`), `scene.py` (la escena 3D y la medida),
  `annotations.py` (medidas de una anotación: longitud, cotas, caja).
- `ogr_infrablock/core/project/model.py`, `fileformat.py` — registra `views`; versión 11 y su migración.
- `ogr_infrablock/core/messages.py` — `views.*`, `annotation.*`, `contour.*`.
- `ogr_infrablock/api/ops/views.py`, `api/ops/water.py` (y `__init__.py`).
- `ogr_infrablock/gui/views_window.py`, `view3d_pages.py`, `view_panel.py`, `view_window.py`, `display_dialog.py`,
  `annotations.py`, `annotation_dialogs.py`, `data_tips.py`, `export.py`, `animation_dialog.py`, `spot_bolts.py`,
  `section_view.py`, `section_window.py`, `support_window.py`, `support_drawing.py`, `main_window.py`, `actions.py`,
  `inventory.py`, `app.py` (preferencias: modo de los datos emergentes, opciones por defecto).
- `ogr_infrablock/i18n/es_views.py` — textos nuevos; `i18n/__init__.py` lo junta.
- `../../Promps/2026_12_11_infrablock_pide_coreblock_vista_3d.md` — la petición a OGR-CoreBlock.

## Modelo de datos

```
model.views = {
  "display": {"excavation_colour": "#9aa5b1", "excavation_opacity": 0.25, "joint_colours": false,
              "unused_joints": true, "projection": "equal_angle", "end_bolt_size": 100, "grayscale": false},
  "annotations": [ANNOTATION, ...]}
ANNOTATION = {"kind": "text" | "line" | "arrow" | "pencil" | "polyline" | "polygon" | "rectangle" | "circle" |
                      "image" | "dimension_length" | "dimension_x" | "dimension_y" | "dimension_angle" | "axes",
              "view": "section" | "perimeter" | "end", "points": [[x, y], ...], "text": "",
              "style": {"colour": "#000000" | null, "width": 1.5, "line": "solid" | "dash" | "dot",
                        "fill": false, "fill_colour": "#ffffff", "opacity": 1.0, "font_size": 10.0,
                        "bold": false, "italic": false},
              "decimals": 2, "image": {"path": "", "relative": ""} | null, "hidden": false}
```

Puntos en metros de la sección (x, y locales); `colour` null es la tinta del tema. Número de puntos por clase: texto
e imagen 1 (la imagen 2: sus esquinas), línea, flecha, rectángulo, círculo (centro y punto), cotas de longitud, X e Y y
ejes 2; cota de ángulo 3; lápiz y polilínea ≥ 2; polígono ≥ 3. Un fichero de la versión 10 no tiene la parte: toma
la de por defecto.

En el resultado «wedges», cada cuña gana `"faces"`: `[{"kind", "joint", "clip", "points"}]`. Un resultado sin
`faces` es de otra versión del programa y está desfasado (001).

## Validación numérica

- Referencia (Tutorial 01): volumen de cada cuña por el teorema de la divergencia sobre sus caras, a media unidad de
  la tercera decimal (89,024; 36,972; 77,904; 39,148; 43,980; 43,980 m³), y área de sus caras libres a media unidad
  de la segunda (66,00; 42,78; 70,39; 34,91; 48,03; 48,03 m²); el vértice de las de perímetro en z = 0 local; la cara
  de las de frente en el extremo del túnel dibujado.
- Traslación: con la separación máxima, la cuña [8] se mueve la diagonal por (0, 0, −1) (su dirección 0/90).
- Medida: distancia, trend/plunge y ángulo entre vértices conocidos (soluciones cerradas); enganche al vértice
  proyectado más cercano.
- Coordenadas del cursor: con una cámara de planta, el centro del panel da el foco en (X, Z) locales; un píxel a la
  derecha suma la escala.
- Agua en las caras: presión constante p da p en todos los triángulos; por cota, γw·(h − y) en sus centros.
- Regla 7: cada opción de visualización cambia lo que se dibuja (el color de una cara, la opacidad, una junta sin
  usar, la proyección, el radio de un bulón de frente, el gris); cada visibilidad cambia las cuñas o los bulones
  dibujados.

## Estrategia de tests

- `test_views_model.py`: la parte `views` (defecto, lectura con rutas de error, escritura, huella vacía), formato 11
  y migración 10 → 11 con `tests/data/format_v11.ogrib`.
- `test_views_scene.py`: las caras en el resultado, el Tutorial 01 (volúmenes y áreas), la colocación, las
  direcciones, los bulones (los que actúan y todos), la medida y las coordenadas.
- `test_api_views.py`: opciones, anotaciones (añadir, cambiar, borrar, mostrar; deshacer), `wedge_water_get`.
- `test_views_window.py`: selector y atajos, desplegable, gris con su motivo, creación perezosa, el panel, la
  estereográfica editable, la ventana de vista, opciones, exportar y copiar, datos emergentes.
- `test_view3d_pages.py`: los datos de cada página (cuñas, colores, nombres, visibilidad, bulones, contornos),
  coordenadas, rueda, medida, «Reset Rotation», «North Up», cámaras enlazadas, animación, capturas.
- `test_annotations_window.py`: cada herramienta, elegir, mover, cambiar un punto, formato, copiar, ocultar, borrar,
  imagen que falta, reglas.
- `test_views_timing.py`: imagen 3D con seis cuñas y 500 bulones < 33 ms; redibujar tras recalcular < 400 ms.
- Los de siempre: `test_actions.py`, `test_inventory.py`, `test_i18n.py`, `test_rules.py`, `test_start.py`.

## Riesgos

- **El tiempo de VTK al crear la primera vista 3D** (~1 s de la prueba de OpenGL): solo al elegirla; el arranque no
  cambia (test de arranque).
- **Muchas vistas 3D a la vez** (cuña a cuña: hasta 10 lienzos, cada uno con su ventana de VTK fuera de pantalla):
  se crean al elegir la vista y se reutilizan.
- **Ctrl+C en la ventana**: un campo de texto con el foco se lo queda (Qt), como debe.
- **Los cambios de cámara usan el objeto que devuelve `canvas.camera`**: si OGR-CoreBlock cambiara eso, fallarían los
  tests de cámara (está en la petición, decisión 36, pedir una función para fijarla).
