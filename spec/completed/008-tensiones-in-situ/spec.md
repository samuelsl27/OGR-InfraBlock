# Spec 008 — Tensiones in situ

> Estado: aprobada (2026-12-09) tras la reevaluación. La propietaria pidió reevaluarla contra el código, la
> bibliografía y la documentación, y seguir con plan, tareas e implementación hasta completarla. Las cuatro
> dudas abiertas y la tolerancia del Tutorial 05 se cierran con la evidencia de la referencia en «Decisiones de
> la reevaluación» (1 a 27), para su revisión.
>
> **Hecha (2026-12-09).** Validada con 632 tests en verde (`tasks.md`, «Validación»); la propietaria dio por buenas
> las decisiones de la reevaluación (1 a 27) y las capturas, y la cerró.
>
> **Cambio del 2026-12-21** (R01-22 de la Revisión 01, a petición de la propietaria): con «Dar solo el FS con
> tensiones», la presión necesaria es la mayor de la de sin tensiones y la que lleva el FS con tensiones al de diseño, y
> las notas dicen en qué cuñas manda la segunda; los resultados guardados antes con la casilla salen desfasados y la API
> dice qué hace la casilla (decisión 28; tareas T11 a T15).
>
> **Cambio del 2026-12-23** (R01-23 de la Revisión 01, a petición de la propietaria): un triángulo que se abre por tracción
> no resiste nada: ni al corte, tampoco con la cohesión, ni a tracción, como ya pedía el RF-14; los resultados guardados
> con tensiones salen desfasados (decisiones 29 y 30; tareas T16 a T20). El programa de referencia sigue otro criterio.
>
> **Cambio (2) del 2026-12-23** (R01-38 de la Revisión 01, aprobado por la propietaria ese día): con tensiones, cada cuña dice
> qué parte de sus juntas se abre por tracción, y avisa si pasa del 25 % y manda su FS con tensiones (RF-25, RF-26, decisión 31;
> tareas T21 a T23). Ningún FS cambia.

## Dependencias

> **Se comprueban antes de empezar cualquier fase de esta spec** (clarificación,
> plan, tareas, implementación), como dice la regla 10 de `AGENTS.md`. Si una
> dependencia **dura** no está hecha, no se empieza: se avisa a la propietaria
> con la lista de lo que falta. Una **blanda** no bloquea: la spec se hace sin
> ella y la conecta cuando llega (el plan dice cómo). Antes del plan, además, la
> spec se **reevalúa** contra el estado actual del código y de las specs de las
> que depende (`/sdd-clarify`): el software avanza y lo escrito hoy puede haber
> quedado atrás.

Fase 5 del roadmap de Block (`../../00_ROADMAP.md` desde la carpeta del
repositorio; no se versiona).

| Dependencia | Dónde | Tipo | Hecha cuando |
|---|---|---|---|
| C-005 Resistencia de juntas | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.1.0` o posterior |
| C-006 Equilibrio de bloque rígido | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.1.0` o posterior |
| I-005 Cuñas de perímetro y de frente | este repositorio | **dura** | `005-cunas-de-perimetro-y-de-frente` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-006 Superficies del terreno y truncamiento | este repositorio | **dura** (añadida en la reevaluación: la superficie del terreno como cota del campo gravitacional es su RF-7, que pasó aquí, y sus caras de recorte no llevan tensiones) | `006-superficies-del-terreno-y-truncamiento` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-007 Agua | este repositorio | **dura** (añadida en la reevaluación: la fuerza de agua entra en la fuerza activa con la de las tensiones, y su marca «el agua sube el FS» se compara con el FS que se da) | `007-agua` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-009 Sostenimiento | este repositorio | blanda (RF-10) | la 009 trae las presiones del sostenimiento y su casilla de condición de contorno |
| I-011 Vistas | este repositorio | blanda (RF-19, RF-20) | la 011 pinta los contornos de tensión sobre las caras con la operación de esta spec (`wedge_stress_get`) |
| I-014 Informe | este repositorio | blanda (RF-18) | el informe repite la marca del FS con tensiones y las notas que esta spec deja en el resultado |

Comprobada el 2026-12-09: C-005 y C-006 «Hecho» (2026-12-07) en el roadmap de OGR-CoreBlock con la versión
0.1.0, y la etiqueta fijada en `pyproject.toml` es `v0.1.2`. I-005, I-006 e I-007 están en `spec/completed/` y el
roadmap las marca «Hecho» (2026-12-08). El mapa del roadmap de Block (fila I-008: C-005, C-006; I-005) coincide
con esta tabla salvo I-006 e I-007, que eran implícitas (RF-6 usa la superficie del terreno; la fuerza de agua
entra en la fuerza activa) y aquí se escriben.

La necesitan (dependencia dura): ninguna todavía (blanda: 011, 012, 013, 014, 015).

Última reevaluación: 2026-12-09 (`/sdd-clarify`), contra las specs 001 a 007 terminadas y su código (las cuñas de
`core/wedges/` —`compute_wedges`, `_equilibrium` en un lote de `block_equilibrium`, `solid.measures` con los
polígonos de las caras de junta, la fuerza de agua en `active` y el lote en seco—, `excavation.frame.axes`, el
peso específico de la roca de la 003, la línea piezométrica de la 007 sobre la superficie del terreno, el formato
7, el registro de análisis de `core/project/compute.py`, las preferencias de `gui/app.py`, el panel y la ventana
de cuñas), OGR-CoreBlock `v0.1.2` (`mechanics.sliding_direction`, `block_equilibrium`, `strength.shear_strength`
y `shear_force`), las specs 009, 011, 012, 013, 014 y 015 en borrador, la ayuda del programa de referencia
(«Field Stress Overview», «Constant Field Stress», «Gravity Field Stress» con sus ecuaciones, «Advanced Stress
Settings», «Viewing Stress Contours», «Probabilistic Field Stress»), su manual de teoría (§8 y su ejemplo del §9),
su Tutorial 05 con sus imágenes y su fichero de ejemplo, y el análisis de su interfaz (capturas 080 a 083), todo
en `../Referencias/`.

## Contexto y objetivo

Por defecto una cuña solo soporta su peso y las fuerzas aplicadas; las tensiones que rodean la
excavación no se tienen en cuenta, lo que suele quedar del lado de la seguridad. Pero en excavaciones
profundas las tensiones redistribuidas **sujetan** muchas cuñas (Hoek y Brown 1980; Hoek, Kaiser y
Bawden 1995). El programa de referencia lo incluye: un campo inicial constante o gravitacional, un cálculo de la
sección por **elementos de contorno 2D en deformación plana completa** (el campo puede no estar alineado con el
eje; Brady y Bray 1978), el muestreo del tensor en triángulos de cada cara de junta, la fuerza normal resultante
añadida a la fuerza activa y la resistencia al corte de cada triángulo; el FS final es el mayor del calculado con
y sin tensiones, porque si la cuña se mueve pierde el contacto y vuelve a su peso (su manual de teoría, §8; su
ayuda; su Tutorial 05; análisis de su interfaz, capturas 080–083). Avisa antes de que el efecto solo puede
aumentar el FS y no debe usarse a largo plazo. Esta spec define el campo, el cálculo de tensiones de la sección
(propio de este programa: OGR-CoreBlock no lo tiene), su paso a las juntas, el FS con tensiones y cómo se dice. La
cinemática, la resistencia de junta y las fórmulas del FS son de OGR-CoreBlock (specs 005 y 006): aquí se les da
la fuerza normal de cada junta que sale de las tensiones en lugar de la del equilibrio (decisión 6).

## Usuarios / actores

- Geotécnico de excavaciones profundas en roca dura (minería, cavernas).
- Revisor que debe saber si un FS incluye el efecto favorable de las tensiones.
- Las specs de vistas (011), probabilístico (012), orientación (013), informe (014) y automatización (015), que
  toman de esta el campo, el cálculo y sus datos.

## Historias de usuario

- H1: Como geotécnico quiero dar las tres tensiones principales con su orientación, o un campo que
  crece con la profundidad, y ver cómo cambia el FS de cada cuña.
- H2: Como geotécnico quiero conocer las tensiones sobre las caras de las juntas (los contornos en 3D, con la 011).
- H3: Como revisor quiero ver al lado el FS sin tensiones y que el resultado diga que el FS las incluye.
- H4: Como geotécnico quiero que la presión del sostenimiento entre como condición de contorno del
  cálculo de tensiones (con la 009).

## Requisitos funcionales (EARS)

**Aviso y activación**

- **RF-1** (evento): CUANDO el usuario elija «Analysis → Field Stress...»/«Análisis → Tensiones in situ...», EL
  SISTEMA dirá antes que las tensiones sujetan la cuña, que solo pueden aumentar el FS y que no se recomiendan
  para el FS a largo plazo, con «Do not show this warning again»/«No volver a mostrar este aviso», salvo que el
  usuario lo haya marcado (una preferencia suya, decisión 1).
- **RF-2** (ubicuo): EL SISTEMA no usará tensiones salvo que el usuario marque «Use stresses in
  analysis»/«Usar tensiones en el análisis»; sin ella el cálculo es el de las specs 005 a 007.

**Campo inicial**

- **RF-3** (ubicuo): EL SISTEMA dará dos tipos de campo: «Constant»/«Constante» y
  «Gravitational»/«Gravitacional».
- **RF-4** (ubicuo): EL SISTEMA definirá el campo constante por las magnitudes de σ1, σ2 y σ3
  (compresión positiva, en la unidad de tensión del proyecto) y la orientación (trend, plunge) de σ1 y σ3, con σ2
  perpendicular a las dos; por defecto σ1 = σ2 = σ3 = 1 MPa, σ1 000/90 y σ3 090/00 (decisión 2).
- **RF-5** (no deseado): SI σ1 < σ2, σ2 < σ3, las orientaciones de σ1 y σ3 no son perpendiculares dentro de 0,5°
  (salvo un campo hidrostático, σ1 = σ3), una razón del campo gravitacional es negativa o la mayor es menor que la
  menor, ENTONCES EL SISTEMA no aceptará el campo y dirá cuál falla.
- **RF-6** (ubicuo): EL SISTEMA definirá el campo gravitacional por la cota del terreno (la Y de la sección), el
  trend de la tensión horizontal mayor y las razones K_H = σH/σv y K_h = σh/σv de las horizontales mayor y menor;
  la tensión vertical es σv = γ·max(0, z_t − y), con γ el peso específico de la roca (spec 003), y la Y del punto
  en la sección y z_t la cota del terreno o, si hay una superficie del terreno que encaja en la sección (spec 006),
  su Y más alta en la X del punto, prolongada en horizontal más allá de sus extremos (decisiones 11 y 12). Con
  superficie, la cota se ve deshabilitada con su motivo (B6).
- **RF-7** (estado): MIENTRAS el campo sea gravitacional y el plunge del eje supere 5°, EL SISTEMA dirá en el
  resultado que la profundidad se toma en la sección como en un túnel horizontal y que la variación a lo largo del
  eje no se representa (decisión 13).
- **RF-22** (no deseado): SI el modo es pozo y el campo es gravitacional, ENTONCES EL SISTEMA no usará tensiones y
  lo dirá en el resultado; en el diálogo, el tipo gravitacional se ve deshabilitado en pozo con su motivo (B6;
  decisión 14).

**Cálculo de la sección (elementos de contorno)**

- **RF-8** (ubicuo): EL SISTEMA calculará las tensiones alrededor de la sección con un método de
  elementos de contorno 2D en deformación plana completa —el método de las tensiones ficticias con elementos
  constantes para el problema plano (Crouch y Starfield 1983, cap. 4) y el antiplano para el cortante a lo largo
  del eje (Brady y Bray 1978)—, para un medio elástico, homogéneo, isótropo e infinito, una excavación
  infinitamente larga y el contorno libre de tracciones, de modo que dé el tensor 3D completo en cualquier punto de
  la roca, con σzz = σzz⁰ + ν·(Δσxx + Δσyy) (decisión 3).
- **RF-9** (ubicuo): EL SISTEMA usará el coeficiente de Poisson del macizo (0,25 por defecto) y el número de
  elementos del contorno (200 por defecto, repartidos por longitud con al menos uno por segmento), editables en el
  apartado «Advanced»/«Avanzado» del diálogo. No pide el módulo de Young ni el tipo de elemento (decisiones 3 y 4).
- **RF-10** (pasa a la spec 009, decisión 15): las presiones de sostenimiento como tracciones en el contorno del
  cálculo, con su casilla.
- **RF-11** (evento): CUANDO cambien la sección, el eje, el campo, el coeficiente de Poisson o el número de
  elementos, EL SISTEMA rehará el cálculo de tensiones; cuando cambie cualquier otra cosa (las juntas, el agua,
  el peso), reusará el cálculo de la sección y solo volverá a muestrear las caras.

**Tensiones sobre las juntas y FS**

- **RF-12** (ubicuo): EL SISTEMA dividirá la cara de cada junta de cada cuña de perímetro en unos N triángulos de
  área parecida (N, el número de puntos de muestreo, 200 por defecto, en el apartado «Advanced»; decisión 5),
  calculará el tensor en el centroide de cada uno y su tensión normal sobre la junta, σn = n̂·σ·n̂.
- **RF-13** (ubicuo): EL SISTEMA sumará la fuerza normal de los triángulos de las tres caras, Σ σn·a·n̂ con n̂ la
  normal hacia la cuña, como una fuerza activa más de la cuña; con la fuerza activa así formada hallará el modo de
  movimiento (OGR-CoreBlock 006, `sliding_direction`) y la resistencia al corte de cada junta sumando la de sus
  triángulos con su tensión normal (OGR-CoreBlock 005, con la resistencia de cálculo de la norma), en las tres
  juntas; el FS con tensiones es el mayor del FS sin sostenimiento, Σ (Sᵢ·cos θᵢ + Tᵢ) / (A·ŝ), y del de caída,
  Σ Tᵢ / |A| (manual de teoría de la referencia, §8 y §6; decisión 6).
- **RF-14** (ubicuo): EL SISTEMA tomará σn = 0 (ni fuerza ni resistencia: ni al corte, tampoco la cohesión, ni a tracción:
  decisiones 29 y 30) en los triángulos en tracción que superen la resistencia a tracción de cálculo de la junta; uno en
  tracción sin superarla conserva su fuerza y su resistencia a tracción, con resistencia al corte nula (decisión 7).
- **RF-15** (ubicuo): EL SISTEMA calculará el FS con tensiones y el FS sin tensiones de cada cuña de
  perímetro y dará como FS el mayor de los dos, diciendo cuál manda; cuando manda el FS con tensiones, el modo,
  la dirección y las fuerzas de la cuña son las de ese cálculo (decisión 8).
- **RF-16** (opcional): DONDE el usuario marque «Report only the stressed factor of safety»/«Dar solo el FS con
  tensiones», EL SISTEMA dará el FS con tensiones aunque sea menor.
- **RF-17** (ubicuo): EL SISTEMA no aplicará tensiones a las cuñas de frente ni a las caras de
  truncamiento (spec 006), y lo dirá en sus datos y en las notas del resultado.
- **RF-18** (ubicuo): EL SISTEMA marcará en el panel de cuñas, en «Wedge Information», en la API y en la barra de
  estado que el FS incluye tensiones in situ, con el FS sin tensiones al lado (B11). El informe lo repetirá con la
  spec 014.
- **RF-23** (ubicuo): EL SISTEMA calculará la presión de sostenimiento necesaria sin tensiones y lo dirá en las
  notas del resultado (decisión 9). MIENTRAS se dé solo el FS con tensiones (RF-16), dará la mayor de esa y la que
  lleva el FS con tensiones al de diseño con sus mismas fuerzas, y dirá en las notas en qué cuñas manda la segunda; un
  FS que se da menor que el de diseño nunca enseñará una presión necesaria nula (cambio del 2026-12-21, decisión 28).

**Presentación y API**

- **RF-19**, **RF-20** (pasan a la spec 011, decisión 16): los contornos de tensión normal, tangencial, σ1, σ3,
  σx, σy y τxy sobre las caras de junta en 3D, con su leyenda, intervalos, malla de triángulos y el valor al pasar
  el ratón. Esta spec los da por la API (RF-24).
- **RF-21** (ubicuo): EL SISTEMA guardará con el proyecto todos los datos de esta spec (formato 8; un fichero de la
  versión 7 se abre sin tensiones) y ninguno de los resultados del cálculo de la sección, que se rehace al abrir.
- **RF-24** (ubicuo): EL SISTEMA dará en la API leer y poner el campo y sus ajustes (`stress_get`, `stress_set`, un
  paso «Field stress» que se deshace), el tensor en puntos de la sección (`stress_at`) y los triángulos de cada
  cara de junta de una cuña de perímetro con su tensión normal y tangencial, σ1, σ3, σx, σy y τxy
  (`wedge_stress_get`), en unidades internas y con los mensajes en inglés.

**El área que se abre** (cambio (2) del 2026-12-23, decisión 31)

- **RF-25** (estado): MIENTRAS se usen tensiones, EL SISTEMA dará en cada cuña de perímetro válida el área de sus tres juntas
  que se abre por tracción (la que no resiste, RF-14), en % del área total de las tres: en la API, y sin decimales en «Wedge
  Information» y en el informe («< 1 %» si se abre algo y se redondea a 0). Ni en las cuñas de frente, ni sin tensiones, ni en
  un resultado guardado sin el dato.
- **RF-26** (estado): MIENTRAS mande el FS con tensiones y el % que se enseña pase de 25, EL SISTEMA avisará de que el FS de esa
  cuña puede ser demasiado alto: siempre a la vista en el panel (B11), en «Wedge Information», en el informe, en la API y, con
  los números de las cuñas, en las notas del resultado. DONDE el FS sin tensiones sea menor que el dado, dirá su valor y que
  conviene diseñar con él; donde no lo sea (solo con RF-16), avisará sin recomendarlo.

## Requisitos no funcionales

**Validación numérica**

- **Cálculo de la sección** contra la solución de Kirsch (1898) para un agujero circular en campo biaxial con
  cortante en el plano (en Jaeger, Cook y Zimmerman 2007, §8.4): con 200 elementos constantes, error de σθ, σr y
  τrθ < 2 % de la mayor tensión a partir de 1,01 radios del centro y < 5 % en el contorno (en el centro de cada
  elemento); con un campo con cortante longitudinal (σxz, σyz), contra la solución antiplana del agujero circular
  (u = (τ/G)(r + a²/r) cos θ, solución cerrada), mismas tolerancias; σzz de deformación plana con ν. Con 100, 200 y
  400 elementos el error baja.
- **Paso a las juntas** contra el ejemplo del §9 del manual de teoría del programa de referencia: cuadrado de
  5 × 5 m, eje al Norte, juntas 45/180, 45/060 y 45/300, φ 25°, tensor constante impuesto (200, 100, 200 en x Este,
  y arriba, z Sur): tensión normal 150 en las tres caras, fuerza normal resultante vertical y hacia abajo de
  1623,75 y FS 0,46 de la cuña de techo (a media unidad de la última cifra publicada).
- **Tutorial 05 del programa de referencia** (su fichero: eje 120/00, juntas 70/036, 85/144 y 47/264, φ 30°, γ
  0,027 MN/m³; σ1 1 MPa 000/90, σ2 0,85 MPa, σ3 0,75 MPa 090/00; 100 elementos y 100 puntos de muestreo): FS de las
  cuñas inferior derecha 0,210 → 0,729, inferior izquierda 0,964 → 0,964 (con solo el FS con tensiones, 0,746),
  techo 0 → 1,165, solera estable → estable (1,337 con solo el FS con tensiones); tolerancia 0,005 con la
  discretización de su fichero y 0,005 también con 400 elementos y 400 puntos (decisión 10).

**Otros**

- Rendimiento: el cálculo de la sección con 200 elementos y el de las cuñas del Tutorial 05 con tensiones tardan
  menos de 1 s; cambiar una junta con el cálculo de la sección ya hecho, menos de 400 ms.
- API: campo, ajustes, tensor en un punto y tensiones en las caras (RF-24; la spec 015 los expone por MCP).
- Idiomas EN/ES.

## UX

Guía de interfaz (`spec/constitution/guia-de-interfaz.md`): B11 (avisar de lo que no está del lado de
la seguridad: RF-1, RF-18, RF-23), B2 (recálculo, con progreso si pasa de 1 s), B6 (campo gravitacional
deshabilitado con campo constante y en pozo, la cota con superficie del terreno, el OK cuando el campo no vale,
todo con su motivo), B12 (tensiones en las unidades del proyecto, «compresión +» escrito en la etiqueta). Lo que no
se hace: presentar un FS sin decir que incluye el efecto favorable de las tensiones.

- [x] La acción está en un menú y en el buscador de órdenes.
- [x] Lo deshabilitado dice por qué.
- [x] Cada número lleva su unidad o criterio (con o sin tensiones).
- [x] Cambiar un dato recalcula y redibuja (o muestra progreso y Cancelar).
- [x] El aviso se ve hasta que se desactiva; la marca del FS no se puede quitar.
- [x] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro.

## Casos límite

- Campo hidrostático (σ1 = σ2 = σ3): σ2 y las orientaciones no importan y no se comprueban.
- Campo nulo con la casilla marcada: las juntas no tienen fuerza normal; manda el FS sin tensiones.
- Cuña con todas sus caras en tracción: el FS con tensiones es menor y manda el sin tensiones.
- Esquinas de la sección: la tensión elástica en una esquina es singular; el muestreo nunca cae en la esquina y la
  fuerza de cada cara converge al refinar (decisión 21).
- Túnel de longitud finita (spec 003) con longitud/anchura menor que 3: se avisa de que los efectos de frente,
  que no se calculan, cambian las tensiones (manual de teoría, §8).
- Recubrimiento menor que el tamaño de la sección con el campo gravitacional: el medio infinito no representa la
  superficie del terreno; se avisa. Un punto por encima del terreno tiene σv = 0.
- Sección con más segmentos que elementos: un elemento por segmento, y se dice cuántos hay.
- Campo gravitacional en pozo: sin tensiones y dicho (RF-22).
- Cuñas de frente y caras de recorte: sin tensiones (RF-17).
- Fichero de la versión 7: sin tensiones (RF-21).

## Fuera de alcance

- Repartir a los triángulos vecinos la tracción que suelta uno al abrirse (decisión 31).
- Plasticidad, rotura por tensiones o deformaciones (OGR FEM2D); desplazamientos.
- Tensiones en los frentes (cálculo 3D).
- Contornos de tensión en 3D y en el plano de la sección (pasan a la 011, decisión 16).
- Las presiones de sostenimiento como condición de contorno (pasan a la 009, decisión 15).
- La variabilidad de σ1–σ3 y ν en el probabilístico (pasa a la 012, decisión 17).
- Coeficientes parciales sobre las tensiones (decisión 22).

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Kirsch y antiplano dentro de tolerancia con estudio de convergencia; ejemplo del manual y Tutorial 05
  reproducidos.
- Demostración manual del aviso, del diálogo y de las marcas del FS en los dos idiomas.

## Recibido de las specs 003, 005, 006 y 007 (reevaluación del 2026-12-09)

- De la 003: el peso específico de la roca (`Excavation.rock_unit_weight`), el modo pozo, la longitud finita
  (`finite_length`), los ejes locales (`excavation.frame.axes`: X, Y en la sección, Z a lo largo del eje, en los
  ejes globales Este, Norte, arriba) y la norma de diseño (`design_wedge_joints`, el peso y el sismo de cálculo).
- De la 005: el equilibrio de las cuñas en un lote (`compute_wedges`), la cuña como bloque de OGR-CoreBlock con
  sus polígonos de junta (`solid.measures`) y sus datos (`Wedge`, `JointFace`), el panel y «Wedge Information».
- De la 006: la superficie del terreno, su comprobación con la sección del momento y la regla de que las caras de
  recorte no son juntas (RF-12); su decisión 12 pasó aquí su RF-7.
- De la 007: la fuerza de agua en la fuerza activa, el lote en seco con la marca «el agua sube el FS» y la línea
  más alta de una superficie en cada X (`pressure.piezometric_line`).

## Decisiones de la reevaluación

[PROPUESTO 2026-12-09 en la reevaluación, con su evidencia; la propietaria pidió adaptar la spec y seguir. Para
su revisión.]

1. **El aviso, hasta que el usuario lo quite** (cambia RF-1, que decía «la primera vez en un proyecto»): la
   referencia lo muestra cada vez que se abre el diálogo, con «In the future, Do not show this warning» (Tutorial
   05, su imagen del aviso; captura 080). Es una preferencia del usuario, no del proyecto, como la rejilla.
2. **Valores por defecto** (evidencia): la captura 082 da σ1 = σ2 = σ3 = 1 MPa, σ1 000/90 y σ3 090/00; la 083,
   ν 0,25, 200 elementos y 200 puntos de muestreo. Se guardan en kPa (1000).
3. **La formulación** (era duda abierta): el método de las tensiones ficticias de Crouch y Starfield (1983, cap. 4)
   con elementos constantes, cuyas integrales sobre un segmento se escriben cerradas con los potenciales complejos
   de la fuerza puntual de Kelvin (Muskhelishvili 1953), y el problema antiplano con una fuente de densidad
   constante por segmento; σzz de deformación plana. Es lo que la referencia usa por defecto («Element Type:
   Constant», capturas 083 y del Tutorial 05) y basta: el prototipo del 2026-12-09 da, con 200 elementos, un error
   de σθ del 0,5 % desde 1,01 radios y reproduce el Tutorial 05 a la tercera cifra. **Solo elementos constantes y
   sin desplegable**: un tipo único no es un ajuste (regla 7); la técnica de resolución (directa, por LU) tampoco
   lo es (es del plan, «Fuera de alcance» del borrador).
4. **Sin módulo de Young** (cambia RF-9): en un medio elástico homogéneo con tracciones dadas en el contorno las
   tensiones no dependen de E (solo los desplazamientos, que el programa no da); un campo E sería un ajuste que no
   mueve ningún número (regla 7). La referencia lo pide porque su motor da también desplazamientos. ν sí: mueve σzz
   y con ella la tensión normal de toda junta no paralela al eje. La spec 012 (RF-6) deberá quitar E de sus
   variables al reevaluarse.
5. **Puntos de muestreo = triángulos por cara** (era duda abierta): el manual de teoría (§8, paso 3) dice «por
   defecto, unos 100 triángulos en cada plano de junta» y el fichero del Tutorial 05 guarda «num joint sample
   points: 100»; el diálogo de hoy pone 200. Se toma N como el número de triángulos de la cara de cada junta, cada
   uno muestreado en su centroide: cada polígono de la cara se parte en abanico y cada triángulo del abanico en k²
   triángulos iguales con k = max(1, round(√(N·a/A))), a su área y A la de la cara.
6. **El FS con tensiones** (evidencia; manual de teoría, §8, pasos 5 a 11, y su ejemplo del §9): las fuerzas
   normales de las juntas salen de las tensiones y no del equilibrio (su §4), hay corte en las tres juntas, la
   fuerza activa lleva la resultante de las tensiones y con ella se hallan el modo y la dirección (§3); el FS es el
   de su §6 sin sostenimiento y de caída. OGR-CoreBlock da la cinemática (`sliding_direction`, con el sismo) y la
   resistencia (`shear_strength`); este programa suma las fuerzas de las caras (es propio de un túnel: el talud no
   tiene tensiones in situ). El prototipo del 2026-12-09 reproduce las cuatro cuñas del Tutorial 05 (1,338, 0,728,
   0,744 y 1,166 con su discretización; 1,337, 0,729, 0,746 y 1,165 convergido). El FS con sostenimiento (pasivo)
   llegará con la 009 con la misma fórmula.
7. **Tracción** (RF-14; el manual, paso 6: «asegúrese de usar la resistencia a tracción de la junta (rotura por
   tracción)»): un triángulo con −σn mayor que la resistencia a tracción de cálculo (la de Mohr-Coulomb, la d de la
   curva potencial, 0 en Barton-Bandis: OGR-CoreBlock 005) se abre: σn = 0; con menos, conserva su σn y su fuerza,
   y su resistencia al corte es la de OGR-CoreBlock (nula en tracción). Las Tᵢ del FS son las de la 006, en el área que no
   se abre (decisión 30).
8. **Qué datos da la cuña** (RF-15): los del cálculo que manda; el resultado añade el FS sin tensiones, el FS con
   tensiones y cuál manda. Con «Dar solo el FS con tensiones» manda siempre el de tensiones.
9. **Presión necesaria sin tensiones** (nuevo RF-23): la referencia aconseja diseñar sin el efecto de las tensiones
   (Tutorial 05: «For conservative design purposes, it is best to design on the basis of NO Field Stress
   effect»); la presión necesaria es un dato de diseño. Se dice en las notas.
10. **Tolerancia del Tutorial 05** (era duda): 0,005 (media unidad de la segunda cifra) con la discretización de su
    fichero (100 elementos, 100 puntos) y también convergido (400 y 400), donde el prototipo da 0,002 como mucho.
11. **El campo gravitacional** (evidencia; la ayuda «Gravity Field Stress» y sus ecuaciones): σv = profundidad·γ,
    K_H1 = σH1/σv y K_H3 = σH3/σv, una dirección principal siempre vertical y la horizontal mayor por su trend. La
    cota es «la Y del terreno en las coordenadas de la sección». Por encima del terreno σv = 0. Se exige
    K_H ≥ K_h ≥ 0 (mayor y menor).
12. **La superficie del terreno como cota** (RF-6; el RF-7 de la 006): la ayuda: «si hay superficie del terreno, se
    usa y la cota se deshabilita». Se toma su Y más alta en cada X, horizontal más allá de sus extremos (la regla de
    la línea piezométrica de la 007, decisión 5); solo la del terreno (la de truncamiento no es el terreno); una que
    no encaja en la sección del momento no se usa (la 006 ya lo dice) y vale la cota. Con la superficie el campo
    deja de estar en equilibrio en X (σv cambia con la X), como en la referencia: el cálculo toma la tracción del
    campo en cada punto del contorno.
13. **El plunge** (RF-7): la ayuda: el campo gravitacional «solo es estrictamente aplicable a excavaciones
    horizontales; con más de unos grados no se calcula correctamente». Se toma la Y de la sección como cota (como el
    agua, decisión 4 de la 007), y por encima de 5° se dice (el umbral de la 007).
14. **Gravitacional en pozo** (nuevo RF-22): la ayuda: «si la excavación es vertical, NO use la opción
    gravitacional». La sección de un pozo es horizontal y no da profundidad: el tipo se ve gris en pozo y, si un
    proyecto lo trae de túnel, no se aplica y se dice (como los tipos de agua del otro modo, 007).
15. **RF-10 a la 009**: hasta la 009 no hay presiones de sostenimiento; una casilla sin presiones no movería ningún
    número (regla 7). La 009 traerá la casilla (marcada por defecto, como la referencia) con su efecto.
16. **Contornos y valores** (RF-19, RF-20 y la duda de los contornos en la sección): las vistas son de la 011 (su
    RF-17 ya los pide). Esta spec da `wedge_stress_get` (los triángulos de cada cara con sus valores) y `stress_at`
    (el tensor en puntos de la sección), con los que la 011 dibujará los contornos sobre las caras y, si se decide
    allí, alrededor de la sección. σx, σy y τxy son las del plano de la sección (ejes locales X, Y).
17. **El probabilístico** (era duda abierta): σ1, σ2, σ3 y ν entran en la 012 (su RF-6; la referencia: «Statistics
    → Field Stress», capturas y ayuda «Probabilistic Field Stress»), no aquí.
18. **No es un análisis registrado**: la casilla «Use stresses in analysis» es el interruptor (RF-2), como en la
    referencia; la spec 001 preveía otra casilla en «Project Settings → Analysis», y dos interruptores de lo mismo
    se contradirían. Las tensiones forman parte del análisis «wedges».
19. **El modelo** (RF-21): una parte nueva, `stress` (formato 8), con la casilla, el tipo, los datos de los dos
    tipos, ν, los elementos, los puntos de muestreo y «solo con tensiones». La huella lleva solo `use` cuando no se
    usan y, si se usan, solo los datos del tipo elegido.
20. **Notas del resultado**: tensiones sin efecto en los frentes (RF-17), presión necesaria sin tensiones (RF-23),
    plunge (RF-7), gravitacional en pozo (RF-22), recubrimiento menor que el tamaño de la sección (mayor de su
    ancho y su alto) con el campo gravitacional, longitud finita menor que 3 veces el ancho (manual, §8) y más
    segmentos que elementos.
21. **Sin aviso de vértices agudos** (el borrador lo pedía): toda sección poligonal tiene esquinas, y en todas la
    tensión elástica es singular; el aviso saldría siempre. El muestreo no cae en la esquina y la fuerza de la cara
    converge (el Tutorial 05 tiene esquinas a 90° y converge a la tercera cifra).
22. **Sin coeficientes parciales sobre las tensiones**: la norma de la 003 factoriza la resistencia, el peso, el
    agua y el sismo; las tensiones solo pueden subir el FS y no son para el diseño (decisión 9).
23. **El diálogo** (RF-3 a RF-6, RF-9, RF-16): uno solo, «Field Stress», con la casilla, el tipo, los dos grupos
    (el del tipo no elegido gris con su motivo) y el apartado «Advanced» (ν, elementos, puntos, solo con
    tensiones). La referencia abre otro diálogo para lo avanzado: aquí un modal menos.
24. **Las marcas** (RF-18): bajo cada cuña de perímetro del panel, «Field stress: FS with 0,729 · without 0,210»,
    fuera del filtro de campos (siempre a la vista, B11, como la marca de recorte de la 006); una fila «Field
    Stress» en «Wedge Information» («Not applied: end wedge» en las de frente); en la barra de estado, «FS with
    field stress» mientras se usen.
25. **El agua con tensiones** (decisión 15 de la 007): con tensiones, el FS en seco se calcula igual (con y sin
    tensiones, el mayor) y la marca «el agua sube su FS» compara los FS que se dan.
26. **API** (RF-24): `stress_get`, `stress_set` (cualquier campo; un paso «Field stress»), `stress_at` (puntos x, y
    de la sección: tensor en ejes locales y globales y tensiones principales con su orientación; None dentro de la
    excavación) y `wedge_stress_get` (por junta: vértices, área y centroide de cada triángulo, σn, τ, σ1, σ3, σx, σy,
    τxy). Compresión positiva, kPa.
27. **Rendimiento** (RF-11): la matriz del contorno se factoriza una vez por sección, ν y elementos, y la solución
    se guarda por el campo y el eje (cachés en memoria); muestrear es una multiplicación por bloques de puntos.

## Decisiones del cambio del 2026-12-21 (R01-22 de la Revisión 01)

28. **La presión necesaria con «Dar solo el FS con tensiones»** (RF-23, RF-16; completa la decisión 9). Con la
    casilla, el FS que se da puede ser menor que sin tensiones, y la presión sin tensiones podía ser 0 con un FS menor
    que 1 (en dos variantes de la revisión, cuñas con FS 0,59 y 0,87 y presión 0). Lo que se hace:
    1. **Sin la casilla, nada cambia** (decisión 9): la presión sin tensiones lleva el FS sin tensiones al de diseño, y
       con él el mayor de los dos, que es el que se da. El programa de referencia da en ese caso la menor de las dos
       presiones (la del FS que enseña, el mayor): en su tutorial de tensiones, el techo con FS 1,20 con tensiones, 0;
       aquí, la de sin tensiones, del lado de la seguridad.
    2. **Con la casilla, la mayor de la de sin tensiones y la de con tensiones**: el FS que se enseña llega al de
       diseño y la presión nunca es menor que la de la decisión 9. La de con tensiones es la de OGR-CoreBlock 006 (sus
       RF-17 y RF-18: uniforme y normal a cada polígono de la cara expuesta, hacia la roca, como sostenimiento pasivo
       −p·Σaₖn̂ₖ) en el mismo equilibrio con tensiones del FS (decisión 6): las mismas tensiones, peso, agua de cálculo,
       sismo y sostenimiento. NaN si una de las dos no llega con ninguna presión (como RF-14 de la 005). Descartado:
       solo la de con tensiones, como el programa de referencia (0 donde sin tensiones hace falta, apoyando el diseño en
       las tensiones), y dejarla vacía (el FS que se enseña pide sostenimiento).
    3. **En forma cerrada** (`stressed_equilibrium`, con la cara expuesta y el FS de diseño): ni la dirección (de las
       fuerzas activas) ni las fuerzas normales de las juntas (de las tensiones) dependen de la presión, así que los
       tres FS de la decisión 6 son rectas en p (el sin sostenimiento no cambia, el con sostenimiento sube p·(e·ŝ)/(A·ŝ)
       y el de caída p·(e·ŝ₀)/|A|); la presión es la menor p que lleva al de diseño una recta que sube, 0 si ya llega y
       NaN si ninguna sube. Da lo mismo que la bisección del núcleo a la precisión de un double. Descartado: la
       bisección sobre el equilibrio completo (~60 llamadas por cuña en cada muestra del probabilístico) y pedirla al
       núcleo (el FS con tensiones es de este programa, decisión 6).
    4. **Validación externa** (regla 1): el programa de referencia calcula así la presión con tensiones con la casilla,
       pero deja fuera del equilibrio con tensiones el peso y el agua (la revisión lo halló: sus FS con tensiones salen
       de este programa sin ellos; el de este programa es el bueno y no se copia). Con el peso y el agua quitados, la
       presión con tensiones de dos variantes de la revisión (campo constante con agua, y con bulones; en
       `tests/data/stress_pressure_*.ogrib`) coincide con la suya en las cuñas [1], [3], [6] y [8] a 1,1e-3 como mucho
       (la precisión de sus FS; tolerancia 5e-3), y en otras tres variantes de campo constante a 2,3e-3. Con la presión
       dada como sostenimiento pasivo en todo el perímetro (sin ser contorno del campo), el FS con tensiones es el de
       diseño a 1e-6.
    5. **Las notas**: sin la casilla, la de siempre; con ella, «Only the stressed factor of safety is given: the
       required support pressure is the larger of that without the field stress and that which brings the stressed
       factor of safety to the design one» y, si en alguna cuña manda la de con tensiones, cuáles, con por qué puede ser
       grande (0,05 a 1,2 MPa en las variantes): las tensiones no aprietan más la cuña al crecer la presión, así que la
       presión sujeta por sí sola su empuje. La ayuda de la casilla ya dice «no para el diseño». Descartado: una marca
       por cuña guardada en el resultado (cambiaría su formato; `Wedge.pressure_with_stress` queda en memoria).
    6. **La huella**: la parte de tensiones lleva la revisión de la presión (`STRESSED_PRESSURE = 2`) cuando se usan y
       la casilla está marcada: los resultados guardados antes (el determinista, el probabilístico y el barrido) salen
       desfasados. Sin la casilla no cambia. Como la decisión 16 de la 005 y la 31 de la 010.
    7. **La API** (encontrado al revisar, regla 6): la descripción de `stressed_only` en el catálogo decía «Compute the
       stresses only for the wedges of the support (faster)», que no es lo que hace, desde la spec 015. Ahora: «Give the
       factor of safety with the field stress even where it is lower than without it (not for design); the required
       pressure is then the larger of that without the field stress and that which brings it to the design factor of
       safety.» El test de contrato del servidor MCP admite ese texto.
    8. **Fuera**: la presión con «Apply pressures as boundary conditions» no se itera con la presión necesaria (sería
       otro campo; la referencia coincide sin iterar con esa casilla marcada); las cuñas de frente no tienen tensiones
       (RF-17), su presión no cambia.
    9. **Validación**: véase «Cambio del 2026-12-21» en `tasks.md`.

## Decisión del cambio del 2026-12-23 (R01-23 de la Revisión 01)

29. **Lo que se abre no resiste al corte** (RF-14; completa la decisión 7). El código ponía σn = 0 en un triángulo abierto y
    le daba la resistencia de la junta con esa tensión, que no es nula: es la cohesión (c + a·d^b en la curva potencial). El
    test del requisito usaba juntas sin cohesión y no lo veía. Con las tres caras del ejemplo del manual a 150 kPa de
    tracción y c = 100 kPa, el FS salía 7,7 sin que nada tocara; ahora, 0.
    1. **Bibliografía**: «cuando una junta se separa, las fuerzas normal y tangencial en las superficies del bloque se
       anulan» (Brady y Brown 2004, §6.7.1).
    2. **Validación externa** (regla 1): el techo de un túnel circular con las tensiones de Kirsch integradas en sus juntas,
       con el 78 % de su área abierta: sin cohesión, 0,203 aquí y 0,204; con c = 300 kPa, 1,052 y 1,049 (antes, 8,39).
    3. **Se aparta del programa de referencia**, que sigue contando la cohesión en lo abierto. Comprobado con seis modelos
       hechos para esto: con c = 500 kPa y sin resistencia a tracción, su solera da 6,51, este programa daba 6,67 y ahora
       da 2,63 (sin peso, que él olvida). No se copia: queda del lado inseguro. En las cuñas sin nada abierto los dos
       coinciden, antes y ahora, a 0,001.
    4. **La huella**: la parte de tensiones lleva `OPENED_JOINTS` cuando se usan. Sin tensiones no cambia.
30. **Lo que se abre tampoco resiste a tracción** (RF-14; precisa la decisión 7; la propietaria pidió el mismo día el
    criterio con más rigor geotécnico, aunque se aparte de la referencia). Tᵢ = σt·Aᵢ·sen θᵢ contaba toda la cara. Ahora Aᵢ
    es el área que no se abre, en los tres FS (sin sostenimiento, con él y de caída) y en la presión necesaria.
    1. **Por qué**: un triángulo se abre porque su tracción ya ha superado σt. Contar después σt en él es usar una unión que
       el propio cálculo acaba de romper. En el modelo de Coulomb de una discontinuidad, σt es la tensión a la que se
       separa (Brady y Brown 2004, §4.8.1), y separada no transmite fuerza normal ni tangencial (§6.7.1).
    2. **El programa de referencia adopta otro criterio**: comprueba σt en cada triángulo para anular su tensión normal, pero
       después suma σt·A·sen θ en toda la cara y la cohesión en toda la cara. Es lo que da su manual de teoría al pie de la
       letra (§8, pasos 6, 9 y 11, con las fórmulas de §5.2 y §5.4, escritas para una cara entera en contacto). No es
       coherente: la misma área está rota para la fuerza normal y entera para la resistencia. Su FS sale mayor, del lado
       inseguro, tanto más cuanto mayor es el área abierta. Donde nada se abre, los dos criterios son el mismo.
    3. **Validación externa** (regla 1): el túnel de la decisión 29 con σt > 0 y las tensiones de Kirsch.
    4. **Límite**: el campo es elástico y no se rehace al abrirse un triángulo; la tracción que suelta no pasa a los vecinos,
       igual que en la referencia. El área abierta real puede ser mayor.
    5. **Sin tensiones in situ nada cambia**: ahí no se sabe qué parte de la cara se abre y Tᵢ es la de la 006.

## Decisión del cambio (2) del 2026-12-23 (R01-38 de la Revisión 01)

31. **Se dice qué parte de las juntas se abre, y se avisa por encima del 25 %** (RF-25, RF-26; por el límite de la decisión 30).
    El campo es elástico: la tracción que suelta un triángulo al abrirse no pasa a los vecinos, el área abierta real es mayor y
    el FS con tensiones puede ser demasiado alto.
    1. **De dónde sale el 25 %**: de un modelo 2D de contacto hecho para esto, con rozamiento y excavación por pasos, que sí la
       reparte. Con hasta el 25 % abierto, el FS baja como mucho un 7 %; entre el 30 y el 45 %, entre un 3 y un 29 %, y una cuña
       se suelta; con más del 50 %, se suelta en la mayoría de los casos. Es orientativo: los casos son planos y simétricos.
    2. **Fijo, no un ajuste**: subirlo solo serviría para callar el aviso.
    3. **El total de las tres juntas**, que es lo medido, y no el de cada una.
    4. **No se corrige el FS** con un factor: el reparto pide un cálculo 3D con contacto y la rigidez de las juntas, que no se
       pide y casi nunca se conoce.
    5. **Se compara el % redondeado**, el que se ve, para que «25 %» no aparezca unas veces con aviso y otras sin él.
    6. **La huella no cambia**: ningún número es distinto. Un resultado guardado antes no trae el dato, y sale al recalcular.
    7. **Validación externa** (regla 1): el % del techo del túnel circular, contra las tensiones de Kirsch integradas en sus
       juntas; el ejemplo del manual, todo o nada.

## Dudas abiertas

(ninguna)
