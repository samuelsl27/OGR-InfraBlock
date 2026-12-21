# Tareas 013 — Orientación del túnel

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca `[x]` al terminarla con la suite en
verde. Una tarea cada vez (la propietaria pidió el 2026-12-11 seguir hasta completar la spec).

- [x] **T1** El anfitrión: `Analysis.on_demand`, `boxed_analyses()`; sin casilla, fuera de `out_of_date`, calculado
  solo cuando se nombra, estado sin «desactivado» — RF-19
  - Hecho cuando: `test_compute.py` (análisis a demanda de prueba) y la suite en verde.
- [x] **T2** La parte `orientation` (rangos, modo, selección, ternas, juntar, datos de usuario, trazado: lectura,
  escritura, rutas de error) — RF-3, RF-4, RF-17, RF-18
  - Hecho cuando: `test_orientation_model.py` (parte) en verde.
- [x] **T3** Formato 13: registro, migración 12 → 13, `tests/data/format_v13.ogrib` — RF-19
  - Hecho cuando: `test_project_file.py` y `test_orientation_model.py` (migración) en verde.
- [x] **T4** El motor en un proceso: rejilla (pozo, 360 = 0, plunge 90), ternas, extracción por cuña, punto que falla;
  análisis «orientation» registrado con su huella — RF-3 a RF-5, RF-19
  - Hecho cuando: `test_orientation_engine.py` (rejilla, bit a bit, huella) en verde.
- [x] **T5** Varios procesos, progreso, Cancelar; la estimación — RF-19, RF-21
  - Hecho cuando: `test_orientation_engine.py` (procesos = un proceso, cancelar, estimación) en verde.
- [x] **T6** El evaluador seguro de expresiones — RF-17
  - Hecho cuando: `test_orientation_data.py` (evaluador) en verde.
- [x] **T7** Los datos: recuentos, mínimos, máximos, selección, sin cuña, presión NaN, datos de usuario; juntar ternas;
  lista crítica; simetría — RF-1, RF-2, RF-4, RF-6, RF-7, RF-15
  - Hecho cuando: `test_orientation_data.py` en verde.
- [x] **T8** API: `orientation_get`, `orientation_set`, `orientation_compute`, `user_data_check` — RF-3, RF-4, RF-17 a
  RF-19, RF-21
  - Hecho cuando: `test_api_orientation.py` (configuración, cálculo) en verde.
- [x] **T9** API: `orientation_plot`, `orientation_critical`, `orientation_use`, `orientation_export` — RF-6 a RF-9,
  RF-11 a RF-16, RF-20
  - Hecho cuando: `test_api_orientation.py` (resultados) en verde.
- [x] **T10** Validación con el Tutorial 15 y tiempos — RNF
  - Hecho cuando: `test_orientation_timing.py` en verde.
- [x] **T11** Acciones, menús e inventario; la página del selector (Ctrl+9) con su motivo — RF-10, RF-14
  - Hecho cuando: `test_orientation_window.py` (acciones), `test_actions.py`, `test_inventory.py` en verde.
- [x] **T12** La vista: contornos con su franja, barras 3D con banderola, curva con burbuja; desfasado y sin resultado
  — RF-11 a RF-13, RF-16, RF-18
  - Hecho cuando: `test_orientation_window.py` (vista) en verde.
- [x] **T13** El panel de la vista: dato, contornos o barras, burbuja, «Compute», estado, motivos — RF-10 a RF-12, RF-16
  - Hecho cuando: `test_orientation_window.py` (panel) en verde.
- [x] **T14** Ratón: lo que dice, doble clic, menú contextual y órdenes de «View», arrastre de la cruz y el punto —
  RF-13 a RF-15
  - Hecho cuando: `test_orientation_window.py` (ratón) en verde.
- [x] **T15** «Tunnel Axis Plot Settings...»: formulario común, estimación, trazado — RF-3, RF-4, RF-10, RF-18, RF-21
  - Hecho cuando: `test_orientation_window.py` (configuración) en verde.
- [x] **T16** El analizador: calcular, lista con empates y siguientes, ordenar, usar, copiar, exportar, desfasado, nota —
  RF-6 a RF-9, RF-20
  - Hecho cuando: `test_orientation_window.py` (analizador) en verde.
- [x] **T17** «User Data...»: lista, definición con pestañas y validación en línea — RF-17
  - Hecho cuando: `test_orientation_window.py` (datos de usuario) en verde.
- [x] **T18** Textos en español y roadmap — todos
  - Hecho cuando: `test_i18n.py` en verde y `spec/constitution/roadmap.md` actualizado.
- [x] **T19** Validación final — todos los RF
  - Hecho cuando: cada RF tiene su test en verde, la lista UX de la spec está marcada (capturas offscreen en los dos
    idiomas y temas) y la suite entera pasa.

- [x] **T20** `watch_parent` lo primero en `_start_worker` — decisión 37
  - Hecho cuando: `test_parent_watch.py` en verde (en rojo sin el cambio) y la suite entera pasa.

- [x] **T21** El barrido con el grupo común de `core/processes.py` (spec 012, decisión 45) — decisión 38
  - Hecho cuando: `test_orientation_engine.py` sin cambios en verde y
    `test_processes.py::test_rf3_a_process_of_the_sweep_that_dies_does_not_change_the_result` en verde (un proceso que
    muere a mitad del barrido no cambia ni un valor). Validado con la spec 012 (su T31): suite 1099 / 1, el fallo
    es un test de tiempos del escalado, igual sin el cambio.

- [x] **T22** Las 14 filas de la captura de la presión mínima del tutorial de orientaciones, con las cuñas
  despreciables fuera (spec 005, decisión 19) — decisión 39
  - Hecho cuando: `test_orientation_timing.py::test_the_tutorial_of_the_reference_with_every_combination_against_its_captures`
    afirma las 14 filas en su orden y que las seis de la cuña diminuta no piden presión.

## Validación (2026-12-11)

Dependencias duras comprobadas: I-005 e I-011 en `spec/completed/` y «Hecho» en el roadmap; nada de OGR-CoreBlock más
allá de la `v0.1.4` fijada (spec, «Dependencias»).

Suite entera: **Passed: 950  Failed: 0** (en paralelo, 2 min 18 s, con los 18 tests de tiempos). En la corrida anterior
falló una vez `test_scaling_timing.py::test_the_quick_start_tutorial_scaled_by_a_trace_takes_less_than_600_ms` (spec
010: 700 ms con la máquina cargada por otras sesiones; pasa las tres veces que se corre aparte, y la validación de la
012 ya lo vio fallar igual sin sus cambios), y en otra el proceso de `test_joints_window.py` acabó con 0xC0000005 a mitad
(spec 004); el fichero pasa entero aparte y en las corridas siguientes.

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1 | `test_orientation_data.py::test_rf1_rf2_the_data_counted_by_hand`, `test_api_orientation.py::test_rf1_rf3_rf21…` | ✓ |
| RF-2 | `test_orientation_data.py::test_rf1_rf2…` (todas, perímetro, frente, por número; filtros por `valid`) | ✓ |
| RF-3 | `test_orientation_engine.py::test_rf3_the_grid_of_each_kind_of_sweep`, `test_orientation_model.py::test_rf3_…` (tres), `test_api_orientation.py::test_rf3_rf4…`, `test_orientation_window.py::test_rf3_rf18_rf21…`, `…::test_rf3_in_a_shaft…` | ✓ |
| RF-4 | `test_orientation_engine.py::test_rf4_…` (dos), `test_orientation_data.py::test_rf4_the_worst_the_best_or_the_mean…`, `test_api_orientation.py::test_rf4_rf6_rf20…`, `test_orientation_window.py::test_rf4_rf20…` | ✓ |
| RF-5 | `test_orientation_engine.py::test_rf5_each_point_is_the_deterministic_calculation_bit_for_bit`, `…::test_rf19_several_processes…` | ✓ |
| RF-6 | `test_orientation_data.py::test_rf6_rf7…`, `test_api_orientation.py::test_rf4_rf6_rf20…`, `test_orientation_window.py::test_rf6_rf7_rf8…` | ✓ |
| RF-7 | `test_orientation_data.py::test_rf6_rf7…`, `test_api_orientation.py::test_rf7_the_list_and_the_grid_to_csv…`, `test_orientation_window.py::test_rf6_rf7_rf8…` (ordenar, copiar, exportar) | ✓ |
| RF-8 | `test_api_orientation.py::test_rf8_using_an_orientation…`, `test_orientation_window.py::test_rf6_rf7_rf8…` | ✓ |
| RF-9 | `test_orientation_window.py::test_rf6_rf7_rf8…` (la lista desfasada), `…::test_rf9_rf19_a_result_out_of_date…` | ✓ |
| RF-10 | `test_orientation_window.py::test_rf10_the_actions…`, `…::test_rf10_rf12_the_panel…`, `test_actions.py`, `test_inventory.py`, `test_window.py` (Ctrl+9) | ✓ |
| RF-11 | `test_orientation_window.py::test_rf11_rf13_rf16…`, `…::test_rf11_the_counts_are_bars…`, `test_api_orientation.py::test_rf11_rf13_rf16…` | ✓ |
| RF-12 | `test_orientation_window.py::test_rf12_rf18_one_angle_is_a_curve…` (burbujas), `…::test_rf10_rf12…` (burbuja en gris con su motivo) | ✓ |
| RF-13 | `test_orientation_window.py::test_rf11_rf13_rf16…` (cruz), `…::test_rf11_the_counts…` (banderola), `…::test_rf12_rf18…` (punto), `…::test_rf13_the_cross_and_the_dot_are_dragged` | ✓ |
| RF-14 | `test_orientation_window.py::test_rf14_rf15…` (doble clic, menú contextual, «Go to Maximum»), `…::test_rf13…` (en una curva, solo el ángulo barrido) | ✓ |
| RF-15 | `test_orientation_window.py::test_rf14_rf15…` | ✓ |
| RF-16 | `test_orientation_window.py::test_rf11_rf13_rf16…`, `test_api_orientation.py::test_rf11_rf13_rf16…` | ✓ |
| RF-17 | `test_orientation_data.py::test_rf17_…` (cuatro), `test_orientation_model.py::test_rf17_…`, `test_api_orientation.py::test_rf17_…` (dos), `test_orientation_window.py::test_rf17_…` | ✓ |
| RF-18 | `test_orientation_model.py::test_rf3_rf4_rf17_rf18…`, `test_orientation_window.py::test_rf12_rf18…`, `…::test_rf3_rf18_rf21…` | ✓ |
| RF-19 | `test_compute.py::test_an_analysis_on_demand…`, `test_orientation_engine.py::test_rf19_…` (cuatro), `test_orientation_model.py::test_rf19_…` (dos), `test_api_orientation.py::test_rf19_…`, `test_orientation_window.py::test_rf9_rf19…`, `tests/data/format_v13.ogrib` | ✓ |
| RF-20 | `test_api_orientation.py::test_rf4_rf6_rf20…`, `test_orientation_window.py::test_rf4_rf20…` | ✓ |
| RF-21 | `test_orientation_engine.py::test_rf21_the_estimate…`, `test_api_orientation.py::test_rf1_rf3_rf21…`, `test_orientation_window.py::test_rf3_rf18_rf21…` | ✓ |

RNF:
- Bit a bit: `test_orientation_engine.py::test_rf5_…` (cada número guardado `==` al de `compute_wedges` con ese eje) y
  `…::test_rf19_several_processes…` (1 y 3 procesos, iguales).
- Simetría: `test_orientation_data.py::test_rnf_with_a_symmetric_section…` (cuadrado, plunge 0, 12 trends: FS mínimo y
  presión máxima de todas las cuñas en t y t + 180°, iguales a 1e-9).
- Tutorial 15 (`test_orientation_timing.py`, con tiempo; 3700 cálculos, 19 s con el grupo de procesos): (a) presión
  máxima en 45/0 de las diez ternas 0,0745, 0,0513, 0,0318, 0,0286, 0,0166, 0,0128, 0,0101, 0,0009, 0,0003 y 0,0000 MPa
  frente a 0,075, 0,051, 0,032, 0,029, 0,017, 0,013, 0,010, 0,001, 0,000 y 0,000 de su analizador (a menos de 0,0005);
  (b) las 14 filas de su tutorial del FS mínimo, las 14 primeras de aquí; (c) las 6 primeras de la captura 102, las 6
  primeras de aquí, y de las 8 siguientes dos son 0 aquí y seis tienen una cuña que cae de menos de 2 N (decisión 2);
  (d) los máximos locales del gráfico de presión con la terna peor por encima de 0,18 MPa, en 330/50 (268,5 kPa), 310/40
  (231,9), 300/30 (206,7), 290/20 (204,4), 220/40 (225,9) y 240/30 (193,5), los seis de la captura 104.
- Rendimiento: el barrido por defecto del Tutorial 15 con una terna, 6,0 s con el grupo de procesos (RNF: < 10 s).

UX (capturas offscreen, inglés y español, claro y oscuro: el gráfico con contornos —la captura reproduce la forma de la
captura 104 de la referencia—, barras y curva con burbujas y el trazado; el panel; el analizador; la configuración con el
trazado; los datos de usuario con un error): todo cabe y se lee; las acciones están en «Analysis» y «View» y en el
buscador de órdenes; lo gris dice por qué (contornos y barras con un solo ángulo, la burbuja con dos, la casilla de las
ternas con tres juntas, los modos con plunge en un pozo, «Use» sin fila); el dato lleva su unidad en la leyenda y el FS
de diseño en su nombre; el valor crítico en negrita con su criterio; el cálculo, con progreso y Cancelar. Corregido al
mirarlas: el analizador repartía mal el ancho entre el formulario y la lista; el punto de la curva no se distinguía de
la línea en el tema oscuro; un error de sintaxis al final de la expresión decía «carácter 1».

Hallado al implementar (regla 6, ya corregido): con 31 procesos a la vez un proceso del grupo se quedó sin memoria
(`MemoryError`) y el barrido siguió en uno, más lento; el grupo del barrido usa ahora 16 como mucho y uno por cada 24
puntos (plan, «Procesos del barrido»). Un método `_open` del mixin chocaba con el del sostenimiento (spec 009): se llama
`_open_orientation_dialog`.

Cambio del 2026-12-21 (T22; decisión 39, R01-04 de la Revisión 01): `test_orientation_timing.py` da las 14 filas de la
captura 102 del tutorial de orientaciones del programa de referencia en su orden, y ninguna presión en las seis que
antes tenían una cuña diminuta (en verde en la suite entera del mismo día; la validación, en la spec 005).
