# Plan 006 — Superficie del terreno y superficies y planos de truncamiento

Sin código. Cada apartado dice qué RF cubre. Spec aprobada el 2026-12-08 tras la reevaluación (la
propietaria pidió seguir hasta completarla); dependencias duras comprobadas ese día (spec, «Dependencias»).

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **Una parte nueva del modelo, `boundaries`** (`core/section/boundaries.py`): superficie del terreno (vértices, abierta), de truncamiento (vértices y si es cerrada), planos de frente cercano y lejano y plano del pozo (cada uno activo y su distancia, 1 m por defecto como la referencia). Valor inmutable; se lee campo a campo con su ruta. | Guardar las superficies dentro de la parte `section`: la sección se borra y se sustituye (spec 002, RF-11, RF-15) sin tocar las superficies, y su formato ya está fijado. | RF-8, RF-9, RF-14, RF-17, RF-27 |
| **Comprobar una superficie es una función que devuelve el motivo** (como `section.model.check`): vértices repetidos fuera, mínimo de vértices, que no se cruce a sí misma, que no corte la sección (un contacto en un punto se acepta) y, la del terreno, que no pase por debajo de ninguna parte de ella; la de truncamiento cerrada, que la rodee. Da los puntos de cruce para marcarlos y la nota de RF-5. | Comprobar en la ventana: la API y el cálculo (RF-26) la necesitan sin ventana. | RF-4, RF-5, RF-26, RF-31 |
| **«Por debajo» con rayos verticales en Y local**: la superficie del terreno está por debajo si un punto suyo tiene la sección encima en la misma X (se prueban sus vértices y su altura en la X de cada vértice de la sección: entre esas X el orden de dos polilíneas que no se cortan no cambia). | Exigir una polilínea función de X: rechazaría terrenos con voladizo que no tocan la sección. | RF-4 |
| **El recorte de una cuña de perímetro es 2D** (decisión 4 de la spec, `core/wedges/truncation.py`): la región de la cuña (spec 005) y las polilíneas forman una partición plana (cortes de segmento contra segmento, partición de cada lado en sus cortes, los trozos de polilínea dentro de la región, poda de los extremos sueltos y de los lazos que no tocan el contorno, recorrido de caras); se quedan las caras con algún lado en la excavación. Cada lado lleva su tipo: excavación (con sus tramos), junta (lado del cono) o recorte (con el origen). | Recortar el poliedro en 3D por cada triángulo de la polilínea extruida: una superficie no convexa no es un semiespacio, y quedarse con «el lado de la excavación» de una polilínea abierta que no abarca la cuña no tiene sentido; librería de polígonos: dependencia nueva. | RF-3, RF-5, RF-10 |
| **La cuña recortada como bloque de OGR-CoreBlock**: cada pieza se triangula como la región (orejas) y cada triángulo es una parte con las tres juntas, sus lados en la excavación (`FREE`, tramo), sus lados de recorte (`CLIP`, fuente = origen) y sus diagonales (`PARTITION`); las medidas son las de `geometry.block` (las caras `CLIP` no cuentan como expuestas ni en las trazas). La de frente gana un semiespacio `CLIP` paralelo al frente a la distancia d. | Calcular volúmenes aquí: son del núcleo (AGENTS.md). | RF-12, RF-15, RF-18, RF-20 |
| **Solo se recalcula lo que se corta**: la cuña sin recortar se mide como hasta ahora (su centroide da el nombre, decisión 7); si alguna superficie la corta, se mide la recortada. La altura de vértice recortada es la mayor distancia de un vértice de las piezas al contorno (decisión 6); en la de frente, min(h, d). | Medir siempre la recortada: duplicaría el coste sin recorte. | RF-20, RF-23 |
| **Qué superficies actúan** (`truncation.active_cuts`): cada superficie se comprueba con la sección del momento; una no válida, o la del terreno en un pozo, no recorta y deja una nota en el resultado. | Impedir cambiar la sección si deja una superficie mal: la sección es lo primero que se dibuja y se rehace. | RF-26, RF-29 |
| **El resultado gana**, por cuña, `truncated_by` (los orígenes de las caras de recorte de área no nula: `ground_surface`, `truncation_surface`, `near_end_plane`, `far_end_plane`, `ground_plane`), `pieces` (las piezas recortadas, cada lado con su tipo) y `cut_distance` (frente); el `outline` sigue siendo la región sin recortar. Un frente a distancia 0 deja la cuña no válida con su motivo. | Guardar solo la marca: las specs 009 y 011 tendrían que repetir el recorte para dibujar y poner bulones. | RF-15, RF-21, RF-22 |
| **Formato 6**: `model.boundaries`; la migración 5 → 6 añade la parte por defecto (nada); `tests/data/format_v6.ogrib`. La huella deja fuera la distancia de un plano apagado. | Aceptar ficheros sin la parte: la lectura estricta de la 001 nombra lo que falta. | RF-27 |
| **API** (`api/ops/boundaries.py`): `boundaries_get`, `surface_check`, `surface_set`, `surface_move`, `surface_delete` (con `kind` «ground» o «truncation»), `end_planes_set` y `ground_plane_set`; cada edición es un paso con nombre. `dxf_import` gana `target` y `chain`; `dxf_export` escribe las superficies en sus capas. | Una operación por superficie y verbo (12 operaciones casi iguales): más superficie para el MCP sin ganar nada. | RF-24, RF-28, RF-30 |
| **Dibujo**: una orden `DrawSurface` (máquina de estados como `DrawSection`: punto, «u», «t», «a»; la de truncamiento además «c», clic en el primero e «i»; Intro termina la abierta) y `MoveSurface` (punto base y segundo punto, o `@dx, dy`); editar abre la tabla de coordenadas con sus vértices. La acción «Close Section» pasa a «Close Polygon» (cierra también la de truncamiento). | Diálogos de coordenadas solos: la spec pide las herramientas de la 002. | RF-1, RF-9, RF-24 |
| **Planos**: dos diálogos pequeños, «End Truncation Planes...» (dos casillas y dos distancias) y «End Ground Plane...» (casilla y distancia), con `ValueBox` en la unidad de longitud del proyecto; deshabilitados con su motivo (sin sección, sin cuñas de frente, fuera del pozo). | Ponerlos en «Project Settings»: son geometría del modelo, como en el menú de la referencia. | RF-14, RF-16, RF-17 |
| **Vista**: la superficie del terreno, línea continua gruesa en verde (uno por tema, con contraste 3:1 sobre el lienzo, como los colores de estado de OGR-CoreBlock); la de truncamiento, discontinua en el color `caution` del tema; las dos con sus vértices, en el snap y en «Zoom All». | Dibujar las cuñas en la vista de la sección: es de la spec 011. | RF-25 |
| **DXF**: el diálogo de importar gana «Import as» (sección, superficie del terreno, de truncamiento): la lista muestra los contornos cerrados, las cadenas abiertas o las dos, cada una con su validez (`surface_check` del proyecto). | Una acción de importar por superficie: tres diálogos casi iguales. | RF-30 |
| **Marca en la lista**: el panel de cuñas añade «Truncated by …» a cada cuña recortada y la ventana «Wedge Information» una fila, fuera del filtro de campos (siempre a la vista, B11). | Un campo más del filtro: una preferencia guardada sin él lo escondería. | RF-21 |
| **Rendimiento**: test de tiempos con una superficie de 100 vértices que corta la cuña de techo de una sección de 40. | — | RNF |

## Capas y archivos

Respetando `core → api → {gui, mcp_server}` (el núcleo no importa Qt):

- `ogr_infrablock/core/section/boundaries.py` — `Surface`, `EndPlane`, `Boundaries`, `check_surface`
  (con `Checked`), la parte `boundaries` del modelo.
- `ogr_infrablock/core/project/model.py` — registra `BOUNDARIES` después de las juntas.
- `ogr_infrablock/core/project/fileformat.py` — versión 6 y su migración.
- `ogr_infrablock/core/wedges/truncation.py` — `cut_region` (partición plana), `active_cuts`, orígenes.
- `ogr_infrablock/core/wedges/solid.py` — `cut_solid` (piezas con `CLIP`) y el recorte de la de frente.
- `ogr_infrablock/core/wedges/compute.py` — recortes en las formas, `truncated_by`, `pieces`, `cut_distance`,
  notas, motivo de la de frente quitada.
- `ogr_infrablock/core/messages.py` — `surface.*`, `wedge.truncated_away`, `wedge.cut_*`.
- `ogr_infrablock/api/ops/boundaries.py` — las operaciones; `api/ops/__init__.py` las registra;
  `api/ops/dxf.py` — `target`, `chain` y la exportación; `core/section/dxf.py` — polilíneas abiertas.
- `ogr_infrablock/gui/section_commands.py` — `DrawSurface`, `MoveSurface`.
- `ogr_infrablock/gui/boundaries_window.py` — el mixin de la ventana (acciones, puesta, tabla, diálogos,
  habilitación); `gui/boundary_dialogs.py` — los dos diálogos de planos.
- `ogr_infrablock/gui/section_view.py` — dibujo y snap de las superficies.
- `ogr_infrablock/gui/dxf_dialog.py` — «Import as».
- `ogr_infrablock/gui/wedges_panel.py`, `gui/wedge_info.py` — la marca de recorte.
- `ogr_infrablock/gui/actions.py`, `gui/inventory.py`, `gui/main_window.py` — acciones nuevas en
  «Geometry».
- `ogr_infrablock/i18n/es_boundaries.py` — textos nuevos; `i18n/__init__.py` lo junta.
- `tests/_reference.py` — la sección y las superficies de los tutoriales 10 y 16 (solo números).

## Modelo de datos

`model.boundaries` (unidades internas, metros):

```
{"ground_surface": null | {"vertices": [[x, y], …]},
 "truncation_surface": null | {"vertices": [[x, y], …], "closed": false},
 "near_end_plane": {"on": false, "distance": 1.0},
 "far_end_plane": {"on": false, "distance": 1.0},
 "ground_plane": {"on": false, "distance": 1.0}}
```

La versión 5 → 6 añade esta parte por defecto. La huella del modelo deja fuera la distancia de un plano
apagado. En el resultado «wedges», cada cuña gana:

```
"truncated_by": ["ground_surface", …],
"pieces": [{"points": [[x, y], …],
            "edges": [{"kind": "joint"} | {"kind": "excavation", "segments": [3]} |
                      {"kind": "clip", "source": "ground_surface"}, …]}, …],   # [] si no se recorta
"cut_distance": null | d                                                      # la de frente recortada
```

y `notes` las de las superficies que no actúan (RF-26, RF-29). Un resultado de la versión 5 no tiene estas
claves: la ventana las lee con valor por defecto (el resultado está desfasado de todos modos: la huella del
modelo cambia con la parte nueva).

## Validación numérica

- Analítica (1e-12): túnel cuadrado de 3 × 3 m del §7 del manual de teoría, cuña de techo (3,375 m³)
  recortada a t = ½ (7/8) y t = 0,3 (1 − 0,7³), altura t·h; cuña de frente de la misma sección con un plano a
  d = h/2 (7/8) y altura d.
- Tutorial 10 (sección de su fichero de ejemplo, transcrita en `tests/_reference.py`): techo [8] 4,082 /
  3,341 / 2,157 MN; suelo [1] 5,029 MN, laterales [4] y [5] 0,011 MN, iguales con y sin superficie. Medio
  milésimo de MN.
- Tutorial 16: techo [8] 0,719 MN; frente cercano [9] 0,538 MN; [10] igual a la [9] a 1e-9 (decisión 9).
- Partición plana: casos a mano (cuadrado cortado por una recta, polilínea que termina dentro, anillo,
  contacto en V, dos superficies) con áreas exactas.

## Estrategia de tests

- Núcleo (sin Qt): `test_boundaries_model.py` (comprobación de superficies, la parte del modelo, rutas de
  error, huella), `test_truncation.py` (partición plana y analíticos), `test_wedges_truncated.py` (tutoriales
  10 y 16, RF-12, RF-20, RF-21, RF-26, RF-29, frente a distancia 0, datos del resultado),
  `test_project_file.py` (versión 6 y migración).
- API: `test_api_boundaries.py` (operaciones, pasos y deshacer, errores, DXF de superficies).
- Ventana (offscreen): `test_boundaries_window.py` (dibujar, rechazar con marcas, cerrar, tabla, mover,
  borrar y deshacer, diálogos de planos, habilitación con motivo, vista, DXF «Import as», panel e
  información con la marca).
- Tiempos: `test_boundaries_timing.py` (`TIMED`).
- Idioma y tema: los textos nuevos pasan el test de textos de la 001; los diálogos se abren en español y en
  tema oscuro en sus tests.

## Riesgos

- Robustez de la partición plana con contactos y solapes (polilínea por un vértice de la región, tramo
  colineal con un lado): tolerancia relativa al tamaño (1e-9), los trozos sobre el contorno se descartan y
  los vértices se funden; casos límite en sus tests.
- Una pieza con vértices alineados de lados de tipo distinto puede dejar la triangulación por orejas sin
  oreja: se quitan los alineados de igual tipo y, si aun así falla, la cuña se da sin recortar con una nota
  (no ocurre en los casos de contraste).
- La anomalía de la [10] del Tutorial 16 (decisión 9) queda dicha en la validación.
