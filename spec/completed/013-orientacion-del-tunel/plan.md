# Plan 013 — Orientación del túnel

Sin código. Cada apartado dice qué RF cubre. Spec aprobada el 2026-12-11 tras la reevaluación (la propietaria pidió
seguir hasta completarla); dependencias duras comprobadas ese día (spec, «Dependencias»: I-005 e I-011 hechas; nada de
OGR-CoreBlock más allá de la `v0.1.4` fijada).

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **Análisis «a demanda» en el anfitrión** (`core/project/compute.py`): `Analysis.on_demand`; sin casilla en los ajustes (`SettingsSection` solo pide las de los análisis con casilla), nunca en «Compute» ni en el cálculo automático (`Document.out_of_date` lo deja fuera), calculado solo cuando `compute(keys=…)` lo nombra; `Document.state_of` le da actual, desfasado, sin calcular o fallido, nunca «desactivado». Su resultado se guarda como los demás (formato 13). | Un análisis con casilla como el probabilístico: la casilla no diría nada (es una herramienta) y «Compute» lanzaría un barrido largo tras cada cambio. No guardarlo, como el analizador de combinaciones: un barrido de diez ternas tarda ~15 s y la spec pide guardarlo (RF-19). | RF-19 |
| **Huella propia** (`core/orientation/analysis.py`): la del modelo sin trend ni plunge, con la parte `joints` escrita sin la terna cuando se calculan todas, más modo, rangos, intervalos, casilla de todas las ternas y el ángulo fijo de un barrido de un ángulo (decisión 16). | La huella del modelo: mover el eje desde el gráfico lo dejaría desfasado al instante. | RF-9, RF-19 |
| **La parte `orientation`** (`core/orientation/model.py`): `Orientation` (modo, `Range` de trend y de plunge, selección, todas las ternas, manera de juntar ternas, datos de usuario, trazado), su lectura con la ruta de cada error y su escritura; fuera de la huella del modelo. | Guardar la configuración en la vista (`views`): el resultado depende de ella y la API la necesita sin ventana. | RF-3, RF-4, RF-17, RF-18 |
| **El motor** (`core/orientation/engine.py`): la rejilla del modo (en pozo, solo trend con plunge 90), las ternas (todas o la del modelo), por punto `compute_wedges` del proyecto con ese eje y esa terna y su extracción por número de cuña (código de modo con el papel de las juntas, FS, presión, volumen, peso, área expuesta, altura de vértice); t y t + 360° una vez; bloques a un grupo de procesos como la 012 (spawn, inicializador con el proyecto escrito), en este proceso si se prevé < 2 s; progreso por punto y Cancelar entre bloques; un punto que falla queda sin cuñas con nota. | Repetir aquí el grupo de procesos de la 012 a mano dentro de su motor: se reutiliza su patrón con sus funciones propias (el motor de la 012 está validado y no se toca). | RF-3 a RF-5, RF-19 |
| **Los datos** (`core/orientation/data.py`, sin Qt): `DATA` (clave, texto inglés, magnitud, entero o no, peor = mínimo o máximo); `datum_values(result, datum, selection, user_data)` → (T, P, C); `combine(values, how, worst)` → (T, P) y la terna; `critical_rows(...)` (empates en orden de terna, trend, plunge, y las N siguientes); el evaluador seguro de expresiones (`ast` con lista blanca, numpy, `errstate`) con el mensaje de lo que rechaza y su posición. | Calcular cada dato en el motor: cada cambio de dato, selección o dato de usuario recalcularía el barrido. | RF-1, RF-2, RF-4, RF-6, RF-7, RF-15, RF-17 |
| **La estimación** (`core/orientation/engine.py`, `estimate`): un `compute_wedges` cronometrado con el eje del modelo × cálculos / procesos + el arranque del grupo. | Medir el primer punto ya calculando: la estimación llegaría tarde (RF-21 pide antes). | RF-21 |
| **API** (`api/ops/orientation.py`): las operaciones de la decisión 29; `orientation_use` cambia `excavation` y `joints` en un paso. Valores internos; el CSV, en las unidades del proyecto. | Que la ventana lea el resultado guardado: la API es la frontera (001) y la 015 la expone. | RF-1 a RF-21 |
| **La vista** (`gui/axis_plot.py`): una página del selector (Ctrl+9) con un lienzo de matplotlib (`FigureCanvasQTAgg`): contornos (`contourf` sobre la rejilla, NaN sin color, franja horizontal con el dato y su unidad), barras 3D (`bar3d` con el color del valor, la banderola «Tunnel») o curva (con burbuja); la cruz y el punto arrastrables; doble clic, menú contextual (mínimo y máximo), lo que dice el ratón; el trazado; aviso de desfasado. Los datos, de `orientation_plot`. | El lienzo `QPainter` de la vista de probabilidad: los contornos rellenos y las barras 3D girables son de matplotlib, que ya es dependencia. | RF-10 a RF-16, RF-18 |
| **El panel** (`gui/view_panel.py`): una página más («Settings...», «User Data...», contornos o barras, «Data to Plot», burbuja, «Compute», estado, lo que dice el ratón) con sus motivos en gris (B6). El estado de lo que se dibuja (dato, contornos o barras, burbuja) es de la ventana (`AxisPlotState`), como el de la vista de probabilidad. | Guardar el dato elegido en el proyecto: es una elección de lo que se mira (como el dato de la vista de probabilidad, 012). | RF-10 a RF-12, RF-16 |
| **Diálogos** (`gui/orientation_dialogs.py`): un formulario común de la configuración (modo, rangos, selección, todas las ternas, manera de juntar ternas, estimación) usado por «Tunnel Axis Plot Settings...» (con la tabla del trazado) y por el analizador (no modal: dato, mínimo o máximo, N, «Compute Critical Orientations», la lista ordenable, «Use», «Copy List», «Export CSV...», estado y nota de RF-20); «User Data...»: lista con «New», «Edit», «Delete» y el diálogo de una definición con pestañas de variables (con su unidad), funciones y operadores y la validación en línea (`user_data_check`). | Dos diálogos con los mismos campos escritos dos veces: se separarían. | RF-3, RF-4, RF-6 a RF-9, RF-17, RF-18, RF-20, RF-21 |
| **Acciones** (`gui/actions.py`, `gui/inventory.py`, `gui/orientation_window.py` mixin): «Tunnel Orientation Analyzer...», «Tunnel Axis Plot Settings...» (Analysis), «Tunnel Axis Plot» (View, Ctrl+9) y las órdenes del menú contextual del gráfico en «View» («Go to Minimum», «Go to Maximum»: regla 3). | Las órdenes de mínimo y máximo solo en el menú contextual: la regla 3 pide un menú. | RF-10, RF-14 |
| **Procesos del barrido** (`core/orientation/engine.py`): los de la 012 (hilos − 1), hasta 16 y no más de uno por cada 24 puntos. *Hallado al implementar (T10, T19):* cada proceso tarda un segundo o más en arrancar (importa numpy, scipy y OGR-CoreBlock) y ocupa unos 150 MB; 360 puntos del Tutorial 15 tardaban 9,0 s con 31 procesos y 5,8 s con 16, y 31 a la vez se quedaron sin memoria con otros programas abiertos (un `MemoryError` en un proceso del grupo al hacer las capturas). | Los 31 siempre: el arranque se come la ganancia en un barrido corto. | RF-19, RNF |
| **Formato 13** (`core/project/fileformat.py`): migración 12 → 13 con la parte por defecto; `tests/data/format_v13.ogrib`. | — | RF-19 |

## Capas y archivos

Respetando `core → api → {gui, mcp_server}` (el núcleo no importa Qt):

- `ogr_infrablock/core/project/compute.py` — `Analysis.on_demand`, `boxed_analyses()`, `compute` con los a demanda
  nombrados; `document.py` (`state_of`, `out_of_date`), `sections.py` (`SettingsSection`), `model.py` (los valores por
  defecto del usuario) los usan.
- `ogr_infrablock/core/orientation/__init__.py`, `model.py`, `engine.py`, `data.py`, `expression.py`, `analysis.py` —
  nuevos.
- `ogr_infrablock/core/project/model.py`, `fileformat.py` — registra `orientation`; versión 13 y su migración.
- `ogr_infrablock/core/messages.py` — `orientation.*`, `expression.*`.
- `ogr_infrablock/api/ops/orientation.py` (y `__init__.py`); `api/ops/project.py` (el resumen sin la casilla del a
  demanda).
- `ogr_infrablock/gui/axis_plot.py`, `orientation_dialogs.py`, `orientation_window.py`, `view_panel.py`,
  `views_window.py`, `main_window.py`, `project_settings.py`, `actions.py`, `inventory.py`.
- `ogr_infrablock/i18n/es_orientation.py` — textos nuevos (y el registro de diccionarios).

## Modelo de datos

Formato 13 (decisión 28):

```json
"orientation": {"axis": "trend_plunge",
                "trend": {"minimum": 0.0, "maximum": 360.0, "intervals": 36},
                "plunge": {"minimum": 0.0, "maximum": 90.0, "intervals": 9},
                "wedges": "all", "all_combinations": false, "combine": "worst",
                "user_data": [{"name": "Support index", "expression": "max_pressure * exposed_area"}],
                "trace": [{"trend": 40.0, "plunge": 8.0, "label": "Ramp 1"}]}
```

`wedges`: «all», «perimeter», «end» o el número de una cuña (1–10). `combine`: «worst», «best» o «mean». Resultado
«orientation» (decisión 17), unidades internas:

```json
{"axis": "trend_plunge", "trends": [...T], "plunges": [...P], "combinations": [[1, 2, 3], ...C],
 "design_fs": 1.0, "mode": T×P×C×10 (enteros), "fs": …, "pressure": …, "volume": …, "weight": …,
 "exposed_area": …, "apex_height": …, "failed": T×P×C, "notes": [...]}
```

Migración 12 → 13: la parte por defecto. Un fichero de la versión 12 abre igual. La parte `settings` no cambia (el
análisis a demanda no tiene casilla).

## Validación numérica

- **Bit a bit (RF-5)**: cada número guardado de un punto igual (`==`) al del `WedgeSet` de `compute_wedges` del
  proyecto con ese eje y esa terna, con un proceso y con varios.
- **Simetría** (decisión 33): sección simétrica respecto a su eje Y (un rectángulo con bóveda), plunge 0, trend 0–360°
  en 12: FS mínimo y presión máxima de todas las cuñas en t y t + 180° a 1e-9 relativo.
- **Tutorial 15** (decisión 2, test con tiempo): (a) presión máxima de las diez ternas en 45/0 a 0,0005 MPa de la imagen
  de su analizador; (b) las 14 primeras filas del mínimo del FS mínimo con todas las ternas iguales en terna, trend y
  plunge; (c) las 6 primeras del mínimo de la presión máxima iguales, y de las 8 siguientes de la captura 102, dos también
  0 y seis con una sola cuña que pide presión, que cae y pesa menos de 2 N; (d) los máximos locales (ningún vecino mayor a lo largo del trend ni del plunge) por encima de 0,18 MPa del
  gráfico de presión máxima con la terna peor exactamente en 330/50, 310/40, 300/30, 290/20, 220/40 y 240/30.
- **Datos**: recuentos, mínimos y máximos con una selección contados a mano sobre un barrido pequeño (cuadrado de la 012,
  tres juntas del Tutorial 01).
- **Evaluador**: expresiones contra su valor numpy; rechazos (atributos, llamadas no permitidas, nombres desconocidos,
  `__import__`) con su posición.

## Estrategia de tests

- Núcleo/API (sin Qt): `test_orientation_model.py` (parte, errores con ruta, formato 13, migración, huellas, análisis a
  demanda sin casilla), `test_orientation_engine.py` (rejilla, bit a bit, plunge 90, 360 = 0, pozo, todas las ternas,
  punto que falla, cancelar y progreso, procesos = un proceso, estimación), `test_orientation_data.py` (datos, selección,
  sin cuña, presión NaN, juntar ternas, lista crítica, simetría, evaluador), `test_api_orientation.py`.
- Ventana (offscreen): `test_orientation_window.py` (acciones y menús con sus motivos, vista con contornos, barras y
  curva, panel, ratón, doble clic, mínimo y máximo, arrastre, desfasado, analizador —calcular, lista, ordenar, usar,
  copiar, exportar, nota—, configuración con trazado, datos de usuario con validación en línea).
- `test_actions.py`, `test_inventory.py`, `test_i18n.py` (claves y español); capturas offscreen en inglés y español,
  claro y oscuro, en la validación.
- Tiempos: `test_orientation_timing.py` (`TIMED`: Tutorial 15 con todas las ternas; una terna en < 10 s).

## Riesgos

- **Tiempo**: ~43 ms por cálculo del Tutorial 15; con tensiones in situ el cálculo de contorno se rehace en cada
  orientación (~0,5 s): 370 orientaciones son minutos en un proceso. La estimación lo dice antes (RF-21).
- **Tamaño del fichero**: ~260 000 números con diez ternas (~5 MB con sangría).
- **matplotlib 3D**: `bar3d` con 370 barras se dibuja en ~0,5 s; el giro con el ratón es de mplot3d.
- **Tests de la 001 que cuentan análisis**: el análisis a demanda no tiene casilla; los que recorren `ANALYSES` para
  las casillas pasan a `boxed_analyses()`.
