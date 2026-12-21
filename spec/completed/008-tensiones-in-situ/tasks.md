# Tareas 008 — Tensiones in situ

En orden de dependencia. Cada tarea ≤ 30 min, tests primero, y se marca `[x]` al terminarla con la suite en
verde. Una tarea cada vez (la propietaria pidió el 2026-12-09 seguir hasta completar la spec).

- [x] **T1** `FieldStress` y la parte `stress` (lectura, escritura, huella, RF-5 por su ruta), formato 8 con su
  migración y `tests/data/format_v8.ogrib`; mensajes `stress.*` con su español — RF-2–RF-6 (datos), RF-9 (datos),
  RF-16 (dato), RF-21
  - Hecho cuando: `test_stress_model.py` y `test_project_file.py` (versión 8, de la 7 a la 8) en verde.
- [x] **T2** El cálculo de la sección por elementos de contorno: discretización, influencias plana y antiplana,
  solución, evaluación, σzz, cachés — RF-8, RF-9, RF-11
  - Hecho cuando: `test_stress_bem.py` (Kirsch, antiplano, σzz, convergencia, orientación, dentro, caché) en verde.
- [x] **T3** El campo de un proyecto: tensor de principales y gravitacional con la cota o la superficie del
  terreno, ejes locales, notas y por qué no se aplica — RF-4, RF-6, RF-7, RF-22
  - Hecho cuando: `test_stress_field.py` en verde.
- [x] **T4** El muestreo de las caras y el FS con tensiones en lote, con la tracción; `_reference.py` con el §9 y el
  Tutorial 05 — RF-12–RF-14
  - Hecho cuando: `test_wedges_stress.py` (manual §9 con tensor impuesto, tracción) en verde.
- [x] **T5** Las tensiones en `compute_wedges`: FS que se da, datos del que manda, «solo con tensiones», frentes,
  agua, presión necesaria sin tensiones, notas — RF-13, RF-15–RF-17, RF-23
  - Hecho cuando: `test_wedges_stress.py` (Tutorial 05 a 0,005 con 100/100 y 400/400, frentes y recortes, agua,
    notas, regla 7) en verde.
- [x] **T6** API: `stress_get`, `stress_set`, `stress_at`, `wedge_stress_get` — RF-24
  - Hecho cuando: `test_api_stress.py` en verde.
- [x] **T7** El aviso y el diálogo «Field Stress...», su acción en «Analysis» y su inventario — RF-1, RF-3–RF-6,
  RF-9, RF-16, RF-22
  - Hecho cuando: `test_stress_window.py` (aviso, diálogo, grises, OK, paso) y `test_actions.py`,
    `test_inventory.py` en verde.
- [x] **T8** Las marcas: panel, «Wedge Information» y barra de estado — RF-17, RF-18
  - Hecho cuando: `test_stress_window.py` (marcas) en verde.
- [x] **T9** Tiempos: Tutorial 05 con tensiones; cambiar una junta con la sección en caché — RNF
  - Hecho cuando: `test_stress_timing.py` en verde.
- [x] **T10** Validación final — todos los RF
  - Hecho cuando: cada RF tiene su test en verde, la lista UX de la spec está marcada y la suite entera pasa.

**Cambio del 2026-12-21** (R01-22 de la Revisión 01; decisión 28):

- [x] **T11** La presión con tensiones en forma cerrada en `stressed_equilibrium` (`exposed`, `design_fs`,
  `required_pressure`) — RF-23 (decisión 28.3)
  - Hecho cuando: con la presión dada como pasivo el FS es el de diseño a 1e-9 (con y sin bulones, y con el FS de
    caída gobernando), NaN si ninguna llega, 0 si ya llega (`test_stress_pressure.py`).
- [x] **T12** La presión dada con la casilla y sus notas (`_Governing`, `_equilibrium`, `_stress_notes`) — RF-23, RF-16
  (decisiones 28.1, 28.2, 28.5)
  - Hecho cuando: las dos variantes sin peso ni agua a 5e-3 del programa de referencia; con peso, la mayor de las dos y
    el FS con esa presión el de diseño; FS < diseño ⇒ presión > 0 con y sin la casilla; sin la casilla ninguna presión
    cambia; las notas en inglés y en español.
- [x] **T13** La huella: `STRESSED_PRESSURE` en la parte `stress` con la casilla — RF-21 (decisión 28.6)
  - Hecho cuando: un resultado con la huella de antes sale desfasado; sin la casilla, la huella de antes.
- [x] **T14** La descripción de `stressed_only` en el catálogo de la API y el test de contrato — RF-24 (decisión 28.7)
  - Hecho cuando: `test_stress_pressure.py` y `test_automation_adoption.py` en verde.
- [x] **T15** Validación del cambio — todos
  - Hecho cuando: la suite entera pasa y la tabla del cambio está escrita abajo.

RF que pasan a otras specs (decisiones 15 a 17 de la spec): RF-10 (009), RF-19 y RF-20 (011), la variabilidad
(012); la marca en el informe de RF-18 (014).

## Validación (2026-12-09)

Dependencias duras comprobadas otra vez contra la etiqueta fijada (`v0.1.2`, sin `--dev-core`): C-005 y C-006 «Hecho»
en el roadmap de OGR-CoreBlock con la versión 0.1.0; I-005, I-006 e I-007 en `spec/completed/` y «Hecho» en el
roadmap. Suite entera: **632 pasados, 0 fallos, 0 omitidos**, en paralelo y en serie (`--serial`), con los 9 de
tiempos al final. La regla 9 y la cabecera SPDX, comprobadas también sobre los ficheros nuevos aún sin versionar.

| RF | Test que lo cubre | Resultado |
|---|---|---|
| RF-1 | `test_stress_window` (el aviso antes del diálogo, su texto, «No volver a mostrar» como preferencia; sin marcar vuelve a salir) | verde |
| RF-2 | `test_stress_model` (sin usar por defecto; la huella solo con `use`), `test_stress_field` (no actúa), `test_wedges_stress` (sin la casilla, las cuñas de la 005–007, sin notas) | verde |
| RF-3, RF-4 | `test_stress_model` (tensor de principales con sus direcciones), `test_stress_field` (el campo del Tutorial 05 en los ejes del túnel y, lejos, en los globales), `test_stress_window` (diálogo: un paso que se deshace) | verde |
| RF-5 | `test_stress_model` (orden, perpendicularidad a 0,5°, hidrostático, razones, por su ruta), `test_api_stress` (rechazo sin cambiar nada), `test_stress_window` (OK gris diciendo qué falla) | verde |
| RF-6 | `test_stress_field` (σv = γ·profundidad, K_H y K_h por su trend, nulo sobre el terreno, la superficie del terreno como cota y horizontal más allá), `test_wedges_stress` (la cota y las razones mueven el FS), `test_stress_window` (grupo gris con su motivo; cota gris con superficie) | verde |
| RF-7 | `test_stress_field` (nota por encima de 5°, ninguna a 5° ni con campo constante) | verde |
| RF-8 | `test_stress_bem` (Kirsch con cortante en el plano y antiplano: < 2 % desde 1,01 radios, < 5 % en el contorno, contorno sin tracción a 1e-9; σzz con ν 0 y 0,4; lejos, el campo; dentro, nada; recorrido al revés igual) | verde |
| RF-9 | `test_stress_bem` (reparto por longitud, al menos uno por segmento; ν solo mueve σzz), `test_stress_model` (rangos), `test_stress_window` (límites en el diálogo) | verde |
| RF-10 | pasa a la 009 (decisión 15) | — |
| RF-11 | `test_stress_bem` (una factorización por contorno, una solución por campo), `test_stress_field` (cambiar una junta reusa la solución; el eje, el campo o ν la rehacen) | verde |
| RF-12 | `test_wedges_stress` (unos N triángulos que cubren cada cara, centroides en su plano), `test_api_stress` (las áreas de los triángulos suman la de cada junta) | verde |
| RF-13 | `test_wedges_stress` (ejemplo del §9 del manual: σn = 150 a 1e-9, resultante vertical, A = 1637,8, FS 0,46; el FS escala con tan φ), `test_api_stress` (la fuerza normal de cada junta es Σ σn·a) | verde |
| RF-14 | `test_wedges_stress` (tracción: se abre sin resistencia a tracción y con 100 kPa; con 200 kPa conserva su fuerza; la resistencia a tracción mueve el FS) | verde |
| RF-15 | `test_wedges_stress` (Tutorial 05 con 100/100 y con 400/400 a 0,005; los datos de la cuña son los del cálculo que manda) | verde |
| RF-16 | `test_wedges_stress` (Tutorial 05 con «solo con tensiones»: 1,337 y 0,746), `test_stress_window` (casilla al proyecto) | verde |
| RF-17 | `test_wedges_stress` (frentes sin tensiones y la nota; sin cuñas de frente, sin nota; las caras de recorte fuera del muestreo), `test_stress_window` («No field stress: end wedge») | verde |
| RF-18 | `test_stress_window` (panel, «Wedge Information» y barra de estado, en inglés y en español), `test_api_stress` (`fs_with_stress`, `fs_without_stress`, `stress_governs`) | verde (el informe, con la 014) |
| RF-19, RF-20 | pasan a la 011 (decisión 16); `wedge_stress_get` da lo que dibujará (`test_api_stress`) | — |
| RF-21 | `test_stress_model` (v8 byte a byte, v7 abierta sin tensiones; un proyecto con tensiones va y vuelve) y los de formato de las specs 001–007 | verde |
| RF-22 | `test_stress_field` (gravitacional en pozo: no actúa y lo dice), `test_wedges_stress` (sin tensiones en el resultado), `test_stress_window` (tipo gris con su motivo), `test_api_stress` (`stress_at` lo dice) | verde |
| RF-23 | `test_wedges_stress` (la presión necesaria es la sin tensiones y se dice) | verde |
| RF-24 | `test_api_stress` (leer, poner, deshacer, errores por su ruta, `stress_at` con principales y su orientación, `wedge_stress_get`) | verde |
| RNF rendimiento | `test_stress_timing` (Tutorial 05 con 200/200: cálculo completo ~0,17 s, girar el eje ~0,09 s, cambiar una junta ~0,10 s) | verde |

Validación numérica: Kirsch y la solución antiplana cerrada dentro de tolerancia con 100, 200 y 400 elementos (el
error baja; 0,5 % con 200 desde 1,01 radios); el ejemplo del §9 del manual de teoría del programa de referencia
reproducido (σn, resultante, fuerza activa y FS 0,46); su Tutorial 05 reproducido en sus ocho números a 0,005 con la
discretización de su fichero (100/100: 1,338, 0,728, 0,964 → 0,744 solo con tensiones, 1,166) y convergido
(400/400: 1,337, 0,729, 0,746, 1,166 redondeando; su tabla: 1,337, 0,729, 0,746, 1,165).

Regla 7: ν, el número de elementos, el de puntos de muestreo, «solo con tensiones», la resistencia a tracción, cada
dato del campo constante y del gravitacional mueven algún FS (`test_wedges_stress`, `test_stress_bem`). El módulo de
Young y el tipo de elemento no se piden (decisiones 3 y 4).

Lista UX, mirando capturas offscreen (`QT_QPA_FONTDIR=C:/Windows/Fonts`) en inglés con tema claro y en español con
tema oscuro, a 1366×768: la ventana con el Tutorial 05 (panel con la línea de tensiones de cada cuña, las notas y
«FS with field stress» en la barra de estado), el aviso, el diálogo «Field Stress» y «Wedge Information» con la fila
«Field Stress». Todas las casillas cumplen.

**Veredicto: completa.** La propietaria dio por buenas las decisiones de la reevaluación (1 a 27) y las capturas el
2026-12-09 y la spec pasó a `spec/completed/`.

## Cambio del 2026-12-21 (R01-22 de la Revisión 01; decisión 28)

Dependencias: las specs 001, 005, 009 y 015 en `spec/completed/` y «Hecho»; C-006 de OGR-CoreBlock en la `v0.1.19`
fijada. Nada nuevo del núcleo.

**Suite entera** (dos corridas en paralelo con la máquina ocupada): Passed 1280, Failed 1 y Passed 1279, Failed 3, todos
de tiempos (`test_scaling_timing.py` ×2, `test_views_timing.py`) y ajenos al cambio: en un árbol aparte sin él fallan
igual y con los mismos tiempos (los de las validaciones anteriores).

| RF | Evidencia | Resultado |
|---|---|---|
| RF-23 (con la casilla) | `test_stress_pressure.py`: dos variantes de la revisión sin peso ni agua contra el programa de referencia a 5e-3 (medido ≤ 1,1e-3); con peso y agua, la mayor de las dos, y con esa presión como sostenimiento pasivo el FS dado es el de diseño a 1e-6; la forma cerrada contra el equilibrio completo a 1e-9 (con bulones y con el FS de caída gobernando), 0 y NaN; las notas en inglés y en español | verde |
| RF-23 (sin la casilla) y RF-2 del cambio | `test_stress_pressure.py`: la presión de antes en las dos variantes y el tutorial de tensiones; FS < diseño ⇒ presión > 0 con y sin la casilla | verde |
| RF-21 (huella) | `test_stress_pressure.py`: un resultado guardado con la huella de antes y la casilla sale desfasado (determinista, probabilístico, barrido); sin la casilla, la huella de antes | verde |
| RF-24 (API) | `test_stress_pressure.py` (catálogo), `test_automation_adoption.py` (contrato con el texto nuevo) | verde |

Contra el programa de referencia, en la revisión (fuera del repositorio): cinco variantes de campo constante con la
casilla, la presión con tensiones sin peso ni agua a 2,3e-3 como mucho, y la forma cerrada igual que una bisección a
3,4e-13 kPa en las diez variantes con tensiones. Las otras dos con la casilla difieren por la resistencia a tracción y por
Barton-Bandis (otras specs de la revisión).
