# Spec 009 — Sostenimiento de perímetro y de frentes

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

Fase 4 del roadmap de Block (`../../00_ROADMAP.md` desde la carpeta del
repositorio; no se versiona).

| Dependencia | Dónde | Tipo | Hecha cuando |
|---|---|---|---|
| C-008 Sostenimiento: bulones, gunita y presión | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.2.0` o posterior |
| C-016b Editores comunes (parte b: bulones y gunita) | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (su parte b: bulones y gunita) (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.2.0` o posterior |
| I-005 Cuñas de perímetro y de frente | este repositorio | **dura** | `005-cunas-de-perimetro-y-de-frente` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-006 Superficie del terreno y superficies y planos de truncamiento | este repositorio | **dura** | `006-superficies-del-terreno-y-truncamiento` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| C-009 Normas de diseño y coeficientes parciales | OGR-CoreBlock | blanda | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.3.0` o posterior |

La necesitan (dependencia dura): ninguna todavía.

Última reevaluación: ninguna todavía (se hace con `/sdd-clarify` antes del plan,
y otra vez si cambia alguna dependencia).

## Contexto y objetivo

La razón de calcular cuñas es sostenerlas. El programa de referencia tiene dos **diseñadores**: el de
perímetro (la sección con el contorno de cada cuña dibujado sobre ella) y el de frentes (la sección
vista de frente con las cuñas de frente). En el de perímetro se ponen **mallas de bulones** entre dos
puntos del contorno (longitud, orientación normal al contorno, por trend/plunge local, por ángulo con
el eje X local o radial desde un punto de perforación; separación en el plano y fuera del plano,
desfase y ángulo fuera del plano), **bulones sueltos** que luego se orientan en 3D, **capas de
gunita** y **presiones** por tramos; en el de frentes, mallas por separación horizontal y vertical en
uno o los dos frentes, bulones sueltos, gunita y presión en todo el frente. Al poner una malla, avisa
de la **altura máxima de vértice** como guía de la longitud (análisis de interfaz del programa de
referencia, `../Referencias/`, capturas 016, 056–060; su ayuda, «Support»; su manual de teoría,
fuerzas pasivas; Tutoriales 03, 06 y 09). Esta spec define dónde va el sostenimiento en la excavación y
cómo corta a cada cuña. Los tipos de bulón, su capacidad según la intersección, la eficiencia por
orientación, la gunita y la presión activa o pasiva son de OGR-CoreBlock (spec 008), y sus editores,
de su spec 016.

## Usuarios / actores

- Geotécnico que dimensiona el bulonado y la gunita de un túnel o una caverna.
- Revisor que comprueba qué bulones cosen cada cuña y con qué capacidad.

## Historias de usuario

- H1: Como geotécnico quiero poner una malla de bulones en la bóveda entre dos puntos y ver el FS
  nuevo de cada cuña.
- H2: Como geotécnico quiero que el programa me proponga la longitud de bulón según la altura de las
  cuñas.
- H3: Como geotécnico quiero añadir gunita y presiones por tramos y ver su efecto.
- H4: Como geotécnico quiero sostener los frentes con su propia malla.
- H5: Como revisor quiero ver, por bulón, la longitud dentro de la cuña, la de anclaje, el modo de
  rotura y la eficiencia.

## Requisitos funcionales (EARS)

**Diseñadores**

- **RF-1** (ubicuo): EL SISTEMA tendrá la vista «Perimeter Support Designer»/«Diseñador de
  sostenimiento de perímetro»: la sección con el contorno de cada cuña de perímetro en su color y su
  número junto al vértice, y el sostenimiento puesto.
- **RF-2** (ubicuo): EL SISTEMA tendrá la vista «End Support Designer»/«Diseñador de sostenimiento de
  frentes»: la sección vista de frente con el contorno de la cuña de frente elegida (cercano, lejano o
  las dos) y su sostenimiento.
- **RF-3** (estado): MIENTRAS no haya cuñas calculadas o no se calculen las de frente, EL SISTEMA
  dejará deshabilitado el diseñador correspondiente con su motivo.
- **RF-4** (ubicuo): EL SISTEMA tendrá en el menú «Support»/«Sostenimiento» y en el panel de cada
  diseñador: propiedades de bulón y de gunita, añadir, editar y borrar mallas, bulones sueltos, capas
  de gunita y presiones.

**Mallas de bulones en el perímetro**

- **RF-5** (evento): CUANDO el usuario añada una malla de perímetro, EL SISTEMA pedirá propiedad de
  bulón, longitud (2 m), orientación, ángulo fuera del plano (0°), separación en el plano (1.5 m) y
  fuera del plano (2.5 m) y desfase fuera del plano (0 m), y luego el punto inicial y el final sobre
  el contorno, con enganche a vértices.
- **RF-6** (ubicuo): EL SISTEMA dará cuatro orientaciones: normal al contorno (por defecto), trend y
  plunge locales respecto al eje del túnel, ángulo con el eje X local de la sección, y radial desde
  un punto de perforación que se pide antes de los extremos.
- **RF-7** (ubicuo): EL SISTEMA colocará los bulones desde el punto inicial a lo largo del contorno
  con la separación en el plano medida sobre los tramos, de modo que la malla empiece exactamente en
  el punto inicial y termine en el último bulón que quepa antes del final.
- **RF-8** (ubicuo): EL SISTEMA repetirá la fila de bulones a lo largo del eje con la separación fuera
  del plano, desplazada el desfase respecto a z = 0, en toda la longitud de las cuñas.
- **RF-9** (ubicuo): EL SISTEMA mostrará en el diálogo de la malla la altura máxima de vértice de las
  cuñas de perímetro y una longitud propuesta igual a esa altura más la longitud de anclaje mínima de
  la propiedad elegida.
- **RF-10** (ubicuo): EL SISTEMA dejará poner varias mallas, con propiedades, longitudes y
  separaciones distintas, y desfases que las intercalen.
- **RF-11** (evento): CUANDO el usuario recorra la malla con el ratón al elegir el punto final, EL
  SISTEMA dibujará la malla provisional en sentido antihorario, con su número de bulones.

**Bulones sueltos**

- **RF-12** (evento): CUANDO el usuario añada un bulón suelto de perímetro, EL SISTEMA pedirá
  propiedad, longitud, orientación (como en RF-6, salvo radial) y desfase fuera del plano, y luego
  su punto sobre el contorno; la orientación inicial será normal al contorno.
- **RF-13** (evento): CUANDO el usuario añada un bulón suelto de frente, EL SISTEMA pedirá el frente
  (cercano o lejano), propiedad, longitud y orientación, y su punto dentro de la sección.
- **RF-14** (evento): CUANDO el usuario elija «Move Spot Bolts»/«Mover bulones sueltos» en la vista
  3D, EL SISTEMA dejará arrastrar el punto de instalación sobre la cara expuesta de la cuña y cambiar
  su trend y plunge, o teclearlos.

**Mallas, gunita y presión en los frentes**

- **RF-15** (evento): CUANDO el usuario añada una malla de frente, EL SISTEMA pedirá propiedad,
  longitud, orientación (normal al frente o trend/plunge locales), separación horizontal y vertical
  (en los ejes X e Y locales) y frente (los dos por defecto, cercano o lejano), y un punto dentro de
  la sección que fija la retícula.
- **RF-16** (ubicuo): EL SISTEMA aplicará la gunita y la presión de frente a toda la cara expuesta de
  la cuña de frente, con una propiedad de gunita o una magnitud de presión por frente.

**Gunita y presión en el perímetro**

- **RF-17** (evento): CUANDO el usuario añada una capa de gunita, EL SISTEMA pedirá su propiedad y su
  tramo entre dos puntos del contorno; las capas pueden solaparse.
- **RF-18** (evento): CUANDO el usuario añada una presión, EL SISTEMA pedirá la magnitud, si es activa
  o pasiva (pasiva por defecto) y su tramo, o «Whole perimeter»/«Todo el perímetro».
- **RF-19** (no deseado): SI una presión nueva se solapa con otra, ENTONCES EL SISTEMA no la añadirá y
  marcará el tramo solapado.
- **RF-20** (ubicuo): EL SISTEMA calculará la fuerza de presión sobre una cuña sumando, por cada
  polígono de su cara expuesta, la presión del tramo por su área en la dirección normal al contorno.

**Intersección con las cuñas**

- **RF-21** (ubicuo): EL SISTEMA calculará, para cada bulón, qué cuña atraviesa, el punto donde sale
  por una cara (de junta o de truncamiento), la longitud dentro de la cuña y la de anclaje fuera, y
  se las pasará a OGR-CoreBlock (spec 008) para su capacidad y su modo de rotura.
- **RF-22** (ubicuo): EL SISTEMA no dará efecto a un bulón que no corte ninguna cuña.
- **RF-23** (ubicuo): EL SISTEMA recortará el bulón en la superficie del terreno y lo dejará pasar
  por las de truncamiento (spec 006, RF-6 y RF-11 a RF-13).
- **RF-24** (ubicuo): EL SISTEMA calculará el peso de la gunita sobre cada cuña con su área expuesta
  y su resistencia al corte con el perímetro expuesto de la cuña, según OGR-CoreBlock (spec 008).
- **RF-25** (ubicuo): EL SISTEMA dará por bulón: propiedad, longitud en la cuña y su porcentaje,
  longitud de anclaje y su porcentaje, modo de rotura y eficiencia, con un filtro de qué campos ver.
- **RF-26** (ubicuo): EL SISTEMA dará por cuña el FS sostenido, el FS sin sostener y la presión
  necesaria que queda, y el resumen del sostenimiento en el informe (spec 014).

**Visibilidad y edición**

- **RF-27** (ubicuo): EL SISTEMA tendrá «Bolt Visibility»/«Visibilidad de bulones»: los que cortan
  cuñas (por defecto), todos o ninguno, y «Hide other patterns»/«Ocultar las otras mallas» al editar
  una.
- **RF-28** (ubicuo): EL SISTEMA permitirá editar y borrar cada malla, bulón, capa y presión, con
  deshacer, y conservará el sostenimiento al mover vértices proyectando sus extremos sobre el contorno
  nuevo.

## Requisitos no funcionales

- Validación con el manual de teoría del programa de referencia, ejemplo de cálculo: túnel cuadrado
  de 3 × 3 m (eje 000/00), juntas 45/000, 45/060, 45/300, φ 35°, γ 2.7 t/m³, un bulón de 10 t vertical
  en el centro de la cuña de techo, eficiencia coseno: FS 0.933 (a 0.001).
- Validación con el Tutorial 03 (sección y juntas del Tutorial 01; malla normal al contorno de 5 m
  entre los vértices (277.5, 306) y (264.5, 303), bulón de anclaje mecánico de 0.1 MN, separaciones
  por defecto): FS de techo 0 → 0.791, inferior izquierda 0.210 → 0.607, inferior derecha 1.059 →
  2.511 (a 0.001); con separaciones de 2 × 2 m, los tres bajan.
- Validación de capacidad por área (Tutorial 09): 0.1 MN en 1.5 × 1.5 m equivale a 0.0444 MPa.
- Validación geométrica: en un tramo recto de longitud L con separación s, la malla tiene
  floor(L/s) + 1 bulones; en un círculo de radio r con malla radial desde el centro, todos los bulones
  son normales al contorno (1e-12).
- Rendimiento: añadir o editar una malla de 200 bulones recalcula y redibuja en menos de 400 ms.
- API: todo el sostenimiento es dato de la API (spec 015). Idiomas EN/ES.

## UX

Guía de interfaz (`spec/constitution/guia-de-interfaz.md`): B11 (el sostenimiento pasivo sube el FS:
el FS sin sostener se ve al lado, RF-26), B4 (colores de cuña en el diseñador iguales a los de 3D),
B6 (diseñadores deshabilitados con motivo: RF-3), B2 (cada malla recalcula), B9 (deshacer en vez de
confirmar al borrar). Mejora sobre la referencia: la orden de puntos no obliga a empezar de nuevo si
se pican al revés (RF-11 dibuja el sentido antes de aceptar).

- [ ] La acción está en un menú y en el buscador de órdenes.
- [ ] Lo deshabilitado dice por qué.
- [ ] Los colores de cuñas y bulones coinciden con el resto de vistas.
- [ ] Cada número lleva su unidad.
- [ ] Cambiar un dato recalcula y redibuja.
- [ ] Las entradas numéricas seleccionan al entrar y validan en línea.
- [ ] Escape cierra solo la orden activa; todo se deshace.
- [ ] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro.

## Casos límite

- Malla con punto inicial igual al final: todo el contorno.
- Separación mayor que el tramo: un solo bulón.
- Bulón más corto que la altura de la cuña que corta: sin anclaje fuera (modo de rotura según
  OGR-CoreBlock).
- Bulón que corta dos cuñas: ver Dudas.
- Desfase fuera del plano mayor que la separación: se reduce al resto de dividir y se avisa.
- Presión de todo el perímetro con otra presión por tramo: solape, se rechaza.
- Pozo: el frente de techo y el de fondo en lugar de cercano y lejano.

## Fuera de alcance

- Tipos de bulón, capacidades y fórmulas (OGR-CoreBlock 008); normas y coeficientes parciales
  (OGR-CoreBlock 009).
- Cerchas, revestimientos de hormigón y curvas de convergencia-confinamiento.
- Variabilidad del sostenimiento (spec 012).

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Ejemplo del manual de teoría y Tutorial 03 reproducidos.
- Demostración manual de los dos diseñadores en túnel y en pozo, en los dos idiomas y los dos temas.

## Dudas abiertas

- [NECESITA ACLARACIÓN: longitud de anclaje mínima para la longitud propuesta de RF-9 (¿de la
  propiedad del bulón o un valor del proyecto, p. ej. 1 m?).]
- [NECESITA ACLARACIÓN: un bulón que atraviesa dos cuñas: ¿cuenta en las dos, o solo en la primera
  que corta desde la excavación?]
- [NECESITA ACLARACIÓN: la longitud a lo largo del eje en la que se repite la malla (RF-8) con túnel
  infinito: ¿la longitud z máxima de las cuñas?]
- [NECESITA ACLARACIÓN: ¿se pueden poner mallas de frente distintas en cada frente a la vez (sí en la
  referencia desde su versión 5.001)?]
