# Plan 012 — Análisis probabilístico

Sin código. Cada apartado dice qué RF cubre. Spec aprobada el 2026-12-11 tras la reevaluación (la propietaria pidió
seguir hasta completarla); dependencias duras comprobadas ese día (spec, «Dependencias»: C-010 y C-016c con la `v0.1.3`,
confirmadas por la propietaria el 2026-12-11; I-005, I-007 a I-011 hechas).

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **Un análisis registrado más** (`core/probabilistic/analysis.py`): «probabilistic», `may_be_long`, desmarcado por defecto (`Analysis.default_on`), con su huella propia (`Analysis.fingerprint`: la del modelo más la escritura de `joints` y `probabilistic`). El anfitrión estampa cada resultado con la huella de su análisis y `Document.state_of` la compara. | Un tipo de análisis en la parte `analysis` y otro interruptor: la spec 001 ya previó la casilla, y dos interruptores de lo mismo se contradirían (la 008 lo descartó por lo mismo). Una huella única: cambiar una distribución dejaría desfasadas las cuñas medias. | RF-1, RF-9, RF-26 |
| **La parte `probabilistic`** (`core/probabilistic/model.py`): `Probabilistic` (método, muestras, semilla fija o aleatoria, escalado según la posición, todas las combinaciones, desfase aleatorio, variables de bulones, gunita y tensiones por clave) y `Dist` (clase, desviación, límites relativos; la media es el dato), con su lectura y escritura con rutas de error y su comprobación contra el rango del dato. | Las distribuciones de bulones y tensiones dentro de `support` y `stress`: sus editores no las tienen y el diálogo de la referencia es una lista aparte; cambiaría dos partes más. | RF-2, RF-3, RF-6, RF-7, RF-26 |
| **Distribuciones de juntas en `joints`**: `Joints.statistics` y `fisher_option`; `Joint.dip_stats`, `dip_direction_stats`, `dispersion`; `JointProperty.distributions`, `correlate`, `correlation`. Fuera de la huella del modelo. | En `probabilistic` por número de junta: al borrar una junta quedarían colgando; los editores comunes ya las llevan con su fila. | RF-4, RF-5, RF-26 |
| **Las variables de un proyecto** (`core/probabilistic/variables.py`): una lista de `Variable` (nombre de columna estable —`J1.dip`, `p1.friction_angle`, `bolt:b1.tensile_capacity`, `stress.sigma1`, `offset:3`—, texto inglés con sus argumentos para la interfaz, magnitud de OGR-CoreBlock 012, variable de muestreo de OGR-CoreBlock 010 y su aplicador) hecha del modelo: solo las que actúan (decisión 14), y `sample_project(project, columns, row)` que pone los valores en una copia del proyecto. | Muestrear en `compute_wedges`: mezclaría el cálculo determinista con el aleatorio y no daría el proyecto de una muestra para elegirla o crear su modelo. | RF-4 a RF-8, RF-19 |
| **El motor** (`core/probabilistic/engine.py`): saca las muestras (`Sampling.draw`), arma los bloques de muestras y, por muestra, `compute_wedges(sample_project)` y su extracción por tramo y por cuña de frente (presión, profundidad, peso, FS, válida; las cuñas escaladas en sus tramos o en los de la cuña sin escalar, decisión 20). Bloques de 4 muestras a un `ProcessPoolExecutor` (spawn) de min(hilos − 1, 31) procesos que reciben el proyecto escrito una vez (inicializador) y devuelven filas; con un cálculo previsto < 2 s, en el mismo proceso. `cancelled()` y `progress()` entre bloques; al cancelar, el grupo se cierra sin esperar. | Hilos: el GIL los deja en uno. Juntar el equilibrio de todas las muestras en un lote de OGR-CoreBlock: ganaría ~1,5× pero obliga a reescribir `_equilibrium` (agua, tensiones, bulones por muestra) con riesgo para 900 tests; queda como mejora (riesgos). | RF-9 a RF-13 |
| **El resultado** (JSON, unidades internas): `seed`, `method`, `samples`, `columns` (nombre, texto, magnitud), `inputs` (N × C), `segments` (`pressure`, `depth`, `weight`, `fs`: N × S, NaN sin cuña válida), `ends` (`near`, `far`: `fs`, `pressure`, `depth`, `weight`), `combinations` y `combination`/`subsample` por muestra con todas las combinaciones, `design_fs`, `failed_samples` y `notes`. Guardado con el proyecto (decisión de la 001). | Guardar solo resúmenes: la 001 decidió guardar las muestras; sin ellas no hay histogramas al abrir. | RF-3, RF-13, RF-26 |
| **Los resúmenes** (`core/probabilistic/results.py`): valores por tramo o por varios tramos (crítico por muestra) o por cuña de frente, de entrada por columna; válidas, roturas, probabilidades (`fs_statistics`); el valor al percentil (FS al 100 − p con los infinitos; decisiones 21, 22) y la muestra de ese valor; estadísticas, histograma, mejor ajuste y densidad de entrada (OGR-CoreBlock); dispersión con regresión; muestra más próxima; las filas del CSV. Sin Qt. | Calcularlos en la ventana: no se probarían sin Qt ni los daría la API. | RF-10, RF-13, RF-14, RF-16, RF-18, RF-20 a RF-25 |
| **API** (`api/ops/probabilistic.py`): las operaciones de la decisión 36; `joints_set`/`input_data_set` y `joints_import(fisher=)` llevan las distribuciones de juntas; `compute` las calcula (con `workers`); `probabilistic_sample` devuelve el `WedgeSet` de la muestra; `probabilistic_model` abre un proyecto nuevo en el espacio de trabajo. | Una operación por diálogo: la 015 expone operaciones por concepto. | RF-27 y los que exponen |
| **Ajustes** (`gui/project_settings.py`): la página «Analysis» con el desplegable de tipo en lugar de la casilla de «probabilistic»; dos páginas, «Sampling» y «Random Numbers», en gris con su motivo en determinista. | Páginas que aparecen y desaparecen: el árbol cambiaría de forma al elegir. | RF-1 a RF-3, RF-11, RF-12 |
| **Juntas en «Input Data»** (`gui/joints_tab.py`, `gui/joint_values.py`): en probabilístico, la tabla común con `set_statistics(method, fisher_option)` y el editor común con `set_probabilistic(True)`; las páginas de agua y continuidad con su botón de distribución (abre `DistributionDialog`); la conversión editor ↔ API lleva las distribuciones. «Statistics → Joint Orientations… / Joint Properties…» abren «Input Data» en su pestaña. | Un diálogo de estadística de juntas propio: duplicaría los editores comunes (C-016c es dependencia dura por esto). | RF-4, RF-5, RF-8 |
| **Diálogos de variables de bulones, gunita y tensiones** (`gui/statistics_dialog.py`): uno, parametrizado por el área: lista de propiedades (o «Field stress»), «Show only used», tabla de variables con «Add» (el siguiente dato libre del tipo) y «Delete», y el `DistributionEditor` de OGR-CoreBlock para la fila elegida; con bulones, la casilla del desfase aleatorio; no modal, «Apply»/«OK» por `probabilistic_set`. | Botones de distribución dentro del editor común de bulones: es de OGR-CoreBlock (habría que pedirlo) y la referencia usa la lista. | RF-6 a RF-8 |
| **Vista de probabilidad** (`gui/probability_view.py`): una página del selector con su lienzo (`QPainter`), que encuadra la sección y sus barras: por tramo, la barra normal (hacia fuera o dentro), proporcional al valor de `probability_view`, con relleno o rayado y su valor; el texto de los frentes arriba a la izquierda; clic elige el tramo (Ctrl suma). El panel de la vista da el dato, el percentil, el botón de opciones y el resumen del tramo elegido y de los frentes. *Cambiado al implementar (T17):* el plan decía «un modo más de la vista de la sección»; esa vista lleva las órdenes de dibujo y los diseñadores, y un modo más los habría tenido que esquivar en cada orden. | Un modo de la vista de la sección: ver la nota. | RF-14 a RF-16 |
| **Muestra elegida** (`gui/probabilistic_window.py`, mixin): la ventana guarda `picked` (número y su `WedgeSet` de `probabilistic_sample`); `wedges_result()` y la escena 3D la dan en lugar del resultado «wedges» mientras dure; «Show Mean Wedges» la quita; un cambio del modelo o un cálculo nuevo, también. | Cambiar el resultado guardado: mezclaría la muestra con las cuñas medias y se guardaría. | RF-16 a RF-19 |
| **Gráficas** (`gui/charts.py`): un diálogo de parámetros por clase (histograma, acumulada, dispersión) y una ventana no modal con matplotlib (`FigureCanvasQTAgg` y su barra), el selector de tramo, las casillas de superposición, roturas, marcadores, regresión y lector, «Copy Data» y el doble clic que elige la muestra; los datos, de la API. | El `Chart` de OGR-CoreBlock: dibuja curvas, no barras; `show_xy_chart` de OGR-GUI: solo líneas. matplotlib ya es dependencia. | RF-18, RF-20 a RF-23, RF-25 |
| **Cálculo automático** (`gui/main_window.py`, `api/ops/project.py`): `changed()` con el cálculo automático recalcula solo los análisis rápidos; «Compute» calcula también los largos; la barra de estado dice «Probabilistic results not computed». La API igual: `recompute` tras una operación calcula los rápidos y `compute` todos. Tres tests de la spec 001 (`test_window.py`, el análisis largo de prueba) piden ahora «Compute». | Recalcular el probabilístico tras cada cambio: minutos con un diálogo modal delante (decisión 17). | RF-9 |
| **El grupo de procesos se cierra entero** (`core/probabilistic/engine.py`): al acabar, `shutdown(wait=True)`; al cancelar o fallar, se terminan los procesos. *Hallado al implementar (T10):* con `wait=False` los procesos sobrevivían a su padre y retenían sus tuberías (el test con tiempo esperó 600 s). | Dejar que el intérprete los cierre al salir: no lo hace de forma fiable en Windows. | RF-9 |

## Capas y archivos

Respetando `core → api → {gui, mcp_server}` (el núcleo no importa Qt):

- `ogr_infrablock/core/project/compute.py` — `Analysis.default_on`, `Analysis.fingerprint`, `result_fingerprint`;
  `document.py` (`state_of`) y `sections.py` (`SettingsSection.default`) los usan.
- `ogr_infrablock/core/probabilistic/__init__.py`, `model.py`, `variables.py`, `engine.py`, `results.py`,
  `analysis.py` — nuevos.
- `ogr_infrablock/core/joints/model.py` — distribuciones de juntas y propiedades; `importing.py` — la K.
- `ogr_infrablock/core/wedges/compute.py` — `Wedge.extent_segments` (los tramos de la cuña sin escalar).
- `ogr_infrablock/core/views/model.py` — `ProbabilityDisplay` en `views`.
- `ogr_infrablock/core/project/model.py`, `fileformat.py` — registra `probabilistic`; versión 12 y su migración;
  `tests/data/format_v12.ogrib`.
- `ogr_infrablock/core/messages.py` — `probabilistic.*`, `distribution.*`.
- `ogr_infrablock/api/ops/probabilistic.py` (y `__init__.py`), `api/ops/joints.py`, `api/ops/compute.py`,
  `api/ops/views.py` (las opciones de la vista).
- `ogr_infrablock/gui/project_settings.py`, `joints_tab.py`, `joint_values.py`, `water_page.py`,
  `continuity_page.py`, `distribution_button.py`, `input_data.py`, `excavation_window.py`, `statistics_dialog.py`,
  `probability_view.py`, `probabilistic_window.py`, `charts.py`, `view_panel.py`, `views_window.py`,
  `wedges_window.py`, `main_window.py`, `app.py`, `actions.py`, `inventory.py`.
- `ogr_infrablock/api/ops/views.py` — `probability_display_set` (paso «Probability display options»);
  `api/ops/settings.py` — los ajustes del muestreo en «Project settings».
- `ogr_infrablock/i18n/es_probabilistic.py` — textos nuevos (y el registro de diccionarios).

## Modelo de datos

Formato 12 (decisión 32):

```json
"settings": {"analyses": {"wedges": true, "probabilistic": false}},
"probabilistic": {"method": "latin_hypercube", "samples": 10000, "seed": {"random": false, "value": 10116},
                  "location_scaling": true, "all_combinations": false, "random_bolt_offset": false,
                  "variables": {"bolts": {"bolt1": {"tensile_capacity": {"kind": "normal", "std": 10.0,
                                                    "relative_minimum": 30.0, "relative_maximum": 30.0}}},
                                "shotcrete": {}, "stress": {}}},
"joints": {"statistics": {"method": "fisher", "fisher_option": "std"},
           "joints": [{"dip": 45, "dip_direction": 180, "property": "p1", "dispersion": 7.0,
                       "dip_stats": {"kind": "none", …}, "dip_direction_stats": {"kind": "none", …}}, …],
           "properties": [{…, "distributions": {"friction_angle": {"kind": "normal", "std": 5.0,
                                                "relative_minimum": 15.0, "relative_maximum": 15.0}},
                           "correlate": false, "correlation": -0.5}]},
"views": {"display": {…}, "annotations": […], "probability": {"values": "all", "size_mode": "extent",
          "size": 20.0, "outward": true, "fill": false, "hatch": true, "colour": "#1f4fd8"}}
```

Migración 11 → 12: la casilla `probabilistic` desmarcada, la parte `probabilistic` por defecto, cada junta sin dispersión
ni distribuciones, la tabla sin estadística, cada propiedad sin distribuciones ni correlación, las opciones de la vista
por defecto. Un fichero de la versión 11 abre igual que antes (determinista). El resultado «probabilistic» se guarda
como los demás (claves de la tabla de arriba).

## Validación numérica

- **Reproducibilidad**: misma semilla, método y N → `inputs` y `segments` idénticos (`==` en arrays) en dos cálculos, con
  `workers=1` y con varios procesos, y por la API y la ventana.
- **Variables fijas**: límites relativos 0 en todas → cada muestra igual al determinista (igualdad exacta de los datos
  por tramo con `_segments` de la 005).
- **Solo φ**: cuña que desliza por una junta sin cohesión: FS de cada muestra = tan φ / tan φ̄ · FS̄ (1e-9 relativo) y KS
  de los FS contra la transformada de la normal truncada de φ (`scipy.stats.kstest`, p > 0,05, 1000 muestras).
- **Tutorial 07** (su fichero, decisión 5): cuñas medias (0,691 MN estable; FS 13,258, 0,628 MN); tramo 9: media de la
  presión a ±3 errores típicos de 0,01129 MPa, desviación a ±10 % de 0,00356 MPa, mejor ajuste lognormal; frentes con
  probabilidad 0. 1000 muestras con varios procesos (test con tiempo, `TIMED`).
- **Estadísticas y ajuste**: de OGR-CoreBlock 010 (validadas allí); aquí se comprueba que se les pasa lo que toca
  (excluidas las infinitas y sin cuña) con un caso pequeño contado a mano.
- **Fisher**: K = (81/σ)² (Butler 1992), de OGR-CoreBlock.

## Estrategia de tests

- Núcleo/API (sin Qt): `test_probabilistic_model.py` (parte, distribuciones, rangos, joints, migración, huellas),
  `test_probabilistic_variables.py` (variables de cada clase, qué no actúa, proyecto de una muestra), `test_probabilistic_engine.py`
  (validación numérica, procesos, cancelar, progreso, combinaciones, escalado según la posición, desfase), `test_probabilistic_results.py`
  (tramos, percentiles, probabilidades, histograma, ajuste, dispersión, más próxima, CSV), `test_api_probabilistic.py`.
- Ventana (offscreen): `test_probabilistic_window.py` (ajustes, menú «Statistics» con motivos, juntas en «Input Data»,
  diálogos de variables, vista de probabilidad, elegir tramo, muestra elegida y cuñas medias, modelo de la muestra,
  gráficas, exportar, copiar).
- Idioma y tema: `test_i18n.py` (claves y español); capturas offscreen en inglés y español, claro y oscuro, en la
  validación.
- Tiempos: `test_probabilistic_timing.py` (`TIMED`: Tutorial 07 con 1000 muestras).

## Corrección del 2026-12-12 (decisiones 41 y 42 de la spec)

Sin cambio de formato ni de API nueva: `probabilistic_values` da lo que da `histogram_data`, que gana una clave.

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **`histogram_data` mira `valid` del histograma de OGR-CoreBlock** (`core/probabilistic/results.py`): si es falso (`HISTOGRAM_RANGE_INVALID`, `v0.1.5`), bordes, cuentas, roturas y curva vacíos, y la nota `probabilistic.histogram_range`; sin ajuste (`fit` vacío: va sobre las barras, y `best_fit` lanza con un rango que desborda, decisión 41). Se mira antes que la variable constante. | Lanzar un `ProjectError`: la ventana perdería las estadísticas y la acumulada, que valen. Llamar igual a `best_fit`: lanza con un rango que desborda. | RF-20 |
| **Variable constante** (`_constant` en `results.py`): rango de los valores finitos ≤ 1e-12 · max(\|mín\|, \|máx\|, 1), la regla de OGR SupraBlock. Con `fit`: no se llama a `best_fit`; `fit` es `{"kind": "none", "params": [media, 0, 0, 0], "statistic": NaN}` (la forma que da el núcleo con valores exactamente iguales), sin curva, y la nota `probabilistic.constant_values`. | Pedir al núcleo una tolerancia en `best_fit`: el aviso de OGR-CoreBlock deja decidir qué es constante al programa. | RF-21 |
| **Las notas** van en `notes` del resultado de `histogram_data` (lista de mensajes `say(...).as_dict()`, como las notas del resultado del cálculo, decisión 38), siempre presente (vacía sin nada que decir); la API las da tal cual y el cliente las traduce como las demás. | Un campo booleano por caso: la ventana tendría que redactar el texto y la API no lo diría. | RF-20, RF-21 |
| **La ventana** (`gui/charts.py`): el pie escribe cada nota (`text_of(said_of(...))`); la de la variable constante solo con la casilla «Best Fit Distribution» marcada, en lugar de la línea «FIT»; sin línea «FIT» cuando el ajuste es «none». | Escribirlas en un diálogo: la ventana de la gráfica no es modal y el pie ya dice lo que se excluyó. | RF-20, RF-21 |

Tests: `test_probabilistic_results.py` con los dos casos del aviso de OGR-CoreBlock (`[0.7002075382097, +2e-16,
0.7002075382097]`: bordes 0,2002…–1,2002…, 3 valores, 2 que fallan, sin ajuste y con su nota; `[1e17, 1e17 + 16]`:
sin barras, con su nota, estadísticas dadas) y uno de valores exactamente iguales; `test_probabilistic_window.py` con un
proyecto de juntas sin dispersión y solo φ aleatorio, donde la profundidad del tramo es la misma en todas las muestras:
el pie dice que no hay ajuste y no escribe «FIT»; `test_i18n.py` (español de las dos notas).

## Cambio del 2026-12-18 (decisión 45 de la spec; R01-30 de la Revisión 01)

Sin cambio de formato ni de API. El plan completo, con sus alternativas descartadas, está con el R01-30 en la carpeta
de la revisión (fuera del repositorio, porque nombra el programa de referencia); aquí, lo que queda en el código.

| Decisión | Alternativa descartada y por qué | RF del R01-30 |
|---|---|---|
| **`core/processes.py`**, común al probabilístico y al barrido de la 013: procesos de `multiprocessing` con «spawn», cada uno con su `Pipe`; el bucle de espera en el hilo del cálculo con `connection.wait` sobre tuberías y centinelas cada 0,2 s; cada proceso con su estado (arrancando, libre, ocupado con su bloque y su hora, perdido) | `ProcessPoolExecutor`: un fallo de un proceso rompe el grupo; una creación parada deja cogido su cerrojo | RF-3, RF-4 |
| **El objeto del proceso**: su tubería y «módulo:función» del inicializador y del trabajo; el hijo dice «hola», recibe los `initargs` por su tubería, los lee y dice «listo» | Un fichero temporal con el proyecto: queda en disco si el programa muere | RF-7 |
| **Un hilo creador** con `one_blas_thread` (con cuenta de usuarios) y la memoria mirada antes de cada proceso; abandonado a los 30 s de una creación, con `CancelSynchronousIo` | Crear en el hilo del cálculo: no se puede interrumpir | RF-1 a RF-4 |
| **`notice` / `notices_to`** en `core/project/compute.py`; `Alone` en el motor; `NoticeRelay` en la ventana | Ampliar `progress` a tres argumentos: cambia una firma que usan la API, los lotes, la automatización y OGR-GUI | RF-5 |

Tests: `test_processes.py` (memoria, hilos, tamaño de lo escrito al crear, los cuatro fallos provocados con
`_process_faults.py`, la creación parada, «Cancelar» durante ella, procesos que no se cierran, el aviso del tiempo),
`test_calculation_notice.py` (la línea del diálogo, en español, y la ventana principal que la oye),
`test_parent_watch.py` (el hijo instala el vigilante lo primero), `test_i18n.py` (los mensajes y los motivos).

## Cambio (2) del 2026-12-18 (decisión 46 de la spec; R01-02 de la Revisión 01)

Sin cambio de formato. La API gana `segment` en `probabilistic_sample`. El plan completo, con sus alternativas
descartadas, está con el R01-02 en la carpeta de la revisión (fuera del repositorio, porque nombra el programa de
referencia); aquí, lo que queda en el código.

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **`scaling.place`** junto a `scale_perimeter` (`core/wedges/scaling.py`): `_Placing` con los 30 centros (rayos de `_Curved`, a 1e-3 en log s), las rectas de los vértices (una familia de un parámetro que `_Curved.solve` resuelve con su `points`), un afinado y la del determinista (`Scaled.position`); las candidatas, medidas otra vez con `_Exact`; `_place_flat` para una cara plana | Meterlo en `scale_perimeter`: el determinista pagaría la búsqueda | RF-12 |
| **`compute_wedges(positions=True)`**: `_perimeter_shapes(placed=...)` añade las colocadas (`_Shape.placed_on`, `extra`), recortadas como la del determinista; un solo `_equilibrium` para todas; `WedgeSet.positions`, `Wedge.placed_on`; `wedges_on_segment` | Un cálculo aparte para el probabilístico: duplicaría agua, tensiones, sostenimiento y filtros | RF-12 |
| **El motor**: `compute_sample` pide las colocadas con la casilla; `_extract` cuenta, de una cuña con colocadas, cada una en sus `placed_on` | Pedirlas siempre: el coste sin la casilla | RF-12, RF-13 |
| **El dato más desfavorable** (decisión 46, punto 14, de la propietaria): `place` da todas las posiciones buscadas (sin podar las rectas de los vértices), medidas sobre la cuña dada, cada una con los tramos en que se apoya; en una cara plana, también los 30 centros si actúan sostenimiento, agua o tensiones (`_varies`); `_extract` toma el máximo o el mínimo de la decisión 21; `wedges_on_segment(datum)` y `probabilistic_sample(datum)` enseñan la posición que da el dato; `PLACEMENT` 2 | La mayor cuña de cada tramo (lo de antes): en un 14 % de las muestras del tutorial de sostenimiento daba menos presión que otra posición | RF-12, RF-13, RF-16 |
| **`probabilistic_sample(segment)`** y `pick_sample(sample, segment)` en la ventana; la línea bajo la casilla en «Sampling»; `analysis.PLACEMENT` en la huella con la casilla | Guardar el tramo en el estado de la API: dejaría de ser de solo lectura | RF-12, RF-16 |

Tests: `test_scaling_positions.py` (los 45 pesos de la referencia con 30 centros a ±1,5 % y en continuo iguales o
mayores, una rejilla de 481 centros que no halla nada mayor, los límites, una cara plana de tres tramos, el determinista
igual, los bulones de cada colocada, `wedges_on_segment`), `test_probabilistic_engine.py` (RF-12 reescrito, la huella),
`test_api_probabilistic.py` y `test_probabilistic_window.py` (el tramo elegido; la línea del diálogo).

## Cambio del 2026-12-21 (decisión 49 de la spec; R01-25 de la Revisión 01)

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **El desfase no se toca** (`variables.py`); lo comprueba la revisión con las mismas entradas que la referencia, muestra a muestra, en sus tres corridas del tutorial de sostenimiento probabilístico | Medir solo la media con muestras propias: no separa el desfase de la colocación | RF-7 |
| **`StatisticsDialog.offset_note`**: `QLabel` con ajuste de línea y el color `warning` del tema bajo la casilla; `show_offset_note` la enseña con la casilla desmarcada y `support.patterns` no vacío, al abrir, al cambiar la casilla y con `QEvent.WindowActivate` | En el *tooltip* (no se lee) o siempre visible (falsa sin mallas de perímetro); escuchar cada cambio del proyecto (el diálogo no escucha a la ventana) | RF-7 |
| **`random_bolt_offset` en `api/catalog.py`** con lo mismo; `test_automation_adoption._as_before` lo admite comprobando el principio | Dejar el texto: un agente no vería el aviso | RF-7 |

Tests: `test_probabilistic_window.py::test_decision49_rf7_…`, `test_automation_adoption.py`, `test_i18n.py`.

## Riesgos

- **Tiempo de cálculo**: ~150 ms por muestra del Tutorial 07; con varios procesos, 1000 muestras en ~20 s aquí, más en
  máquinas de pocos núcleos. Mejora posible: el equilibrio de un bloque de muestras en un lote de OGR-CoreBlock
  (`block_equilibrium` admite parámetros por caso) y un `block` más rápido en OGR-CoreBlock (se pediría).
- **Procesos en Windows** (spawn): el arranque importa numpy, scipy y OGR-CoreBlock (~3 s); el proyecto viaja escrito
  (los `MappingProxyType` no se serializan). Si el grupo no arranca (entorno sin `multiprocessing`), se calcula en el
  mismo proceso y se dice. Desde el cambio del 2026-12-18, el proyecto viaja por la tubería propia de cada proceso, no
  en su objeto (decisión 45).
- **Tamaño del fichero**: el resultado con 10 000 muestras y 17 tramos son ~700 000 números (~15 MB de JSON con
  sangría); con 1000, ~1,5 MB.
- **matplotlib en la ventana**: el tema oscuro se aplica a la figura; los textos pasan por `tr()`.
