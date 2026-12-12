# Plan 014 — Informe y exportación

Sin código. Cada apartado dice qué RF cubre. Spec aprobada el 2026-12-11 tras la reevaluación (la propietaria pidió
seguir hasta completarla); dependencias duras comprobadas ese día (spec, «Dependencias»: I-005 e I-011 hechas; nada de
OGR-CoreBlock más allá de la `v0.1.4` fijada).

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **Los campos de cuña bajan al núcleo** (`core/wedges/fields.py`): `Field`, `FIELDS`, `DEFAULT_FIELDS` (clave, texto inglés, magnitud, por junta), sin formato. La parte `report` valida con ellos; la API y la ventana escriben con ellos. `gui/wedge_fields.py` los importa y conserva sus nombres. | Dejarlos en la ventana: la API (que no importa la ventana) no podría escribir la tabla del informe ni validar los campos guardados. | RF-4, RF-10 |
| **El formato de un valor pasa a la API** (`api/report/fields.py`): `value_text`, `fs_text`, `wedge_title`, `scaled_by_text`… con el traductor como argumento (inglés por defecto, como `api/ops/wedges.py`); la ventana los llama con `tr`. `api/units.py` gana `number` (el número escrito como lo escribe OGR-CoreBlock, sin su unidad) y `symbol`. | Repetir el formato en el informe: dos códigos para el mismo número se separarían (la decisión 3 pide el mismo texto). | RF-2, RF-10, RNF |
| **Partes `summary` y `report`** (`core/report/model.py`), formato 14, fuera de la huella: resumen (título, autor, empresa, fecha, comentarios) y ajustes del informe (apartados, campos, imágenes) con su lectura por ruta. | Guardar los ajustes del informe como preferencia: el revisor no tendría el mismo informe al abrir el fichero (RF-4). | RF-4, RF-7, RF-15 |
| **El documento del informe** (`api/report/document.py`): apartados con bloques (`Pairs`, `Grid`, `Text`, `Note`), escritos en HTML autocontenido (estilos en línea, imágenes `data:`; tema claro u oscuro) y en texto (tablas alineadas). | Escribir HTML directamente al recorrer el proyecto: el texto y el HTML se separarían, y la ventana no podría añadir imágenes. | RF-1, RF-2, RF-9 |
| **El contenido** (`api/report/content.py`): un constructor por apartado a partir de las operaciones `*_get` y del resultado, con el traductor `tr`; los usos (`used`) deciden qué apartados salen y la línea «Not used». Lo favorable (`api/report/favourable.py`): sin tensiones y sin sostenimiento del resultado; sin cohesión y sin escalado con `compute_wedges` sobre una copia del proyecto. | Leer el modelo directamente: las `*_get` ya dan cada parte en unidades internas y son lo que la 015 expone. | RF-2 a RF-6, RF-8 |
| **API** (`api/ops/report.py`, `api/ops/exports.py`): `report_get`, `report_set` (paso «Report settings»), `report_generate` (HTML o texto, a una ruta o devuelto), `wedges_export`, `workbook_export`, `dxf3d_export`, `exchange_export`; el resumen en `settings_get` y `settings_set`. Escritura atómica con `write_file` y un mensaje propio cuando el fichero está abierto. | Que la ventana genere el informe: la API es la frontera (001, RF-35) y la 015 la expone. | RF-1 a RF-16 |
| **Hoja de cálculo propia** (`core/report/xlsx.py`): un ZIP de SpreadsheetML (ECMA-376) mínimo: tipos de contenido, relaciones, libro, estilos (normal y negrita), una hoja por tabla con números y cadenas en línea, nombres de hoja saneados. | `openpyxl` (MIT): una dependencia para escribir tablas, contra la decisión del 2026-12-08 sobre el DXF. | RF-10, RF-11, RF-16 |
| **DXF 3D propio** (`core/views/dxf3d.py`): de la escena 3D de la 011, capas con su color ACI, `3DFACE` en abanico, `LINE` por bulón; locales (marco · global) o globales; R12 como el 2D. La visibilidad de cuñas y bulones se filtra antes, con las reglas de la 011 movidas al núcleo (`core/views/visibility.py`). | Un DXF de mallas (`POLYLINE` 64): menos programas lo leen bien, y las caras de la escena ya son convexas. | RF-12, RF-13 |
| **El JSON de intercambio** (`api/ops/exports.py`, `exchange_export`): «ogr-block-exchange» 1 (modelo de datos abajo). | Exportar el `.ogrib`: su forma cambia con cada spec y lleva resultados; otro programa necesita algo estable y pequeño. | RF-14 |
| **La vista del informe** (`gui/report_page.py`): una página del selector (Ctrl+I) con un `QTextBrowser`, rehecha en `refresh()` cuando cambian el proyecto, el resultado o el idioma (una clave como la escena de la 011). | Un `QWebEngineView`: pesa, arranca un proceso y no hace falta para tablas. | RF-1 |
| **Salidas desde la ventana** (`gui/report_window.py`, mixin): guardar (HTML, PDF con `QTextDocument` y `QPdfWriter`, texto), imprimir (`QPrintPreviewDialog`), copiar (`QMimeData` con HTML y texto), abrir en el navegador (fichero temporal, `QDesktopServices`); las imágenes de las vistas elegidas, dibujadas al guardar con la exportación de la 011. Lo modal y el navegador pasan por puntos que los tests sustituyen. | Imprimir el widget: saldría en los colores del tema y cortado por páginas. | RF-7, RF-9 |
| **Diálogos** (`gui/report_dialogs.py`): apartados (casillas en orden), campos (los de la 005, con «As in the Panel» y «Defaults»), imágenes (las vistas del selector), DXF 3D (locales o globales y lo que se ve), con sus motivos en gris. | Repetir el filtro de campos de la 005 sin el botón: el usuario no sabría cómo traer los del panel. | RF-4, RF-7, RF-12, RF-13 |
| **Página «Project Summary»** (`gui/project_settings.py`) con «Today». | Un diálogo aparte: la referencia lo tiene en sus ajustes del proyecto. | RF-15 |
| **Ctrl+I** pasa a «Info Viewer»; «Wedge Information...» sin atajo. | Otro atajo para el informe: la referencia usa Ctrl+I para él. | RF-1 |
| **Formato 14** (`core/project/fileformat.py`): migración 13 → 14 con las dos partes por defecto; `tests/data/format_v14.ogrib`. | — | RF-4, RF-15 |

## Capas y archivos

Respetando `core → api → {gui, mcp_server}` (el núcleo no importa Qt):

- `ogr_infrablock/core/wedges/fields.py` — nuevo (campos de cuña); `gui/wedge_fields.py` los importa.
- `ogr_infrablock/core/report/__init__.py`, `model.py`, `xlsx.py` — nuevos.
- `ogr_infrablock/core/views/dxf3d.py`, `visibility.py` — nuevos; `gui/view3d_pages.py` toma de `visibility.py` sus
  reglas de visibilidad.
- `ogr_infrablock/core/project/model.py`, `fileformat.py` — registro de las partes; versión 14.
- `ogr_infrablock/core/messages.py` — `report.*`, `export.*`.
- `ogr_infrablock/api/units.py` — `number`, `symbol`.
- `ogr_infrablock/api/report/__init__.py`, `fields.py`, `document.py`, `content.py`, `favourable.py` — nuevos.
- `ogr_infrablock/api/ops/report.py`, `exports.py` — nuevos; `settings.py` (resumen), `probabilistic.py` y
  `orientation.py` (.xlsx), `__init__.py`.
- `ogr_infrablock/gui/report_page.py`, `report_window.py`, `report_dialogs.py` — nuevos; `views_window.py`,
  `view_panel.py`, `project_settings.py`, `main_window.py`, `actions.py`, `inventory.py`, `wedge_fields.py`,
  `statistics_dialog.py`/`probabilistic_window.py` y `orientation_dialogs.py` (el filtro .xlsx de sus diálogos).
- `ogr_infrablock/i18n/es_report.py` — textos nuevos (y el registro de diccionarios).

## Modelo de datos

Formato 14 (decisión 30):

```json
"summary": {"title": "", "author": "", "company": "", "date": "", "comments": ""},
"report": {"headings": ["summary", "general", "seismic", "section", "joints", "properties", "water", "stress",
                        "scaling", "bolts", "shotcrete", "support", "wedges", "probabilistic", "images"],
           "fields": ["fs", "weight", "required_pressure", "mode"],
           "images": []}
```

`headings`: los apartados que salen, en cualquier orden (se escriben en el suyo); `fields`: claves de
`core/wedges/fields.py`; `images`: claves de vista del selector (`section`, `stereonet`, `wedges3d`, `multi`, `ends`,
`front_perspective`, `perimeter`, `end`, `axis_plot`, `probability`). Una clave desconocida se rechaza por su ruta.
Migración 13 → 14: las dos partes por defecto; un fichero de la versión 13 abre igual.

JSON de intercambio (decisión 22), unidades internas:

```json
{"format": "ogr-block-exchange", "version": 1, "program": "OGR InfraBlock 0.x", "ogr_coreblock": "0.1.4",
 "units": {"length": "m", "force": "kN", "stress": "kPa", "unit_weight": "kN/m3", "angle": "degree"},
 "excavation": {"mode": "tunnel", "trend": 45.0, "plunge": 0.0, "length": null,
                "section": [[x, y], ...]},
 "unit_weight": {"rock": 27.0, "water": 9.81},
 "joints": [{"number": 1, "dip": 60.0, "dip_direction": 30.0, "property": "rough"}, ...],
 "combination": [1, 2, 3],
 "properties": [{"key": "rough", "name": "...", "model": "mohr_coulomb",
                 "parameters": {"cohesion": 10.0, "friction_angle": 35.0, "tensile_strength": 0.0},
                 "waviness": 0.0}],
 "design": {"factor_of_safety": 1.0, "standard": "none", "factors": [15 números]}}
```

Libro del proyecto (decisión 18): hojas «Summary», «Joints», «Field Stress» (si se usa), «Support» (si hay), «Wedges»
y una por cuña válida.

## Validación numérica

- **Igualdad** (decisión 32): Tutorial 01 con todos los campos: cada celda del informe `==` `value_text` de esa cuña y
  ese campo; el CSV, el mismo texto sin la unidad; la hoja, los mismos números (leída con `zipfile` y `xml.etree`).
- **DXF** (decisión 33): lector de pares del test; por cuña, el volumen del sólido de sus `3DFACE` (divergencia) a
  1e-9 relativo de `QUICK_START_WEDGES` (cálculo por lotes de la referencia); cada vértice a < 1e-9 m de la escena;
  globales · marco = locales a 1e-9 m; una cuña recortada (006) y una escalada (010) con el volumen de su resultado.
- **Lo favorable**: con c = 0 el FS «sin cohesión» es el de un cálculo aparte con c = 0 (igual bit a bit); sin
  tensiones y sin sostenimiento, los del resultado.
- **Rendimiento**: informe del Tutorial 01 completo < 2 s (test con tiempo).

## Estrategia de tests

- Núcleo/API (sin Qt): `test_report_model.py` (partes, rutas de error, formato 14, migración, huella),
  `test_report_content.py` (cada apartado, usos, «Not used», orden, filtro de apartados, campos vacíos, sin cuñas, sin
  resultado, lo favorable, probabilístico, idioma con un traductor de prueba, regla 9), `test_report_document.py`
  (HTML autocontenido, texto, claro y oscuro), `test_xlsx.py` (escritor y lector del test), `test_exports.py` (tabla
  CSV y .xlsx con la igualdad, libro, DXF 3D, JSON, fichero bloqueado), `test_api_report.py` (operaciones, pasos,
  deshacer), y en `test_api_probabilistic.py`/`test_api_orientation.py` el .xlsx.
- Ventana (offscreen): `test_report_window.py` (vista con Ctrl+I, panel, diálogos, guardar HTML, PDF y texto, imprimir y
  navegador con sustitutos, copiar, imágenes, exportaciones, resumen en «Project Settings»).
- `test_actions.py`, `test_inventory.py`, `test_window.py` (Ctrl+I), `test_i18n.py`; capturas offscreen en la
  validación.
- Tiempos: `test_report_timing.py` (`TIMED`).

## Riesgos

- **HTML de Qt**: `QTextDocument` entiende un subconjunto de CSS; el HTML se escribe con atributos y estilos que Qt y
  los navegadores leen igual (tablas con `border`, `cellpadding`, colores en línea).
- **Imágenes 3D offscreen**: VTK dibuja offscreen en los tests de la 011; las imágenes se dibujan pasando por cada vista.
- **Tests que cuentan acciones, apartados de ajustes o el formato** (001, 005, 011): se ponen al día con el paso.
