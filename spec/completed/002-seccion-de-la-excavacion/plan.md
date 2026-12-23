# Plan 002 — Sección de la excavación

Sin código. Cada apartado dice qué RF cubre. Spec aprobada el 2026-12-08, reevaluada ese día (la
propietaria pidió seguir con plan, tareas e implementación hasta completarla).

**Paso 0, dependencias (regla 10).** I-001 está en `spec/completed/` y «Hecho» en el roadmap
(2026-12-08). No hay blandas. «Última reevaluación»: 2026-12-08, sin cambios de dependencias
después.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **La geometría 2D se escribe aquí**, en `core/section/`, sin Qt: área, perímetro, centroide, orientación, forma canónica, autointersecciones, proyección sobre un tramo, simplificar, limpiar, círculos, arcos y plantillas. Funciones puras sobre tuplas de puntos, con NumPy donde hay bucles cuadráticos. | Pedirla a OGR-CoreBlock: solo la usa este programa (la geometría de OGR SupraBlock no se dibuja en 2D), así que no es «común» (principio 1). Shapely: dependencia nueva para lo que son cuarenta líneas, y no da la numeración ni el «tocarse en un vértice» como cruce. | RF-1, RF-8, RF-9, RF-16–RF-22, RF-31, RF-34 |
| **Cálculos relativos al centro del rectángulo de la sección.** Cada función resta el centro antes de los productos cruzados y lo suma al devolver puntos; las tolerancias son relativas a la diagonal. | Coordenadas absolutas: con UTM (10⁶ m) el producto cruzado pierde seis cifras y una sección de 10 m daría cruces falsos. | RF-2, RF-21, casos límite |
| **Forma canónica al aceptar**: quitar repetidos consecutivos (1e-9 de la diagonal), comprobar (≥ 3 vértices, área no nula, sin cruces ni contactos, ≤ 2000), girar a antihoraria y empezar por el vértice de menor (X, Y). Lo guardado ya está numerado: el vértice n es el n-ésimo del fichero. | Guardar el orden del usuario y numerar al leer: dos órdenes distintos (el de la tabla y el de los tramos) para la misma sección. | RF-18–RF-20, RF-22, RF-34 |
| **Comprobar es una función que devuelve el motivo**: un resultado con la sección canónica, las notas (repetidos quitados, más de 400, riesgo numérico) y, si no vale, el mensaje y los puntos de cruce. Poner una sección que no vale levanta un `SectionError` (un `ProjectError` con sus cruces) y el proyecto no cambia. | Excepciones distintas por motivo: la ventana y la API tendrían que conocerlas todas. | RF-18, RF-19, RF-21, RF-34 |
| **Sección como parte registrada del modelo** (`section`, desde la versión 2 del formato): un valor inmutable con los vértices, o `None` sin sección. El fichero sube a la versión 2 con su conversión desde la 1 (la sección que falta toma la de por defecto) y su ejemplo en `tests/data/`. | Un campo suelto del proyecto: se saltaría la lectura con ruta y la huella. | RF-32, RF-37 |
| **Operaciones de la API** en `api/ops/section.py` y `api/ops/dxf.py`; cada edición es un paso con nombre del historial y recalcula como las de la 001. La ventana nunca toca el modelo. | Que la vista edite los vértices: dos caminos (spec 001, RF-35). | RF-11–RF-17, RF-26–RF-30, RF-36 |
| **Plantillas en el núcleo** (`core/section/templates.py`): circular, herradura y baúl, con el número de segmentos de la circunferencia completa; un arco de barrido θ toma ⌈n·θ/2π⌉. La sección por defecto es la circular de R = 5 m, centro (0, 0), 40 segmentos. | Plantillas como ficheros de ejemplo: no se cambian las dimensiones sin dibujar. | RF-31, RF-32 |
| **DXF propio** (`core/section/dxf.py`, decisión de la propietaria): lector de pares código/valor del DXF ASCII con LINE, LWPOLYLINE, POLYLINE/VERTEX/SEQEND (abombamientos, bandera de cerrada, 3D de cota constante), ARC y CIRCLE; lo demás se cuenta por tipo. Arcos y abombamientos con 40 segmentos por circunferencia. Encadena extremos que coinciden dentro de la tolerancia; cada cadena cerrada es un contorno; si no hay ninguno, el hueco es el de los extremos de la cadena más larga. Escribe R12 (AC1009) con `POLYLINE` cerrada en la capa `SECTION`, con 17 cifras significativas. | ezdxf (dependencia nueva) o una pieza común (esperaría una etiqueta): descartadas por la propietaria. LWPOLYLINE al escribir: no existe en R12, que lee cualquier programa. | RF-26–RF-30 |
| **Unidad del DXF**: la del diálogo (m, cm, mm, ft, in), propuesta desde `$INSUNITS`; el lector devuelve metros. | Fiarse de `$INSUNITS`: falta o está mal en muchos ficheros. | RF-27 |
| **Tabla de coordenadas** en el núcleo para leer y escribir texto (`core/section/coordinates.py`): separadores coma, punto y coma, tabulador o espacios; coma decimal solo con punto y coma o tabulador; una primera línea que no son números es una cabecera; una línea mala se dice con su número. El diálogo convierte entre la unidad del proyecto y la interna. | Las funciones de pegar de `ogr_coreblock.ui.editors.model`: no aceptan espacios como separador, que pide la spec, y están en la capa de interfaz. | RF-6, RF-7 |
| **La vista de la sección es un `QWidget` pintado con `QPainter`** (`gui/section_view.py`), con Y hacia arriba, zoom en torno al cursor, desplazamiento con el botón central, «Encuadrar todo» y límites de vista; es la zona central de la ventana hasta que la 011 traiga el selector. | `QGraphicsView`: escena e ítems que sincronizar con el modelo en cada cambio, para dibujar un polígono. VTK: es para 3D (011). | RF-35, RF-25, RF-19 |
| **Órdenes de dibujo como máquinas de estados** (`gui/section_commands.py`), sin pintar ni leer el ratón: `point`, `option(letra)`, `finish` (Intro), `cancel` (Escape), su indicación y su referencia. La vista y la entrada X,Y solo les pasan puntos; los tests las mueven sin ratón. | Lógica dentro de los eventos del ratón: no se prueba sin simular clics, y la entrada X,Y y el ratón irían por dos caminos. | RF-3–RF-9, RF-12–RF-14 |
| **Letras de opción**: acciones del menú «Geometría» con su letra como atajo de ventana (U, C, T, I, A), habilitadas solo con una orden que las admite; un filtro sobre la entrada X,Y de OGR-GUI toma la letra seguida de Intro, y un Intro vacío termina la orden. Escape es la acción «Cancelar orden». La indicación va en un hueco de la barra de estado (`status_slot("command")`). | Una línea de órdenes propia: OGR-GUI ya tiene la entrada X,Y y la suite no debe tener dos. Pedirle a OGR-GUI letras en su entrada: bloquea la spec por una mejora que se puede hacer desde fuera con un filtro. | RF-3–RF-9 |
| **La ventana usa `OgrStatusBar`** (una `ElidingStatusBar` con SNAP, GRID, ORTHO, OSNAP, coordenadas y X,Y). Los indicadores son la única fuente de verdad: las acciones de «Ver» (Mayús+F9, F8, F3; GRID sin tecla) los conmutan y los indicadores mueven el motor de enganches de OGR-GUI (`SnapEngine`). | La barra de dibujo dentro de la vista (plan 001): dos barras de estado. Estado duplicado en acciones e indicadores: se desincronizan (lo que OGR Slip2D evita así). | RF-24, RF-35 |
| **Rejilla**: separación automática (1, 2 o 5 × 10ᵏ con al menos 40 px) o dada, puntos o líneas, color del tema o elegido, oculta si la separación queda por debajo de 4 px. Son preferencias del usuario (`ogr_ui.Preferences`, clave `grid`), no del proyecto. | En el proyecto: no cambian el resultado y marcarían el proyecto como modificado. | RF-23 |
| **Añadir vértices proyecta sobre el tramo más cercano** y cada punto es un paso; **mover** es base y destino en un paso; **borrar** es un paso; una edición que dejaría una sección inválida se rechaza con el motivo. | Añadir el punto tal cual: cambia la forma sin que el usuario lo pida. | RF-12–RF-14 |
| **Diálogos no modales o abiertos con `open()`**, nunca con `exec()`, con `ValueBox` de OGR-CoreBlock (unidad al lado, selecciona al entrar, valida en línea) y tamaño con `open_at_content_size`. Preguntas de ficheros por `gui.questions` (sustituibles en los tests). | `QDoubleSpinBox`: sigue la configuración regional de la máquina (OGR-GUI, decisión del 2026-11-28). | UX, RF-6, RF-8, RF-9, RF-16, RF-17, RF-23, RF-25, RF-26, RF-31 |

## Capas y archivos

Respetando `core → api → {gui, mcp_server}`; `core` no importa Qt, VTK, `ogr_ui` ni
`ogr_coreblock.units`.

- `ogr_infrablock/core/section/`:
  - `geometry.py`: medidas, forma canónica, cruces, proyección, simplificar, limpiar, círculo, arcos.
    RF-8, RF-9, RF-12, RF-16–RF-22, RF-34.
  - `templates.py`: las tres plantillas y la sección por defecto. RF-31, RF-32.
  - `model.py`: el valor `Section`, la comprobación (`check`) y la parte `section` del modelo
    registrada (lectura con ruta, escritura, huella). RF-18–RF-22, RF-34, RF-37.
  - `coordinates.py`: leer y escribir la tabla en texto. RF-6, RF-7.
  - `dxf.py`: leer, encadenar, contornos, hueco y escribir. RF-26–RF-30.
- `ogr_infrablock/core/messages.py`: las plantillas `section.*` y `dxf.*`.
- `ogr_infrablock/core/project/model.py`: importa `core.section.model` para registrarla;
  `fileformat.py`: versión 2 y su conversión desde la 1. RF-37.
- `ogr_infrablock/api/ops/section.py`: `section_get`, `section_set`, `section_template`,
  `section_delete`, `section_check`, `section_add_vertex`, `section_move_vertices`,
  `section_delete_vertices`, `section_simplify`, `section_cleanup`, y los nombres de sus pasos.
  `api/ops/dxf.py`: `dxf_read`, `dxf_import`, `dxf_export`. Las dos en `OPERATIONS`. RF-36.
- `ogr_infrablock/gui/`:
  - `section_view.py`: la vista (transformación, pintado, ratón, rueda, rejilla, enganches,
    marcas de cruce, ventana de selección). RF-19, RF-23–RF-25, RF-35.
  - `section_commands.py`: dibujar, círculo, arco, añadir, elegir, mover y borrar vértices. RF-3–RF-9,
    RF-12–RF-14.
  - `section_dialogs.py`: plantilla, círculo, arco, simplificar, limpiar, límites de vista y rejilla.
    RF-8, RF-9, RF-16, RF-17, RF-23, RF-25, RF-31.
  - `coordinate_table.py`: el diálogo de la tabla. RF-6, RF-7.
  - `dxf_dialog.py`: vista previa y elección del contorno. RF-26–RF-29.
  - `actions.py` (menú «Geometría» y las de «Archivo» y «Ver»), `main_window.py` (vista central,
    `OgrStatusBar`, órdenes, letras, puertas), `inventory.py`, `questions.py` (ficheros DXF y de
    texto). RF-3, RF-11, RF-15, RF-24, RF-33, RF-36.
- `ogr_infrablock/i18n/es_section.py`: los textos de esta spec; `es_messages.py`: las plantillas
  nuevas.
- `tests/`: `test_section_geometry.py`, `test_section_model.py`, `test_section_templates.py`,
  `test_coordinates.py`, `test_dxf.py`, `test_api_section.py`, `test_section_view.py`,
  `test_section_commands.py`, `test_section_dialogs.py`, `test_section_window.py`,
  `test_section_timing.py`; `data/format_v2.ogrib`.

## Modelo de datos

Fichero, versión 2:

```
"model": {
  "settings": {"analyses": {}},
  "section": {"vertices": [[-5.0, 6.123233995736766e-16], [-4.938441702975689, -0.7821723252011543], …]}
}
```

- `section` es `null` en un proyecto sin sección. Cada vértice es `[x, y]` en metros, en la forma
  canónica (antihoraria, empezando por el de menor X e Y), dos números finitos. Al leer se comprueba
  como al poner (RF-18–RF-22): un fichero con una sección que se corta se rechaza nombrando
  `model.section.vertices`.
- Conversión 1 → 2: añade la sección por defecto (RF-32), como dice la regla de la 001 para la sección
  que falta. `tests/data/format_v1.ogrib` sigue abriéndose (convertido) y `format_v2.ogrib` es el
  nuevo ejemplo de ida y vuelta byte a byte.
- La sección entra entera en las dos huellas: cambia el resultado.
- DXF exportado: cabecera mínima R12 (`$ACADVER AC1009`, `$INSUNITS` 6 = metros), tabla de capas con
  `SECTION`, y la sección como `POLYLINE` 2D cerrada (bandera 70 = 1) con sus `VERTEX` y `SEQEND`.
- Texto de la tabla exportado: `X (m),Y (m)` y una fila por vértice, coma entre columnas, punto
  decimal, en la unidad del proyecto.

## Validación numérica

- **Polígono regular** (solución cerrada): círculo de R = 5 con 40 segmentos: área ½·n·R²·sen(2π/n) y
  perímetro 2·n·R·sen(π/n), error relativo < 1e-12 (RNF). También con centro en (6·10⁵, 4·10⁶) (UTM):
  mismo error, por los cálculos relativos al centro.
- **Arcos** (geometría elemental): los vértices de un arco por tres puntos, por centro y ángulo y por
  final y radio están a la distancia R del centro (< 1e-12 relativo) y el primero y el último son los
  dados.
- **Herradura y baúl**: área analítica (segmento circular + rectángulo; semicírculo + rectángulo)
  frente al polígono con n → grande (convergencia como el polígono inscrito, error < 1e-3 con 400
  segmentos) y anchura de solera 2·√(R² − h²) exacta.
- **Tutorial 01 del programa de referencia** (contraste externo, RNF): sus 17 vértices, transcritos
  como números a `tests/` (fichero privado `../Referencias/Ejemplos/…/Tutorial 01 Quick Start`), se
  teclean en la tabla y se escriben y leen por DXF; los vértices guardados son los mismos (< 1e-9 m)
  y empiezan por (264,5; 303) en sentido antihorario.
- **DXF de su Tutorial 04**: el test lo lee de `../Referencias/` y da un contorno cerrado; si la
  carpeta no está (CI), se salta diciendo por qué (no se copia material de terceros al repositorio).
- **Ida y vuelta DXF** (identidad): exportar y leer da los mismos vértices, < 1e-9 m.
- **Cruces** (casos construidos): una pajarita cruza en el punto calculado a mano; un ocho que se
  toca en un vértice se rechaza; un polígono de 400 vértices válido no da falsos cruces.

## Estrategia de tests

Runner propio, sin pytest; ventana con `QT_QPA_PLATFORM=offscreen`; diálogos con `open()` y
aceptados por el test; preguntas de ficheros sustituidas (`_gui.answers`).

- **Núcleo** (sin Qt): geometría, plantillas, comprobación, tabla en texto, DXF (lectura de LINE,
  LWPOLYLINE con abombamiento, POLYLINE antigua, ARC, CIRCLE, 3D de cota constante, unidades,
  entidades no leídas, binario rechazado, varios contornos, hueco), fichero v2 y conversión.
- **API**: cada operación, sus pasos con nombre, rechazo sin cambiar el proyecto, `SectionError` con
  cruces, proyecto sin sección, recalculado con análisis de prueba (`_fakes`).
- **Órdenes** (sin ratón): dibujar y cerrar por letra, por clic en el primer vértice y por tabla;
  deshacer vértice; círculo con las dos definiciones y las dos conversiones; arco con los tres
  métodos; añadir, mover (cuatro formas) y borrar vértices; Escape.
- **Vista**: transformación ida y vuelta, rueda en torno al cursor, encuadrar, límites de vista, la
  rejilla se oculta bajo 4 px y su estilo, separación y color cambian lo pintado, enganche a vértice,
  a tramo, a la rejilla, ortogonal, marcas de cruce.
- **Ventana**: menú «Geometría» y acciones en el orden del plan, motivos de lo gris (sin sección,
  sin orden), letras y X,Y con Intro, Mayús+F9/F8/F3 con el indicador, F9 sigue calculando,
  coordenadas del cursor en pies con unidades imperiales, plantilla y DXF de punta a punta, la misma
  edición por la ventana y por la API, inventario.
- **Idioma y tema**: `test_i18n` declara las claves nuevas (pasos, plantillas, letras); captura de la
  vista y de cada diálogo en los dos idiomas y temas a 1366×768 en la validación.
- **Rendimiento** (`TIMED`): mover un vértice de una sección de 400 vértices por la ventana (API y
  redibujo) en menos de 400 ms.
- **Regla 7**: tolerancias, segmentos, rejilla, enganches, unidad del DXF, tolerancia de unión.

**UX**: B1 (RF-32), B2 (cada operación recalcula y la vista se redibuja en `refresh`), B6 (puertas de
`actions.gate` con «No hay sección…» y «Solo mientras se dibuja…»), B7 (todo en menús, letras como
atajos, buscador), B8 (`ValueBox`; entrada X,Y de OGR-GUI; Escape cancela solo la orden), B9
(sustituir y borrar sin preguntar, se deshace), B12 (unidad de longitud del proyecto en la tabla, los
diálogos y las coordenadas).

Textos nuevos en `i18n/es_section.py` y `i18n/es_messages.py`.

## Cambio del 2026-12-23 (Revisión 01, R01-35): guías (RF-38, RF-39; decisiones 35 a 37)

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| Una operación propia, `dxf_guides` (`api/ops/dxf.py`) | Un destino más de `dxf_import`: toma una pieza y su contrato está congelado | RF-38 |
| Los enganches se filtran cerca del cursor con NumPy (`SectionView.guide_shape`) | Dar todas al motor en cada movimiento del ratón: se nota con miles de vértices | RF-39 |
| Unir por una tabla de extremos (`core/section/dxf.py`) | Limitar el número de líneas: el dibujo complejo es el que se calca | RF-27 |

## Riesgos

- **Tamaño de la spec.** Unos 37 RF con dibujo interactivo: muchas tareas. Se ordenan para que cada una
  deje la suite en verde y algo usable (núcleo, API, vista, órdenes, diálogos).
- **Atajos de una letra.** Un atajo de ventana «U» no debe dispararse al escribir en un campo: Qt da
  la tecla al campo de texto que tiene el foco (anulación de atajos de `QLineEdit`); se prueba con el
  foco en la entrada X,Y y en un campo de un diálogo.
- **Escape como atajo de ventana** puede quitarle Escape a un editor de la ventana: solo está
  habilitado con una orden en curso.
- **Rendimiento con 2000 vértices**: cruces con NumPy por tramo (n pasos de O(n)); se mide con 400
  (RNF) y se comprueba que 2000 no pasa de un segundo.
- **DXF del mundo real**: el lector propio no lee DXF binario ni bloques; lo dice. Si la propietaria
  lo necesita, se reabre la decisión (ezdxf).
- **El selector de vistas (011)** pondrá esta vista dentro de su área; la vista no depende de ser la
  central para que eso sea un cambio pequeño.
