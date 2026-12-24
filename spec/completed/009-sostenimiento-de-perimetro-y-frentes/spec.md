# Spec 009 — Sostenimiento de perímetro y de frentes

> Estado: aprobada (2026-12-09) tras la reevaluación. La propietaria pidió reevaluarla contra el código, la
> bibliografía y la documentación, y seguir con plan, tareas e implementación hasta completarla. Las cuatro
> dudas abiertas se cierran con la evidencia de la referencia en «Decisiones de la reevaluación» (1 a 31), para su
> revisión.
>
> **Hecha (2026-12-09).** Validada con 689 tests en verde (`tasks.md`, «Validación»); la propietaria confirmó C-008 y
> C-016b con la `v0.1.2`, dio por buenas las decisiones de la reevaluación (1 a 31) y las capturas, y la cerró.
>
> **Cambio del 2026-12-19** (tras cerrarla, a petición de la propietaria): defecto de la Revisión 01 (R01-18), del lado
> inseguro. La eficiencia «Linear» toma como ẑ el eje de la excavación, no la vertical (decisión 32), y un bulón que la
> cuña acorta no da fuerza si su eficiencia se usa, con los tres métodos (decisión 33). Lo resolvió OGR-CoreBlock 008 en
> su `v0.1.15` (cambio del 2026-12-17, a petición de este programa); llega con la `v0.1.19` fijada (spec 001, decisión
> 49). Tareas T13 a T15.
>
> **Cambio (2) del 2026-12-20** (tras cerrarla, a petición de la propietaria): experiencia de uso de la Revisión 01
> (R01-08), trabajar sobre el propio sostenimiento. En los diseñadores, el botón derecho sobre un elemento da editarlo,
> borrarlo y sus propiedades, y fuera de todo las órdenes del diseñador; el doble clic lo edita (decisión 34); la edición
> tiene «Apply» (decisión 35); los diseñadores dibujan todos los bulones por defecto, con su propia visibilidad (RF-27
> cambiado; decisión 36); la barra de estado dice por qué no actúa un bulón recién puesto (decisión 37); la cuña que
> cortan las superficies se dibuja recortada, como en 3D (decisión 38); y el dato emergente de un bulón da su longitud en
> la cuña, su anclaje, su fuerza y su eficiencia (decisión 39). Tareas T16 a T21. Lo de las vistas 3D es de la spec 011
> (decisiones 59 a 62).
>
> **Cambio (3) del 2026-12-21** (tras cerrarla, a petición de la propietaria): compatibilidad y documentación de la
> Revisión 01 (R01-19). El convenio de los ángulos de un bulón no cambia (decisiones 6 y 7), y otro programa da trend y
> plunge al revés y el ángulo fuera del plano con el otro signo (decisión 40): los cuatro diálogos de bulón dibujan hacia
> dónde apunta con lo tecleado (RF-34, decisión 41) y el dato emergente de cada ángulo dice su sentido positivo (RF-35,
> decisión 42); la guía del servidor MCP lo dice a los agentes. Sin cambio de cálculo, formato, huella ni API. Tareas
> T22 a T26.
>
> **Cambio (4) del 2026-12-21** (tras cerrarla, a petición de la propietaria; Revisión 01, R01-28): el editor de
> propiedades de bulón en su modo de túnel, sin la nota del «método B», y los métodos de eficiencia en español
> (decisión 43). Tarea T27. Los bulones y la gunita de los diseñadores se dibujan a 3:1 del lienzo (spec 001, decisión
> 59).
>
> **Cambio (5) del 2026-12-21** (tras cerrarla, a petición de la propietaria, por el aviso de OGR-CoreBlock de la
> `v0.1.24`, fijada: spec 001, decisión 60): sin la eficiencia, un bulón que la cuña acorta en el modo F no da fuerza y
> falla por compresión (decisión 33, corregida); del lado seguro. Tarea T28.
>
> **Cambio (6) del 2026-12-22** (tras cerrarla, a petición de la propietaria): R01-11 de la Revisión 01. Cada diseñador
> enseña una barra con sus órdenes de añadir sostenimiento y de propiedades, con iconos (decisión 44, tarea T29).
>
> **Cambio (7) del 2026-12-23** (tras cerrarla, a petición de la propietaria): R01-24 de la Revisión 01. La pestaña de
> coeficientes de diseño del editor de bulones decía siempre «Ninguna», con todos a 1, aunque el proyecto tuviera norma:
> enseña ahora la del proyecto. «Bolt Information» dice que la fuerza es de cálculo (decisión 45, tarea T30). El cálculo era
> correcto y no cambia.

## Dependencias

> **Se comprueban antes de empezar cualquier fase de esta spec** (clarificación,
> plan, tareas, implementación), como dice la regla 10 de `AGENTS.md`. Si una
> dependencia **dura** no está hecha, no se empieza: se avisa a la propietaria
> con la lista de lo que falta. Una **blanda** no bloquea: la spec se hace sin
> ella y la conecta cuando llega (el plan dice cómo). Antes del plan, además, la
> spec se **reevalúa** contra el estado actual del código y de las specs de las
> que depende (`/sdd-clarify`): el software avanza y lo escrito hoy puede haber
> quedado atrás.

Fase 4 del roadmap de Block (`../../00_ROADMAP.md` desde la carpeta del
repositorio; no se versiona).

| Dependencia | Dónde | Tipo | Hecha cuando |
|---|---|---|---|
| C-008 Sostenimiento: bulones, gunita y presión | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta fijada trae su código (ver abajo) |
| C-016b Editores comunes (parte b: bulones y gunita) | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (su parte b) (roadmap «Hecho») **y** la etiqueta fijada trae su código (ver abajo) |
| I-005 Cuñas de perímetro y de frente | este repositorio | **dura** | `005-cunas-de-perimetro-y-de-frente` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-006 Superficie del terreno y superficies y planos de truncamiento | este repositorio | **dura** | `006-superficies-del-terreno-y-truncamiento` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-007 Agua | este repositorio | **dura** (añadida en la reevaluación: las fuerzas de los bulones dependen de la dirección de movimiento, que el agua cambia, y el lote en seco de su RF-18 lleva el sostenimiento) | `007-agua` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-008 Tensiones in situ | este repositorio | **dura** (añadida en la reevaluación: su RF-10 pasó aquí —las presiones como condición de contorno— y el FS con tensiones lleva el sostenimiento pasivo) | `008-tensiones-in-situ` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| C-009 Normas de diseño y coeficientes parciales | OGR-CoreBlock | blanda (ya está: la spec 003 la usa con la `v0.1.2`; decisión 24) | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta fijada trae su código |
| I-011 Vistas | este repositorio | blanda (RF-14, RF-27) | la 011 trae la vista 3D, donde se mueven los bulones sueltos y se ven los bulones en 3D |
| I-014 Informe | este repositorio | blanda (RF-26) | el informe repite el resumen del sostenimiento que esta spec deja en el modelo y en el resultado |

Comprobada el 2026-12-09: C-008 y C-016b están «Hecho» (2026-12-07 y 2026-12-08) en el roadmap de OGR-CoreBlock,
cuya columna «Versión» los pone en la 0.2.0; su código (`ogr_coreblock.support` y, en `ogr_coreblock.ui.editors`,
`BoltPropertiesEditor` y `ShotcreteEditor`) viene ya en la etiqueta fijada `v0.1.2` (el `CHANGELOG.md` de
OGR-CoreBlock publica la spec 008 en la `v0.1.0` y la 016 en la `v0.1.1`). Se usa con la `v0.1.2` por la misma
decisión de la propietaria del 2026-12-08 para las specs 003, 004 y 007 (regla 10, punto 2: el código de la
dependencia está en la etiqueta fijada aunque la columna diga una versión posterior); **confirmado por la
propietaria para esta spec el 2026-12-09**. I-005, I-006, I-007 e I-008 están en `spec/completed/` y el roadmap las
marca «Hecho» (2026-12-08 y 2026-12-09). El mapa del roadmap de Block (fila I-009: C-008, C-016b; C-009; I-005, I-006)
coincide con esta tabla salvo I-007 e I-008, que la reevaluación añade (decisiones 18 y 19).

La necesitan (dependencia dura): ninguna todavía (blanda: 011, 012, 014, 015).

Última reevaluación: 2026-12-09 (`/sdd-clarify`), contra las specs 001 a 008 terminadas y su código (las cuñas de
`core/wedges/` —`compute_wedges`, `_equilibrium` en un lote de `block_equilibrium`, la cuña como bloque de
OGR-CoreBlock con sus semiespacios `FREE`, `JOINT`, `PARTITION` y `CLIP` (`solid.py`), sus recortes por las
superficies y planos (`truncation.py`), la cuña de frente con su cara en z = 0 (`ends.py`), el lote en seco del agua
y el FS con tensiones (`stress.py`)—, los ejes locales (`excavation.frame`: X a la derecha, Y arriba, Z hacia quien
mira la sección), el vértice de la cuña de perímetro en z = 0, el cálculo de tensiones por elementos de contorno
(`stress/bem.py`), el formato 8, la API, la vista de la sección y sus órdenes de dibujo, el panel y «Wedge
Information»), OGR-CoreBlock `v0.1.2` (`support.bolt_crossing`, `bolt_forces`, `shotcrete_force`, `pressure_force`,
`mechanics.sliding_direction`, `block_equilibrium` con `active` y `passive`, `design.design_bolts` y
`design_shotcrete`, `ui.editors.BoltPropertiesEditor` y `ShotcreteEditor`), las specs 010 a 015 en borrador, la
ayuda del programa de referencia («Support Overview», los diseñadores de perímetro y de frentes, «Add / Edit / Delete
Bolt Pattern», «Spot Bolts», «Shotcrete», «Pressure», «Bolt Information», «Bolt Visibility», «Bolt Support Force»,
«Bolt Failure Modes», «Bolt Orientation Efficiency», «Shotcrete Support Force», «Active/Passive Force
Application», «Advanced Stress Settings», «Ground Surface», «Truncation Surface», «End Truncation Plane»), su
manual de teoría (§2 y el ejemplo del §7), sus Tutoriales 03, 06 y 09 con sus imágenes y sus ficheros de ejemplo y
el análisis de su interfaz (capturas 016, 056 a 060), todo en `../Referencias/`. Un prototipo del 2026-12-09 con las
funciones de OGR-CoreBlock reproduce los doce FS del Tutorial 03 y su bulón de ejemplo (decisión 1).

## Contexto y objetivo

La razón de calcular cuñas es sostenerlas. El programa de referencia tiene dos **diseñadores**: el de
perímetro (la sección con el contorno de cada cuña dibujado sobre ella) y el de frentes (la sección
vista de frente con las cuñas de frente). En el de perímetro se ponen **mallas de bulones** entre dos
puntos del contorno (longitud, orientación normal al contorno, por trend/plunge local, por ángulo con
el eje X local o radial desde un punto de perforación; separación en el plano y fuera del plano,
desfase y ángulo fuera del plano), **bulones sueltos**, **capas de gunita** y **presiones** por
tramos; en el de frentes, mallas por separación horizontal y vertical en uno o los dos frentes,
bulones sueltos, gunita y presión en todo el frente. Al poner una malla, avisa de la **altura máxima
de vértice** como guía de la longitud (análisis de interfaz del programa de referencia,
`../Referencias/`, capturas 016, 056–060; su ayuda, «Support»; su manual de teoría, fuerzas
pasivas; Tutoriales 03, 06 y 09). Esta spec define dónde va el sostenimiento en la excavación, cómo
corta a cada cuña y cómo entra en su equilibrio. Los tipos de bulón, su capacidad según la
intersección, la eficiencia por orientación, la gunita y la presión activa o pasiva son de
OGR-CoreBlock (spec 008), y sus editores, de su spec 016.

## Usuarios / actores

- Geotécnico que dimensiona el bulonado y la gunita de un túnel o una caverna.
- Revisor que comprueba qué bulones cosen cada cuña y con qué capacidad.

## Historias de usuario

- H1: Como geotécnico quiero poner una malla de bulones en la bóveda entre dos puntos y ver el FS
  nuevo de cada cuña.
- H2: Como geotécnico quiero saber la altura de las cuñas para elegir la longitud de bulón.
- H3: Como geotécnico quiero añadir gunita y presiones por tramos y ver su efecto.
- H4: Como geotécnico quiero sostener los frentes con su propia malla.
- H5: Como revisor quiero ver, por bulón, la longitud dentro de la cuña, la de anclaje, el modo de
  rotura y la eficiencia.

## Requisitos funcionales (EARS)

**Diseñadores**

- **RF-1** (ubicuo): EL SISTEMA tendrá la vista «Perimeter Support Designer»/«Diseñador de
  sostenimiento de perímetro» (Ctrl+7, en el menú «View»): la sección con el contorno de cada cuña de
  perímetro válida en su color y su número junto al vértice, y el sostenimiento de perímetro puesto; y
  «Opening Section»/«Sección» (Ctrl+1) para volver a la sección (decisión 2).
- **RF-2** (ubicuo): EL SISTEMA tendrá la vista «End Support Designer»/«Diseñador de sostenimiento de
  frentes» (Ctrl+8): la sección vista de frente con la cara de la cuña de frente elegida (cercano,
  lejano o las dos; en pozo, techo y fondo), su sostenimiento de frente y una leyenda con la gunita y la
  presión de los frentes.
- **RF-3** (estado): MIENTRAS no haya sección, o (para el de frentes) no se calculen las cuñas de frente
  (spec 003, RF-14), EL SISTEMA dejará deshabilitados el diseñador y sus órdenes con su motivo.
- **RF-4** (ubicuo): EL SISTEMA tendrá en el menú «Support»/«Sostenimiento» las propiedades de bulón y
  de gunita, añadir mallas, bulones sueltos, capas de gunita y presiones (de perímetro y de frentes),
  editar y borrar, y la información de bulones; cada orden de perímetro o de frente lleva al diseñador
  que le toca (decisión 2).

**Mallas de bulones en el perímetro**

- **RF-5** (evento): CUANDO el usuario añada una malla de perímetro, EL SISTEMA pedirá propiedad de
  bulón, longitud (2 m), orientación, ángulo fuera del plano (0°), separación en el plano (1,5 m) y
  fuera del plano (2,5 m) y desfase fuera del plano (0 m), y luego —con la orientación radial, primero
  el punto de perforación— el punto inicial y el final sobre el contorno, con enganche a vértices; un
  punto tecleado o picado fuera del contorno se toma en su punto más cercano del contorno.
- **RF-6** (ubicuo): EL SISTEMA dará cuatro orientaciones: normal al contorno, hacia la roca (por
  defecto), trend y plunge locales (decisión 6), ángulo con el eje X local de la sección (medido en
  sentido antihorario) y radial desde el punto de perforación; el ángulo fuera del plano inclina el
  bulón hacia +Z en el plano que contiene el bulón y el eje (decisión 7).
- **RF-7** (ubicuo): EL SISTEMA colocará los bulones desde el punto inicial a lo largo del contorno, en
  sentido antihorario, con la separación en el plano medida sobre los tramos, de modo que la malla
  empiece exactamente en el punto inicial y termine en el último bulón que quepa antes del final; un
  bulón en un vértice toma la normal del tramo que sigue (decisión 5); con el punto inicial igual al
  final, la malla da la vuelta entera.
- **RF-8** (ubicuo): EL SISTEMA repetirá la fila de bulones a lo largo del eje en z = desfase + k ·
  separación fuera del plano, con k entero, en toda la extensión a lo largo del eje de las cuñas de
  perímetro (el vértice de cada cuña está en z = 0; decisión 8).
- **RF-9** (ubicuo): EL SISTEMA mostrará en el diálogo de la malla la altura máxima de vértice de las
  cuñas de perímetro válidas (de las de frente, en el de frentes) como guía de la longitud (decisión 9).
- **RF-10** (ubicuo): EL SISTEMA dejará poner varias mallas, con propiedades, longitudes y
  separaciones distintas, y desfases que las intercalen.
- **RF-11** (evento): CUANDO el usuario recorra el contorno con el ratón al elegir el punto final, EL
  SISTEMA dibujará la malla provisional en sentido antihorario, con su número de bulones, y la letra
  «r» invertirá el sentido sin empezar de nuevo (mejora sobre la referencia, decisión 10).

**Bulones sueltos**

- **RF-12** (evento): CUANDO el usuario añada un bulón suelto de perímetro, EL SISTEMA pedirá
  propiedad, longitud (2 m), orientación (como en RF-6, salvo radial), ángulo fuera del plano y desfase z, y
  luego su punto sobre el contorno; la orientación por defecto es normal al contorno.
- **RF-13** (evento): CUANDO el usuario añada un bulón suelto de frente, EL SISTEMA pedirá el frente
  (cercano o lejano), propiedad, longitud y orientación (normal al frente o trend y plunge locales), y
  su punto dentro de la sección.
- **RF-14** (pasa a la spec 011, decisión 11): mover un bulón suelto en la vista 3D. Aquí el punto, el
  desfase y la orientación de un bulón suelto se editan con su diálogo (RF-28).

**Mallas, gunita y presión en los frentes**

- **RF-15** (evento): CUANDO el usuario añada una malla de frente, EL SISTEMA pedirá propiedad,
  longitud (1 m), orientación (normal al frente o trend/plunge locales), separación horizontal y vertical
  (1 × 1 m, en los ejes X e Y locales; la imagen del diálogo en la ayuda) y frente (los dos por defecto, cercano o lejano), y un punto dentro de
  la sección que fija la retícula; puede haber varias mallas de frente.
- **RF-16** (ubicuo): EL SISTEMA aplicará las capas de gunita de los frentes (una lista de propiedades
  de gunita) y la presión de los frentes (aplicada o no, magnitud, activa o pasiva) a toda la cara
  expuesta de las dos cuñas de frente.

**Gunita y presión en el perímetro**

- **RF-17** (evento): CUANDO el usuario añada una capa de gunita, EL SISTEMA pedirá su propiedad y su
  tramo entre dos puntos del contorno (en sentido antihorario, como RF-11); las capas pueden
  solaparse y cada una actúa por sí misma.
- **RF-18** (evento): CUANDO el usuario añada una presión, EL SISTEMA pedirá la magnitud (0,1 MPa), si es
  activa o pasiva (pasiva por defecto) y su tramo, o «Whole perimeter»/«Todo el perímetro».
- **RF-19** (no deseado): SI una presión nueva o editada se solapa con otra, ENTONCES EL SISTEMA no la
  pondrá, dirá con cuál se solapa y marcará el tramo solapado en la vista.
- **RF-20** (ubicuo): EL SISTEMA calculará la fuerza de presión sobre una cuña sumando, por cada
  polígono de su cara expuesta, la presión del tramo que lo cubre por el área cubierta, normal al
  polígono y hacia la roca (manual de teoría, §2.1.3 y §2.2.1).

**Intersección con las cuñas y equilibrio**

- **RF-21** (ubicuo): EL SISTEMA calculará, para cada bulón y cada cuña de su lado (de perímetro o de
  frente), si entra por la cara expuesta y sale por una cara de junta o de truncamiento, la longitud
  dentro de la cuña y la de anclaje fuera, y con OGR-CoreBlock (spec 008) su capacidad, su modo de
  deformación, su eficiencia y su modo de rotura, con las propiedades de cálculo de la norma (C-009);
  un bulón que corta varias cuñas actúa en cada una (decisión 12).
- **RF-22** (ubicuo): EL SISTEMA no dará efecto a un bulón que no corte ninguna cuña o que no salga de
  ella con anclaje.
- **RF-23** (ubicuo): EL SISTEMA recortará el bulón en la superficie del terreno y, en el techo de un
  pozo, en el plano del terreno; lo dejará pasar por la superficie y los planos de truncamiento, y un
  bulón que sale de la cuña por una cara de truncamiento actuará solo a tracción (spec 006, RF-6, RF-11,
  RF-13 y RF-18; decisión 13).
- **RF-24** (ubicuo): EL SISTEMA calculará, por capa, el peso de la gunita sobre cada cuña con el área
  expuesta que cubre y su resistencia al corte con la longitud de las trazas de las juntas en la parte
  cubierta, normal a cada polígono y hacia la roca (OGR-CoreBlock 008, `shotcrete_force`; decisión 14).
- **RF-25** (ubicuo): EL SISTEMA dará, en «Bolt Information»/«Información de bulones», por bulón que
  actúa: cuña, origen (malla o suelto y su número), propiedad, longitud en la cuña y su porcentaje,
  longitud de anclaje y su porcentaje, modo de rotura, eficiencia y fuerza, con un filtro de qué campos
  ver.
- **RF-26** (ubicuo): EL SISTEMA dará por cuña el FS con sostenimiento, el FS sin sostenimiento y la
  presión necesaria que queda con el sostenimiento puesto; el resumen en el informe es de la spec 014.
- **RF-30** (ubicuo, nuevo): EL SISTEMA meterá el sostenimiento en el equilibrio como el manual de
  teoría (§2, §3, §6): bulones, gunita y presión pasiva en la fuerza pasiva; peso de la gunita y presión
  activa en la activa; la dirección de movimiento, con la fuerza activa, y con ella la eficiencia de los
  bulones; con agua, también en el lote en seco (spec 007, RF-18); con tensiones in situ, en el FS con
  tensiones, que pasa a ser el mayor de sin sostenimiento, con sostenimiento y de caída (decisión 19).

**Visibilidad y edición**

- **RF-27** (ubicuo): EL SISTEMA tendrá en el menú «View» la visibilidad de bulones del diseñador: los
  que cortan cuñas (por defecto), todos o ninguno; y «Hide other patterns»/«Ocultar las otras mallas»
  en el diálogo de editar una malla. Los bulones en 3D son de la spec 011.
  [Cambio (2) del 2026-12-20, decisión 36] Los diseñadores tienen su propia visibilidad, **todos por defecto** (los que
  no actúan, atenuados); la de «los que cortan cuñas» por defecto queda para las vistas 3D. Las órdenes de «View» y el
  panel cambian la de la vista delante.
- **RF-28** (ubicuo): EL SISTEMA permitirá editar y borrar cada malla, bulón suelto, capa y presión,
  eligiéndolo en el diseñador, con deshacer; conservará el sostenimiento al mover vértices proyectando
  sus puntos sobre el contorno de cada momento; y al borrar la sección borrará el sostenimiento puesto
  (no sus propiedades) en el mismo paso (spec 002, RF-15).
  [Cambio (2) del 2026-12-20, decisiones 34, 35 y 37] También con el botón derecho y el doble clic sobre el elemento, y
  con «Apply» en su diálogo; al poner un bulón que no actúa, la barra de estado dice por qué.

**Propiedades, condición de contorno, fichero y API**

- **RF-29** (ubicuo, de la spec 008, RF-10): EL SISTEMA tendrá en el apartado avanzado de «Field
  Stress» la casilla «Apply pressures as boundary conditions»/«Aplicar las presiones como condición de
  contorno» (marcada por defecto): las presiones de perímetro actúan como tracciones normales en el
  contorno del cálculo de tensiones.
- **RF-31** (ubicuo, nuevo): EL SISTEMA tendrá las propiedades de bulón (editor común de OGR-CoreBlock,
  los bulones siempre pasivos) y una lista de propiedades de gunita con nombre y color (espesor,
  resistencia al corte, peso específico); una propiedad que usa algún sostenimiento no se borra (decisión
  15). Por defecto, una de cada: «Bolt Property 1» de anclaje mecánico (0,1 MN) y «Shotcrete Property
  1» (1 MPa, 10 cm, 0,026 MN/m³).
- **RF-32** (ubicuo, nuevo): EL SISTEMA guardará el sostenimiento en el fichero (formato 9); un fichero
  de la versión 8 abre sin sostenimiento y con la casilla de RF-29 marcada.
- **RF-33** (ubicuo, nuevo): EL SISTEMA dará todo el sostenimiento por la API: leerlo, poner las
  propiedades, añadir, editar y borrar cada elemento, y los bulones que actúan con sus datos.
- **RF-34** (ubicuo, nuevo; cambio (3) del 2026-12-21): EL SISTEMA dibujará en los diálogos de malla y de bulón suelto,
  de perímetro y de frente, hacia dónde apuntan sus bulones con los valores tecleados (decisión 41).
- **RF-35** (ubicuo, nuevo; cambio (3) del 2026-12-21): EL SISTEMA dirá en el dato emergente de cada ángulo de un bulón
  (trend y plunge locales, ángulo con X, ángulo fuera del plano) cuál es su sentido positivo (decisión 42).

## Requisitos no funcionales

- Validación con el manual de teoría del programa de referencia, ejemplo de cálculo (§7): túnel cuadrado
  de 3 × 3 m (eje 000/00), juntas 45/000, 45/060, 45/300, φ 35°, γ 2,7 t/m³, un bulón de 10 t vertical
  en el centro de la cuña de techo, eficiencia coseno: FS 0,933 (a 0,001).
- Validación con el Tutorial 03 (sección y juntas del Tutorial 01; malla normal al contorno de 5 m
  entre los vértices (277,5, 306) y (264,5, 303), bulón de anclaje mecánico de 0,1 MN), a 0,001: con
  1,5 × 2,5 m, techo 0 → 0,791, inferior izquierda 0,210 → 0,607, inferior derecha 1,059 → 2,511; con
  2 × 2 m, 0,716, 0,565 y 2,379; con 2 × 2 m, bulón Swellex y la capa de gunita de 1 MPa entre los mismos
  vértices, 3,482, 2,379 y 7,695; con la de 0,5 MPa, 2,053, 1,450 y 4,927 (sus imágenes). Su bulón de
  ejemplo: 0,08 m en la cuña (2 %), 4,92 m de anclaje (98 %), tracción, 0,088 MN, eficiencia 0,8754.
- Validación de la presión: con una presión pasiva en todo el perímetro igual a la presión necesaria
  que da el programa de referencia para una cuña (Tutorial 01: 0,031820 MPa el techo, 0,025947 MPa la
  inferior izquierda, FS de diseño 1), el FS de esa cuña es el de diseño (1e-6); con una presión
  pasiva p en todo el perímetro, la cuña de techo que cae tiene FS = p · |Σ a n|z / W; activa, la mitad de la que
  levanta su peso la deja caer (FS 0) y el doble la sostiene (decisión 29).
- Validación de la condición de contorno (RF-29): agujero circular sin campo con presión interior p:
  σr = p y σθ = −p en el contorno (solución de Lamé; Jaeger, Cook y Zimmerman 2007), a 2 % con 200
  elementos.
- Validación geométrica: en un tramo recto de longitud L con separación s, la malla tiene
  floor(L/s) + 1 bulones; en un círculo con malla radial desde el centro, todos los bulones son
  normales al contorno (1e-12).
- Rendimiento: añadir o editar una malla de 200 bulones recalcula y redibuja en menos de 400 ms.
- API: todo el sostenimiento es dato de la API (RF-33; spec 015). Idiomas EN/ES.

## UX

Guía de interfaz (`spec/constitution/guia-de-interfaz.md`): B11 (el sostenimiento pasivo sube el FS:
el FS sin sostener se ve al lado, RF-26), B4 (colores de cuña en el diseñador iguales a los del panel y
de 3D), B6 (diseñadores deshabilitados con motivo: RF-3), B2 (cada malla recalcula), B9 (deshacer en vez
de confirmar al borrar). Mejora sobre la referencia: picar los puntos al revés no obliga a empezar de
nuevo (RF-11, la letra «r»).

- [x] La acción está en un menú y en el buscador de órdenes.
- [x] Lo deshabilitado dice por qué.
- [x] Los colores de cuñas y bulones coinciden con el resto de vistas.
- [x] Cada número lleva su unidad.
- [x] Cambiar un dato recalcula y redibuja.
- [x] Las entradas numéricas seleccionan al entrar y validan en línea.
- [x] Escape cierra solo la orden activa; todo se deshace.
- [x] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro.

## Casos límite

- Malla con punto inicial igual al final: todo el contorno (RF-7).
- Separación mayor que el tramo: un solo bulón.
- Bulón más corto que la altura de la cuña que corta: sin anclaje fuera, sin efecto (RF-22; OGR-CoreBlock 008,
  RF-2).
- Bulón que corta dos cuñas: actúa en las dos, cada una analizada por sí misma (decisión 12).
- Desfase fuera del plano mayor que la separación o negativo: las filas son las mismas que con su resto (RF-8,
  decisión 8); no hace falta reducirlo.
- Presión de todo el perímetro con otra presión por tramo: solape, se rechaza (RF-19).
- Pozo: el frente de techo y el de fondo en lugar de cercano y lejano (spec 003); el plano del terreno del techo
  recorta los bulones del techo (RF-23).
- Propiedad de bulón o de gunita usada: no se borra (RF-31).
- Sección cambiada: los puntos guardados se proyectan sobre el contorno nuevo (RF-28); sección borrada: el
  sostenimiento puesto se borra con ella (RF-28).
- Cuña de frente no calculada (casilla de la spec 003): el sostenimiento de frente se conserva sin actuar.
- Cuña no válida (demasiado pequeña, recortada del todo): sin sostenimiento ni FS.
- Fichero de la versión 8: sin sostenimiento (RF-32).

## Fuera de alcance

- Tipos de bulón, capacidades y fórmulas (OGR-CoreBlock 008); normas y coeficientes parciales
  (OGR-CoreBlock 009).
- Cerchas, revestimientos de hormigón y curvas de convergencia-confinamiento.
- Variabilidad del sostenimiento y desfase aleatorio de la malla (spec 012).
- Mover bulones sueltos y ver los bulones en 3D, diagramas de fuerza sobre los bulones (spec 011, decisión 11).
- La base de datos de tipos comerciales de bulón (decisión 16).
- El resumen del sostenimiento en el informe (spec 014).
- Coeficientes parciales sobre las presiones de sostenimiento (decisión 24).

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Ejemplo del manual de teoría y Tutorial 03 reproducidos.
- Demostración manual de los dos diseñadores en túnel y en pozo, en los dos idiomas y los dos temas.

## Recibido de las specs 002, 003, 005, 006, 007 y 008 (reevaluación del 2026-12-09)

- De la 002: la sección antihoraria y sus tramos numerados (RF-20, RF-22), sus órdenes de dibujo con enganche
  (`gui/section_commands.py`) y el borrado de la sección en un paso que esta spec amplía (RF-15, su decisión 25).
- De la 003: los ejes locales (`excavation.frame.axes`), el modo pozo, la casilla de las cuñas de frente y la norma
  de diseño (`design_factors`).
- De la 005: las cuñas como bloques de OGR-CoreBlock (`solid.py`: semiespacios `FREE` de la excavación, `JOINT`,
  `PARTITION`; el vértice de la de perímetro en z = 0 y la cara de la de frente en z = 0), su equilibrio en un lote,
  la presión necesaria con `exposed` y sus datos (`Wedge`), el panel y «Wedge Information».
- De la 006: sus RF-6, RF-11, RF-13 y RF-18 (los bulones con las superficies y planos), las caras `CLIP` con su
  origen (`truncation.SOURCES`) y el plano del terreno en el techo de un pozo.
- De la 007: el lote en seco y la marca «el agua sube el FS» (RF-18), que ahora llevan el sostenimiento.
- De la 008: su RF-10 (decisión 15: la casilla y su efecto) y el FS con tensiones (`stressed_equilibrium`), que
  ahora toma la fuerza pasiva.

## Decisiones de la reevaluación

[PROPUESTO 2026-12-09 en la reevaluación, con su evidencia; la propietaria pidió adaptar la spec y seguir. Para
su revisión.]

1. **El cálculo es el de OGR-CoreBlock y reproduce la referencia** (evidencia): un prototipo con
   `bolt_crossing`, `sliding_direction`, `bolt_forces`, `shotcrete_force` y `block_equilibrium` sobre las cuñas de
   la 005 reproduce los doce FS del Tutorial 03 (sus imágenes) a la tercera cifra y su bulón de ejemplo (0,083 m,
   4,917 m, eficiencia 0,8754, 87,54 kN), y la presión necesaria del Tutorial 01 deja la cuña en su FS de diseño.
   Aquí solo se pone la geometría (dónde está cada bulón, qué parte de cada cara cubre cada capa) y se juntan las
   fuerzas: nada de fórmulas de sostenimiento.
2. **Diseñadores como modos de la vista de la sección** (RF-1 a RF-4): hasta que la 011 traiga el selector de diez
   vistas, «View» tiene «Opening Section» (Ctrl+1), «Perimeter Support Designer» (Ctrl+7) y «End Support Designer»
   (Ctrl+8), los atajos de la referencia (captura 016 y notas de la sesión); la vista es la misma (rejilla,
   enganches, zoom) y dibuja lo que toca a cada modo. Las órdenes de sostenimiento llevan al diseñador que les toca
   en vez de quedar grises (la referencia las deja grises fuera de él: un paso más sin necesidad, B6). La
   referencia pone atajos en un panel lateral; el panel es de la 011.
3. **Panel del diseñador**: el borrador pedía las órdenes también «en el panel de cada diseñador». El panel
   lateral es de la 011 (su RF-12, RF-13); aquí van en el menú «Support» y en el buscador de órdenes (regla 3).
4. **Puntos sobre el contorno** (RF-5, RF-28): se guardan como (x, y) y se proyectan sobre el contorno del momento
   al calcular y al dibujar; así una malla sobrevive a mover, añadir o borrar vértices sin reescribirse (la
   referencia guarda vértice y distancia, «vertex start / distance start», que se rompe al renumerar).
5. **Bulón en un vértice** (RF-7): toma la normal del tramo que sigue en sentido antihorario. Evidencia: con esa
   regla el prototipo da los FS del Tutorial 03, cuya malla empieza en el vértice (277,5, 306).
6. **Trend y plunge locales** (RF-6, RF-13, RF-15): la ayuda solo dice «el eje del túnel hace de acimut local».
   Se toma: trend medido en sentido horario, visto desde +Y, desde la dirección del eje (−Z) hacia +X; plunge
   positivo hacia −Y; así, en un túnel horizontal, trend global = trend del eje + trend local y plunge global =
   plunge local. En el frente lejano la componente Z se refleja, para que una malla de los dos frentes entre en la
   roca de los dos. *Anomalía de la referencia (regla 6)*: los bulones sueltos del fichero del Tutorial 06 (eje
   vertical) guardan trend y plunge locales que no encajan con ninguna convención simple (dos bulones
   perpendiculares al eje dan plunge 0 y ~90); no se puede contrastar más. *Cambio (3) del 2026-12-21: explicada en
   parte en la decisión 40 (guarda la recta de la roca a la boca).*
7. **Ángulo fuera del plano y ángulo con X** (RF-6): b̂ = cos β · b̂ₓᵧ + sin β · Z (la ayuda: «medido en el plano que
   contiene el bulón y el eje z, desde el bulón en el plano x-y»; el signo hacia +Z, hacia quien mira la sección, se
   elige aquí). El ángulo con X se mide en sentido antihorario desde +X; si apunta a la excavación, el bulón no
   corta nada (RF-22).
8. **Las filas a lo largo del eje** (RF-8; era duda abierta): z = desfase + k·s para todo k entero que deje el
   bulón a lo largo de la extensión z de alguna cuña de perímetro (ayuda: «z = 0 es el plano del vértice de cada
   cuña»; el Tutorial 09: «el desfase debería ser menor que la separación», solo una recomendación: k recorre los
   enteros y un desfase mayor da las mismas filas que su resto). Con longitud finita (spec 010), la misma regla
   dentro de la cuña ya limitada.
9. **Longitud propuesta** (RF-9; era duda abierta): la referencia solo escribe «Maximum apex height of perimeter
   wedges is 5.00 m» (captura 059) y el Tutorial 03 elige 5 m mirando las alturas; no hay fuente para una
   «longitud de anclaje mínima». Se muestra la altura máxima y no se propone ninguna longitud (inventarla sería
   una regla sin referencia). H2 se reescribe así.
10. **Sentido de los puntos** (RF-11, RF-17, RF-18): antihorario, como la referencia («si pica los puntos al revés,
    tendrá que empezar de nuevo»); la mejora: mientras se elige el segundo punto la letra «r» (y «Reverse
    Direction» en «Support») invierte el sentido; se guarda igual, con los puntos cambiados.
11. **RF-14 a la 011**: no hay vista 3D hasta la 011. Un bulón suelto queda del todo definido por su punto, su
    desfase z, su orientación (trend y plunge locales dan cualquier dirección) y su longitud, que su diálogo edita
    (RF-28); el arrastre en 3D y los bulones dibujados en 3D (RF-27) llegan con la 011.
12. **Un bulón que corta dos cuñas** (era duda abierta): cuenta en cada cuña que corta. Las cuñas de la referencia
    son alternativas (la mayor de cada código, cada una analizada sola) y pueden solaparse en el espacio (Tutorial
    09: «la cuña lateral corta la esquina del techo»); repartir un bulón entre ellas no tiene sentido.
13. **Superficies y planos** (RF-23, recibido de la 006): la ayuda: «los bulones no atraviesan la superficie del
    terreno», «sí la de truncamiento» y «la intersección bulón-junta puede caer en una cara de junta o de
    truncamiento». El bulón se acorta donde su proyección en la sección corta la superficie del terreno (y, en el
    techo de un pozo, donde corta el plano del terreno); una cara `CLIP` de truncamiento cuenta como cara de salida;
    el bulón que sale por ella no usa su resistencia al corte (spec 006, RF-13).
14. **Gunita en parte de la cara** (RF-24): la ayuda da la fórmula para la cara entera (τ · t · perímetro de la
    cara). Con una capa que cubre parte: el área y las trazas de junta de la parte cubierta de cada polígono de la
    cara expuesta, recortado por los dos planos que pasan por los extremos del tramo. Con la capa entera sobre la
    cara, es la fórmula de la ayuda (Tutorial 03, decisión 1). Varias capas suman cada una su capacidad y su peso
    («el orden de las capas no importa», ayuda de los frentes).
15. **Propiedades en uso** (RF-31): borrar una propiedad que usa una malla dejaría la malla sin propiedad; el editor
    común lo marca («used») y la lista de gunita no lo deja. Renombrar o cambiar el color no cambia ningún número
    (fuera de la huella).
16. **Tipos comerciales** («Common Types» de la referencia, la base de datos de un fabricante): fuera; nombrarla
    sería nombrar un producto y sus valores no tienen fuente pública aquí.
17. **Pasivos siempre** (RF-31): la ayuda: «los bulones y la gunita son siempre pasivos»; el editor común tiene la
    opción activo/pasivo de los taludes, que aquí se oculta y se guarda pasiva. La presión elige (RF-18).
18. **Agua** (I-007 pasa a dura): la dirección de movimiento, de la que dependen la eficiencia y el modo de cada
    bulón, se halla con la fuerza activa con agua; el lote en seco lleva el mismo sostenimiento.
19. **Tensiones** (I-008 pasa a dura): el manual (§8, paso 11) mete la resistencia de las tensiones en «las
    ecuaciones del §6»: el FS con tensiones es el mayor de sin sostenimiento, con sostenimiento, (−P · ŝ + Σ (J +
    T)) / (A · ŝ) con las mismas J de las tensiones, y de caída con P. La dirección de los bulones, con la del
    cálculo con tensiones.
20. **El FS sin sostenimiento** (RF-26, B11): el de la cuña con todo lo demás (agua, tensiones) y sin ningún
    sostenimiento; con sostenimiento puesto, el resultado da los dos. La presión necesaria es la que falta con el
    sostenimiento puesto: la referencia la baja al poner bulones (Tutorial 09: «la presión máxima ha bajado mucho»).
21. **Lado de cada sostenimiento**: el de perímetro actúa solo en las cuñas de perímetro y el de frente solo en
    las de frente (la referencia los separa en dos diseñadores y dos listas).
22. **Borrar la sección** (RF-28; la 002, su decisión 25, lo dejó para aquí): borra mallas, sueltos, capas y
    presiones de perímetro y de frente, y conserva las propiedades.
23. **Edición** (RF-28): elegir con un clic en el diseñador (cualquier bulón de una malla, un bulón suelto, la tira
    de una capa, las flechas de una presión); editar abre su diálogo con «Pick points again»/«Volver a picar los
    puntos»; borrar elige uno o varios y Intro los borra en un paso. El arrastre de los extremos de la referencia se
    sustituye por volver a picarlos o teclearlos.
24. **Norma de diseño** (C-009 blanda, ya disponible): las capacidades de los bulones con `design_bolts` y la
    resistencia de la gunita con `design_shotcrete`; el peso de la gunita, una acción permanente desfavorable
    (`design_load`). Las presiones van sin coeficiente: la referencia guarda dos campos de carga con cada presión
    («load_effect», «variable_action») que su ayuda no explica; se deja para cuando se decida.
25. **Condición de contorno** (RF-29): la presión p de un tramo de perímetro impone en los elementos de ese tramo la
    tracción −p·n̂ (n̂ hacia la excavación), activa o pasiva, en lugar de contorno libre; la casilla por defecto
    marcada como la referencia («apply pressures as BCs: yes» en sus ficheros de ejemplo). Sin presiones, la casilla
    no mueve nada; con ellas, mueve las tensiones (test de la regla 7).
26. **Formato 9** (RF-32): la parte `support` y el campo `pressures_as_boundary` de `stress`; la migración 8 → 9 da
    el sostenimiento por defecto (las dos propiedades, nada puesto) y la casilla marcada.
27. **Información de bulones** (RF-25): una ventana no modal como «Wedge Information», con su filtro de columnas
    (una preferencia del usuario, como el de cuñas); los «data tips» al pasar el ratón por un bulón son de la 011 (su
    RF-18).
28. **Visibilidad** (RF-27): un bulón del diseñador (una posición de la malla en la sección) se dibuja «cortando»
    si alguna de sus filas actúa en alguna cuña; la referencia tiene además visibilidad por modo de rotura, que va
    con la vista 3D (011).
29. **Validación de la presión activa y pasiva** (RNF): la cuña de techo del Tutorial 01, que cae, con una presión
    pasiva p en todo el perímetro tiene el FS de caída del §6.2 del manual, (−P · ŝ₀) / |A| = p · |Σ a n|z / W, exacto;
    activa, la presión resta de la fuerza motora y no da resistencia: con la mitad de la que levanta su peso sigue
    cayendo (FS 0) y con el doble no se mueve (manual, §2.1.3 y §6). Entre medias puede deslizar, porque la presión
    no es vertical.
30. **Tutoriales 06 y 09** sin números aquí: el 06 escala la cuña de techo (spec 010) y limita la longitud del túnel
    (spec 010); el 09 es probabilístico (spec 012). Sus mallas de frente y de perímetro se contrastarán allí.

31. **El FS sin sostenimiento con tensiones y presiones** (RF-26, RF-29): con «Aplicar las presiones como condición
    de contorno» marcada, el cálculo de tensiones lleva las presiones también al dar el FS sin sostenimiento (el campo
    es uno por proyecto); para ver el FS sin ningún efecto del sostenimiento, se desmarca la casilla.

## Decisiones del cambio del 2026-12-19 (Revisión 01, R01-18; OGR-CoreBlock `v0.1.19`)

Dependencia dura nueva: el cambio del 2026-12-17 de C-008 (`bolt_forces(..., axis=)` y su RF-23), «Hecho» en el
roadmap de OGR-CoreBlock en la `v0.1.15`; la `v0.1.19` fijada lo trae (spec 001, decisión 49).

32. **El eje de la eficiencia «Linear»** (RF-21, RF-25). La ayuda del programa de referencia da e = f / (f + g), con
    f = −b̂ · ŝ y g = |(b̂ × ẑ) · ŝ|, y escribe ẑ = (0, 0, 1) en los ejes de la excavación: es su eje, no la vertical
    (solo coinciden en un pozo). OGR-CoreBlock tomaba la vertical; desde la `v0.1.15`, `bolt_forces` recibe el eje en
    `axis`. `BoltSet` (`core/wedges/support.py`) guarda la Z local de la excavación (`frame[2]` de los ejes del
    cálculo, unitaria: el eje del túnel de cualquier trend y plunge, la vertical en un pozo) y `forces` la pasa; las
    cuñas de perímetro y las de frente usan la misma. Es el único punto por el que pasan los bulones de todo análisis
    (determinista, probabilístico, orientación, analizador y automatización). Evidencia: la variante de la Revisión 01
    con la malla del tutorial de sostenimiento y «Linear» da en la referencia FS 2,012, 0,473 y 0,620 en [3], [6] y [8];
    con la vertical, 2,484, 0,790 y 0,736 (del lado inseguro); con el eje, los de la referencia a 2,4e-12. Descartado:
    calcular g en este programa (es del núcleo) o un eje por bulón o por cuña (la ayuda lo define en los ejes de la
    excavación).
33. **Un bulón que la cuña acorta** (RF-21, RF-25). Con c = −b̂ · ŝ < 0 la cuña empuja el bulón hacia la roca. Con la
    eficiencia en uso, los tres métodos le dan eficiencia y fuerza nulas y modo de fallo «compression», salga por la
    junta que salga (OGR-CoreBlock 008, RF-23, `v0.1.15`). Antes, en una junta que se abre, el método binario le daba
    toda su capacidad: en la variante de la Revisión 01 con bulones de trend 240 y plunge 30 (trend 60 y plunge −30 en
    el convenio de la referencia), FS 0,253 en [6] frente a 0,210 de la referencia; ahora a 1,6e-14. **Sin la
    eficiencia, el bulón da su tracción entera**, como dice la ayuda (sin la eficiencia, e = 1 en todos los modos de
    deformación) y como hace el núcleo (su RF-11). Descartado: anularlo también sin eficiencia, que contradice esa
    ayuda sin un caso que lo respalde (ninguna variante tiene bulones que se acorten sin eficiencia). [Cambio (5) del
    2026-12-21: sin eficiencia, el modo F ya no da la tracción entera; abajo.]

Las 25 variantes de bulones de la Revisión 01 (los seis tipos, corte, sin eficiencia, desfase, orientaciones, las tres
eficiencias, separación y longitud) dan el FS de la referencia a 9e-10 como mucho. Ni el formato ni el modelo cambian;
los resultados guardados con otra versión del núcleo se recalculan al abrir (spec 001). El FS de un proyecto con
«Linear», o con bulones que la cuña acorta y la eficiencia binaria, cambia (del lado seguro).

## Decisiones del cambio (2) del 2026-12-20 (Revisión 01, R01-08)

Trabajar sobre el propio sostenimiento. La propietaria pidió el 2026-12-20 reevaluarlo contra el código, la
bibliografía y la documentación y llevarlo hasta el final (la spec de la revisión, fuera del repositorio, con su plan y
sus tareas). Dependencias comprobadas (regla 10): 006, 009 y 011 en `spec/completed/` y «Hecho»; de OGR-CoreBlock, lo
que trae la `v0.1.19` fijada (`support.force_diagram`, spec 008, RF-8). Sin cambio de formato ni de huella. Cambia
RF-27 (decisión 36) y amplía RF-28 (decisiones 34 y 35). La parte de las vistas 3D, en la spec 011 (decisiones 59 a
62). Tareas T16 a T21.

34. **El menú y el doble clic de cada elemento en los diseñadores** (RF-28; amplía la decisión 23). La ayuda del
    programa de referencia da en cada orden de edición y de borrado el atajo «right-click directly on …» (un bulón de
    la malla, el bulón suelto, la capa, la presión) y su tutorial de sostenimiento de perímetro se hace con él.
    - **El botón derecho sobre un elemento** da «Edit … N...», «Delete … N» (la malla entera: «It is not possible to
      delete individual bolts in a pattern»; un paso «Delete support» que se deshace) y sus propiedades («Bolt
      Properties...» sobre un bulón, «Shotcrete Properties...» sobre una capa; una presión no tiene propiedades aparte).
      Se elige lo más cercano al cursor dentro de la tolerancia de siempre: de dos mallas superpuestas, la del bulón más
      cercano. Sobre una cuña, después, su «Scale Wedge [n]...» (spec 010, RF-10).
    - **Fuera de todo sostenimiento**, el menú da las órdenes del diseñador delante: las propiedades y añadir (en el de
      frentes, sus tres). Son los atajos del panel del diseñador de la referencia, y con ellos el tutorial se hace sin el
      menú «Support» después de la malla.
    - **Con una orden en curso** (picar puntos, elegir para editar o borrar) el botón derecho no da el menú del
      sostenimiento: el clic es de la orden.
    - **El doble clic** sobre un elemento, sin orden en curso, abre su diálogo de edición; en otro sitio no hace nada
      nuevo.
    - Al volver a picar los puntos desde una vista 3D (spec 011, decisión 59), la ventana pasa antes al diseñador del
      elemento.
    Descartado: un panel de botones como el de la referencia (el panel lateral se acaba de compactar, spec 011, decisión
    56).
35. **«Apply» en la edición** (RF-28). Los seis diálogos de edición (malla, bulón suelto, capa, presión, malla y bulón de
    frente) tienen «Apply»: cambia el elemento con lo escrito en un paso que se deshace, recalcula con «Auto Compute»
    y deja el diálogo abierto (la ayuda: «to view the results of changes without closing the dialog»). OK aplica lo que
    falte (nada si ya está aplicado: no deja un paso vacío); Cancel cierra sin deshacer lo aplicado (Ctrl+Z lo deshace).
    «Apply» está gris con el motivo, como OK, mientras un dato no vale. Los diálogos de añadir no lo tienen (faltan los
    puntos). Descartado: solo en la malla y el bulón suelto, como la referencia (la capa y la presión se editan igual).
36. **Los diseñadores tienen su propia visibilidad de bulones, «todos» por defecto** (cambia RF-27). Con la de partida
    («los que cortan cuñas», común con las vistas 3D) el bulón que se acababa de poner desaparecía si no actuaba (en la
    Revisión 01, de seis bulones sueltos de un caso de túneles que se cruzan se veían tres; de una malla, tres de
    doce). La
    preferencia nueva `designer_bolt_visibility` (todos por defecto, los que cortan, ninguno) es la de los dos
    diseñadores: los que no actúan se dibujan atenuados y los puntos de los frentes que no actúan, huecos. La de siempre,
    `bolt_visibility`, sigue siendo la de las vistas 3D y del DXF 3D, con «los que cortan cuñas» por defecto (la
    referencia: «By default, only bolts that intersect the wedges are displayed»). Las órdenes de «View» y el desplegable
    del panel cambian la de la vista delante y marcan la suya; fuera de un diseñador o una vista 3D están grises con su
    motivo. Descartado: cambiar el defecto de la común (las vistas 3D dibujarían todas las filas de las mallas); que
    «los que cortan» y «todos» dibujen lo mismo en el diseñador (regla 7).
37. **El aviso del bulón que no actúa**. Tras añadir o cambiar una malla o un bulón suelto (de perímetro o de frente,
    también al soltar el asa de un bulón suelto en 3D), en cuanto el resultado es del modelo (en seguida con «Auto
    Compute»; si no, tras «Compute»), si ningún bulón suyo actúa en ninguna cuña la barra de estado dice por qué, leído
    en la sección (`core/support/crossing.py`, sin Qt): cruza en la sección el contorno de una cuña (sus piezas, si las
    superficies la cortan) y sale de él, pero no en 3D, porque la cuña no llega a su sitio a lo largo del eje; entra y
    acaba dentro, sin anclaje (RF-22); un bulón de frente está en la cara de una cuña pero no sale de ella; o no toca
    ninguna. Si alguno actúa, no dice nada. Descartado: calcular el cruce aparte del cálculo (daría otra respuesta que
    el equilibrio).
38. **La cuña recortada en el diseñador** (RF-1). Una cuña de perímetro que cortan las superficies (spec 006, RF-3,
    RF-10) se dibuja con el contorno de cada pieza del resultado (`pieces`), no con el de su región entera: son las que
    dan el sólido que dibujan las vistas 3D. Su número va en el punto de la cuña recortada más cercano a su vértice (el
    vértice puede quedar fuera). El clic sobre ella (su menú, su dato emergente) mira las piezas. Las de frente no las
    cortan superficies.
39. **El dato emergente de un bulón del diseñador** (spec 011, RF-18). Con «Max», además de la propiedad, la longitud y
    el espaciado, una línea por cada cuña en que actúa esa posición de la malla (pueden ser varias filas en varias
    cuñas, decisión 12): «Roof [8]: wedge length 0.083 m, anchorage 4.917 m, 0.08754 MN, efficiency 0.8754, Tensile»,
    hasta cuatro y «… and N more»; si no actúa en ninguna, «It acts on no wedge». Es el bulón de la imagen del tutorial
    de sostenimiento (0,08 m, 4,92 m, 0,088 MN y 0,8754 en ella, con dos decimales).

## Decisiones del cambio (3) del 2026-12-21 (Revisión 01, R01-19)

Compatibilidad y documentación. La propietaria pidió el 2026-12-21 reevaluarlo contra el código, la bibliografía y la
documentación y llevarlo hasta el final (la spec de la revisión, fuera del repositorio, con su plan y sus tareas).
Dependencias comprobadas (regla 10): 009 y 015 en `spec/completed/` y «Hecho»; de OGR-CoreBlock, nada nuevo (la
`v0.1.19` fijada). Sin cambio de cálculo, de formato, de huella ni de API. Tareas T22 a T26.

40. **El sentido de los ángulos de un bulón se conserva y se dice** (RF-6, RF-13, RF-15). Este programa da el bulón de su
    boca hacia la roca (decisiones 6 y 7). El programa de referencia da una sola recta, de la roca al hueco, y el ángulo
    fuera del plano positivo hacia el sentido del eje (−Z aquí). Evidencia, contra sus resultados (las variantes de la
    Revisión 01 sobre el tutorial de sostenimiento de perímetro): sus FS se obtienen aquí con trend + 180 y el plunge con
    el signo cambiado en el perímetro y en el frente cercano (tres variantes de trend y plunge, a 3,3e-13), con 180 − trend
    y el mismo plunge en el frente lejano (aquí se refleja en Z; a 3,3e-4, como el cercano), y con el ángulo fuera del
    plano cambiado de signo (tres variantes, a 1,7e-11; sin cambiarlo, hasta 0,31 de diferencia). En el perímetro el
    signo de Z del trend no lo distingue ningún FS (los bulones de esas variantes no actúan o no tienen Z); en los
    frentes, sí, y la ayuda define igual los dos. Su tutorial de túneles que se cruzan (un pozo) guarda, junto a cada
    bulón suelto, su boca, su punto en la roca y un trend y un plunge: en los cuatro no verticales en la sección son los
    de la recta de la roca a la boca, lo que explica en parte la anomalía de la decisión 6; los dos que bajan en −Y no
    encajan (una dirección en la que el trend no existe, en datos que el cálculo no usa). **Se conserva el convenio de
    este programa**: el de trend y plunge es el uso geológico; el del ángulo fuera del plano, el que ya escriben los
    ficheros, la API y las hojas de automatización. Descartado: adoptar el de la referencia (contrario a ese uso; para
    el ángulo, que haría coincidir su sentido positivo con el de trend 0, haría falta un formato nuevo que cambie de
    signo todo ángulo guardado, y una hoja de automatización ya escrita daría otro bulón sin avisar; queda para la
    propietaria). Los tests de la convención contra la referencia: `tests/test_bolt_orientation_sense.py`.
41. **El dibujo de los diálogos de bulón** (RF-34). Los diálogos de malla y de bulón suelto, de perímetro y de frente,
    tienen a la derecha del formulario un dibujo que cambia al teclear (cada caja y cada desplegable):
    - «En la sección», mirando a lo largo del eje hacia el frente lejano (X a la derecha, Y arriba, Z hacia quien
      mira): el contorno y cada bulón desde su boca con su longitud; uno paralelo al eje, ⊙ si sale hacia quien mira y ⊗
      si se aleja.
    - En el perímetro, «En el plano del bulón y del eje»: el contorno como una línea con la roca a un lado, el eje
      dibujado y nombrado, los frentes cercano y lejano a sus lados y el bulón de referencia (el primero de la malla) con
      su inclinación fuera de la sección; en los frentes, «De lado»: las dos caras y el bulón de referencia de cada
      frente entrando en su roca. En un pozo el eje va vertical, el techo arriba y la solera abajo.
    - Al añadir, los puntos se picarán después: la malla se dibuja en todo el contorno desde su punto más alto, el
      bulón suelto en ese punto, el punto de perforación y el de la retícula de frente en el centro de la sección, y lo
      dice una línea bajo el dibujo. Al editar, con sus puntos tecleados.
    - Con un valor que no vale, el dibujo se queda con lo último válido, atenuado.
    La geometría es la del cálculo, sin Qt (`core/support/preview.py`, con `pattern_positions`, `spot_position`,
    `end_grid` y `end_direction`); una malla de más de 240 bulones dibuja uno de cada k (la misma malla). Descartado: una
    imagen fija con los ejes (no dice hacia dónde va este bulón); dibujarlo bajo el formulario (la malla al editar no
    cabría en 768 px de alto).
42. **El dato emergente de cada ángulo** (RF-35). El trend y el plunge locales, el ángulo con X y el ángulo fuera del
    plano dicen, en la caja y en su etiqueta, su sentido positivo en los ejes de la sección y entre paréntesis en un
    túnel y en un pozo; el trend, que en un túnel horizontal el del eje más el local es el del bulón; el trend y el
    ángulo fuera del plano de perímetro, cómo pasar un dato del convenio contrario (trend + 180° y el plunge con el signo
    cambiado; el ángulo con el signo cambiado), y el trend de frente, que el lejano es el reflejo del cercano. Con un
    valor que no vale, el motivo primero y la explicación debajo (la caja de OGR-CoreBlock escribe allí su motivo). La
    guía del servidor MCP (`INSTRUCTIONS` y `GUIDE`) lo dice a los agentes, con la regla del frente lejano; las
    descripciones de las herramientas no cambian (el contrato de la spec 015). Descartado: una nota fija en el diálogo.

## Decisiones del cambio (4) del 2026-12-21 (Revisión 01, R01-28)

43. **El editor de bulones en su modo de túnel y los métodos de eficiencia en español** (RF-31). La decisión 17 ocultaba
    a mano la elección «activo/pasivo» del editor común, pero dejaba visible la nota que la acompaña: «Pasivo (método
    B): la fuerza del bulón cuenta entre las resistentes…», que hablaba de un método B que no se puede elegir. El
    editor de OGR-CoreBlock tiene un modo para túneles (`application=False`, su RF-25) que oculta la fila y la nota y
    guarda las propiedades pasivas: es el que se usa ahora. «Cosine Tension/Shear» y «Linear Tension/Shear» se dejaban
    en inglés como el núcleo; ahora «Coseno (tracción/corte)» y «Lineal (tracción/corte)» en el catálogo del programa,
    que se registra después del del núcleo y lo sustituye aquí (el editor y el informe). Pedido a OGR-CoreBlock
    (`Promps/2026_12_21_infrablock_pide_coreblock_metodos_de_eficiencia_en_espanol.md`, blanda); un test compara el
    español del programa con el del núcleo en las claves comunes y solo admite las diferencias que dice, con su
    porqué (seis de antes, que la propietaria tiene anotadas). [Cambio del 2026-12-24: el núcleo los trae en español
    desde la `v0.1.26`; las dos claves siguen aquí para el informe de la API (spec 001, decisión 72).]

## Decisiones del cambio (5) del 2026-12-21 (OGR-CoreBlock `v0.1.24`)

Dependencia dura nueva: el cambio del 2026-12-20 de C-008 (spec 008 de OGR-CoreBlock, RF-11 y RF-15), publicado en la
`v0.1.24` y fijado (spec 001, decisión 60). Lo decidió la propietaria el 2026-12-20, corrigiendo para el modo F su
decisión del 2026-12-17 (la que siguió esta decisión 33); es el punto 2 de lo que este programa pidió con su R01-18.

33. (corrección) **Sin la eficiencia, un bulón en el modo F no da fuerza** (RF-21, RF-25). Un bulón que no es de fuerza
    simple, que la cuña acorta saliendo por la junta por la que desliza (el modo F), sin cortante y de una cuña que se
    mueve, da **fuerza 0 y modo de fallo «compression», se use o no la eficiencia** (`bolt_forces` del núcleo). Sin la
    eficiencia siguen dando su tracción entera el modo E y el bulón que se acorta por una junta que se abre (modos A y
    C); no cambian el cortante, la eficiencia, el bulón de fuerza simple ni la cuña que no se mueve. Antes, sin la
    eficiencia, el modo F daba la tracción entera, que empuja la cuña a favor del deslizamiento (del lado inseguro).
    En `W11` sin eficiencia (bulones de trend 240 y plunge 30 sobre el tutorial de sostenimiento), de los 17 bulones de
    la cuña [6], 12 están en el modo F y dan 0 kN y «compression»; los otros 5 siguen con sus 100 kN; el FS de [6] pasa
    de 0,3568 a 0,2533, por encima del 0,2101 de la eficiencia binaria (el de la referencia, que no cambia). No hay caso
    de la referencia con bulones que se acorten sin eficiencia (ninguna variante de la Revisión 01 lo tiene); el núcleo
    lo valida contra la verificación de rotura plana que midió OGR SupraBlock (FS 0,49 con el bulón de 3000 kN a 60°,
    el del bloque sin bulón). Ni el formato ni el modelo cambian; los resultados guardados con la `v0.1.19` salen
    desfasados (spec 001, decisión 3). Descartado: mantener aquí la tracción entera del modo F (el cálculo es del
    núcleo, y la propietaria lo decidió así).

## Decisiones del cambio (6) del 2026-12-22 (Revisión 01, R01-11)

44. **Una barra en cada diseñador** (RF-1, B7). Las órdenes de sostenimiento solo estaban en el menú «Support» y en el
    menú contextual de los diseñadores (decisión 34); la referencia enseña en sus diseñadores los botones de bulones,
    gunita y presión. Ahora el diseñador de perímetro enseña una barra «Perimeter Support» / «Sostenimiento del
    perímetro» con Add Bolt Pattern…, Add Spot Bolt…, Add Shotcrete Layer…, Add Pressure…, Bolt Properties… y Shotcrete
    Properties…, y el de frentes una «End Support» / «Sostenimiento de los frentes» con Add End Bolt Pattern…, Add End
    Spot Bolt…, End Shotcrete and Pressure… y Bolt Properties…. Cada una solo se ve en su diseñador (no está en el menú
    de las barras: la decide la vista); sus órdenes siguen en «Support» (regla 3) y grises con su motivo donde no
    valen. Los iconos son los de la suite donde los hay (`support_pattern`, `add_support`, `define_support`) y, si no,
    claves de este programa registradas en el catálogo de OGR-GUI (`icons.register`, Font Awesome 6 Free), rehechos al
    cambiar el tema. Descartado: una barra fija (son órdenes de los diseñadores).

## Decisión del cambio (7) del 2026-12-23 (Revisión 01, R01-24)

45. **La norma del proyecto en los bulones** (RF-25, RF-31).
    - **Defecto**: el editor de bulones de OGR-CoreBlock enseña los coeficientes de anclaje de la norma que se le da, y este
      programa no se la daba. La pestaña decía «Design factors (No standard)» y 1 en los tres con cualquier norma. Ahora
      recibe la del proyecto, y el texto de a qué se aplica cada coeficiente (spec 003, decisión 25).
    - **«Bolt Information»** dice, con norma, que la fuerza de cada bulón es un valor de cálculo, con sus capacidades
      divididas por los coeficientes de anclaje.

## Dudas abiertas

Ninguna (las cuatro del borrador se cierran en las decisiones 8, 9, 12 y en RF-15: varias mallas de frente, cada
una en uno o en los dos frentes).
