# Spec 008 — Tensiones in situ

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

Fase 5 del roadmap de Block (`../../00_ROADMAP.md` desde la carpeta del
repositorio; no se versiona).

| Dependencia | Dónde | Tipo | Hecha cuando |
|---|---|---|---|
| C-005 Resistencia de juntas | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.1.0` o posterior |
| C-006 Equilibrio de bloque rígido | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.1.0` o posterior |
| I-005 Cuñas de perímetro y de frente | este repositorio | **dura** | `005-cunas-de-perimetro-y-de-frente` está en `spec/completed/` y marcada en el roadmap («Hecho») |

La necesitan (dependencia dura): ninguna todavía.

Última reevaluación: ninguna todavía (se hace con `/sdd-clarify` antes del plan,
y otra vez si cambia alguna dependencia).

## Contexto y objetivo

Por defecto una cuña solo soporta su peso y las fuerzas aplicadas; las tensiones que rodean la
excavación no se tienen en cuenta, lo que suele quedar del lado de la seguridad. Pero en excavaciones
profundas las tensiones redistribuidas **sujetan** muchas cuñas (Hoek y Brown 1980; Hoek, Kaiser y
Bawden 1995). El programa de referencia lo incluye con «Field Stress»: un campo inicial constante o
gravitacional, un cálculo de la sección por **elementos de contorno 2D en deformación plana completa**
(el campo puede no estar alineado con el eje; Brady y Bray 1978), el muestreo del tensor en
triángulos de cada cara de junta, la fuerza normal resultante añadida a la fuerza activa y la
resistencia al corte de cada triángulo; el FS final es el mayor del calculado con y sin tensiones,
porque si la cuña se mueve pierde el contacto y vuelve a su peso (análisis de interfaz del programa de
referencia, `../Referencias/`, capturas 080–083; su ayuda, «Field Stress»; su manual de teoría,
secciones de tensiones y su ejemplo; Tutorial 05). Avisa antes de que el efecto solo puede aumentar
el FS y no debe usarse a largo plazo. Esta spec define el campo, el cálculo de tensiones de la sección
(propio de este programa: OGR-CoreBlock no lo tiene), su paso a las juntas y la presentación. La
resistencia de junta y el FS son de OGR-CoreBlock (specs 005 y 006).

## Usuarios / actores

- Geotécnico de excavaciones profundas en roca dura (minería, cavernas).
- Revisor que debe saber si un FS incluye el efecto favorable de las tensiones.

## Historias de usuario

- H1: Como geotécnico quiero dar las tres tensiones principales con su orientación, o un campo que
  crece con la profundidad, y ver cómo cambia el FS de cada cuña.
- H2: Como geotécnico quiero ver las tensiones sobre las caras de las juntas.
- H3: Como revisor quiero ver al lado el FS sin tensiones y que el informe diga que el FS las incluye.
- H4: Como geotécnico quiero que la presión del sostenimiento entre como condición de contorno del
  cálculo de tensiones.

## Requisitos funcionales (EARS)

**Aviso y activación**

- **RF-1** (evento): CUANDO el usuario abra «Field Stress...»/«Tensiones in situ...» por primera vez
  en un proyecto, EL SISTEMA dirá que las tensiones sujetan la cuña, que solo pueden aumentar el FS y
  que no se recomiendan para el FS a largo plazo, con «No volver a mostrar».
- **RF-2** (ubicuo): EL SISTEMA no usará tensiones salvo que el usuario marque «Use stresses in
  analysis»/«Usar tensiones en el análisis».

**Campo inicial**

- **RF-3** (ubicuo): EL SISTEMA dará dos tipos de campo: «Constant»/«Constante» y
  «Gravitational»/«Gravitacional».
- **RF-4** (ubicuo): EL SISTEMA definirá el campo constante por las magnitudes de σ1, σ2 y σ3
  (compresión positiva) y la orientación (trend, plunge) de σ1 y σ3, con σ2 perpendicular a las dos
  (por defecto σ1 0/90 y σ3 090/00).
- **RF-5** (no deseado): SI σ1 < σ2, σ2 < σ3 o las orientaciones de σ1 y σ3 no son perpendiculares
  dentro de 0.5°, ENTONCES EL SISTEMA no aceptará el campo y dirá cuál falla.
- **RF-6** (ubicuo): EL SISTEMA definirá el campo gravitacional por la cota del terreno (o la
  superficie del terreno si existe, spec 006), el peso específico de la roca (spec 003), el trend de
  la tensión horizontal mayor y las razones de las horizontales mayor y menor respecto a la vertical.
- **RF-7** (estado): MIENTRAS el campo sea gravitacional y el plunge del eje supere 5°, EL SISTEMA
  avisará de que la variación con la profundidad a lo largo del eje no se representa.

**Cálculo de la sección (elementos de contorno)**

- **RF-8** (ubicuo): EL SISTEMA calculará las tensiones alrededor de la sección con un método de
  elementos de contorno 2D en deformación plana completa (Brady y Bray 1978; Crouch y Starfield
  1983), para un medio elástico, homogéneo e isótropo y una excavación infinitamente larga, de modo
  que dé el tensor 3D completo en cualquier punto de la roca.
- **RF-9** (ubicuo): EL SISTEMA usará el módulo de Young (5000 MPa por defecto) y el coeficiente de
  Poisson (0.25) del macizo, el número de elementos del contorno (200) y el tipo de elemento
  (constante por defecto), editables en «Advanced...»/«Avanzado...».
- **RF-10** (opcional): DONDE el usuario marque «Apply excavation pressures as boundary
  conditions»/«Aplicar las presiones de la excavación como condición de contorno», EL SISTEMA usará
  las presiones de sostenimiento de la spec 009 como tracciones en el contorno del cálculo.
- **RF-11** (evento): CUANDO cambien la sección, el eje, el campo o los parámetros elásticos, EL
  SISTEMA rehará el cálculo de tensiones; cuando solo cambien las juntas, reusará el cálculo y solo
  volverá a muestrear las caras.

**Tensiones sobre las juntas y FS**

- **RF-12** (ubicuo): EL SISTEMA dividirá cada cara de junta de cada cuña de perímetro en triángulos
  (200 puntos de muestreo por cara por defecto), calculará el tensor en el centroide de cada uno y su
  tensión normal sobre la junta.
- **RF-13** (ubicuo): EL SISTEMA sumará la fuerza normal de los triángulos de las tres caras como una
  fuerza activa más de la cuña y calculará la resistencia al corte de cada junta sumando la de sus
  triángulos con su tensión normal, con la resistencia de OGR-CoreBlock (spec 005).
- **RF-14** (ubicuo): EL SISTEMA dará como resistencia nula la de los triángulos en tracción que
  superen la resistencia a tracción de la junta.
- **RF-15** (ubicuo): EL SISTEMA calculará el FS con tensiones y el FS sin tensiones de cada cuña de
  perímetro y dará como FS el mayor de los dos, diciendo cuál manda.
- **RF-16** (opcional): DONDE el usuario marque «Report only the stressed FS»/«Dar solo el FS con
  tensiones», EL SISTEMA dará el FS con tensiones aunque sea menor.
- **RF-17** (ubicuo): EL SISTEMA no aplicará tensiones a las cuñas de frente ni a las caras de
  truncamiento (spec 006), y lo dirá en sus datos.
- **RF-18** (ubicuo): EL SISTEMA marcará en la lista, en la barra de estado y en el informe que el FS
  incluye tensiones in situ, con el FS sin tensiones al lado.

**Presentación**

- **RF-19** (evento): CUANDO el usuario lo pida en la vista 3D, EL SISTEMA dibujará sobre las caras
  de junta de las cuñas de perímetro contornos de tensión normal, tensión tangencial, σ1, σ3, σx, σy
  o τxy, con su leyenda, el número de intervalos elegido y la malla de triángulos opcional.
- **RF-20** (evento): CUANDO el usuario pase el ratón sobre una cara con contornos, EL SISTEMA dará el
  valor en ese punto.
- **RF-21** (ubicuo): EL SISTEMA guardará con el proyecto todos los datos de esta spec y ninguno de
  sus resultados.

## Requisitos no funcionales

- **Validación del cálculo de la sección** contra la solución de Kirsch (1898) para un agujero
  circular en campo biaxial (en Jaeger, Cook y Zimmerman 2007): con 200 elementos constantes, error
  relativo en σθ < 2 % a partir de 1.1 radios del centro y < 5 % en el contorno; con un campo con
  cortante longitudinal (σxz, σyz), contra la solución antiplana del agujero circular, mismas
  tolerancias. Con más elementos el error baja (convergencia comprobada con 100, 200 y 400).
- **Validación del paso a las juntas** contra el ejemplo de tensiones del manual de teoría del
  programa de referencia: cuadrado de 5 × 5 m, juntas 45/180, 45/060 y 45/300, φ 25°, tensor
  constante impuesto (200, 100, 200 en x Este, y arriba, z Sur): tensión normal 150 en las tres
  caras, fuerza normal resultante vertical y FS 0.46 de la cuña de techo (a 0.01).
- **Validación con la referencia**: Tutorial 05 (eje 120/0; σ1 1 MPa 000/90, σ2 0.85 MPa, σ3 0.75
  MPa 090/00): FS de las cuñas inferior derecha 0.210 → 0.729, inferior izquierda 0.964 → 0.964 (con
  solo FS con tensiones, 0.746), techo 0 → 1.165, solera estable → estable (1.337 con solo FS con
  tensiones); tolerancia 0.01 [NECESITA ACLARACIÓN: el resultado depende de la discretización; ¿se
  admite más?].
- Rendimiento: el cálculo de la sección con 200 elementos y el muestreo de seis cuñas tardan menos de
  1 s; cambiar las juntas con el cálculo de la sección ya hecho, menos de 400 ms.
- API: campo, parámetros, cálculo y tensiones en un punto o en una cara son operaciones de la API
  (spec 015). Idiomas EN/ES.

## UX

Guía de interfaz (`spec/constitution/guia-de-interfaz.md`): B11 (avisar de lo que no está del lado de
la seguridad: RF-1, RF-18), B2 (recálculo, con progreso si pasa de 1 s), B6 (opciones de campo
gravitacional deshabilitadas con campo constante, con su motivo), B12 (tensiones en las unidades del
proyecto, compresión positiva escrita en la etiqueta). Lo que no se hace: presentar un FS sin decir
que incluye el efecto favorable de las tensiones.

- [ ] La acción está en un menú y en el buscador de órdenes.
- [ ] Lo deshabilitado dice por qué.
- [ ] Cada número lleva su unidad o criterio (con o sin tensiones).
- [ ] Cambiar un dato recalcula y redibuja (o muestra progreso y Cancelar).
- [ ] El aviso se ve una vez y se puede desactivar; la marca del FS no.
- [ ] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro.

## Casos límite

- Campo hidrostático (σ1 = σ2 = σ3): σ2 y las orientaciones no importan.
- Campo nulo con la casilla marcada: el FS es el de sin tensiones.
- Sección con vértices muy agudos (concentraciones): se avisa de que el valor en el vértice no es
  fiable.
- Cuña con todas sus caras en tracción: el FS con tensiones es menor y manda el sin tensiones.
- Relación longitud/anchura del túnel finito menor que 3: se avisa de que los efectos de frente,
  que no se calculan, cambian las tensiones.
- Superficie del terreno muy próxima (recubrimiento menor que un diámetro): el medio infinito no la
  representa; se avisa.

## Fuera de alcance

- Plasticidad, rotura por tensiones o deformaciones (OGR FEM2D).
- Tensiones en los frentes (cálculo 3D).
- Contornos de tensión en el plano de la sección fuera de las juntas (ver Dudas).
- El método de resolución del sistema lineal (decisión del plan).

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Kirsch y antiplano dentro de tolerancia con estudio de convergencia; ejemplo del manual y Tutorial 05
  reproducidos.
- Demostración manual del aviso, del cálculo y de los contornos en los dos idiomas.

## Dudas abiertas

- [NECESITA ACLARACIÓN: tipos de elemento que se ofrecen (constante y lineal) y formulación de
  partida (desplazamientos ficticios o discontinuidad de desplazamientos de Crouch y Starfield 1983);
  el plan debe elegir con la fuente.]
- [NECESITA ACLARACIÓN: ¿se añade una vista de contornos de tensión alrededor de la sección (el
  programa de referencia no la tiene)? Ayudaría a revisar el cálculo.]
- [NECESITA ACLARACIÓN: el manual de teoría del programa de referencia habla de unos 100 triángulos por
  cara y su diálogo de 200 puntos de muestreo; ¿qué significa el número por defecto?]
- [NECESITA ACLARACIÓN: ¿la variabilidad de σ1–σ3, E y ν entra en el probabilístico (spec 012) desde
  la primera versión?]
