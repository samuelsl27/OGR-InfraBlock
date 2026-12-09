# Plan 008 — Tensiones in situ

Sin código. Cada apartado dice qué RF cubre. Spec aprobada el 2026-12-09 tras la reevaluación (la propietaria
pidió seguir hasta completarla); dependencias duras comprobadas ese día (spec, «Dependencias»).

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| **El campo es una parte nueva del modelo, `stress`** (`core/stress/model.py`): `FieldStress` inmutable con `use`, `type`, `Principal` (σ1, σ2, σ3 en kPa, compresión +; trend y plunge de σ1 y σ3), `Gravitational` (cota, trend de la horizontal mayor, K_H, K_h), `poisson`, `elements`, `sample_points`, `stressed_only`. Lectura con rutas de error; RF-5 como `FieldError` por su ruta. | Guardarlo en «excavation» (spec 003): es otro diálogo y otra spec; mezclarlo ensancha una parte que no lo necesita. | RF-2–RF-6, RF-9, RF-16, RF-21 |
| **Formato 8**: la migración 7 → 8 añade `stress` por defecto (sin usar); `tests/data/format_v8.ogrib`. La huella: `{"use": false}` sin tensiones; con ellas, el tipo y sus datos, ν, elementos, puntos y «solo con tensiones». | Aceptar ficheros sin `stress`: la lectura estricta de la 001 nombra lo que falta. | RF-21 |
| **El tensor de un campo**: constante, T = Σ σᵢ·vᵢ·vᵢᵀ en ejes globales (Este, Norte, arriba) con v₁, v₃ de su trend y plunge (v₃ ortogonalizado respecto a v₁) y v₂ = v₃ × v₁; gravitacional, σv(x, y)·U con U = K_H·h·hᵀ + K_h·h′·h′ᵀ + e_z·e_zᵀ. En ejes locales, F·T·Fᵀ con F las filas X, Y, Z de `excavation.frame.axes`. | Pedir el tensor completo: la referencia y la geotecnia dan principales con su orientación. | RF-4, RF-6 |
| **El cálculo de la sección** (`core/stress/bem.py`, sin Qt): discretización por longitud (exactamente N elementos por el método de los restos mayores, al menos uno por segmento; más solo si hay más segmentos), tensiones ficticias constantes (Fx, Fy) por elemento con las integrales cerradas de los potenciales de Kelvin (φ′ = −C·F·Φ₁, σyy − σxx + 2iσxy = 2C[F·Φ₁ + κ·F̄·Φ₁ − 2iyF·Φ₂], Φ₁ = ln(w + a) − ln(w − a), Φ₂ = 1/(w − a) − 1/(w + a), C = 1/(2π(1 + κ)), κ = 3 − 4ν; en el propio elemento, el lado de la roca: Φ₁ = iπ), y para el antiplano una fuente constante por elemento (σxz − iσyz = −q/(2π)·e^(−iβ)·Φ₁). Colocación en el centro de cada elemento con tracción total nula; resolución directa (`scipy.linalg.lu_factor`). Tensión positiva dentro del módulo; la frontera con el programa es compresión positiva. | Desplazamientos discontinuos (Crouch y Starfield, cap. 5): sirve igual para un agujero, pero las tensiones ficticias son las de su cap. 4 para agujeros y el prototipo ya converge; integración numérica de la fuerza de Kelvin: más lenta y con integrales casi singulares cerca del contorno. | RF-8, RF-9 |
| **El campo gravitacional en el contorno**: la tracción en cada centro de elemento es −σ⁰(x, y)·n con σ⁰ evaluado allí (σv con la cota o la línea del terreno); el tensor en un punto es σ⁰(punto) + inducido. | Linealizar σv: con superficie del terreno no es lineal y la referencia la usa. | RF-6 |
| **Cachés** (RF-11): `boundary(vértices, elementos, ν)` → elementos y factorizaciones LU (plano y antiplano), con `functools.lru_cache` sobre claves de tuplas, y `solve(contorno, campo, clave)` → densidades, en un LRU de 16 por la clave del campo; una sección o un campo nuevos solo rehacen lo suyo. | Guardar la solución en el proyecto: el proyecto es un valor inmutable y la 001 no guarda cálculos intermedios. | RF-11 |
| **El campo de un proyecto** (`core/stress/field.py`): `stress_context(project)` da, una vez por cálculo, el tensor en puntos locales (función de X, Y → tensores locales, NaN dentro de la excavación) o por qué no se aplica (gravitacional en pozo), y las notas (plunge, recubrimiento, longitud, segmentos). | Calcularlo dentro de `compute_wedges`: lo usan también `stress_at` y `wedge_stress_get`. | RF-6, RF-7, RF-22 |
| **El muestreo de una cara** (`core/stress/sampling.py`): por junta, sus polígonos (los de `solid.measures`, nunca caras de recorte ni libres) en abanico y cada triángulo en k² triángulos iguales, k = max(1, round(√(N·a/A))); centroides y áreas. | Una malla de Delaunay con N puntos: más lenta y sin áreas iguales; el manual pide «triángulos». | RF-12 |
| **El FS con tensiones** (`core/wedges/stress.py`): por lote de cuñas, Nσ = Σ σn·a·n̂, la fuerza activa con `mechanics.sliding_direction` de OGR-CoreBlock (peso de cálculo, agua más Nσ en `active`, sismo), Sᵢ = Σ τ(σn)·a con `strength.shear_strength` (parámetros de cálculo, dividido por `strength_factor`), Tᵢ con la capacidad a tracción de `strength.shear_force`, FS = max(sin sostenimiento, caída); estable: ∞. Devuelve los mismos datos que el equilibrio (modo, caras, dirección, fuerzas por junta). | Pedir a OGR-CoreBlock un `block_equilibrium` con fuerzas normales dadas: es propio del túnel (el talud no tiene tensiones in situ) y son tres sumas sobre lo que el núcleo ya da; si un día lo necesita SupraBlock, se pide. | RF-12–RF-15 |
| **Tracción** (RF-14): por triángulo, la capacidad a tracción de cálculo por m² (`shear_force(...).tensile` con área 1, dividida por `strength_factor`); −σn mayor que ella → σn = 0. | Abrir todo triángulo en tracción: ignoraría la resistencia a tracción, que el manual pide usar. | RF-14 |
| **Integración en `compute_wedges`**: si se usan tensiones y se aplican, las cuñas de perímetro válidas pasan por el FS con tensiones con su agua (y en seco si hay agua); el FS que se da es el mayor (o el de tensiones con «solo con tensiones»); los datos son los del cálculo que manda; la presión necesaria, la del equilibrio sin tensiones. `Wedge` gana `fs_without_stress`, `fs_with_stress` (None sin tensiones o en una de frente) y `stress_governs`. | Un análisis aparte: el FS de las cuñas es uno (decisión 18 de la spec). | RF-13, RF-15–RF-17, RF-23 |
| **Notas** en `WedgeSet.notes`: frentes sin tensiones, presión necesaria sin tensiones, plunge > 5°, gravitacional en pozo, recubrimiento, longitud finita < 3 anchos, más segmentos que elementos. `WedgeSet` gana `stress` (None sin tensiones; `{"acts": bool, "elements": n}` con ellas) para la barra de estado. | Una nota por cuña: son del proyecto. | RF-7, RF-17, RF-18, RF-22, RF-23 |
| **API** (`api/ops/stress.py`): `stress_get`, `stress_set` (paso «Field stress»; cualquier campo, anidado como el fichero), `stress_at(points)` y `wedge_stress_get(number)`. | Una operación por campo del diálogo: el campo es un dato. | RF-24 |
| **El diálogo «Field Stress...»** (`gui/stress_dialog.py`): casilla, tipo (gravitacional gris en pozo con su motivo), grupo constante y grupo gravitacional (el del tipo no elegido gris con su motivo; la cota gris con superficie del terreno), apartado «Advanced» (ν, elementos, puntos, solo con tensiones); `ValueBox` en las unidades del proyecto con «compresión +» en la etiqueta; el OK gris diciendo qué falla (RF-5). El aviso previo (`StressWarning`) con «No volver a mostrar», preferencia del usuario en `gui.app`. Se abren con `open()`, no con `exec()`. | Diálogo de avanzado aparte como la referencia: un modal más (decisión 23). | RF-1, RF-3–RF-6, RF-9, RF-16, RF-22 |
| **Ventana** (`gui/stress_window.py`, mixin): la acción en «Analysis», su inventario, la marca en la barra de estado (`status_slot("stress")`), y en el panel y en «Wedge Information» la línea o fila «Field Stress». | — | RF-18 |
| **Rendimiento**: test de tiempos con el Tutorial 05 (sección y cuñas < 1 s; cambiar una junta con la sección en caché < 400 ms). | — | RNF |

## Capas y archivos

Respetando `core → api → {gui, mcp_server}` (el núcleo no importa Qt):

- `ogr_infrablock/core/stress/model.py` — `FieldStress`, `Principal`, `Gravitational`, la parte `stress`, el tensor.
- `ogr_infrablock/core/stress/bem.py` — discretización, influencias, solución y evaluación, con cachés.
- `ogr_infrablock/core/stress/field.py` — el campo de un proyecto, sus notas y por qué no se aplica.
- `ogr_infrablock/core/stress/sampling.py` — los triángulos de las caras.
- `ogr_infrablock/core/wedges/stress.py` — el FS con tensiones en lote.
- `ogr_infrablock/core/wedges/compute.py` — integración, datos nuevos de `Wedge` y `WedgeSet`, notas.
- `ogr_infrablock/core/project/model.py`, `fileformat.py` — registra `STRESS`; versión 8 y su migración.
- `ogr_infrablock/core/project/compute.py` — el comentario de los análisis (la 008 no registra uno).
- `ogr_infrablock/core/messages.py` — `stress.*`.
- `ogr_infrablock/api/ops/stress.py` (y `api/ops/__init__.py`), `api/ops/wedges.py` si hace falta.
- `ogr_infrablock/gui/stress_dialog.py`, `gui/stress_window.py`, `gui/actions.py`, `gui/inventory.py`,
  `gui/main_window.py`, `gui/app.py` (preferencia del aviso), `gui/wedges_panel.py`, `gui/wedge_info.py`.
- `ogr_infrablock/i18n/es_stress.py` — textos nuevos; `i18n/__init__.py` lo junta.
- `tests/_reference.py` — la sección, las juntas y los números del Tutorial 05 y del ejemplo del §9.

## Modelo de datos

`model.stress` (unidades internas):

```
{"use": false,
 "type": "constant" | "gravitational",
 "constant": {"sigma1": 1000.0, "sigma1_trend": 0.0, "sigma1_plunge": 90.0,
              "sigma2": 1000.0,
              "sigma3": 1000.0, "sigma3_trend": 90.0, "sigma3_plunge": 0.0},       # kPa, compresión +; grados
 "gravitational": {"ground_elevation": 0.0, "major_trend": 0.0,
                   "major_ratio": 1.0, "minor_ratio": 1.0},                          # m (Y de la sección); grados
 "poisson": 0.25, "elements": 200, "sample_points": 200, "stressed_only": false}
```

Rangos: ν en [0, 0,5); elementos de 20 a 1000; puntos de 10 a 5000; trend en [0, 360) normalizado; plunge en
[−90, 90]. Un fichero de la versión 7 toma el valor por defecto (sin tensiones).

En el resultado «wedges», cada cuña gana `"fs_without_stress"`, `"fs_with_stress"` (None si no hay tensiones o es
de frente) y `"stress_governs"`; el resultado gana `"stress"` (None sin tensiones; `{"acts": bool, "elements": int | None}`
con ellas) y sus notas.
Un resultado de la versión 7 no los tiene: la ventana los lee como sin tensiones.

## Validación numérica

- Kirsch (Jaeger, Cook y Zimmerman 2007, §8.4) con campo biaxial y cortante en el plano girado, y la solución
  antiplana cerrada, en un círculo de 200 lados con 100, 200 y 400 elementos: errores de la spec y su
  convergencia; σzz = σzz⁰ + ν·(Δσxx + Δσyy) con ν 0 y 0,4; una sección recorrida al revés da lo mismo.
- Ejemplo del §9 del manual de teoría: el FS con tensiones de la cuña de techo con un tensor constante impuesto
  (σn = 150 en las tres caras a 1e-9, Nσ = (0, 0, −1623,75) a 0,05 y FS 0,46 a 0,005).
- Tutorial 05: los ocho números de la spec a 0,005, con 100/100 y con 400/400.
- Regla 7: ν, elementos, puntos de muestreo, «solo con tensiones», la resistencia a tracción y cada dato del campo
  mueven algún FS.

## Estrategia de tests

- Núcleo (sin Qt): `test_stress_model.py` (valores, rutas de error, RF-5, huella, formato 8 y migración),
  `test_stress_bem.py` (Kirsch, antiplano, σzz, convergencia, orientación, dentro de la excavación, caché),
  `test_stress_field.py` (tensor de principales y gravitacional, superficie del terreno, notas, pozo),
  `test_wedges_stress.py` (manual §9, Tutorial 05, frentes y recortes sin tensiones, tracción, «solo con
  tensiones», agua con tensiones, notas, regla 7), `test_project_file.py` (versión 8).
- API: `test_api_stress.py` (leer, poner, deshacer, errores, `stress_at`, `wedge_stress_get`).
- Ventana (offscreen): `test_stress_window.py` (aviso y su preferencia, diálogo con unidades y grises con su
  motivo, OK gris con RF-5, un paso que se deshace, marcas en panel, información y barra de estado, menú y
  buscador).
- Tiempos: `test_stress_timing.py` (`TIMED`).
- Idioma y tema: los textos nuevos pasan el test de textos de la 001; el diálogo se abre en español y en tema
  oscuro en su test.

## Riesgos

- La tensión cerca del contorno con elementos constantes tiene error en menos de un elemento de distancia: el
  muestreo por centroides apenas cae ahí; se mide con la convergencia del Tutorial 05.
- Una sección con cientos de vértices (DXF) da más segmentos que elementos: un elemento por segmento y se dice.
- La matriz con 1000 elementos (2000 × 2000) tarda ~0,3 s en factorizarse: el máximo se fija en 1000.
