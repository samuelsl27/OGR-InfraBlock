# Tareas 006 — Superficie del terreno y superficies y planos de truncamiento

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca
`[x]` al terminarla con la suite en verde. Una tarea cada vez (la propietaria pidió el 2026-12-08 seguir
hasta completar la spec).

- [x] **T1** Comprobar una superficie: `core/section/boundaries.py` con `Surface` y `check_surface` (vértices
  repetidos, mínimo de vértices, cruce consigo misma, corte con la sección y puntos de cruce, «por debajo» de
  la del terreno, cerrada que no rodea, nota de RF-5); mensajes `surface.*` con su español — RF-4, RF-5, RF-31
  (y la aceptación de RF-1 y RF-9)
  - Hecho cuando: `test_boundaries_model.py` (comprobaciones) en verde.
- [x] **T2** La parte `boundaries` del modelo (`EndPlane`, `Boundaries`, lectura con rutas, escritura,
  huella), registrada; formato 6 con su migración y `tests/data/format_v6.ogrib` — RF-8, RF-9, RF-14, RF-17,
  RF-27
  - Hecho cuando: `test_boundaries_model.py` (parte) y `test_project_file.py` (versión 6, de la 5 a la 6) en
    verde.
- [x] **T3** La partición plana `core/wedges/truncation.py::cut_region` (piezas que tocan la excavación, tipo de
  cada lado) — RF-3, RF-10
  - Hecho cuando: `test_truncation.py` (recta, polilínea que termina dentro, anillo, contacto en V, dos
    superficies, solape con un lado) en verde.
- [x] **T4** La cuña recortada como bloque: `solid.cut_solid` (partes con `CLIP`) y el plano de frente en
  `ends.end_solid`; casos analíticos — RF-15, RF-20
  - Hecho cuando: `test_truncation.py` (analíticos 1e-12 de techo y de frente) en verde.
- [x] **T5** Las cuñas recortadas en el cálculo: `active_cuts` (validez con la sección del momento, pozo),
  recorte de perímetro y de frente en `compute_wedges`, altura de vértice, nombre del sin recortar,
  `truncated_by`, `pieces`, `cut_distance`, notas, cuña quitada; `_reference.py` con los tutoriales 10 y 16 —
  RF-3, RF-10, RF-12, RF-15, RF-18, RF-20, RF-21 (datos), RF-22 (datos), RF-23, RF-26, RF-29
  - Hecho cuando: `test_wedges_truncated.py` (tutoriales 10 y 16, frente a distancia 0, superficie no válida,
    pozo) en verde.
- [x] **T6** API: `boundaries_get`, `surface_check`, `surface_set`, `surface_move`, `surface_delete`,
  `end_planes_set`, `ground_plane_set`, cada edición un paso — RF-8, RF-14, RF-17, RF-24, RF-28
  - Hecho cuando: `test_api_boundaries.py` (operaciones, pasos, deshacer, errores) en verde.
- [x] **T7** DXF de las superficies: escribir polilíneas abiertas, `dxf_export` con sus capas y `dxf_import`
  con `target` y `chain` — RF-24, RF-30
  - Hecho cuando: `test_api_boundaries.py` (importar el DXF del Tutorial 10 si está, uno escrito por el test, y
    exportar y volver a leer) y `test_dxf.py` en verde.
- [x] **T8** La vista dibuja las superficies (estilos distintos, vértices, snap, «Zoom All») — RF-25
  - Hecho cuando: `test_boundaries_window.py` (vista: lo que dibuja, snap, colores con contraste) en verde.
- [x] **T9** Dibujar las superficies: `DrawSurface`, «Add Ground Surface» y «Add Truncation Surface» en
  «Geometry», `put_surface` con las marcas de cruce, «Close Polygon», habilitación con motivo (sin sección,
  pozo) — RF-1, RF-4, RF-8, RF-9, RF-29, RF-31
  - Hecho cuando: `test_boundaries_window.py` (dibujar abierta y cerrada, rechazar con marcas, habilitación) y
    `test_actions.py`, `test_inventory.py` en verde.
- [x] **T10** Editar (tabla), mover y borrar cada superficie, con deshacer — RF-24
  - Hecho cuando: `test_boundaries_window.py` (editar, mover por dos puntos y por `@dx, dy`, borrar, deshacer)
    en verde.
- [x] **T11** «End Truncation Planes...» y «End Ground Plane...»: diálogos, habilitación con motivo — RF-14,
  RF-16, RF-17
  - Hecho cuando: `test_boundaries_window.py` (diálogos en español y tema oscuro, valores, deshabilitados con
    motivo) en verde.
- [x] **T12** «Import as» en el diálogo de importar DXF — RF-30
  - Hecho cuando: `test_boundaries_window.py` (importar una superficie del terreno y una de truncamiento) en
    verde.
- [x] **T13** La marca de recorte en el panel de cuñas y en «Wedge Information» — RF-21
  - Hecho cuando: `test_boundaries_window.py` (panel y tabla dicen «Truncated by …») en verde.
- [x] **T14** Tiempos: superficie de 100 vértices sobre una sección de 40 — RNF
  - Hecho cuando: `test_boundaries_timing.py` en verde.
- [x] **T15** Validación final — todos los RF
  - Hecho cuando: cada RF tiene su test en verde, la lista UX de la spec está marcada y la suite entera pasa.
- [x] **T16** El diálogo de importar un DXF con destino «superficie» sin el mensaje de la sección (`gui/dxf_dialog.py`) —
  RF-30 (decisión 17; Revisión 01, R01-28)
  - Hecho cuando: `test_boundaries_window.py::test_decision17_…` en verde: con destino «sección» el mensaje sale; con
    «superficie del terreno», no.

- [x] **T17** Las órdenes de una superficie en el menú del botón derecho, en la vista y en los diseñadores — RF-24
  (decisión 18; Revisión 01, R01-09)
  - Hecho cuando: `test_geometry_menu.py::test_decision18_…` en verde: «Editar…», «Mover» y «Borrar» sobre cada
    superficie; «Mover» desde el menú y «7 71» la mueve; en el diseñador de perímetro, también.
- [x] **T18** Las capas del DXF: la lectura las conserva, proponen el destino y la pieza (`core/section/dxf.py`,
  `api/ops/dxf.py`, `gui/dxf_dialog.py`) — RF-30 (decisión 19; Revisión 01, R01-09)
  - Hecho cuando: `test_dxf_layers.py` en verde: un DXF con la capa del terreno abre en «Superficie del terreno» con su
    polilínea elegida; uno con la sección y el terreno, en «Sección»; el del tutorial, como superficie del terreno.

RF que pasan a otras specs (decisión 12 de la spec): RF-6, RF-7, RF-11, RF-13, RF-19, RF-22 (3D) y la parte de
sostenimiento de RF-18; sus datos los dan T2 (modelo) y T5 (resultado).

## Validación (2026-12-08)

Dependencias duras comprobadas otra vez contra la etiqueta fijada (`v0.1.2`, sin `--dev-core`): C-004 «Hecho» en
el roadmap de OGR-CoreBlock (versión 0.1.0); I-002 e I-005 en `spec/completed/` y «Hecho» en el roadmap. Suite
entera: **503 pasados, 0 fallos, 0 omitidos**, en paralelo y en serie (`--serial`), con los 7 de tiempos al final.
La regla 9 y la cabecera SPDX, comprobadas también sobre los ficheros nuevos aún sin versionar.

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1 | `test_boundaries_model` (mínimo de vértices, abierta), `test_boundaries_window` (dibujar con puntos tecleados e Intro), `test_api_boundaries` | verde |
| RF-2 | `test_truncation` (prisma a lo largo del eje, analíticos), `test_wedges_truncated` (Tutorial 10, plunge 15) | verde |
| RF-3 | `test_truncation` (partición plana), `test_wedges_truncated` (Tutorial 10: 3,341 y 2,157 MN) | verde |
| RF-4 | `test_boundaries_model` (corta, por debajo, toca), `test_api_boundaries` (puntos de cruce), `test_boundaries_window` (marcas en la vista) | verde |
| RF-5 | `test_boundaries_model` (nota), `test_truncation` (la que termina dentro no recorta) | verde |
| RF-6, RF-7, RF-11, RF-13, RF-19 | pasan a las specs 007, 008 y 009 (decisión 12); el modelo (T2) y el resultado (T5) dan lo que necesitan | — |
| RF-8 | `test_api_boundaries` (un paso, sustituir, deshacer), `test_boundaries_window` (sustituir dicho, Ctrl+Z) | verde |
| RF-9 | `test_boundaries_model`, `test_api_boundaries` (cerrada), `test_boundaries_window` («c», clic, círculo) | verde |
| RF-10 | `test_truncation` (dos superficies, cruzadas), `test_wedges_truncated` (las dos a la vez; Tutorial 16: 0,719 MN) | verde |
| RF-12 | `test_wedges_truncated` (cara de recorte sin resistencia), `test_truncation` (no es junta ni expuesta) | verde |
| RF-14 | `test_api_boundaries` (un paso, parcial, distancia negativa rechazada), `test_boundaries_window` (diálogo en español y oscuro) | verde |
| RF-15 | `test_truncation` (1 − (1 − d/h)³ a 1e-12), `test_wedges_truncated` (Tutorial 16: 0,538 MN; más allá del vértice; a distancia 0) | verde |
| RF-16 | `test_boundaries_window` (sin sección, sin cuñas de frente: gris con motivo) | verde |
| RF-17 | `test_boundaries_window` (diálogo, gris fuera del pozo), `test_api_boundaries` | verde |
| RF-18 | `test_wedges_truncated` (recorta la [9] solo en pozo; manda el más cercano); el sostenimiento, a la 009 | verde |
| RF-20 | `test_truncation` (volumen y altura analíticos), `test_wedges_truncated` (número, nombre, ángulo, altura, áreas) | verde |
| RF-21 | `test_wedges_truncated` (datos), `test_api_boundaries` (`wedges_get`), `test_boundaries_window` (panel y tabla) | verde |
| RF-22 | 3D a la spec 011; las piezas con el tipo de cada lado, en `test_wedges_truncated` | verde (datos) |
| RF-23 | `test_wedges_truncated` (recorte antes del equilibrio); el escalado llega con la 010 | verde |
| RF-24 | `test_api_boundaries` (mover, borrar, exportar DXF), `test_boundaries_window` (tabla, mover por dos puntos y `@dx, dy`, borrar, deshacer) | verde |
| RF-25 | `test_boundaries_window` (estilos, snap, «Zoom All», contraste 3:1 en los dos temas) | verde |
| RF-26 | `test_wedges_truncated` (sección movida: no recorta y lo dice) | verde |
| RF-27 | `test_boundaries_model` (v6 byte a byte, v5 convertida, rutas, huella), `test_project_file` y los de formato de las specs 001–005 | verde |
| RF-28 | `test_api_boundaries` | verde |
| RF-29 | `test_wedges_truncated` (pozo: nota), `test_boundaries_window` (gris con motivo) | verde |
| RF-30 | `test_api_boundaries` (DXF escrito y el del Tutorial 10), `test_boundaries_window` («Importar como») | verde |
| RF-31 | `test_boundaries_model` (corta, no rodea, toca), `test_boundaries_window` (rechazo dicho) | verde |
| RNF rendimiento | `test_boundaries_timing` (mover una superficie de 100 vértices sobre la sección de 40 con todas las cuñas recortadas: ~110 ms, < 400 ms) | verde |

Validación numérica: analíticos a 1e-12 (techo del §7 recortado a t = 0,3, ½ y 0,9; frente a d = h/2 y 0,3·h);
Tutorial 10 (4,082 / 3,341 / 2,157 MN y las otras cuñas iguales) y Tutorial 16 (0,719 y 0,538 MN) a media unidad
de la última cifra publicada. La [10] del Tutorial 16 se valida por simetría (decisión 9: el 0,248 MN publicado
no corresponde a un plano a 0,5 m).

Lista UX, mirando capturas offscreen (`QT_QPA_FONTDIR=C:/Windows/Fonts`) en inglés y español, tema claro y oscuro,
a 1366×768: la ventana con el Tutorial 10 (su superficie del terreno del DXF y un anillo de truncamiento: la cuña
de techo pesa 2156,91 kN, «Recortada por la superficie del terreno»), el menú «Geometría», «Planos de truncamiento
de frente» y «Información de cuñas» con la fila «Recortada por». Todas las casillas cumplen:

- [x] La acción está en un menú y en el buscador de órdenes.
- [x] Lo deshabilitado dice por qué.
- [x] Cada número lleva su unidad.
- [x] Cambiar una superficie recalcula y redibuja.
- [x] Escape cierra solo la orden activa; todo se deshace.
- [x] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro.

**Veredicto: completa.** La propietaria dio por buenas las capturas y las decisiones de la reevaluación el
2026-12-08 y la spec pasó a `spec/completed/`.
