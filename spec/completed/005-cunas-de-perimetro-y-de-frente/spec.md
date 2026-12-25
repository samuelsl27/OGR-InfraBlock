# Spec 005 — Cuñas de perímetro y de frente

> Estado: aprobada (2026-12-08) tras la reevaluación. La propietaria pidió reevaluarla contra el
> código, la bibliografía y la documentación, y seguir con plan, tareas e implementación hasta
> completarla. Contestó las cuatro dudas que eran suyas (la longitud finita, el rendimiento, el
> analizador y el caso de contraste) y corrigió el requisito de rendimiento a la vista de las medidas; el
> resto de las respuestas están en «Decisiones de la reevaluación», con su evidencia, para su revisión.
>
> **Hecha (2026-12-08).** Validada con 446 tests en verde (`tasks.md`, «Validación»); la propietaria dio
> por buenas las capturas y las decisiones de la reevaluación (5 a 10) y la cerró.
>
> **Corrección del 2026-12-13** (tras cerrarla, a petición de la propietaria, sin spec aparte): con el panel bajo
> en altura, los avisos de debajo de la lista se cortaban arriba y abajo (RF-22; decisión 11; tareas T15 y T16).
>
> **Cambio del 2026-12-17** (tras cerrarla, a petición de la propietaria, por los avisos de OGR-CoreBlock de
> resistencia y de normas): dos defectos de la Revisión 01, del lado inseguro. El ángulo de Barton-Bandis se limita a
> 70° siempre que lo pase (R01-17; decisión 12) y el coeficiente de la presión de agua de la norma multiplica el agua
> antes del equilibrio (R01-31; decisión 13). Tareas T17 a T20.
>
> **Cambio del 2026-12-18** (tras cerrarla, a petición de la propietaria): defecto crítico de la Revisión 01, del lado
> inseguro. En una sección no convexa la cuña de frente podía salir mucho menor que la mayor que cabe, sin aviso (R01-01;
> decisión 14). Tareas T21 a T25.
>
> **Cambio del 2026-12-19** (tras cerrarla, a petición de la propietaria): al cerrar R01-17 de la Revisión 01 se halla
> que el tope de Barton-Bandis con las tensiones in situ no tenía test y que el informe no lo decía. Lo primero se
> comprueba aquí (decisión 15, tareas T26 y T27); lo segundo es la decisión 40 de la spec 014.
>
> **Cambio del 2026-12-20** (tras cerrarla, a petición de la propietaria): al cerrar R01-31 de la Revisión 01 se halla
> que el coeficiente del agua de la norma no tenía test en el probabilístico, el barrido de orientaciones, la
> automatización ni las tensiones in situ, y que los resultados guardados antes de la decisión 13 abrían como al día.
> Decisión 16, tareas T28 a T31.
>
> **Cambio (2) del 2026-12-20** (tras cerrarla, a petición de la propietaria): defecto de la Revisión 01 (R01-03), con
> un punto del lado inseguro. Las colas finas de una cuña a lo largo de una arista casi paralela al eje se perdían con la
> tolerancia del núcleo (longitud z, trazas y persistencias mucho menores; la decisión 6 (c) lo atribuyó a la
> referencia y se equivocó), la traza de una junta paralela al eje que acaba en un vértice salía 0 y no la limitaba su
> límite, y una cuña con una púa en su región se perdía entera con un motivo falso. Decisión 17, tareas T32 a T37.
>
> **Cambio (3) del 2026-12-20** (tras cerrarla, a petición de la propietaria): defecto de experiencia de uso de la
> Revisión 01 (R01-07). La lista de cuñas recibía 56 px y no se leía entera ninguna cuña; los avisos ocupaban más que
> ella. La lista pasa a ser una tabla (los números en columnas con la unidad en la cabecera, las palabras y los avisos
> de cada cuña en una línea debajo) y los códigos y frentes que no forman cuña se pliegan en una línea que se abre
> (RF-22, RF-23; decisión 18; tareas T38 a T40). El alto que recibe el panel es de la spec 011 (decisión 56).
>
> **Cambio del 2026-12-21** (tras cerrarla, a petición de la propietaria): mejora de la Revisión 01 (R01-04). Las cuñas
> de menos de 1e-4 m³ (astillas que las juntas cortan del contorno, de 0,3 mm de alto) eran válidas y pasaban a ser «la
> más crítica»; la referencia no las da. Una cuña de menos volumen que la despreciable del modelo (1e-4 m³ por defecto,
> dato de la spec 003, decisión 20) no es válida y lo dice (RF-17; decisión 19; tareas T41 a T43).
>
> **Cambio (2) del 2026-12-21** (tras cerrarla, a petición de la propietaria): mejora de la Revisión 01 (R01-06). Cuando
> la cara de una cuña de frente cabe igual de grande en varios sitios (desliza entre dos hastiales), el programa lineal
> daba un extremo, y con un bulón suelto, agua por cota o presión de frente su FS dependía de ese azar. La cara se pone
> en el medio de su recorrido, y la cuña dice que su posición no es única, entre qué límites y si un bulón suelto la
> alcanza en él (RF-8; decisión 20; tareas T44 a T48). Lo mismo para las escaladas, decisión 32 de la 010; la fila del
> informe, decisión 41 de la 014.
>
> **Cambio (3) del 2026-12-21** (tras cerrarla, a petición de la propietaria, por el aviso de OGR-CoreBlock de la
> `v0.1.23`, fijada con la `v0.1.24`: spec 001, decisión 60). El núcleo mide ya las partes finas por su espesor (su spec
> 004, RF-15 a RF-17, lo que pidió la decisión 17): las colas se miden con su tolerancia por defecto, y el paso fino de
> este programa se queda como red de seguridad (decisión 17, corregida). Tarea T49.
>
> **Cambio del 2026-12-22** (tras cerrarla, a petición de la propietaria): Revisión 01, R01-10. Las cuñas 1 a 8 tenían los
> mismos colores que las juntas; tienen ahora otros diez (RF-24; decisión 21; tareas T50 y T51). Dónde va su número en 3D
> es de la spec 011 (decisión 65).
>
> **Cambio del 2026-12-23** (tras cerrarla, a petición de la propietaria): Revisión 01, R01-12. El analizador de
> combinaciones enseña siempre las columnas de sus dos criterios, su resumen es el de la lista que se ve, puede dar una
> fila por terna, y usar una terna ya no deja la lista desfasada; cambiar una junta de fuera de la terna, que no la
> marcaba, sí (RF-28, RF-29, RF-31, RF-32; decisiones 22 y 23; tareas T52 a T55).
>
> **Cambio (4) del 2026-12-23** (tras cerrarla, a petición de la propietaria): Revisión 01, R01-15. Con un sostenimiento
> pasivo, una cuña podía decir que deslizaba sobre una junta con la fuerza normal negativa. La normal de una junta que no
> está en contacto es 0, y la cuña cuyo FS es el de caída cae (RF-11, RF-15; decisión 26; tareas T61 a T63). Ningún FS
> cambia.
>
> **Cambio (5) del 2026-12-23** (tras cerrarla, a petición de la propietaria): Revisión 01, R01-24. Con una norma de diseño,
> el peso y la fuerza de agua que se enseñan son característicos y las demás fuerzas, de cálculo, y nada lo decía. Ahora se
> dice, con el coeficiente (RF-10, RF-11; decisión 27; tareas T64 a T66). Ningún número cambia.
>
> **Cambio del 2026-12-24** (tras cerrarla, a petición de la propietaria): el proceso podía cerrarse con una violación de
> acceso, o dejar de responder, al calcular cuñas desde hilos que terminan, como los del servidor MCP. Los programas
> lineales se resuelven en un único hilo que no termina (requisitos no funcionales; decisión 28). Ningún número cambia.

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
| C-004 Poliedros convexos y teoría de bloques | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.1.0` o posterior |
| C-005 Resistencia de juntas | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.1.0` o posterior |
| C-006 Equilibrio de bloque rígido | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.1.0` o posterior |
| I-002 Sección de la excavación | este repositorio | **dura** | `002-seccion-de-la-excavacion` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-003 Eje de la excavación y modo de análisis | este repositorio | **dura** | `003-eje-y-modo-de-analisis` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-004 Juntas y combinaciones | este repositorio | **dura** | `004-juntas-y-combinaciones` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| Partes convexas en lote en `geometry.block` | OGR-CoreBlock | blanda (decisión 2) | OGR-CoreBlock la publica en una etiqueta y este repositorio la fija: el requisito de rendimiento con 200 vértices baja de 600 a 100 ms |

Comprobada el 2026-12-08: C-004 (2026-12-06), C-005 y C-006 (2026-12-07) están «Hecho» en el roadmap de
OGR-CoreBlock con la versión 0.1.0, y la etiqueta fijada en `pyproject.toml` es `v0.1.1`; I-002, I-003 e
I-004 están en `spec/completed/` y el roadmap las marca «Hecho» (2026-12-08). El mapa del roadmap de Block
(fila I-005: C-004, C-005, C-006; I-002–I-004) coincide con esta tabla.

La necesitan (dependencia dura): I-006, I-007, I-008, I-009, I-010, I-011, I-012, I-013, I-014, I-015.

Última reevaluación: 2026-12-08 (`/sdd-clarify`), contra las specs 001 a 004 terminadas y su código
(anfitrión del cálculo `core/project/compute.py`, formato 4, `core.excavation.calculation`,
`core.excavation.naming`, `core.joints.calculation`, `core.joints.combinations`, la barra de estado y el
panel del eje), OGR-CoreBlock `v0.1.1` (`geometry.block` con `BlockLayout` y partes convexas,
`geometry.code_half_spaces`, `mechanics.block_equilibrium`, `strength.StrengthModel`,
`ui.colours.BLOCK_PALETTE`, `ui.stereonet`), las specs 009, 010, 011 y 014 en borrador, el manual de
teoría del programa de referencia (§1, §2.1.3, §7 y §9), su ayuda («Wedge Information», «Wedge
Numbering», «Tunnel Length», «End Wedge Computation», «Scaling Wedges Overview»), el análisis de su
interfaz y los resultados por lotes de sus tutoriales 01 y 04 (`../Referencias/`).

## Contexto y objetivo

Es el cálculo central del programa. Tres planos de junta dividen el espacio en 2³ = 8 combinaciones
de semiespacios; cada una puede formar, con la superficie de la excavación, un bloque tetraédrico
(Goodman y Shi 1985, teoría de bloques; Hoek y Brown 1980). En un túnel de sección constante e
infinitamente largo se forman como mucho seis cuñas de perímetro, más una en cada frente. El
programa de referencia numera las de perímetro 1–8 por su **código de juntas** (000–111, 1 = semiespacio
inferior de la junta; número = código + 1) y las de frente 9 y 10, calcula siempre la **cuña máxima**
de cada código y da de cada una volumen, peso, longitud z, área expuesta, FS, modo, dirección de
deslizamiento, fuerzas y presión de sostenimiento necesaria para el FS de diseño (análisis de
interfaz del programa de referencia, `../Referencias/`, capturas 050, 055, 070–075, 113; su ayuda,
«Wedge Information», «Wedge Numbering»; su manual de teoría, secciones de geometría y fuerzas). Esta
spec define la geometría propia de la excavación (qué cuñas existen, de qué tamaño y dónde) y los
datos de resultado. Los poliedros, sus áreas, trazas y códigos son de OGR-CoreBlock (spec 004); el
equilibrio, los modos y la presión necesaria, de su spec 006; la resistencia de junta, de su spec 005.
Aquí solo se les da la geometría de la excavación y se presentan los resultados.

Trae también el **analizador de combinaciones** que pasó de la spec 004: las cuñas de cada terna de
juntas cuando hay más de tres.

## Usuarios / actores

- Geotécnico que identifica las cuñas que caen o deslizan y cuánta presión necesitan.
- Revisor que compara con un cálculo a mano o con otro programa.
- Las specs de sostenimiento (009), escalado (010), vistas (011), probabilístico (012), orientación (013)
  e informe (014), que parten de estas cuñas.

## Historias de usuario

- H1: Como geotécnico quiero ver todas las cuñas posibles con su nombre, su FS y su modo nada más
  dibujar la sección.
- H2: Como geotécnico quiero la presión de sostenimiento que necesita cada cuña para el FS de diseño.
- H3: Como revisor quiero, por cada junta de cada cuña, su área, su traza, su persistencia y las
  fuerzas normal, de agua y resistente, para comprobar a mano el FS.
- H4: Como geotécnico quiero saber, para cada tramo del perímetro, la mayor cuña que puede apoyarse
  en él.
- H5: Como geotécnico con más de tres familias quiero calcular las cuñas de todas las ternas y quedarme
  con la más desfavorable.

## Requisitos funcionales (EARS)

**Cuñas de perímetro**

- **RF-1** (ubicuo): EL SISTEMA formará, para cada uno de los ocho códigos de juntas de la terna
  elegida (spec 004), la cuña de perímetro como la parte de la roca encerrada por los tres semiespacios
  del código y la superficie de la excavación extruida a lo largo del eje (spec 003): la componente de
  la pirámide de juntas, menos la excavación, que contiene su vértice.
- **RF-2** (ubicuo): EL SISTEMA calculará de cada código la cuña de mayor volumen (máximo bloque clave,
  Goodman y Shi 1985, cap. 8, como lo aplica el manual de teoría del programa de referencia, §7): su
  vértice es el de la menor traslación de la proyección de la pirámide de juntas sobre el plano de la
  sección que contiene la sección entera; sus dos lados tocan la sección.
- **RF-3** (ubicuo): EL SISTEMA numerará las cuñas de perímetro con el código de juntas más uno (000 →
  1 … 111 → 8), con «1» para el semiespacio inferior de cada junta, dejará sin número los códigos que no
  formen cuña y dirá por qué no la forman: la pirámide de juntas contiene la dirección del eje (cuña
  prismática, infinitamente larga, que no se calcula: decisión 7) o no cabe más que en un punto de la
  sección.
- **RF-4** (ubicuo): EL SISTEMA colocará el vértice de todas las cuñas de perímetro en el plano z = 0
  (spec 003, RF-3).
- **RF-5** (ubicuo): EL SISTEMA aceptará secciones no convexas: la cuña máxima de cada código es una
  sola (la del contorno convexo de la sección, que toca en los mismos puntos) e incluye la roca de las
  entrantes de la sección que queden entre sus juntas, cuya superficie es también cara expuesta
  (decisión 5).
- **RF-6** (pasa a la spec 010, decisión 1): limitar la longitud z de cada cuña a la del túnel es
  escalarla; lo hace la spec 010 con el resto del escalado y su regla de posición. Hasta entonces la
  longitud finita de la spec 003 no mueve ningún número y la cuña es la máxima.
- **RF-7** (ubicuo): EL SISTEMA dará a cada cuña su nombre por sector (spec 003, RF-9 a RF-11:
  `naming.perimeter_name` con la dirección del centroide de la sección al de la cuña, y
  `naming.end_name`).

**Cuñas de frente**

- **RF-8** (estado): MIENTRAS esté activo el cálculo de cuñas de frente (spec 003, RF-14), EL SISTEMA
  formará en cada frente (plano perpendicular al eje) la cuña de la terna cuyo código tiene las tres
  aristas de su pirámide hacia el frente, con el mayor triángulo de esa forma que cabe dentro de la
  sección como cara expuesta, y las numerará 9 (frente del lado +Z: cercano o techo) y 10 (frente del
  lado −Z: lejano o fondo).
- **RF-9** (ubicuo): EL SISTEMA dará de cada cuña de frente su código de juntas, sin que su número
  dependa de él, y longitud z nula; la cuña de frente no depende de la longitud del túnel (decisión 8).

**Datos de cada cuña**

- **RF-10** (ubicuo): EL SISTEMA dará de cada cuña: nombre y número, FS, volumen, peso, longitud z
  (la extensión a lo largo del eje de su cara expuesta), área expuesta en la excavación, presión de
  sostenimiento necesaria, fuerza resistente, fuerza motora, fuerza de corte (la motora cuando
  desliza, cero si cae, se levanta o es estable), altura de vértice, ángulo de vértice, modo de rotura,
  orientaciones de las juntas de deslizamiento, dirección de deslizamiento (Este, Norte, Arriba y
  trend/plunge) y código de juntas. El parámetro de escala y el parámetro que la escala son de la spec
  010.
- **RF-11** (ubicuo): EL SISTEMA dará por cada junta de cada cuña: área, persistencia (mayor
  distancia entre dos puntos de la cara), longitud de traza (la suma de sus aristas sobre la superficie
  3D de la excavación, no proyectada), fuerza normal (0 en una junta que no está en contacto, nunca negativa:
  decisión 26; con las tensiones in situ, la de la spec 008), fuerza de agua (cero hasta la spec 007) y
  resistencia al corte.
- **RF-12** (ubicuo): EL SISTEMA definirá la altura de vértice de una cuña de perímetro como la menor
  distancia, en el plano de la sección, del vértice de la cuña al contorno de la excavación, y la de una
  cuña de frente como la distancia de su vértice al plano del frente; y el ángulo de vértice como el
  menor, de las tres aristas de su pirámide, del ángulo entre la arista y el plano de la junta opuesta, o
  180° menos ese ángulo cuando la proyección de la arista en ese plano no va hacia la arista siguiente
  (decisión 25); donde la ventana nombre ese dato lo dirá en su dato emergente (decisión 24).
- **RF-13** (ubicuo): EL SISTEMA calculará FS, modo, fuerzas y presión necesaria con el equilibrio de
  bloque de OGR-CoreBlock (spec 006), entregándole las caras de junta (normales hacia fuera de la cuña,
  áreas y resistencia de cálculo: `design_wedge_joints`, spec 004), el peso, el sismo y el FS de diseño
  de la spec 003 (`equilibrium_arguments`) y, como superficie de apoyo del sostenimiento, la suma
  Σ aₖ·n̂ₖ de los polígonos de su cara expuesta con sus normales hacia la excavación.
- **RF-14** (ubicuo): EL SISTEMA definirá la presión de sostenimiento necesaria como la presión
  uniforme, normal a la superficie de la excavación sobre la cara expuesta y pasiva, que lleva la cuña
  al FS de diseño, y será cero si la cuña ya lo alcanza; si ninguna presión la alcanza, lo dirá.
- **RF-15** (ubicuo): EL SISTEMA expresará los modos con los nombres de OGR-CoreBlock: estable sin
  condiciones, cae, se levanta, desliza sobre la junta i, desliza por la intersección de las juntas
  i y j (i y j, los números de las juntas: J1…). SI una cuña que desliza por sus fuerzas activas tiene como FS el de
  caída, ENTONCES EL SISTEMA dirá que cae (o que se levanta), en la dirección de su fuerza activa y sin juntas de
  deslizamiento (decisión 26).
- **RF-16** (ubicuo): EL SISTEMA mostrará el FS de una cuña infinitamente estable como «Stable»/
  «Estable», nunca como un número grande, y la dejará fuera de medias y estadísticas.
- **RF-17** (no deseado): SI una cuña no es válida (de volumen menor que 1e-9 m³, menor que el de una cuña
  despreciable de la spec 003 —1e-4 m³ por defecto, decisión 19—, o por debajo del
  tamaño mínimo de la spec 003, RF-18), ENTONCES EL SISTEMA la listará en gris con el motivo. El filtro
  de modos y de códigos que la invalida también lo añade la spec 010.
- **RF-18** (no deseado): SI la terna tiene juntas paralelas (spec 004, RF-29), ENTONCES EL SISTEMA no
  formará ninguna cuña y lo dirá con el mensaje de la spec 004.
- **RF-19** (estado): MIENTRAS actúe un sismo (spec 003, RF-19 y RF-20), EL SISTEMA escribirá junto al
  resultado de cada cuña el coeficiente de cálculo y la dirección aplicados («k = 0.1 hacia 090/00» o
  «en la dirección de deslizamiento»).

**Por tramo de perímetro**

- **RF-20** (ubicuo): EL SISTEMA dará, para cada tramo de la sección (spec 002, RF-22), qué cuñas
  válidas de perímetro se apoyan en él y, de ellas, la mayor altura de vértice, el mayor peso y la mayor
  presión necesaria.

**Resultado y presentación**

- **RF-21** (ubicuo): EL SISTEMA registrará las cuñas como el análisis «wedges» («Wedges»/«Cuñas») del
  anfitrión del cálculo (spec 001), activo por defecto, cuyo resultado se guarda con el proyecto; el
  formato pasa a la versión 5 y un fichero de la 4 se abre con el análisis activo.
- **RF-22** (ubicuo): EL SISTEMA mostrará las cuñas en un panel «Wedges»/«Cuñas» (lista con nombre,
  número y los campos elegidos, un aviso para lo que no forma cuña) y en la ventana «Wedge
  Information»/«Información de cuñas» con la tabla completa (una columna por cuña, una fila por dato y
  por dato de cada junta), con el mismo filtro de campos («Filter Wedge Info...»/«Filtrar datos de
  cuñas...»), las unidades del proyecto junto a cada dato y «Copy»/«Copiar» como texto con tabuladores.
  El panel lateral definitivo y el informe son de las specs 011 y 014, que toman estos datos.
  [Cambio (3) del 2026-12-20] En el panel, las cuñas son una tabla: una fila por cuña con su nombre, su FS y los
  datos numéricos elegidos (la unidad en la cabecera de su columna) y, debajo, a todo el ancho, una línea con los
  datos de palabras y los avisos de la cuña; con los datos de partida no se desplaza de lado. Los códigos y los
  frentes que no forman cuña se pliegan en una línea con su recuento, «N códigos sin cuña», que se abre (decisión 18).
- **RF-23** (ubicuo): EL SISTEMA destacará la cuña de menor FS y la de mayor presión necesaria en la
  lista y en la barra de estado.
- **RF-24** (ubicuo): EL SISTEMA dará a cada cuña un color estable ligado a su número, el mismo en
  todas las vistas, la lista y el informe, que no coincida con el de ninguna junta (cambio del 2026-12-22, decisión 21).
- **RF-25** (ubicuo): EL SISTEMA dará en la API leer las cuñas («wedges_get») y los datos de una
  («wedge_get» con su número), en unidades internas y con los mensajes en inglés.

**Analizador de combinaciones** (de la spec 004, sus antiguos RF-16 a RF-26)

- **RF-26** (estado): MIENTRAS haya más de tres juntas, EL SISTEMA habilitará «Combination
  Analyzer...»/«Analizador de combinaciones...» en el menú «Joints»/«Juntas»; con tres, estará
  deshabilitado con su motivo.
- **RF-27** (evento): CUANDO el usuario pulse «Compute Combinations»/«Calcular combinaciones», EL
  SISTEMA calculará las cuñas de cada terna (`combinations.all_combinations`, spec 004) con el resto
  del modelo igual, en segundo plano con progreso y Cancelar (spec 001, RF-22), y listará una fila por
  terna y cuña; el diálogo dice antes cuántas ternas son.
- **RF-28** (ubicuo): EL SISTEMA mostrará en cada fila la terna, la cuña (nombre y número), su FS, la
  presión necesaria para el FS de diseño, el peso, el volumen y el modo de rotura; las columnas de los dos criterios de
  orden, siempre a la vista junto a la terna y la cuña (decisión 22).
- **RF-29** (ubicuo): EL SISTEMA ordenará la lista por un criterio principal y uno secundario
  («Sort By»/«Ordenar por», «Then By»/«Después por»), entre presión necesaria, FS, peso, volumen y
  altura de vértice, ascendente o descendente, y la filtrará por cuñas: todas (por defecto), de
  perímetro, de frente o una por su nombre. DONDE el usuario lo elija («One Row per Combination»/«Una fila por terna»),
  dará una fila por terna, con su cuña más crítica (decisión 23).
- **RF-30** (evento): CUANDO el usuario elija una fila, EL SISTEMA resaltará esa terna en la
  estereográfica del analizador; CUANDO pulse «Use selected combination»/«Usar la combinación
  elegida», EL SISTEMA pondrá esa terna en el modelo (con deshacer, `joints_combination` de la spec 004)
  y recalculará.
- **RF-31** (ubicuo): EL SISTEMA dará un resumen «la más desfavorable» con la terna y la cuña de mayor
  presión necesaria y la de menor FS, solo con las cuñas que enseña la lista, y dirá qué ternas no tienen ninguna en ella
  (decisión 23).
- **RF-32** (ubicuo): EL SISTEMA permitirá copiar la lista (texto con tabuladores) y exportarla a CSV;
  la lista vive mientras el proyecto está abierto, no se guarda en el fichero, y se marca desfasada si
  el modelo cambia (decisión 3), pero no por usar una de sus ternas (decisión 22).

## Requisitos no funcionales

**Validación numérica**

- **Tutorial 01 del programa de referencia** (sección de 17 vértices de `tests/_reference.py`, trend 45,
  J1 60/030 rugosa φ 35° c 0,01 MPa, J2 60/150 y J3 60/270 lisas φ 20°, γ 0,027 MN/m³; los resultados
  por lotes de su tutorial 12, con todas sus cifras): las cuñas 1, 3, 6 y 8 campo a campo (volumen,
  peso, longitud z, área expuesta, altura de vértice, ángulo de vértice, FS, presión, fuerzas
  resistente, motora y de corte, modo, dirección, código, y área, persistencia, traza, fuerza normal y
  resistencia de cada junta) a 1e-9 relativo; las de frente 9 y 10 con su modo, código y FS a 1e-4, y
  volumen, área y altura de vértice iguales o mayores que los de la referencia y a menos de 1e-4
  relativo (la referencia no llega al máximo exacto: decisión 6). Con FS de diseño 1,5 (capturas 120 y
  121): presión de la cuña 6, 0,042 MPa, y de la 8, 0,048 MPa (a 0,001).
- **Tutorial 04 del programa de referencia** (sección de 85 vértices de un DXF, cinco juntas, trend 60,
  φ 35°; las diez ternas de sus resultados por lotes): de cada cuña de perímetro de cada terna, altura
  de vértice a 1e-9 relativo y volumen a 1e-9, salvo nueve con la lámina de la decisión 6 (c), en que el
  de la referencia es mayor en menos de 5e-4, y dos de menos de 1e-4 m³ que la referencia no forma; de
  cada cuña de frente, modo y FS a 1e-9 y volumen igual o mayor y a menos de 2e-3 relativo. Es también el contraste del analizador: cada fila igual a calcular esa terna a mano.
- **Secciones con entrantes que cuentan para las cuñas de frente** (decisión 14): el ejemplo de dos túneles que se cruzan
  del programa de referencia (16 vértices, eje 0/90) y las veinte cuñas de frente de su tutorial de orientaciones del
  túnel (las diez ternas de sus cinco juntas en la sección del Tutorial 01, eje 45/0), con sus resultados por lotes:
  área expuesta, volumen y altura de vértice iguales o mayores que los de la referencia y a menos de 1e-3 relativo
  (la referencia se queda hasta 3e-4 por debajo del triángulo exacto); FS a 1e-3; modo y juntas de deslizamiento
  iguales. El «9 y 10 a 1e-4» del Tutorial 01 es de esa sección y esas juntas, no de toda sección. Además, **exacta**:
  en secciones no convexas al azar, la misma altura de vértice, a 1e-6, que la enumeración de todos los contactos del
  triángulo con la sección, y el triángulo dentro de ella.
- **Manual de teoría del programa de referencia, ejemplo de cálculo** (§7): túnel cuadrado de 3 × 3 m,
  eje hacia el norte y horizontal, juntas 45/000, 45/060 y 45/300: cuña de techo de código 011 con volumen
  3,375 m³ y área de cada junta 5,5114 m² (1e-4 relativo).
- **Ejemplo de tensiones del mismo manual** (§9), sin tensiones: cuadrado de 5 × 5 m, juntas 45/180,
  45/060, 45/300: cuña de techo de volumen 5,208 m³ y área de junta 5,103 m² (1e-3 relativo).
- **Simetría**: sección circular con las juntas por defecto da seis cuñas simétricas dos a dos
  (captura 113: volúmenes y FS iguales en las parejas, a 1e-9 relativo); girar 180° el trend intercambia
  izquierda y derecha y los frentes sin cambiar los FS (spec 003).
- **Analítica**: en un túnel de techo plano, la cuña de techo es una pirámide cuya base es su cara
  expuesta en el techo, y su volumen es V = A·h/3 con A el área expuesta y h la altura de vértice
  (1e-12 relativo); con tres juntas de igual buzamiento β separadas 120° en dirección, la base de la
  cuña de techo de código 111 es un triángulo equilátero y h = r·tan β, con r el radio de su círculo
  inscrito.

**Otros**

- Rendimiento: las cuñas de perímetro y de frente de una sección circular de 200 vértices se calculan
  en menos de 600 ms, y las de una de 40 vértices en menos de 100 ms (decisión 2). Los 100 ms para 200
  vértices llegan con la dependencia blanda de OGR-CoreBlock.
- Estabilidad: calcular cuñas desde hilos que terminan no cierra ni bloquea el proceso (decisión 28).
- Por lotes: el analizador calcula cada terna con la misma función que la terna del modelo (igualdad
  exacta); las specs 012 y 013 reusan esa función.
- API: «calcular cuñas» es `compute` y «datos de la cuña n» `wedge_get` (spec 015 las expone). Idiomas
  EN/ES.

## UX

Guía de interfaz (`spec/constitution/guia-de-interfaz.md`): B4 (color de cuña estable: RF-24), B5
(crítico destacado: RF-23), B6 (cuñas no válidas en gris con motivo: RF-17; analizador deshabilitado con
motivo: RF-26), B11 (el FS infinito no deforma estadísticas: RF-16), B12 (unidades junto a cada dato:
RF-22).

- [x] Los colores de cuñas coinciden con el resto de vistas y se distinguen sin color (número).
- [x] Cada número lleva su unidad o criterio.
- [x] Lo no válido dice por qué.
- [x] Toda acción está en un menú y en el buscador de órdenes.
- [x] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro.

## Casos límite

- Cuña prismática (la pirámide de juntas contiene la dirección del eje): no se calcula y se dice por
  qué (RF-3).
- Una junta perpendicular al eje: no forma cuña de perímetro con ese código.
- Cuña que toca dos tramos no contiguos de una sección no convexa: una sola cuña con dos caras
  expuestas (RF-5).
- Cuña de volumen menor que 1e-9 m³: no válida («demasiado pequeña»).
- Seis cuñas exactas con dos códigos vacíos; menos de seis con secciones muy irregulares o con
  esquinas más cerradas que la pirámide.
- Juntas paralelas: ninguna cuña (RF-18).
- Sin sección: ninguna cuña, y el resultado lo dice (no es un fallo del cálculo).
- Pozo vertical: nombres por puntos cardinales y frentes «Roof» [9] y «Bottom» [10] (spec 003).
- Cuña de frente cuya pirámide no tiene las tres aristas hacia el frente: no se forma y se dice.

## Fuera de alcance

- El equilibrio, la resistencia y la presión necesaria como fórmulas (OGR-CoreBlock 005 y 006).
- Agua, superficies, tensiones, sostenimiento, escalado (también por longitud), filtros de modos
  (specs 006 a 010).
- Bloques no tetraédricos de más de tres juntas y cuñas prismáticas.
- El panel lateral de vistas y las vistas 3D (spec 011); el informe (spec 014).

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Tutorial 01 y Tutorial 04 reproducidos dentro de la tolerancia; ejemplos del manual de teoría y casos
  analíticos en verde.
- Demostración manual de la lista de cuñas, la tabla completa y el analizador en los dos idiomas.

## Recibido de la spec 003 (reevaluación del 2026-12-08)

La 003 trae los datos generales de la excavación, el convenio de ejes y las funciones que los
traducen (`ogr_infrablock.core.excavation`); esta spec los **aplica** a sus cuñas (decisión de la
propietaria del 2026-12-08):

- Nombre de cada cuña (RF-7) con `naming.perimeter_name` y `naming.end_name` (003, RF-9 a RF-11).
- Equilibrio con `calculation.equilibrium_arguments` (peso de cálculo, sismo y su dirección, FS de
  diseño), `design_joints` y `design_water_force` (003, RF-16, RF-17, RF-19, RF-20, RF-24): RF-13.
- Longitud finita: pasa a la 010 (decisión 1).
- Tamaño mínimo (RF-17) con `calculation.size_problem` (003, RF-18).
- El antiguo RF-21 de la 003 (dirección y coeficiente del sismo junto al resultado): RF-19.
- Validación: los nombres de la tabla del Tutorial 01 (Floor [1], Lower Right [3], Lower Left [6],
  Roof [8], Near End [9], Far End [10]) y la simetría del convenio.

## Recibido de la spec 004 (reevaluación del 2026-12-08)

- Las tres juntas de la terna con `calculation.wedge_joints` y `design_wedge_joints` (004, RF-15 y
  RF-30); las paralelas con `combinations.parallel_pairs` y el mensaje de la 004 (RF-18).
- El analizador: RF-26 a RF-32, con `combinations.all_combinations` y `joints_combination`.
- Los colores de las caras de junta de cada cuña son los de la 004 (`gui.joint_values.joint_colour`).

## Decisiones de la reevaluación

1. **La longitud finita pasa a la 010** (propietaria, 2026-12-08). Limitar la longitud z es escalar la
   cuña, y dónde queda una cuña escalada es la regla de posición de la 010 (su RF-7). La 005 da siempre
   la cuña máxima; la 003 y la 010 lo dicen.
2. **Rendimiento** (propietaria, 2026-12-08, dos veces). Con OGR-CoreBlock `v0.1.1`, `geometry.block`
   calcula las partes convexas de una en una (~1,5 ms cada una; en lote serían ~0,04 ms) y su
   `_persistence` crece con el cuadrado del número de partes; una cuña de techo en un círculo de 200
   vértices tiene ~60 partes. Medido con el código terminado: 386 ms en el mejor de cinco intentos y
   505 ms de mediana con 200 vértices, 59/68 ms con 40, 127/135 ms con 100 y 3,8 s con 400. Se pide a
   OGR-CoreBlock (`../../Promps/`) y, mientras, el requisito es 600 ms para 200 vértices y 100 ms para
   40 (la propietaria corrigió los 400 ms primeros a la vista de las medidas). El test de tiempos de la
   spec 002 (mover un vértice de una sección de 400) mide la sección sola, sin calcular las cuñas. El
   de esta spec mide el cálculo en un Python propio, como un programa recién abierto: en el proceso que
   ha corrido la suite entera el mismo cálculo tarda hasta el doble (medido en serie y en paralelo).
3. **Analizador** (propietaria, 2026-12-08). La lista no se guarda (como en la referencia: su ayuda,
   «the results of the Combination Analyzer are not saved»); vive con el proyecto abierto y se marca
   desfasada si el modelo cambia. Se exporta a CSV y se copia con tabuladores, que cualquier hoja de
   cálculo pega: no hay librería de hojas de cálculo instalada ni hace falta una dependencia nueva.
4. **Caso de contraste** (propietaria, 2026-12-08). Las coordenadas del Tutorial 01 ya están transcritas
   en `tests/_reference.py` (spec 002); las del Tutorial 04 y los números de los resultados por lotes de
   los dos se transcriben igual (solo números, sin nombres: regla 9). La traza de J2 de la cuña 1 que el
   análisis de interfaz apuntó como 13,45 m es 9,9945 m en los resultados por lotes: era un error de
   transcripción de las notas, no de la referencia.
5. **Método de la cuña máxima** (evidencia). La proyección de la pirámide de juntas sobre el plano de la
   sección es un cono plano; si mide 180° o más (la pirámide contiene la dirección del eje) la cuña es
   prismática. Si no, el vértice es el de la menor traslación del cono que contiene la sección: cada
   lado toca el contorno convexo en un vértice. Un rayo desde fuera del contorno convexo que lo toca,
   toca la sección (entra por su contorno o por la tapa de una entrante y entonces tropieza con la
   sección dentro), así que la posición es la misma para una sección no convexa, y la cuña es la
   componente de la pirámide menos la excavación: incluye la roca de las entrantes entre el vértice y la
   excavación. Reproduce el ejemplo del §7 del manual (3,375 m³, 5,5114 m²), el del §9 (5,208 m³) y las
   cuatro cuñas de perímetro del Tutorial 01, con solera escalonada, a 1e-12.
6. **Diferencias con la referencia** (evidencia, para la validación). (a) Sus cuñas de frente quedan entre
   1e-5 y 1e-3 por debajo del triángulo máximo exacto (las dos del Tutorial 01, simétricas, le salen con
   volúmenes distintos: 43,98003 y 43,98018 m³; el exacto es 43,98333): su búsqueda es numérica. (b) En
   el Tutorial 04 no forma dos cuñas de 6,5e-5 y 4,6e-6 m³ (un umbral que su ayuda no da). (c) En nueve
   cuñas del Tutorial 04 añade una lámina delgada a lo largo de una arista tangente a la sección: su
   volumen supera al exacto en menos de 5e-4 y sus longitudes z, trazas y persistencias son mucho mayores;
   la altura de vértice coincide a 1e-15, así que el vértice es el mismo. **Corregido el 2026-12-20 (decisión 17): no
   es una lámina de la referencia; es la cola de la cuña, que este programa perdía por la tolerancia del núcleo, y la
   referencia da bien las nueve.** (d)
   Su ángulo de vértice en algunas cuñas del Tutorial 04 no es el mínimo que define su ayuda (108,43° =
   180° − 71,57°; 37,76° en vez de 36,46°). (e) Sus resultados por lotes
   escriben 0 en la resistencia al corte de cada junta: se toma la de su visor de información (tres cifras).
   Esta spec sigue las definiciones de RF-10 a RF-12 y valida donde la referencia las cumple.
7. **Cuñas prismáticas**: no se calculan, como el programa de referencia por defecto («Prismatic Wedges
   Computed: No» en su informe); el código se lista sin número con su motivo.
8. **Cuñas de frente y longitud**: la cuña de frente está en la roca delante del frente, no en el
   túnel: la longitud no la recorta (la antigua duda de la 003 se cierra así).
9. **El panel de cuñas** es un panel acoplable como el del eje de la 003, hasta que la 011 traiga el
   panel lateral; la ventana «Wedge Information» hace de tabla completa hasta el informe de la 014. El
   filtro de campos es una preferencia del usuario, no del proyecto (como en la referencia).
10. **Formato 5**: registrar el análisis «wedges» añade su clave a `settings.analyses`; un fichero de la
    versión 4 se convierte con el análisis activo (spec 001, RF-8).
11. **Los avisos del panel se leen enteros (RF-22).** Hallado al hacer las capturas del README (2026-12-13): en una
    ventana de 1500×950 el panel «Wedges» recibe 194 px de alto y los avisos («Code 011: …», dos líneas largas)
    63 px de los 89 que necesitan; la etiqueta centra el texto en vertical y corta la primera línea por arriba y
    la última por abajo. Los avisos van en una zona con desplazamiento propio, alineados arriba, que toma el alto
    que necesitan si hay sitio y se desplaza si no; sin avisos, la zona no ocupa sitio. Alternativa descartada:
    meter los avisos como filas de la lista, porque la lista es de cuñas (su número en cada fila, que leen el
    escalado y el menú contextual).

## Decisiones del cambio del 2026-12-17 (R01-17 y R01-31 de la Revisión 01)

12. **El ángulo de Barton-Bandis, limitado a 70° (R01-17).** Con tensiones normales bajas, lo habitual en cuñas, el
    ángulo JRC·log₁₀(JCS/σn) + φr crece sin límite. Barton y Choubey (1977) y Hoek (2007, cap. 4) recomiendan no pasar
    de 70°. OGR-CoreBlock 005 (RF-9) no limita por defecto: solo a partir de 90°, pasado el polo de la tangente, y
    acepta `max_angle`. Este programa le pasa 70° (`core/joints/calculation.py`, `BARTON_BANDIS_MAX_ANGLE`) en el
    equilibrio de toda cuña (`block_equilibrium`), en el de las tensiones in situ (`shear_strength` por triángulo) y
    en el editor de propiedades (`JointPropertiesEditor(..., max_angle=)`: la curva y la tangente que dibuja). La
    ondulación se suma aparte, como en el núcleo.
    - **Evidencia.** El programa de referencia de túneles da ΣN·tan 70° con siete cifras. Variante `V02` de la
      Revisión 01 (JRC 16, JCS 150 MPa, φr 32°): cuñas [3] y [10] con FS 4,796 donde este programa daba 13,76 y
      12,81; variante `W32` (JRC 10, JCS 200 MPa): [9] 1,586 frente a 1,658. Con el tope, las cuñas válidas de las
      dos coinciden: `V02` a 1e-13 y `W32` a 5e-6.
    - **Qué se dice.** Cada cuña guarda en sus datos (`angle_limited`) las juntas de Barton-Bandis en contacto en las
      que el tope actuó en el cálculo que da sus datos (con las tensiones in situ, si gobiernan, las de algún
      triángulo de la junta). El panel lo dice siempre a la vista («Barton-Bandis angle limited to 70° on J1, J3»,
      B11) y la tabla de información de cuñas en una fila propia («Barton-Bandis Angle»), solo cuando actúa en alguna.
      Un resultado guardado antes del cambio no tiene ese dato y no dice nada.
    - **Descartado:** dejar el ángulo máximo al usuario (RF-3 del borrador de R01-17, opcional). Sería un dato nuevo
      del proyecto y del formato para un valor que la bibliografía fija y que el programa de referencia de túneles
      no deja cambiar. Si se pide, es un cambio aparte. También descartado pedir al núcleo que limite por defecto: el
      programa de referencia de taludes no limita, y OGR-CoreBlock deja que cada programa pase su valor (aviso de
      resistencia del 2026-12-07).
13. **El coeficiente de la presión de agua de la norma, aplicado (R01-31).** `design_water_force` (spec 003, RF-24)
    existía con su test y nadie la llamaba: el coeficiente se escribía, se guardaba y se enseñaba sin mover ningún
    número (regla 7). Ahora el agua de cada cuña se multiplica por él antes de su equilibrio, de modo que entra en el
    FS, en las tensiones in situ, en el seco y mojado de la spec 007 y en la presión necesaria, en las cuñas de
    perímetro y de frente. El determinista, el probabilístico, la orientación y la automatización pasan por el mismo
    cálculo. Las fuerzas de agua de cada junta que se enseñan siguen siendo las características (las de la spec 007).
    - **Evidencia.** Con una norma de usuario cuyo coeficiente del agua es 1,3: variante `N14` (presión constante de
      4 kPa), FS de [3] 10,240 donde este programa daba 12,24; variante `N16` (agua por cota), FS de [3] 0,1135 (antes
      0,146) y presión necesaria de [1] 0,249 MPa (antes 0,182). Con el cambio, los FS de las cuñas válidas de las dos
      y esa presión coinciden: `N14` a 1e-6 y `N16` a 3e-10. Con el Eurocódigo 7 el
      coeficiente vale 1, y por eso sus 31 variantes ya
      coincidían.
    - **Regla 7 sobre toda la norma** (RF-3 del borrador de R01-31): un test mueve cada uno de los quince
      coeficientes solo en un modelo con agua, sismo, Mohr-Coulomb con ondulación, curva potencial, bulones con
      corte y gunita, y comprueba que cambian el FS o la presión necesaria. Tres no lo hacen, y es a propósito: las
      acciones permanentes favorables (OGR-CoreBlock 009 toma el peso entero como desfavorable) y las variables,
      favorables y desfavorables (el programa no tiene cargas variables).
    - Hallado al validar y fuera de este cambio: en `N16` la presión necesaria de las cuñas de frente [9] y [10]
      difiere del programa de referencia (146,6 frente a 168,1 kPa y 207,1 frente a 189,2), con el coeficiente y sin
      él. No es de R01-31; queda para la Revisión 01 (agua por cota en las cuñas de frente).

## Decisión del cambio del 2026-12-18 (R01-01 de la Revisión 01)

14. **La cuña de frente máxima en secciones no convexas (R01-01).** La cara de la cuña de frente es el mayor triángulo
    de su forma dentro de la sección (RF-8). Con entrantes, la búsqueda (ramificación y acotación sobre el contorno
    convexo) daba triángulos mucho menores sin decirlo, por tres causas: (a) dos de las cinco condiciones que apartan un
    lado de la sección del triángulo («sus dos extremos fuera de un lado del triángulo») tenían el signo al revés y
    nunca servían; (b) la búsqueda paraba a los 64 programas lineales y devolvía lo hallado sin avisar; (c) una rama
    cuyo triángulo quedaba entero dentro de una entrante se abandonaba aunque pudiera tener otros que cupieran (no se
    ha visto cambiar un resultado en 4586 secciones al azar, pero sin tratarla la búsqueda no es exacta).
    - **Evidencia.** Ejemplo de dos túneles que se cruzan del programa de referencia: cuña [9] de 117,49 m² y 372 m³
      donde caben 232,86 m² y 1038 m³ (la referencia, 232,82 m²); [10], 60,09 m² donde caben 85,93. Tutorial de
      orientaciones del túnel, cuña [9] de las ternas 1-2-4, 2-3-4 y 2-4-5: 21,3, 208,9 y 36,7 m³ donde caben 58,7,
      423,5 y 82,1 (FS 1,238 donde es 1,150 en la primera). En 500 muestras del probabilístico del Tutorial 07, 421 de
      1000 FS de frente distintos de la referencia.
    - **Arreglo.** La misma búsqueda, exacta: las condiciones con su signo, cada una como una sola desigualdad (el
      vértice que más sale); el triángulo dentro de una entrante se aparta de un triángulo de la entrante (recorte de
      orejas, Meisters 1975) con seis condiciones (el eje separador de dos triángulos); se ramifica sobre el lado que
      entra más hondo; y cada rama, que añade una condición que su padre incumple, se resuelve en el plano de esa
      condición enumerando los pares de las demás filas, sin HiGHS (0,05 a 0,4 ms frente a 2,7). La raíz (el contorno
      convexo) es la misma llamada de antes: **una sección convexa, o una no convexa cuyo triángulo de la raíz ya cabe,
      da exactamente los números de antes** (Tutoriales 01 y 04). Las ramas del ejemplo de los túneles: 21 y 41; sus
      cuñas, en unos 105 ms.
    - **Tope y aviso.** Como mucho 4000 programas lineales; si la búsqueda se detiene sin demostrar el óptimo, las notas
      dicen cuánto mayor podría ser el volumen de esa cuña de frente, en % (la mayor altura de vértice de las ramas sin
      explorar, al cubo). Nunca se ha visto en una sección real (la peor de 380 al azar, una estrella de 25 puntas,
      1406).
    - **Desfasado.** La huella de una sección no convexa lleva `end_face_search` (2): sus resultados guardados antes
      del cambio se marcan desfasados (spec 001, RF-12), también los del probabilístico y de la orientación. Las
      convexas no cambian de huella. Descartados: subir la versión del programa (desfasaría todo proyecto y es de la
      propietaria) y un campo nuevo en el fichero (cambio de formato por lo que la huella ya hace).
    - **Descartado:** subir el tope a 1024 (0,7 a 1 s en el ejemplo de los túneles y sigue sin avisar); una búsqueda
      numérica o por rejilla (no exacta: es lo que hace la referencia); el diagrama de Voronoi con la distancia del
      triángulo (Chew y Kedem 1993: exacto pero mucho más código); enumerar todas las ternas de contactos (exacto pero de
      orden K³; se queda como oráculo de los tests).

## Decisión del cambio del 2026-12-19 (R01-17 de la Revisión 01, completada)

15. **El tope de Barton-Bandis con las tensiones in situ, comprobado (decisión 12).** `stressed_equilibrium` (spec 008)
    pasa el tope a la resistencia de cada triángulo y marca la junta si actúa en alguno, pero ningún test lo comprobaba:
    quitar el argumento no ponía nada en rojo (regla 7). Sin cambio de código, dos tests en `test_barton_bandis_limit.py`:
    - **Solución cerrada.** Con un tensor hidrostático p·I, σn = p en cada triángulo y la resistencia de cada junta es
      S = p·A·tan(min(φr + JRC·log₁₀(JCS/p), 70°)) (Barton y Choubey 1977; Hoek 2007, cap. 4), J = S·cos θ. En la cuña de
      techo del ejemplo de tensiones del manual con juntas rugosas (JRC 16, JCS 150 MPa, φr 32°): con p = 200 kPa
      (78,0° sin limitar) tan 70°, las tres juntas marcadas, y un 42 % menos que con 78,0°; con p = 2000 kPa (62,0°),
      tan 62,0° y ninguna marca. A 1e-9.
    - **El tutorial de tensiones** con esas juntas: en cada cuña la resistencia de cada junta no pasa de N·tan 70° (sin
      el tope, la J1 de [4] con solo las tensiones in situ resistiría 3,64 N); las que gobiernan con tensiones in situ
      llevan las marcas de ese cálculo ([4] J1 y J2, [8] J1 y J3; sin tensiones in situ, [4] J1 y [8] ninguna), la que
      no gobierna ([5]) las del cálculo sin ellas, y las de frente no cambian (RF-17 de la 008).
    - **El núcleo no cambia su valor por defecto**: este programa pasa 70° (decisión 12). Contra el programa de
      referencia, las doce variantes con Barton-Bandis de la Revisión 01 dan el FS a 1e-13 donde el tope actúa (`V02`,
      `W32`) y las demás como antes.

## Decisión del cambio del 2026-12-20 (R01-31 de la Revisión 01, completada)

16. **El coeficiente del agua en todos los caminos, comprobado, y los resultados de antes, desfasados (decisión 13).**
    Todo cálculo de cuñas pasa por `_equilibrium` (el determinista, cada muestra del probabilístico, cada orientación del
    barrido, el analizador, el informe y cada fila de la automatización), y el agua de cálculo llega también a las
    tensiones in situ como fuerza activa. Pero solo el determinista sin tensiones in situ tenía test: un camino propio
    (un probabilístico más rápido, por ejemplo) podría dejar de aplicarlo sin poner nada en rojo (regla 7).
    - **Contra el programa de referencia** (regla 1), con la variante `N14` de la decisión 13 (agua × 1,3): el barrido de
      orientaciones da en el eje del modelo (45/0) el FS mínimo de la cuña [9] (0,39971; 0,43794 con el coeficiente a
      1); el probabilístico con la presión de agua casi fija (σ = 1e-6 kPa) da en cada muestra los FS de los dos frentes
      y, en las cuñas de perímetro, el de la [6], la menor; la automatización con una fila del mismo eje, los FS de las
      cinco cuñas válidas. A 1e-3 (medido: 1e-6). Los tres, en rojo sin el coeficiente.
    - **Una equivalencia exacta** para las tensiones in situ y los casos límite: con agua constante la fuerza de cada
      junta es u·A·n (spec 007), así que todo resultado con el coeficiente γw y la presión u es el de γw = 1 y la presión
      γw·u; con el agua por cota la presión es γ·(h − y), y con el contorno drenado se escala por d/D, así que γw y el
      peso específico del agua γ van juntos. En el tutorial de tensiones con agua, a 1e-9 en el FS, la presión necesaria,
      los FS con y sin tensiones in situ y las fuerzas normal y resistente de cada junta, con las tensiones in situ
      gobernando en varias cuñas; con γw = 1,3, con γw = 0,7 (un coeficiente menor que 1 se aplica tal cual: el núcleo
      solo rechaza el 0) y con el agua por cota y contorno drenado. En rojo con el coeficiente quitado del camino de las
      tensiones in situ. Las fuerzas de agua de cada junta que se enseñan siguen siendo las características (el
      programa de referencia enseña las de cálculo, como enseña el peso de cálculo: decir cuáles se enseñan es otra
      spec de la Revisión 01).
    - **La huella** (spec 001, RF-12): la de la parte de análisis lleva la revisión del agua de cálculo
      (`WATER_DESIGN = 2`, `core/excavation/model.py`) cuando el coeficiente del agua de la norma elegida no es 1; los
      resultados guardados antes de la decisión 13 (FS 12,24 donde es 10,24 en `N14`) salen desfasados, también el
      probabilístico y el barrido, que leen la huella del modelo. Sin norma, o con el coeficiente a 1 (las seis
      predefinidas), la huella no cambia. Como `end_face_search` (decisión 14) y `SCALE_SEARCH` (spec 010, decisión 31).
      Los guardados entre el 2026-12-17 y el 2026-12-20 con un coeficiente distinto de 1 también se recalculan (dan lo
      mismo). Descartado: dejarlo (un resultado del lado inseguro como al día) y mirar también si hay agua (la parte de
      análisis no ve las juntas; solo cuesta un recálculo).
    - Contra el programa de referencia, hoy, las 35 variantes deterministas con norma propia de la Revisión 01: `N14` a
      9,5e-7, `N16` a 2,9e-10 (y su presión necesaria de [1] a 4e-14) y los frentes de `Y23` a 5e-13; las diferencias
      que quedan son ajenas al agua (cuñas escaladas con otro método, coeficientes de los anclajes y la posición de las
      cuñas de frente con el agua por cota).

## Decisión del cambio (2) del 2026-12-20 (R01-03 de la Revisión 01)

17. **Las partes finas de una cuña de perímetro: colas, juntas paralelas al eje y púas (R01-03).** Toda parte convexa de
    una cuña de perímetro tiene volumen (la pirámide sobre un triángulo de área positiva de su región, una pirámide que
    no contiene el eje), así que una parte que el núcleo da por vacía, plana o no acotada es su tolerancia.
    - **Las colas (RF-10, RF-11).** `geometry.block` da por plana una parte cuyo volumen no pasa de `rel_tol`·L³ (L, su
      diámetro). Una cola sigue una arista de la pirámide casi paralela al eje: en el modelo de combinaciones del
      programa de referencia (eje 088/00), terna 1-2-4, cuña [3], su parte mide L = 718 m y 3e-4 m³, por debajo de
      1e-9·718³, y la longitud z salía 42,6 m donde es 358,02. Con juntas al azar le pasa al 2 % de las cuñas de
      perímetro de las secciones pequeñas y al 11–13 % en la de 85 vértices, con longitudes z hasta un 70 % mayores; y
      cuñas enormes (vértice a kilómetros) cuyo bloque entero salía plano daban «Menor que 1e-9 m³». **Arreglo**: si una
      parte sale vacía, plana o no acotada, la cuña se mide otra vez con `rel_tol` 1e-13 (`solid.FINE_TOL`, el parámetro
      público del núcleo; dos órdenes sobre el redondeo de los vértices). La decisión 6 (c) queda corregida.
    - **Una parte que ni así se mide (RF-17).** Si una parte sigue fallando y su área en la sección no pasa de 1e-3 de
      la de la cuña (`THIN_SHARE`), se deja fuera y las notas lo dicen (`wedge.thin_part`); si falla una mayor, la cuña
      no se forma y su motivo es `wedge.unmeasurable` (un fallo numérico, no una cuña que no se forme). Es el caso de una
      púa de la región: en la muestra 936 del tutorial probabilístico de importar juntas, el vértice siguiente al de
      contacto queda 6e-6 m dentro del cono y la región va y vuelve por el tramo; su triángulo forma un ángulo por debajo
      de la tolerancia angular del núcleo (no acotado) y, cerrado con un plano redundante, un volumen de 1e-13 m³ por
      debajo de 1e-13·L³. Antes la cuña entera «no se formaba» (`wedge.no_room`, falso); ahora mide 0,39542 m³ con FS
      0,78725, como la referencia, y sus longitudes, sin la púa (0,43 m de largo, 6 µm de ancho), algo menores (z 2,190
      frente a 2,257). La púa existe solo mientras ese vértice queda dentro del cono: girando una junta 0,001° aparece o
      desaparece, también en la referencia.
    - **La traza de una junta paralela al eje (RF-11).** Su cara es una banda vertical sobre un lado del cono que acaba en
      la vertical del vértice de contacto, sobre la excavación; la partición puede dejar esa arista en una diagonal
      (ejemplo de la caverna: la hornacina de la viga carril hace que el triángulo del lado no tenga el tramo siguiente),
      y el núcleo solo cuenta las aristas con caras libres: traza 0 donde es 4,951 m, y su límite no actuaba. **Arreglo**:
      la traza de cada junta es la mayor entre la del núcleo y la suma de las aristas de su cara que están sobre el
      contorno de la excavación (los dos extremos y el punto medio sobre un mismo tramo libre). Es el límite de girar la
      junta (±0,001° y ±1e-6° a 1e-3) y su límite de traza la escala como a la junta girada (spec 010).
    - **El motivo verdadero (RF-17).** `wedge.no_room` solo cuando la región no tiene área; «Menor que 1e-9 m³» solo por
      el volumen; una cuña con volumen y una junta sin cara dice `wedge.unmeasurable` si se le dejó fuera una parte y
      `wedge.joint_without_face` si no (en la caverna con la traza de J3 limitada a 2 m, la [2] decía «Menor que 1e-9 m³»
      con 0,45 m³: su extremo caía a 8e-8 m de un vértice y la parte en aguja que llevaba la cara de J3 se perdía).
    - **La misma medida en todos los caminos.** `measures` devuelve la cuña tal como se midió (`Measures.solid`: su
      tolerancia, `Solid.tol`, y sus partes) y la usan la búsqueda del escalado (spec 010: `_Curved`, `_homothetic`,
      `_Exact`), la colocación por tramos (spec 012, decisión 46), el sostenimiento (spec 009) y las vistas. **Una cuña
      que no necesita nada de esto se mide como antes**: la suite y las referencias no cambian. Las cuñas de frente no
      cambian (`Solid.part_areas` vacío: no tienen longitud z).
    - **Contra el programa de referencia** (regla 1): los ocho casos de colas de la Revisión 01 (cinco del modelo de
      combinaciones y tres del Tutorial 04) en longitud z, trazas y persistencias a 1e-3 (medido: 1e-6) y en volumen a
      1e-6; las 51 cuñas de perímetro del Tutorial 04 a 1e-9 en volumen y 1e-6 en longitud z, sin exenciones; las cuatro
      cuñas de la caverna con su traza de J3 a 1e-9; la muestra 936, volumen y FS.
    - **El «salto» de la decisión 31 de la spec 010 era esto.** En el tutorial de inicio con una traza de 6 m de J1, la
      traza del techo [8] «saltaba» de 5,99973 a 6,00121 m al crecer su factor 1e-10 y se tomaba la cuña de 9,5856 m³
      de debajo: era una parte fina perdida. Medida, la traza no salta, esa cuña no cumplía su límite y la mayor que
      cumple está en él, 9,5759 m³; el test que afirmaba el salto pasa a afirmar lo medido.
    - **Desfasado.** La huella de la sección lleva `wedge_measure` (2) en todo proyecto con sección: no se puede saber qué
      proyectos cambian sin calcularlos, y un resultado que puede ser del lado inseguro no debe parecer al día. Como
      `end_face_search` (decisión 14), pero para todos.
    - **Descartados:** `rel_tol` fino siempre (cambia la última cifra de toda cuña y aprieta la fusión de vértices sin
      necesidad); 1e-15 (en el límite del redondeo); calcular aquí las colas o medir las partes finas en coordenadas
      estiradas (duplicar el núcleo); una partición con la oreja en el vértice de contacto (no siempre existe); una regla
      de traza solo para juntas paralelas al eje (una franja sin traza entre dos tolerancias); dejar fuera cualquier
      parte que falle (podría quitar media cuña en silencio).
    - **Petición a OGR-CoreBlock (blanda)**: que una parte se dé por plana por su espesor y no por L³, y que la prueba de
      no acotado no dé por no acotada una parte que cierran sus planos
      (`Promps/2026_12_20_infrablock_pide_coreblock_partes_finas.md`). Con las dos este programa mediría también la púa.
    - **Fuera de este cambio**: la traza de una cuña truncada (la referencia la reduce en el Tutorial 16, [8], aunque la
      superficie no toca la excavación y sus caras, áreas, persistencias y longitud z son iguales a 1e-9: se mide sobre
      la excavación y no cambia al truncar).
    - [Cambio (3) del 2026-12-21: la petición la resolvió el núcleo en su `v0.1.23`; las colas ya no pasan por el paso
      fino. Abajo.]

## Decisión del cambio (3) del 2026-12-21 (OGR-CoreBlock `v0.1.23`)

Dependencia dura nueva: el cambio del 2026-12-20 de la spec 004 de OGR-CoreBlock (C-004; RF-15 a RF-17: una parte
convexa es plana cuando no es más gruesa que la tolerancia de un punto sobre un plano, 3V/S ≤ `rel_tol`·L, y una cara
nula cuando no es más ancha, 2A/P ≤ `rel_tol`·L; `angle_tol` para la prueba de no acotado), publicado en la `v0.1.23`;
la `v0.1.24` fijada lo trae (spec 001, decisión 60).

17. (corrección) **Las colas, con la tolerancia por defecto; el paso fino, como red de seguridad.**
    - **Las colas (RF-10, RF-11).** Con la `v0.1.23` la parte de 718 m y 3e-4 m³ de la terna 1-2-4, cuña [3], ya no es
      plana con `rel_tol` 1e-9: las ocho colas de la Revisión 01 se miden a la primera, sin `FINE_TOL`, y dan lo mismo
      que con él (volumen a 1e-6 y longitud z, trazas y persistencias a 1e-3 de la referencia; el test de esa
      comparación no cambia). El test que comprobaba el defecto del núcleo (que con su tolerancia por defecto se perdía
      una parte de cada una) pasa a comprobar que ya no se pierde: cada cola se mide con `REL_TOL`, sin dejar nada fuera.
    - **El paso fino y las partes que se dejan fuera se quedan** (`FINE_TOL`, `THIN_SHARE`): siguen actuando en la
      púa de la muestra 936 (el núcleo la sigue dando por no acotada con `angle_tol` 1e-4°; se deja fuera con 1,3e-6 de
      su área y la cuña mide 0,39542 m³, como la referencia), en la cuña cuya parte grande falla (`wedge.unmeasurable`) y
      en una cuña de la caverna con la traza de J3 limitada. Solo entran cuando una parte falla con la tolerancia por
      defecto: una cuña que el núcleo mide entera no cambia.
    - **Cambia resultados** donde una parte se perdía o se medía distinto con la tolerancia por defecto: el núcleo mide
      ahora astillas de una micra de grueso que salen de algunas regiones, que no pesan pero mueven un 1e-4 la
      persistencia y lo que roza una cuña escalada. En el tutorial de inicio con persistencia 6 m (spec 012, decisión 46),
      el techo [8] escalado pasa de factor 0,65279 y 10,1513 m³ a 0,65297 y 10,1572 m³ y reposa en los segmentos 8 a 12
      en lugar de 7 a 12 (sin caso de la referencia con ese dato; el test de la decisión 46 cambia sus segmentos, no lo
      que comprueba). Los resultados guardados con la `v0.1.19` salen desfasados (spec 001, decisión 3).
    - **Descartado**: quitar el paso fino (la púa de la muestra 936 volvería a perder la cuña entera con un motivo
      falso: el núcleo no la mide con su `angle_tol` por defecto) y pasar `angle_tol` 1e-6° en todas las cuñas (cambia
      la prueba de no acotado de toda cuña para un caso que el paso fino ya resuelve).

## Decisión del cambio (3) del 2026-12-20 (R01-07 de la Revisión 01)

18. **La lista de cuñas, una tabla; los códigos sin cuña, plegados (RF-22, RF-23).** Medido en la ventana real con la
    letra de Windows (Segoe UI 9) a 1920×1009 (una pantalla de 1080 maximizada): el panel «Wedges» recibía 229 px, la
    lista 56 y los avisos 87; ninguna de las seis cuñas del Tutorial 01 ni de las cuatro de la caverna se leía entera
    (cada una, un párrafo de tres o cuatro líneas con el nombre de cada dato repetido). Lo del alto es de la spec 011
    (decisión 56); aquí, lo que cabe en el ancho:
    - **Una tabla con los números en columnas** (`QTreeWidget`): el cuadro del color, el nombre y el número (se parte
      en dos líneas si no cabe), el FS y una columna por cada dato elegido en «Filter Wedge Info...» que es un número
      (con magnitud y no por junta, y el parámetro de escalado), alineado a la derecha y **con la unidad en la
      cabecera** («Weight» y debajo «(kN)»), como las tablas del informe y los CSV (spec 014, decisión 3; B12). Las
      cabeceras usan un nombre corto (`SHORT_TEXTS`: «Weight», «Pressure»…); su consejo da el nombre entero con la
      unidad. Una tabla de cinco columnas con el modo no cabe: el texto más largo de cada columna del Tutorial 01 pide
      unos 530 px en inglés y 600 en español («Hastial inferior izquierdo [6]», «Sliding on the intersection of joints
      J1 and J3»), el doble del panel (300 px).
    - **Debajo de cada fila, a todo el ancho, la línea de palabras** (un hijo con la primera columna extendida; un
      delegado mide su alto con el ancho entero): la marca del crítico («◀ lowest FS, most pressure», B5), el modo sin
      su nombre («Falling», se explica solo), los demás datos de palabras con el suyo («Joint Code: 111») y, debajo, lo
      que siempre está a la vista (B11: truncada, el agua sube su FS, FS con y sin tensiones, FS con y sin
      sostenimiento, el tope de Barton-Bandis) y el motivo de una cuña no válida (B6). El crítico en negrita y lo no
      válido o desfasado en gris, la fila y su línea. Los datos por junta siguen solo en «Wedge Information».
    - **Los códigos y los frentes sin cuña, plegados** en un botón con flecha y su recuento («4 codes without a
      wedge», «1 code and 2 ends without a wedge»/«4 códigos sin cuña», «1 código y 2 frentes sin cuña»), cerrado al
      abrir la ventana y como lo deje el usuario mientras está abierta. Son `not_formed` y las notas `wedge.no_end`.
      Los demás avisos (agua, escalado que no se pudo hacer, parte fina, búsqueda detenida, sismo) siguen siempre a la
      vista: cambian cómo se lee un resultado. La zona de avisos toma el alto de sus líneas hasta seis y se desplaza
      después, desde la primera línea (sigue la decisión 11).

    Con los datos de partida no hay desplazamiento lateral en ninguno de los dos idiomas; si el usuario elige más
    números de los que caben, la tabla se desplaza de lado. Descartado: la tabla de cinco columnas (no cabe);
    párrafos, una línea por dato, como el programa de referencia (cada nombre se repite en cada cuña y no se compara
    de un vistazo); quitar la unidad de los valores sin ponerla en la cabecera (B12); plegar todos los avisos (B11).
    **Cambio del 2026-12-25** (R02-21): las filas se vuelven a medir también cuando cambia el ancho de una columna, no
    solo el de la tabla. Al pasar a otras unidades, el nombre de una cuña podía quedar cortado o con un hueco debajo.

## Decisión del cambio del 2026-12-21 (R01-04 de la Revisión 01)

19. **Las cuñas despreciables (RF-17).** Hasta hoy valía toda cuña de más de 1e-9 m³ (`MIN_VOLUME`, lo que se puede
    medir). Salían astillas de 0,3 mm de alto con FS 0 que pasaban a ser «la más crítica» del proyecto, en el analizador
    de combinaciones y en el barrido de orientaciones.
    - **El umbral del programa de referencia es 1e-4 m³, por volumen** (regla 1, contra sus resultados): de las 470 701
      cuñas con volumen de todos sus resultados de la Revisión 01 (cálculos por lotes, variantes y tablas de los
      probabilísticos), la menor mide 1,00016e-4 m³, y hay 22 822 entre 1e-4 y 1e-3 (el corte es nítido). Las nueve
      cuñas que este programa daba en su modelo de combinaciones y en su tutorial de combinaciones y él no, de 2,9e-7 a
      9,6e-5 m³; ninguna que él da medía aquí menos de 1e-4 (la menor, 1,7626e-4 m³). Con pesos específicos de 26 a 27
      kN/m³ no se distingue de un umbral de peso; se toma el volumen. Su ayuda no lo dice (habla solo del peso mínimo):
      es un dato medido. En sus modelos imperiales no hay cuñas pequeñas: aquí es 1e-4 m³ en cualquier sistema.
    - **Lo que hace**: en `_equilibrium`, una cuña medible de volumen menor que `negligible_volume` del modelo (spec 003,
      decisión 20) no es válida, con el motivo `wedge.negligible` («Smaller than a negligible wedge (Input Data,
      General)» / «Menor que una cuña despreciable (Datos de entrada, General)»: dice dónde se cambia). Va después de lo
      que impide medirla (1e-9 m³, una junta sin cara: su motivo verdadero, decisión 17) y antes del equilibrio y del
      tamaño mínimo, que se suma (RF-18 de la 003). `MIN_VOLUME` se queda en 1e-9: es lo que no se puede medir.
    - **Todo camino**: perímetro, frente, truncadas, escaladas (una cuña escalada por debajo del umbral queda no válida
      con ese motivo), colocadas por tramos, probabilístico, barrido y analizador pasan por `_equilibrium`.
    - **Contra la referencia, muestra a muestra** (guion de la revisión: cada cuña de sus cálculos por lotes y
      variantes, 1469 en los dos programas, y 500 muestras de cada uno de sus cinco tutoriales probabilísticos como casos
      deterministas): antes, 430 cuñas solo aquí y todas de menos de 1e-4 m³ (294 en las 500 muestras del de importar
      juntas); ahora ninguna, y ninguna de las que da la referencia mide aquí menos de 1e-4. Quedan dos de 1,008e-4 m³
      (dos cuñas de frente escaladas del tutorial de sostenimiento probabilístico) que la referencia, con su escalado un
      0,9 % menor (R01-32), deja justo por debajo.
    - **El barrido del tutorial de orientaciones**: la anomalía 2 (c) de la spec 013 era esto (su decisión 39).
    - **Descartados**: subir `MIN_VOLUME` a 1e-4 (no se podría bajar en un modelo de laboratorio); un umbral relativo
      al tamaño de la sección (en una caverna quitaría cuñas que la referencia conserva); dentro del tamaño mínimo
      (desmarcado por defecto: no actuaría).

## Decisión del cambio (2) del 2026-12-21 (R01-06 de la Revisión 01)

20. **La posición de la cuña cuando cabe igual de grande en varios sitios (RF-8).** El mayor triángulo de la cara de
    frente tiene una altura de vértice h única, pero los vértices con esa h pueden formar un segmento: un triángulo que
    ocupa el ancho entre dos hastiales paralelos sube y baja por ellos. El programa lineal de `search_face` da un extremo
    de ese segmento, el que cae; con un bulón suelto, el agua por cota o la presión de frente, el FS depende de él.
    - **Evidencia** (regla 1). Tutorial de truncamiento de la referencia (el de inicio con sus bulones): la cara de la
      [9] puede bajar 4,770 m y la de la [10] subir 2,345 m. Aquí la [10] quedaba abajo, donde su bulón suelto entra
      corto: FS 0,7231 frente a 0,7367 de la referencia; en el medio, **0,7367** (y 0,8591 con sus planos de truncamiento,
      como la referencia, donde daba 0,8291; la [9], 0,8017 en las dos). En las tres variantes de la revisión con agua por
      cota, la presión necesaria de los frentes pasa de −12,8…+9,5 % a +1,6…+5,2 % de la referencia: ella los pone hacia el
      0,60–0,65 de su recorrido, una regla que no se puede reproducir (su triángulo es hasta 1e-3 menor, decisión 6).
    - **Lo que hace** (`core/wedges/position.py`): tras la búsqueda, que no cambia, los contactos del triángulo con la
      sección (sus vértices en lados, vértices de la sección en sus lados, a 1e-6 del tamaño de la sección) y las
      direcciones en que desliza sin perder ninguno; el alcance, exacto contra el contorno convexo y, con entrantes,
      comprobado con la prueba de la búsqueda hasta el primer choque. Si el recorrido pasa de 1e-6 del tamaño de la
      sección, la cara va **al medio** (RF-1 de R01-06). Una cuña de frente escalada se escala sobre el baricentro de esa
      cara (decisión 4 de la 010).
    - **Lo que dice** (RF-2 y RF-3 de R01-06). Cada cuña guarda su recorrido (`position_range`: «line», el segmento del
      baricentro de su cara y su longitud; «area» para la escalada, decisión 32 de la 010) y si un bulón suelto de su
      frente (o de perímetro, en una de perímetro) la cruza en algún punto de él (`position_bolts`: un programa lineal
      en el punto del bulón y el del recorrido, exacto para una cuña convexa trasladada). El panel lo dice siempre a la
      vista («Position not unique: as large anywhere along 4.77 m, its centre from (272.01, 308.83) to (272.01, 313.60);
      given in the middle» / «Posición no única: …»; y «Its factor of safety depends on where it is: a spot bolt reaches
      it in that range» / «Su FS depende de dónde esté: …»), «Wedge Information» y el informe en una fila
      «Position»/«Posición» solo cuando alguna cuña la tiene, y la API en los datos de cada cuña. Las mallas no avisan: se
      repiten, y el desfase a lo largo del túnel es de la 012.
    - **Desfasado**: la huella de toda sección lleva `wedge_position` (1), como `wedge_measure`; los resultados guardados
      antes salen desfasados (spec 001, RF-12), también los del probabilístico y la orientación. El formato no cambia.
    - **Todo camino** pasa por `compute_wedges`: determinista, probabilístico, barrido, analizador y automatización.
    - **Descartado**: tomar el punto de la referencia (no se puede reproducir y no es mejor); el peor FS del recorrido
      (un equilibrio por posición en cada cuña y en cada muestra; arrastrar la cuña por su recorrido para verlo sería una
      función nueva, que R01-06 deja a la propietaria); cambiar `search_face` (sus tests dicen lo que da el programa
      lineal, exacto).

## Decisión del cambio del 2026-12-22 (R01-10 de la Revisión 01)

21. **Los colores de las cuñas no son los de las juntas (RF-24).** Las juntas llevan la paleta de Okabe e Ito (2008), que
    se queda. Las cuñas 1 a 8 llevaban la misma: el naranja era J1 en la barra de estado y la cuña [1] en la vista. Las
    diez tienen ahora colores de paletas publicadas (Tol 2021; ColorBrewer, Harrower y Brewer 2003), elegidos por su
    diferencia CIEDE2000 (Sharma, Wu y Dalal 2005): 13 o más con los ocho de las juntas y entre sí (la [3] y la [10]
    estaban a 9,6), y 30 o más entre las cuñas de códigos opuestos, las dos de frente y las consecutivas. Ninguno es gris
    (el de una cara de recorte y el de una cuña filtrada) ni se acerca a los modos de rotura de un bulón.
    - En los diseñadores, el contorno de cada cuña se dibuja a 3:1 o más del lienzo en los dos temas, como los bulones.
    - Con daltonismo no se pueden distinguir dieciocho colores entre sí: la cuña se identifica siempre por su número.
    - Descartado: una trama o un tono de la misma paleta (sobre una cara con luz un tono no se distingue de una sombra).

## Decisiones del cambio del 2026-12-23 (R01-12 de la Revisión 01)

22. **La lista del analizador, a la vista y vigente (RF-28, RF-32).**
    - Las columnas de los dos criterios se ponen tras la terna y la cuña, y la lista nunca es más estrecha que esas cuatro:
      recibía 102 px y la presión, por la que se ordena, quedaba fuera. Cambia el sitio en pantalla, no la copia ni el CSV.
    - La lista es de todas las ternas: su huella (`combinations_fingerprint`) lleva **todas las juntas y no la terna en
      uso**. Con la huella del modelo, que solo lleva las tres de la terna, usar otra dejaba la lista desfasada, y cambiar
      una junta de fuera de la terna la dejaba vigente con números que ya no valían.
23. **Una fila por terna y el resumen de lo que se ve (RF-29, RF-31).**
    - La cuña más crítica de una terna es la de mayor presión, peso, volumen o altura de vértice, o de menor FS, según el
      primer criterio, y entre iguales según el segundo; no depende de que la lista se ordene al revés. Una no válida solo
      si la terna no tiene otra. Desmarcada por defecto. En la API, `one_per_combination` de `combinations_compute`.
    - El resumen sale de las filas a la vista: con las cuñas de perímetro elegidas daba una de frente. Si todas son
      estables lo dice, y nombra las ternas sin ninguna cuña en la lista (hasta ocho; con más, cuántas). El `worst` de la
      API sigue siendo el de todas las filas.
    - **Evidencia** (regla 1): el tutorial de combinaciones de la referencia, con la junta 5 a 30/035, sin sostenimiento y
      con las cuñas de perímetro por presión y después por volumen: las diez filas de su ventana, en el mismo orden y con
      los tres decimales que enseña (la primera, 2-3-4, 0,047 MPa y 174,587 m³).

## Decisión del cambio (2) del 2026-12-23 (R01-14 de la Revisión 01)

24. **El ángulo de vértice es de las tres juntas, y se dice (RF-12).** El programa de referencia escribe otro en parte de
    las cuñas (decisión 6 (d)). Hallada su regla: 180° menos el ángulo cuando la proyección de la arista en la cara opuesta
    no va en el sentido de la arista siguiente, contadas en el orden en que se ven en la sección. Acierta 218 de 218
    cuñas de sus modelos y 17 442 de 17 442 de su automatización probabilística.
    - **Se queda la definición**: es la que da su propia ayuda. La regla hallada depende del orden en que se ven las
      aristas, no solo de la forma de la cuña.
    - **Se dice** en el dato emergente de la cabecera del panel, de la fila de «Wedge Information», de la casilla de
      «Filter Wedge Info» y de la lista de resultados de la automatización (`Field.tip`). Ningún número cambia.
    - **Lo que implica para el tamaño mínimo**: spec 003, decisión 22.
    - **Descartado por ahora**: el ángulo interior de cada cuña (la arista contra la cara opuesta, no contra su plano).
      No hay un valor publicado contra el que validarlo (regla 1) y cambiaría qué cuñas son válidas; lo decide la
      propietaria.

## Decisión del cambio (3) del 2026-12-23 (R01-37 de la Revisión 01)

25. **El ángulo de vértice es el de cada cuña, como en el programa de referencia (RF-12).** Decisión de la propietaria:
    aplicar su mismo criterio. **Sustituye a la definición de la decisión 24**, de la que queda el dato emergente.
    - **Regla**: para cada arista de la pirámide, s = el ángulo entre la arista y el plano de la junta opuesta (Priest
      1985); vale s si la proyección de la arista en ese plano y la arista siguiente tienen producto escalar positivo, y
      180° − s si no. El ángulo es el menor de los tres. La siguiente se cuenta según se ven en la sección: en sentido
      horario en las cuñas de perímetro y antihorario en las de frente. Si dos aristas se ven sobre la misma línea (una
      junta paralela al eje), el menor de los dos órdenes.
    - **No está publicada**: la ayuda del programa solo habla del ángulo mínimo entre la arista y el plano opuesto. Se
      halló comparando resultados.
    - **Evidencia** (regla 1): 1 469 cuñas de sus modelos deterministas, de perímetro y de frente, y 17 442 de perímetro
      de su automatización probabilística, todas a 1e-10°. En los resultados que vienen con dos de sus tutoriales, de otra
      versión, la cuña [10] lleva el sentido contrario; la versión actual, con el mismo modelo, no.
    - **Las cuñas de códigos opuestos tienen el mismo ángulo.** El recorte y el escalado no lo cambian.
    - **Límite conocido**: la regla salta de s a 180° − s cuando ese producto escalar cambia de signo.
    - **Desfasado**: la huella de toda sección lleva `wedge_apex_angle` (1), como `wedge_position`; los resultados
      guardados antes salen desfasados. El formato no cambia.

## Decisión del cambio (4) del 2026-12-23 (R01-15 de la Revisión 01)

26. **La fuerza normal y el modo con un sostenimiento pasivo (RF-11, RF-15).** El modo sale de las fuerzas activas A
    (Goodman y Shi 1985) y el FS con sostenimiento usa las normales de A + P. Una P que tira de la cuña hacia fuera de una
    junta dejaba en ella una normal negativa: −997 kN en una cuña del tutorial de combinaciones del programa de referencia.
    Su resistencia ya era 0 (OGR-CoreBlock 005, RF-7) y el FS, el correcto.
    - **Normal**: 0 donde sale negativa, como el programa de referencia. OGR-CoreBlock sigue dando la del equilibrio (su
      spec 006, «Casos límite»); el dato se corrige aquí, donde se enseña. Con las tensiones in situ no se toca: es la
      integral de las tensiones y puede ser de tracción si la junta la resiste (spec 008, RF-13 y RF-14).
    - **Modo**: el del FS que manda. El FS es el mayor de tres: sin sostenimiento, con él y de caída. Si manda el de caída,
      las juntas no cuentan: la cuña cae o se levanta en la dirección de A, con la fuerza motora |A| y sin fuerza de corte.
      Antes se daban la resistencia y la motora de esa caída con el modo de deslizar. Para una junta sin resistencia al
      corte, el de caída pasa al otro justo cuando FS·A + P tira de la cuña hacia fuera de la junta.
    - **Una normal negativa sola no cambia el modo**: con FS mayor que 1, A crece hasta FS·A en el límite y puede volver a
      apretar la junta. El programa de referencia tampoco lo cambia: tres cuñas con una de sus dos juntas a 0 siguen
      deslizando por la intersección.
    - **Empate**: con una junta sin resistencia y FS·A + P sin componente normal a ella (una presión cuya parte horizontal
      va según el rumbo de la junta), los dos FS son el mismo número y el redondeo elegía. Si ninguna junta de deslizamiento está
      apretada, cae. En dos cuñas del tutorial en ese caso el programa de referencia da «cae» en una y «desliza» en la
      otra; aquí caen las dos.
    - **La fuerza de un bulón** sigue siendo la de la dirección del movimiento por las fuerzas activas (spec 009, RF-30).
    - **Evidencia** (regla 1): FS, modo, fuerzas motora, resistente y de corte de todas las cuñas de perímetro con
      sostenimiento de las diez ternas del tutorial, a 1e-6, salvo el modo y las fuerzas de la del empate.
    - **Desfasado**: la huella de toda sección lleva `wedge_failure` (1). El formato no cambia.

## Decisión del cambio (5) del 2026-12-23 (R01-24 de la Revisión 01)

27. **Valores característicos y de cálculo (RF-10, RF-11).** Con una norma de diseño, el peso de la cuña y la fuerza de agua
    de sus juntas se enseñan sin coeficiente; las fuerzas motora, resistente, de corte y normal, la resistencia, el
    coeficiente sísmico de las notas y la fuerza de los bulones salen de los valores de cálculo. El programa de referencia
    enseña también de cálculo el peso y el agua, y quien compare los dos no sabía por qué difieren.
    - **Los valores no cambian**: el peso es el del bloque, que se comprueba con su volumen y su peso específico.
    - **Se dice con el número**: una nota del resultado, solo con norma y alguna cuña válida, da por cuánto multiplica el
      cálculo el peso (γG / γγ) y el agua. Los dos salen de las mismas funciones que usa el cálculo
      (`core/excavation/calculation.py`, `shown_factors`).
    - **Dónde**: el panel, «Wedge Information», el informe, la API y la hoja «Summary» del libro (spec 014, decisión 43); y
      en el dato emergente de cada dato del panel, de «Wedge Information», de su filtro, de la lista de la automatización y
      del analizador de combinaciones. El resumen de un lote no la repite. El CSV solo lleva su tabla.
    - **La presión necesaria** es la que lleva los valores de cálculo al FS de diseño; a ella no se le aplica coeficiente.
    - **Con tensiones in situ**, las normales son las de las tensiones, sin coeficiente (spec 008, decisión 22): una segunda
      nota lo dice donde gobiernan en alguna cuña.
    - **La huella y el formato no cambian**: un resultado guardado de antes sigue al día y no lleva la nota hasta que se
      recalcula; los datos emergentes sí lo dicen, porque salen de la norma del proyecto.
    - **Evidencia** (regla 1): peso × 1,35 y agua × 1,3 dan los valores del programa de referencia a 1e-4.
    - Fuera: las gráficas del probabilístico y de la orientación, que no lo dicen.

## Decisión del cambio del 2026-12-24 (programas lineales e hilos)

28. **Los programas lineales, en un hilo que no termina.** HiGHS (el de SciPy, `linprog`) crea un grupo de hilos propio por
    cada hilo que lo llama, y cuando ese hilo termina los suelta sin esperarlos. En Windows eso acababa a veces en una
    violación de acceso (0xC0000005) o en un bloqueo de la siguiente llamada. El servidor MCP hace cada cálculo largo en un
    hilo que termina.
    - **Arreglo.** `core/linear.py` resuelve todo programa lineal en un único hilo, creado con el primero y vivo hasta el
      final del proceso. Ningún otro módulo llama a `linprog` de SciPy (lo comprueba un test).
    - **Evidencia** (Windows, SciPy 1.18.1, HiGHS 1.12.0). 20 llamadas desde hilos que terminan: 9 procesos de 20 acababan
      bien; con el hilo único, 40 de 40. Servidor MCP por stdio, 110 cálculos: 3 de 10 dejaban de responder. Coste: 1,48 ms
      por llamada frente a 1,46.
    - **Los valores no cambian**: es la misma llamada con los mismos argumentos.
    - **Descartado:** reiniciar los hilos de HiGHS tras cada llamada (19,8 ms y API privada de SciPy); esperar a una versión
      nueva (no hay SciPy posterior, y HiGHS cerró sin arreglo su incidencia 3826, el mismo mecanismo en Linux).

## Dudas abiertas

(ninguna)
