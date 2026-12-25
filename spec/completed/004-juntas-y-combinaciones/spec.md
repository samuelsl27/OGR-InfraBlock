# Spec 004 — Juntas y combinaciones

> Estado: aprobada (2026-12-08) tras la reevaluación. La propietaria pidió reevaluarla contra el
> código, la bibliografía y la documentación, y seguir con plan, tareas e implementación hasta
> completarla. Contestó las cuatro dudas que eran suyas (el analizador, las dependencias con la
> `v0.1.1`, la importación y el color de las juntas); el resto de las respuestas están en «Decisiones
> de la reevaluación», con su evidencia, para su revisión.
>
> **Hecha (2026-12-08).** Validada con 395 tests en verde (`tasks.md`, «Validación»); la propietaria dio
> por buenas las capturas y las decisiones de la reevaluación (5 a 15) y la cerró.
>
> **Cambio del 2026-12-23** (tras cerrarla, a petición de la propietaria): Revisión 01, R01-23. El editor de propiedades
> dice, bajo la resistencia a tracción, qué da una junta que se abre (RF-35). Ningún número cambia. Decisión 16; tareas
> T15 y T16.
>
> **Cambio del 2026-12-25** (tras cerrarla, a petición de la propietaria, por el aviso de OGR-CoreBlock de la `v0.1.31`):
> «Importar juntas» lee también los proyectos de la versión 7 y el fichero de resultados de la versión 9, con sus motivos
> y avisos (RF-27). Decisión 17; tarea T17.
>
> **Cambio (2) del 2026-12-25** (tras cerrarla, a petición de la propietaria): al importar, la nota de una familia sin
> plano medio dice su motivo (RF-27). Ningún número cambia. Decisión 18; tarea T18.

## Dependencias

> **Se comprueban antes de empezar cualquier fase de esta spec** (clarificación,
> plan, tareas, implementación), como dice la regla 10 de `AGENTS.md`. Si una
> dependencia **dura** no está hecha, no se empieza: se avisa a la propietaria
> con la lista de lo que falta. Una **blanda** no bloquea: la spec se hace sin
> ella y la conecta cuando llega (el plan dice cómo). Antes del plan, además, la
> spec se **reevalúa** contra el estado actual del código y de las specs de las
> que depende (`/sdd-clarify`): el software avanza y lo escrito hoy puede haber
> quedado atrás.

Fase 3 del roadmap de Block (`../../00_ROADMAP.md` desde la carpeta del
repositorio; no se versiona).

| Dependencia | Dónde | Tipo | Hecha cuando |
|---|---|---|---|
| C-002 Orientaciones y planos | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.1.0` o posterior |
| C-005 Resistencia de juntas | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.1.0` o posterior |
| C-014 Widget de estereográfica | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** su código está en la etiqueta fijada (ver abajo) |
| C-016a Editores comunes (parte a: orientaciones y propiedades de junta) | OGR-CoreBlock | **dura** | igual que C-014 |
| I-001 Ventana, proyecto y esqueleto del programa | este repositorio | **dura** | `001-ventana-proyecto-y-esqueleto` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-003 Eje y modo de análisis | este repositorio | blanda (2026-12-08: la estereográfica dibuja el eje y el diálogo es el suyo) | `003-eje-y-modo-de-analisis` en `spec/completed/` y «Hecho» |
| C-011 Importación de juntas | OGR-CoreBlock | blanda (entra en esta spec: decisión 3) | hecha en OGR-CoreBlock (roadmap «Hecho») **y** su código está en la etiqueta fijada |
| C-007 Presiones de agua sobre una junta | OGR-CoreBlock | blanda | la usa la página de agua de la propiedad de junta, que trae la spec 007 |
| C-010 Distribuciones, muestreo y resultados probabilísticos | OGR-CoreBlock | blanda | la usa la dispersión de Fisher de cada junta, que pasa a la spec 012 (RF-28) |

Comprobada el 2026-12-08: C-002 y C-005 «Hecho» (2026-12-06 y 2026-12-07) y la etiqueta fijada es
`v0.1.1`; I-001 e I-003 están en `spec/completed/` y el roadmap las marca «Hecho» (2026-12-08). C-014
(2026-12-07), C-016a (2026-12-08) y C-011 (2026-12-07) están «Hecho» en el roadmap de OGR-CoreBlock y su
código viene en la `v0.1.1` (su `CHANGELOG.md`: la `v0.1.0` publica la 014 y la 011, la `v0.1.1` la
016), aunque la columna «Versión» de ese roadmap las pone en la 0.2.0 o la 0.3.0. **Decisión de la
propietaria del 2026-12-08** (regla 10, punto 2): se usan ya con la `v0.1.1`, como en la spec 003. El
aviso a OGR-CoreBlock sobre su columna «Versión» ya está escrito (`../../Promps/`, 2026-12-08).

La necesitan (dependencia dura): I-005.

Última reevaluación: 2026-12-08 (`/sdd-clarify`), contra las specs 001, 002 y 003 terminadas y su código
(partes registradas del modelo, formato 3, historial, «Datos de entrada», barra de estado), OGR-CoreBlock
`v0.1.1` (`ui.editors.JointOrientationTable`, `JointPropertiesEditor` y `JointProperty`,
`ui.stereonet.StereonetWidget`, `ui.colours.BLOCK_PALETTE`, `strength.MODELS`,
`orientation.intersection_line`, `geometry.pyramid`, `io.JointImport`), las specs 005, 007, 010, 011 y 012
en borrador, el análisis de interfaz del programa de referencia (captura 042) y su ayuda («Joint
Orientations Overview», «Multiple Joint Combinations», «Joint Combination Analyzer», «Import Joints»,
«Stereonet View»), en `../Referencias/`.

## Contexto y objetivo

Una cuña de excavación la forman **tres** planos de junta y la superficie de la excavación (Goodman y
Shi 1985; Hoek y Brown 1980). En la práctica el levantamiento estructural da más de tres familias, y
hay que analizar cada terna y quedarse con la más desfavorable. El programa de referencia tiene una
tabla de juntas (Dip, Dip Direction, propiedad), tres desplegables para elegir la terna con un contador
que las recorre todas, una estereográfica en vivo con las juntas y el eje del túnel (las que no forman
la terna, en gris), la importación desde su programa de redes estereográficas y un analizador de
combinaciones (análisis de interfaz del programa de referencia, `../Referencias/`, captura 042; su
ayuda, «Joint Orientations», «Multiple Joint Combinations», «Joint Combination Analyzer»; Tutoriales
04, 08, 11 y 15).

Esta spec fija las **juntas del proyecto**, su **propiedad**, la **elección de la terna**, su
**estereográfica** y la **importación**, y la función del núcleo que da al cálculo las tres juntas de la
terna con su resistencia. Las cuñas no existen hasta la spec 005, que depende de esta: el analizador de
combinaciones, que calcula las cuñas de cada terna, pasa a la 005 (decisión 1). Aquí cada dato se prueba
llevándolo a OGR-CoreBlock (pirámides de juntas y resistencia), para que ninguno quede sin mover un
número (regla 7). Las orientaciones y su convenio son de OGR-CoreBlock (spec 002), la resistencia de
junta y su editor también (specs 005 y 016a), la estereográfica es su widget (spec 014) y la importación,
su spec 011.

## Usuarios / actores

- Geólogo que trae las familias medias de un levantamiento o de un programa de redes estereográficas.
- Geotécnico que debe saber qué terna de familias da las cuñas más peligrosas.
- La spec 005 (y después la 007, 010, 012 y 013), que lee las juntas de la terna con su resistencia.

## Historias de usuario

- H1: Como geotécnico quiero teclear o importar todas las familias y ver en una estereográfica cuáles
  forman las cuñas.
- H2: Como geotécnico quiero cambiar de terna con un clic o recorrer todas con una flecha.
- H3: (pasa a la spec 005 con el analizador) Como geotécnico quiero que el programa calcule todas las
  ternas y me diga cuál es la peor según el criterio que elija.
- H4: Como geotécnico quiero dar a cada junta su propiedad (rugosa, lisa) y verla en la tabla.

## Requisitos funcionales (EARS)

**Tabla de juntas**

- **RF-1** (ubicuo): EL SISTEMA tendrá una tabla de juntas, la común de OGR-CoreBlock (C-016a,
  `JointOrientationTable`), con el número de la junta, «Dip»/«Buzamiento», «Dip direction»/«Dirección de
  buzamiento» y «Joint property»/«Propiedad de junta», y con añadir filas, borrar las elegidas, copiar,
  pegar desde una hoja de cálculo (con el informe de las líneas que no se pegan) y asignar una propiedad
  a las elegidas; aceptar el diálogo es un paso del historial, que se deshace (decisión 5: sin nombre,
  sin columna de color y sin subir y bajar).
- **RF-2** (ubicuo): EL SISTEMA dará a un proyecto nuevo tres juntas 45/180, 45/060 y 45/300, la terna
  1-2-3 y una propiedad, «Joint Property 1»: Mohr-Coulomb con φ = 35°, c = 100 kPa y resistencia a
  tracción 0 kPa, y ondulación 0° (spec 001, RF-15 y su tabla del proyecto por defecto).
- **RF-3** (ubicuo): EL SISTEMA usará el convenio de orientaciones de OGR-CoreBlock (spec 002) y
  aceptará un dip de 0 a 90° y una dip direction finita cualquiera, que guardará normalizada a
  [0°, 360°) (360 → 0, −10 → 350).
- **RF-4** (no deseado): SI una orientación está fuera de rango o no es numérica, ENTONCES EL SISTEMA no
  la escribirá: la celda dice el motivo en línea y conserva su valor; en la API y en un fichero, se
  rechaza por su ruta (`joints.joints[3].dip`) y el modelo no cambia.
- **RF-5** (ubicuo): EL SISTEMA numerará las juntas por su fila (J1, J2…) y usará ese número en toda la
  interfaz, el informe y la API (p. ej. «juntas 1, 3, 5»); borrar una fila renumera las siguientes y la
  terna sigue a sus juntas (decisión 6).
- **RF-6** (ubicuo): EL SISTEMA dará a cada junta el color de su número en la paleta de Okabe e Ito de
  OGR-CoreBlock (`BLOCK_PALETTE`, J1 el primero, en ciclo), el mismo en la estereográfica, los
  selectores de la terna y la barra de estado, y en las caras de las cuñas en 3D (spec 011) y en el
  informe (spec 014), siempre con su número al lado (B4; decisión de la propietaria 4). La tabla común
  no pinta el color de la fila: se pide a OGR-CoreBlock (decisión 7).
- **RF-7** (ubicuo): EL SISTEMA asignará a cada junta una propiedad de la lista de propiedades del
  proyecto, editadas con el editor común de OGR-CoreBlock (C-016a, `JointPropertiesEditor`: nombre,
  color, Mohr-Coulomb, Barton-Bandis o curva potencial con sus parámetros y la ondulación, spec 005 de
  OGR-CoreBlock); las páginas de agua (spec 007) y de continuidad (spec 010) las añaden esas specs.
- **RF-8** (no deseado): SI el usuario intenta borrar una propiedad que usa alguna junta, ENTONCES EL
  SISTEMA no la borrará y dirá por qué (el editor común: «las juntas usan esta propiedad: dales otra
  antes»); en la API, una lista de propiedades que deja sin la suya a una junta se rechaza diciendo qué
  juntas la usan. Siempre queda al menos una propiedad (decisión 8).

**Estereográfica en vivo**

- **RF-9** (ubicuo): EL SISTEMA mostrará junto a la tabla, en la misma pestaña, la estereográfica de
  OGR-CoreBlock (C-014) con las juntas como círculos máximos con su polo, cada una con su número y su
  orientación («J1 45/180»), y el eje del túnel (el que usa el cálculo, spec 003) como un punto en su
  trend y plunge con su trazo radial.
- **RF-10** (evento): CUANDO el usuario edite una orientación, añada, borre o pegue filas, o cambie la
  terna, EL SISTEMA redibujará la estereográfica del diálogo en menos de 100 ms, antes de aceptar el
  diálogo.
- **RF-11** (ubicuo): EL SISTEMA mostrará en gris claro las juntas que no forman la terna, con una
  casilla «Show unused joints»/«Mostrar las juntas sin usar» (marcada al abrir) que las oculta.

**Terna de juntas**

- **RF-12** (ubicuo): EL SISTEMA tendrá tres selectores con las juntas por su número y su color, con
  «J1, J2 y J3» por defecto, y no permitirá elegir la misma junta dos veces: elegir en un selector la
  junta de otro las intercambia.
- **RF-13** (evento): CUANDO haya más de tres juntas, EL SISTEMA mostrará cuántas ternas hay, C(n, 3) =
  n! / (3!·(n − 3)!), cuál es la elegida, y unas flechas que recorran todas en orden lexicográfico de la
  terna ordenada (1-2-3, 1-2-4 … (n−2)-(n−1)-n y vuelta a empezar); las mismas órdenes están en el menú
  «Joints»/«Juntas» (RF-33), y con tres juntas están deshabilitadas con su motivo.
- **RF-14** (evento): CUANDO cambie la terna, EL SISTEMA dará al cálculo solo esas tres juntas (la
  función del núcleo de RF-30) y las demás no cambiarán ningún resultado ni lo dejarán desfasado
  (RF-32).
- **RF-15** (ubicuo): EL SISTEMA dará a las juntas de la terna los papeles «junta 1», «junta 2» y «junta
  3» en el orden de los selectores, que son los que usan el código de juntas y los modos (spec 005), sin
  perder su número propio.

**Analizador de combinaciones**

- **RF-16 a RF-26** (pasan a la spec 005): el analizador calcula las cuñas de cada terna (decisión de la
  propietaria 1). La 005 los recibe tal como estaban (habilitado con más de tres juntas, «Compute
  Combinations», una fila por terna y cuña, ordenar por dos criterios, filtrar por cuñas, resaltar la
  terna en su estereográfica, usar la elegida con deshacer, la más desfavorable, copiar y exportar, la
  lista guardada y desfasada, segundo plano con Cancelar) y usa de esta spec la lista de ternas (RF-13)
  y la función de RF-30.

**Importación**

- **RF-27** (evento): CUANDO el usuario elija «Import Joints...»/«Importar juntas...», EL SISTEMA leerá el
  fichero con la importación de OGR-CoreBlock (C-011: el proyecto o el texto de datos de las versiones 7 y 8
  del programa de redes estereográficas o el fichero de resultados de su versión 9, reconocidos por su
  contenido, o una tabla CSV) y ofrecerá qué
  importar («Sets»/«Familias»: la orientación media de cada familia; «Individual planes»/«Planos
  sueltos»: cada plano medido; «User planes»/«Planos del usuario»), «Weighted»/«Ponderado» (la media de
  las familias con los pesos de Terzaghi), «Replace»/«Sustituir» o «Append»/«Añadir» a las juntas que hay,
  y «Add duplicate planes»/«Añadir planos repetidos» (desmarcada: un plano igual a otro del fichero o, al
  añadir, a una junta que ya está, no entra); las juntas importadas toman la primera propiedad, entran en
  un paso «Import joints»/«Importar juntas» y se dice lo que entró y lo que no (filas omitidas con su
  línea —en un fichero de resultados, el número del polo— y su motivo, avisos y lo que el fichero trae y no
  se importa). Una familia sin plano medio no entra, y se dice por qué.
- **RF-28** (pasa a la spec 012): importar también la dispersión de cada familia (K de Fisher) para el
  análisis probabilístico.

**Lo que esta spec da al cálculo, la API y el fichero**

- **RF-29** (no deseado): SI dos juntas de la terna son paralelas (su intersección no existe para
  OGR-CoreBlock: `intersection_line` da `PARALLEL`, tolerancia 1e-4°), ENTONCES EL SISTEMA lo dirá en la
  pestaña de las juntas y en la API («Joints 2 and 5 are parallel: they form no wedge») (decisión 9).
- **RF-30** (ubicuo): EL SISTEMA dará en el núcleo una función con las tres juntas de la terna en el
  orden de sus papeles: su número, su orientación, su normal y su resistencia como la toma
  `block_equilibrium` de OGR-CoreBlock (modelo, cuatro parámetros y ondulación), y, si hay norma de
  diseño, la de cálculo (`design_joints` de la spec 003). La spec 005 la usa para sus cuñas.
- **RF-31** (ubicuo): EL SISTEMA dará en la API leer las juntas, la terna y las propiedades
  (`joints_get`, con el número de ternas y las juntas paralelas de la terna), fijarlas (`joints_set`, un
  paso «Joints»/«Juntas»), pasar a la terna siguiente o anterior (`joints_combination`, un paso «Joint
  combination»/«Combinación de juntas»), fijar en un paso «Input data» lo que acepta el diálogo de datos
  de entrada (`input_data_set`: el eje y los datos de la spec 003 y las juntas), y leer un fichero de
  juntas sin proyecto (`joints_import_read`) e importarlo (`joints_import`); cada cambio recalcula y un
  valor que no vale se rechaza por su ruta sin cambiar el proyecto.
- **RF-32** (ubicuo): EL SISTEMA guardará las juntas, la terna y las propiedades en el fichero (versión 4
  del formato, parte `joints`) y abrirá los de versiones anteriores con los valores de RF-2. La huella del
  modelo lleva solo lo que actúa: la orientación y la resistencia del modelo elegido de las tres juntas de
  la terna, en su orden; los nombres, colores y claves de las propiedades, las juntas sin usar, las
  propiedades sin usar y los parámetros de los modelos no elegidos se guardan pero no dejan desfasados
  los resultados.

**Ventana**

- **RF-33** (ubicuo): EL SISTEMA tendrá el menú «Joints»/«Juntas» con «Joint Orientations...»/
  «Orientaciones de juntas...» y «Joint Properties...»/«Propiedades de junta...» (abren «Datos de entrada»
  en su pestaña), «Import Joints...»/«Importar juntas...», «Previous Joint Combination»/«Combinación de
  juntas anterior» y «Next Joint Combination»/«Combinación de juntas siguiente»; «Datos de entrada» (spec
  003, RF-25) tendrá las pestañas «Joint Orientations»/«Orientaciones de juntas» (tabla, terna y
  estereográfica) y «Joint Properties»/«Propiedades de junta» (el editor), y aceptarlo pone todo en un
  paso «Input data», con Aceptar en gris y el motivo mientras algo no vale (menos de tres juntas, una
  propiedad sin nombre…).
- **RF-34** (ubicuo): EL SISTEMA mostrará en la barra de estado las tres juntas de la terna, cada una en
  su color con su número y su orientación («J1: 45/180  J2: 45/060  J3: 45/300»), y las pondrá al día con
  cada cambio (spec 001, RF-32 y decisión 14).

## Cambio del 2026-12-23 (Revisión 01, R01-23)

- **RF-35** (estado): MIENTRAS el modelo sea Mohr-Coulomb o la curva potencial, EL SISTEMA dirá bajo la resistencia a
  tracción (en la curva potencial, bajo d, diciendo que hace ese papel) que en una junta que se abre solo actúa ella, sin
  la cohesión ni la curva, y que con tensiones in situ la parte con más tracción que esa resistencia no resiste nada y el
  resto de las tres juntas resiste además al corte (decisión 16).

## Requisitos no funcionales

**Validación numérica** (regla 1; cada caso con su referencia externa):

- Ternas: C(5, 3) = 10 (Tutorial 15 del programa de referencia y la fórmula de su ayuda, «Multiple Joint
  Combinations») y C(10, 3) = 120; la lista de las 10 de cinco juntas en orden lexicográfico. Exacto.
- Geometría de la terna (regla 7; Goodman y Shi 1985, teoría de bloques): las tres juntas de la terna
  por un punto, del lado de abajo de las tres (código 111) y cortadas por un plano horizontal a la
  profundidad h, forman con `block` de OGR-CoreBlock un tetraedro; con tres juntas de igual buzamiento β
  separadas 120° en dirección, su base es un triángulo equilátero de inradio r = h/tan β y V = A·h/3 =
  √3·r²·h (la analítica de la spec 005). Cambiar la terna cambia el volumen; cambiar una junta sin usar,
  no. Tolerancia 1e-12 relativa.
- Resistencia (regla 7): con la propiedad por defecto, τ = c + σn·tan φ (Mohr-Coulomb) a una tensión
  normal dada; con Barton-Bandis, τ = σn·tan(JRC·log₁₀(JCS/σn) + φr) (Barton y Choubey 1977), a través
  de la función de RF-30 y de la resistencia de OGR-CoreBlock 005. Tolerancia 1e-12 relativa.
- Importación: la media de una familia simétrica respecto a un plano es ese plano (media vectorial de
  Fisher 1953) y, con «Ponderado», la de dos polos con pesos de Terzaghi 1/|cos θ| (Terzaghi 1965) es la
  suma vectorial ponderada; tolerancia 1e-9°.
- Lo que necesita cuñas (el analizador de RF-16 a RF-26 y la presión máxima del Tutorial 15) pasa a la
  spec 005.

**Otros**

- Rendimiento: la estereográfica del diálogo se redibuja en menos de 100 ms tras editar una celda con 30
  juntas (test de tiempos).
- API: tabla de juntas, terna, propiedades e importación son operaciones de la API (spec 015 las expone
  por MCP). Idiomas EN/ES; tema claro y oscuro.

## UX

Guía de interfaz (`spec/constitution/guia-de-interfaz.md`): B1 (tres juntas y una propiedad válidas
desde el primer segundo: RF-2), B2 (la estereográfica del diálogo se redibuja al teclear: RF-10), B4
(mismo color de junta en todas partes, siempre con su número: RF-6), B6 (órdenes de terna
deshabilitadas con su motivo: RF-13; borrar una propiedad en uso: RF-8; Aceptar en gris: RF-33), B8
(validación en la celda: RF-4), B9 (deshacer en vez de preguntar: RF-1, RF-27). Las juntas editables
desde el panel de la estereográfica (B3) son de la spec 011.

- [x] La acción está en un menú y en el buscador de órdenes.
- [x] Lo deshabilitado dice por qué.
- [x] Los colores de juntas coinciden con el resto de vistas y se distinguen sin color (número).
- [x] Cambiar un dato recalcula y redibuja (o muestra progreso y Cancelar).
- [x] Las entradas numéricas seleccionan al entrar y validan en línea.
- [x] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro.

## Casos límite

- Dos juntas de la terna paralelas (RF-29): no forman cuña; se dice. Casi paralelas (más de 1e-4°): son
  una terna válida; sus cuñas, si son demasiado finas, las filtra el tamaño mínimo (spec 003, RF-18).
- Dos juntas con el mismo rumbo (intersección paralela al eje o no): cuñas prismáticas (spec 005).
- Junta horizontal (dip 0) o vertical (dip 90): válidas.
- Terna con una junta perpendicular al eje del túnel: forma cuñas de frente pero no de perímetro (005).
- Menos de tres juntas: Aceptar en gris con el motivo; en la API y en el fichero, se rechaza.
- Borrar una junta de la terna: la terna vuelve a 1-2-3 y se dice (decisión 6).
- 30 juntas (4060 ternas): las flechas las recorren; el aviso del analizador es de la 005.
- Importación sin familias, con una sola o con menos de tres juntas al sustituir: se dice; con menos de
  tres juntas resultantes, no se importa nada.
- Un fichero que no es de juntas, de otra versión o una tabla sin columnas de orientación: se dice el
  motivo de OGR-CoreBlock y el proyecto no cambia.
- Ficheros de las versiones 1, 2 y 3 del formato: abren con las juntas por defecto.

## Fuera de alcance

- Cuñas formadas por más de tres juntas a la vez (no objetivo de la misión).
- El editor de propiedades de junta y sus criterios (OGR-CoreBlock 005 y 016a).
- El analizador de combinaciones (pasa a la 005) y «Calcular todas las combinaciones» en probabilístico
  (spec 012), con la dispersión de Fisher de cada junta (RF-28).
- Editar las juntas arrastrándolas en la estereográfica o desde el panel lateral (spec 011, B3), y la
  opción persistente de mostrar las juntas sin usar en la vista estereográfica (spec 011).
- Nombre de junta y color editable (decisiones 4 y 5).

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Los casos de «Validación numérica» en verde.
- Demostración manual del diálogo (las dos pestañas de juntas), la importación y la barra de estado en
  los dos idiomas y los dos temas (capturas offscreen).

## Decisiones de la reevaluación

**De la propietaria (2026-12-08)**

1. **El analizador pasa a la 005.** Calcula las cuñas de cada terna, que no existen hasta la 005: sus RF
   (16 a 26) y su validación con el Tutorial 15 van allí tal cual. Aquí quedan la lista de ternas, su
   contador y sus flechas, y la función que da al cálculo las juntas de una terna.
2. **Dependencias con la `v0.1.1`.** C-014 y C-016a se usan con la etiqueta fijada, que ya las trae, como
   en la spec 003.
3. **La importación entra ahora** con el código de C-011 de la `v0.1.1`; la dispersión de Fisher (RF-28)
   pasa a la 012, que trae el análisis probabilístico.
4. **Color fijo por número**, de la paleta de Okabe e Ito del núcleo; no se guarda ni se edita.

**Respuestas de la clarificación, con su evidencia**

5. **Desfasado: la tabla común.** La tabla de C-016a tiene número de fila, dip, dip direction, propiedad
   y las columnas numéricas o de lista del programa; no tiene columna de texto, de color ni órdenes de
   subir y bajar. El programa de referencia tampoco da nombre a las juntas (captura 042: «Joint | Dip |
   Dip Direction | Properties») ni las reordena. Se quitan de RF-1 el nombre, el color y subir y bajar.
6. **Ambigüedad: «numeración estable».** El número es la fila, como en el programa de referencia (su ayuda,
   «Joint Numbering»: «the joint ID numbering from the Input Data dialog»). Borrar una fila renumera las de
   después y la terna sigue a sus juntas; si se borra una de la terna, vuelve a 1-2-3 y se dice.
   Descartado: un identificador oculto que no cambia, que haría que «J4» no fuese la cuarta fila.
7. **Color en la tabla.** La tabla común no puede pintar la cabecera de fila: se pide a OGR-CoreBlock una
   decoración por fila (prompt en `../../Promps/`); mientras, el color está en los selectores de la terna,
   la estereográfica y la barra de estado, con el número.
8. **Contradicción con C-016a: borrar una propiedad en uso.** El editor común lo impide con su motivo (su
   spec, caso límite «Borrar una propiedad en uso»: «se impide con el motivo; reasignar sus juntas es una
   edición de la tabla»). RF-8 sigue al editor: no se reasigna en silencio.
9. **Umbral de juntas paralelas.** El de OGR-CoreBlock (`intersection_line`, `PARALLEL` con 1e-4°), el
   mismo que usará la geometría de las cuñas: un umbral propio de 1° dejaría ternas que el núcleo sí
   calcula. Las casi paralelas que den cuñas demasiado finas las quita el tamaño mínimo (003, RF-18).
10. **Contradicción con la regla 7.** Las propiedades y la terna no mueven un número hasta la 005. Se
    cumple como en la 003: la función de RF-30 lleva la terna a las pirámides de juntas de OGR-CoreBlock y
    la propiedad a su resistencia, y un test demuestra que cada dato mueve el número (y que una junta sin
    usar no).
11. **Desfasado: «Datos de entrada».** La spec 003 trajo el diálogo con su pestaña «General» y dejó dicho
    que las de juntas las trae esta spec (003, RF-25). Aceptarlo con juntas y eje cambiados debe ser un solo
    paso: de ahí `input_data_set` (RF-31).
12. **Desfasado: el menú «Juntas».** La spec 001 dejó el menú sin órdenes hasta esta spec (RF-31 de la
    001); RF-33 le da las suyas, que llevan al diálogo como en el programa de referencia (su menú
    «Statistics» tiene «Joint Orientations...» y «Joint Properties...» para el probabilístico; el
    determinista los tiene en «Input Data»).
13. **Lista guardada del analizador (antigua duda).** Pasa a la 005 con el analizador. Si allí se guarda
    con el proyecto (RF-25 antiguo), su huella tendrá que contar todas las juntas, no solo las de la terna
    (RF-32 de esta spec): se le anota.
14. **Ficheros de importación.** El filtro del diálogo es «todos los ficheros» y «tablas CSV»: el núcleo
    reconoce los ficheros por su contenido, y la regla 9 no deja escribir sus extensiones.
15. **Dispersión al importar** (RF-28) y la opción de cuñas de frente en el analizador (antigua duda):
    pasan a la 012 y a la 005.
16. **Qué da una junta que se abre** (RF-35, 2026-12-23). La resistencia al corte, con la cohesión, pide contacto; en una
    junta que la cuña deja actúa σt·A·sen θ (OGR-CoreBlock 006, RF-8; el manual de teoría de la referencia, §5.4 y §6.2,
    dice lo mismo). El programa de referencia suma además τ(σn = 0)·A·cos θ: la cohesión, o c + a·d^b en la curva
    potencial. Comprobado en quince cuñas de tres modelos: esa suma explica toda la diferencia, a 6e-5. **No se copia**:
    cuenta dos veces la misma unión y sube el FS hasta diez veces. Con tensiones in situ lo que se abre no resiste
    nada y el resto de las tres juntas resiste también al corte (spec 008, RF-13 y RF-14, decisiones 29 y 30), y sin
    decirlo la frase sería falsa. Es una nota
    visible y no un dato emergente porque la caja de un número usa el suyo para el motivo de un valor malo y lo borra
    al teclear.
17. **Los ficheros de las versiones 7 y 9** (RF-27, 2026-12-25; OGR-CoreBlock `v0.1.28` y `v0.1.29`). Los lee el núcleo por
    su contenido; aquí, lo que se dice:
    - El motivo de una versión que no se lee nombra las que sí. Si el fichero no dice la suya, se dice eso, sin un
      hueco donde iría el número. Un fichero cortado o dañado tiene su motivo (`archive_damaged`), también si es un
      proyecto.
    - En un fichero de resultados, «Pole {n}» / «Polo {n}» y no «Line {n}»: es la posición del polo en la lista, no una
      línea de texto. Allí la familia se cita por su nombre, y el aviso de una que no vale lo dice así.
    - Avisos nuevos: varias familias con el mismo nombre (el polo queda sin familia) y un peso de Terzaghi que no vale
      (ponderada, su familia se queda sin plano medio). Seis claves nuevas de lo que no se importa.
    - El ángulo mínimo de sesgo no viene en un fichero de resultados (NaN en el núcleo): este programa no lo lee, no lo
      enseña ni lo guarda. La API sigue dando JSON estricto, sin NaN.
    - `option_not_applicable` no se traduce: solo sale al pasar `views` o `min_bias`, y aquí no se pasan.
18. **Por qué una familia no tiene plano medio** (RF-27, 2026-12-25). La nota decía siempre «no tiene polos», también
    cuando los tenía. Ahora dice cuál de los tres motivos es: no tiene polos; con los pesos de Terzaghi, alguno de sus polos
    no tiene un peso válido; o todos tienen cantidad 0. Son los únicos que puede dar un fichero importado: las filas sin
    orientación o con una cantidad que no vale ya se han omitido.

## Dudas abiertas

- [DECIDIDO 2026-12-08, propietaria: el analizador y su lista pasan a la spec 005 (decisiones 1 y 13).]
- [DECIDIDO 2026-12-08 (decisión 9): juntas paralelas con el umbral de OGR-CoreBlock, 1e-4°.]
- [DECIDIDO 2026-12-08, propietaria: color fijo por número, paleta de Okabe e Ito de OGR-CoreBlock.]
- [DECIDIDO 2026-12-08 (decisión 15): cuñas de frente en el analizador, en la 005.]
