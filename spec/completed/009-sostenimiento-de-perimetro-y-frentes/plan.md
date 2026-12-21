# Plan 009 — Sostenimiento de perímetro y de frentes

Sin código. Cada apartado dice qué RF cubre. Spec aprobada el 2026-12-09 tras la reevaluación (la propietaria pidió
seguir hasta completarla); dependencias duras comprobadas ese día (spec, «Dependencias»: C-008 y C-016b con la
`v0.1.2`, confirmada por la propietaria el 2026-12-09, como en las 003, 004 y 007).

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **El sostenimiento es una parte nueva del modelo, `support`** (`core/support/model.py`): `Support` inmutable con las propiedades de bulón (`BoltProperty`: clave, nombre, color, tipo, los seis parámetros de cada uno de los siete tipos, tabla de usuario, eficiencia y su método, corte) y de gunita (`ShotcreteProperty`: clave, nombre, color, espesor, resistencia, peso específico), las mallas, los bulones sueltos, las capas y las presiones de perímetro, y las mallas, los sueltos, las capas y la presión de los frentes. Lectura con rutas de error y las claves de propiedad comprobadas. | Usar `BoltProperty` de `ogr_coreblock.ui.editors.model`: importarlo carga PySide6 (el paquete `ui.editors` importa sus widgets) y el núcleo no importa Qt; la ventana convierte. | RF-5, RF-12, RF-13, RF-15–RF-18, RF-31, RF-32 |
| **Formato 9**: migración 8 → 9 que añade `support` por defecto y `stress.pressures_as_boundary` (true); `tests/data/format_v9.ogrib`. La huella, sin nombres ni colores. | Aceptar ficheros sin la parte: la lectura estricta de la 001 nombra lo que falta. | RF-29, RF-32 |
| **La geometría del sostenimiento, sin Qt** (`core/support/layout.py`): `Contour` (longitud de arco, proyección de un punto, punto y normal en s con la regla del tramo que sigue, tramo antihorario entre dos puntos, vuelta entera si coinciden); las posiciones de una malla; las direcciones (normal, trend/plunge locales, ángulo con X, radial; ángulo fuera del plano); las filas z = desfase + k·s en la extensión z de las cuñas; las retículas de frente dentro de la sección; los intervalos de capas y presiones y sus solapes; el recorte por la superficie del terreno. | Calcularla en la ventana: la API (y la 015) la necesitan igual; el diseñador dibuja con las mismas funciones. | RF-5–RF-8, RF-10, RF-12, RF-13, RF-15, RF-17–RF-19, RF-23, RF-28 |
| **Las cargas del sostenimiento de cada cuña** (`core/wedges/support.py`): por cuña, los bulones de su lado con `bolt_crossing` de OGR-CoreBlock sobre su bloque (las caras `CLIP` de truncamiento como caras de salida; las del terreno, no), con las propiedades de cálculo (`design_bolts`); la gunita por capa con `shotcrete_force` sobre los polígonos de la cara expuesta recortados al tramo (áreas y trazas de junta cubiertas), con `design_shotcrete`, y su peso con `design_load` (permanente desfavorable); la presión con `pressure_force` sobre el área cubierta. Da la fuerza activa extra, la pasiva fija y una función ŝ → fuerza pasiva de los bulones (`bolt_forces`), y los datos por bulón. | Pedir a OGR-CoreBlock una función «sostenimiento de un bloque»: la geometría de dónde está cada bulón y qué cubre cada capa es propia del túnel; las fórmulas ya son suyas. | RF-16, RF-20–RF-24, RF-30 |
| **Equilibrio con sostenimiento** (`core/wedges/compute.py`): el cálculo de hoy da el FS sin sostenimiento; si algún sostenimiento actúa, `_equilibrium` se repite con las cargas: A = W + agua + activa del sostenimiento, ŝ con `sliding_direction` (sismo incluido), P = pasiva fija + bulones(ŝ), `block_equilibrium(active, passive)`; con agua, el lote en seco igual; con tensiones, `stressed_equilibrium` gana `passive` (array o función de ŝ) y su FS con sostenimiento (−P·ŝ + Σ(J+T))/(A·ŝ) y de caída con P. `Wedge` gana `fs_unsupported` y `supported`; `WedgeSet` gana `bolts` (los que actúan, con su cuña, origen, Lw, La, modo, eficiencia y fuerza, con la dirección final de la cuña). | Meter el sostenimiento en una sola pasada y sacar el FS sin él de las tres de OGR-CoreBlock: el «unsupported» del núcleo usa la A con el sostenimiento activo y no es «sin sostenimiento» (B11 pide el de la cuña sin nada). | RF-21, RF-22, RF-26, RF-30 |
| **Condición de contorno** (`core/stress/bem.py`, `field.py`): `solve` toma una presión por elemento (kPa, compresión) que suma −p·n̂ a la tracción buscada; la clave de la caché la lleva. `stress_context` la saca de las presiones de perímetro si la casilla está marcada. | Una segunda solución sumada: la misma cuenta con otra caché más. | RF-29 |
| **API** (`api/ops/support.py`): `support_get` (la parte y las alturas máximas de vértice), `support_properties_set` (paso «Support properties»; rechaza borrar una propiedad en uso), `support_add`, `support_edit` (pasos con el nombre del elemento), `support_delete` (varios en un paso «Delete support»), `end_support_set` (capas y presión de los frentes), `support_bolts` (los bulones que actúan). RF-19 en `support_add`/`support_edit` con `ApiError` que dice con cuál se solapa y el tramo. `section_delete` borra el sostenimiento puesto en su paso. | Una operación por tipo de elemento: doce operaciones para lo mismo; el tipo es un dato. | RF-19, RF-28, RF-31, RF-33 |
| **Diseñadores como modos de la vista de la sección** (`gui/section_view.py`, `gui/support_drawing.py`): la vista gana `mode` (`section`, `perimeter`, `end`) y lo que dibuja cada modo: contornos de cuñas con su color y número, bulones (cortan / todos / ninguno), tiras de gunita por dentro del contorno, flechas de presión, retículas de frente y una leyenda. «View» gana los tres modos (Ctrl+1, Ctrl+7, Ctrl+8), la cuña de frente que se ve y la visibilidad de bulones (preferencia del usuario). | Un widget por diseñador: duplicaría rejilla, enganche, zoom y órdenes; la 011 traerá el selector y reusará estos modos. | RF-1–RF-3, RF-27 |
| **Órdenes de sostenimiento** (`gui/support_commands.py`): picar dos puntos del contorno con la malla, capa o presión provisional (antihoraria, con su número de bulones; «r» invierte), picar un punto (sobre el contorno o dentro de la sección), picar el punto de perforación, y elegir elementos (editar: uno; borrar: varios e Intro). Sobre el marco de órdenes de la 002 (`Command`). | Arrastrar extremos como la referencia: más máquina de estados; volver a picar o teclear hace lo mismo (decisión 23). | RF-5, RF-11–RF-13, RF-15, RF-17, RF-18, RF-28 |
| **Diálogos** (`gui/support_dialogs.py`): malla de perímetro, bulón suelto, capa, presión, malla de frente, bulón suelto de frente, gunita y presión de los frentes (lista de capas y presión), propiedades de gunita (lista con nombre y color y el `ShotcreteEditor` común). Las propiedades de bulón con `BoltPropertiesDialog` común, con la opción activo/pasivo oculta. Se abren con `open()`. Cada número con `ValueBox` en las unidades del proyecto; la altura máxima de vértice en el pie. | Un editor de lista de gunita en OGR-CoreBlock: hoy su `ShotcreteEditor` edita una sola; se le pide (prompt en `../../Promps/`) y, mientras, la lista vive aquí. | RF-5, RF-9, RF-12, RF-13, RF-15–RF-18, RF-31 |
| **Ventana** (`gui/support_window.py`, mixin): acciones de «Support» y «View», su inventario, la puerta de cada una con su motivo, llevar al diseñador, «Bolt Information» (`gui/bolt_info.py`, no modal, con su filtro de columnas como preferencia) y el FS sin sostenimiento en el panel y en «Wedge Information» (campo nuevo «Unsupported Factor of Safety»). | — | RF-3, RF-4, RF-25–RF-28 |
| **Rendimiento**: test de tiempos con una malla de 200 bulones (añadir y editar < 400 ms, cálculo y dibujo). | — | RNF |

| **Cambio (3) del 2026-12-21 (R01-19)**: el dibujo de los diálogos de bulón con la geometría del cálculo (`core/support/preview.py`, sin Qt; `gui/bolt_preview.py` lo pinta a la derecha del formulario) y el dato emergente de cada ángulo, repuesto tras el motivo de la `ValueBox`; la guía del servidor MCP. | Cambiar el convenio para parecerse a otro programa: el de trend y plunge es el geológico; el del ángulo fuera del plano pediría un formato nuevo (decisión 40). | RF-34, RF-35 |

## Capas y archivos

Respetando `core → api → {gui, mcp_server}` (el núcleo no importa Qt):

- `ogr_infrablock/core/support/model.py` — la parte `support`.
- `ogr_infrablock/core/support/layout.py` — contorno, mallas, direcciones, filas, retículas, intervalos, recorte.
- `ogr_infrablock/core/wedges/support.py` — las cargas del sostenimiento de cada cuña y los datos de los bulones.
- `ogr_infrablock/core/wedges/compute.py`, `solid.py`, `stress.py` — el sólido en `_Shape`, el equilibrio con
  sostenimiento, `fs_unsupported`, `bolts`.
- `ogr_infrablock/core/stress/bem.py`, `field.py`, `model.py` — la presión en el contorno y su casilla.
- `ogr_infrablock/core/project/model.py`, `fileformat.py` — registra `SUPPORT`; versión 9 y su migración.
- `ogr_infrablock/core/messages.py` — `support.*`.
- `ogr_infrablock/api/ops/support.py` (y `__init__.py`), `api/ops/section.py` (borrar la sección), `api/ops/stress.py`.
- `ogr_infrablock/gui/section_view.py`, `gui/support_drawing.py`, `gui/support_commands.py`, `gui/support_dialogs.py`,
  `gui/support_window.py`, `gui/bolt_info.py`, `gui/actions.py`, `gui/inventory.py`, `gui/main_window.py`,
  `gui/app.py` (preferencias), `gui/wedge_fields.py`, `gui/stress_dialog.py` (casilla).
- `ogr_infrablock/i18n/es_support.py` — textos nuevos; `i18n/__init__.py` lo junta.
- `tests/_reference.py` — los números del §7 y del Tutorial 03.

## Modelo de datos

`model.support` (unidades internas: kN, kN/m, kPa, m, kN/m³, grados):

```
{"bolt_properties": [{"key": "bolt1", "name": "Bolt Property 1", "colour": "#1f4fd8",
                      "type": "mechanically_anchored",
                      "parameters": {"simple_bolt_force": [100, 0, 0, 0, null, 0], ..., "user_defined": [...]},
                      "table": [], "use_efficiency": true, "efficiency": "cosine", "use_shear": false}],
 "shotcrete_properties": [{"key": "shotcrete1", "name": "Shotcrete Property 1", "colour": "#c9a227",
                           "thickness": 0.1, "strength": 1000, "unit_weight": 26}],
 "patterns": [{"property": "bolt1", "length": 2, "orientation": {"kind": "normal", "trend": 0, "plunge": 0,
               "angle": 0, "point": [0, 0]}, "out_of_plane_angle": 0, "in_plane_spacing": 1.5,
               "out_of_plane_spacing": 2.5, "offset": 0, "start": [x, y], "end": [x, y]}],
 "spot_bolts": [{"property": "bolt1", "length": 2, "orientation": {...}, "out_of_plane_angle": 0,
                 "offset": 0, "point": [x, y]}],
 "shotcrete_layers": [{"property": "shotcrete1", "start": [x, y], "end": [x, y]}],
 "pressures": [{"magnitude": 100, "active": false, "whole": false, "start": [x, y], "end": [x, y]}],
 "end_patterns": [{"property": "bolt1", "length": 1, "orientation": {...}, "horizontal_spacing": 1,
                   "vertical_spacing": 1, "ends": "both", "point": [x, y]}],
 "end_spot_bolts": [{"end": "near", "property": "bolt1", "length": 2, "orientation": {...}, "point": [x, y]}],
 "end_shotcrete": ["shotcrete1", ...],
 "end_pressure": {"applied": false, "magnitude": 100, "active": false}}
```

`null` en el quinto parámetro: longitud adherente = todo el bulón (el núcleo la toma infinita; el modelo no guarda
infinitos, spec 001, RF-7). `model.stress` gana `"pressures_as_boundary": true`. Un fichero de la versión 8 toma el
sostenimiento por defecto (las dos propiedades, nada puesto) y la casilla marcada.

En el resultado «wedges», cada cuña gana `"fs_unsupported"` (None si ningún sostenimiento actúa sobre ella) y
`"supported"`; el resultado gana `"bolts"`: por bulón que actúa, `{"wedge", "source", "item", "position", "row",
"property", "head", "end", "length", "inside", "anchored", "failure", "efficiency", "force"}` (puntos locales). Un
resultado de la versión 8 no los tiene: la ventana los lee como sin sostenimiento.

## Validación numérica

- Manual de teoría, §7: túnel 3 × 3 m, juntas 45/000, 45/060, 45/300, φ 35°, bulón suelto vertical de 100 kN (10 t
  con γ 27 kN/m³, la misma razón) en el centro de la cuña de techo: FS 0,933 a 0,001 (y la eficiencia 0,7071).
- Tutorial 03 (Tutorial 01 + malla normal de 5 m de (277,5, 306) a (264,5, 303)): los doce FS de la spec a 0,001;
  su bulón de ejemplo (Lw 0,08 m a 0,005, eficiencia 0,8754 a 1e-4, 87,5 kN a 0,05).
- Presión: la necesaria del Tutorial 01 (31,820 y 25,947 kPa, `_reference.py`) en todo el perímetro, pasiva, deja el
  FS en el de diseño (1e-9); activa, el techo sigue cayendo por debajo de W / (Σ a n)_z y es estable por encima.
- Lamé (Jaeger, Cook y Zimmerman 2007): agujero circular de 200 lados sin campo y presión p: σr = p y σθ = −p a
  1,02 radios a 2 %.
- Geometría: tramo recto L con s → floor(L/s) + 1 bulones; círculo con malla radial desde el centro: normales a
  1e-12; trend/plunge locales en un túnel horizontal = globales menos el trend del eje.
- Regla 7: cada dato de malla, de propiedad (tipo, parámetros, eficiencia, corte), de gunita, de presión (activa o
  pasiva), la casilla de RF-29 y la norma mueven algún FS o tensión.

## Estrategia de tests

- Núcleo (sin Qt): `test_support_model.py` (valores, rutas de error, propiedades desconocidas, huella, formato 9),
  `test_support_layout.py` (contorno, mallas, direcciones, filas, retículas, intervalos, solapes, recorte),
  `test_wedges_support.py` (§7, Tutorial 03, bulón de ejemplo, presión necesaria, presión activa, dos cuñas,
  truncamiento, terreno, plano del terreno en pozo, frentes, agua, tensiones, norma, regla 7),
  `test_stress_bem.py` (Lamé), `test_project_file.py` (versión 9).
- API: `test_api_support.py` (leer, propiedades, añadir, editar, borrar, deshacer, solape, propiedad en uso, borrar
  la sección, bulones).
- Ventana (offscreen): `test_support_window.py` (modos y sus motivos, diálogos con unidades, órdenes de picar con su
  provisional y «r», editar y borrar con clics, visibilidad, «Bolt Information» y su filtro, FS sin sostenimiento,
  español y tema oscuro, menú y buscador).
- Tiempos: `test_support_timing.py` (`TIMED`).

## Riesgos

- Un bulón cuya cabeza cae justo en una arista entre dos caras libres (un vértice de la sección): OGR-CoreBlock lo
  arranca 10⁻⁶·L detrás y entra por una de las dos; el Tutorial 03, que empieza en un vértice, lo comprueba.
- Muchas filas con un desfase y una separación pequeños: las filas se limitan a la extensión z de las cuñas.
- Calcular dos veces el equilibrio con tensiones: el muestreo se repite; se mide en el test de tiempos de la 008.
- El editor común de bulones guarda «activo» por defecto: la ventana lo oculta y guarda pasivo (decisión 17).
