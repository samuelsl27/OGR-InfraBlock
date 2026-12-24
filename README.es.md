<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

<div align="center">

# OGR InfraBlock

### parte de la suite **OpenGeoRock**

**Software geotécnico de código abierto, construido a la vista.**

Estabilidad de cuñas de roca en excavaciones subterráneas (túneles de eje
cualquiera y pozos verticales) formadas por tres familias de juntas. En
Python, legible, probado y libre.

[![estado](https://img.shields.io/badge/estado-en%20desarrollo%20(0.0.0)-orange)](#dónde-es-fiable-y-dónde-todavía-no)
[![tests](https://img.shields.io/badge/tests-1062%20en%20verde-brightgreen)](#tests)
[![specs](https://img.shields.io/badge/specs-15%20de%2015%20hechas-blue)](#cómo-se-construye)
[![licencia](https://img.shields.io/badge/licencia-AGPL--3.0--or--later-blue)](LICENSE)
[![python](https://img.shields.io/badge/python-3.11%2B-informational)](#desde-el-código-fuente)

[English](README.md) · **Español**

[opengeorock.org](https://opengeorock.org) ·
[Qué hace](#qué-hace-ogr-infrablock) ·
[Validación](#validación) ·
[Instalar](#desde-el-código-fuente) ·
[Tests](#tests) ·
[Licencia](#licencia)

<img src="docs/images/wedges-3d-es.png" alt="La vista 3D de cuñas de un túnel en herradura: planta, perspectiva, alzado y perfil, con las cuñas de perímetro y de frente en color, los bulones en azul y los paneles del eje del túnel, de visibilidad de cuñas y de la lista de cuñas" width="860">

</div>

---

## Por qué existe

Casi todos los programas de los que depende un ingeniero geotécnico son
cerrados, caros y opacos: una caja negra en el centro de decisiones sobre
presas, taludes, túneles y cimentaciones. Cuando una cuña de techo sale con un
factor de seguridad de 1,3, no hay forma de leer *por qué*.

OpenGeoRock rehace esas herramientas a la vista: un núcleo de cálculo en
Python sencillo, una interfaz de escritorio y una batería de tests que
cualquiera puede revisar. Los resultados se pueden comprobar en lugar de
creerlos.

**OGR InfraBlock** es el programa subterráneo de la familia de bloques de roca
de la suite. Tres familias de juntas cortan la roca alrededor de una
excavación en bloques; algunos quedan libres para caer o deslizar hacia ella.
El programa encuentra esas cuñas (Goodman y Shi 1985, teoría de bloques; Hoek
y Brown 1980), calcula su factor de seguridad y la presión de sostenimiento
que necesitan, y permite diseñar, comprobar e informar el sostenimiento. Cada
cálculo se contrasta con un caso publicado, una solución cerrada o un caso de
verificación, nunca con una instantánea de lo que el código imprime hoy.

---

## Qué hace OGR InfraBlock

### La excavación

- **Sección** dibujada con el ratón, escrita en una tabla de coordenadas,
  creada desde una plantilla (circular, herradura, en D) o importada de
  **DXF**; vértices que se añaden, mueven y borran con rejilla, enganches y
  línea de órdenes; la sección se comprueba, se limpia, se simplifica y se
  exporta de nuevo a DXF.
- **Calcar**: una imagen puesta a escala, y girada, por dos puntos conocidos, y
  las polilíneas de un DXF como guías a las que se enganchan los puntos.
- **Eje** de cualquier trend y plunge, siempre a mano en el panel lateral, o
  **pozo vertical**; túnel de longitud infinita o **finita**.
- **Superficie del terreno** y **superficies de truncamiento** que recortan las
  cuñas de perímetro, **planos de truncamiento de frente** que recortan las de
  frente y **plano del terreno sobre un pozo**.
- Pesos específicos de roca y agua, **fuerza sísmica pseudoestática** dada de
  varias formas, **tamaño mínimo de cuña**, **FS de diseño** y coeficientes
  parciales del **Eurocódigo 7** (DA1-C1, DA1-C2, DA2, DA3) o una norma de
  diseño del usuario.

### Juntas

- Tabla de familias (buzamiento, dirección de buzamiento, propiedad) con una
  **estereográfica** en vivo de las juntas y el eje del túnel.
- **Propiedades de junta**: resistencia de Mohr-Coulomb, Barton-Bandis y curva
  potencial, ondulación, continuidad (infinita, persistencia o longitud de
  traza) y agua.
- Con más de tres familias, la terna se elige con un contador que las recorre
  todas, y el **analizador de combinaciones** calcula cada terna y las ordena.
- **Importación** de familias o planos sueltos desde los datos de un programa
  de redes estereográficas o una tabla CSV, con la estadística de Fisher de
  cada familia.
- **Importación de propiedades**: las de junta, bulón y gunita de otro
  proyecto, con sus distribuciones.

### Cuñas

- La **cuña máxima** de cada código de juntas (000–111): hasta seis **cuñas de
  perímetro** y una en cada **frente** del túnel, con el nombre de su posición
  (techo, solera, hastiales superiores e inferiores, frente cercano y lejano).
- De cada cuña: **factor de seguridad**, **modo** de rotura (caída,
  deslizamiento sobre una junta o sobre la intersección de dos, estable sin
  condiciones), dirección de deslizamiento, volumen, peso, altura y ángulo del
  vértice, área expuesta, área, persistencia y traza de cada cara de junta,
  fuerzas normal, de agua y de corte y la **presión de sostenimiento
  necesaria** para el FS de diseño.
- **Escalado** de las cuñas a lo que se ve en obra (longitud de traza o
  persistencia de cada junta, volumen, peso, área expuesta, altura de vértice,
  longitud a lo largo del eje), para todas o para una; **filtros** de modos de
  rotura y de códigos de juntas.

<img src="docs/images/wedges-multi-es.png" alt="La vista de perspectiva múltiple: un panel por cuña, cada uno con su factor de seguridad, peso, presión de sostenimiento necesaria y modo de rotura" width="820">

### Agua y tensiones in situ

- **Presión de agua** en las juntas: constante, por la cota de un nivel
  freático, por la superficie del terreno o de truncamiento como línea
  piezométrica, o por una **malla de presiones** interpolada con siete métodos
  (spline de placa delgada, spline de placa delgada local, Chugh, Chugh
  modificado, Delaunay, inverso de la distancia, lineal por cota); en pozo,
  por la profundidad del freático sobre el frente de techo; presión nula en el
  contorno de la excavación como opción.
- **Tensiones in situ**: campo constante o gravitacional, no necesariamente
  alineado con el eje, resuelto alrededor de la sección por **elementos de
  contorno 2D en deformación plana completa** (cortante en el plano y
  antiplano; Crouch y Starfield 1983, Brady y Bray 1978) y muestreado en los
  triángulos de cada cara de junta. La fuerza normal se suma a la activa y el
  FS es el mayor del calculado con y sin tensiones, porque una cuña que se
  mueve pierde ese apriete (Hoek y Brown 1980).

### Sostenimiento

- Dos **diseñadores**: el de perímetro (la sección con el contorno de cada
  cuña) y el de frentes (el frente con sus cuñas).
- **Mallas de bulones** entre dos puntos del contorno (normales a él, por trend
  y plunge locales, por ángulo o radiales desde un punto de perforación;
  separación en el plano y fuera de él, desfase), **bulones sueltos** que se
  mueven con asas en 3D, **capas de gunita** y **presiones de sostenimiento**,
  en el perímetro y en los frentes.
- **Siete tipos de bulón**: fuerza simple, anclaje mecánico, barra adherida,
  cable, split set, swellex y definido por el usuario, con su capacidad donde
  cruzan cada cuña, eficiencia por coseno y cortante opcional.
- La altura máxima de vértice como guía de la longitud de bulón, y la
  información de cada bulón (dónde cruza, cuánto carga).

<img src="docs/images/support-perimeter-es.png" alt="El diseñador de sostenimiento de perímetro: la sección en herradura con el contorno de cada cuña en el color de su junta y los bulones en azul" width="820">

### Vistas

Sección, **estereográfica**, **3D en cuatro paneles** (planta, perspectiva,
alzado y perfil), una perspectiva **por cuña**, las cuñas de frente, los dos
diseñadores de sostenimiento, el gráfico del eje del túnel, la vista de
probabilidad y el informe, en un solo selector. Visibilidad de cuñas y de
bulones, un deslizador que saca las cuñas de la roca, animación, **medida** de
longitudes y ángulos en 3D, **contornos** sobre las caras de junta y
herramientas de anotación.

<img src="docs/images/stereonet-es.png" alt="La vista estereográfica: círculos máximos y polos de las tres familias de juntas y el eje del túnel, con la tabla de juntas al lado para editarlas" width="820">

### Análisis probabilístico

Orientaciones de las juntas (Fisher o por buzamiento y dirección), su
resistencia, su continuidad y la capacidad del sostenimiento como **variables
aleatorias**; muestreo por hipercubo latino o Monte Carlo con semilla fija o
aleatoria y correlación de los parámetros de resistencia. Resultados **por
tramo del perímetro** a un percentil elegido (presión de sostenimiento,
profundidad y peso máximos, FS mínimo, **probabilidad de rotura**), dibujados
como barras normales al contorno; probabilidad de rotura de las cuñas de
frente, cuñas medias, histogramas, acumuladas y gráficos de dispersión con
ajuste de distribución, exportación de los datos y un modelo determinista
creado desde una muestra elegida.

### Orientación del túnel

Un barrido del eje en trend y plunge para la terna actual o para todas, que
lista las orientaciones que dan el valor crítico de un dato (número de cuñas
por modo, FS mínimo, volumen, peso, área, presión máxima para el FS de
diseño), y el **gráfico del eje del túnel**: ese dato frente a trend y plunge
como contornos, barras 3D o curva, con el eje actual marcado y arrastrable y
**datos de usuario** definidos como expresiones.

<img src="docs/images/tunnel-axis-plot-es.png" alt="El gráfico del eje del túnel: contornos de la presión de sostenimiento máxima para el FS de diseño frente a trend y plunge, con el eje actual en línea discontinua" width="820">

### Informe y exportación

Un **informe** en el idioma del programa y las unidades del proyecto: resumen
del proyecto, datos generales, sismo, escalado, juntas y propiedades,
bulones, gunita, sostenimiento de perímetro y de frentes y la tabla de cuñas
con los campos elegidos, más vistas como imágenes. Se guarda como HTML
autocontenido, **PDF** o texto, se imprime, se copia o se abre en el
navegador. Además: la tabla de cuñas a CSV, el proyecto entero como libro de
hoja de cálculo (`.xlsx`), la geometría 3D (excavación, superficies, cuñas,
bulones) a **DXF 3D** en coordenadas locales o globales, y un fichero JSON de
intercambio con los otros programas de la suite.

<img src="docs/images/report-es.png" alt="La vista del informe: resumen del proyecto, datos generales y la sección, con las acciones del informe en el panel lateral" width="820">

### Y además

Interfaz en **español e inglés**, temas claro y oscuro, **deshacer y rehacer**
con un historial por el que saltar, un buscador de órdenes que llega a toda
acción, seis sistemas de unidades (métrico con MPa, kPa o toneladas; imperial
con tons, ksf o psf), un fichero de proyecto `.ogrib` en JSON puro que guarda
los resultados, y todas las versiones anteriores del formato siguen abriendo.

### Desde Python, desde un agente de IA, por lotes

Cada operación de la ventana es una operación de una **API de Python sin
ventana** (107 operaciones, valores en kN, kPa, m, kN/m³ y grados):

```python
from ogr_infrablock.client import Api

api = Api(language="es")                         # o "en"
p = api.project_new()["project_id"]              # el proyecto por defecto
api.section_template(p, kind="horseshoe")
api.excavation_set(p, trend=30.0, plunge=0.0)
api.joints_set(p, joints=[
    {"dip": 60.0, "dip_direction": 30.0, "property": "p1"},
    {"dip": 60.0, "dip_direction": 150.0, "property": "p1"},
    {"dip": 55.0, "dip_direction": 270.0, "property": "p1"},
])
for w in api.wedges_get(p)["wedges"]["wedges"]:
    print(w["number"], w["name"], w["mode"], w["fs"], w["weight"])
api.project_save(p, path="tunel.ogrib")
print(api.help("automation_run"))                # cada operación se documenta sola
```

El **servidor MCP** (extra `[mcp]`) da a un agente de IA una herramienta por
operación, por stdio. Si la ventana del programa está abierta, el agente
trabaja en *sus* proyectos: el usuario ve cada cambio y puede deshacerlo. El
agente lee ficheros de cualquier carpeta, pero solo los escribe dentro de la
carpeta de trabajo (`--workdir`); un lote y una automatización escriben junto a
sus proyectos y su hoja, así que estos también van dentro. Un «cancelar» del
agente nunca para un cálculo que lanzó el usuario, y sus llamadas esperan
mientras el usuario calcula.

```bash
ogr-infrablock-mcp --workdir C:\ruta\a\proyectos --language es
# --no-window: nunca actuar sobre una ventana abierta;  --log-file: registro a un fichero
```

**Archivo → Cálculo por lotes...** calcula una cola de proyectos y escribe un
libro de resultados por cada uno. **Análisis → Automatizar desde hoja de
cálculo...** calcula un caso por fila de una hoja: el usuario elige qué datos
varían por columna (cualquier ruta del modelo) y obtiene los resultados,
opcionalmente cada caso guardado como proyecto y un registro de errores por
celda. Las mismas operaciones están en la API (`batch_run`,
`automation_template`, `automation_run`).

---

## Validación

### Cada cálculo contra una referencia externa

Los tests contrastan los números con **casos publicados, soluciones cerradas
e identidades**, nunca con una instantánea de la salida del propio programa:
una instantánea congela el error que haya. La referencia de comportamiento es
un programa comercial de cuñas en excavaciones subterráneas cuyos tutoriales y
manual de teoría se leen pero no se publican ni se nombran (regla del
proyecto); sus números están transcritos en los tests con su fuente.

| Qué | Referencia | Resultado |
|---|---|---|
| Cuñas de perímetro y de frente: geometría, fuerzas, FS, modo, presión | tutorial de inicio rápido del programa de referencia, todos los campos de todas las cuñas | cuñas 1, 3, 6, 8 a 1e-9; 9 y 10 a 1e-4 (en esa sección y con esas juntas) |
| Diez ternas de juntas con cuñas de frente | un segundo tutorial del programa de referencia | todas dentro de tolerancia |
| Cuñas de frente en secciones con entrantes | dos túneles que se cruzan y las veinte cuñas de frente del tutorial de orientaciones del túnel (solera escalonada) | área, volumen y altura de vértice iguales o mayores que los de la referencia y a 1e-3 (la referencia se queda hasta 3e-4 por debajo del triángulo exacto); FS a 1e-3 |
| Mayor triángulo de la cuña de frente | enumeración exhaustiva de todos los contactos, secciones con entrantes al azar | 1e-6 |
| Sólidos de las cuñas | ejemplos del manual de teoría (§7, §9), techo plano, simetrías | analíticos |
| Truncamiento por superficies y planos | dos tutoriales (pesos 4,082, 3,341, 2,157, 0,719, 0,538 MN) | a media unidad de la última cifra publicada |
| Cono truncado por un plano | 1 − (1 − d/h)³ | 1e-12 |
| Fuerza de agua en una cara de junta | integral cerrada γw·A·(a/3 − h/6) | 1,3e-5 |
| Agua: pozo con nivel freático | un tutorial, todos los números de sus tres pantallas de resultados | a media unidad de la última cifra |
| Interpolación de la malla de presiones | campo lineal en seis métodos; spline de placa delgada | 1e-9; 1e-12 |
| Tensiones por elementos de contorno | Kirsch (1898), hueco circular, con cortante en el plano y antiplano | < 2 % desde 1,01 radios (0,5 % con 200 elementos); contorno sin tracción a 1e-9 |
| FS con tensiones in situ | manual de teoría §9 (σn = 150, FS 0,46); un tutorial: 1,337, 0,729, 0,746, 1,166 | 1e-9; tutorial a 0,005 (su tabla dice 1,165) |
| Bulones y gunita | manual de teoría §7 (FS 0,933); los doce FS de un tutorial de sostenimiento; las fuerzas de un bulón | como lo publicado |
| Escalado | homotecia ×0,5, ×0,25, ×0,125; un tutorial de escalado en cuatro pasos | 1e-12; pesos y FS a menos del 1 % |
| Probabilístico | un tutorial con 1000 muestras: tramo 9, media 11,339 kPa frente a 11,29 | 0,4 errores típicos (desviación típica +7,2 %) |
| Orientación del túnel | un tutorial: presión máxima de diez ternas; sus 14 filas de FS mínimo | a menos de 0,0005 MPa; las mismas 14 filas |
| Informe, CSV y DXF 3D | el texto de la referencia en cada celda; sus volúmenes por lotes | iguales; volúmenes a 1e-9 |
| API, ventana, MCP y lotes | el mismo proyecto calculado por los cuatro caminos | idénticos |
| Automatización | un tutorial rehecho desde una hoja (freático de 0 a 90 m) | fuerzas de agua a media unidad del tercer decimal |
| Formato de proyecto | un fichero de muestra de cada una de las 14 versiones del formato | todos abren |

Los tests que leen los ficheros de ejemplo del propio programa de referencia
se saltan, diciendo por qué, donde esos ficheros privados no están; los
números transcritos en `tests/_reference.py` se ejecutan en cualquier sitio.

### Dónde es fiable, y dónde todavía no

**Lo hecho.** Las quince specs de la serie 0.x están implementadas y
validadas, cada una con la aprobación de la propietaria: ventana y fichero de
proyecto, sección, eje, juntas, cuñas, superficies del terreno y de
truncamiento, agua, tensiones in situ, sostenimiento, escalado y filtros,
vistas, probabilístico, orientación del túnel, informe y exportación, API,
MCP, lotes y automatización.

**Lo que falta.**

- **No hay versión publicada**: la versión es la 0.0.0, no hay instaladores y
  el repositorio es privado de momento. Se ejecuta desde el código fuente.
- **Fuera de alcance** en la serie 0.x: el cálculo tensión-deformación del
  macizo (eso es OGR FEM2D), el sostenimiento por convergencia-confinamiento y
  los bloques generales de más de tres planos de junta.
- La plantilla de proyecto de **intersección** de galerías está pospuesta y
  necesita su propia spec.
- Los 20 tests de tiempos miden tiempo real contra límites fijados en el PC
  de desarrollo; con la máquina muy cargada por otros trabajos, los más justos
  pueden fallar. Van al final de la batería, solos.
- En el tutorial probabilístico, la desviación típica de un tramo sale un
  7,2 % por encima de la publicada con 1000 muestras; la media coincide.

Como dice la licencia, **no hay garantía**: contrasta los resultados con un
cálculo independiente antes de basar un diseño en ellos. Un proyecto lo firma
una persona, no un programa.

---

## Desde el código fuente

Python **3.11 o posterior** y **git**. El núcleo compartido `ogr-coreblock` se
instala desde su repositorio de GitHub en la etiqueta que fija
`pyproject.toml` (hoy la `v0.1.27`), así que la instalación necesita acceso a
ese repositorio.

```bash
git clone https://github.com/samuelsl27/OGR-InfraBlock.git
cd OGR-InfraBlock
python -m venv .venv
.venv/bin/python -m pip install -e ".[mcp]"        # Windows: .venv\Scripts\python
.venv/bin/python -m ogr_infrablock                 # la ventana (opcional: proyecto.ogrib …)
.venv/bin/ogr-infrablock-mcp                       # el servidor MCP
```

Lo que trae: **OGR CoreBlock** (`ogr-coreblock`, el núcleo compartido con el
programa de taludes rocosos: geometría de bloques, cinemática, resistencia de
juntas, factor de seguridad, bulones, estereográfica, estadística, el widget
3D de bloques), **OGR GUI** (`ogr-gui`, la apariencia común de la suite),
PySide6, VTK (pyvista), NumPy, SciPy y matplotlib. No depende de `ogr-core`.

---

## Tests

```bash
QT_QPA_PLATFORM=offscreen python tests/_runner.py
```

En PowerShell: `$env:QT_QPA_PLATFORM='offscreen'; .venv\Scripts\python tests\_runner.py`.

- El proyecto usa **su propio runner** (`ogr_coreblock.testing.runner` de OGR
  CoreBlock, preparado por `tests/_runner.py`): **no hace falta pytest**. Los
  ficheros son `tests/test_<area>.py` con funciones `test_*` sin argumentos.
- `QT_QPA_PLATFORM=offscreen` hace falta porque los tests de la interfaz crean
  ventanas Qt reales, vistas 3D incluidas, que nunca llegan a la pantalla.
- Corre en paralelo por defecto (la mitad de los procesadores lógicos), en
  serie cada 100 commits (`--serial`, `--parallel`, `-j N`); los tests de
  tiempos (`TIMED`) van al final, solos.
- Cada corrida empieza con `tree:` y `shared:` y **se niega** (código 2) si el
  núcleo instalado no es la versión que fija `pyproject.toml`. `--dev-core`,
  con `PYTHONPATH` apuntando a un árbol de OGR-CoreBlock, prueba un cambio del
  núcleo aún sin etiqueta; dice `DEV CORE` y nunca vale como evidencia de una
  versión.
- Las preferencias van a una carpeta de la corrida (`OGR_SETTINGS_DIR`) y cada
  test deja como estaba lo que cambia: idioma, tema, ajustes, semillas,
  cachés.

Además de los números, la batería hace cumplir las reglas del proyecto: todo
texto visible pasa por `tr()` con su entrada en español (y no sobra ninguna
clave), toda acción es alcanzable desde un menú y desde el buscador de
órdenes, todo fichero Python lleva su cabecera de licencia SPDX y ningún
fichero versionado nombra al programa de referencia ni a su empresa.

En este commit: **1062 tests** en 131 ficheros, todos en verde, unas 45 000 líneas de programa
y 24 000 de tests; la batería entera tarda unos 2 minutos y 20 segundos con
15 procesos en el PC de desarrollo.

---

## Estructura

| Ruta | Contenido |
|---|---|
| `ogr_infrablock/core/section/` | Sección de la excavación y superficies (specs 002, 006) |
| `ogr_infrablock/core/excavation/` | Eje, longitud, túnel o pozo, sismo, norma de diseño (spec 003) |
| `ogr_infrablock/core/joints/` | Juntas, propiedades, combinaciones, importación (spec 004) |
| `ogr_infrablock/core/wedges/` | Cuñas de perímetro y de frente, escalado y filtros (specs 005, 010) |
| `ogr_infrablock/core/water/` | Presión de agua y su malla (spec 007) |
| `ogr_infrablock/core/stress/` | Tensiones in situ por elementos de contorno 2D (spec 008) |
| `ogr_infrablock/core/support/` | Bulones, gunita y presiones (spec 009) |
| `ogr_infrablock/core/views/` | El modelo de las vistas y las anotaciones (spec 011) |
| `ogr_infrablock/core/probabilistic/` | Muestreo y resultados por tramo (spec 012) |
| `ogr_infrablock/core/orientation/` | Barrido del eje, datos y expresiones de usuario (spec 013) |
| `ogr_infrablock/core/report/` | Resumen del proyecto, ajustes del informe, escritor `.xlsx` (spec 014) |
| `ogr_infrablock/core/automation/` | Variables de la automatización desde hoja de cálculo (spec 015) |
| `ogr_infrablock/core/project/` | Modelo de proyecto, fichero `.ogrib`, deshacer, anfitrión de los análisis (spec 001) |
| `ogr_infrablock/api/` | Operaciones con nombre sin ventana, su catálogo, lotes y automatización, y el programa tal como lo ve la automatización de OGR-CoreBlock (spec 015) |
| `ogr_infrablock/client.py` | La API desde Python con los mensajes traducidos |
| `ogr_infrablock/mcp_server/` | Servidor MCP (el de OGR-CoreBlock): una herramienta por operación, su guía y sus herramientas propias |
| `ogr_infrablock/gui/` | Ventana PySide6, diálogos y vistas; `actions.py` es la tabla de toda acción y menú |
| `ogr_infrablock/i18n/` | Diccionarios en español y el traductor, sin Qt |
| `tests/` | Un fichero por área, ayudas, una muestra de cada versión del formato de proyecto |
| `spec/` | Constitución y specs; las terminadas, en `spec/completed/` |

Las capas van en un solo sentido: `core → api → {gui, mcp_server, client}`; el
núcleo no importa Qt ni VTK. Lo que es igual en un talud y en un túnel no se
escribe aquí: es de OGR CoreBlock.

---

## Cómo se construye

Desarrollo guiado por especificaciones
([hello-sdd](https://github.com/mouredev/hello-sdd)), como el resto de la
suite: cada funcionalidad es una spec escrita con requisitos en forma EARS, un
plan, tareas pequeñas con los tests primero y un informe de validación que
lleva cada requisito a su test. Cada fase espera la aprobación de la
propietaria.

| Spec | Qué | Hecha |
|---|---|---|
| 001 | Ventana, proyecto `.ogrib` y esqueleto | 2026-12-08 |
| 002 | Sección de la excavación | 2026-12-08 |
| 003 | Eje y modo de análisis | 2026-12-08 |
| 004 | Juntas y combinaciones | 2026-12-08 |
| 005 | Cuñas de perímetro y de frente | 2026-12-08 |
| 006 | Superficies del terreno y truncamiento | 2026-12-08 |
| 007 | Agua | 2026-12-08 |
| 008 | Tensiones in situ | 2026-12-09 |
| 009 | Sostenimiento de perímetro y frentes | 2026-12-09 |
| 010 | Escalado y filtros | 2026-12-09 |
| 011 | Vistas | 2026-12-11 |
| 012 | Análisis probabilístico | 2026-12-11 |
| 013 | Orientación del túnel | 2026-12-11 |
| 014 | Informe y exportación | 2026-12-12 |
| 015 | API, MCP, lotes y automatización | 2026-12-12 |

Las specs están en [`spec/completed/`](spec/completed/).

---

## La suite

OGR InfraBlock pertenece a la familia **Block** de OpenGeoRock:

| Programa | Alcance |
|---|---|
| OGR CoreBlock | Núcleo compartido de los programas de bloques de roca |
| OGR SupraBlock | Taludes rocosos: rotura plana, en cuña y por vuelco |
| **OGR InfraBlock** | Cuñas en excavaciones subterráneas |

El resto de la suite: OGR Slip2D (estabilidad de taludes 2D, filtración por
elementos finitos y probabilístico), OGR Data (propiedades de materiales), OGR
FEM2D (elementos finitos elastoplásticos 2D), y OGR Slip3D y OGR FEM3D,
previstos.

---

## Contribuir

Lee [`AGENTS.md`](AGENTS.md) antes de cambiar nada: stack, comandos, las diez
reglas, el flujo de trabajo y lo que no se hace; y la constitución en
[`spec/constitution/`](spec/constitution/). La primera regla es la que más
importa: **el trabajo numérico se valida contra algo externo**, nunca contra
una instantánea de la salida actual. La contribución más valiosa es un caso de
validación: una cuña subterránea cuyo factor de seguridad conozcas por una
publicación, otro programa o un cálculo a mano.

El código asistido por IA se acepta con el mismo criterio que todo lo demás:
si no puedes explicar por qué está una línea, no la envíes.

---

## Licencia

**GNU Affero General Public License v3.0 o posterior** (AGPL-3.0-or-later). El
texto completo está en [`LICENSE`](LICENSE).

En la práctica:

- Puedes usar OGR InfraBlock libremente, **también para trabajo profesional de
  ingeniería**, y cobrar ese trabajo sin pagar ni publicar nada.
- Si lo **modificas** y dejas que otros usen tu versión **a distancia por una
  red** (un servicio web o SaaS), tienes que ofrecerles el código de tu
  versión.
- **No hay garantía de ningún tipo.** Los resultados se contrastan con cálculos
  independientes antes de basar nada en ellos.

Todo fichero Python lleva su identificador SPDX, y un test falla si falta en
alguno.

---

## Equipo

**Samuel Sáez López**: autor, titular del copyright y mantenedor. Ingeniero de
minas y doctorando en la **Universidad Politécnica de Cartagena (UPCT)**, en
el programa *Tecnología y Modelización en Ingeniería Civil, Minera y
Ambiental*.

**Prof. Emilio Trigueros Tornero**: director académico de la investigación
doctoral en la UPCT y colaborador en la dirección científica del proyecto.

Colaboradores: **Universidad Politécnica de Cartagena** (marco académico) e
**IMGA S.L.P.**, Ingeniería Minera, Geológica y Ambiental (colaborador
profesional).

---

## Cómo citarlo

```bibtex
@software{ogr_infrablock,
  author  = {Sáez López, Samuel},
  title   = {{OGR InfraBlock}: open-source stability of rock wedges around
             underground excavations ({OpenGeoRock} suite)},
  year    = {2026},
  url     = {https://github.com/samuelsl27/OGR-InfraBlock},
  note    = {Universidad Politécnica de Cartagena. AGPL-3.0-or-later}
}
```

---

<div align="center">

**[opengeorock.org](https://opengeorock.org)**

© 2026 Samuel Sáez López, Universidad Politécnica de Cartagena ·
AGPL-3.0-or-later

</div>
