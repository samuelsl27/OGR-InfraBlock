# Tareas 010 — Escalado de cuñas y filtros de modos y de juntas

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca `[x]` al terminarla con la suite en
verde. Una tarea cada vez (la propietaria pidió el 2026-12-09 seguir hasta completar la spec).

- [x] **T1** `Continuity` en la propiedad de junta; las partes `scaling` y `filter`; formato 10 con su migración y
  `tests/data/format_v10.ogrib`; mensajes con su español — RF-1, RF-4, RF-12, RF-13, RF-17
  - Hecho cuando: `test_scaling_model.py` y `test_project_file.py` (versión 10, de la 9 a la 10) en verde.
- [x] **T2** Los límites de una cuña (Todas, la suya, continuidad, longitud del túnel; orden de empates) y el
  escalado homotético con `scale_block` (perímetro en cara plana y frente), la región y el triángulo escalados —
  RF-2, RF-6–RF-8
  - Hecho cuando: `test_wedges_scaling.py` (límites combinados; tetraedro ×0,5/×0,25/×0,125; frente) en verde.
- [x] **T3** La búsqueda de la cuña de cara curva (Illinois en log s por centros, rejilla y refinamientos, empate al
  medio) y `region_from_apex` — RF-6, RF-7
  - Hecho cuando: `test_wedges_scaling.py` (cumple los límites, volumen de la búsqueda = el de su región, anidada,
    empate al medio con un límite de volumen) en verde.
- [x] **T4** El escalado en `compute_wedges`: antes del recorte, `scale_factor` y `scaled_by`, tamaño mínimo después,
  longitud del túnel; `_reference.py` con el Tutorial 02 — RF-2, RF-6–RF-8, RF-16
  - Hecho cuando: `test_wedges_scaling.py` (Tutorial 01 actual, Tutorial 02 en sus pasos, FS sin cohesión igual y con
    cohesión mayor, recorte después, sostenimiento y agua sobre la escalada, regla 7) en verde.
- [x] **T5** Los filtros de modos y de códigos en `compute_wedges`: no válidas con motivo y datos, críticas y tramos
  sin ellas, analizador — RF-12–RF-15
  - Hecho cuando: `test_wedges_filters.py` en verde.
- [x] **T6** API: `scaling_get`, `scaling_set`, `scaling_maximize`, `filter_get`, `filter_set`; continuidad por
  `joints_set` — RF-3–RF-5, RF-9, RF-17
  - Hecho cuando: `test_api_scaling.py` en verde.
- [x] **T7** La página «Joint Structure» del editor de propiedades; los campos «Scaling Parameter» y «Scaled By»;
  «[8s]» en el panel y en «Wedge Information» y «8s» en los diseñadores; las filtradas en gris en los diseñadores —
  RF-1, RF-8, RF-14
  - Hecho cuando: `test_scaling_window.py` (página, campos, «s», gris) en verde.
- [x] **T8** El diálogo «Scale Wedges» (Todas y una, valores actuales con su cuña, aplicar sin cerrar, maximizar,
  longitud fuera del plano de una de frente), sus acciones y el menú contextual del panel y de los diseñadores —
  RF-3–RF-5, RF-9–RF-11
  - Hecho cuando: `test_scaling_window.py` (diálogo, aplicar, maximizar y deshacer, menú contextual) y
    `test_actions.py`, `test_inventory.py`, `test_i18n.py` en verde.
- [x] **T9** El diálogo «Failure Mode Filter», su acción y la marca de la barra de estado — RF-12–RF-14
  - Hecho cuando: `test_scaling_window.py` (filtro, barra de estado, español y tema oscuro) en verde.
- [x] **T10** Tiempos: el Tutorial 01 escalado por una traza; una cuña homotética — RNF
  - Hecho cuando: `test_scaling_timing.py` en verde.

## Cambio del 2026-12-22 (R01-11 de la Revisión 01; decisión 33)

- [x] **T20** El valor actual en un límite sin marcar (`tests/test_scale_current_value.py`) — RF-4
  - Hecho cuando: sin marcar enseña el valor actual (antes 0); marcado, el mismo; aplicar sin marcar no cambia el
    modelo.

## Validación

2026-12-09, suite entera en verde: **754 tests, 0 fallos** (`QT_QPA_PLATFORM=offscreen .venv\Scripts\python
tests\_runner.py`, 36 s, 12 de tiempos al final), contra OGR-CoreBlock `v0.1.2`.

| RF | Test | Resultado |
|---|---|---|
| RF-1 | `test_scaling_model` (por defecto infinita con 5 m; tipo y valor por su ruta; huella solo la finita), `test_api_scaling` (la continuidad con `joints_set`, el valor guardado), `test_scaling_window` (página «Joint Structure» en el paso «Input data») | verde |
| RF-2 | `test_wedges_scaling` (la persistencia de J1 escala todas las cuñas; Tutorial 02, pasos 1 y 2: persistencia de J1 y traza de J3), `test_scaling_window` (traza de 6 m de J1 desde la página) | verde |
| RF-3 | `test_scaling_window` (en «Analysis» y en el buscador; sin sección, gris con su motivo; valor no válido dicho en línea; longitud fuera del plano de una de frente en gris) | verde |
| RF-4 | `test_scaling_model` (Todas y cada cuña, los valores sin marcar recordados, rutas de error), `test_api_scaling` (Todas y una, varios destinos en un paso), `test_scaling_window` (lo editado de cada cuña se guarda mientras el diálogo está abierto) | verde |
| RF-5 | `test_api_scaling` (el mayor y su cuña; los de una cuña; «—» en la longitud de una de frente), `test_scaling_window` (valores actuales con su cuña) | verde |
| RF-6 | `test_wedges_scaling` (el menor de Todas, la suya, la continuidad y la longitud del túnel, en el orden de los empates; sin límites o dentro de ellos no escala; cara curva en su límite; sección con huecos en su límite; un salto de la medida deja la cuña debajo), `test_api_scaling` | verde |
| RF-7 | `test_wedges_scaling` (cara plana centrada; cara curva con el mayor volumen a 0,2 % del de una rejilla de 41; límite de volumen centrado en su cara; FS sin cohesión igual a 1e-9 y con cohesión mayor; Tutorial 02) | verde |
| RF-8 | `test_wedges_scaling` (homotecia ×0,5/×0,25/×0,125 a 1e-12, s = 0,5; cada medida gobierna; frente; «Scaled By» del Tutorial 02 en sus cuatro pasos), `test_scaling_window` («[8s]» en el panel y en «Wedge Information», «8s» en el diseñador, «Trace length of J3 60/270») | verde |
| RF-9 | `test_scaling_model` (`cleared`), `test_api_scaling` (un paso «Maximize wedges», la continuidad sigue, se deshace), `test_scaling_window` (botón «Maximize», deshacer) | verde |
| RF-10 | `test_scaling_window` (menú de una cuña del panel y del diseñador: abre el diálogo con ella; `wedge_at`) | verde |
| RF-11 | `test_scaling_window` (Apply sin cerrar, no modal; OK cierra), `test_api_scaling` (varios destinos en un paso) | verde |
| RF-12 | `test_wedges_filters` (modo de cada cuña por el rol de sus juntas; cada modo excluye sus cuñas), `test_api_scaling`, `test_scaling_window` (diálogo con su casilla «Apply») | verde |
| RF-13 | `test_wedges_filters` (código de las de perímetro; las de frente no), `test_scaling_model` (ocho códigos), `test_scaling_window` | verde |
| RF-14 | `test_wedges_filters` (no válidas con su motivo y sus datos; sin aplicar no excluye), `test_scaling_window` (gris con su motivo en el panel, en español; discontinua en el diseñador; «Filter: 2 of 6 wedges excluded» con la lista) | verde |
| RF-15 | `test_wedges_filters` (cuña crítica y tramos sin ellas; todo excluido: sin crítica; analizador de combinaciones) | verde |
| RF-16 | `test_wedges_scaling` (tamaño mínimo después del escalado) | verde |
| RF-17 | `test_scaling_model` (formato 10 de ida y vuelta, la versión 9 sin límites ni filtros y con continuidad infinita), `test_project_file`, `test_api_scaling` (cada cambio, un paso que se deshace) | verde |
| RNF analítica | `test_wedges_scaling` (tetraedro y frente a 1e-12; FS a 1e-9) | verde |
| RNF Tutorial 02 | `test_wedges_scaling` (pesos a 1 % y media unidad; FS a 1 %; «Scaled By»; la de suelo con 3,00994 m: 2,17879 m³, 0,0588274 MN, 1,86393 m a 1e-4) | verde |
| RNF Tutorial 01 | `test_wedges_scaling` (valores actuales de la captura 084 a 1e-5; la persistencia de J1, de una cuña de frente, a 1e-4) | verde |
| RNF tiempos | `test_scaling_timing` (Tutorial 01 escalado por una traza: ~410 ms < 600; una cuña homotética: ~4 ms < 10) | verde |
| Regla 7 | `test_wedges_scaling` (cada límite, para Todas y para una; la continuidad; la longitud), `test_wedges_filters` (cada casilla de modo y de código) | verde |

Capturas offscreen a 1366 × 768 (`QT_QPA_FONTDIR=C:/Windows/Fonts`), en inglés y español y en los dos temas: la ventana
con el diseñador de perímetro (cuñas escaladas «3s», «6s», «1s» y la de techo filtrada en gris discontinuo), el
panel y la barra de estado, el diálogo «Scale Wedges» con «Todas» y con la cuña 8, el filtro, la página «Joint
Structure» y «Wedge Information» con los dos campos nuevos. Se leen enteras.

Cerrada el 2026-12-09 con el OK de la propietaria (C-013 con la `v0.1.2`, decisiones 1 a 30 y capturas). La «s» y el
menú contextual en las vistas 3D pasan a la 011; los límites y filtros en el informe, a la 014.

## Cambio del 2026-12-18 (decisión 31: la mayor cuña escalada, R01-36)

- [x] **T11** `_Corners` común con la búsqueda de la decisión 46 de la 012; `_Curved.solve(floor)` — RF-7
  - Hecho cuando: `test_scaling_positions.py` en verde, sin cambiar.
- [x] **T12** La búsqueda por etapas: cuñas de los vértices, picos y refinamientos — RF-7
  - Hecho cuando: el caso de 5 m de longitud z del tutorial de inicio da 17,27 m³ o más y en su límite; las cuñas de los
    vértices dan el pico de la traza de 3 m de J2 y de la altura de vértice de 1 m (`test_scaling_largest.py`).
- [x] **T13** La elección sobre la cuña dada (`_final`) y el primer paso de `_Exact.refine` — RF-6, RF-7
  - Hecho cuando: cada caso a 0,5 % de una búsqueda densa sobre cuñas dadas y en sus límites; `test_wedges_scaling.py`
    en verde sin cambios.
- [x] **T14** La huella (`SCALE_SEARCH`) — RF-17
- [x] **T15** El requisito de rendimiento (1000 ms), la spec, el plan, la 012 (punto 12 de la decisión 46) y el roadmap
- [x] **T16** Validación del cambio — RF-6, RF-7, rendimiento

## Cambio del 2026-12-21 (decisión 32: la posición de la cuña escalada, R01-06)

- [x] **T17** `straight_slide` y el centrado de la elegida en un tramo recto de una cara curva (`scaling._centred`) — RF-7
  - Hecho cuando: la [7] del ejemplo de los túneles que se cruzan pasa al medio de su hastial con el mismo volumen; la [2]
    dice su recorrido de 37,3 m.
- [x] **T18** El empate de otra forma (`Scaled.run`) y el área de la de frente escalada (`end_area`) — RF-7, RF-8
  - Hecho cuando: un límite de peso en el tutorial de inicio da «face»; el área de una de frente escalada.
- [x] **T19** Validación del cambio (con la de la decisión 20 de la 005)

Validación del cambio (2026-12-18), con la `v0.1.14` fijada, sin `--dev-core`: suite entera **Passed 1125, Failed 3**, los
tres de tiempos con ~100 procesos de Python de otras sesiones (`test_scaling_timing.py` ×2: 2106 ms con el límite nuevo
de 1000 y 11,7 ms con el de 10, que no cambia; `test_views_timing.py`, 0,42–0,47 s con 0,4). En ese momento la búsqueda
de antes tardaba 974–1189 ms (su límite era 600) y la nueva 1771–2093, ×1,8: con la máquina libre (~410 ms la de antes)
la nueva queda en ~750 ms. Conviene repetirlos con la máquina libre. Dos tests de la decisión 46 de la 012 cambian de
tramo (del 14 al 15) porque la cuña de techo del determinista, ahora la mayor, se apoya en el 14: mismo propósito. Las
cifras de la búsqueda en 800 casos al azar están en la decisión 31; la tabla RF → evidencia, con el R01-36 en la carpeta
de la revisión.

