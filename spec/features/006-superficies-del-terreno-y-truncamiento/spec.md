# Spec 006 — Superficie del terreno y superficies y planos de truncamiento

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
| C-004 Poliedros convexos y teoría de bloques | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.1.0` o posterior |
| I-005 Cuñas de perímetro y de frente | este repositorio | **dura** | `005-cunas-de-perimetro-y-de-frente` está en `spec/completed/` y marcada en el roadmap («Hecho») |

La necesitan (dependencia dura): I-009.

Última reevaluación: ninguna todavía (se hace con `/sdd-clarify` antes del plan,
y otra vez si cambia alguna dependencia).

## Contexto y objetivo

Las cuñas máximas de la spec 005 suponen roca sin límite alrededor de la excavación. En un túnel
somero la cuña de techo puede llegar a la superficie del terreno, y en muchos casos el geotécnico
sabe que las juntas no pasan de cierta distancia (un contacto litológico, una zona alterada, la
longitud de la galería). El programa de referencia tiene cuatro límites (análisis de interfaz del
programa de referencia, `../Referencias/`, captura 014; su ayuda, «Boundary Surfaces»; Tutoriales 10
y 16): la **superficie del terreno** (polilínea en la sección que recorta las cuñas de perímetro, por
la que no pueden pasar los bulones y que puede ser línea piezométrica y cota del terreno para las
tensiones), la **superficie de truncamiento** (recorta las cuñas de perímetro pero los bulones la
atraviesan; sus caras no son juntas), los **planos de truncamiento de frente** (paralelos a la
sección, a una distancia de cada frente, recortan las cuñas de frente) y el **plano del terreno en el
techo de un pozo** (recorta la cuña de techo y no deja pasar el sostenimiento de frente). Esta spec
los define y fija cómo recortan las cuñas. El recorte de poliedros es de OGR-CoreBlock (spec 004).

## Usuarios / actores

- Geotécnico de túneles someros, emboquilles y pozos.
- Geotécnico que limita el tamaño de las cuñas por la geología conocida.

## Historias de usuario

- H1: Como geotécnico quiero dibujar o importar la superficie del terreno y que las cuñas no la
  atraviesen.
- H2: Como geotécnico quiero limitar las cuñas con una superficie por la que sí pasan los bulones.
- H3: Como geotécnico quiero limitar las cuñas de frente a una distancia del frente.
- H4: Como geotécnico de pozos quiero poner el terreno en el techo del pozo.
- H5: Como revisor quiero saber qué cuñas se han recortado y por qué.

## Requisitos funcionales (EARS)

**Superficie del terreno**

- **RF-1** (evento): CUANDO el usuario elija «Add Ground Surface»/«Añadir superficie del terreno», EL
  SISTEMA aceptará una polilínea abierta con las herramientas de dibujo, tabla e importación DXF de la
  spec 002.
- **RF-2** (ubicuo): EL SISTEMA extruirá la superficie del terreno a lo largo del eje, como la
  sección.
- **RF-3** (ubicuo): EL SISTEMA recortará cada cuña de perímetro por la superficie del terreno,
  quedándose con la parte del lado de la excavación.
- **RF-4** (no deseado): SI la superficie del terreno corta la sección o queda por debajo de alguna
  parte de ella, ENTONCES EL SISTEMA no la aceptará y marcará el cruce.
- **RF-5** (no deseado): SI la superficie no abarca en X toda la sección, ENTONCES EL SISTEMA avisará
  de que las cuñas que salgan por sus extremos no se recortan.
- **RF-6** (ubicuo): EL SISTEMA no dejará que un bulón atraviese la superficie del terreno: lo
  recortará en ella y lo dirá en los datos del bulón (spec 009).
- **RF-7** (ubicuo): EL SISTEMA ofrecerá la superficie del terreno como línea piezométrica (spec 007)
  y como cota del terreno de las tensiones gravitacionales (spec 008).
- **RF-8** (ubicuo): EL SISTEMA tendrá una sola superficie del terreno por proyecto.

**Superficie de truncamiento**

- **RF-9** (evento): CUANDO el usuario elija «Add Truncation Surface»/«Añadir superficie de
  truncamiento», EL SISTEMA aceptará una polilínea abierta o cerrada con las mismas herramientas.
- **RF-10** (ubicuo): EL SISTEMA recortará cada cuña de perímetro por la superficie de truncamiento,
  quedándose con la parte del lado de la excavación.
- **RF-11** (ubicuo): EL SISTEMA dejará que los bulones atraviesen la superficie de truncamiento, y
  su intersección con la cuña podrá caer en una cara de junta o en la cara de truncamiento.
- **RF-12** (ubicuo): EL SISTEMA no aplicará resistencia al corte, presión de agua ni tensiones a las
  caras de truncamiento, que no son juntas.
- **RF-13** (ubicuo): EL SISTEMA no considerará la rotura por corte de un bulón que salga de la cuña
  por una cara de truncamiento.

**Planos de truncamiento de frente**

- **RF-14** (evento): CUANDO el usuario elija «End Truncation Planes...»/«Planos de truncamiento de
  frente...», EL SISTEMA permitirá activar el plano del frente cercano, el del lejano o los dos, cada
  uno con su distancia al frente.
- **RF-15** (ubicuo): EL SISTEMA recortará cada cuña de frente por su plano de truncamiento, paralelo
  a la sección, con las reglas de RF-11 a RF-13.
- **RF-16** (no deseado): SI no hay sección o no se calculan cuñas de frente, ENTONCES EL SISTEMA
  dejará la orden deshabilitada con su motivo.

**Plano del terreno en el techo de un pozo**

- **RF-17** (estado): MIENTRAS el modo sea pozo, EL SISTEMA permitirá poner un plano del terreno en el
  techo del pozo, a una distancia dada del frente de techo.
- **RF-18** (ubicuo): EL SISTEMA recortará la cuña de techo por ese plano y no dejará que el
  sostenimiento de frente lo atraviese.
- **RF-19** (ubicuo): EL SISTEMA ofrecerá ese plano como superficie piezométrica del agua en pozo
  (spec 007).

**Efecto en las cuñas**

- **RF-20** (ubicuo): EL SISTEMA recalculará en una cuña recortada su volumen, peso, longitud z,
  altura y ángulo de vértice, áreas, trazas y persistencias de junta, y las fuerzas que dependen de
  ellos.
- **RF-21** (ubicuo): EL SISTEMA marcará en la lista, en las vistas y en el informe cada cuña
  recortada y la superficie o plano que la recorta.
- **RF-22** (estado): MIENTRAS una cuña esté recortada, EL SISTEMA la dibujará en 3D con sus caras de
  recorte en un estilo distinto de las de junta.
- **RF-23** (ubicuo): EL SISTEMA aplicará los recortes después del escalado (spec 010) y antes del
  equilibrio.

**Edición**

- **RF-24** (ubicuo): EL SISTEMA permitirá editar, mover (por desplazamiento, como en la spec 002),
  borrar y exportar a DXF 2D cada superficie, con deshacer.

## Requisitos no funcionales

- Validación analítica: una cuña de techo tetraédrica recortada por un plano horizontal a la mitad de
  su altura de vértice conserva 7/8 de su volumen y su altura de vértice pasa a la mitad (1e-12
  relativo); recortada en una fracción t de la altura desde la excavación, conserva 1 − (1 − t)³.
- Validación con la referencia: Tutorial 16 del programa de referencia (superficie de truncamiento a
  y = 321 sobre la sección del Tutorial 01: la cuña de techo [8] recortada) y Tutorial 10 (superficie
  del terreno de (25, 65) a (70, 65)): volumen, peso y FS de las cuñas recortadas a una unidad de la
  última cifra publicada [NECESITA ACLARACIÓN: los valores se leen al abrir sus ficheros en
  `../Referencias/Ejemplos/`; el análisis aún no los tiene].
- Rendimiento: añadir o mover una superficie recalcula y redibuja en menos de 400 ms.
- API: añadir, editar, borrar y consultar superficies y planos son operaciones de la API (spec 015).
- Idiomas EN/ES.

## UX

Guía de interfaz (`spec/constitution/guia-de-interfaz.md`): B6 (órdenes deshabilitadas con motivo:
RF-16), B10 (caras de recorte distinguibles en 3D: RF-22), B11 (recortar las cuñas las hace más
pequeñas y puede subir el FS si hay cohesión: se marca en el resultado, RF-21), B9 (deshacer).

- [ ] La acción está en un menú y en el buscador de órdenes.
- [ ] Lo deshabilitado dice por qué.
- [ ] Cada número lleva su unidad.
- [ ] Cambiar una superficie recalcula y redibuja.
- [ ] Escape cierra solo la orden activa; todo se deshace.
- [ ] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro.

## Casos límite

- Superficie del terreno que toca la sección en un punto (recubrimiento nulo).
- Superficie que recorta una cuña por completo (la cuña desaparece y se dice por qué).
- Superficie de truncamiento cerrada alrededor de la sección (anillo de roca sana).
- Superficie del terreno y de truncamiento a la vez: manda la que dé la cuña menor en cada punto.
- Plano de truncamiento de frente a distancia 0 (sin cuña de frente).
- Bulón que atraviesa la superficie de truncamiento y luego la del terreno.

## Fuera de alcance

- Superficies 3D no extruidas (topografía variable a lo largo del eje).
- Varias superficies del terreno o de truncamiento por proyecto (ver Dudas).
- El agua sobre las juntas (spec 007) y las tensiones (spec 008), que solo usan la superficie.

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Casos analíticos de recorte en verde; Tutoriales 10 y 16 reproducidos.
- Demostración manual de los cuatro límites en túnel y en pozo, en los dos idiomas.

## Dudas abiertas

- [NECESITA ACLARACIÓN: ¿una sola superficie de truncamiento o varias (p. ej. una a cada lado)?]
- [NECESITA ACLARACIÓN: ¿la superficie del terreno puede ser cerrada o solo una polilínea abierta por
  encima de la sección?]
- [NECESITA ACLARACIÓN: en pozo, ¿el plano del terreno se da por distancia al frente de techo o por
  cota?]
