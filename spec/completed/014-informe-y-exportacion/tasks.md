# Tareas 014 — Informe y exportación

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca `[x]` al terminarla con la suite en
verde. Una tarea cada vez (la propietaria pidió el 2026-12-11 seguir hasta completar la spec).

- [x] **T1** Campos de cuña al núcleo (`core/wedges/fields.py`) y formato de valores a la API (`api/report/fields.py`,
  `api/units.py`: `number`, `symbol`); `gui/wedge_fields.py` los usa — RF-4, RF-10
  - Hecho cuando: `test_wedge_info.py`, `test_wedges_panel.py` siguen en verde y `test_report_content.py` (formato) en
    verde.
- [x] **T2** Partes `summary` y `report`, formato 14, migración 13 → 14, `tests/data/format_v14.ogrib` — RF-4, RF-7, RF-15
  - Hecho cuando: `test_report_model.py` y `test_project_file.py` en verde.
- [x] **T3** API: resumen en `settings_get`/`settings_set`; `report_get`, `report_set` — RF-4, RF-15
  - Hecho cuando: `test_api_report.py` (ajustes) en verde.
- [x] **T4** El documento: bloques, HTML autocontenido (claro y oscuro) y texto — RF-1, RF-9
  - Hecho cuando: `test_report_document.py` en verde.
- [x] **T5** Contenido: resumen del proyecto, datos generales, sismo, sección y superficies — RF-2, RF-3, RF-8
  - Hecho cuando: `test_report_content.py` (esos apartados) en verde.
- [x] **T6** Contenido: juntas, propiedades, agua, tensiones, escalado y filtros — RF-2, RF-3
  - Hecho cuando: `test_report_content.py` (esos apartados) en verde.
- [x] **T7** Contenido: propiedades de bulón y de gunita, resumen del sostenimiento — RF-2, RF-3
  - Hecho cuando: `test_report_content.py` (sostenimiento) en verde.
- [x] **T8** Información de cuñas: tabla, críticas, sin cuñas, campos vacíos, sin resultado; igualdad — RF-2, RF-4, RNF
  - Hecho cuando: `test_report_content.py` (cuñas, igualdad del Tutorial 01) en verde.
- [x] **T9** Lo favorable: sin tensiones, sin sostenimiento, sin cohesión, sin escalado — RF-5
  - Hecho cuando: `test_report_content.py` (lo favorable) en verde.
- [x] **T10** Probabilístico — RF-6
  - Hecho cuando: `test_report_content.py` (probabilístico) en verde.
- [x] **T11** `report_generate`: filtro de apartados, «Not used», HTML y texto a una ruta; regla 9; tiempo — RF-1 a RF-4,
  RF-8, RF-9, RNF
  - Hecho cuando: `test_api_report.py` y `test_report_timing.py` en verde.
- [x] **T12** Escritor .xlsx y lector del test — RF-10, RF-11, RF-16
  - Hecho cuando: `test_xlsx.py` en verde.
- [x] **T13** `wedges_export` (CSV y .xlsx) con la igualdad; fichero bloqueado — RF-10, RNF
  - Hecho cuando: `test_exports.py` (tabla) en verde.
- [x] **T14** `workbook_export` — RF-11
  - Hecho cuando: `test_exports.py` (libro) en verde.
- [x] **T15** .xlsx en `probabilistic_export` y `orientation_export` — RF-16
  - Hecho cuando: `test_api_probabilistic.py` y `test_api_orientation.py` (.xlsx) en verde.
- [x] **T16** Visibilidad al núcleo y escritor DXF 3D; `dxf3d_export` (locales, globales, capas, visibilidad, recortada y
  escalada) — RF-12, RF-13, RNF
  - Hecho cuando: `test_exports.py` (DXF) y `test_views_window.py` en verde.
- [x] **T17** `exchange_export` — RF-14
  - Hecho cuando: `test_exports.py` (JSON) en verde.
- [x] **T18** La vista del informe en el selector (Ctrl+I), «Wedge Information...» sin atajo; acciones e inventario — RF-1
  - Hecho cuando: `test_report_window.py` (vista), `test_actions.py`, `test_inventory.py`, `test_window.py` en verde.
- [x] **T19** El panel de la vista y los diálogos de apartados, campos e imágenes — RF-4, RF-7
  - Hecho cuando: `test_report_window.py` (panel y diálogos) en verde.
- [x] **T20** Guardar (HTML, PDF, texto), imprimir, copiar, abrir en el navegador; imágenes — RF-7, RF-9
  - Hecho cuando: `test_report_window.py` (salidas) en verde.
- [x] **T21** Exportaciones desde la ventana: tabla, libro, DXF 3D con su diálogo, intercambio; .xlsx en los diálogos de
  la 012 y la 013 — RF-10 a RF-14, RF-16
  - Hecho cuando: `test_report_window.py` (exportaciones) en verde.
- [x] **T22** Página «Project Summary» de «Project Settings» — RF-15
  - Hecho cuando: `test_project_settings.py` y `test_report_window.py` (resumen) en verde.
- [x] **T23** Textos en español y roadmap — todos
  - Hecho cuando: `test_i18n.py` en verde y `spec/constitution/roadmap.md` actualizado.
- [x] **T24** Validación final — todos los RF
  - Hecho cuando: cada RF tiene su test en verde, la lista UX de la spec está marcada (capturas offscreen en los dos
    idiomas y temas) y la suite entera pasa.

### Corrección del 2026-12-12 (revisión de un PDF por la propietaria)

- [x] **T25** El PDF y la vista previa de impresión con páginas propias: el ancho del texto de la página, un documento
  más ancho reducido, el título de cada vista con ella, el número de página; la vista y su título en un bloque en el
  HTML — RF-9 (decisión 39)
  - Hecho cuando: `test_report_print.py` (sobre los píxeles de las páginas) y `test_report_document.py` en verde.
- [x] **T26** Los métodos de eficiencia con los nombres del editor de OGR-CoreBlock — RF-8 (decisión 39)
  - Hecho cuando: `test_report_content.py::test_decision39_the_methods_of_efficiency…` en verde.
- [x] **T27** Las tres claves de la decisión 37, como eligió la propietaria; el test de choques con todos los
  diccionarios — RF-8 (decisión 37)
  - Hecho cuando: `test_i18n.py` en verde.
- [x] **T28** La fila de cabecera de cada tabla como su cabecera, entera y repetida en cada página; el título de una
  tabla con ella — RF-9 (decisión 39)
  - Hecho cuando: `test_report_print.py::test_decision39_the_header_row_of_a_table…` y
    `test_report_document.py::test_decision39_the_header_row_of_a_table_is_its_head` en verde.
- [x] **T29** El título de una sección pasa a la página siguiente con lo que encabeza — RF-9 (decisión 39)
  - Hecho cuando: `test_report_print.py::test_decision39_the_title_of_a_section…` y
    `test_report_document.py::test_decision39_the_title_of_a_section…` en verde.

### Cambio del 2026-12-19 (R01-17 de la Revisión 01)

- [x] **T30** La fila «Barton-Bandis Angle» en la tabla de cuñas del informe — RF-4 (decisión 40)
  - Hecho cuando: `test_report_content.py::test_decision40_the_table_of_the_wedges_says_…` en verde (en rojo antes),
    en inglés y en español, y `test_rf8_every_word_of_the_report_has_its_spanish` en verde.

## Validación (2026-12-11)

Dependencias duras comprobadas: I-005 e I-011 en `spec/completed/` y «Hecho» en el roadmap; nada de OGR-CoreBlock más
allá de la `v0.1.4` fijada (spec, «Dependencias»).

Suite entera: **Passed: 1006  Failed: 0** (en paralelo, 1 min 59 s, con los 19 tests de tiempos). En dos corridas
anteriores falló un test de tiempos ajeno a esta spec (el probabilístico de 1000 muestras, 11 s solo frente a 40 s de
límite; el escalado de la 010, que falla igual con el código de antes: spec, decisión 38).

| RF | Tests | Resultado |
|---|---|---|
| RF-1 | `test_report_window.py::test_rf1_the_info_viewer…` (Ctrl+I, selector, menús), `…::test_rf1_the_view_follows…` (se rehace con el proyecto y el idioma), `test_api_report.py::test_rf1_rf9…`, `…::test_rf1_a_result_out_of_date…`, `test_window.py` (Ctrl+I) | ✓ |
| RF-2 | `test_report_content.py::test_rf2_rf15_the_summary…`, `…::test_rf2_rf8_the_general_data…`, `…::test_rf2_the_section…`, `…::test_rf2_the_joints…`, `…::test_rf2_rf3_the_water…`, `…::test_rf2_the_field_stress…`, `…::test_rf2_rf3_the_limits…`, `…::test_rf2_rf3_the_properties_used…` | ✓ |
| RF-3 | los mismos (cada apartado sin uso fuera y nombrado en «Not used»), `test_api_report.py::test_rf4_rf7…` (`unused`) | ✓ |
| RF-4 | `test_report_content.py::test_rf4_rnf_every_cell…`, `…::test_rf4_the_default_fields…`, `…::test_rf4_rf8_the_headings_chosen…`, `test_report_model.py`, `test_api_report.py::test_rf4_rf7…`, `test_report_window.py::test_rf4_rf7…` | ✓ |
| RF-5 | `test_report_content.py::test_rf5_without_cohesion…` (igual a un cálculo con c = 0), `…::test_rf5_without_field_stress_without_support_and_without_scaling` | ✓ |
| RF-6 | `test_report_content.py::test_rf6_the_sampling…` | ✓ |
| RF-7 | `test_report_window.py::test_rf7_rf9_saved_as_html_pdf_and_text…` (dos imágenes dentro del HTML, la ventana vuelve a su vista), `…::test_rf4_rf7…` (el diálogo con el motivo de la vista que no se puede mostrar), `test_api_report.py::test_rf1_a_result…` (la API dice que las añade la ventana) | ✓ |
| RF-8 | `test_report_content.py::test_rf4_rf8…` (cada palabra por el traductor), `…::test_rf8_every_word_of_the_report_has_its_spanish`, `test_report_window.py::test_rf1_the_view_follows…` (en español), `test_i18n.py` | ✓ |
| RF-9 | `test_report_document.py` (HTML autocontenido, claro y oscuro, texto), `test_api_report.py::test_rf1_rf9…`, `test_report_window.py::test_rf7_rf9…` (HTML, PDF, texto), `…::test_rf9_print_copy_and_browser…` | ✓ |
| RF-10 | `test_exports.py::test_rf10_rnf_the_csv…`, `…::test_rf10_the_spreadsheet…`, `…::test_rf10_a_wrong_suffix…` (fichero de solo lectura: nada se pierde), `test_report_window.py::test_rf10_to_rf14…` | ✓ |
| RF-11 | `test_exports.py::test_rf11_the_workbook…`, `test_xlsx.py`, `test_report_window.py::test_rf10_to_rf14…` | ✓ |
| RF-12 | `test_exports.py::test_rf12_rnf_each_wedge…`, `…::test_rf12_what_the_views_show…`, `…::test_rf12_truncated_and_scaled…`, `…::test_rf12_a_wrong_choice…`, `test_report_window.py::test_rf10_to_rf14…` | ✓ |
| RF-13 | `test_exports.py::test_rf13_local_coordinates…` | ✓ |
| RF-14 | `test_exports.py::test_rf14_the_json_of_exchange…` (el proyecto rehecho desde el fichero da las mismas cuñas) | ✓ |
| RF-15 | `test_report_model.py`, `test_api_report.py::test_rf15…`, `test_report_window.py::test_rf15…`, `test_project_settings.py` | ✓ |
| RF-16 | `test_api_probabilistic.py::test_spec014_rf16…`, `test_api_orientation.py::test_spec014_rf16…`, `test_report_window.py::test_rf16…` | ✓ |

RNF:
- Igualdad (decisión 32): cada celda del informe y del CSV del Tutorial 01, con todos los campos, igual al texto de la
  lista de cuñas de la 005 sin la unidad; la hoja, los mismos números; los FS 1.059, 0.210, 0.000, 0.752 y 0.635 y el
  peso 1056.99 kN de la cuña de techo, los de la captura 075 de la referencia.
- DXF (decisión 33): volumen de cada cuña de perímetro igual al del cálculo por lotes de la referencia a 1e-9; las de
  frente a 1e-4 de la referencia y a 1e-9 del resultado; cada vértice a < 1e-9 m de la escena; globales × marco =
  locales a 1e-9 m; recortada (006) y escalada (010) con el volumen de su resultado.
- Rendimiento: informe completo del Tutorial 01 (todos los campos, con los dos recálculos de RF-5) en ~0,13 s
  (`test_report_timing.py`, < 2 s); con dos imágenes en la ventana, ~2,6 s el test entero (< 5 s).
- Regla 9: los ficheros escritos (HTML, texto, CSV, .xlsx, DXF, JSON, PDF) pasan el control de OGR-CoreBlock, que
  encuentra su nombre inventado sembrado (`tests/_rule9_files.py`).

UX (capturas offscreen, inglés claro y español oscuro: la vista del informe al principio y al final con el panel, los
diálogos de apartados, datos de cuñas, imágenes y DXF 3D, la página «Project Summary», el PDF): todo cabe y se lee; las
acciones están en «File», «Edit», «View» y «Analysis» y en el buscador de órdenes; lo gris dice por qué (exportaciones
sin sección, OK sin apartados o sin datos, la vista de probabilidad sin probabilístico); cada número con su unidad en
su fila o su columna; el FS mínimo y la presión máxima en negrita con su cuña; el cuadrado de color de cada cuña con su
nombre y número; el PDF, claro. Corregido al mirarlas: las columnas de palabras salían a la derecha (ahora a la
izquierda, los números a la derecha); «Author», «Company» y «Ground Surface» quedaban en inglés (ahora un test pasa
cada palabra de informes que usan todos los apartados por el diccionario); la página del resumen estrechaba el árbol de
páginas de «Project Settings».

Hallado al implementar (regla 6): las cuñas de frente de la referencia (decisión 33); tres claves con dos traducciones
de specs anteriores (decisión 37, sin tocar); tests de tiempos que fallan también sin esta spec (decisión 38). El test
de la copia dejaba datos en el portapapeles y el proceso acababa con un fallo de acceso al salir: ahora lo vacía (regla
5).

Corrección del 2026-12-12 (T25–T29): `test_report_print.py` comprueba sobre los píxeles de las páginas dibujadas que
la página toma los 18 cm del texto, que un documento más ancho se reduce, que la vista no se separa de su título (con
el mismo documento, la impresión de Qt sí los separaba) y que cada página lleva su número; el PDF del caso de revisión (tutorial de
inicio con la malla de bulones, sismo 0.1, resumen y cuatro vistas) sale en 8 páginas, cada vista entera con su título. T28: con la
cabecera de la tabla como fila corriente, Qt la partía entre dos páginas o dejaba el título de la tabla al pie de una
página en algunas de las longitudes probadas; con `<thead>` y el título con la tabla, en ninguna. T29: Qt dejaba el
título de la sección solo al pie de una página, delante de una vista o de una tabla, en algunas longitudes; ahora en
ninguna, y en el PDF del caso «Imágenes de las vistas» abre la página de su primera vista.

Cambio del 2026-12-19 (T30; spec, decisión 40): `test_report_content.py::test_decision40_…` en rojo antes (la tabla acababa en «Failure Mode») y en verde después: en el Tutorial 01 con juntas rugosas de Barton-Bandis, «Limited to 70° on J1, J3» en [3], «Limited to 70° on J2, J3» en [10], «—» en [1]; en español, «Ángulo de Barton-Bandis» y «Limitado a 70° en J1, J3»; sin el tope (Tutorial 01), sin fila. Suite entera (en paralelo, sin `--dev-core`, con la `v0.1.14` fijada y 83 procesos de Python de otras sesiones): **Passed: 1128  Failed: 3**, los tres de tiempos y ajenos al cambio, que fallan igual en un árbol aparte con `9ce0afa` sin él (`test_scaling_timing.py`: el Tutorial 01 escalado por una traza, 2206–2271 ms con límite de 1000, y la cuña homotética, 10,0–13,9 ms con límite de 10; `test_views_timing.py`: 0,44–0,56 s con límite de 0,4). Conviene repetirlos con la máquina libre.

- [x] **T31** La fila «Position» en la tabla de cuñas del informe — RF-4 (decisión 41)

Cambio del 2026-12-21 (T31; spec, decisión 41): `test_wedge_position.py::test_decision41_the_table_of_the_report_has_a_row_for_the_position` — en el tutorial de truncamiento, «Not unique: along 4.77 m; its FS depends on it (spot bolt)» en [9], «… 2.34 m …» en [10] y «—» en [8]; sin cuñas de posición no única, sin fila. `test_report_content.py::test_decision40_…` pasa a esperar «Position» detrás de «Barton-Bandis Angle» (las cuñas de frente del tutorial de inicio deslizan entre sus hastiales): misma intención.

- [x] **T32** La fila «Open Joint Area» en la tabla de cuñas del informe — RF-4 (decisión 42)

Cambio del 2026-12-23 (T32; spec, decisión 42): `test_open_joint_area.py::test_decision42_the_table_of_the_report_has_a_row_with_the_open_area_and_its_warning` — en un túnel circular, «79 %: FS may be too high; design with 0.000» en [8], y en español; en el tutorial de tensiones, solo los porcentajes; sin tensiones, sin fila. La suite, en la validación de la 008.

- [x] **T33** La nota de la norma de diseño en el informe y en «Summary» — RF-4, RF-11 (decisión 43)

Cambio (2) del 2026-12-23 (T33; spec, decisión 43): `test_design_values_r01_24.py::test_rf1_the_report_and_the_summary_of_the_workbook_say_it` — con el Eurocódigo 7 (DA1-1), la nota con «×1.35» en las notas del informe y en la hoja «Summary»; sin norma, en ninguno. La suite, en la validación de la 005.
