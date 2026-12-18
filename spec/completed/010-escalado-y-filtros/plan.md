# Plan 010 — Escalado de cuñas y filtros de modos y de juntas

Sin código. Cada apartado dice qué RF cubre. Spec aprobada el 2026-12-09 tras la reevaluación (la propietaria pidió
seguir hasta completarla); dependencias duras comprobadas ese día (spec, «Dependencias»: C-013 con la `v0.1.2`, por
confirmar como en las 003, 004, 007 y 009; I-005 e I-006 hechas).

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **La continuidad en la propiedad de junta** (`core/joints/model.py`): `Continuity(kind, value)` inmutable (`infinite`, `persistence`, `trace_length`; valor > 0, 5 m por defecto) en `JointProperty`; lectura con rutas de error; la huella solo con el tipo y el valor que actúan. | Una parte aparte por junta: la referencia la guarda en la propiedad y la 007 ya puso allí el agua. | RF-1, RF-2, RF-17 |
| **Dos partes nuevas del modelo** (`core/wedges/options.py`): `scaling` (`ScaleLimits` de «Todas» y de cada cuña 1–10: por junta traza y persistencia, y volumen, peso, área expuesta, altura de vértice y longitud z, cada uno `Limit(on, value)`) y `filter` (`WedgeFilter`: casilla y nueve modos; casilla y ocho códigos). La huella, solo lo marcado y aplicado. | Guardar solo los límites marcados: el diálogo debe recordar los valores desmarcados (decisión 13). | RF-3, RF-4, RF-9, RF-12, RF-13, RF-17 |
| **Formato 10**: migración 9 → 10 que añade `continuity` infinita a cada propiedad y las dos partes por defecto; `tests/data/format_v10.ogrib`. | — | RF-17 |
| **Los límites de una cuña** (`core/wedges/scaling.py`): para el número y la clase de la cuña, el menor de cada medida entre «Todas», los suyos, la continuidad de las juntas de la combinación (por su rol) y la longitud del túnel (`length_limit`, solo perímetro); NaN donde nada limita. Cada candidato lleva su medida, su potencia (1, 2 o 3) y su clave de «Escalada por» (el orden de `ScaleParameter` y la longitud del túnel al final). | Pasar los límites sueltos a cada función: el orden de los empates y el nombre del que gobierna son los mismos en los dos caminos. | RF-2, RF-6, RF-8 |
| **Cuña homotética** (de perímetro en una cara plana —región triangular— y de frente): `scale_block` de OGR-CoreBlock con el centro en el punto medio de su cara (perímetro, elevado dentro de la pirámide) o en el baricentro de su triángulo (frente), `trace="total"`, el peso con γ de la roca, y los límites de altura de vértice y de longitud z multiplicados por la razón entre la medida de OGR-CoreBlock y la del túnel. | El mismo buscador de las curvas: daría lo mismo con más evaluaciones y sin el escalado del núcleo. | RF-6, RF-7, RF-8 |
| **Cuña de cara curva**: centros sobre su cara en la sección (de A a B por longitud de arco), el vértice q = c + s (p − c) con `scaled_half_spaces` (c elevado dentro de la pirámide), el bloque con `block` en lote y las medidas de la 005 en lote (traza total, persistencia, volumen, peso, área expuesta, altura de vértice en la sección desde q, longitud z de los vértices sobre caras libres); el mayor s con F(s) = máxᵢ log(mᵢ/Lᵢ) ≤ 0 por Illinois con bisección de reserva en log s, vectorizado por centros; rejilla de 13, tres refinamientos de 5 entre los vecinos del mejor, volumen máximo con empate al medio; los centros que ya no pueden ganar se dejan; al final el mejor centro a 1e-10 en log s. | `scale_block` en cada centro: otra altura de vértice y 62 evaluaciones (decisión 3); una búsqueda 2D del vértice: el doble de evaluaciones para lo mismo. | RF-6, RF-7, RF-8 |
| **La región de la cuña escalada** (`perimeter.region_from_apex`): desde q, los dos lados del cono hasta los primeros puntos A′ y B′ de la sección y la cadena entre ellos que mira a q, con el tramo de cada lado; sin colineales ni repetidos; triangulada. La de frente, el triángulo escalado. | Recortar la región de la máxima por el cono de q (Sutherland–Hodgman): en una sección con huecos deja una astilla de roca suelta más allá de la abertura; sacar el contorno de los vértices del bloque 3D: no da los tramos ni sirve para el recorte de la 006. | RF-7, RF-8 |
| **En `compute_wedges`**: `_perimeter_shapes` y `_end_shapes` escalan la región o el triángulo antes del recorte (la 006 recorta la escalada) y rehacen sólido, medidas, altura de vértice, tramos y centroide; `_Shape` y `Wedge` ganan `scale_factor` y `scaled_by` (`{"parameter", "joint"}`); después del equilibrio, el tamaño mínimo (ya lo hace) y los filtros; luego tramos y críticas. | Escalar tras el equilibrio: el FS de la cuña escalada sería el de la máxima. | RF-6–RF-8, RF-14–RF-16 |
| **Filtros** (`core/wedges/filters.py`): el modo de cada cuña válida (deslizar por una o dos juntas, por sus roles en la combinación; estable; cae; se levanta) contra los permitidos; el código de las de perímetro contra los permitidos; la cuña excluida se marca no válida con su motivo y sus datos. | Quitar las cuñas excluidas del resultado: la referencia las da como no válidas y el panel dice por qué. | RF-12–RF-15 |
| **API** (`api/ops/scaling.py`): `scaling_get` (los límites, los valores actuales de «Todas» con la cuña que los tiene y de cada cuña, y por cuña s y «Escalada por»), `scaling_set` (paso «Scale wedges»: `target` «all» o un número; las medidas que se nombran), `scaling_maximize` (paso «Maximize wedges»), `filter_get`, `filter_set` (paso «Failure mode filter»). La continuidad, en las propiedades de `joints_set`. | Una operación por límite: catorce para lo mismo. | RF-3–RF-5, RF-9, RF-12, RF-13, RF-17 |
| **Página «Joint Structure»** (`gui/continuity_page.py`) del editor común de propiedades en «Input Data», como `WaterPage`: tipo en un desplegable (texto traducido, valor en `itemData`) y su valor en metros del proyecto, oculto con «Infinite». | Dos columnas más en la tabla de juntas: la referencia la tiene en la propiedad. | RF-1 |
| **Diálogo «Scale Wedges»** (`gui/scale_dialog.py`), no modal: tres grupos (trazas, persistencias, datos de la cuña) con casilla, valor actual (y la cuña que lo tiene con «Todas») y `ValueBox` en las unidades del proyecto, deshabilitada si la casilla no está marcada; desplegable «Wedge to Scale» con «Todas» y cada cuña formada con su color; «Maximize», «Apply», «OK», «Cancel». La longitud fuera del plano, deshabilitada con su motivo para una de frente. Lo que no se aplica se guarda por cuña mientras el diálogo está abierto. | Un diálogo modal: RF-11 pide aplicar sin cerrar. | RF-3–RF-5, RF-9–RF-11 |
| **Diálogo «Failure Mode Filter»** (`gui/filter_dialog.py`), modal (`open()`): dos grupos con su casilla «Apply» que habilita sus casillas; los modos con las juntas de la combinación (J1 60/030…); los códigos con su cuña. | — | RF-12, RF-13 |
| **Ventana** (`gui/scaling_window.py`, mixin): acciones «Scale Wedges...» y «Failure Mode Filter...» en «Analysis», su inventario, la puerta (sin sección: por qué), el menú contextual del panel y de los diseñadores, la marca de la barra de estado del filtro; los campos «Scaling Parameter» y «Scaled By» en `wedge_fields`; «[8s]» en `wedge_title` y «8s» en `support_drawing`; las cuñas filtradas en gris discontinuo en los diseñadores. | — | RF-8, RF-10, RF-14 |

## Capas y archivos

Respetando `core → api → {gui, mcp_server}` (el núcleo no importa Qt):

- `ogr_infrablock/core/joints/model.py` — `Continuity` en `JointProperty`.
- `ogr_infrablock/core/wedges/options.py` — las partes `scaling` y `filter`.
- `ogr_infrablock/core/wedges/scaling.py` — límites, homotecia, búsqueda, cuña escalada.
- `ogr_infrablock/core/wedges/perimeter.py` — `region_from_apex`.
- `ogr_infrablock/core/wedges/filters.py` — los filtros.
- `ogr_infrablock/core/wedges/compute.py` — escalado antes del recorte, `scale_factor`, `scaled_by`, filtros.
- `ogr_infrablock/core/project/model.py`, `fileformat.py` — registra las partes; versión 10 y su migración.
- `ogr_infrablock/core/messages.py` — `scale.*`, `filter.*`, `wedge.filtered_*`.
- `ogr_infrablock/api/ops/scaling.py` (y `__init__.py`).
- `ogr_infrablock/gui/continuity_page.py`, `gui/scale_dialog.py`, `gui/filter_dialog.py`, `gui/scaling_window.py`,
  `gui/input_data.py`, `gui/joint_values.py`, `gui/actions.py`, `gui/inventory.py`, `gui/main_window.py`,
  `gui/wedge_fields.py`, `gui/wedges_panel.py`, `gui/support_drawing.py`, `gui/section_view.py` (menú contextual).
- `ogr_infrablock/i18n/es_scaling.py` — textos nuevos; `i18n/__init__.py` lo junta.
- `tests/_reference.py` — el Tutorial 02 y los valores actuales del 01.

## Modelo de datos

```
model.joints.properties[k].continuity = {"type": "infinite" | "persistence" | "trace_length", "value": 5.0}

model.scaling = {"all": LIMITS, "wedges": {"1": LIMITS, ..., "10": LIMITS}}
LIMITS = {"trace": [{"on": false, "value": null}, ×3], "persistence": [ … ×3],
          "volume": {"on": false, "value": null}, "weight": …, "exposed_area": …, "apex_height": …,
          "z_length": …}

model.filter = {"modes": {"apply": false, "sliding_12": true, "sliding_13": true, "sliding_23": true,
                          "sliding_1": true, "sliding_2": true, "sliding_3": true, "stable": true,
                          "falling": true, "lifting": true},
                "codes": {"apply": false, "allow": [true, ×8]}}
```

Unidades internas (m, m², m³, kN). Un valor `null` es «nunca dado»; marcado exige un número > 0. Las cuñas sin
límites se omiten de `wedges`. En el resultado «wedges», cada cuña gana `"scale_factor"` (1.0 sin escalar) y
`"scaled_by"` (None, o `{"parameter": "trace_length" | "persistence" | "volume" | "weight" | "exposed_area" |
"apex_height" | "z_length" | "tunnel_length", "joint": número de junta o None}`). Un resultado de la versión 9 no los
tiene: la ventana los lee como sin escalar.

## Validación numérica

- Analítica (homotecia): tetraedro en una cara plana con traza de una junta a la mitad: ×0,5, ×0,25, ×0,125 a 1e-12,
  s = 0,5; una cuña de frente igual; el FS sin cohesión, igual a 1e-9; con cohesión, sube.
- Tutorial 01 sin límites: los valores actuales de la captura 084 a 1e-5.
- Tutorial 02 (su fichero): en cada paso, «Escalada por» de cada cuña como en sus imágenes; pesos de las de perímetro a
  1 %; la de suelo con 3,00994 m de traza de J3 a 1e-4 (volumen 2,17879 m³, peso 58,8274 kN, altura 1,86393 m).
- Consistencia: la cuña escalada de cara curva cumple sus límites a 1e-9, su volumen es el de la búsqueda y es menor
  que el de la máxima; la región recortada tiene el área de la cuña escalada en la sección.
- Regla 7: cada límite (por junta, por medida, para «Todas» y para una), la continuidad (tipo y valor), la longitud
  del túnel y cada casilla de cada filtro mueven algún número o la validez de alguna cuña.

## Estrategia de tests

- Núcleo (sin Qt): `test_scaling_model.py` (continuidad, partes, rutas de error, huella, formato 10),
  `test_wedges_scaling.py` (límites combinados, homotecia, búsqueda, región, recorte después, sostenimiento, agua,
  Tutoriales 01 y 02, regla 7), `test_wedges_filters.py` (cada modo, cada código, aplicar o no, críticas, analizador),
  `test_project_file.py` (versión 10).
- API: `test_api_scaling.py` (leer, poner, maximizar, deshacer, filtros, continuidad por `joints_set`).
- Ventana (offscreen): `test_scaling_window.py` (página de continuidad, diálogo de escalado con «Todas» y una cuña,
  aplicar sin cerrar, maximizar, menú contextual, filtro y su barra de estado, «8s», campos nuevos, español y tema
  oscuro, menú y buscador).
- Tiempos: `test_scaling_timing.py` (`TIMED`).

## Riesgos

- Una región con huecos (sección no convexa): la búsqueda mide la cuña como OGR-CoreBlock la escala (con la astilla de
  roca del hueco, si la hay) y la cuña dada es la de su vértice (sin ella): puede quedar algo menor que su límite.
- Una medida con saltos (una junta que deja de cortar una cara al mover la cuña): Illinois cae a la bisección; el
  número de pasos está acotado.
- El tiempo de las cuñas de cara curva (decisión 24): se mide en `test_scaling_timing.py`.

## Cambio del 2026-12-18: la mayor cuña escalada (decisión 31, R01-36)

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| `scale_perimeter` por etapas sobre los candidatos (`_Known`): 13 centros, las cuñas de los vértices (`_Corners`, sacada de la búsqueda de la decisión 46 de la 012, que la usa igual), tres rondas alrededor de los tres mejores picos (`_peaks`) y tres alrededor del mejor | Más centros de partida (25, 41): aún cortas y +6 a +43 % de tiempo | RF-7 |
| `_Curved.solve(floor)`: la poda contra la mejor de las etapas anteriores; corchetes de partida cerca de la raíz; las cuñas de los vértices y los refinamientos a 1e-3 | Partir de s = 1 a 1e-5: el doble de filas de `block` | RF-7 |
| `_final`: cada candidata elegida como cuña dada (`_Exact.refine`, a 1e-10, que empieza con un paso de homotecia); la mayor de hasta 4 | Elegir por la medida de la búsqueda: mide de más junto a un vértice y en entrantes | RF-6, RF-7 |
| `SCALE_SEARCH` en la huella de lo que escala una cuña de perímetro | Cambiar la huella de todo proyecto | — |
| Rendimiento: 1000 ms en `test_scaling_timing.py` | Dejar 600: no cabe la búsqueda nueva | — |

