# Spec 007 — Agua en las juntas

> Estado: aprobada (2026-12-08) tras la reevaluación. La propietaria pidió reevaluarla contra el código, la
> bibliografía y la documentación, y seguir con plan, tareas e implementación hasta completarla. Las seis
> dudas abiertas se cierran con la evidencia de la referencia en «Decisiones de la reevaluación» (1 a 8),
> para su revisión; el resto de las decisiones (9 a 22) también llevan su evidencia.
>
> **Hecha (2026-12-08).** Validada con 566 tests en verde (`tasks.md`, «Validación»); la propietaria confirmó C-007
> con la `v0.1.2`, pidió arreglar también los botones de la tabla de coordenadas (spec 002), dio por buenas las
> capturas y las decisiones de la reevaluación (1 a 22) y la cerró.
>
> **Cambio del 2026-12-09** (tras cerrarla, a petición de la propietaria, sin spec aparte): los avisos del agua llegaban
> a la ventana con palabras en inglés dentro del texto en español (RF-22 nuevo, decisión 23; tareas T13 y T14).
>
> **Cambio del 2026-12-21** (tras cerrarla, a petición de la propietaria): función nueva de la Revisión 01 (R01-20).
> Una malla alrededor de una excavación que drena no sabe que la presión es nula en ella y da varias veces la fuerza del
> agua: «La excavación drena» mete su contorno en la interpolación con presión nula (RF-23), solo con Chugh modificado
> (RF-24); las cuñas de frente, presión nula en su cara, y nada de d/D en las de perímetro (RF-25); el diálogo dice qué
> interpola (RF-26) y la vista pinta la presión de la malla, que la API da en cualquier punto (RF-27). Fichero 16.
> Decisiones 24 a 30; tareas T15 a T21.
>
> **Cambio del 2026-12-23** (tras cerrarla, a petición de la propietaria): Revisión 01, R01-21. El dato emergente de
> «Presión nula en el contorno» dice que su reparto es una hipótesis, prudente por lo general, y dónde se queda corta
> (RF-28). Ningún número cambia. Decisión 31; tareas T22 y T23. Y el cálculo con esa casilla, más rápido con los mismos
> números hasta el último bit (decisión 32; tarea T24).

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
| C-006 Equilibrio de bloque rígido | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.1.0` o posterior |
| C-007 Presiones de agua sobre una junta | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta fijada trae su código (ver abajo) |
| I-005 Cuñas de perímetro y de frente | este repositorio | **dura** | `005-cunas-de-perimetro-y-de-frente` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-006 Superficies del terreno y truncamiento | este repositorio | **dura** (añadida en la reevaluación: el tipo «por superficie», el plano del pozo y la regla de que las caras de recorte no llevan agua son suyos) | `006-superficies-del-terreno-y-truncamiento` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-011 Vistas | este repositorio | blanda (RF-15) | la 011 pinta en 3D los contornos de presión sobre las juntas con la función de presión de esta spec |
| I-014 Informe | este repositorio | blanda (RF-13) | el informe repite las notas del agua que esta spec deja en el resultado |

Comprobada el 2026-12-08: C-006 «Hecho» (2026-12-07) en el roadmap de OGR-CoreBlock con la versión 0.1.0, y la
etiqueta fijada en `pyproject.toml` es `v0.1.2`. C-007 está «Hecho» (2026-12-07) y su código
(`ogr_coreblock.water`) viene ya en la `v0.1.0` (su `CHANGELOG.md` publica la spec 007 en la `v0.1.0`; la
`v0.1.2` lo trae igual), aunque la columna «Versión» de ese roadmap la pone en la 0.2.0. Se usa con la `v0.1.2`
por la misma decisión de la propietaria del 2026-12-08 para las specs 003 y 004 (regla 10, punto 2: el código
de la dependencia está en la etiqueta fijada aunque la columna diga una versión posterior); **confirmado por la
propietaria para esta spec el 2026-12-08**. I-005 e I-006 están en `spec/completed/` y el roadmap las marca «Hecho»
(2026-12-08). El mapa del roadmap de Block (fila I-007: C-006, C-007; I-005) coincide con esta tabla salvo I-006,
que era implícita (RF-4 y RF-8 usan sus superficies y su plano) y aquí se escribe.

La necesitan (dependencia dura): ninguna todavía.

Última reevaluación: 2026-12-08 (`/sdd-clarify`), contra las specs 001 a 006 terminadas y su código (la
propiedad de junta de `core/joints/model.py` y su editor común con páginas del programa, `add_page`; las cuñas
de `core/wedges/` —`compute_wedges`, `JointFace.water_force` a 0, `solid.measures`, los recortes y sus caras
`CLIP`—, la parte `boundaries`, el formato 6, la tabla de coordenadas, la vista de la sección, el panel y la
ventana de cuñas), OGR-CoreBlock `v0.1.2` (`water.water_force` con presiones en los vértices o como función,
`water.face_polygons`, `mechanics.block_equilibrium` con `active`), las specs 011, 012, 014 y 015 en borrador,
la ayuda del programa de referencia («Water Pressure», «Water Pressure Grid», «Interpolation Method», su
«What's New» del pozo y sus «References»), su manual de teoría (§2.1.4, fuerza de agua), su Tutorial 17 con
sus capturas y sus ficheros de ejemplo, y el análisis de su interfaz (captura 045), todo en `../Referencias/`.

## Contexto y objetivo

Las excavaciones subterráneas suelen drenar y el agua en las juntas se toma nula, pero hay casos en
que pesa: gunita sin drenes, cavernas bajo el nivel freático, pozos profundos (Hoek y Brown 1980;
Hoek, Kaiser y Bawden 1995). El programa de referencia da la presión de agua como propiedad de junta
(análisis de su interfaz, `../Referencias/`, captura 045): **constante**, **por cota** del nivel freático,
**por la superficie del terreno o de truncamiento** como línea piezométrica y por una **malla de presiones**
interpolada; en pozo, por la **distancia del freático sobre el frente de techo** o por el **plano del terreno o
de truncamiento** del techo (su «What's New»; Tutorial 17), con la opción «presión nula en el contorno». Su
manual de teoría (§2.1.4) da la fuerza de agua de cada cara de junta como la suma, por subtriángulos, de la
presión por el área en la normal hacia la cuña. Esta spec define de dónde sale la presión en cada punto de
una junta de una cuña de excavación, cómo se da y se ve la malla, y qué dice el resultado. La fuerza sobre un
polígono y cómo entra en el equilibrio son de OGR-CoreBlock (specs 007 y 006).

## Usuarios / actores

- Geotécnico de cavernas, túneles bajo el freático y pozos.
- Hidrogeólogo que aporta medidas de piezómetros o el resultado de un cálculo de filtración.
- Las specs de vistas (011), informe (014) y automatización (015), que toman de esta la presión y sus datos.

## Historias de usuario

- H1: Como geotécnico quiero dar una presión constante en una junta para un tanteo rápido.
- H2: Como geotécnico quiero dar la cota del nivel freático y que la presión crezca con la
  profundidad, con la excavación drenada o no.
- H3: Como hidrogeólogo quiero cargar una malla de presiones medidas o calculadas y elegir cómo se
  interpola.
- H4: Como geotécnico de pozos quiero estudiar cómo cambia el FS con la profundidad de la cuña bajo
  el freático.
- H5: Como revisor quiero ver la fuerza de agua de cada junta de cada cuña y saber cuándo el agua sube el FS.

## Requisitos funcionales (EARS)

**Tipos de presión (propiedad de junta)**

- **RF-1** (ubicuo): EL SISTEMA dará a cada propiedad de junta un tipo de presión de agua (decisiones 1 y 2):
  «No Water»/«Sin agua» (por defecto), «Constant»/«Constante», y en túnel «Elevation»/«Por cota»,
  «Ground/Truncation Surface»/«Por superficie» y «Pressure Grid»/«Por malla»; en pozo «Distance Above Roof
  End»/«Distancia sobre el frente de techo» y «Ground/Truncation Plane»/«Por plano». Los tipos del otro modo
  se ven deshabilitados con su motivo (B6) y la propiedad conserva los datos de todos.
- **RF-2** (ubicuo): EL SISTEMA aplicará la presión constante uniforme sobre toda la cara de la junta.
- **RF-3** (ubicuo): EL SISTEMA calculará la presión por cota como u = γw·(zw − y) en cada punto de la cara,
  con zw la cota del freático en coordenadas de la sección e y la coordenada Y del punto en la sección
  (decisión 4), y nula por encima del freático.
- **RF-4** (ubicuo): EL SISTEMA calculará la presión por superficie como por cota, tomando como zw en cada
  punto la Y más alta de la superficie del terreno en la X del punto, prolongada en horizontal más allá de sus
  extremos; sin superficie del terreno, la de truncamiento (decisión 5). Solo vale una superficie que encaja en
  la sección del momento (spec 006, RF-26).
- **RF-5** (opcional): DONDE el usuario marque «Zero Pressure on Boundary»/«Presión nula en el contorno» (tipos
  por cota, por superficie, por distancia y por plano), EL SISTEMA multiplicará la presión hidrostática de cada
  punto por min(1, d/D), con d su distancia a la excavación y D la mayor distancia de un vértice de esa cara de
  junta (decisión 6).
- **RF-6** (ubicuo): EL SISTEMA calculará la fuerza de agua de cada cara de junta sobre sus polígonos (uno por
  parte convexa de la cuña), con la presión nominal en sus vértices cuando es lineal en la cara (exacta) o como
  función de los puntos integrada por subdivisión cuando no (OGR-CoreBlock 007, RF-8, RF-9); solo actúa la
  presión positiva, en la normal de la junta hacia la cuña, y nunca sobre las caras de recorte ni las libres
  (spec 006, RF-12).
- **RF-7** (estado): MIENTRAS el eje no sea horizontal y el tipo sea por cota, por superficie o por malla, EL
  SISTEMA tomará la presión en el plano de la sección extruida a lo largo del eje (la Y de la sección como cota,
  decisión 4) y, si el plunge supera 5°, dirá en el resultado que así se ha tomado (decisión 7).
- **RF-8** (estado): MIENTRAS el modo sea pozo, EL SISTEMA calculará la presión por distancia sobre el frente de
  techo como u = γw·(d + p), con d la distancia del freático sobre el frente de techo y p la profundidad del
  punto bajo ese frente, tomando las cuñas de perímetro a media longitud del pozo, la cuña de techo [9] en el
  frente de techo y la de fondo [10] a la longitud del pozo (decisión 8); y por plano, tomando como d la
  distancia del plano del terreno del techo (spec 006, RF-17) o, sin él, la del plano de truncamiento del
  frente de techo (spec 006, RF-14).
- **RF-9** (ubicuo): EL SISTEMA mostrará la fuerza de agua de cada junta de cada cuña en sus datos (spec 005,
  RF-11: «Joint Water Force»), en el panel, en «Wedge Information» y en la API.

**Malla de presiones**

- **RF-10** (evento): CUANDO el usuario elija «Analysis → Water Pressure Grid...»/«Análisis → Malla de presiones
  de agua...», EL SISTEMA abrirá una tabla de puntos X, Y, valor con el tipo de valor (presión de poro, altura
  piezométrica total o altura de presión, cada uno en su unidad) y el método de interpolación.
- **RF-11** (ubicuo): EL SISTEMA permitirá teclear, pegar desde una hoja de cálculo, importar y exportar la
  malla como texto con una fila «x y valor» separada por comas, puntos y comas, tabuladores o espacios.
- **RF-12** (ubicuo): EL SISTEMA interpolará con uno de estos métodos (decisión 3): placa delgada (Duchon
  1976), placa delgada local con los 10 puntos más próximos (Franke 1982), Chugh (Chugh 1981), Chugh modificado
  (solo los triángulos de puntos de cuadrante que contienen el punto), red irregular de triángulos de Delaunay
  con interpolación lineal, inverso de la distancia al cuadrado (Shepard 1968) y lineal por cota.
- **RF-13** (ubicuo): EL SISTEMA usará como método secundario, donde el elegido no dé valor (fuera de la
  envolvente convexa, sin puntos en los cuatro cuadrantes, sin triángulo que contenga el punto), la placa
  delgada local y, si tampoco, el inverso de la distancia, y dirá en el resultado en cuántos de los puntos
  evaluados hizo falta.
- **RF-14** (ubicuo): EL SISTEMA convertirá alturas en presión con u = γw·(h − y) para la altura total y
  u = γw·hp para la de presión, con y la Y del punto en la sección, y tomará nula toda presión negativa.
- **RF-15** (ubicuo): EL SISTEMA dibujará los puntos de la malla en la vista de la sección (triángulos), con sus
  valores si el usuario lo elige («View → Water Grid Values»/«Ver → Valores de la malla de agua», una preferencia
  suya). Los contornos de presión interpolada sobre las caras de las juntas en 3D pasan a la spec 011, con la
  función de presión de esta spec (decisión 17).
- **RF-21** (no deseado): SI la malla tiene dos puntos en el mismo sitio con valores distintos, ENTONCES EL
  SISTEMA no la aceptará y dirá qué filas son; dos puntos iguales con el mismo valor cuentan como uno.

**Peso específico del agua**

- **RF-16** (ubicuo): EL SISTEMA usará el peso específico del agua de la spec 003 (9,81 kN/m³ por defecto) en
  todos los tipos salvo el constante y el de presión de poro de la malla.

**Resultado, fichero y API**

- **RF-17** (no deseado): SI el tipo de una propiedad no se puede aplicar (un tipo del otro modo, sin superficie
  o sin plano que valga, un pozo sin longitud con el tipo por distancia o por plano, una malla sin puntos),
  ENTONCES EL SISTEMA no pondrá agua en las juntas de esa propiedad y lo dirá en el resultado.
- **RF-18** (ubicuo): EL SISTEMA dirá, en el panel, en «Wedge Information» y en la API, de cada cuña cuyo FS
  sube con el agua que el agua sube su FS (B11; Tutorial 17: el agua aprieta algunas cuñas contra su junta de
  deslizamiento).
- **RF-19** (ubicuo): EL SISTEMA guardará el tipo y los datos de agua de cada propiedad y la malla en el proyecto
  (formato 7); un fichero de la versión 6 se abre con «Sin agua» en todas las propiedades y sin malla.
- **RF-20** (ubicuo): EL SISTEMA dará en la API el agua de cada propiedad con las juntas (`joints_set`,
  `input_data_set`) y leer, poner, leer de un fichero y exportar la malla, cada cambio en un paso que se deshace,
  en unidades internas y con los mensajes en inglés.

## Requisitos no funcionales

**Validación numérica**

- **Analítica** (1e-12 relativo, presiones lineales): en una cara triangular totalmente bajo el freático, con
  presión por cota, la fuerza es γw·(zw − y_c)·A con y_c la Y del centroide; cortada por el freático, la de la
  parte sumergida (integral cerrada del triángulo recortado); constante, u·A; por distancia en pozo,
  γw·(d + p_c)·A. Con la presión nula en el contorno sobre una cuña de techo plano (cara triangular con un lado
  en la excavación), la integral cerrada de u_h·d/D sobre el triángulo, a la tolerancia de la subdivisión
  (1e-4 relativo).
- **Interpolación**: cada método reproduce un campo lineal u = a + b·x + c·y dentro de la envolvente (1e-9),
  salvo el inverso de la distancia, que solo reproduce los valores en los puntos de la malla, y el lineal por
  cota, que reproduce campos que dependen solo de y; la placa delgada se contrasta además con su solución
  cerrada en los cuatro vértices de un cuadrado (decisión 3); Chugh con la media de sus cuatro planos hecha a
  mano.
- **Tutorial 17 del programa de referencia** (pozo de 5 m de diámetro, sección de 40 vértices de su fichero de
  ejemplo, juntas 60/180, 90/060 y 55/300, φ 35°, γ 0,027 MN/m³, γw 0,00981 MN/m³): con longitud 10 m y el
  freático en el frente de techo, las cuñas Oeste [2], Noreste [4], Suroeste [5] y Este [7] dan FS 0,085,
  0,065, 0,132 y 0,000, fuerzas resistente y motora 0,039/0,454, 0,032/0,491, 0,054/0,413 y 0,000/0,468 MN,
  presión necesaria 0,046, 0,053, 0,043 y 0,050 MPa y fuerzas de agua por junta 0,163/0,442/0,100,
  0,145/0,436/0,097, 0,089/0,400/0,106 y 0,138/0,405/0,163 MN; con el freático a 10 m, FS 0,052, 0,085, 0,107 y
  0,020 y sus demás datos; con longitud 100 m y el freático en el techo, FS 0,041, 0,092, 0,099 y 0,031. A
  media unidad de la última cifra publicada (sus capturas dan tres decimales).

**Otros**

- Rendimiento: con una malla de 1000 puntos y la placa delgada local, recalcular las cuñas tras una edición
  sigue por debajo de 400 ms.
- API: el agua de las propiedades y la malla son datos de la API (RF-20; la spec 015 los expone por MCP).
- Idiomas EN/ES.

## UX

Guía de interfaz (`spec/constitution/guia-de-interfaz.md`): B11 (avisar de lo que no está del lado de la
seguridad: el agua puede subir el FS de algunas cuñas, RF-18; una presión tomada como en túnel horizontal,
RF-7), B6 (tipos del otro modo deshabilitados con su motivo, RF-1; la malla sin uso dice por qué), B8 (tabla
tolerante: pegar, filas vacías, coma decimal), B12 (unidades de presión y de altura, RF-10).

- [x] La acción está en un menú y en el buscador de órdenes.
- [x] Lo deshabilitado dice por qué.
- [x] Cada número lleva su unidad.
- [x] Cambiar un dato recalcula y redibuja.
- [x] Las entradas numéricas seleccionan al entrar y validan en línea.
- [x] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro.

## Casos límite

- Freático por debajo de toda la cuña: fuerza nula.
- Freático que corta una cara: solo la parte sumergida carga (corte exacto por la línea de presión nula).
- Malla con un solo punto o con puntos alineados: la placa delgada no se puede formar y se usa el inverso de la
  distancia (RF-13).
- Malla con puntos duplicados con valores distintos: se rechaza con sus filas (RF-21).
- Presión de agua que levanta la cuña o la separa de todas sus juntas: lo decide el equilibrio (OGR-CoreBlock
  006; Tutorial 17, cuña [7]: «Falling»).
- Agua en las caras de recorte de la spec 006: nunca (RF-6).
- Pozo sin longitud con el tipo por distancia o por plano: sin agua y dicho (RF-17).
- Tipo de túnel en un pozo o de pozo en un túnel: sin agua y dicho; la propiedad lo conserva (RF-1, RF-17).
- Cuñas de frente en túnel: las mismas reglas con la X, Y de cada punto (decisión 9).

## Fuera de alcance

- Cálculo de filtración (es de OGR FEM2D); presiones transitorias.
- Leer los resultados de filtración de OGR FEM2D u OGR Slip2D en su formato (decisión 14): se importan como
  texto «x y valor», que los dos escriben.
- La placa delgada con tensión (decisión 3).
- El agua en el análisis probabilístico (spec 012) y las presiones de agua en el sostenimiento (spec 009).

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Casos analíticos de fuerza y de interpolación en verde; Tutorial 17 reproducido.
- Demostración manual de los tipos en túnel y en pozo, en los dos idiomas.

## Recibido de las specs 003, 005 y 006 (reevaluación del 2026-12-08)

- De la 003: el peso específico del agua (`Excavation.water_unit_weight`, 9,81 kN/m³), el modo pozo, la
  longitud del túnel con su casilla (`finite_length`) y el frente de techo como frente cercano.
- De la 004: la propiedad de junta (`JointProperty`) y su editor común de OGR-CoreBlock, que admite páginas del
  programa (`add_page`, con lo suyo en `extra`).
- De la 005: el dato «Joint Water Force» de cada junta (a 0 hasta ahora), el campo del filtro de datos y la
  cuña como bloque de OGR-CoreBlock (`solid.measures`), cuyas caras de junta son los polígonos sobre los que se
  integra.
- De la 006: las superficies y planos (`boundaries`), su comprobación con la sección del momento
  (`truncation.active_cuts`) y la regla de que las caras de recorte no son juntas (RF-12); su decisión 12 pasó
  aquí su RF-7 y RF-19.

## Decisiones de la reevaluación

[PROPUESTO 2026-12-08 en la reevaluación, con su evidencia; la propietaria pidió adaptar la spec y seguir. Para
su revisión.]

1. **El tipo va en la propiedad de junta** (era duda abierta): como en la referencia (captura 045: «Water
   Pressure» en la pestaña de propiedades; Tutorial 17: «Joint Properties → Water Pressure»). Dos juntas con la
   misma resistencia y agua distinta usan dos propiedades. La propiedad guarda los datos de todos los tipos
   (presión, cota, distancia, presión nula en el contorno), como guarda los parámetros de los tres modelos de
   resistencia (spec 004), y solo los del tipo elegido cuentan en la huella.
2. **Los tipos de cada modo** (evidencia): la ayuda da en túnel constante, por cota, por superficie y por malla,
   y advierte que la cota «no se debe usar» en un pozo; su «What's New» añade para el pozo «Distance Above Roof
   End» y «Ground/Truncation Plane». Por cota, por superficie y por malla están en el plano de la sección, que en
   un pozo es horizontal: no dan una profundidad. Quedan solo en túnel; los de pozo, solo en pozo; «Sin agua» y
   constante, en los dos. «Sin agua» es el valor por defecto: la referencia pone constante 0, que da lo mismo, y
   «Sin agua» se lee mejor (las specs 014 y 015 ya lo nombran así).
3. **Placa delgada sin tensión** (era duda abierta sobre Franke): la referencia cita «Franke, R. (1985). Thin
   plate splines with tension. Computer Aided Geometric Design 2, 87–95» (su lista de referencias), pero no da
   la tensión. Sin ella se usa la placa delgada clásica, φ(r) = r²·ln r con un plano (Duchon 1976), el límite de
   tensión nula de Franke (1985), y la local con los 10 puntos más próximos de Franke (1982) («Smooth
   interpolation of scattered data by local thin plate splines», Comp. Math. Appl. 8); con menos de 11 puntos,
   la global (la ayuda: «if there are less than 10 data points then this method defaults to the non-local
   version»). Su caso cerrado: con los cuatro vértices del cuadrado unidad y valores (0, 0, 1, 0), los pesos son
   c·(1, −1, 1, −1) con c = 1/(4 ln 2), el plano −1/4 + x/2 + y/2, y el valor en (0,25, 0,25) es
   c·(0,0625 ln 0,125 + 0,5625 ln 1,125 − 0,625 ln 0,625). Es el contraste publicado que pedía el borrador.
4. **En túnel la presión se toma en la sección extruida** (cambia RF-3 y RF-7 del borrador, que pedía cotas
   globales). La ayuda dice que la cota «solo es estrictamente aplicable a excavaciones horizontales» y que
   con más de unos grados «no se calcula correctamente»: la referencia toma la Y de la sección como cota. Con
   cotas globales la presión dependería de dónde está la cuña a lo largo del eje, que el cálculo no fija (las
   cuñas se ponen en la sección, spec 005), y no casaría con la superficie y la malla, que están en la sección y
   se extruyen a lo largo del eje como ella (spec 006, RF-2; la malla de un cálculo 2D de filtración es de una
   sección). Se toma u en función de la X, Y de cada punto en la sección, igual en los tres tipos, y se avisa
   (RF-7).
5. **Qué superficie es la línea piezométrica** (evidencia): la ayuda nombra el tipo «Ground/Truncation Surface»
   y dice que toma «la superficie del terreno definida por el usuario» como línea piezométrica, con la presión
   por la distancia vertical a ella. Se toma la del terreno y, si no hay, la de truncamiento. La línea es la Y más
   alta de la superficie en cada X (una de truncamiento cerrada da su techo; una del terreno con voladizo, su
   parte de arriba) y sigue en horizontal más allá de sus extremos; una superficie que no encaja en la sección
   del momento no recorta (spec 006, RF-26) ni da agua, y se dice.
6. **Presión nula en el contorno** (era duda abierta): la ayuda solo dice que el contorno drena y no deja que se
   forme presión en él, y su manual de teoría no da la ley. Se adopta la propuesta del borrador: la presión
   hidrostática de cada punto por min(1, d/D), con d la distancia del punto a la excavación —en la sección, al
   contorno, para una cuña de perímetro; al plano del frente, para una de frente— y D la mayor d de los vértices
   de esa cara de junta (el vértice de la cuña en un tetraedro): nula en la excavación, hidrostática en el punto
   más lejano y lineal con la distancia entre ellos. Se aplica a los tipos por cota, por superficie, por
   distancia y por plano (la captura del Tutorial 17 muestra la casilla con «Distance Above Roof End»); no a la
   constante ni a la malla, que ya dan la presión de cada punto. No hay número de la referencia con la casilla
   marcada: se valida con la integral cerrada (requisitos no funcionales).
7. **Umbral del aviso de RF-7: 5°** (era duda abierta): «unos grados», dice la ayuda («within a few
   degrees»). El aviso va en las notas del resultado.
8. **Dónde están las cuñas a lo largo del pozo** (evidencia, era el cálculo pendiente del borrador): el Tutorial
   17 dice que la cuña se pone con el vértice a media longitud del pozo; con la presión γw·(d + p) y la
   profundidad p bajo el frente de techo de cada punto (las de perímetro a L/2 del techo, como en la sección), el
   prototipo del 2026-12-08 reproduce **todos** los números de sus tres capturas con agua (FS, fuerzas
   resistente y motora, presión necesaria y las doce fuerzas de agua, a la última cifra). La de techo [9] tiene su
   cara en el frente de techo (p = −altura sobre él) y la de fondo [10] en el otro frente (p = L + profundidad).
   Sin longitud (casilla de la spec 003 sin marcar) no hay frente de techo: sin agua y dicho (RF-17).
9. **Agua en las cuñas de frente** (era duda abierta): en túnel, las mismas reglas con la X, Y de cada punto (la
   malla, la cota y la superficie se extruyen a lo largo del eje como la sección); en pozo, la profundidad de
   la decisión 8. La referencia aplica la propiedad de cada junta a todas las cuñas.
10. **La malla, una por proyecto** (evidencia): la referencia tiene una («Default Grid» en su fichero de ejemplo)
    en «Analysis → Water Pressure Grid...»; la usan todas las propiedades con el tipo por malla. Parte nueva del
    modelo `water` (formato 7), con el tipo de valor, el método y los puntos en unidades internas (m y kPa o m).
    Por defecto, presión de poro (el primero de la ayuda) y placa delgada local (la que la ayuda recomienda con
    muchos puntos y la secundaria de todos).
11. **Lineal por cota** (evidencia): la ayuda: el punto de la malla más cercano por encima y por debajo,
    interpolación lineal entre ellos y el valor del extremo fuera del rango; varios puntos a la misma cota se
    toman por la media de sus valores.
12. **Chugh** (evidencia): el punto más cercano de cada cuadrante con origen en el punto (cuadrantes semiabiertos
    para que cada punto de la malla caiga en uno), un plano por cada terna de los cuatro y la media de los
    cuatro valores (Chugh 1981, «Pore water pressures in natural slopes», Int. J. Num. Anal. Meth. Geomech. 5,
    449–454; la ayuda); una terna alineada no da plano y se deja fuera. El modificado usa solo las ternas cuyo
    triángulo contiene el punto. Un punto sobre uno de la malla toma su valor.
13. **Cuántos puntos usaron el secundario** (RF-13): el resultado dice «el método no dio valor en N de M puntos
    evaluados sobre las juntas», con los puntos de la subdivisión de OGR-CoreBlock.
14. **Importar y exportar** (era duda abierta): texto «x y valor» con los separadores de la tabla de
    coordenadas (spec 002) y cabecera opcional; exportar escribe una cabecera con las unidades. Los formatos
    propios de OGR FEM2D y OGR Slip2D quedan fuera: los dos exportan texto, que entra así.
15. **El agua que sube el FS** (RF-18, B11): el equilibrio se calcula también en seco (en el mismo lote, sin
    coste apreciable) y una cuña cuyo FS con agua es mayor lo dice. El Tutorial 17 lo explica: con el agua el FS
    de [4] y [7] sube.
16. **Precisión de la subdivisión**: la de OGR-CoreBlock por defecto (cambio relativo 1e-4 entre niveles, error
    del orden de un tercio); los tipos lineales (constante, por cota, por distancia, por plano) se integran
    exactos con la presión en los vértices.
17. **Lo que pasa a otras specs**: los contornos 3D de RF-15 a la 011, que usará la función de presión de esta
    spec en cualquier punto de una junta; las notas en el informe (RF-13) a la 014; el agua en el probabilístico
    a la 012.
18. **La vista** (RF-15): los puntos de la malla, triángulos en el color de acento del tema, que «Zoom All»
    encuadra con la sección; sus valores, con la unidad del tipo, solo con «Water Grid Values» marcado en «View»,
    una preferencia del usuario (como la rejilla).
19. **Huella del modelo**: el agua de las propiedades de las juntas de la terna, con solo los datos de su tipo;
    la malla entera (tipo, método y puntos).
20. **Órdenes**: el tipo en «Joint Properties» (página «Water Pressure» del editor común, que ya admite páginas
    del programa); la malla en «Analysis → Water Pressure Grid...», como en el menú «Analysis» de la referencia.
21. **API** (RF-20): las propiedades de `joints_set` e `input_data_set` llevan su `water` (sin él, «Sin agua»);
    `water_grid_get`, `water_grid_set` (un paso «Water pressure grid»), `water_grid_read` (lee un fichero sin
    tocar el proyecto) y `water_grid_export`.
22. **Rendimiento**: la interpolación se construye una vez por cálculo (se guarda por los valores de la malla) y
    se evalúa por lotes; la placa delgada local de SciPy (`RBFInterpolator` con 10 vecinos), dependencia que ya
    está; Chugh y el inverso de la distancia, por bloques de puntos.

## Cambio del 2026-12-09 (después de cerrarla)

Anomalía del código propio, informada al cerrar la spec 010 (regla 6) y que la propietaria pidió arreglar aquí el
2026-12-09: los avisos de RF-17 que llevan dentro palabras de la interfaz —el tipo de presión y el modo de
`water.mode` («… es para a vertical shaft …»), la superficie de `water.surface_ignored` («… la ground surface …»)—
salen en la ventana con esas palabras en inglés aunque el resto esté en español. El núcleo las marca como términos
(`Term`), pero `Said.as_dict` (spec 001), que es como el resultado «wedges» guarda sus notas, las escribe como texto
corriente, y la ventana, al rehacer el mensaje (`gui.said.said_of`), ya no sabe que había que traducirlas.

- **RF-22** (ubicuo): EL SISTEMA dará los avisos del agua enteros en el idioma de la ventana, también las palabras de
  la interfaz que llevan dentro (el tipo de presión, el modo, la superficie), aunque el aviso venga del resultado
  guardado o de la API.

23. **El arreglo es de la capa de mensajes, no del agua** (decisión de la propietaria del 2026-12-09: sin spec
    aparte, en esta). `Said.as_dict` añade `"terms"`, la lista de los campos que son términos (solo si hay alguno), y
    `said_of` los vuelve a hacer términos; así se traducen en la ventana todos los mensajes que cruzan la API con un
    término dentro (los del agua y cualquier otro), sin tocar sus plantillas. La API gana esa clave; ningún mensaje
    cambia de texto en inglés. Un resultado guardado antes no la lleva: sus avisos siguen con la palabra en inglés
    hasta que se recalcula (el de un fichero anterior al formato 10 ya está desfasado al abrirlo). Alternativa
    descartada: un mensaje por cada tipo y modo, como hizo la spec 010 con su filtro (siete tipos por dos modos,
    más las superficies): multiplica las plantillas y deja el fallo en los demás mensajes con términos.

## Cambio del 2026-12-21 (Revisión 01, R01-20)

La revisión comparó, contra una filtración hacia el túnel del tutorial de inicio rápido resuelta aparte (diferencias
finitas, comprobada contra la fórmula del caudal de un túnel circular), interpolar la carga o la presión recortada en
los puntos: interpolar lo dado, como hace este programa, es igual o mejor en 77 de 84 casos y se queda. Y halló un
problema mayor: si la excavación drena, la malla no sabe que la presión es nula en ella, y con ocho piezómetros todos
los métodos dan de tres a cuatro veces la fuerza del agua (del lado seguro). La casilla «Presión nula en el contorno»
(RF-5) no se ofrece con la malla (decisión 6), así que el doble descuento que se temía no puede darse.

- **RF-23** (opcional): DONDE el usuario marque «The excavation drains»/«La excavación drena» en la malla, EL SISTEMA
  añadirá a la interpolación de las cuñas de perímetro el contorno de la sección con presión nula, en puntos
  equiespaciados a lo largo de él como mucho cada metro (decisión 24).
- **RF-24** (estado): MIENTRAS esa opción esté marcada, EL SISTEMA interpolará la malla por Chugh modificado y
  rechazará otro método diciendo por qué (decisión 25).
- **RF-25** (ubicuo): EL SISTEMA no aplicará el reparto d/D de RF-5 a la malla en las cuñas de perímetro; con la
  opción marcada, las cuñas de frente tomarán la malla sin el contorno con presión nula en su cara, como RF-5
  (decisión 26).
- **RF-26** (ubicuo): EL SISTEMA dirá en el diálogo de la malla qué interpola y cuándo descarta la presión negativa,
  y que, con la opción, sin puntos cerca de la excavación las cuñas pequeñas pueden llevar menos agua (decisión 29).
- **RF-27** (opcional): DONDE el usuario marque «View → Water Grid Pressure»/«Ver → Presión de la malla de agua»,
  EL SISTEMA pintará sobre la sección la presión que da la malla, como la toman las cuñas de perímetro, con su
  leyenda; y la API la dará en cualquier punto de la sección (`water_at`) (decisión 29).

24. **La opción es de la malla** (RF-23; R01-20). `PressureGrid.drained`, desmarcada por defecto, en el diálogo de la
    malla y en `water_grid_set(drained=…)`. El contorno lo pone la interpolación (`interpolator(grid, outline)`), no el
    modelo: puntos equiespaciados a lo largo de la sección desde su primer vértice, los menos que quedan a 1 m como
    mucho (`boundary_points`), con el valor de presión nula de cada tipo (altura total igual a la cota del punto,
    presión de poro y altura de presión nulas: `zero_values`); uno en el mismo sitio que un punto de la malla se deja
    fuera (manda lo medido). Equiespaciados y no por los vértices: con los vértices, un círculo de 72 lados ponía el
    doble de puntos que uno de 36 y la junta peor de la solución cerrada pasaba de −18 a −45 %; así, 2 a 9 % de error
    medio con 36, 72 y 180 lados. La interpolación con el contorno se guarda como la otra (decisión 22). **Fichero 16**:
    la malla lleva `drained`; uno de la 15 o anterior se abre sin drenar (`_add_the_drained_grid`). La huella de la
    parte lleva `drained` solo marcado: sin la casilla ningún resultado guardado sale desfasado. Descartado: la casilla
    «Presión nula en el contorno» de cada propiedad (hay una interpolación por proyecto, no por propiedad; y una
    propiedad guardada con la casilla marcada de otro tipo cambiaría de resultado al abrirse).
25. **Solo Chugh modificado** (RF-24). Contra la solución cerrada de la decisión 28, Chugh con el contorno da 26 a 35 %
    de error medio y deja una junta con −98 % (casi sin agua, del lado inseguro), por los planos que extrapolan desde
    el contorno a cero (la ayuda de la referencia dice que Chugh modificado descarta los planos que extrapolan para
    evitar valores excesivos); Chugh modificado, 2 a 9 % y como peor −15 %. Las placas delgadas, Delaunay, el inverso
    de la distancia y el lineal por cota, peor aún con el contorno (en la filtración de la revisión, de −63 a −150 % en
    alguna junta). `grid_of` rechaza otro método con la casilla (`water.drained_method`, por la ruta del método: la API
    y el fichero); el diálogo, al marcarla, toma Chugh modificado y pone los demás en gris con su motivo (B6).
    Descartado: Chugh también (lo pedía el borrador, que solo tenía la filtración del tutorial, donde los dos dan 5 a
    14 %) y avisar sin impedirlo.
    **Cambio del 2026-12-25** (R02-20): la ayuda de `water_grid_set` seguía ofreciendo `chugh`; ya solo nombra el que
    se admite.
26. **Las cuñas de frente y el d/D** (RF-25). La malla está en el plano de la sección y nada dice a lo largo del eje; el
    contorno rodea a la cuña de frente (está dentro de él, en x, y) y con él su presión saldría casi nula. Con la
    casilla, las cuñas de frente toman la malla sin el contorno por min(1, d/D) desde el plano de su cara, como «Presión
    nula en el contorno» (decisión 6): `PressureField.end`, que `of_wedge` elige en el cálculo y en las caras de las
    vistas. Las de perímetro no llevan d/D nunca (la malla ya da la presión de cada punto, decisión 6). Descartado: el
    contorno también para ellas (casi sin agua) y dejarlas como sin la casilla (la opción no haría nada en ellas).
27. **La subdivisión de la malla drenada se detiene con un cambio del 1 %** (amplía la decisión 16). Chugh salta donde
    cambia el punto más cercano de un cuadrante; con el contorno cada metro los saltos son muchos y pegados a las
    juntas: el cambio entre niveles solo se reduce a la mitad en cada uno y 1e-4 no llega antes del último (en un
    círculo de 72 lados con Chugh modificado, 19 s por cálculo frente a 0,7 s sin el contorno). Con 1e-2, 1,3 s y la
    fuerza total cambia un 0,1 %; el error de la interpolación misma es del 5 al 15 %. `PressureField.tolerance` (1e-4, `SUBDIVISION`, o
    1e-2, `DRAINED_SUBDIVISION`) y `wedge_water` integra por grupos de tolerancia. Descartado: 1e-4 (quince veces el
    tiempo) y buscar los puntos de los cuadrantes con un árbol k-d (probado: los mismos puntos, pero más lento con
    menos de 300).
28. **Validación** (regla 1). (a) Solución cerrada: la filtración alrededor de un túnel circular drenado (presión nula
    en su contorno) bajo un plano de presión constante γw·H, por el método de las imágenes (Harr 1962):
    u = γw·H·(1 − ln(ρ₁/ρ₂)/ln k), ρ₁ y ρ₂ las distancias a los polos (0, d − a) y (0, d + a), a = √(d² − r²), k su
    cociente en el contorno; el test comprueba sus condiciones (nula en el contorno, γw·H en el plano, laplaciano nulo).
    Con r = 5 m, d = 15 m, H = 10 m, el círculo de 36 lados, las juntas del proyecto por defecto y 8 piezómetros a
    1,6 r: con la casilla 9,1 % de error medio de la fuerza de las 18 juntas (−4,2 a +22,1 %); sin ella, +1007 %.
    (b) La filtración de la revisión (fuera del repositorio) por el camino del programa: 5,2 a 14,0 % en las cuatro
    combinaciones de agua (5 y 25 m sobre la clave) y puntos (8 piezómetros, malla de 10 m), de 89 a 412 % sin ella.
    La opción no es siempre del lado seguro (−15 % en una junta de la cerrada, −34 % en la de la revisión): entre la
    excavación y los puntos más cercanos la presión se toma lineal y crece más deprisa que eso. Por eso va desmarcada
    y el diálogo lo dice (RF-26).
29. **El diálogo y la vista** (RF-26, RF-27). El diálogo dice, siempre visible, «Los valores se interpolan tal como se
    dan y se pasan a presión en cada punto de una junta (γw·(h − y) con la altura total, γw·hp con la de presión);
    solo entonces se descarta una presión negativa» (con la presión de poro no se interpola la carga: decirlo así sería
    falso), y debajo el riesgo de la decisión 28, en el color de un aviso con la casilla marcada y atenuado sin ella
    (siempre presente: marcarla no mueve nada, decisión 53 de la 001). «View → Water Grid Pressure» es una preferencia del
    usuario, como «Water Grid Values» (RF-15), en gris con su motivo en un pozo o sin puntos (B6); colorea, bajo la
    sección y los puntos y al 55 %, la presión como la toma una cuña de perímetro (con el contorno si drena, en
    presión, sin lo negativo; nada dentro de la excavación) en el rectángulo de los puntos y la sección, con 160 celdas
    en el lado largo, en ocho bandas sobre todo su rango en la unidad del proyecto y la leyenda de OGR-GUI arriba a la
    derecha; se vuelve a calcular solo si cambian la malla, la sección, las unidades o el idioma. Lo da `water_at`
    (API, lectura: la presión en kPa en puntos de la sección, None dentro de la excavación, cuántos necesitaron el
    secundario; rechaza un pozo y una malla sin puntos), con `grid_pressure_at` del núcleo. La guía del servidor MCP lo
    dice a los agentes. Descartado: curvas de nivel (la leyenda por bandas ya da el valor) y un dato del proyecto (es
    cómo mira el usuario).
30. **El informe** dice, tras la tabla de la malla, el método de interpolación y si la excavación drena (los dos
    cambian el resultado y no se decían). Los nombres de los métodos pasan al modelo (`METHOD_TEXTS`): el informe no
    importa la ventana.

## Cambio del 2026-12-23 (Revisión 01, R01-21)

- **RF-28** (ubicuo): EL SISTEMA dirá en el dato emergente de «Presión nula en el contorno» que la presión crece con la
  distancia a la excavación hasta la hidrostática, que es una hipótesis prudente por lo general, y que en una cuña que
  entra en la roca más que el ancho de la excavación puede dar menos agua que la filtración (decisión 31).

31. **Cuándo es prudente el reparto de la decisión 6** (RF-28). Comparado con una solución cerrada: la filtración
    permanente hacia un túnel circular drenado de radio R bajo un freático horizontal mantenido, en roca homogénea
    (transformación conforme a una corona y serie de Fourier, como en Harr 1962; el test comprueba sus condiciones). Con
    60 ternas de juntas al azar y el freático de 1,2 a 20 R sobre el eje, la fuerza de cada junta, programa / filtración:
    en cuñas de altura menor que R, siempre más de 1,2; entre R y 2R, 0,92 como mínimo y más de 1 desde 2 R de agua; en
    las más altas, hasta 0,45 con poca agua encima. El motivo: la presión real sube deprisa junto al hueco (como un
    logaritmo) y el reparto, en línea recta hasta el punto más lejano. En los frentes, contra diferencias finitas con
    simetría de revolución, lo mismo: 1,1 a 2 R de altura y 0,75 a 4 R. Más agua no es siempre menos FS: el resultado
    ya dice en qué cuñas lo sube (decisión 15). **El cálculo no cambia**: corregir las cuñas altas pide otra ley, que
    necesitaría la profundidad del freático y la forma del hueco. Descartado: decir solo «prudente», que sería falso.

32. **La distancia al contorno, más rápida sin cambiar ningún número** (decisión 6; anomalía hallada en la R01-21, regla 6;
    pedida por la propietaria el 2026-12-23 con la condición de que no influya en los resultados). Con la casilla, casi
    todo el tiempo del cálculo se iba en medir la distancia de cada punto de la subdivisión (un millón en la sección por
    defecto) a todos los lados de la sección. Ahora, por bloques de 1024 puntos, se dejan fuera los lados que están más
    lejos del centro del bloque que el más cercano más dos veces su radio: ninguno puede ser el más cercano de ningún
    punto. A los demás se les mide con las mismas operaciones, así que la distancia es la misma hasta el último bit: ni
    los resultados, ni las huellas, ni el fichero cambian. Descartado: detener la subdivisión antes (0,1 o 1 %), que es
    más rápido pero mueve las fuerzas hasta un 0,03 o un 0,6 %.

## Dudas abiertas

(ninguna)
