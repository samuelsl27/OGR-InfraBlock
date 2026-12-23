# Spec 010 — Escalado de cuñas y filtros de modos y de juntas

> Estado: aprobada (2026-12-09) tras la reevaluación. La propietaria pidió reevaluarla contra el código, la
> bibliografía y la documentación, y seguir con plan, tareas e implementación hasta completarla. Las tres dudas
> abiertas se cierran con la evidencia de la referencia en «Decisiones de la reevaluación» (1 a 30), para su
> revisión.
>
> **Hecha (2026-12-09).** Validada con 754 tests en verde (`tasks.md`, «Validación»); la propietaria confirmó C-013
> con la `v0.1.2`, dio por buenas las decisiones de la reevaluación (1 a 30) y las capturas, y la cerró.
>
> **Cambio del 2026-12-18** (tras cerrarla, a petición de la propietaria): defecto de la Revisión 01, del lado inseguro.
> En una cara curva la cuña escalada podía quedarse por debajo de la mayor que cumple los límites (hasta un 18 % en
> casos al azar), porque la búsqueda solo afinaba alrededor del mejor de sus 13 centros (R01-36; decisión 31, que cambia
> la decisión 4 y el requisito de rendimiento). Tareas T11 a T16.
>
> **Cambio del 2026-12-21** (tras cerrarla, a petición de la propietaria): mejora de la Revisión 01 (R01-06). Una cuña
> escalada con la huella en un tramo recto de una cara curva se quedaba donde el ruido de la búsqueda la dejaba: va al
> medio del tramo; y toda cuña escalada dice dónde más cabe igual (decisión 32, que completa la decisión 4; tareas T17
> a T19).
>
> **Cambio del 2026-12-22** (tras cerrarla, a petición de la propietaria): R01-11 de la Revisión 01. Un límite sin
> marcar y sin valor propio de «Scale Wedges» enseña el valor actual, no 0 (decisión 33, tarea T20).
>
> **Precisión del 2026-12-23** (R01-32 de la Revisión 01): por qué hay un solo método de escalado (decisión 6). Sin cambio
> de código ni de requisitos.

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
| C-013 Escalado de bloques | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta fijada trae su código (ver abajo) |
| I-005 Cuñas de perímetro y de frente | este repositorio | **dura** | `005-cunas-de-perimetro-y-de-frente` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-006 Superficie del terreno y superficies y planos de truncamiento | este repositorio | **dura** (añadida en la reevaluación: la cuña se escala sin recortar y se recorta después, con las funciones de la 006) | `006-superficies-del-terreno-y-truncamiento` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-009 Sostenimiento | este repositorio | blanda (ya está: los bulones, la gunita y la presión actúan sobre la cuña escalada sin cambio) | `009-sostenimiento-de-perimetro-y-frentes` en `spec/completed/` |
| I-011 Vistas | este repositorio | blanda (RF-8, RF-10, RF-14) | la 011 trae las vistas 3D: allí la cuña escalada lleva su «s», el menú contextual de una cuña abre el escalado y las cuñas filtradas se ven en gris |
| I-012 Probabilístico, I-013 Orientación del túnel | este repositorio | blandas (RF-15) | calculan con `compute_wedges`, que ya escala y filtra |
| I-014 Informe | este repositorio | blanda (RF-15) | el informe repite los límites, los filtros y el parámetro de escala que esta spec deja en el modelo y en el resultado |

Comprobada el 2026-12-09: C-013 está «Hecho» (2026-12-07) en el roadmap de OGR-CoreBlock, cuya columna «Versión»
la pone en la 0.2.0; su código (`geometry.block_measures`, `scaled_half_spaces`, `scale_block`, `ScaleParameter`)
viene ya en la etiqueta fijada `v0.1.2` (el `.venv` lo importa; el `CHANGELOG.md` de OGR-CoreBlock lo publica antes
de la `v0.1.2`). Se usa con la `v0.1.2` por la misma decisión de la propietaria del 2026-12-08 para las specs 003,
004 y 007, confirmada para la 009 el 2026-12-09 (regla 10, punto 2: el código de la dependencia está en la etiqueta
fijada aunque la columna diga una versión posterior); **confirmado por la propietaria para esta spec el
2026-12-09**. I-005, I-006 e I-009
están en `spec/completed/` y el roadmap las marca «Hecho». El mapa del roadmap de Block (fila I-010: C-013; I-005)
coincide con esta tabla salvo I-006, que la reevaluación añade (decisión 20).

La necesitan (dependencia dura): ninguna todavía (blanda: 011, 012, 013, 014, 015).

Última reevaluación: 2026-12-09 (`/sdd-clarify`), contra las specs 001 a 009 terminadas y su código (la cuña máxima
de perímetro de cada código con su vértice y su región en la sección —`perimeter.region`, `Region`—, la de frente
con su triángulo en la cara —`ends.largest_triangle`, `Triangle`—, la cuña como bloque de OGR-CoreBlock con sus
semiespacios `JOINT`, `FREE`, `PARTITION` y `CLIP` —`solid.py`— y sus medidas —traza total a lo largo de la
excavación, persistencia, volumen, área expuesta, longitud z de la cara expuesta—, la altura de vértice en la
sección —`perimeter.apex_height`—, el recorte por superficies y planos —`truncation.py`—, `compute_wedges` y su lote
de equilibrio, el agua, las tensiones y el sostenimiento sobre `_Shape`, el tamaño mínimo y la longitud del túnel de
la 003 —`length_limit`, que hasta hoy no mueve nada—, la propiedad de junta con su agua y su página en el editor
común —`WaterPage`—, el formato 9, la API, el panel, «Wedge Information» y los diseñadores con el contorno y el
número de cada cuña), OGR-CoreBlock `v0.1.2` (`block`, `block_measures`, `scaled_half_spaces`, `scale_block`,
`ScaleParameter`, `trace_lengths`, `extent`; `ui.editors.JointPropertiesEditor.add_page`), las specs 011 a 015 en
borrador, la ayuda del programa de referencia («Scaling Wedges Overview», «Tunnel Length», «Joint Structure
Continuity» —las dos páginas—, «Scale Wedges», «Failure Mode Filter», «Wedge Information»), su Tutorial 02 con sus
imágenes y sus dos ficheros de ejemplo (el inicial y el terminado) y el análisis de su interfaz (capturas 084 y 085,
`_notas_sesion.md`), todo en `../Referencias/`. Un prototipo del 2026-12-09 con las funciones de OGR-CoreBlock
reproduce el «Scaled By» y los pesos del Tutorial 02 (decisiones 4 y 5).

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
se escala, con qué límite, con qué medidas y dónde queda la cuña en la excavación.

## Usuarios / actores

- Geotécnico que ajusta el tamaño de las cuñas al levantamiento de la excavación.
- Geotécnico que estudia un modo de rotura concreto o excluye cuñas que no se dan en obra.
- Agente o script que fija límites y filtros por la API (spec 015).

## Historias de usuario

- H1: Como geotécnico quiero limitar las cuñas por la traza máxima observada de cada familia.
- H2: Como geotécnico quiero limitar una cuña concreta (la de techo) a un volumen.
- H3: Como geotécnico quiero saber qué cuñas se han escalado, cuánto y por qué parámetro.
- H4: Como geotécnico quiero excluir los modos o las cuñas que no me interesan y que eso se refleje
  en la cuña crítica y, cuando llegue, en la probabilidad de rotura.

## Requisitos funcionales (EARS)

**Continuidad de junta**

- **RF-1** (ubicuo): EL SISTEMA dará a cada propiedad de junta una continuidad «Infinite»/«Infinita» (por
  defecto), «Persistence»/«Persistencia» o «Trace Length»/«Longitud de traza», con su valor (5 m por defecto),
  en una página «Joint Structure»/«Estructura de la junta» del editor de propiedades de «Input Data»
  (decisión 9).
- **RF-2** (estado): MIENTRAS una junta tenga continuidad finita, EL SISTEMA escalará cada cuña para
  que la persistencia de su cara (mayor distancia entre dos puntos de la cara) o su traza total sobre la
  excavación no supere el valor (decisión 10).

**Diálogo de escalado**

- **RF-3** (ubicuo): EL SISTEMA tendrá «Scale Wedges...»/«Escalar cuñas...» (menú «Analysis») con, para cada
  parámetro, una casilla, su valor actual y el valor límite: longitud de traza de cada junta, persistencia de
  cada junta, volumen, peso, área expuesta, altura de vértice y longitud fuera del plano (z), cada uno en las
  unidades del proyecto.
- **RF-4** (ubicuo): EL SISTEMA permitirá escalar «All Wedges»/«Todas las cuñas» o una cuña elegida (1 a 10),
  guardando por separado los límites de cada una, también los que no están marcados (decisión 13).
- **RF-5** (ubicuo): EL SISTEMA mostrará como valor actual, con «Todas», el máximo entre las cuñas formadas
  y cuál lo tiene, y con una cuña, el suyo: los datos de la cuña tal como está calculada (decisión 14).
- **RF-6** (ubicuo): EL SISTEMA reducirá una cuña solo si algún parámetro suyo supera un límite, y la
  reducirá al tamaño que dé el límite más restrictivo entre los de «Todas», los suyos propios, la
  continuidad de sus juntas y, para una cuña de perímetro, la longitud del túnel (decisión 11).
- **RF-7** (ubicuo): EL SISTEMA situará una cuña de perímetro escalada en la posición del perímetro
  donde su volumen sea máximo para el límite dado, dentro del alcance de la cuña sin escalar; una cuña
  que descansa en una sola cara plana de la excavación, y una cuña de frente, quedarán centradas en ella
  (decisiones 4 y 5).
- **RF-8** (ubicuo): EL SISTEMA dará de cada cuña su parámetro de escala (de 0 a 1, razón de tamaño
  lineal frente a la cuña máxima; 1 sin escalar) y el parámetro que la escaló («Scaled By»/«Escalada por»:
  la traza o la persistencia de una junta con su número y orientación, el volumen, el peso, el área
  expuesta, la altura de vértice, la longitud fuera del plano o la longitud del túnel), y marcará su
  número con «s» en el panel, en «Wedge Information» y en los diseñadores («Roof [8s]»).
- **RF-9** (evento): CUANDO el usuario pulse «Maximize»/«Maximizar», EL SISTEMA quitará todos los
  límites del diálogo, de todas las cuñas y de «Todas», en un paso que se deshace; la continuidad de las
  juntas y la longitud del túnel seguirán (decisión 15).
- **RF-10** (evento): CUANDO el usuario pida escalar desde el menú contextual de una cuña en el panel de
  las cuñas o en un diseñador, EL SISTEMA abrirá el diálogo con esa cuña elegida (las vistas 3D, con la
  spec 011).
- **RF-11** (ubicuo): EL SISTEMA recalculará con «Apply»/«Aplicar» sin cerrar el diálogo; «OK» aplica y
  cierra; el diálogo no es modal.

**Filtro de modos y de códigos**

- **RF-12** (ubicuo): EL SISTEMA tendrá «Failure Mode Filter...»/«Filtro de modos de rotura...» (menú
  «Analysis») con una casilla «Apply Failure Mode Filter»/«Aplicar el filtro de modos» y una casilla por modo:
  deslizar por las juntas 1 y 2, 1 y 3, 2 y 3; deslizar solo por la junta 1, 2 o 3; infinitamente estable;
  caer; levantarse (todas marcadas por defecto). Las juntas 1, 2 y 3 son las de la combinación, en su orden.
- **RF-13** (ubicuo): EL SISTEMA tendrá en el mismo diálogo una casilla «Apply Joint Code Filter»/«Aplicar el
  filtro de códigos» y una casilla por código de juntas, de 000 (cuña 1) a 111 (cuña 8), todas marcadas por
  defecto; el filtro de códigos actúa sobre las cuñas de perímetro (decisión 17).
- **RF-14** (estado): MIENTRAS un filtro esté aplicado, EL SISTEMA marcará como no válidas las cuñas de
  modo o código excluido, con sus datos, las mostrará en gris con el motivo en el panel y en los
  diseñadores y dirá en la barra de estado cuántas excluye.
- **RF-15** (ubicuo): EL SISTEMA aplicará los filtros a la lista de cuñas, a la cuña crítica, a los datos
  por tramo, a los diseñadores, al analizador de combinaciones (spec 005) y a todo lo que calcule con
  `compute_wedges` (el probabilístico de la 012, el barrido de la 013 y el informe de la 014, cuando
  lleguen).
- **RF-16** (ubicuo): EL SISTEMA aplicará el tamaño mínimo de cuña de la spec 003 después del escalado.

**Datos y API**

- **RF-17** (ubicuo): EL SISTEMA guardará la continuidad, los límites y los filtros en el proyecto (formato
  10; un fichero de la versión 9 abre con la continuidad infinita, sin límites y sin filtros) y los dará y
  tomará por la API, cada cambio en un paso que se deshace (decisión 23).

## Requisitos no funcionales

- Validación analítica (con OGR-CoreBlock 013): una cuña tetraédrica en una cara plana escalada a la mitad
  por la traza de una junta tiene trazas, persistencias y altura de vértice ×0,5, áreas ×0,25 y volumen y peso
  ×0,125 (1e-12 relativo); su parámetro de escala es 0,5. Lo mismo para una cuña de frente.
- Validación analítica del FS: escalar una cuña sin sostener cuyas juntas solo tienen fricción no
  cambia su FS (1e-9); con cohesión, el FS sube al reducirla (Tutorial 02, apartado de FS y escalado).
- Validación con la referencia, Tutorial 02 (su fichero terminado: túnel 125/15, longitud 10 m, J1 70/036,
  J2 85/144, J3 47/264, c 0,1 MPa y φ 30° en las tres, persistencia 5 m de J1, traza 3 m de J3; luego trazas
  de 4 m de J1 y 2,8 m de J2 para todas y 2 m de J2 para la de techo): qué parámetro escala cada cuña («Scaled
  By») en cada paso, como sus imágenes; los pesos a 1 % y media unidad de su última cifra, y los FS a 1 % (la
  referencia converge al 1 % del volumen: decisión 6); la de suelo, en una cara plana, reproduce los valores actuales de su diálogo con
  el límite que la referencia alcanzó (3,00994 m: volumen 2,17879 m³, peso 0,0588274 MN, altura de vértice
  1,86393 m) a 1e-4.
- Valores actuales del Tutorial 01 (captura 084): trazas máximas 16,9536, 17,237, 19,3129 m,
  persistencias 14,2462, 17,237, 18,6909 m, volumen 89,0237 m³, peso 2,40364 MN, área expuesta 70,3921 m², altura
  de vértice 4,99724 m, longitud fuera del plano 15,7288 m (a 1e-5 relativo; la persistencia de J1, de una cuña de
  frente, a 1e-4: la 005, decisión 6).
- Rendimiento: escalar todas las cuñas del Tutorial 01 por la traza de una junta y recalcular, en menos de
  1000 ms (600 hasta el cambio del 2026-12-18: decisión 31); una cuña en una cara plana o de frente añade menos de 10 ms
  (decisión 24).
- API: continuidad, límites y filtros son datos de la API (spec 015). Idiomas EN/ES.

## UX

Guía de interfaz (`spec/constitution/guia-de-interfaz.md`): B6 (cuñas filtradas en gris con su
motivo: RF-14; la casilla de longitud fuera del plano de una cuña de frente, deshabilitada con su
motivo), B4 (la cuña escalada conserva su color, con «s»), B11 (escalar con cohesión sube el
FS: se marca en el resultado), B9 (Maximizar se deshace), B12 (cada valor con su unidad).

- [x] La acción está en un menú y en el buscador de órdenes.
- [x] Lo deshabilitado o filtrado dice por qué.
- [x] Cada número lleva su unidad.
- [x] Cambiar un dato recalcula y redibuja.
- [x] Las entradas numéricas seleccionan al entrar y validan en línea.
- [x] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro.

## Casos límite

- Límite mayor que el valor actual: no escala.
- Límite 0 o negativo: se rechaza en línea (y en la API, por su ruta).
- Filtro que excluye todas las cuñas: la lista las da todas en gris con su motivo; no hay cuña crítica y
  la barra de estado lo dice.
- Escalado de una cuña recortada por una superficie (spec 006): se escala la cuña sin recortar y se
  recorta después.
- Cuña de frente con un límite de longitud fuera del plano: no aplica (su longitud z es 0); con ella elegida,
  la casilla se deshabilita con su motivo.
- Límite de volumen o de peso en una cuña de perímetro de cara curva: todas las posiciones dan el mismo
  volumen; queda la más cercana al centro de su tramo (decisión 4).
- Junta que no corta la excavación (traza 0): su límite de traza no la escala nunca.
- Combinación de juntas cambiada: los límites de una cuña van con su número (decisión 18).

## Fuera de alcance

- El algoritmo de escalado del poliedro (OGR-CoreBlock 013).
- Escalado dependiente de la posición en el probabilístico (spec 012); la continuidad como variable
  aleatoria (spec 012).
- La «s» y el menú contextual en las vistas 3D (spec 011).

## Criterios de finalización

- [x] Todos los RF con su test en verde y la suite entera en verde.
- [x] Casos analíticos, valores actuales del Tutorial 01 y Tutorial 02 reproducidos.
- [x] Demostración de escalado y filtros en los dos idiomas (capturas offscreen; la manual, con la propietaria).

## Recibido de la spec 005 (reevaluación del 2026-12-08)

- **La longitud finita del túnel** (spec 003, RF-12 y RF-13; antiguo RF-6 de la 005): limitar la longitud
  z de cada cuña a la del túnel es escalarla, y la hace esta spec con el resto del escalado y su regla de
  posición (RF-7), con `calculation.length_limit` de la 003 (el `extent_limit` de `scale_block`, en la
  dirección Z). Decisión de la propietaria del 2026-12-08: hasta esta spec, la casilla de longitud no
  mueve ningún número y la 005 da siempre la cuña máxima. Ahora la mueve (RF-6, decisión 11).
- El parámetro de escala y el parámetro que la escala de cada cuña (antes en el RF-10 de la 005) son de
  esta spec (RF-8); el filtro de modos y códigos invalida las cuñas de la 005 con su motivo (RF-14).
- La longitud z de una cuña de perímetro es la extensión a lo largo del eje de su **cara expuesta** (005,
  RF-10): es la que limita la longitud fuera del plano.
- La cuña de la 005 se rehace con su vértice y su región 2D (`apex`, `outline` del resultado «wedges»):
  la escalada también (decisión 7).

## Decisiones de la reevaluación

[PROPUESTO 2026-12-09 en la reevaluación, con su evidencia; la propietaria pidió adaptar la spec y seguir. Para su
revisión.]

**Qué es escalar y dónde queda la cuña**

1. **El parámetro de escala es lineal (era duda abierta).** La ayuda solo dice «de 0 a 1» y «el tamaño de la cuña
   escalada relativo al máximo». OGR-CoreBlock 013 ya decidió que es el factor lineal s de la homotecia (el del
   tutorial de tamaño de cuña del programa de cuñas en taludes: «todas las dimensiones lineales se escalan por el
   mismo factor»), y el Tutorial 02 lo confirma en lo que se puede medir: la cuña de suelo, en una cara plana,
   limitada a 5 m de persistencia de J1 (máxima 6,950 m: s = 0,7194) da en la referencia persistencias 5,37 y
   5,62 m y peso 0,383 MN, y la homotecia da 5,362, 5,614 m y 0,382 MN. **[SIN FUENTE]** para el número que muestra
   la referencia: ninguna imagen ni captura enseña su «Scaling Parameter».
2. **Una cuña escalada de perímetro es la cuña de otro vértice.** Escalar respecto a un centro c (OGR-CoreBlock 013,
   `scaled_half_spaces`, moviendo solo las juntas) lleva el vértice p a q = c + s (p − c); la cuña escalada es la
   pirámide de juntas de vértice q cortada por la región de la cuña máxima extruida, que es la cuña de vértice q
   (su región, la de la máxima dentro del cono de q). Con c en la cara expuesta y la cara plana, es la homotecia.
   Con la cara curva (una bóveda) no lo es, y sus medidas no crecen como sᵏ.
3. **Las medidas de los límites son las de la cuña (005), no las de `block_measures`.** La altura de vértice del
   túnel es la distancia, en la sección, del vértice al contorno (005 RF-12: 4,99724 m en la cuña de suelo del
   Tutorial 01, el valor de la captura 084); la de OGR-CoreBlock 013 es la mayor distancia de un vértice al plano
   más cercano de una cara libre (4,4198 m para la misma cuña). La longitud fuera del plano es la de la cara
   expuesta (005 RF-10); la de OGR-CoreBlock es la de todos los vértices (iguales en los Tutoriales 01 y 02, no
   siempre). Trazas (la suma sobre la excavación, `trace="total"`), persistencias, volumen, peso (γ·V) y área
   expuesta coinciden. Por eso:
   - en una cuña homotética (de perímetro en una cara plana, y toda cuña de frente) se usa `scale_block` de
     OGR-CoreBlock con un centro en su cara, y los límites de altura de vértice y de longitud z se le dan
     multiplicados por la razón entre su medida y la del túnel (en la homotecia las dos crecen como s: el factor
     es el mismo, exacto);
   - en una cuña de cara curva el programa busca s con las funciones de OGR-CoreBlock (`scaled_half_spaces`,
     `block`, `trace_lengths`) y sus propias medidas: para cada centro, el mayor s que cumple todos los límites,
     por una regla falsa con bisección (Illinois) en log s, a 1e-9. No se pide nada a OGR-CoreBlock: la altura de
     vértice en la sección es propia del túnel. `scale_block` en una cara curva daría además el factor de otra
     altura de vértice, y tarda ~150 ms por cuña (62 evaluaciones por la bisección).
4. **Posición de la cuña escalada (era duda abierta).** La ayuda («What Determines the Position of the Scaled
   Wedges?») dice que, en una cuña de perímetro, un proceso iterativo busca la de volumen máximo para el valor
   dado, y el Tutorial 02 que, en una cuña sobre una sola cara plana, «la búsqueda no aplica y la cuña escalada
   queda aproximadamente centrada en la cara». Aquí:
   - **cara plana** (la región de la cuña máxima es un triángulo: vértice y los dos extremos de una sola cara
     tras juntar los tramos alineados): centro c en el punto medio de su cara en la sección (todas las
     posiciones dan la misma cuña);
   - **cara curva**: los centros c recorren la cara de la cuña máxima en la sección, de A a B; para cada uno, el
     mayor s que cumple los límites (decisión 3) y su volumen; se toma el mayor volumen: una rejilla de 13 centros
     y tres refinamientos de 5 en el intervalo del mejor. Entre volúmenes iguales a 1e-6, el centro más cercano al
     medio de la cara (así un límite de volumen, que da el mismo volumen en todas las posiciones, deja la cuña
     centrada). El volumen a lo largo de la cara es una sierra (cada pico, donde la cuña pasa un vértice de la
     sección): la rejilla de 13 y tres refinamientos de 5 entre los vecinos del mejor lo dan a 0,3 % del de una
     rejilla de 81. No es la búsqueda de la referencia, que no se publica: es la regla que dice su ayuda.
   - **cuña de frente**: su cara es plana: centro en el baricentro del triángulo de la cara.
   Evidencia (Tutorial 02 con la traza de 3 m de J3): la de techo, de cara curva, queda en 2,01 m³ = 0,0544 MN
   (referencia 0,054 MN); las de pared, 0,457 m³ = 0,0123 MN las dos (referencia 0,012 MN las dos, con las mismas
   persistencias 2,65/2,02/3,00 m —2,66/2,02/3,01 en la referencia—: son la misma cuña, una vez escalada, sobre cada
   pared). Los FS de los pasos 1 y 2 quedan a 0,3 % de los de sus imágenes (9,376 frente a 9,354; 17,503 frente a
   17,447) y la cuña de frente cercana del paso 2 da el mismo FS, 289,024.
5. **Lo que hay de la referencia para validar.** Su fichero terminado del Tutorial 02 trae la longitud de 10 m, la
   persistencia de J1, la traza de J3, los límites de traza de J1 y J2 para todas y el de J2 para la de techo
   (cuña 8; en el fichero, la cuña n es la posición n de una lista de 10); sus imágenes dan el «Scaled By», el
   peso y el FS de cada cuña en dos pasos, y los valores actuales del diálogo en dos. Con eso se validan «Scaled
   By» y pesos (RNF).
6. **Anomalía de la referencia (regla 6): no llega al límite.** Sus cuñas escaladas pasan el límite: la traza de
   J3 queda en 3,00994 m para un límite de 3 (captura del diálogo del tutorial), la de J2 en 2,80928 para 2,8 y la
   persistencia de J1 en 5,01 para 5. Las tres dan (1,0033)³ ≈ 1,0099: su iteración para cuando el volumen está a
   un 1 % del que da el límite. Aquí la cuña cumple el límite (a 1e-9). Por eso sus pesos se comparan a 1 % y la
   cuña de suelo, plana, con el límite que ella alcanzó (3,00994): volumen 2,17879 m³, homotético.
   **Precisión del 2026-12-23** (R01-32 de la Revisión 01; ningún cambio de código): eso vale para uno de sus dos métodos de
   escalado. En 52 cuñas de perímetro con ocho límites distintos pasa el límite un 0,95 % como mucho; con el otro, hasta un
   14,4 %, y sus cuñas nunca salen menores. En las de frente los dos métodos lo cumplen. Aquí las 52 cumplen el límite a 1e-13. El
   segundo método no se ofrece: no respeta el valor que el usuario escribe.
7. **La región de la cuña escalada.** Se construye como la de la máxima (005, `perimeter.region`), desde su vértice q:
   los dos lados del cono van de q a los primeros puntos A′ y B′ donde tocan la sección, y la cadena de la sección
   entre ellos que mira a q la cierra (`perimeter.region_from_apex`). En una sección con huecos (la solera escalonada
   del Tutorial 01), la roca de un hueco más allá de la abertura vista desde q no es de la cuña escalada (recortar la
   región de la máxima por el cono dejaría una astilla suelta). El panel, los diseñadores, el nombre (por su
   centroide), los tramos que ocupa, el recorte de la 006, los bulones de la 009 y el agua de la 007 la toman igual
   que la de una cuña máxima. Una cuña de frente escalada es su triángulo escalado respecto al baricentro. El nombre
   puede cambiar: en el Tutorial 02, la cuña 5 escalada por la traza de J3 queda centrada en su pared («Lower Left»);
   la referencia la llama «Upper Left» (la sitúa más arriba en la misma pared, con el mismo peso).
8. **Anomalía de la referencia (regla 6): el texto del Tutorial 02 dice c = 0.** Dice que las tres juntas «tienen
   φ = 30°, c = 0» y que por eso el FS no cambia al escalar, pero su fichero trae c = 0,1 MPa en las tres, y sus
   imágenes dan FS que cambian (de 9,354 a 17,447 en la cuña 4). Se valida con el fichero.

**Continuidad de junta**

9. **La continuidad va en la propiedad de junta (era duda abierta).** Así la guarda el programa de referencia (en
   cada propiedad: tipo de continuidad y valor; la ayuda, «Joint Properties tab»), y la 007 ya puso el agua allí.
   Una página nueva del editor común (`add_page`, como `WaterPage`), «Joint Structure», con el tipo y el valor.
10. **Qué mide cada continuidad.** «Persistence»: «la mayor longitud de la junta medida en cualquier dirección sobre
    el plano de deslizamiento de una cuña» = la persistencia de su cara. «Trace Length»: «la traza expuesta de la
    junta medida en la cara del contorno» = la traza total sobre la excavación (la de la 005). Es el límite de traza
    o persistencia de esa junta para todas las cuñas, junto con los del diálogo (gana el menor).
11. **La longitud del túnel escala (cumple el RF-12/13 de la 003).** Con la casilla marcada, la longitud z de una
    cuña de perímetro no pasa la del túnel: un límite más, con su propio nombre en «Escalada por» («Tunnel
    Length»/«Longitud del túnel»). A las de frente no les afecta (su longitud z es 0).
12. **Orden de los empates.** Si dos límites dan el mismo s, gobierna el primero en el orden de OGR-CoreBlock 013
    (`ScaleParameter`: traza, persistencia —por junta—, volumen, peso, área expuesta, altura de vértice, longitud
    z), y la longitud del túnel después.

**Diálogo**

13. **Lo que guarda el diálogo.** Cada límite es {marcado, valor}: el valor queda aunque se desmarque («the dialog
    will remember the scaling values»), como la longitud del túnel en la 003; en el fichero de la referencia, cada
    límite tiene «scaled value» e «is scaled». Al marcar una casilla sin valor, toma el valor actual.
14. **Valores actuales.** Son los datos de la cuña tal como está calculada (ya escalada y recortada), como enseña la
    captura del tutorial (con la traza de J3 ya en 3,00994). Con «Todas», el máximo entre las cuñas formadas
    (válidas o no) y su número. La de frente, en la longitud fuera del plano, «—».
15. **«Maximize».** Desmarca todos los límites del diálogo (de «Todas» y de cada cuña) en un paso «Maximize
    wedges»; los valores quedan. La continuidad y la longitud del túnel no cambian («it will not clear the
    Persistence and Trace Length values entered in the Input Data dialog»).
16. **Menú contextual (RF-10).** En el panel de las cuñas y en los dos diseñadores, «Scale Wedge [n]...» sobre una
    cuña; las vistas 3D llegan con la 011.

**Filtros**

17. **El filtro de códigos, a las de perímetro (era sin fuente).** La referencia escribe «Allow Joint Code 000
    (Wedge #1)» … «111 (Wedge #8)»: nombra las ocho de perímetro. Una cuña de frente tiene su código pero no
    aparece en la lista: no la filtra **[SIN FUENTE]**. El filtro de modos sí actúa sobre todas. Cada filtro tiene
    su casilla «Apply» (como la referencia, «apply_filter»), desmarcada por defecto.
18. **Límites y filtros por número de cuña.** Una cuña de perímetro se numera por su código (005); los límites de la
    cuña n, y el filtro del código n − 1, la siguen al cambiar de combinación y en el analizador de combinaciones.
19. **Una cuña filtrada conserva sus datos.** Se marca no válida con su motivo («Excluded by the failure mode
    filter: …», «Excluded by the joint code filter») después del equilibrio, con su FS y sus fuerzas: «flagged as
    invalid». Deja de contar para la cuña crítica, los datos por tramo y el peor del analizador.

**Lo que toca a otras specs**

20. **I-006 pasa a dura.** El orden es escalar y luego recortar (caso límite de la spec): la cuña escalada se recorta
    con las funciones de la 006.
21. **El sostenimiento, el agua y las tensiones** actúan sobre la cuña escalada sin cambio: toman su sólido y sus
    caras como las de una máxima.
22. **Probabilístico y orientación (012, 013) e informe (014)** heredan escalado y filtros por `compute_wedges`; el
    escalado dependiente de la posición y la continuidad aleatoria son de la 012.

**Modelo, API y rendimiento**

23. **Formato 10.** La propiedad de junta gana `continuity` ({tipo, valor}); dos partes nuevas, `scaling` (límites
    de «Todas» y de cada cuña) y `filter` (modos y códigos con su casilla). Migración 9 → 10 con los valores por
    defecto. API: `scaling_get` (límites, valores actuales y, por cuña, s y «Escalada por»), `scaling_set` (paso
    «Scale wedges»), `scaling_maximize` (paso «Maximize wedges»), `filter_get`, `filter_set` (paso «Failure mode
    filter»); la continuidad, con `joints_set` (sus propiedades).
24. **Rendimiento (era 400 ms).** Una cuña de cara curva necesita la búsqueda de la decisión 4: 30 a 60 evaluaciones
    de su bloque en lotes (las que ya no pueden dar más volumen que la mejor se dejan). Con las cuatro de perímetro y
    las dos de frente del Tutorial 01 escaladas por la traza de J1, el cálculo pasa de ~30 ms a ~400 ms; el
    Tutorial 02 entero, ~190 ms. El RNF se fija en 600 ms para el primero y en < 10 ms por cuña homotética. Sin
    límites el cálculo no cambia.
25. **Las cuñas de frente de la referencia dicen «NOT scaled» aunque cambian (regla 6).** En el Tutorial 02, con la
    traza de 3 m de J3, la de frente cercana pasa de persistencias 0,28/8,43 m y 0,001 MN a 0,10/3,04 m y 0,000 MN, y
    sigue diciendo «Scaled by: NOT scaled». Aquí dice qué la escaló.

**Otras**

26. **Lo que se escala primero.** La cuña máxima (005), luego el escalado, luego el recorte (006), luego el
    equilibrio (con agua, tensiones y sostenimiento), luego el tamaño mínimo (RF-16) y, al final, los filtros.
27. **Una cuña con un límite y el parámetro nulo** (una junta sin traza en la excavación): ese límite no la escala
    (OGR-CoreBlock 013, «parámetro nulo»).
28. **La cuña escalada lleva «s» en su número** donde se escribe su número con su nombre («Roof [8s]») y en los
    diseñadores («8s»); la referencia, «8s» en las vistas.
29. **Campos nuevos del panel y de «Wedge Information»**: «Scaling Parameter»/«Parámetro de escala» y «Scaled
    By»/«Escalada por», en el orden de la referencia (tras «Apex Angle»).
30. **Lo que la cuña filtrada dice en la barra de estado**: «Filter: n wedges excluded» con la lista en su
    consejo; nada si ningún filtro está aplicado.

## Decisiones del cambio del 2026-12-18 (R01-36 de la Revisión 01)

31. **La mayor cuña escalada de una cara curva (R01-36; cambia la decisión 4 en su búsqueda).** La rejilla de 13 centros
    y tres refinamientos alrededor del mejor no daba la mayor cuña: el volumen a lo largo de la cara tiene varios picos
    (donde un lado de la cuña pasa un vértice, o cambia la medida que gobierna o el vértice extremo de la longitud z), y a
    veces afinaba el que no era. En juntas y límites al azar sobre cuatro secciones, un 4,5 % de las cuñas quedaban más
    de un 0,5 % por debajo de la misma búsqueda con 121 centros, la peor un 18 %; en el tutorial de inicio con 5 m de
    longitud z, la de suelo daba 16,67 m³ donde caben 17,35 (el programa de referencia da 17,06, algo por debajo de su
    límite: decisión 6). Menos volumen es menos peso y menos presión de sostenimiento: el lado inseguro.
    - **La búsqueda.** Los 13 centros (1e-5 en log s); **las cuñas de los vértices**: en cada vértice de la sección
      dentro de la cara, la mayor cuña con un extremo de su huella en él (su vértice en la recta v − t d, d el lado del
      cono de ese extremo; las cuñas de esa recta están encajadas; las mismas de la decisión 46 de la 012); tres rondas
      de 5 centros nuevos entre los rayos a cada lado de **los tres mejores picos** y tres más alrededor del mejor. Un
      pico es un rayo, o una cuña de vértice, no menor que los rayos a cada lado y mayor que uno de ellos (una meseta no
      tiene); una cuña de vértice no limita el intervalo (es la mayor con un extremo en ese vértice, no la mayor de su
      rayo); un rayo que la búsqueda dejó por pequeño cuenta con la cima de su corchete. Las cuñas de los vértices y los
      refinamientos van a 1e-3 en log s, con corchetes de partida cerca de la raíz (una homotecia alrededor del vértice;
      el factor de los rayos a cada lado), y la poda contra la mejor ya hallada.
    - **Sobre la cuña dada.** La búsqueda mide la cuña escalada por OGR-CoreBlock sobre las partes de la cuña mayor;
      junto a un vértice mide a ratos de más, y en una sección con entrantes puede contar roca más allá de la abertura
      (el punto 4 de la decisión 46 de la 012 lo anotaba). Por eso la cuña que se da es la mayor de sus candidatas **rehechas
      como cuña dada** (`_Exact`, desde el fondo de su corchete a 1e-10): la mayor y las siguientes mientras la cima de su
      corchete pueda pasar a la mejor dada en más de un 0,1 %, hasta 4; si una sale más de un 0,1 % menor que en la
      búsqueda, se dejan las de su tramo de la rejilla, y si no se puede formar, las de su misma medida. `_Exact` empieza
      con un paso al límite como en una homotecia. Junto a un salto de su medida (una cuña que pasa la esquina de un
      escalón) la mayor que cumple puede quedar justo debajo del salto: se toma si es la mayor que se rehízo. (2026-12-20,
      decisión 17 de la spec 005, R01-03: el salto del caso de la traza de 6 m de J1 era una parte fina de la cuña que
      la tolerancia del núcleo perdía; medida, la traza no salta, la cuña de debajo no cumplía y la mayor que cumple
      queda en su límite, 9,5759 m³. La regla sigue para los saltos de verdad, como la cuña que toma la roca de una
      entrante.)
    - **Validación.** El caso de 5 m de longitud z: 17,35 m³ en su límite (el programa de referencia, 17,06). Frente a
      una búsqueda densa de 241 centros rehecha como cuña dada, varios casos del tutorial de inicio y del de escalado a
      0,5 % o mejor (`test_scaling_largest.py`). En la carpeta de la revisión, 200 casos al azar por sección en cuatro
      secciones contra la mayor de dos búsquedas con 121 centros (la de antes y la nueva): las cuñas más de un 0,5 % por
      debajo pasan de un 3,7–9,8 % a un 0,4–2,1 % según la sección (las que quedan, picos estrechos que no son de vértice
      y que solo una rejilla densa ve: con 121 centros, del 0 al 0,4 %, a ~2,5 veces el tiempo de antes). Las cifras y
      los casos, con el R01-36 en la carpeta de la revisión.
    - **Anomalía de la búsqueda de antes (regla 6).** En uno de esos casos (suelo escalonado del tutorial de inicio), la
      de antes, con 13 o con 121 centros, dejaba la cuña de suelo **sin escalar** (44 m³) aunque pasaba sus límites: su
      cuña escalada salía degenerada. Ahora da una que cumple (0,22 m³; la búsqueda densa sobre cuñas dadas, 0,25: la
      medida de la búsqueda en secciones con entrantes queda para otra spec).
    - **Tiempo** (cambia el requisito de rendimiento: 600 → 1000 ms). Más o menos el doble con cuñas escaladas en caras
      curvas (+86 a +92 % en tres secciones; +156 % en una de 85 vértices, por sus muchas cuñas de vértice; el tutorial
      de inicio escalado por una traza, de ~450 a ~800 ms con la máquina cargada; en el probabilístico y la orientación,
      cada muestra con escalado, en la misma proporción). Se prefiere la precisión: la cuña corta queda del lado inseguro. Cada etapa va a
      OGR-CoreBlock en un lote, así que lo baja la vectorización de `block` que pide R01-13 sin tocar esta búsqueda.
    - **Resultados guardados antes**: la huella del modelo lleva la revisión de la búsqueda (`SCALE_SEARCH` 2) en lo que
      puede escalar una cuña de perímetro (un límite marcado, una continuidad finita, la longitud del túnel); los de antes
      salen desfasados. Un proyecto que no escala no cambia de huella.

## Decisión del cambio del 2026-12-21 (R01-06 de la Revisión 01)

32. **La cuña escalada que cabe igual en varios sitios (completa la decisión 4).**
    - **En una cara curva, con la huella en un tramo recto** de la cara de la cuña mayor, toda traslación a lo largo del
      tramo (con la huella dentro de él) es la misma cuña: es un empate, y la búsqueda se quedaba con la que el ruido de
      su tolerancia hace un poco mayor (1e-5 en log s, unos 3e-5 en volumen, por encima de `TIE`). Ahora va **al medio**
      de ese recorrido, con el mismo volumen y altura de vértice (si cambiaran, se queda donde estaba), y su `position` se
      rehace para el probabilístico «según la posición» (decisión 46 de la 012). Ejemplo de dos túneles que se cruzan con
      5 m de túnel: la [7], en el hastial recto x = 78 de una cara curva, pasaba de tener el centro de su huella en
      y = 53,52 a y = 53,00, el medio del hastial, con el mismo volumen (2,9218 m³). En una cara plana nada cambia: ya
      estaba en el medio.
    - **Un límite de volumen o de peso en una cara curva** da el mismo volumen con otra forma en casi toda la cara (en el
      tutorial de inicio, con 10 m³, 54 de 66 centros de la búsqueda; con 200 kN, 58 de 83). Sigue la decisión 4 (la más
      cercana al medio de la cara) y dice el recorrido de los centros que empatan con ella (a 1e-4, contiguos, al menos
      tres; a la resolución de la búsqueda): «face».
    - **Una cuña de frente escalada** es la misma en cualquier sitio de la cara de la cuña mayor (homotecia): su
      baricentro puede estar en esa cara encogida 1 − s sobre su baricentro (y a lo largo del recorrido de la mayor,
      decisión 20 de la 005): «area».
    - Lo que se dice, el aviso de los bulones sueltos y la huella son los de la decisión 20 de la 005 (R01-06). La cara
      plana: «line», el recorrido del punto medio de la huella (en el ejemplo, la [2] puede ir con él de y = 31,35 a
      68,65, 37,3 m; la referencia la pone en 52–54,3, donde el tutorial puso sus bulones sueltos, que aquí no la cruzan:
      lo dice el aviso).

## Decisión del cambio del 2026-12-22 (R01-11 de la Revisión 01)

33. **El valor actual también sin marcar (RF-4, completa la decisión 13).** Marcar un límite sin valor ya proponía el
    valor actual (el de la cuña elegida, o la mayor con «All Wedges»), pero cada límite sin marcar enseñaba «0 m» en
    gris, y eso se leyó en la revisión como «propone 0 m» (la referencia propone el valor actual). Ahora un límite sin
    valor propio enseña, gris, el valor actual (con «—», 0 como antes); al marcarlo queda ese número. Lo que va al
    modelo no cambia: un límite sin marcar y sin valor propio sigue sin valor (aplicar sin marcar nada no hace ningún
    paso). Un límite con valor propio enseña el suyo. Descartado: redondear lo propuesto a los decimales de «Current
    Values» (redondeado hacia abajo, escalaría la cuña un poco).

## Dudas abiertas

Ninguna. Las decisiones marcadas **[SIN FUENTE]** y las anomalías de la referencia (6, 8, 25) quedan para la revisión
de la propietaria.
