# Plan 005 — Cuñas de perímetro y de frente

Sin código. Cada apartado dice qué RF cubre. Spec aprobada el 2026-12-08 (la propietaria pidió seguir
hasta completarla); dependencias duras comprobadas ese día (spec, «Dependencias»).

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **El vértice de la cuña máxima de perímetro se halla en 2D.** Las tres aristas de la pirámide del código (aᵢ × aⱼ con el signo que deja dentro la tercera) se proyectan en el plano de la sección; si el arco mínimo que las contiene mide 180° o más, el código es prismático. Si no, sus dos lados uA, uB con normales interiores nA, nB fijan el vértice p por nA·p = min nA·v y nB·p = min nB·v sobre los vértices v de la sección (dos ecuaciones lineales). | Buscar el máximo moviendo el vértice y midiendo volúmenes: lento e inexacto, y la referencia (§7 del manual) lo hace por teoría de bloques. | RF-1, RF-2, RF-3, RF-4 |
| **La región de la cuña en la sección** es el polígono p → vértice de contacto A → (la cadena de la sección que da a p) → vértice de contacto B → p, la menor en área de las dos cadenas posibles; con secciones no convexas incluye las entrantes. | Usar el contorno convexo: perdería la cara expuesta de la entrante (la del escalón del Tutorial 01). | RF-1, RF-5 |
| **La cuña 3D la calcula `geometry.block` de OGR-CoreBlock** con un `BlockLayout` de partes convexas: la región se triangula por orejas; cada triángulo es una parte con las tres juntas (`JOINT`, fuente = número de la junta), sus lados sobre la sección (`FREE`, fuente = número del tramo) y sus diagonales (`PARTITION`, compartidas enteras por dos partes). | Calcular volumen y áreas aquí: es del núcleo (AGENTS.md); abanico desde el vértice: falla en las entrantes. | RF-1, RF-5, RF-11 |
| **Medidas**: volumen, áreas de cara y persistencias de `block`; traza de cada junta = Σ de sus aristas con caras libres (`trace_lengths`, «total»); área expuesta = Σ caras libres; longitud z = `extent` de los vértices de las caras libres a lo largo de Z; altura de vértice = distancia 2D de p al contorno; ángulo de vértice = min asin\|êᵢⱼ·n̂ₖ\|. | La longitud z de todos los vértices: no es la «exposed length» de la ayuda y difiere en el Tutorial 04. | RF-10, RF-11, RF-12 |
| **Cuña de frente**: el código cuyas tres aristas apuntan al frente (una sola de las ocho); su sección por el frente es un triángulo homotético; el mayor que cabe en la sección es un problema lineal en (px, py, h) contra los lados del contorno convexo (`scipy.optimize.linprog`, HiGHS), con ramificación y poda sobre los lados de las entrantes que lo corten (cinco formas de separarlos) y la comprobación final de que el triángulo está dentro. La cuña es la pirámide de juntas cortada por el plano del frente (`block`, una parte, el frente `FREE`). | Barrido numérico: inexacto (la referencia queda hasta 1e-3 por debajo); librería de polígonos: dependencia nueva. | RF-8, RF-9, RF-12 |
| **Equilibrio en lote** con `mechanics.block_equilibrium`: todas las cuñas de una terna en una llamada (N cuñas, tres caras), con la resistencia de cálculo de `design_wedge_joints`, el peso de cálculo y el sismo de `equilibrium_arguments` y `exposed` = Σ área·normal de las caras libres. La fuerza de corte es la motora si el modo es deslizar. | Una llamada por cuña: más lenta y el analizador la repetiría. | RF-13 a RF-16, RF-19 |
| **Validez**: volumen < 1e-9 m³ → «demasiado pequeña»; `size_problem` de la 003 con el peso y el ángulo de vértice; juntas paralelas → ninguna cuña con los mensajes de la 004; sin sección → ninguna cuña con «section.none». | Fallar el cálculo sin sección: el estado «falló» confunde lo que es un dato que falta. | RF-17, RF-18 |
| **Un análisis registrado «wedges»** (`core/wedges/analysis.py`, importado al final de `core/project/compute.py`), rápido (no `may_be_long`). Su `data` es JSON en unidades internas (abajo). | Un análisis por cuña o perímetro/frentes separados: los frentes dependen de la misma terna y se activan con la 003. | RF-21 |
| **Formato 5**: la migración 4 → 5 añade `"wedges": true` a `settings.analyses`; `tests/data/format_v5.ogrib`. | Aceptar ficheros sin la clave: la lectura estricta de la 001 nombra lo que falta. | RF-21 |
| **API**: `wedges_get` (todo el resultado, o por qué no lo hay) y `wedge_get` (una cuña por su número); calcular es `compute`. `combinations_compute` para el analizador. | Poner las cuñas solo en `project_summary`: un agente necesita una cuña concreta. | RF-25, RF-27 |
| **Analizador en el núcleo**: `core/wedges/combinations.py` calcula cada terna con la misma función que el análisis (un proyecto con la terna cambiada), con `cancelled` y `progress`; ordenar, filtrar, la más desfavorable y el CSV son funciones puras. La ventana lo corre con `ogr_ui.background.run_task`. | Ordenar en la tabla Qt: no se podría probar sin ventana ni dar por la API. | RF-26 a RF-32 |
| **Panel acoplable «Wedges»** (como el del eje de la 003) y **ventana «Wedge Information»** no modal con la tabla completa; el filtro de campos es una tabla de campos (clave, texto, magnitud) en `gui/wedge_fields.py` y una preferencia del usuario (`ogr_ui.user_prefs`). | Un diálogo modal: la guía pide no bloquear; guardar el filtro en el proyecto: no cambia ningún resultado. | RF-22, RF-23 |
| **Colores**: `gui/wedge_colours.py`, la paleta de Okabe e Ito (8, `ui.colours.BLOCK_PALETTE`) para 1–8 y dos de Tol (2021) para 9 y 10, por número. | Colores por código: las de frente chocarían con la de perímetro del mismo código. | RF-24 |
| **Rendimiento**: se pide a OGR-CoreBlock calcular en lote las partes convexas de igual tamaño (`../../Promps/2026_12_08_infrablock_pide_coreblock_partes_en_lote.md`); el test de tiempos pide 600 ms con 200 vértices y 100 ms con 40 (corregido por la propietaria a la vista de las medidas). | Agrupar las partes aquí: duplicaría la unión de partes del núcleo (decisión 2 de la spec). | RNF |

## Capas y archivos

Respetando `core → api → {gui, mcp_server}` (el núcleo no importa Qt):

- `ogr_infrablock/core/wedges/__init__.py` — el paquete.
- `ogr_infrablock/core/wedges/perimeter.py` — pirámide de un código, ángulo de vértice, cono proyectado,
  vértice, región 2D, altura de vértice y triangulación.
- `ogr_infrablock/core/wedges/solid.py` — la cuña como bloque de OGR-CoreBlock (semiespacios y
  `BlockLayout` de partes convexas) y sus medidas con `geometry.block` (apartado añadido al implementar:
  lo comparten las cuñas de perímetro y de frente).
- `ogr_infrablock/core/wedges/ends.py` — código de frente, triángulo máximo (programa lineal con poda) y
  semiespacios de la cuña de frente.
- `ogr_infrablock/core/wedges/compute.py` — de un proyecto a las cuñas: geometría, medidas, equilibrio,
  validez, nombres, sismo, tramos, críticas; los valores (`Wedge`, `JointFace`, `WedgeSet`) y su `data`.
- `ogr_infrablock/core/wedges/analysis.py` — el análisis «wedges» registrado.
- `ogr_infrablock/core/wedges/combinations.py` — el analizador (todas las ternas, ordenar, filtrar, la más
  desfavorable, CSV).
- `ogr_infrablock/core/project/compute.py` — importa el análisis al final.
- `ogr_infrablock/core/project/fileformat.py` — versión 5 y su migración.
- `ogr_infrablock/core/messages.py` — mensajes nuevos (`wedge.*`, `combinations.*`).
- `ogr_infrablock/api/ops/wedges.py` — `wedges_get`, `wedge_get`, `combinations_compute`; en `OPERATIONS`.
- `ogr_infrablock/gui/wedge_colours.py`, `gui/wedge_fields.py` (campos, textos, magnitudes, valor
  escrito), `gui/wedges_panel.py` (panel), `gui/wedge_info.py` (ventana y filtro),
  `gui/combination_analyzer.py` (diálogo), `gui/wedges_window.py` (las acciones de la ventana, como
  `joints_window.py`).
- `ogr_infrablock/gui/actions.py`, `gui/inventory.py`, `gui/main_window.py` — acciones nuevas: «Wedges
  Panel» (View), «Wedge Information...» (Analysis, Ctrl+I como la referencia), «Filter Wedge Info...»
  (View), «Combination Analyzer...» (Joints).
- `ogr_infrablock/i18n/es_wedges.py` — textos nuevos; `i18n/__init__.py` lo junta.
- `tests/_reference.py` — la sección del Tutorial 04 y las tablas de resultados de los tutoriales 01 y 04
  (solo números).

## Modelo de datos

El modelo no cambia; el fichero pasa a la versión 5 porque `settings.analyses` gana `"wedges"` (true por
defecto; la migración 4 → 5 lo añade). El resultado se guarda en `results.wedges.data` (unidades
internas; un no finito se escribe `"inf"`/`"nan"`, spec 001):

```
{"combination": [1, 2, 3],
 "note": null | {said},                      # sin sección, juntas paralelas
 "seismic": null | {"coefficient": k, "direction": [E, N, U] | "sliding"},
 "wedges": [{"number": 8, "kind": "perimeter" | "end", "name": "Roof", "code": "111",
             "valid": true, "reason": null | {said},
             "fs": 0.0 (inf si estable), "mode": "falling", "sliding_joints": [],
             "volume", "weight", "z_length", "exposed_area", "required_pressure" (nan: inalcanzable),
             "resisting_force", "driving_force", "shear_force", "apex_height", "apex_angle",
             "direction": [E, N, U] | null, "trend", "plunge",
             "joints": [{"number", "dip", "dip_direction", "area", "persistence", "trace",
                         "normal_force", "water_force", "shear_strength"} × 3],
             "segments": [3, 4, 5],          # tramos de la sección (de 1) en que se apoya
             "apex": [x, y, z], "outline": [[x, y], …]}],   # locales: vértice y región 2D (o triángulo del frente)
 "not_formed": [{"code": "001", "reason": {said}}],
 "segments": [{"segment": 1, "wedges": [1], "apex_height", "weight", "required_pressure"}],
 "critical": {"min_fs": 8 | null, "max_pressure": 6 | null}}
```

El vértice y la región bastan para rehacer la cuña (las vistas de la 011, el sostenimiento de la 009):
la cuña es la pirámide de juntas con vértice `apex` cortada por la región extruida, o por el frente.

## Validación numérica

- Tutorial 01 (resultados por lotes de la referencia, todas sus cifras): cuñas 1, 3, 6 y 8 a 1e-9
  relativo en todos los campos de RF-10 y RF-11; 9 y 10, código, modo y FS a 1e-4, y volumen, área y
  altura de vértice ≥ referencia y a menos de 1e-4 relativo. FS de diseño 1,5: 0,042 y 0,048 MPa.
- Tutorial 04 (diez ternas): volumen y altura de vértice de cada cuña de perímetro a 1e-6 (salvo las dos
  que la referencia no forma); de cada cuña de frente, modo y FS a 1e-9, volumen ≥ referencia y a menos
  de 2e-3.
- Manual de teoría §7 (3 × 3 m: 3,375 m³ y 5,5114 m², 1e-4) y §9 (5 × 5 m: 5,208 m³ y 5,103 m², 1e-3).
- Analíticas: V = A·h/3 en techo plano (1e-12); triángulo equilátero y h = r·tan β (1e-12).
- Simetría del círculo con las juntas por defecto (1e-9) y del giro de 180° del trend.
- Analizador: cada fila igual (exactamente) a la terna calculada sola.

## Estrategia de tests

- Núcleo (sin Qt): `test_wedges_perimeter.py` (cono, vértice, región, prismáticas, esquinas, manual §7 y
  §9, analíticas), `test_wedges_ends.py` (código, triángulo exacto en convexa y con entrante),
  `test_wedges_compute.py` (Tutorial 01 entero, FS de diseño 1,5, validez, nombres, sismo, tramos,
  críticas, simetría, pozo, sin sección, paralelas), `test_wedges_reference04.py` (las diez ternas),
  `test_wedges_combinations.py` (ternas, orden, filtro, la más desfavorable, CSV, cancelar),
  `test_project_file.py` (versión 5 y migración).
- API: `test_api_wedges.py` (`wedges_get`, `wedge_get`, `combinations_compute`, resultado guardado y
  vuelto a abrir).
- Ventana (offscreen): `test_wedges_panel.py` (lista, gris con motivo, crítico, colores, filtro, barra de
  estado), `test_wedge_info.py` (tabla, unidades, copiar), `test_combination_analyzer.py` (deshabilitado
  con tres juntas, calcular, ordenar, filtrar, usar con deshacer, exportar).
- Tiempos: `test_wedges_timing.py` (`TIMED`).
- Idioma y tema: los textos nuevos pasan el test de textos de la 001; los diálogos se abren en español y
  en tema oscuro en sus tests.

## Riesgos

- El rendimiento con 200 vértices depende de OGR-CoreBlock (decisión 2): mitigado con la petición y el
  requisito de 600 ms mientras; con 400 vértices una terna tarda ~3,8 s (la persistencia del núcleo crece
  con el cuadrado de las partes), y el analizador de combinaciones, que repite el cálculo por terna, va en
  segundo plano con Cancelar.
- La triangulación por orejas con vértices casi alineados (DXF): se quitan los alineados antes y se
  prueba con las 85 del Tutorial 04.
- La poda del triángulo de frente es exponencial en el peor caso: se limita a 64 ramas; si se agota, se
  da el mejor triángulo válido hallado y se avisa (no ocurre en los casos de contraste).

## Cambio (2) del 2026-12-20 (decisión 17, R01-03 de la Revisión 01)

| Decisión | Alternativa descartada y por qué |
|---|---|
| `solid.measures` asienta la cuña (`settle`): el bloque con la tolerancia por defecto; si una parte sale vacía, plana o no acotada, otra vez con `FINE_TOL` (1e-13); si sigue, diagnóstico parte a parte y fuera las finas (`THIN_SHARE`, 1e-3 del área en la sección) o la medida falla | `rel_tol` fino siempre: cambia toda cuña |
| `Solid.tol`, `part_areas`, `contour`; `Measures.solid`, `dropped`, `failed`; todo lo que vuelve a pedir el bloque usa `solid.tol` (escalado, sostenimiento) | Asentar cada fila de la búsqueda: una llamada más por fila |
| La traza de cada junta, la mayor entre la del núcleo y la de sus aristas sobre el contorno de la excavación (`_contour_traces`) | Oreja en el vértice de contacto: no siempre existe |
| Motivos `wedge.unmeasurable`, `wedge.joint_without_face` y la nota `wedge.thin_part`; `_invalid_reason` en `compute.py` | Un motivo para todo: falso |
| `WEDGE_MEASURE` en la huella de la sección | Marcar solo algunos proyectos: no se sabe cuáles |

Archivos: `core/wedges/solid.py`, `compute.py`, `scaling.py`, `support.py`, `core/section/model.py`, `core/messages.py`,
`i18n/es_wedges.py`; tests `test_wedges_thin_parts.py` (nuevo), `_reference.py`, `_wedge_projects.py`,
`test_wedges_reference04.py` (sin la exención de la decisión 6 (c)).

## Cambio (2) del 2026-12-21: la posición no única (decisión 20, R01-06)

| Decisión | Alternativa descartada y por qué |
|---|---|
| Un módulo `core/wedges/position.py`: el recorrido de una cara de frente (`end_slide`: contactos, direcciones que no rompen ninguno, alcance exacto contra el contorno convexo y comprobado con entrantes), el de una huella recta (`straight_slide`, de la 010), el área de una escalada (`end_area`) y el alcance de un bulón (`reaches`, programa lineal en el punto del bulón y el del recorrido) | Dentro de `ends.py`: su búsqueda no cambia, y lo de la posición lo comparten las de frente y las escaladas |
| `compute._end_shapes` pone la cara en el medio antes de escalarla; `Wedge.position_range` y `position_bolts` en sus datos; `support.spot_rows` | Cambiar `search_face` (sus tests dicen lo que el programa lineal da, exacto) |
| `WEDGE_POSITION` en la huella de toda sección | Subir el formato: los datos nuevos son del resultado |
| Los textos en `api/report/fields.py` (`position_text`, `position_bolts_text`) para el panel, «Wedge Information» y el informe | Un texto por sitio |
