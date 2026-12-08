# Plan 003 — Eje de la excavación y modo de análisis

Sin código. Cada apartado dice qué RF cubre. Spec aprobada el 2026-12-08, reevaluada ese día (la
propietaria pidió seguir con plan, tareas e implementación hasta completarla).

**Paso 0, dependencias (regla 10).** C-002 «Hecho» y etiqueta fijada `v0.1.1` (≥ `v0.1.0`); I-002 en
`spec/completed/` y «Hecho». C-009 y C-016c pasan a duras por decisión de la propietaria
(2026-12-08) y su código está en la `v0.1.1`. Blandas C-006, C-007 y C-013: su código está en la
`v0.1.1`; aquí solo se usan para probar las funciones (regla 7), la 005 las usa de verdad.
«Última reevaluación»: 2026-12-08, sin cambios de dependencias después.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **Dos partes registradas del modelo**: `analysis` (modo, cuñas de frente, FS de diseño, norma elegida y normas del usuario) y `excavation` (trend, plunge, longitud, pesos específicos, sismo, tamaño mínimo). Valores inmutables (`dataclass(frozen=True)`), lectura con ruta (`model.excavation.seismic.coefficient`). | Una sola parte: «Hacer de estos los valores por defecto» guarda partes enteras (spec 001, `user_defaults_of`) y guardaría el eje, que no es un ajuste (decisión 8 de la 001). Campos sueltos en `settings` de la 001: mezclaría specs en una parte. | RF-1, RF-7, RF-12, RF-14, RF-16–RF-20, RF-23, RF-27, RF-28 |
| **El plunge del túnel se guarda aparte del modo**; el eje que usa el cálculo es `axis_of(project)`: (trend, 90) en pozo, (trend, plunge) en túnel. Fijar el plunge en modo pozo se rechaza con el motivo. | Escribir 90 en el plunge al pasar a pozo: pierde el del túnel (decisión 9). | RF-8 |
| **Los ejes son los de OGR-CoreBlock** (`orientation.local_axes`) y los puntos de la sección van al global con `points_to_global` y origen (0, 0, 0). | Escribir la matriz aquí: duplicaría C-002 (principio «lo común se pide»). | RF-2, RF-3 |
| **Funciones de cálculo en `core/excavation/calculation.py`**, puras, que devuelven lo que toman las funciones de OGR-CoreBlock: argumentos del equilibrio (peso de cálculo, coeficiente sísmico de cálculo, dirección, FS de diseño), propiedades de junta de cálculo, fuerza de agua de cálculo, límite de extensión y su dirección, peso específico del agua y motivo de tamaño mínimo. | Que la 005 lea los datos y monte ella los argumentos: el ajuste no movería ningún número en esta spec (regla 7) y cada spec que calcula repetiría la traducción (005, 012, 013). | RF-13, RF-16–RF-21, RF-24 |
| **Sismo**: «deslizamiento» da k y dirección `None` (OGR-CoreBlock toma la de movimiento); tres coeficientes dan k = |k⃗| y d = k⃗/|k⃗| (locales con X, Y, Z del eje; Norte, Este, Abajo como (E, N, −Abajo)); trend/plunge con `line_vector`. Apagado o k = 0: k = 0. | Pasar la fuerza como activa (`active`): en «deslizamiento» la dirección depende del modo, que solo el núcleo conoce. | RF-19, RF-20 |
| **Nombres en `core/excavation/naming.py`**: claves inglesas (texto de la interfaz, `Term`) de seis sectores de 60° o de ocho rumbos de 45°, con el ángulo empezando en el límite; plunge ≥ 70 por el rumbo global; frentes por el lado de Z. | Nombres traducidos en el núcleo: el núcleo no conoce idiomas (principio 5). | RF-9–RF-11 |
| **Norma guardada por nombre, si es predefinida, y sus quince coeficientes**; las del usuario en una lista. En la huella del modelo solo entran los coeficientes de la elegida. La página usa `DesignStandardEditor` de OGR-CoreBlock (C-016c). | Guardar solo el nombre: un cambio de coeficientes del núcleo cambiaría resultados sin aviso (aviso de C-009 en la 001, decisión 42). | RF-23, RF-24, RF-27 |
| **Huella de cada parte sin lo que no actúa**: longitud desmarcada, sismo apagado o nulo, tamaño mínimo apagado, normas del usuario no elegidas, nombre de la norma. | Huella del valor escrito entero: cambiar un dato apagado dejaría desfasados los resultados. | RF-27 |
| **Formato 3** con la conversión 2 → 3 (las dos partes con sus valores por defecto) y `tests/data/format_v3.ogrib`. | — (regla de la 001: cada parte sube la versión). | RF-27 |
| **API**: `excavation_get` y `excavation_set` (cambios parciales, sismo y tamaño mínimo como diccionarios parciales) en `api/ops/excavation.py`; `settings_get`/`settings_set` de la 001 aceptan `mode`, `end_wedges`, `design_fs`, `design_standard` (nombre) y `standards` (las del usuario) en el mismo paso «Project settings». | Una operación por campo: cada cambio del diálogo sería un paso; la 001 pide un paso por diálogo aceptado. | RF-4, RF-26 |
| **Panel del eje** (`gui/axis_panel.py`): un `QDockWidget` a la derecha con dos `ValueBox` en grados; las flechas y Arriba/Abajo dan 1°, con Mayús 10° (se reescribe `stepBy`); el trend admite −360 a 720 y se muestra normalizado tras aplicarse; el plunge 0–90 dice en línea por qué no vale. Cada paso y cada valor escrito (al salir del campo o con Intro) es un paso del historial «Tunnel axis». En pozo el plunge se deshabilita con «Vertical shaft: the plunge is 90°» al lado. «Ver → Panel del eje» lo muestra y oculta. | Esperar al panel lateral de la 011: B3 pide el eje siempre a mano y la 011 depende de la 005. | RF-4–RF-6, RF-8 |
| **«Datos de entrada...»** (`gui/input_data.py`, Ctrl+D, menú «Análisis»): `QTabWidget` con la pestaña «General»; casillas que habilitan sus campos; desplegable de la dirección sísmica (texto traducido, clave en `itemData`) que muestra un campo o tres; abierto con `open()`; Aceptar en gris con el motivo; un paso «Input data». | Un diálogo por grupo: el programa de referencia los junta y la 004 añadirá sus pestañas. | RF-25 |
| **Páginas de ajustes** «Excavation» (modo y cuñas de frente) y «Design» (FS de diseño, nota de sobrediseño y editor de normas), en `PAGES` de la 001; «Restaurar los de fábrica» también las pone; «Hacer de estos los valores por defecto» guarda la parte `analysis`. | — | RF-7, RF-14, RF-16, RF-23, RF-24, RF-28 |

## Capas y archivos

Respetando `core → api → {gui, mcp_server}`; `core` no importa Qt, `ogr_ui` ni `ogr_coreblock.units`
(sí `ogr_coreblock.orientation`, `mechanics`, `design`, `geometry` y `water`).

- `ogr_infrablock/core/excavation/` (nuevo):
  - `model.py`: `AnalysisOptions`, `Excavation`, `Seismic`, `MinimumSize`, sus partes registradas,
    valores por defecto, lectura con ruta, escritura y huella; `axis_of(project)`. RF-1, RF-7, RF-8,
    RF-12, RF-14, RF-16–RF-20, RF-23, RF-27.
  - `frame.py`: ejes del proyecto y puntos de la sección al global. RF-2, RF-3.
  - `naming.py`: sectores, rumbos y frentes. RF-9–RF-11.
  - `calculation.py`: las funciones de la decisión 4. RF-13, RF-16–RF-21, RF-24.
- `ogr_infrablock/core/project/model.py`: registra las dos partes. `fileformat.py`: versión 3.
- `ogr_infrablock/core/messages.py`: mensajes `excavation.*`, `standard.*`, `wedge.*`, `field.between`.
- `ogr_infrablock/api/ops/excavation.py` (nuevo) y `settings.py`, `__init__.py`. RF-26.
- `ogr_infrablock/gui/axis_panel.py`, `gui/input_data.py`, `gui/excavation_window.py` (mezcla de la
  ventana, como `section_window.py`), `gui/project_settings.py` (dos páginas), `gui/actions.py`,
  `gui/inventory.py`, `gui/main_window.py`, `gui/app.py` (valores por defecto). RF-4–RF-8, RF-14,
  RF-16, RF-23–RF-25, RF-28.
- `ogr_infrablock/i18n/es_excavation.py` (nuevo).
- Specs 005 y 011: se anota lo que reciben (decisiones 1, 11 y 16 de la reevaluación).

## Modelo de datos

Versión 3 del formato. Dos partes nuevas tras `section` (valores internos: grados, m, kN, kN/m³):

```
"analysis": {"mode": "tunnel", "end_wedges": true, "design_fs": 1.0,
             "design_standard": {"name": "none", "predefined": true, "factors": [1.0, … 15]},
             "standards": [{"name": "Mine", "factors": [ … 15]}]},
"excavation": {"trend": 0.0, "plunge": 0.0,
               "length": {"on": false, "value": 50.0},
               "unit_weight": {"rock": 27.0, "water": 9.81},
               "seismic": {"on": false, "direction": "sliding", "coefficient": 0.0,
                           "local": [0.0, 0.0, 0.0], "north_east_down": [0.0, 0.0, 0.0],
                           "trend": 0.0, "plunge": 0.0},
               "minimum_size": {"on": false, "weight": 1.0, "apex_angle": 0.0}}
```

`mode` ∈ {tunnel, shaft}; `direction` ∈ {sliding, local, north_east_down, trend_plunge}. Una norma
predefinida se lee por su clave (`none`, `eurocode_7_*`) con los coeficientes del fichero; una del
usuario no puede llamarse como una predefinida ni repetirse. El trend se guarda normalizado. La
conversión 2 → 3 añade las dos partes con sus valores por defecto; los ficheros v1 y v2 siguen
abriendo.

## Validación numérica

| Qué | Referencia externa | Tolerancia |
|---|---|---|
| Ejes y puntos al global | Manual de teoría del programa de referencia, §7 (trend N: x E, y arriba, z S); su ayuda «Tunnel Axis Orientation» (Y hacia el trend en rampas y pozos); fórmula de RF-2 en una rampa de 15° | 1e-12 |
| Nombres | Tabla de sectores de la ayuda «Wedge Naming» y sus límites; rumbos de 45° | exacto en el límite, ±1e-9° |
| Sismo | Analítica de la spec (FS = (R_φ(1+k) + cA)/(D(1+k)); sin cohesión, igual) sobre `block_equilibrium` con un bloque de una cara, con las cuatro formas de dirección | 1e-9 relativa |
| Norma | Deslizamiento plano con EN 1997-1:2004, anejo A (Frank et al. 2004): sin norma, DA1-C2 (γc′ = γφ′ = 1,25) y DA2 (γG = 1,35, γRe = 1,1) | 1e-9 relativa |
| FS de diseño | La presión necesaria lleva el FS al de diseño (definición de la spec 006 de OGR-CoreBlock: con ella aplicada, FS = FS de diseño) | 1e-9 relativa |
| Longitud | Homotecia de OGR-CoreBlock 013: un tetraedro de caras por el centro limitado en extensión a L queda con extensión L | 1e-9 relativa |
| Peso del agua | Hidrostática p = γw·(h − z) (OGR-CoreBlock 007) | 1e-12 relativa |
| Peso de la roca | W = γ·V | exacto |

## Estrategia de tests

- Núcleo (sin Qt): `test_excavation_model.py` (valores por defecto, lectura con ruta, huella, versión
  3 y conversión), `test_excavation_frame.py`, `test_excavation_naming.py`,
  `test_excavation_calculation.py` (cada fila de la tabla de validación).
- API: `test_api_excavation.py` (leer, fijar, pasos, rechazos sin cambio, recálculo con un análisis de
  prueba, ajustes en un paso, pozo y plunge).
- Ventana (offscreen): `test_axis_panel.py` (flechas, Mayús, trend normalizado, plunge fuera de rango,
  pozo deshabilitado con motivo, recálculo), `test_input_data.py` (Ctrl+D, un paso, Aceptar en gris),
  `test_project_settings.py` (páginas nuevas, fábrica, valores por defecto con la norma),
  `test_excavation_timing.py` (`TIMED`, < 400 ms).
- Idioma y tema: el test de textos de la 001 cubre los nuevos (claves de `STEPS` y nombres
  declarados); captura offscreen del panel, del diálogo y de las páginas en inglés y español y en los
  dos temas a 1366×768 en la validación.

## Riesgos

- El editor de normas de OGR-CoreBlock trae su propio español al importarse: si una clave coincide con
  una de este programa con otra traducción, el test de textos lo dirá.
- El roadmap de OGR-CoreBlock dice 0.3.0 para C-009/C-016c y la `v0.1.1` ya las trae: se avisa
  (prompt en `../../Promps/`) para que corrija su columna «Versión».
- Si OGR-CoreBlock cambia los coeficientes de una norma predefinida, un proyecto guarda los suyos y el
  editor mostraría los nuevos: se documenta; no pasa con la `v0.1.1` fijada.
