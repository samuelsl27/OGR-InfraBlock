# Plan 007 — Agua en las juntas

Sin código. Cada apartado dice qué RF cubre. Spec aprobada el 2026-12-08 tras la reevaluación (la
propietaria pidió seguir hasta completarla); dependencias duras comprobadas ese día (spec, «Dependencias»;
C-007 con la `v0.1.2`, confirmado por la propietaria el 2026-12-08).

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **El agua es un campo de la propiedad de junta**: `WaterPressure` (tipo, presión, cota, distancia, presión nula en el contorno; valor inmutable) en `core/water/model.py`, y `JointProperty.water`. Se lee y escribe con la propiedad (`joints.properties[i].water`), con sus rutas de error. | Una parte del modelo con el agua por junta: la referencia la pone en la propiedad (decisión 1), y separarla obligaría a seguir dos listas al borrar juntas. | RF-1, RF-19 |
| **La malla es una parte nueva del modelo, `water`** (`{"grid": {"kind", "method", "points": [[x, y, v], …]}}`), una por proyecto, en unidades internas; los duplicados con valor distinto se rechazan con sus filas, los iguales se funden. | Guardarla dentro de cada propiedad: la referencia tiene una sola, que usan todas las propiedades de tipo malla. | RF-10, RF-19, RF-21 |
| **Formato 7**: la migración 6 → 7 añade `water` «Sin agua» a cada propiedad y la parte `water` vacía; `tests/data/format_v7.ogrib`. La huella de las juntas suma solo los datos del tipo elegido. | Aceptar propiedades sin `water`: la lectura estricta de la 001 nombra lo que falta. | RF-19 |
| **La interpolación es un objeto que se construye una vez** (`core/water/interpolation.py`): `interpolator(grid)` (con caché por los valores de la malla) da, para puntos X, Y, los valores y qué puntos necesitaron el secundario. Placa delgada y local con `scipy.interpolate.RBFInterpolator` (núcleo `thin_plate_spline`, grado 1; `neighbors=10`), Delaunay con `scipy.spatial.Delaunay` y coordenadas baricéntricas, Chugh, Chugh modificado e inverso de la distancia por bloques de 2000 puntos, lineal por cota con `numpy.interp` sobre las cotas únicas (media de valores iguales). | Escribir la placa delgada a mano: SciPy ya es dependencia y su `RBFInterpolator` es exactamente φ = r² ln r con un plano; una librería de interpolación nueva: dependencia sin necesidad. | RF-12, RF-13 |
| **La presión de una junta, como «campo»** (`core/water/pressure.py`): para cada propiedad, lo que da su tipo en este proyecto —una presión **lineal** en la cara (constante, por cota, por distancia, por plano: se da en los vértices y OGR-CoreBlock la integra exacta) o una **función** de los puntos (por superficie, por malla, cualquiera con presión nula en el contorno: OGR-CoreBlock la integra por subdivisión)— o por qué no se aplica (RF-17). Los puntos llegan en ejes globales y se pasan a X, Y, Z locales con los ejes de la excavación. | Un único camino por subdivisión: perdería la exactitud de los tipos lineales, que son los que valida el Tutorial 17. | RF-2–RF-8, RF-14, RF-16, RF-17 |
| **Posición a lo largo del pozo** (decisión 8 de la spec): profundidad bajo el frente de techo p = z₀ − Z con z₀ = L/2 para las de perímetro, 0 para la de techo [9] y L para la de fondo [10]. | Cotas globales absolutas: el pozo no tiene cota en el modelo; la referencia mide desde su frente de techo. | RF-8 |
| **Presión nula en el contorno**: d es la distancia en la sección al contorno (cuña de perímetro) o |Z| al plano del frente (cuña de frente); D, la mayor d de los vértices de los polígonos de esa junta en esa cuña. Siempre función. | Ceros en los vértices sobre la excavación y lineal entre ellos: depende de cómo se parte la cuña en partes convexas (vértices de las diagonales). | RF-5 |
| **Los polígonos de las juntas los da la medida de la cuña**: `solid.measures` guarda los polígonos de las caras de junta (`water.face_polygons` de OGR-CoreBlock sobre su `block`), con la junta de cada uno; nunca las caras `CLIP` ni las libres. | Volver a llamar a `geometry.block` para el agua: duplica el coste de la medida. | RF-6 |
| **El agua en el cálculo de las cuñas** (`core/wedges/water.py`): por cuña, una llamada a `water.water_force` con los polígonos lineales y otra con los de función; la suma entra en `active` de `block_equilibrium` y la de cada junta en `JointFace.water_force`. Si alguna junta lleva agua, el lote del equilibrio se dobla con los mismos casos en seco, y una cuña cuyo FS sube lo dice (`water_raises_fs`). | Un segundo `block_equilibrium` aparte: el mismo coste y dos sitios que mantener. | RF-6, RF-9, RF-18 |
| **Notas del agua** en `WedgeSet.notes`: tipo que no aplica en el modo, sin superficie o plano que valga, pozo sin longitud, malla sin puntos, plunge > 5° (RF-7), secundario usado en N de M puntos (la función cuenta los puntos que evalúa). | Un aviso por cuña: son del proyecto, no de una cuña. | RF-7, RF-13, RF-17 |
| **API** (`api/ops/water.py`): `water_grid_get`, `water_grid_set` (paso «Water pressure grid»), `water_grid_read` (lee un texto sin tocar el proyecto) y `water_grid_export`; `joints_set` e `input_data_set` aceptan `water` en cada propiedad (sin él, «Sin agua»). El texto se lee con `core/section/coordinates.read_table` generalizado a N columnas. | Una operación por tipo de agua: el tipo es un dato de la propiedad. | RF-11, RF-20, RF-21 |
| **Página «Water Pressure» del editor de propiedades** (`gui/water_page.py`, con `add_page` de OGR-CoreBlock): desplegable de tipos con los del otro modo deshabilitados y su motivo en la ayuda emergente, `ValueBox` de presión, cota y distancia en las unidades del proyecto, la casilla de presión nula y una nota de qué superficie, plano o malla usará. El agua va en `extra["water"]` de la propiedad del editor. | Un diálogo aparte por propiedad: la referencia lo pone en la misma pestaña que la resistencia. | RF-1, RF-5 |
| **Diálogo «Water Pressure Grid...»** (`gui/water_grid_dialog.py`): tipo de valor, método y la tabla de la spec 002 generalizada a columnas con su magnitud (X e Y en longitud; el valor en presión o en longitud según el tipo, que cambia la cabecera); pegar, importar y exportar; OK gris con el motivo (filas mal o duplicadas). | Otra tabla escrita desde cero: la de coordenadas ya pega, importa y valida (B8). | RF-10, RF-11, RF-21 |
| **Vista y preferencia**: la vista de la sección dibuja los puntos de la malla como triángulos en el color de acento, que «Zoom All» encuadra con la sección, y, con «View → Water Grid Values» marcado (preferencia del usuario en `gui.app`, como la rejilla), su valor con la unidad. | Una opción del proyecto: es cómo lo ve el usuario, no un dato del modelo. | RF-15 |
| **Panel y «Wedge Information»**: «Water raises its factor of safety» bajo la cuña que lo tiene, fuera del filtro de campos (siempre a la vista, B11), como la marca de recorte de la 006. | Un campo del filtro: una preferencia guardada sin él lo escondería. | RF-18 |
| **Rendimiento**: test de tiempos con una malla de 1000 puntos y la placa delgada local en la sección del Tutorial 17. | — | RNF |

## Capas y archivos

Respetando `core → api → {gui, mcp_server}` (el núcleo no importa Qt):

- `ogr_infrablock/core/water/model.py` — `WaterPressure`, tipos y modos, `PressureGrid`, la parte `water`.
- `ogr_infrablock/core/water/interpolation.py` — los siete métodos y el secundario.
- `ogr_infrablock/core/water/pressure.py` — el campo de presión de cada propiedad y sus notas.
- `ogr_infrablock/core/joints/model.py` — `JointProperty.water`, lectura, escritura y huella.
- `ogr_infrablock/core/project/model.py`, `fileformat.py` — registra `WATER`; versión 7 y su migración.
- `ogr_infrablock/core/wedges/solid.py` — los polígonos de las juntas en `Measures`.
- `ogr_infrablock/core/wedges/water.py` y `compute.py` — fuerzas, equilibrio con agua y en seco, notas,
  `water_raises_fs`.
- `ogr_infrablock/core/section/coordinates.py` — `read_table` y `write_table` con N columnas.
- `ogr_infrablock/core/messages.py` — `water.*`.
- `ogr_infrablock/api/ops/water.py` (y `api/ops/__init__.py`), `api/ops/joints.py` — el agua por defecto.
- `ogr_infrablock/gui/water_page.py`, `gui/water_grid_dialog.py`, `gui/water_window.py` (mixin),
  `gui/coordinate_table.py` (columnas), `gui/section_view.py` (puntos de la malla), `gui/joint_values.py`
  (`extra["water"]`), `gui/input_data.py` (la página), `gui/wedges_panel.py`, `gui/wedge_info.py`,
  `gui/actions.py`, `gui/inventory.py`, `gui/app.py`, `gui/main_window.py`.
- `ogr_infrablock/i18n/es_water.py` — textos nuevos; `i18n/__init__.py` lo junta.
- `tests/_reference.py` — la sección y los números del Tutorial 17.

## Modelo de datos

En cada propiedad de `model.joints.properties` (unidades internas):

```
"water": {"type": "none" | "constant" | "elevation" | "surface" | "grid" | "distance" | "plane",
          "pressure": 0.0,          # kPa, ≥ 0 (constante)
          "elevation": 0.0,         # m, Y de la sección (por cota)
          "distance": 0.0,          # m, freático sobre el frente de techo (por distancia)
          "zero_on_boundary": false}
```

`model.water`:

```
{"grid": {"kind": "pore_pressure" | "total_head" | "pressure_head",
          "method": "thin_plate_spline" | "local_thin_plate_spline" | "chugh" | "modified_chugh" |
                    "delaunay" | "inverse_distance" | "linear_by_elevation",
          "points": [[x, y, valor], …]}}          # m, m, kPa (presión) o m (alturas)
```

En el resultado «wedges», cada cuña gana `"water_raises_fs": bool`, `joints[k].water_force` deja de ser 0 y
`notes` lleva las del agua. Un resultado de la versión 6 no tiene `water_raises_fs`: la ventana lo lee como
falso (el resultado está desfasado de todos modos: la huella cambia con el formato).

## Validación numérica

- Analítica (1e-12): cara triangular bajo el freático por cota, cortada por él, constante y por distancia en
  pozo (OGR-CoreBlock integra exacto); presión nula en el contorno sobre la cuña de techo del §7 del manual de
  teoría (túnel cuadrado 3 × 3 m, techo plano), contra la integral cerrada de u_h·d/D por cara (1e-4).
- Interpolación: campo lineal reproducido por los seis métodos que lo reproducen (1e-9); lineal por cota con
  un campo en y; inverso de la distancia exacto en los puntos y con la media ponderada hecha a mano; caso
  cerrado de la placa delgada (decisión 3 de la spec); Chugh y Chugh modificado con sus planos hechos a mano;
  secundarios fuera de la envolvente y con un solo punto.
- Tutorial 17: los números de sus tres capturas con agua (spec, requisitos no funcionales), a media unidad de
  la última cifra, y en seco los de su captura inicial (FS 0,742, 0,404, 0,875, 0,490).

## Estrategia de tests

- Núcleo (sin Qt): `test_water_model.py` (valores, rutas de error, huella, la parte `water`, duplicados,
  formato 7 y migración), `test_water_interpolation.py`, `test_water_pressure.py` (analíticos, notas de
  RF-17, RF-7), `test_wedges_water.py` (Tutorial 17, caras de recorte sin agua, cuñas de frente,
  `water_raises_fs`, notas en el resultado), `test_project_file.py` (versión 7).
- API: `test_api_water.py` (malla: poner, leer, exportar, deshacer, errores; agua en `joints_set`).
- Ventana (offscreen): `test_water_window.py` (página del editor con tipos deshabilitados y su motivo, diálogo
  de la malla con tipo y unidades, pegar e importar, duplicados, vista con triángulos y valores, panel e
  información con «Water raises…», menú y buscador).
- Tiempos: `test_water_timing.py` (`TIMED`).
- Idioma y tema: los textos nuevos pasan el test de textos de la 001; la página y el diálogo se abren en
  español y en tema oscuro en sus tests.

## Riesgos

- La placa delgada local de SciPy lanza un error si un vecindario es singular (puntos alineados): se recoge y
  esos puntos van al inverso de la distancia, contados como secundarios.
- La subdivisión de funciones puede subir hasta el nivel 8 en caras grandes con mallas finas: se mide en el
  test de tiempos y, si hace falta, se limita el lado mínimo a la separación de la malla.
- La presión nula en el contorno no tiene número de la referencia: queda dicho en la validación (decisión 6).

## Cambio del 2026-12-09: los términos de los avisos (RF-22, decisión 23)

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| `Said.as_dict` (`core/messages.py`) escribe `"terms"`: los nombres de sus campos que son `Term`, en su orden, solo cuando hay alguno; `gui.said.said_of` hace `Term` los campos que nombra. | Un mensaje por cada tipo, modo y superficie: muchas plantillas y el fallo sigue en los demás mensajes con términos (spec, decisión 23). Traducir en la ventana todo campo que sea una clave de `tr()`: traduciría también nombres de propiedad que el usuario escribió y coinciden con un texto. | RF-22 |

Archivos: `ogr_infrablock/core/messages.py`, `ogr_infrablock/gui/said.py`. Tests: `test_messages.py` (nuevo: ida y vuelta
por `as_dict` con y sin términos, anidados; un mensaje sin términos no lleva la clave) y `test_water_window.py` (el
aviso de un tipo de pozo en un túnel y el de una superficie que no encaja, en español en el panel). Sin cambio de
formato: la clave va dentro de los datos del resultado, que no se leen campo a campo.

