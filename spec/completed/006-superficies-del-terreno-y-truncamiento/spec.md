# Spec 006 — Superficie del terreno y superficies y planos de truncamiento

> Estado: aprobada (2026-12-08) tras la reevaluación. La propietaria pidió reevaluarla contra el código, la
> bibliografía y la documentación, y seguir con plan, tareas e implementación hasta completarla. Las tres
> dudas abiertas se cierran con la evidencia de la referencia en «Decisiones de la reevaluación» (1 a 3),
> para su revisión; el resto de las decisiones (4 a 16) también llevan su evidencia.
>
> **Hecha (2026-12-08).** Validada con 503 tests en verde (`tasks.md`, «Validación»); la propietaria dio por
> buenas las capturas y las decisiones de la reevaluación (1 a 16) y la cerró.
>
> **Cambio del 2026-12-21** (tras cerrarla, a petición de la propietaria; Revisión 01, R01-28): el diálogo de importar
> un DXF ya no dice lo que solo vale para la sección cuando el destino es una superficie (decisión 17). Tarea T16.
>
> **Cambio (2) del 2026-12-21** (Revisión 01, R01-09, con la spec 002, decisiones 30 a 34): las órdenes de una
> superficie en el menú del botón derecho (decisión 18) y el destino de un DXF propuesto por el nombre de su capa
> (decisión 19). Tareas T17 y T18.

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
| I-002 Sección de la excavación | este repositorio | **dura** (añadida en la reevaluación: las herramientas de dibujo, la tabla, el DXF y la vista son suyas) | `002-seccion-de-la-excavacion` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-010 Escalado y filtros | este repositorio | blanda (RF-23) | la 010 escala la cuña máxima y esta spec la recorta después; hasta entonces se recorta la cuña máxima |
| I-007, I-008, I-009, I-011, I-014 | este repositorio | blandas (decisión 12) | cada una toma de esta spec lo que necesita (la superficie, el plano y las caras de recorte de cada cuña) |

Comprobada el 2026-12-08: C-004 está «Hecho» (2026-12-06) en el roadmap de OGR-CoreBlock con la versión
0.1.0, y la etiqueta fijada en `pyproject.toml` es `v0.1.2`; I-002 e I-005 están en `spec/completed/` y el
roadmap las marca «Hecho» (2026-12-08). El mapa del roadmap de Block (fila I-006: C-004; I-005) coincide con
esta tabla salvo I-002, que era implícita (I-005 la necesita) y aquí se escribe.

La necesitan (dependencia dura): I-009.

Última reevaluación: 2026-12-08 (`/sdd-clarify`), contra las specs 001 a 005 terminadas y su código (las cuñas
de `core/wedges/` —región 2D de la cuña, partes convexas, `Solid`, `measures`, `compute_wedges`—, la sección y
su DXF de `core/section/`, las órdenes de dibujo y la vista de `gui/section_*`, el formato 5, el panel y la
ventana de cuñas), OGR-CoreBlock `v0.1.2` (`geometry.block` con `BlockLayout`, `FaceKind.CLIP` para los
recortes, `geometry.cut`), las specs 007, 008, 009, 010, 011 y 014 en borrador, la ayuda del programa de
referencia («Ground Surface», «Truncation Surface», «End Truncation Plane», su «What's New»: plano del terreno
en el techo del pozo), sus tutoriales 10, 16 y 17 con sus capturas y sus ficheros de ejemplo
(`../Referencias/`), y el análisis de su interfaz (menú «Boundaries», captura 014).

## Contexto y objetivo

Las cuñas máximas de la spec 005 suponen roca sin límite alrededor de la excavación. En un túnel
somero la cuña de techo puede llegar a la superficie del terreno, y en muchos casos el geotécnico
sabe que las juntas no pasan de cierta distancia (un contacto litológico, una zona alterada, la
longitud de la galería). El programa de referencia tiene cuatro límites (análisis de interfaz del
programa de referencia, `../Referencias/`, captura 014; su ayuda, «Boundary Surfaces»; Tutoriales 10,
16 y 17): la **superficie del terreno** (polilínea en la sección que recorta las cuñas de perímetro, por
la que no pueden pasar los bulones y que puede ser línea piezométrica y cota del terreno para las
tensiones), la **superficie de truncamiento** (recorta las cuñas de perímetro pero los bulones la
atraviesan; sus caras no son juntas), los **planos de truncamiento de frente** (paralelos a la
sección, a una distancia de cada frente, recortan las cuñas de frente) y el **plano del terreno en el
techo de un pozo** (recorta la cuña de techo y no deja pasar el sostenimiento de frente). Esta spec
los define, los dibuja y fija cómo recortan las cuñas. El poliedro recortado, sus medidas y el tipo
«recorte» de sus caras son de OGR-CoreBlock (spec 004, `FaceKind.CLIP`); la región recortada en el plano
de la sección es geometría propia de la excavación, como la región de la cuña de la spec 005.

## Usuarios / actores

- Geotécnico de túneles someros, emboquilles y pozos.
- Geotécnico que limita el tamaño de las cuñas por la geología conocida.
- Las specs de agua (007), tensiones (008), sostenimiento (009), vistas (011) e informe (014), que toman
  de esta las superficies, los planos y las caras de recorte de cada cuña.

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
  SISTEMA aceptará una polilínea abierta de dos o más vértices con las herramientas de la spec 002 (ratón,
  coordenadas tecleadas, tabla de coordenadas, arcos), que Intro termina, y con la importación DXF (RF-30).
- **RF-2** (ubicuo): EL SISTEMA extruirá la superficie del terreno a lo largo del eje, como la
  sección.
- **RF-3** (ubicuo): EL SISTEMA recortará cada cuña de perímetro por la superficie del terreno,
  quedándose con las piezas de la cuña que tocan la excavación (decisión 4): una superficie que no
  atraviesa la cuña de lado a lado no la recorta.
- **RF-4** (no deseado): SI la superficie del terreno corta la sección o pasa por debajo (Y local) de
  alguna parte de ella, ENTONCES EL SISTEMA no la aceptará, dirá por qué y marcará el cruce en la vista;
  tocar la sección en un punto (recubrimiento nulo) se acepta.
- **RF-5** (no deseado): SI la superficie no abarca en X toda la sección, ENTONCES EL SISTEMA la
  aceptará y avisará de que las cuñas que salgan por sus extremos no se recortan.
- **RF-6** (pasa a la spec 009, decisión 12): el bulón recortado en la superficie del terreno. Esta spec da
  la superficie en el modelo y las caras de recorte de cada cuña con su origen.
- **RF-7** (pasa a las specs 007 y 008, decisión 12): la superficie como línea piezométrica y como cota del
  terreno de las tensiones gravitacionales. Esta spec la da en el modelo.
- **RF-8** (ubicuo): EL SISTEMA tendrá como mucho una superficie del terreno por proyecto; añadir otra
  sustituye a la que hay, en un paso que se deshace.

**Superficie de truncamiento**

- **RF-9** (evento): CUANDO el usuario elija «Add Truncation Surface»/«Añadir superficie de
  truncamiento», EL SISTEMA aceptará una polilínea abierta (dos o más vértices, Intro termina) o cerrada
  (tres o más; «c» o un clic en el primer vértice la cierran; también un círculo) con las mismas
  herramientas; como mucho una por proyecto, y una nueva sustituye a la que hay.
- **RF-10** (ubicuo): EL SISTEMA recortará cada cuña de perímetro por la superficie de truncamiento
  como en RF-3; con las dos superficies, por las dos a la vez (la cuña es la menor).
- **RF-11** (pasa a la spec 009): los bulones atraviesan la superficie de truncamiento y su intersección
  con la cuña puede caer en una cara de junta o de truncamiento.
- **RF-12** (ubicuo): EL SISTEMA no tratará las caras de recorte como juntas: no les aplicará
  resistencia al corte en el equilibrio (spec 005, RF-13), y las specs 007 y 008 no les aplicarán presión
  de agua ni tensiones.
- **RF-13** (pasa a la spec 009): un bulón que sale de la cuña por una cara de truncamiento no rompe
  por corte.
- **RF-31** (no deseado): SI la superficie de truncamiento corta la sección, o es cerrada y no rodea la
  sección, ENTONCES EL SISTEMA no la aceptará, dirá por qué y marcará el cruce; tocarla en un punto se
  acepta.

**Planos de truncamiento de frente**

- **RF-14** (evento): CUANDO el usuario elija «End Truncation Planes...»/«Planos de truncamiento de
  frente...», EL SISTEMA permitirá activar el plano del frente cercano, el del lejano o los dos, cada
  uno con su distancia al frente (en la unidad de longitud del proyecto, cero o mayor), en un paso que se
  deshace.
- **RF-15** (ubicuo): EL SISTEMA recortará cada cuña de frente por su plano de truncamiento, paralelo
  a la sección, a esa distancia del frente hacia la roca, con la cara nueva como cara de recorte (RF-12);
  un plano más lejos que el vértice de la cuña no la recorta y uno a distancia cero la quita entera, y se
  dice.
- **RF-16** (no deseado): SI no hay sección o no se calculan cuñas de frente, ENTONCES EL SISTEMA
  dejará la orden deshabilitada con su motivo.

**Plano del terreno en el techo de un pozo**

- **RF-17** (estado): MIENTRAS el modo sea pozo, EL SISTEMA permitirá poner con «End Ground Plane...»/
  «Plano del terreno en el techo...» un plano del terreno paralelo a la sección a una distancia dada del
  frente de techo (decisión 3); fuera del modo pozo la orden está deshabilitada con su motivo y el plano se
  conserva sin actuar.
- **RF-18** (ubicuo): EL SISTEMA recortará la cuña de techo [9] por ese plano como en RF-15 (con el plano
  de truncamiento del frente cercano, manda el más cercano al frente). Que el sostenimiento de frente no lo
  atraviese pasa a la spec 009.
- **RF-19** (pasa a la spec 007): el plano como superficie piezométrica del agua en pozo. Esta spec lo da
  en el modelo.

**Efecto en las cuñas**

- **RF-20** (ubicuo): EL SISTEMA recalculará en una cuña recortada su volumen, peso, longitud z, área
  expuesta, altura de vértice (decisión 6), áreas, trazas y persistencias de junta, y las fuerzas, el FS y
  la presión necesaria que dependen de ellos; el ángulo de vértice, que solo depende de las juntas (spec
  005, RF-12), no cambia, y la cuña conserva su número y su nombre (decisión 7).
- **RF-21** (ubicuo): EL SISTEMA marcará en la lista de cuñas, en la ventana «Wedge Information» y en el
  resultado de la API cada cuña recortada y la superficie o plano que la recorta; las vistas 3D (spec 011)
  y el informe (spec 014) lo toman del resultado.
- **RF-22** (pasa a la spec 011): dibujar en 3D las caras de recorte en otro estilo. Esta spec da en el
  resultado las piezas de la región recortada con el tipo de cada lado (junta, excavación, recorte y su
  origen) y la distancia de recorte de cada cuña de frente.
- **RF-23** (ubicuo): EL SISTEMA aplicará los recortes a la cuña máxima, antes del equilibrio; con la spec
  010, después del escalado.
- **RF-26** (no deseado): SI una superficie guardada deja de ser válida con la sección del proyecto (la
  sección cambió después), ENTONCES EL SISTEMA no recortará con ella y el resultado de las cuñas lo dirá.

**Edición, vista, fichero y API**

- **RF-24** (ubicuo): EL SISTEMA permitirá editar en la tabla de coordenadas, mover (por dos puntos o
  por un desplazamiento, como en la spec 002), borrar y exportar a DXF 2D cada superficie, cada cambio en un
  paso que se deshace.
- **RF-25** (ubicuo): EL SISTEMA dibujará en la vista de la sección la superficie del terreno y la de
  truncamiento en estilos distintos entre sí y de la sección (B10), con sus vértices como puntos de
  referencia (snap).
- **RF-27** (ubicuo): EL SISTEMA guardará las superficies y los planos en el proyecto (formato 6, parte
  «boundaries»); un fichero de la versión 5 se abre sin ninguno.
- **RF-28** (ubicuo): EL SISTEMA dará en la API leer, poner, comprobar, mover y borrar cada superficie y
  poner los planos, en unidades internas y con los mensajes en inglés.
- **RF-29** (estado): MIENTRAS el modo sea pozo, EL SISTEMA no recortará con la superficie del terreno
  (en un pozo la sección es horizontal: el terreno es el plano del techo, RF-17), lo dirá en el resultado y
  dejará «Add Ground Surface» deshabilitada con su motivo; la superficie se conserva.
- **RF-30** (evento): CUANDO el usuario importe un DXF, EL SISTEMA permitirá elegir qué es lo importado
  —la sección (un contorno cerrado), la superficie del terreno (una polilínea abierta) o la de
  truncamiento (abierta o cerrada)— y lo comprobará como al dibujarlo; propondrá el destino que diga el nombre de la
  capa (decisión 19).

## Requisitos no funcionales

**Validación numérica**

- **Analítica** (1e-12 relativo): la cuña de techo del ejemplo del §7 del manual de teoría del programa de
  referencia (túnel cuadrado de 3 × 3 m, eje hacia el norte, juntas 45/000, 45/060 y 45/300; techo plano,
  3,375 m³) recortada por una superficie horizontal a una fracción t de su altura de vértice desde el techo
  conserva 1 − (1 − t)³ de su volumen (7/8 con t = ½) y su altura de vértice pasa a t·h; con un plano de
  truncamiento de frente a una distancia d < h del frente, la cuña de frente conserva 1 − (1 − d/h)³ y su
  altura de vértice pasa a d.
- **Tutorial 10 del programa de referencia** (sección de 15 vértices de su fichero de ejemplo, trend 125,
  plunge 15, juntas 80/036, 85/144 y 85/264, γ 0,027 MN/m³): peso de la cuña de techo [8] sin superficie
  4,082 MN, con la superficie del terreno de (25, 65) a (70, 65) 3,341 MN y con la de su DXF movida (los 9
  vértices de su fichero de ejemplo) 2,157 MN; las de suelo [1] 5,029 MN y laterales [4] y [5] 0,011 MN no
  cambian. A media unidad de la última cifra publicada (sus capturas dan tres decimales en MN).
- **Tutorial 16 del programa de referencia** (la sección y las juntas del Tutorial 01): con la superficie
  de truncamiento de (260, 321) a (280, 321), la cuña de techo [8] pesa 0,719 MN (1,057 sin ella); con los
  planos de truncamiento de frente a 0,5 m, la de frente cercano [9] pesa 0,538 MN (1,187 sin él), a media
  unidad de la última cifra. La del frente lejano [10] se valida por simetría (igual a la [9] a 1e-9: las dos
  son iguales sin recortar), no con su 0,248 MN publicado (decisión 9).

**Otros**

- Rendimiento: añadir o mover una superficie de 100 vértices sobre una sección de 40 recalcula las cuñas en
  menos de 400 ms.
- API: añadir, editar, mover, borrar y consultar superficies y planos son operaciones de la API (RF-28; la
  spec 015 las expone por MCP).
- Idiomas EN/ES.

## UX

Guía de interfaz (`spec/constitution/guia-de-interfaz.md`): B6 (órdenes deshabilitadas con motivo:
RF-16, RF-17, RF-29), B9 (deshacer: RF-8, RF-14, RF-24), B10 (superficies distinguibles: RF-25), B11
(recortar las cuñas las hace más pequeñas y puede subir el FS si hay cohesión: se marca en el resultado,
RF-21), B12 (cada distancia con su unidad: RF-14, RF-17).

- [x] La acción está en un menú y en el buscador de órdenes.
- [x] Lo deshabilitado dice por qué.
- [x] Cada número lleva su unidad.
- [x] Cambiar una superficie recalcula y redibuja.
- [x] Escape cierra solo la orden activa; todo se deshace.
- [x] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro.

## Casos límite

- Superficie del terreno que toca la sección en un punto (recubrimiento nulo): se acepta; las piezas de la
  cuña a cada lado del contacto tocan la excavación y se quedan.
- Superficie que atraviesa la cuña solo en parte (termina dentro de ella): no la recorta (RF-3).
- Superficie de truncamiento cerrada alrededor de la sección (anillo de roca sana): recorta las cuñas que
  salen de ella; una cerrada que no rodea la sección se rechaza (RF-31).
- Superficie del terreno y de truncamiento a la vez: la cuña es la parte que queda dentro de las dos.
- Plano de truncamiento de frente a distancia 0: la cuña de frente desaparece y se dice por qué.
- Plano más allá del vértice de la cuña de frente: no la recorta (no se marca recortada).
- La sección cambia y una superficie la corta: no recorta y se dice (RF-26).
- Modo pozo con superficie del terreno: no actúa y se dice (RF-29); el plano del techo sí.
- Una cuña de frente no se recorta nunca por las superficies (decisión 5).

## Fuera de alcance

- Superficies 3D no extruidas (topografía variable a lo largo del eje).
- Varias superficies del terreno o de truncamiento por proyecto (decisión 1).
- El agua sobre las juntas (spec 007), las tensiones (spec 008) y el sostenimiento (spec 009), que solo
  usan las superficies y las caras de recorte; las vistas 3D (spec 011) y el informe (spec 014).

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Casos analíticos de recorte en verde; Tutoriales 10 y 16 reproducidos (salvo la [10] del 16, decisión 9).
- Demostración manual de los cuatro límites en túnel y en pozo, en los dos idiomas.

## Recibido de las specs 002 y 005 (reevaluación del 2026-12-08)

- De la 002: las órdenes de dibujo como máquinas de estados (`gui/section_commands.py`), la tabla de
  coordenadas, el arco y el círculo, el DXF propio (`core/section/dxf.py`: sus cadenas abiertas ya se leen),
  la vista con su snap y sus marcas de cruce, el menú «Geometry» (su decisión 26) y la comprobación de
  cruces (`geometry.crossings`). El diálogo de importar DXF ya anunciaba que las superficies se elegirían en
  él (RF-30).
- De la 005: la cuña de perímetro es la pirámide de juntas cortada por el prisma de su región 2D extruida a
  lo largo del eje (`perimeter.region`), en partes convexas (`solid.perimeter_solid`), medida por
  `geometry.block`; la de frente, la pirámide cortada por el plano del frente (`ends.end_solid`). Su
  resultado (`Wedge.data`) gana los campos del recorte; el formato pasa de la 5 a la 6.

## Decisiones de la reevaluación

1. **Una superficie de cada clase, y pueden estar las dos** (evidencia, para la revisión de la propietaria).
   La ayuda de la referencia dice «only one surface can be present at a time» (Tutorial 10), pero su fichero
   de ejemplo tiene sitio para las dos y el borrador de esta spec ya tenía el caso de las dos a la vez; con el
   recorte de la decisión 4 las dos se tratan igual sin coste. Una de cada (RF-8, RF-9): varias por clase
   quedan fuera.
2. **La superficie del terreno es solo abierta** (evidencia): la ayuda la define como «upper boundary», sus
   ejemplos son polilíneas abiertas sobre la sección y su fichero guarda solo vértices; la de truncamiento
   puede ser cerrada (el anillo de roca sana del borrador).
3. **El plano del terreno del pozo va por distancia al frente de techo** (evidencia): el fichero de ejemplo
   de la referencia lo guarda como «distancia desde el frente cercano» (el techo en un pozo, spec 003), y la
   spec 007 (RF-8) mide su freático igual.
4. **Cómo se recorta una cuña de perímetro** (evidencia). La cuña es la pirámide de juntas cortada por el
   prisma de su región 2D (spec 005); las superficies son prismas a lo largo del mismo eje, así que recortar
   es recortar la región en el plano de la sección: las polilíneas parten la región en piezas y se quedan las
   que tocan la excavación (las demás son roca al otro lado de la superficie). Cada pieza se triangula como la
   región y cada lado nuevo es un semiespacio de tipo recorte (`FaceKind.CLIP`) con el origen de la
   superficie. Reproduce los tres números de la referencia del Tutorial 10 y el del 16 (requisitos no
   funcionales) y los analíticos. Lo mismo vale para una superficie que termina dentro de la cuña (no la
   parte: no la recorta, que es lo que dice RF-5) y para las dos superficies a la vez.
5. **Qué cuñas recorta cada límite** (evidencia): las superficies, las de perímetro (la ayuda: «boundary for
   Perimeter Wedges»); los planos de frente, las de frente; el plano del pozo, la de techo [9] (su «What's
   New»: «truncates roof wedge»).
6. **Altura de vértice de una cuña recortada** (evidencia): la referencia dice que baja (Tutorial 10: «the
   Weight and Apex Height of the Roof wedge have decreased»). Se toma la mayor distancia, en el plano de la
   sección, de un vértice de la región recortada al contorno de la excavación: sin recortar es la del
   vértice (spec 005, RF-12), y en un techo plano recortado a la altura t·h es t·h. En una de frente, la
   distancia del plano al frente.
7. **Número, nombre y ángulo de vértice**: la cuña recortada conserva el número de su código, el nombre
   de su sector (el de la cuña sin recortar, para que un recorte no la cambie de nombre) y su ángulo de
   vértice, que solo depende de las juntas. La ayuda de la referencia lista el ángulo entre lo que cambia;
   con la definición de la spec 005 no cambia, y se sigue esa definición.
8. **Validez frente a la sección del momento** (RF-26): la sección se puede cambiar después de poner una
   superficie; en vez de impedirlo, el cálculo comprueba cada superficie con la sección de ese momento y una
   que la corte no recorta y lo dice.
9. **Anomalía de la referencia en el Tutorial 16** (regla 6, para la validación). Sin planos sus cuñas de
   frente [9] y [10] son iguales (1,187 MN, la misma altura de vértice 2,747 m) y con planos a 0,5 m publica
   0,538 MN para la [9] —lo que da un plano a 0,5 m: 1,187·(1 − (1 − 0,5/2,747)³) = 0,5376— y 0,248 MN para
   la [10], que correspondería a un plano a 0,206 m. Con la geometría de las dos cuñas no hay lectura de
   «0,5 m del frente» que dé 0,248; se valida la [9] y la simetría.
10. **Formato 6**: la parte nueva «boundaries» del modelo (superficie del terreno, de truncamiento,
    planos de frente y plano del pozo, en metros); un fichero de la 5 la toma por defecto (ninguna).
11. **Superficie del terreno en un pozo** (RF-29): en un pozo la sección es horizontal y no hay «encima»;
    la referencia pone el terreno como plano del techo. La superficie se conserva y no actúa.
12. **Lo que pasa a otras specs** (como la 005 hizo con la longitud): los bulones (RF-6, RF-11, RF-13,
    RF-18) a la 009, que ya lo dice (su RF-23); el agua (RF-7, RF-19) a la 007 (sus RF-4 y RF-8); la cota del
    terreno (RF-7) a la 008; el 3D (RF-22) a la 011; el informe (RF-21) a la 014. Esta spec da en el modelo
    las superficies y los planos, y en el resultado de cada cuña las piezas recortadas con el tipo de cada
    lado y su origen, que es lo que esas specs necesitan.
13. **El DXF** (RF-30): el diálogo de importar elige qué es lo importado; exportar escribe la sección y, si
    las hay, las superficies, cada una en su capa (abierta o cerrada).
14. **Escalado** (RF-23): la 010 aún no existe; se recorta la cuña máxima y, cuando llegue, se escala
    primero y se recorta después (su caso límite ya lo dice).
15. **Las órdenes**: en el menú «Geometry» (decisión 26 de la spec 002), como en el menú «Boundaries» de la
    referencia: añadir, editar, mover y borrar cada superficie, «End Truncation Planes...» y «End Ground
    Plane...».
16. **Rendimiento**: el recorte es una partición plana de la región por las polilíneas, cuadrática en el
    número de lados (unas decenas), y solo se calcula de nuevo la cuña que una superficie corta; se mide con
    una superficie de 100 vértices (400 ms, como el borrador).

## Decisiones del cambio del 2026-12-21 (Revisión 01, R01-28)

17. **El DXF de una superficie no dice lo que es de la sección** (RF-30). El diálogo enseñaba siempre el mensaje de la
    lectura, que habla de la sección: «Ningún conjunto de entidades del dibujo forma un contorno cerrado» o «elija cuál
    es la sección»; con el destino «superficie del terreno», cuyas piezas son polilíneas abiertas, sobraba. Ahora ese
    mensaje sale solo con el destino «sección», y el hueco de la cadena más larga, con los destinos que admiten un
    contorno cerrado (sección y truncamiento). Los mensajes de la API no cambian: dicen la verdad de la lectura.

## Decisiones del cambio (2) del 2026-12-21 (Revisión 01, R01-09)

18. **Las órdenes de una superficie en el menú del botón derecho** (RF-24). El tutorial de la superficie del terreno
    del programa de referencia la borra y la mueve con el botón derecho sobre ella, en el diseñador de perímetro; aquí
    solo estaban en el menú «Geometría». Ahora, sin orden en curso, el botón derecho a 8 píxeles o menos de la línea de
    una superficie (la más cercana, si son las dos) da «Editar…», «Mover» y «Borrar» de esa superficie: las acciones
    del menú «Geometría», con su estado (regla 3). En la vista de la sección (spec 002, decisión 34) y en los
    diseñadores, cuando no hay un elemento del sostenimiento debajo. «Mover» sigue pidiendo el punto base y el
    destino, que se puede teclear (spec 002, decisión 29). Lo prueba `tests/test_geometry_menu.py`.
19. **El destino de un DXF, propuesto por su capa** (RF-30). El DXF de ese tutorial tiene una polilínea abierta en la
    capa `GROUNDSURFACE` y la referencia la toma como la superficie del terreno; aquí el diálogo empezaba siempre en
    «Sección». Ahora la lectura conserva las capas de cada contorno y de cada polilínea (las de sus piezas, si se
    unieron varias), y un nombre de capa, sin mayúsculas, acentos ni separadores, que contiene `GROUND`, `TERRENO` o
    `TOPO` dice superficie del terreno; `TRUNCA`, de truncamiento; `SECTION`, `SECCION`, `EXCAVA`, `OPENING`,
    `TUNNEL` o `TUNEL`, sección (los DXF de secciones del programa de referencia usan `EXCAVATIONS`; los de este
    programa, `SECTION`, `GROUND_SURFACE` y `TRUNCATION_SURFACE`). Una capa que diga un destino que no admite su pieza
    (una línea abierta en una capa de sección) no cuenta. Si las capas del dibujo dicen **un solo** destino, el
    diálogo se abre con él; si ninguno o varios (un DXF exportado aquí con la sección y el terreno), con «Sección»,
    como antes. Con una superficie de destino, la única pieza de la lista cuya capa la dice queda elegida; la sección
    entre varios contornos la sigue eligiendo el usuario (spec 002, RF-28). Todo se puede cambiar. `dxf_read` de la
    API da `layers` en cada contorno, `open_layers` y `target_proposed`; `dxf_import` sigue tomando el destino que se
    le da (por defecto la sección): una llamada no cambia según la capa. Lo prueba `tests/test_dxf_layers.py` (con el
    DXF del tutorial, si las referencias privadas están). El test de la decisión 17 dibujaba su polilínea en una capa
    `GROUND`, que ahora propone el terreno: pasa a una capa `LINES`, que no dice nada, y prueba lo mismo.

## Dudas abiertas

(ninguna)
