# Spec 005 — Cuñas de perímetro y de frente

> Estado: borrador (2026-12-06)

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

La necesitan (dependencia dura): I-006, I-007, I-008, I-009, I-010, I-011, I-012, I-013, I-014, I-015.

Última reevaluación: ninguna todavía (se hace con `/sdd-clarify` antes del plan,
y otra vez si cambia alguna dependencia).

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

## Usuarios / actores

- Geotécnico que identifica las cuñas que caen o deslizan y cuánta presión necesitan.
- Revisor que compara con un cálculo a mano o con otro programa.
- Las specs de sostenimiento (009), escalado (010), probabilístico (012) y orientación (013), que
  parten de estas cuñas.

## Historias de usuario

- H1: Como geotécnico quiero ver todas las cuñas posibles con su nombre, su FS y su modo nada más
  dibujar la sección.
- H2: Como geotécnico quiero la presión de sostenimiento que necesita cada cuña para el FS de diseño.
- H3: Como revisor quiero, por cada junta de cada cuña, su área, su traza, su persistencia y las
  fuerzas normal, de agua y resistente, para comprobar a mano el FS.
- H4: Como geotécnico quiero saber, para cada tramo del perímetro, la mayor cuña que puede apoyarse
  en él.

## Requisitos funcionales (EARS)

**Cuñas de perímetro**

- **RF-1** (ubicuo): EL SISTEMA formará, para cada uno de los ocho códigos de juntas de la terna
  elegida (spec 004), la cuña de perímetro como el poliedro limitado por los tres semiespacios del
  código y por la superficie de la excavación extruida a lo largo del eje (spec 003).
- **RF-2** (ubicuo): EL SISTEMA calculará de cada código la cuña de mayor volumen que puede formarse
  con su cara expuesta sobre el perímetro de la excavación sin que ninguna junta atraviese la
  sección (máximo bloque clave, Goodman y Shi 1985).
- **RF-3** (ubicuo): EL SISTEMA numerará las cuñas de perímetro con el código de juntas más uno (000 →
  1 … 111 → 8), con «1» para el semiespacio inferior de cada junta, y dejará sin número los códigos
  que no formen cuña.
- **RF-4** (ubicuo): EL SISTEMA colocará el vértice de todas las cuñas de perímetro en el plano z = 0
  (spec 003, RF-3).
- **RF-5** (ubicuo): EL SISTEMA aceptará secciones no convexas y calculará la cuña máxima de cada
  código sobre la parte del perímetro que la junta pueda exponer, sin cruzar el interior de la
  excavación.
- **RF-6** (estado): MIENTRAS la longitud del túnel sea finita, EL SISTEMA limitará la longitud z de
  cada cuña a la del túnel (spec 003, RF-13).
- **RF-7** (ubicuo): EL SISTEMA dará a cada cuña su nombre por sector (spec 003, RF-9 y RF-10).

**Cuñas de frente**

- **RF-8** (estado): MIENTRAS esté activo el cálculo de cuñas de frente (spec 003, RF-14), EL SISTEMA
  formará en cada frente (plano perpendicular al eje) la cuña máxima de las juntas de la terna cuya
  cara expuesta quepa dentro de la sección, y las numerará 9 (frente cercano o techo) y 10 (frente
  lejano o fondo).
- **RF-9** (ubicuo): EL SISTEMA dará de cada cuña de frente su código de juntas, sin que su número
  dependa de él, y longitud z nula.

**Datos de cada cuña**

- **RF-10** (ubicuo): EL SISTEMA dará de cada cuña: nombre y número, FS, volumen, peso, longitud z,
  área expuesta en la excavación, presión de sostenimiento necesaria, fuerza resistente, fuerza
  motora, fuerza de corte, altura de vértice, ángulo de vértice, parámetro de escala y parámetro
  que la escala (spec 010), modo de rotura, orientaciones de las juntas de deslizamiento, dirección
  de deslizamiento (Este, Norte, Arriba y trend/plunge) y código de juntas.
- **RF-11** (ubicuo): EL SISTEMA dará por cada junta de cada cuña: área, persistencia (mayor
  distancia entre dos puntos de la cara), longitud de traza (medida sobre la superficie 3D de la
  excavación, no proyectada), fuerza normal, fuerza de agua (spec 007) y resistencia al corte.
- **RF-12** (ubicuo): EL SISTEMA definirá la altura de vértice como la menor distancia, en el plano de
  la sección, del vértice de la cuña al contorno de la excavación, y el ángulo de vértice como el
  menor ángulo entre la línea de intersección de dos juntas y la tercera.
- **RF-13** (ubicuo): EL SISTEMA calculará FS, modo, fuerzas y presión necesaria con el equilibrio de
  bloque de OGR-CoreBlock (spec 006), entregándole la geometría de la cuña y, como superficie de
  apoyo del sostenimiento, los polígonos de su cara expuesta con sus normales hacia la excavación.
- **RF-14** (ubicuo): EL SISTEMA definirá la presión de sostenimiento necesaria como la presión
  uniforme, normal a la superficie de la excavación sobre la cara expuesta, que lleva la cuña al FS de
  diseño, y será cero si la cuña ya lo alcanza.
- **RF-15** (ubicuo): EL SISTEMA expresará los modos con los nombres de OGR-CoreBlock: estable sin
  condiciones, cae, se levanta, desliza sobre la junta i, desliza por la intersección de las juntas
  i y j.
- **RF-16** (ubicuo): EL SISTEMA mostrará el FS de una cuña infinitamente estable como «Stable»/
  «Estable», nunca como un número grande, y la dejará fuera de medias y estadísticas.
- **RF-17** (no deseado): SI una cuña no es válida (no se forma, no pasa el tamaño mínimo o el filtro
  de modos, spec 010), ENTONCES EL SISTEMA la listará en gris con el motivo.

**Por tramo de perímetro**

- **RF-18** (ubicuo): EL SISTEMA dará, para cada tramo de la sección (spec 002, RF-22), qué cuñas se
  apoyan en él y, de ellas, la mayor altura de vértice, el mayor peso y la mayor presión necesaria.

**Presentación**

- **RF-19** (ubicuo): EL SISTEMA mostrará los datos de RF-10 y RF-11 en la lista de cuñas del panel
  (spec 001, RF-8), en una tabla completa de cuñas copiable y en el informe (spec 014), con el mismo
  filtro de campos y las unidades del proyecto.
- **RF-20** (ubicuo): EL SISTEMA destacará la cuña de menor FS y la de mayor presión necesaria en la
  lista y en la barra de estado.
- **RF-21** (ubicuo): EL SISTEMA dará a cada cuña un color estable ligado a su número, el mismo en
  todas las vistas, la lista y el informe.

## Requisitos no funcionales

**Validación numérica**

- **Caso de contraste del Tutorial 01** del programa de referencia (tabla en el análisis,
  `04_resultados_y_salidas.md`; captura 075): seis cuñas (1, 3, 6, 8, 9, 10) con sus FS, volúmenes,
  pesos, longitudes z, áreas expuestas, presiones necesarias, fuerzas resistentes y motoras, alturas y
  ángulos de vértice, modos, direcciones de deslizamiento, códigos, y áreas, persistencias, trazas,
  fuerzas normales y resistencias por junta. Tolerancia: una unidad de la última cifra publicada
  (0.001 en los valores con tres decimales, 0.01 en los de dos), en las unidades del caso (m, m², m³,
  MN, MPa, °), con la sección del tutorial y J1 rugosa (φ 35°, c 0.01 MPa), J2 y J3 lisas (φ 20°).
- **Manual de teoría del programa de referencia, ejemplo de cálculo**: túnel cuadrado de 3 × 3 m, eje
  hacia el norte y horizontal, juntas 45/000, 45/060 y 45/300: cuña de techo de código 011 con volumen
  3.375 m³ y área de cada junta 5.5114 m² (tolerancia 1e-4 relativa).
- **Ejemplo de tensiones del mismo manual**, sin tensiones: cuadrado de 5 × 5 m, juntas 45/180,
  45/060, 45/300: cuña de techo de volumen 5.208 m³ y área de junta 5.103 m².
- **Simetría**: sección circular con las juntas por defecto da seis cuñas simétricas dos a dos
  (captura 113: volúmenes y FS iguales en las parejas, a 1e-9 relativo).
- **Analítica**: en un túnel de techo plano, la cuña de techo es una pirámide cuya base es su cara
  expuesta en el techo, y su volumen es V = A·h/3 con A el área expuesta y h la altura de vértice
  (1e-12 relativo); con tres juntas de igual buzamiento β separadas 120° en dirección, la base es un
  triángulo equilátero y h = r·tan β, con r el radio de su círculo inscrito.

**Otros**

- Rendimiento: las cuñas de perímetro y de frente de una sección de 200 vértices se calculan en menos
  de 100 ms (sin tensiones in situ), para que la edición redibuje en menos de 400 ms (spec 001).
- Por lotes: el cálculo admite lotes de orientaciones de juntas y de eje (arrays) para las specs 012 y
  013, con el mismo resultado que el cálculo uno a uno.
- API: «calcular cuñas» y «datos de la cuña n» son operaciones de la API (spec 015). Idiomas EN/ES.

## UX

Guía de interfaz (`spec/constitution/guia-de-interfaz.md`): B4 (color de cuña estable: RF-21), B5
(crítico destacado: RF-20), B6 (cuñas no válidas en gris con motivo: RF-17), B11 (el FS infinito no
deforma estadísticas: RF-16), B12 (unidades junto a cada dato: RF-19).

- [ ] Los colores de cuñas coinciden con el resto de vistas y se distinguen sin color (número).
- [ ] Cada número lleva su unidad o criterio.
- [ ] Lo no válido dice por qué.
- [ ] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro.

## Casos límite

- Cuña prismática (dos juntas cuya intersección es paralela al eje): longitud z infinita; con túnel
  infinito no se calcula y se dice por qué; con longitud finita, ver Dudas.
- Una junta perpendicular al eje: no forma cuña de perímetro con ese código.
- Cuña que toca dos tramos no contiguos de una sección no convexa.
- Cuña de volumen menor que 1e-9 m³: no válida («demasiado pequeña»).
- Seis cuñas exactas con dos códigos vacíos; menos de seis con secciones muy irregulares.
- Juntas paralelas: ninguna cuña (spec 004).

## Fuera de alcance

- El equilibrio, la resistencia y la presión necesaria como fórmulas (OGR-CoreBlock 005 y 006).
- Agua, superficies, tensiones, sostenimiento, escalado (specs 006 a 010).
- Bloques no tetraédricos de más de tres juntas.

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Tabla del Tutorial 01 reproducida campo a campo dentro de la tolerancia; ejemplos del manual de
  teoría y casos analíticos en verde.
- Demostración manual de la lista de cuñas y la tabla completa en los dos idiomas.

## Recibido de la spec 003 (reevaluación del 2026-12-08)

La 003 trae los datos generales de la excavación, el convenio de ejes y las funciones que los
traducen (`ogr_infrablock.core.excavation`); esta spec los **aplica** a sus cuñas (decisión de la
propietaria del 2026-12-08). Se tendrá en cuenta al reevaluarla:

- Nombre de cada cuña (su RF-7) con `naming.perimeter_name` y `naming.end_name` (003, RF-9 a RF-11).
- Equilibrio con `calculation.equilibrium_arguments` (peso de cálculo, sismo y su dirección, FS de
  diseño), `design_joints` y `design_water_force` (003, RF-16, RF-17, RF-19, RF-20, RF-24).
- Longitud finita (su RF-6) con `calculation.length_limit`, el límite de extensión a lo largo de Z del
  escalado de OGR-CoreBlock 013 (003, RF-13).
- Tamaño mínimo (su RF-17) con `calculation.size_problem` (003, RF-18).
- Pasa a esta spec el antiguo RF-21 de la 003: escribir junto al resultado de una cuña con sismo la
  dirección y el coeficiente aplicados.
- Pasan a su validación los nombres de la tabla del Tutorial 01 (Floor [1], Lower Right [3], Lower Left
  [6], Roof [8], Near End [9], Far End [10]) y la simetría del convenio (girar 180° el trend intercambia
  izquierda y derecha y los frentes sin cambiar los FS).
- Pasa a sus dudas: cómo se recorta, con longitud finita, una cuña de frente más profunda que la
  longitud del túnel.

## Recibido de la spec 004 (reevaluación del 2026-12-08)

La 004 trae las juntas, la terna, sus propiedades y la importación (`ogr_infrablock.core.joints`); el
**analizador de combinaciones** pasa a esta spec, porque calcula las cuñas de cada terna (decisión de la
propietaria del 2026-12-08). Se tendrá en cuenta al reevaluarla:

- Las tres juntas de la terna, en el orden de sus papeles, con su número, orientación, normal y
  resistencia como la toma `block_equilibrium` (`calculation.wedge_joints`) y la de cálculo con la norma
  (`design_wedge_joints`) (004, RF-15 y RF-30). Las juntas paralelas de la terna (`combinations.
  parallel_pairs`, umbral de OGR-CoreBlock, 1e-4°) no forman cuña: la lista lo dice con el mensaje de la
  004 (RF-29).
- Los RF del analizador, tal como estaban en la 004 (sus RF-16 a RF-26): habilitado con más de tres juntas
  y deshabilitado con su motivo con tres; «Compute Combinations»/«Calcular combinaciones» con el resto del
  modelo igual y una fila por terna y cuña; en cada fila la terna, la cuña (nombre y número), su FS, la
  presión necesaria, el peso, el volumen y el modo; ordenar por un criterio y otro («Sort By»/«Then By»)
  entre presión necesaria, FS, peso, volumen y altura de vértice, ascendente o descendente; filtrar por
  todas, de perímetro, de frente o una por su nombre; la terna de la fila elegida resaltada en su
  estereográfica; «Use selected combination»/«Usar la combinación elegida» con deshacer (con
  `joints_combination(combination=…)` de la API de la 004); el resumen de la más desfavorable (mayor
  presión necesaria y menor FS); copiar y exportar a CSV y a hoja de cálculo; la lista guardada con el
  proyecto y desfasada si el modelo cambia; el cálculo en segundo plano con progreso y Cancelar. La lista
  de ternas y su orden son los de la 004 (`combinations.all_combinations`).
- Dudas que vienen con él: ¿la lista se guarda con el proyecto o se descarta al cerrar el diálogo, como en
  el programa de referencia (su ayuda: «the results of the Combination Analyzer are not saved»)? Si se
  guarda, su huella tiene que contar todas las juntas: la de la parte `joints` de la 004 cuenta solo las de
  la terna (004, RF-32). ¿Se ordena por defecto solo por las cuñas de perímetro o también por las de
  frente? Con 30 juntas (4060 ternas), aviso del número antes de calcular.
- Pasa a su validación: con el Tutorial 15 (eje 45/0, cinco juntas) las 10 ternas y la presión máxima
  necesaria del analizador de la referencia (falta leer su lista), y para cada terna los mismos resultados
  que calcular esa terna a mano (igualdad exacta). Rendimiento: 10 juntas (120 ternas) sin tensiones in
  situ en menos de 5 s.
- Los colores de las caras de junta de cada cuña son los de la 004 (`gui.joint_values.joint_colour`, el
  color del número de la junta).

## Dudas abiertas

- [NECESITA ACLARACIÓN: las coordenadas exactas de la sección del Tutorial 01 están en su fichero
  (`../Referencias/Ejemplos/`); ¿se transcriben a un fichero de test del repositorio (solo números) o
  el test lee la referencia privada y se salta si no está?]
- [NECESITA ACLARACIÓN: ¿se calculan cuñas prismáticas con longitud finita? El informe del programa
  de referencia dice «Prismatic Wedges Computed: No».]
- [NECESITA ACLARACIÓN: en secciones no convexas, ¿una cuña de un código puede tener dos posiciones
  máximas distintas (dos tramos)? ¿Se da la mayor o las dos?]
- [NECESITA ACLARACIÓN: el método exacto de la cuña máxima (Goodman y Shi 1985, cap. 8) debe
  comprobarse en la fuente antes del plan; la ayuda solo describe el resultado.]
