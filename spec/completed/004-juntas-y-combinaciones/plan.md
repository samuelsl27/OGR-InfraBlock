# Plan 004 — Juntas y combinaciones

Sin código. Cada apartado dice qué RF cubre. Spec aprobada el 2026-12-08, reevaluada ese día (la
propietaria pidió seguir con plan, tareas e implementación hasta completarla).

**Paso 0, dependencias (regla 10).** C-002 y C-005 «Hecho» y etiqueta fijada `v0.1.1` (≥ `v0.1.0`);
I-001 en `spec/completed/` y «Hecho». C-014 y C-016a «Hecho» y su código está en la `v0.1.1`: se usan con
ella por decisión de la propietaria (2026-12-08). Blandas: I-003 (hecha: el eje y el diálogo), C-011 (en
la `v0.1.1`: la importación entra), C-007 y C-010 (las conectan las specs 007 y 012: las páginas de la
propiedad y la dispersión de Fisher). «Última reevaluación»: 2026-12-08, sin cambios de dependencias
después.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **Una parte registrada `joints`** (formato 4): `Joints` con las juntas (`Joint`: dip, dip direction normalizada, clave de su propiedad), la terna (tres números de junta, desde 1, en el orden de sus papeles) y las propiedades (`JointProperty` propia: clave, nombre, color `#rrggbb`, modelo por su clave de texto, los parámetros de **los tres** modelos y la ondulación). Valores inmutables (`dataclass(frozen=True)`), lectura con ruta (`joints.properties[1].parameters.barton_bandis[1]`). | Guardar el `JointProperty` del editor de OGR-CoreBlock: vive en `ogr_coreblock.ui` y el núcleo no puede importarlo (test de capas); el programa lo convierte en la ventana. Guardar solo los parámetros del modelo elegido: cambiar de modelo y volver perdería los datos, que el editor común conserva. | RF-1–RF-3, RF-7, RF-32 |
| **Rangos de los parámetros, los del núcleo** (`strength.MODELS`, `WAVINESS`: mínimo, máximo y si los incluye), comprobados al leer con su ruta y un mensaje por forma de rango. | Escribir los rangos aquí: se separarían de los del núcleo y del editor. | RF-4, RF-7 |
| **La huella solo de lo que actúa**: de las tres juntas de la terna, en su orden, su orientación, su modelo, los cuatro parámetros de ese modelo y su ondulación. | La huella de todo lo escrito: cambiar una junta sin usar o el nombre de una propiedad dejaría desfasadas las cuñas (la 003 ya lo evita con lo que no actúa). La 005 la ampliará si guarda la lista del analizador (decisión 13 de la spec). | RF-14, RF-32 |
| **El número de una junta es su fila**; la terna se guarda por números. En el diálogo, la tabla es una subclase de `JointOrientationTable` que dice qué filas borró (su orden «borrar» llama a `self.delete_rows`), y la pestaña desplaza la terna o la vuelve a 1-2-3 si se borró una suya, con una nota. | Un identificador oculto por junta: «J4» dejaría de ser la cuarta fila, que es lo que ve el usuario y lo que hace el programa de referencia. | RF-5 |
| **Color por número** en la ventana: `joint_colour(n)` = `block_colour(n − 1)` de `ogr_coreblock.ui.colours`; las juntas sin usar, en el gris `separator` del tema de OGR-GUI. La API no da colores (no puede importar `ogr_coreblock.ui`). | Color guardado y editable: la propietaria eligió el fijo (decisión 4). | RF-6, RF-11, RF-34 |
| **Ternas en `core/joints/combinations.py`**: `count(n)` = `math.comb(n, 3)`, `all_combinations(n)` en orden lexicográfico (`itertools.combinations`), `stepped(terna, n, ±1)` desde la terna ordenada y con vuelta, y `parallel_pairs`: los pares de la terna con `PARALLEL` de `intersection_line` (C-002). | Un umbral propio de 1°: la geometría del núcleo calcula ternas que ese umbral rechazaría (decisión 9). | RF-12, RF-13, RF-29 |
| **`wedge_joints(project)`** en `core/joints/calculation.py`: las tres juntas de la terna como las toma OGR-CoreBlock: números, dip y dip direction (3,), normales hacia arriba (3, 3) con `plane_normal`, modelo (3,), parámetros (3, 4), ondulación (3,); y `design_wedge_joints(project)`, lo mismo pasado por `design_joints` de la 003 (parámetros, ondulación y `strength_factor` de cálculo). Se prueba con `block` y con la resistencia del núcleo (regla 7). | Que la 005 lea la parte y monte las matrices: la terna y la propiedad no moverían ningún número en esta spec (regla 7) y la 012 y la 013 repetirían la traducción. | RF-14, RF-15, RF-30 |
| **Importación en `core/joints/importing.py`**: `read(path)` prueba `JointImport.from_file` (el núcleo reconoce el texto por su contenido) y, si no es un fichero de juntas, `from_csv`; `planes_of(imported, kinds, weighted, duplicates)` da los planos (familias: la media de `set_statistics`, con los pesos de Terzaghi si se pide; planos sueltos: los de cada polo, sin repetidos con `without_duplicates` si se pide; planos del usuario); `imported_joints(joints, planes, replace, duplicates)` da la parte nueva (primera propiedad; al sustituir, terna 1-2-3; al añadir, la de antes; sin repetidos de las que ya están si se pide). Los motivos del núcleo (claves de `JointImportError`, `Code` de cada fila, claves de lo no importado) son mensajes del catálogo. | Leer el formato aquí: es de C-011. Importar siempre las tres primeras familias: el programa de referencia deja elegir familias, planos sueltos o del usuario (su ayuda, «Import Joints»). | RF-27 |
| **API** (`api/ops/joints.py`): `joints_get`, `joints_set` (juntas, terna y propiedades, cualquiera de las tres; un paso «Joints»), `joints_combination` (`step` ±1 o `combination` dada; un paso «Joint combination»), `joints_import_read` (sin proyecto: familias con su media, número de polos, planos del usuario, filas omitidas, avisos y lo no importado) y `joints_import` (un paso «Import joints»). `input_data_set` (`api/ops/input_data.py`) pone el eje y los datos de la 003 y las juntas en un paso «Input data»; `excavation_set` y él comparten la lectura de los cambios de la excavación. | Que el diálogo llame a `excavation_set` y a `joints_set`: aceptar serían dos pasos (la 003 pide uno por diálogo aceptado). | RF-8, RF-13, RF-27, RF-31 |
| **Pestañas de «Datos de entrada»**: «Joint Orientations» (`gui/joints_tab.py`: la tabla, tres selectores con el número y el color, flechas anterior y siguiente, «Combinación k de N», la nota de juntas paralelas o de terna rehecha, la casilla de las juntas sin usar y la estereográfica de C-014 con el eje) y «Joint Properties» (el `JointPropertiesEditor` de C-016a con `used` al día con la tabla). La tabla recibe las propiedades del editor al cambiar. `values()` da lo que toma `input_data_set`; Aceptar en gris con el primer motivo de las tres pestañas. | Diálogos aparte para juntas y propiedades: el programa de referencia los junta en «Input Data» y la 003 ya dejó el sitio (su RF-25). | RF-1, RF-7–RF-13, RF-33 |
| **Conversión editor ↔ API** en `gui/joint_values.py`: diccionario de la API ↔ `JointProperty` y `JointRow` del editor (por clave de modelo). | — | RF-7 |
| **Menú «Juntas»** en la tabla de acciones: «Orientaciones de juntas...» y «Propiedades de junta...» abren «Datos de entrada» en su pestaña; «Importar juntas...» abre un diálogo no modal (`gui/import_joints.py`: fichero con «Examinar...», qué importar, ponderado, sustituir o añadir, repetidos, el resumen de lo leído; Aceptar importa con la API); «Combinación de juntas anterior/siguiente» con `gate` y su motivo con tres juntas. La mezcla `gui/joints_window.py` como `excavation_window.py`. | — | RF-13, RF-27, RF-33 |
| **Barra de estado**: el sitio `joints` de la 001 (`status_slot`) con texto enriquecido: un cuadrado del color y «J1: 45/180» por junta de la terna; la orientación con el dip sin decimales si es entero y la dip direction con tres cifras («45/060»). | — | RF-34 |
| **Estereográfica del diálogo**: `StereonetData` con un plano por junta (`j1`, `j2`…, nombre «J1», color de su número o gris, sin edición), las de fuera de la terna ausentes si la casilla está desmarcada, y una línea del eje (`axis_of`, trazo radial, color `ink`). Se rehace en cada `changed` de la tabla y en cada cambio de terna. | Editar arrastrando: es del panel de la 011 (B3). | RF-9–RF-11 |
| **Formato 4** con la conversión 3 → 4 (la parte por defecto) y `tests/data/format_v4.ogrib`; los tests que comparan con el ejemplo actual pasan al 4. | — (regla de la 001: cada parte sube la versión). | RF-32 |
| **Petición a OGR-CoreBlock** (prompt en `../../Promps/`): una decoración por fila en `JointOrientationTable` (color en la cabecera de fila) para RF-6. | Reescribir la tabla aquí: lo común se pide. | RF-6 |

## Capas y archivos

Respetando `core → api → {gui, mcp_server}`; `core` no importa Qt, `ogr_ui`, `ogr_coreblock.ui` ni
`ogr_coreblock.units` (sí `orientation`, `strength`, `geometry`, `io` y `statistics`, estos dos solo al
importar, porque cargan scipy).

- `ogr_infrablock/core/joints/` (nuevo):
  - `model.py`: `Joint`, `JointProperty`, `Joints`, valores por defecto, la parte `JOINTS` (lectura con
    ruta, escritura, huella). RF-1–RF-5, RF-7, RF-8, RF-32.
  - `combinations.py`: cuenta, lista, paso, paralelas. RF-12, RF-13, RF-29.
  - `calculation.py`: `wedge_joints`, `design_wedge_joints`. RF-14, RF-15, RF-30.
  - `importing.py`: leer, planos a importar, juntas resultantes. RF-27.
- `ogr_infrablock/core/project/model.py`: registra la parte. `fileformat.py`: versión 4.
- `ogr_infrablock/core/messages.py`: mensajes `joints.*`, `import.*`, `field.range_*`.
- `ogr_infrablock/api/ops/joints.py`, `api/ops/input_data.py` (nuevos), `excavation.py` (lectura común),
  `__init__.py`. RF-31.
- `ogr_infrablock/gui/joints_tab.py`, `joint_values.py`, `import_joints.py`, `joints_window.py` (nuevos);
  `input_data.py` (pestañas, valores, motivo), `excavation_window.py` (`input_data_set`), `actions.py`,
  `inventory.py`, `main_window.py` (mezcla y barra de estado), `questions.py` (fichero de juntas).
  RF-1, RF-5–RF-13, RF-27, RF-33, RF-34.
- `ogr_infrablock/i18n/es_joints.py` (nuevo).
- Specs 005, 011 y 012: se anota lo que reciben (decisiones 1, 3, 13 y 15; RF-6 y RF-11).

## Modelo de datos

Versión 4 del formato. Una parte nueva tras `excavation` (valores internos: grados, kPa):

```
"joints": {
  "joints": [{"dip": 45.0, "dip_direction": 180.0, "property": "p1"},
             {"dip": 45.0, "dip_direction": 60.0, "property": "p1"},
             {"dip": 45.0, "dip_direction": 300.0, "property": "p1"}],
  "combination": [1, 2, 3],
  "properties": [{"key": "p1", "name": "Joint Property 1", "colour": "#e69f00",
                  "model": "mohr_coulomb",
                  "parameters": {"mohr_coulomb": [100.0, 35.0, 0.0],
                                 "barton_bandis": [10.0, 30000.0, 30.0],
                                 "power_curve": [0.7, 1.0, 3.0, 0.0]},
                  "waviness": 0.0}]
}
```

`model` ∈ {mohr_coulomb, barton_bandis, power_curve}; los parámetros en el orden de
`MODELS[modelo].parameters` (c, φ, tracción; JRC, JCS, φr; a, b, c, d). Al menos tres juntas, al menos
una propiedad, claves y nombres de propiedad distintos, la terna de tres números distintos de 1 a n, cada
junta con una propiedad que existe. La conversión 3 → 4 añade la parte por defecto; los ficheros v1, v2 y
v3 siguen abriendo. El color de la propiedad por defecto es el primero de la paleta de Okabe e Ito (el que
da el editor común a su primera propiedad), escrito como literal en el núcleo y comprobado contra
`BLOCK_PALETTE` en un test.

## Validación numérica

| Qué | Referencia externa | Tolerancia |
|---|---|---|
| Número de ternas y su lista | C(n, 3) = n!/(3!(n−3)!) (ayuda del programa de referencia, «Multiple Joint Combinations»: 5 juntas, 10 ternas; Tutorial 15); C(10, 3) = 120; la lista lexicográfica de 5 | exacto |
| Geometría de la terna | Goodman y Shi (1985): las tres juntas por un punto, código 111, cortadas por z = −h, dan con `block` de OGR-CoreBlock un tetraedro de V = √3·r²·h, r = h/tan β (tres juntas de buzamiento β a 120°); otra terna, otro volumen; una junta sin usar, el mismo | 1e-12 relativa |
| Paralelas | `intersection_line` de OGR-CoreBlock (C-002, 1e-4°): 45/180 y 45/180 + 5e-5°, paralelas; + 1e-3°, no | exacto |
| Resistencia de la terna | Mohr-Coulomb τ = c + σn·tan φ; Barton y Choubey (1977) τ = σn·tan(JRC·log₁₀(JCS/σn) + φr), con `shear_strength` de OGR-CoreBlock sobre lo que da `wedge_joints` | 1e-12 relativa |
| Norma en la terna | DA1-C2 (EN 1997-1, anejo A; Frank et al. 2004): c/1,25 y tan φ/1,25 en lo que da `design_wedge_joints` | 1e-12 relativa |
| Media de una familia | Fisher (1953): la media vectorial de polos simétricos respecto a un eje es ese eje | 1e-9° |
| Ponderación de Terzaghi | Terzaghi (1965): peso 1/|cos θ| entre el polo y la línea de muestreo; la media ponderada de dos polos es su suma vectorial ponderada | 1e-9° |

## Estrategia de tests

- Núcleo (sin Qt): `test_joints_model.py` (valores por defecto, lectura con ruta de cada error, huella sin
  lo que no actúa, formato 4 y conversión), `test_joints_combinations.py`, `test_joints_calculation.py`
  (tetraedro de la terna, resistencia, norma), `test_joints_import.py` (texto de datos sintético con una línea de
  muestreo, CSV, familias, planos, usuario, repetidos, sustituir y añadir, motivos).
- API: `test_api_joints.py` (leer, fijar, pasos, rechazos sin cambio, propiedad en uso, terna siguiente
  y anterior, importar, `input_data_set` en un paso, recálculo con un análisis de prueba).
- Ventana (offscreen): `test_joints_tab.py` (tabla, terna, intercambio, flechas, borrar una junta de la
  terna, paralelas, juntas sin usar, estereográfica con el eje, propiedades con `used`, un paso al
  aceptar), `test_import_joints.py` (el diálogo con un fichero sintético), `test_joints_window.py` (menú,
  buscador, barra de estado, órdenes de terna con su motivo), `test_joints_timing.py` (`TIMED`, < 100 ms).
- Idioma y tema: el test de textos de la 001 cubre los nuevos (claves de `STEPS`, de las pestañas y de los
  mensajes); capturas offscreen de las dos pestañas, la importación y la barra de estado en inglés y
  español y en los dos temas a 1366×768 en la validación.

## Riesgos

- El editor de propiedades y la tabla traen su español al importarse; si una clave coincide con una de este
  programa con otra traducción, el test de textos lo dirá.
- `JointPropertiesEditor` importa matplotlib y `ogr_coreblock.statistics` (≈ 2 s la primera vez, aviso
  de OGR SupraBlock del 2026-12-08): se importa al abrir «Datos de entrada», no con la ventana, para no
  alargar el arranque de la 001.
- La subclase de la tabla depende de que su orden «borrar» llame a `self.delete_rows` (así en la
  `v0.1.1`); un test lo vigila.
- Un fichero de importación grande (miles de polos) se lee al elegirlo; si tarda, se verá en la
  demostración y se pasará a segundo plano.
