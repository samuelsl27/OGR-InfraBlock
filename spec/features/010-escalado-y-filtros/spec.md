# Spec 010 — Escalado de cuñas y filtros de modos y de juntas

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
| C-013 Escalado de bloques | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.2.0` o posterior |
| I-005 Cuñas de perímetro y de frente | este repositorio | **dura** | `005-cunas-de-perimetro-y-de-frente` está en `spec/completed/` y marcada en el roadmap («Hecho») |

La necesitan (dependencia dura): ninguna todavía.

Última reevaluación: ninguna todavía (se hace con `/sdd-clarify` antes del plan,
y otra vez si cambia alguna dependencia).

## Contexto y objetivo

El programa calcula siempre la **cuña máxima** de cada código (spec 005), que suele ser mucho mayor
que las que se ven en obra porque las juntas no son infinitas. Ajustar el tamaño a lo observado
(trazas, persistencia, volumen) cambia mucho el sostenimiento necesario (Hoek, Kaiser y Bawden 1995).
El programa de referencia escala por tres vías: la longitud del túnel (spec 003), la continuidad de
cada junta (infinita, persistencia o longitud de traza) y el diálogo «Scale Wedges», que limita por
traza o persistencia de cada junta, volumen, peso, área expuesta, altura de vértice o longitud fuera
del plano, para todas las cuñas o para una; gana el parámetro que dé la cuña menor y la cuña escalada
se sitúa donde su volumen es máximo (análisis de interfaz del programa de referencia, `../Referencias/`,
capturas 046, 084, 085; su ayuda, «Scaling Wedges» y «Failure Mode Filter»; Tutorial 02). Tiene
además un **filtro de modos** (deslizar por cada par de juntas, por cada junta, infinitamente
estables, caer, levantarse) y un **filtro de códigos de junta** (000–111) que marcan como no válidas
las cuñas excluidas. El escalado de un poliedro es de OGR-CoreBlock (spec 013); aquí se decide qué
se escala, con qué límite y dónde queda la cuña en la excavación.

## Usuarios / actores

- Geotécnico que ajusta el tamaño de las cuñas al levantamiento de la excavación.
- Geotécnico que estudia un modo de rotura concreto o excluye cuñas que no se dan en obra.

## Historias de usuario

- H1: Como geotécnico quiero limitar las cuñas por la traza máxima observada de cada familia.
- H2: Como geotécnico quiero limitar una cuña concreta (la de techo) a un volumen.
- H3: Como geotécnico quiero saber qué cuñas se han escalado, cuánto y por qué parámetro.
- H4: Como geotécnico quiero excluir los modos o las cuñas que no me interesan y que eso se refleje
  en la probabilidad de rotura.

## Requisitos funcionales (EARS)

**Continuidad de junta**

- **RF-1** (ubicuo): EL SISTEMA dará a cada propiedad de junta una continuidad «Infinite»/
  «Infinita» (por defecto), «Persistence»/«Persistencia» o «Trace length»/«Longitud de traza», con su
  valor (5 m por defecto al elegirla).
- **RF-2** (estado): MIENTRAS una junta tenga continuidad finita, EL SISTEMA escalará cada cuña para
  que la persistencia de esa cara (mayor distancia entre dos puntos de la cara) o su traza sobre la
  excavación no supere el valor.

**Diálogo de escalado**

- **RF-3** (ubicuo): EL SISTEMA tendrá «Scale Wedges...»/«Escalar cuñas...» con, para cada parámetro,
  una casilla, su valor actual y el valor límite: longitud de traza de cada junta, persistencia de
  cada junta, volumen, peso, área expuesta, altura de vértice y longitud fuera del plano (z).
- **RF-4** (ubicuo): EL SISTEMA permitirá escalar «All wedges»/«Todas las cuñas» o una cuña elegida,
  guardando por separado los límites de cada una.
- **RF-5** (ubicuo): EL SISTEMA mostrará como valor actual, con «Todas», el máximo entre las cuñas y
  cuál lo tiene, y con una cuña, el suyo.
- **RF-6** (ubicuo): EL SISTEMA reducirá una cuña solo si algún parámetro suyo supera un límite, y la
  reducirá al tamaño que dé el límite más restrictivo entre los de «Todas», los suyos propios y la
  continuidad de sus juntas.
- **RF-7** (ubicuo): EL SISTEMA situará una cuña de perímetro escalada en la posición del perímetro
  donde su volumen sea máximo para el límite dado, dentro del alcance de la cuña sin escalar.
- **RF-8** (ubicuo): EL SISTEMA dará de cada cuña su parámetro de escala (de 0 a 1, razón de tamaño
  lineal frente a la cuña máxima) y el parámetro que la escaló, y marcará su número con «s» en las
  vistas («8s»).
- **RF-9** (evento): CUANDO el usuario pulse «Maximize»/«Maximizar», EL SISTEMA quitará todos los
  límites de todas las cuñas, con deshacer.
- **RF-10** (evento): CUANDO el usuario pida escalar desde el menú contextual de una cuña en una
  vista, EL SISTEMA abrirá el diálogo con esa cuña elegida.
- **RF-11** (ubicuo): EL SISTEMA recalculará con «Apply»/«Aplicar» sin cerrar el diálogo.

**Filtro de modos y de códigos**

- **RF-12** (ubicuo): EL SISTEMA tendrá «Failure Mode Filter...»/«Filtro de modos...» con una casilla
  por modo: deslizar por las juntas 1 y 2, 1 y 3, 2 y 3; deslizar solo por la junta 1, 2 o 3;
  infinitamente estable; caer; levantarse (todas marcadas por defecto).
- **RF-13** (ubicuo): EL SISTEMA tendrá en el mismo diálogo una casilla por código de juntas, de 000
  (cuña 1) a 111 (cuña 8), todas marcadas por defecto.
- **RF-14** (estado): MIENTRAS un filtro esté activo, EL SISTEMA marcará como no válidas las cuñas de
  modo o código excluido, las mostrará en gris con el motivo y lo dirá en la barra de estado.
- **RF-15** (ubicuo): EL SISTEMA aplicará los filtros a la lista de cuñas, las vistas, el informe, el
  analizador de combinaciones (spec 004), el probabilístico (spec 012) y el barrido de orientaciones
  (spec 013).
- **RF-16** (ubicuo): EL SISTEMA aplicará el tamaño mínimo de cuña de la spec 003 después del escalado.

## Requisitos no funcionales

- Validación analítica (con OGR-CoreBlock 013): una cuña tetraédrica escalada a la mitad por la traza
  de una junta tiene trazas, persistencias y altura de vértice ×0.5, áreas ×0.25 y volumen y peso
  ×0.125 (1e-12 relativo); su parámetro de escala es 0.5.
- Validación analítica del FS: escalar una cuña sin sostener cuyas juntas solo tienen fricción no
  cambia su FS; con cohesión, el FS sube al reducirla (Tutorial 02, apartado de FS y escalado).
- Validación con la referencia: Tutorial 02 (longitud 10 m; persistencia 5 m de J1; traza 3 m de J3;
  límites de traza de J2 de 4, 2.8 y 2 m): qué parámetro escala cada cuña («Scaled By») y sus valores,
  a una unidad de la última cifra publicada [NECESITA ACLARACIÓN: valores por leer de su fichero].
- Valores actuales del Tutorial 01 (captura 084): trazas máximas 16.9536, 17.237, 19.3129 m,
  persistencias 14.2462, 17.237, 18.6909 m, volumen 89.0237 m³, área expuesta 70.3921 m², altura de
  vértice 4.99724 m, longitud fuera del plano 15.7288 m (a 1e-3 relativo).
- Rendimiento: aplicar un límite a todas las cuñas recalcula en menos de 400 ms.
- API: límites de escalado y filtros son datos de la API (spec 015). Idiomas EN/ES.

## UX

Guía de interfaz (`spec/constitution/guia-de-interfaz.md`): B6 (cuñas filtradas en gris con su
motivo: RF-14), B4 (la cuña escalada conserva su color, con «s»), B11 (escalar con cohesión sube el
FS: se marca en el resultado), B9 (Maximizar se deshace).

- [ ] La acción está en un menú y en el buscador de órdenes.
- [ ] Lo deshabilitado o filtrado dice por qué.
- [ ] Cada número lleva su unidad.
- [ ] Cambiar un dato recalcula y redibuja.
- [ ] Las entradas numéricas seleccionan al entrar y validan en línea.
- [ ] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro.

## Casos límite

- Límite mayor que el valor actual: no escala.
- Límite 0 o negativo: se rechaza en línea.
- Filtro que excluye todas las cuñas: la lista queda vacía y dice por qué; el FS mínimo es «—».
- Escalado de una cuña recortada por una superficie (spec 006): se escala la cuña sin recortar y se
  recorta después.
- Cuña de frente escalada por longitud fuera del plano: no aplica (z = 0); la casilla se deshabilita
  con su motivo.

## Fuera de alcance

- El algoritmo de escalado del poliedro (OGR-CoreBlock 013).
- Escalado dependiente de la posición en el probabilístico (spec 012).

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Casos analíticos, valores actuales del Tutorial 01 y Tutorial 02 reproducidos.
- Demostración manual de escalado y filtros en los dos idiomas.

## Recibido de la spec 005 (reevaluación del 2026-12-08)

- **La longitud finita del túnel** (spec 003, RF-12 y RF-13; antiguo RF-6 de la 005): limitar la longitud
  z de cada cuña a la del túnel es escalarla, y la hace esta spec con el resto del escalado y su regla de
  posición (RF-7), con `calculation.length_limit` de la 003 (el `extent_limit` de `scale_block`, en la
  dirección Z). Decisión de la propietaria del 2026-12-08: hasta esta spec, la casilla de longitud no
  mueve ningún número y la 005 da siempre la cuña máxima.
- El parámetro de escala y el parámetro que la escala de cada cuña (antes en el RF-10 de la 005) son de
  esta spec (RF-8); el filtro de modos y códigos invalida las cuñas de la 005 con su motivo (RF-14).
- La longitud z de una cuña de perímetro es la extensión a lo largo del eje de su **cara expuesta** (005,
  RF-10): es la que limita la longitud fuera del plano.
- La cuña de la 005 se rehace con su vértice y su región 2D (`apex`, `outline` del resultado «wedges»).

## Dudas abiertas

- [NECESITA ACLARACIÓN: ¿el parámetro de escala es razón lineal o de volumen? La ayuda solo dice «de 0
  a 1».]
- [NECESITA ACLARACIÓN: posición de la cuña escalada (RF-7): «volumen máximo» necesita un proceso
  iterativo; ¿basta con buscar sobre el contorno con un paso fijo?]
- [NECESITA ACLARACIÓN: ¿la continuidad de junta va en la propiedad de junta (como en la referencia)
  o en la junta?]
