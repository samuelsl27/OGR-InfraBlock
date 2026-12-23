# Spec 002 — Sección de la excavación

> Estado: aprobada (2026-12-08) tras la reevaluación. La propietaria pidió reevaluarla contra el
> código, la bibliografía y la documentación, y seguir con plan, tareas e implementación hasta
> completarla. Contestó las cuatro dudas que eran suyas (F9, DXF, sección inicial, tolerancias); el
> resto de las respuestas de la clarificación están en «Decisiones de la reevaluación», con su
> evidencia, para su revisión.
>
> **Hecha (2026-12-08).** Validada con 266 tests en verde; la propietaria dio por buenas las capturas
> de la validación y la cerró.
>
> **Cambio del 2026-12-20** (tras cerrarla, a petición de la propietaria): defecto de la Revisión 01 (R01-27, RF-2).
> Tras un clic en el dibujo, lo tecleado se perdía y la orden seguía esperando; ahora va a la entrada X,Y, y empezar
> una orden da el foco al dibujo (decisión 29; tareas T32 y T33). Con el mismo cambio, la spec 001 (decisiones 52 y
> 53): las celdas que se abren con una tecla y los diálogos que no cambian de tamaño.
>
> **Cambio del 2026-12-21** (tras cerrarla, a petición de la propietaria): Revisión 01, R01-09, dibujar por coordenadas.
> Un espacio separa x e y como la coma (decisión 30, de la propietaria), lo rechazado queda seleccionado (31), la vista
> sigue a lo que se dibuja (32), el mensaje de la barra no queda debajo de la petición de la orden (33) y el botón
> derecho da las opciones de la orden o las órdenes de la sección (34). Tareas T34 a T39. Lo que es de la entrada X,Y y
> de la barra, con una copia local hasta que llegue de OGR-GUI (blanda). Con el mismo cambio, la spec 006
> (decisiones 18 y 19): las superficies en ese menú y el destino del DXF propuesto por su capa. [2026-12-22: llegó con
> OGR-GUI 0.2.7 y la `v0.1.25` del núcleo, y la copia local se quitó (spec 001, decisión 61).]
>
> **Cambio del 2026-12-23** (tras cerrarla, a petición de la propietaria; Revisión 01, R01-35): calcar la sección. Las
> polilíneas de un DXF como guías de dibujo (RF-38, decisión 35), los enganches a las anotaciones (RF-39, decisión 36) y
> la unión de las líneas de un DXF en segundos (decisión 37). Tareas T40 a T43. La imagen a escala es de la spec 011
> (decisiones 70 a 74). Dependencias comprobadas ese día (regla 10): las specs 001, 006 y 011, «Hecho».

## Dependencias

> **Se comprueban antes de empezar cualquier fase de esta spec** (clarificación,
> plan, tareas, implementación), como dice la regla 10 de `AGENTS.md`. Si una
> dependencia **dura** no está hecha, no se empieza: se avisa a la propietaria
> con la lista de lo que falta. Una **blanda** no bloquea: la spec se hace sin
> ella y la conecta cuando llega (el plan dice cómo). Antes del plan, además, la
> spec se **reevalúa** contra el estado actual del código y de las specs de las
> que depende (`/sdd-clarify`): el software avanza y lo escrito hoy puede haber
> quedado atrás.

Fase 1 del roadmap de Block (`../../00_ROADMAP.md` desde la carpeta del
repositorio; no se versiona).

| Dependencia | Dónde | Tipo | Hecha cuando |
|---|---|---|---|
| I-001 Ventana, proyecto y esqueleto del programa | este repositorio | **dura** | `001-ventana-proyecto-y-esqueleto` está en `spec/completed/` y marcada en el roadmap («Hecho») |

Comprobada el 2026-12-08: `spec/completed/001-ventana-proyecto-y-esqueleto/` existe y el roadmap la
marca «Hecho» (2026-12-08, con OGR-CoreBlock `v0.1.1`). Usa además, sin ser dependencia de spec, lo
que ya está en las etiquetas fijadas: la barra de estado de dibujo, el motor de enganches y la
entrada de puntos de OGR-GUI `v0.2.1` (`ogr_ui.widgets.status_bar.OgrStatusBar`,
`ogr_ui.canvas.SnapEngine`, `ogr_ui.point_entry`) y la caja de valores con unidad de OGR-CoreBlock
`v0.1.1` (`ogr_coreblock.ui.editors.ValueBox`).

La necesitan (dependencia dura): I-003, I-005. La usan además I-006 (las mismas herramientas para las
superficies), I-009 (numeración de tramos) e I-012 (histogramas por tramo).

Última reevaluación: 2026-12-08 (`/sdd-clarify`), contra la spec 001 terminada y su código, OGR-GUI
`v0.2.1`, OGR-CoreBlock `v0.1.1`, las specs 003, 005, 006, 009, 011, 012 y 015 en borrador, el
análisis de interfaz del programa de referencia y su ayuda (`../Referencias/`, temas de geometría) y
sus ejemplos instalados (Tutoriales 01, 04, 06 y 10).

## Contexto y objetivo

El modelo de OGR InfraBlock es una **sección transversal** de la excavación, perpendicular a su eje,
que se extruye a lo largo de él con sección constante (hipótesis del análisis de cuñas en
excavaciones: Hoek y Brown 1980; Hoek, Kaiser y Bawden 1995, capítulos de inestabilidad
controlada por la estructura). Todo lo demás son datos. En el programa de referencia la sección se
dibuja con el ratón o por una línea de órdenes («Enter vertex [t=table, i=circle, esc=cancel]»), con
tabla de coordenadas, arcos y círculos convertidos en polilínea (40 segmentos por defecto, o una
longitud aproximada de segmento de 0.1), desde DXF, y se edita añadiendo, moviendo y borrando
vértices, con rejilla, enganches y límites de vista (análisis de interfaz del programa de
referencia, `../Referencias/`, capturas 014, 052, 110–112; su ayuda, temas de geometría). Allí un
proyecto nuevo no tiene sección; aquí abre una sección típica (B1) y se ofrecen plantillas
(decisión 14 de la spec 001: las plantillas de sección pasan a esta spec).

Esta spec define la sección, su vista de dibujo, sus plantillas, su dibujo, su edición, su
validación y su intercambio en DXF 2D. Las superficies del terreno y de truncamiento usan las mismas
herramientas y se especifican en la spec 006; el área de vistas con su selector, las reglas y las
herramientas de anotación, en la 011. Esta spec no calcula ninguna cuña: un cambio de la sección
deja desfasados los resultados y el anfitrión del cálculo (spec 001) recalcula lo que haya
registrado.

## Usuarios / actores

- Geotécnico que copia la sección de un plano (DXF) o la teclea desde una tabla.
- Proyectista que prueba variantes de la sección (ensanchar el hastial, rebajar la bóveda).
- Un agente o un lote que crea y cambia la sección por la API (spec 015).

## Historias de usuario

- H1: Como geotécnico quiero importar la sección de un DXF y elegir qué polilínea es la excavación.
- H2: Como geotécnico quiero teclear o pegar las coordenadas en una tabla.
- H3: Como geotécnico quiero dibujar un círculo o un arco por centro y radio sin calcular a mano sus
  vértices.
- H4: Como proyectista quiero mover, añadir o borrar vértices y ver el resultado recalculado.
- H5: Como usuario quiero que el programa me diga por qué una sección no es válida.
- H6: Como usuario quiero empezar con una sección típica (circular, herradura, baúl) y cambiar sus
  dimensiones sin dibujarla.

## Requisitos funcionales (EARS)

**Sistema de coordenadas**

- **RF-1** (ubicuo): EL SISTEMA definirá la sección en coordenadas locales X (horizontal, positiva a
  la derecha) e Y (positiva hacia arriba en un túnel horizontal; hacia el trend del eje en uno
  inclinado o en un pozo), mirando a lo largo del eje, como se fija en la spec 003.
- **RF-2** (ubicuo): EL SISTEMA guardará las coordenadas absolutas que dé el usuario, sin
  trasladarlas, porque las cotas importan para el agua por cota (spec 007) y las tensiones
  gravitacionales (spec 008).

**Dibujo**

- **RF-3** (evento): CUANDO el usuario elija «Add Opening Section»/«Añadir sección», EL SISTEMA
  aceptará vértices con el ratón y por la entrada X,Y de OGR-GUI (absolutos `x, y` o `x y`, relativos
  `@dx, dy` o `@dx dy` y polares `@d<ángulo`, medidos desde el último vértice; decisión 30), y dirá en la barra de
  estado qué espera y qué letras de opción admite.
- **RF-4** (evento): CUANDO el usuario pulse «u», escriba «u» en la entrada X,Y o elija «Undo
  Vertex»/«Deshacer vértice» durante el dibujo, EL SISTEMA quitará el último vértice introducido.
- **RF-5** (evento): CUANDO el usuario pulse «c», escriba «c» en la entrada X,Y, elija «Close
  Section»/«Cerrar sección» o haga clic sobre el primer vértice, EL SISTEMA cerrará la sección sin
  repetir el primer vértice y, si es válida, la pondrá en el proyecto en un paso del historial.
- **RF-6** (evento): CUANDO el usuario pida la tabla («t» o «Coordinate Table...»/«Tabla de
  coordenadas...»), EL SISTEMA abrirá una tabla X, Y, en la unidad de longitud del proyecto, con los
  vértices ya introducidos, con insertar, borrar y añadir filas, cortar, copiar, pegar desde una hoja
  de cálculo e importar y exportar texto separado por comas, tabuladores o espacios.
- **RF-7** (evento): CUANDO la tabla aceptada describa una polilínea cuyo primer vértice coincida con
  el último, EL SISTEMA añadirá la sección cerrada y saldrá de la orden; si no coinciden, seguirá el
  dibujo con esos vértices.
- **RF-8** (evento): CUANDO el usuario pida un círculo («i» o «Circle...»/«Círculo...», solo antes
  del primer vértice), EL SISTEMA lo definirá por centro y punto o por centro y radio, y lo
  convertirá en polilínea por número de segmentos (40 por defecto) o por longitud aproximada de
  segmento (0.1 m por defecto), y el círculo será la sección entera.
- **RF-9** (evento): CUANDO el usuario pida un arco («a» o «Arc...»/«Arco...») con al menos un
  vértice dibujado, EL SISTEMA lo definirá desde el último vértice por tres puntos, por centro y
  ángulo (positivo en sentido antihorario) o por punto final y radio (el arco menor; radio positivo
  en sentido antihorario y negativo en sentido horario), y lo convertirá en polilínea con el número de
  segmentos elegido (10 por defecto) o por longitud aproximada de segmento.
- **RF-10** (retirado): ~~EL SISTEMA guardará con la sección la definición original de cada arco o
  círculo.~~ Retirado en la reevaluación (decisión 9): como en el programa de referencia, un arco es
  una polilínea en cuanto se dibuja.
- **RF-11** (ubicuo): EL SISTEMA tendrá una sección única por proyecto; añadir otra sustituirá la
  existente sin preguntar, lo dirá en la barra de estado y se deshará con Ctrl+Z (B9).

**Plantillas y sección inicial**

- **RF-31** (evento): CUANDO el usuario elija «Section Template...»/«Plantilla de sección...», EL
  SISTEMA pondrá como sección, en un paso del historial, la plantilla elegida con sus dimensiones:
  - **circular**: centro (x₀, y₀) y radio R;
  - **herradura**: arco de circunferencia de centro (x₀, y₀) y radio R cerrado por una solera
    horizontal a una distancia h por debajo del centro (0 < h < R);
  - **baúl**: bóveda de medio punto de centro (x₀, y₀) y radio B/2 sobre hastiales verticales de
    altura H y solera horizontal de anchura B;
  
  con los arcos convertidos en polilínea por número de segmentos de la circunferencia completa (40
  por defecto; un arco toma la parte proporcional, redondeada hacia arriba).
- **RF-32** (ubicuo): EL SISTEMA abrirá un proyecto nuevo con la sección circular de radio 5 m,
  centrada en (0, 0) y con 40 segmentos (decisión de la propietaria del 2026-12-08); las plantillas
  empiezan con R = 5 m, h = 3 m, B = 10 m y H = 4 m, centro (0, 0).

**Edición**

- **RF-12** (evento): CUANDO el usuario elija «Add Vertices»/«Añadir vértices», EL SISTEMA
  proyectará cada punto picado o tecleado sobre el tramo más cercano de la sección y lo insertará en
  él, cada uno en un paso del historial, hasta que el usuario pulse Intro o Escape.
- **RF-13** (evento): CUANDO el usuario elija «Move Vertices»/«Mover vértices», EL SISTEMA moverá
  los vértices elegidos (uno a uno con clic o por ventana) por dos puntos (base y destino, este
  absoluto, relativo `@dx, dy` o polar `@d<ángulo` desde la base), y, con un solo vértice elegido,
  a un punto dado (la base es el propio vértice), todo en un paso del historial.
- **RF-14** (evento): CUANDO el usuario elija «Delete Vertices»/«Borrar vértices», EL SISTEMA borrará
  los vértices elegidos (uno a uno o por ventana) en un paso del historial y redibujará la sección
  con los que quedan.
- **RF-15** (evento): CUANDO el usuario elija «Delete Opening Section»/«Borrar sección», EL SISTEMA
  la borrará, junto con lo que dependa de ella cuando exista (el sostenimiento de la spec 009), en un
  solo paso que se deshace con Ctrl+Z.
- **RF-16** (evento): CUANDO el usuario elija «Simplify Boundary...»/«Simplificar contorno...», EL
  SISTEMA quitará, de uno en uno y empezando por el más cercano, los vértices cuya distancia a la
  recta de sus dos vecinos sea menor que la tolerancia dada (por defecto 1e-4 de la diagonal del
  rectángulo que envuelve la sección), sin bajar de tres vértices, y dirá cuántos quitó.
- **RF-17** (evento): CUANDO el usuario elija «Geometry Cleanup...»/«Limpiar geometría...», EL
  SISTEMA unirá en su punto medio los vértices consecutivos más próximos que la tolerancia dada
  (por defecto 1e-4 de la diagonal), quitará los colineales (desviación menor que la tolerancia) y
  dirá cuántos unió y cuántos quitó.
- **RF-33** (estado): MIENTRAS no haya sección, EL SISTEMA tendrá deshabilitadas las órdenes que la
  necesitan (editar vértices, simplificar, limpiar, borrar, exportar DXF) con el motivo «No hay
  sección: dibújala o usa una plantilla» (B6), y la vista lo dirá.

**Validación**

- **RF-18** (no deseado): SI la sección tiene menos de tres vértices o área nula, ENTONCES EL SISTEMA
  no la aceptará y dirá el motivo; una sección siempre se guarda cerrada, así que «abierta» solo
  puede darse en una tabla o un DXF (RF-7, RF-29).
- **RF-19** (no deseado): SI la sección se corta o se toca a sí misma, ENTONCES EL SISTEMA no la
  aceptará, dirá entre qué tramos y marcará en la vista el punto de cruce hasta el siguiente cambio.
- **RF-20** (ubicuo): EL SISTEMA guardará la sección en sentido antihorario y la reorientará si se
  introduce en sentido horario, sin avisar como error.
- **RF-21** (no deseado): SI la mayor de las coordenadas del centroide en valor absoluto supera en
  más de cuatro órdenes de magnitud a la menor (o al tamaño de la sección, si este es mayor),
  ENTONCES EL SISTEMA aceptará la sección, avisará del riesgo numérico y propondrá trasladarla con
  «Mover vértices».
- **RF-22** (ubicuo): EL SISTEMA aceptará secciones no convexas (herraduras con solera, baúles con
  contrabóveda escalonada) y numerará sus vértices y sus tramos desde 1, en orden antihorario, desde
  el vértice de menor X (y, entre iguales, de menor Y): el tramo n va del vértice n al n + 1 y el
  último vuelve al primero. Esa numeración la usan el sostenimiento (spec 009) y el probabilístico
  (spec 012).
- **RF-34** (no deseado): SI una sección introducida tiene vértices consecutivos repetidos (a menos de
  1e-9 de la diagonal), ENTONCES EL SISTEMA los quitará y lo dirá; SI tiene más de 2000 vértices, no
  la aceptará y dirá el motivo; SI tiene más de 400, la aceptará y avisará de que el cálculo y el
  dibujo pueden ir lentos.

**Vista de la sección y ayudas de dibujo**

- **RF-35** (ubicuo): EL SISTEMA mostrará en la ventana una vista de la sección con su contorno y sus
  vértices, encuadrada al abrir, que se acerca y aleja con la rueda del ratón (en torno al cursor),
  se desplaza arrastrando con el botón central y se encuadra con «Zoom All»/«Encuadrar todo»
  (menú «View»/«Ver»), y dará en la barra de estado las coordenadas del cursor en la unidad de
  longitud del proyecto.
- **RF-23** (ubicuo): EL SISTEMA tendrá rejilla de puntos o líneas con separación (automática o
  dada) y color configurables en «Grid Options...»/«Opciones de rejilla...», que desaparezca cuando
  sus líneas queden a menos de 4 píxeles para no tapar el modelo.
- **RF-24** (ubicuo): EL SISTEMA tendrá enganche a vértices, a tramos, a la rejilla y a líneas de
  extensión, y modo ortogonal, conmutables desde la barra de estado (SNAP, GRID, ORTHO, OSNAP de
  OGR-GUI) y desde el menú «View»/«Ver», con Mayús+F9 (SNAP), F8 (ORTHO) y F3 (OSNAP); F9 sigue
  siendo «Calcular» (decisión de la propietaria del 2026-12-08).
- **RF-25** (evento): CUANDO el usuario elija «View Limits...»/«Límites de vista...», EL SISTEMA
  encuadrará la vista de modo que contenga el rectángulo dado.

**DXF 2D**

- **RF-26** (evento): CUANDO el usuario elija «Import DXF...»/«Importar DXF...», EL SISTEMA mostrará
  una vista previa de los contornos que ha leído y dejará elegir cuál es la sección; las
  superficies del terreno y de truncamiento se añaden a la elección con la spec 006.
- **RF-27** (ubicuo): EL SISTEMA leerá del DXF ASCII polilíneas ligeras y antiguas (con sus arcos de
  abombamiento), líneas, arcos y círculos, en la unidad del dibujo que elija el usuario (la de su
  cabecera, si la tiene, como propuesta), y unirá en un contorno cerrado los elementos cuyos
  extremos coincidan dentro de una tolerancia (por defecto 1e-4 de la diagonal del dibujo); lo que
  no lee (bloques insertados, entidades fuera del plano XY, DXF binario) lo cuenta y lo dice.
- **RF-28** (no deseado): SI el DXF tiene varios contornos cerrados, ENTONCES EL SISTEMA pedirá al
  usuario cuál es la sección en vez de tomar el primero.
- **RF-29** (no deseado): SI ningún conjunto de elementos forma un contorno cerrado, ENTONCES EL
  SISTEMA dirá dónde está el hueco entre los extremos de la cadena más larga y su distancia.
- **RF-30** (evento): CUANDO el usuario elija «Export DXF...»/«Exportar DXF...», EL SISTEMA escribirá
  un DXF ASCII R12 con la sección como polilínea cerrada en la capa «SECTION» (las superficies, cada
  una en su capa, con la spec 006).

**API y fichero**

- **RF-36** (ubicuo): EL SISTEMA dará como operaciones con nombre de la API, sin ventana, leer la
  sección, ponerla, ponerla desde una plantilla, borrarla, comprobar unos vértices sin cambiar el
  proyecto, añadir, mover y borrar vértices, simplificar, limpiar, leer un DXF e importar y exportar
  la sección; la ventana las usa (spec 001, RF-35).
- **RF-37** (ubicuo): EL SISTEMA guardará la sección en el fichero `.ogrib` (versión 2 del formato) en
  unidades internas; un fichero de la versión 1 se abrirá con la sección por defecto (RF-32), y un
  proyecto sin sección se guardará y se abrirá como tal.
- **RF-38** (evento): CUANDO el usuario importe un DXF como «Drawing guides»/«Guías de dibujo», EL SISTEMA creará, en
  un paso que se deshace, anotaciones con las polilíneas marcadas (todas al abrir) en la vista de la sección, que no
  entran en el cálculo (decisión 35).
- **RF-39** (ubicuo): EL SISTEMA enganchará los puntos a los vértices y los tramos de las líneas, polilíneas, polígonos y
  rectángulos de anotación visibles en la vista, como a los de la sección (decisión 36).

## Requisitos no funcionales

- Validación geométrica: área y perímetro de un círculo de radio 5 convertido con 40 segmentos
  coinciden con los del polígono regular inscrito (área = ½·n·r²·sen(2π/n), perímetro =
  2·n·r·sen(π/n)) con error relativo < 1e-12; un DXF exportado y vuelto a importar da los mismos
  vértices con error < 1e-9 m.
- Contraste: la sección del Tutorial 01 del programa de referencia, tecleada en la tabla y leída de
  un DXF escrito con sus coordenadas, reproduce las coordenadas de su fichero (17 vértices, x
  264,5–277,5 y 303–320; captura 052); el DXF de su Tutorial 04 da un contorno cerrado.
- Rendimiento: mover un vértice de una sección de 400 vértices pone el cambio en el proyecto y
  redibuja la vista en menos de 400 ms (las cuñas las mide la spec 005).
- API: las operaciones de RF-36 están en `api.ops.OPERATIONS` y el inventario de la ventana dice cuál
  usa cada acción.
- Idiomas EN/ES en mensajes y en la barra de estado (las letras de opción no cambian con el idioma).

## UX

Guía de interfaz (`spec/constitution/guia-de-interfaz.md`): B1 (proyecto nuevo con sección), B2 (cada
cambio recalcula y redibuja: H4), B6 (órdenes sin sección deshabilitadas con su motivo), B7 (las
órdenes de dibujo en «Geometry»/«Geometría» y en el buscador; la letra de la barra de estado es un
atajo), B8 (entradas tolerantes: la entrada X,Y y las cajas de valores con unidad), B9 (deshacer en
lugar de confirmar el borrado o la sustitución de la sección), B12 (unidades junto a cada número).

- [x] La acción está en un menú y en el buscador de órdenes. (`menus.unreachable` vacío; tabla de acciones.)
- [x] Lo deshabilitado dice por qué. (`menus.silent_disabled` vacío; motivos de RF-33 y de las letras.)
- [x] Cada número lleva su unidad. (Cajas de valores, cabeceras de la tabla, coordenadas del cursor.)
- [x] Cambiar un vértice recalcula y redibuja. (Cada operación recalcula; la vista se redibuja en `refresh`.)
- [x] Las entradas numéricas seleccionan al entrar y validan en línea. (`ValueBox` de OGR-CoreBlock.)
- [x] Escape cancela solo la orden de dibujo en curso; todo se deshace. (`cancel_command`; cada edición, un paso.)
- [x] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro. (Capturas de la validación.)
- [x] Ningún nombre del programa de referencia (regla 9). (`test_rules`.)

## Casos límite

- Sección con un vértice repetido consecutivo: se quita y se avisa (RF-34); con dos tramos colineales
  o un tramo menor que la tolerancia: se acepta, y «Limpiar geometría» lo arregla (RF-17).
- Sección que se toca en un vértice sin cruzarse (forma de ocho): se rechaza como autointersección
  (RF-19).
- Sección con un tramo muy largo frente al resto (10⁴ veces): se acepta; el número de tramos para el
  probabilístico se controla en la spec 012.
- Círculo con menos de 8 segmentos o con longitud de segmento que daría menos de 8: se hace con 8 y
  se avisa (decisión de la propietaria del 2026-12-08).
- DXF con unidades distintas de metros: el usuario elige la unidad (RF-27); con bloques insertados:
  no se leen y se cuentan; con polilíneas 3D de cota constante: se leen en su X, Y.
- Coordenadas negativas, o sección muy lejos del origen (coordenadas UTM): se aceptan; los cálculos
  geométricos se hacen relativos al centro de la sección para no perder precisión.
- Borrar vértices hasta dejar menos de tres, o mover uno hasta que la sección se corte: se rechaza
  con el motivo y el proyecto no cambia.
- Proyecto sin sección: se guarda y se abre; las órdenes que la necesitan dicen por qué no están.
- Tabla o DXF con una sola fila, con texto en una celda o vacía: se dice la línea y el motivo.

## Fuera de alcance

- Varias excavaciones en un proyecto; secciones variables a lo largo del eje.
- La intersección de túneles se trata con el «truco» del pozo corto (spec 003), no con dos secciones.
- Superficies del terreno y de truncamiento (spec 006), sostenimiento (spec 009).
- Selector de vistas, reglas, varias vistas a la vez y herramientas de anotación (spec 011); la vista
  de esta spec es la que el selector mostrará como «Opening Section»/«Sección».
- Guardar la definición de los arcos para rehacerlos con otro número de segmentos (antiguo RF-10).
- Polilíneas «guía» de dibujo importadas de un DXF (antiguo RF-26): las anotaciones son de la 011. [Cambio del
  2026-12-23: entran, RF-38.]
- DXF binario y bloques insertados (decisión de la propietaria del 2026-12-08: lector propio).

## Criterios de finalización

- [x] Todos los RF con su test en verde y la suite entera en verde. (2026-12-08: 266 tests, serie.)
- [x] Las tres formas de entrada (ratón, tabla, DXF) y las tres de edición, demostradas a mano en los dos
  idiomas y los dos temas. (2026-12-08: la propietaria dio por buenas las capturas de la validación.)
- [x] La sección del Tutorial 01 reproducida desde la tabla y desde un DXF. (Tests.)

## Decisiones de la reevaluación

[DECIDIDO 2026-12-08, propietaria, en la reevaluación: (a) F9 sigue siendo «Calcular» (spec 001) y
SNAP pasa a Mayús+F9; (b) lector y escritor de DXF propios, sin dependencias; (c) un proyecto nuevo
abre un círculo de radio 5 m centrado en (0, 0) con 40 segmentos, y el Tutorial 01 queda como dato
de test, no como plantilla; (d) tolerancias de «Simplificar» y «Limpiar» de 1e-4 de la diagonal de
la sección, círculo con 8 segmentos como mínimo, aviso desde 400 vértices y máximo de 2000.]

El resto son respuestas de la reevaluación, para la revisión de la propietaria. El número es el de
la lista de la clarificación.

**Ambigüedades**

1. **Letras de opción (RF-3–RF-9).** OGR-GUI no tiene línea de órdenes: su barra de estado trae la
   entrada X,Y (`OgrStatusBar`), que solo lee puntos. Las letras (u, c, t, i, a) son atajos de las
   acciones del menú «Geometría» mientras se dibuja, y la ventana las acepta también escritas en la
   entrada X,Y seguidas de Intro. El indicador de qué se espera va en la barra de estado.
2. **«Por dos puntos, por desplazamiento relativo, por distancia y ángulo o a un punto dado»
   (RF-13).** Las cuatro formas son base y destino: el destino relativo o polar se escribe con `@`
   desde la base (OGR-GUI), y con un vértice elegido la base es ese vértice, así que un destino
   absoluto lo lleva a ese punto.
3. **«En el tramo más cercano» (RF-12).** El punto se proyecta sobre el tramo: añadir vértices no
   cambia la forma (para cambiarla se mueven después). Así lo hace la ayuda del programa de
   referencia, que habla de añadir vértices «al contorno».
4. **Diferencia de órdenes de magnitud (RF-21).** Se mide en el centroide: |c|máx > 10⁴ ·
   máx(|c|mín, diagonal). Con X ≈ 0 e Y ≈ 10⁶ avisa; con coordenadas UTM (X ≈ 6·10⁵, Y ≈ 4·10⁶)
   no, porque las dos son grandes (es el caso que la ayuda del programa de referencia describe).
5. **Numeración (RF-22).** «Menor X y menor Y» se lee como el orden lexicográfico (X y, si empatan,
   Y). La sección se guarda ya en ese orden, así que la numeración es el orden del fichero. Coincide
   con el Tutorial 01, cuyo primer vértice (264,5; 303) es el de menor X y menor Y.
6. **Arcos (RF-9).** «Por punto final y radio» tiene cuatro soluciones; se toma el arco menor y el
   signo del radio da el sentido (convención de CAD). Número de segmentos del arco por defecto: 10
   (el círculo, 40).
7. **Plantillas (RF-31).** La spec 001 dejó «circular, herradura o baúl, con sus dimensiones» sin
   definirlas. Se definen con un solo arco cada una (herradura: arco de más de media circunferencia
   cerrado por la solera; baúl: medio punto sobre hastiales verticales) y sus valores de partida, para
   revisión.
8. **Tolerancia de unión del DXF (RF-27).** Mismo criterio relativo que las otras dos (1e-4 de la
   diagonal del dibujo), editable en el diálogo de importación.

**Contradicciones**

9. **RF-10 frente a la regla 7.** Guardar la definición de cada arco «para poder rehacerlo» no tiene
   ninguna orden que lo use, y se rompe en cuanto se mueve un vértice del arco. El programa de
   referencia dice que los arcos «are actually made up of straight-line segments». Se retira (fuera
   de alcance).
10. **RF-11 frente a B9.** «Pedirá sustituir la existente» es una confirmación de algo que se deshace;
    B9 pide deshacer en vez de confirmar. Además, con la sección inicial (RF-32) preguntaría siempre.
    Sustituye sin preguntar y lo dice.
11. **RF-24 frente a la spec 001.** F9 era a la vez SNAP y «Calcular». Decidido por la propietaria
    (arriba, a).
12. **Barra de estado (spec 001, plan).** El plan de la 001 dejaba la barra de dibujo (`OgrStatusBar`)
    para «su vista», no para la ventana. Una vista con su propia barra de estado sería una segunda
    barra; la ventana pasa a usar `OgrStatusBar`, que es una `ElidingStatusBar` con los indicadores, y
    los huecos de la 001 se quedan. Se dice en el plan.
13. **H4 «ver las cuñas recalculadas» y el rendimiento.** Las cuñas son de la spec 005; aquí el cambio
    deja desfasado lo que haya registrado y lo recalcula el anfitrión de la 001. Los 400 ms miden el
    cambio y el redibujo; las cuñas los mide la 005.

**Casos límite sin cubrir**

14. **Proyecto sin sección.** RF-15 lo permite y nada decía qué pasa después: RF-33 (B6) y RF-37
    (fichero).
15. **Vértices repetidos y número de vértices.** RF-34, con las decisiones de la propietaria.
16. **Borrar o mover vértices hasta invalidar la sección.** Se rechaza con el motivo y no hay paso.
17. **Precisión con coordenadas UTM.** Los cálculos se hacen relativos al centro de la sección.
18. **Ficheros antiguos.** Un `.ogrib` de la versión 1 no tiene sección: toma la de por defecto, como
    toda sección que falta (spec 001, regla de conversiones).
19. **Escape.** Cancela solo la orden de dibujo en curso (y, dentro de un diálogo, solo el editor
    abierto); los vértices ya puestos en el proyecto se quitan con Ctrl+Z.

**Choques con la constitución**

20. **B1.** Un proyecto nuevo abre una sección (RF-32): era un hueco desde la spec 001.
21. **Regla 3.** Zoom y desplazamiento son gestos de la vista; la orden «Encuadrar todo» está en el menú
    (RF-35). Las letras y el menú contextual son atajos de acciones del menú «Geometría».
22. **Regla 7.** Cada opción mueve algo que un test mira: tolerancias (cuántos vértices quedan),
    segmentos (cuántos vértices salen), rejilla (si se dibuja, con qué separación y color), enganches
    (dónde cae el punto), unidad del DXF (las coordenadas leídas).
23. **Regla 9.** Las capas del DXF y los textos no nombran el programa de referencia; el Tutorial 01 se
    cita como «el tutorial de inicio rápido del programa de referencia» y sus coordenadas se
    transcriben como números a los tests (respuesta a la duda de la spec 005 para esta spec).

**Desfasado**

24. **«Superficie del terreno, superficie de truncamiento o polilínea guía» (RF-26) y «si existen, las
    superficies» (RF-30).** No existen hasta la spec 006: aquí solo la sección; la 006 añade las suyas
    a la elección y al DXF. La «polilínea guía» sale (anotaciones, 011).
25. **«Junto con el sostenimiento» (RF-15).** No existe hasta la spec 009: el borrado es un paso único
    que la 009 ampliará.
26. **Menú «Boundaries».** La 001 fijó «Geometry»/«Geometría» (decisión 18); las órdenes de esta spec
    van allí, salvo importar y exportar DXF, que van en «File»/«Archivo», y la rejilla, los
    enganches, los límites de vista y el encuadre, en «View»/«Ver».
27. **Vista «Opening Section».** El área de vistas y el selector son de la 011; esta spec trae la vista
    de la sección como zona central de la ventana, y la 011 la pondrá en su selector.
28. **Dependencias.** No faltaba ninguna en la tabla. Se apuntan las piezas de OGR-GUI y OGR-CoreBlock
    que se usan, ya incluidas en las etiquetas fijadas.

## Decisiones del cambio del 2026-12-20 (Revisión 01)

29. **Lo tecleado en el dibujo durante una orden va a la entrada X,Y** (RF-3, y las órdenes de las specs 006 y 011
    que toman puntos igual). La revisión movió la superficie del terreno con un clic en el punto base y «7,71»
    tecleado: el clic da el foco a la vista, las teclas llegaban a ella y se perdían, la entrada quedaba vacía y la
    orden seguía esperando sin que nada lo dijera. La guía de Block lo prohíbe (B7: ninguna orden depende del foco).
    Ahora, mientras hay una orden en curso, un carácter tecleado con el foco en el dibujo da el foco a la entrada X,Y
    de OGR-GUI y entra en ella (un filtro de eventos de la ventana sobre la vista, `_TypingToEntry`), y empezar una
    orden da el foco al dibujo, para que lo tecleado justo después de elegirla en el menú llegue también. No cambia:
    las teclas sin texto (Intro termina la orden en el dibujo, Escape la cancela), las que llevan Ctrl o Alt, y las
    letras de opción, que siguen siendo atajos de la ventana mientras la orden las admite (decisión 1): pulsadas en
    el dibujo ejecutan su opción; escritas en la entrada, son letras que se dan con Intro. Una letra que la orden no
    admite en ese paso no es atajo: entra en la entrada, y con Intro la entrada dice por qué no la lee. Un campo del
    panel lateral o de un diálogo conserva sus teclas (llevar a la entrada las de cualquier sitio impediría escribir
    en ellos con una orden en curso), y con la barra de estado oculta no hay entrada: las teclas no hacen nada, como
    antes. Descartado: una línea de órdenes propia que tome las teclas de toda la ventana (decisión 1: dos entradas
    en la suite). Lo prueba `tests/test_typing_to_entry.py` con eventos reales (en rojo sin el filtro: la superficie
    no se movía).

## Decisiones del cambio del 2026-12-21 (Revisión 01, R01-09)

La revisión hizo el tutorial de inicio rápido del programa de referencia a mano. Su texto da los vértices en columnas
«X Y» separadas por espacio («264.5 303») y dice que x e y se separan con un espacio o una coma; la entrada los
rechazaba, el texto rechazado se quedaba y lo siguiente se pegaba detrás («…306277.5 317a»), la vista no seguía a los
vértices (a 270 m del círculo inicial) y el aviso anterior quedaba pegado a la petición de la orden.

30. **Un espacio separa x e y, como la coma; el decimal es siempre el punto** (RF-3). Decidido por la propietaria el
    2026-12-21. La entrada es de OGR-GUI, cuya spec 006 fijó el 2026-11-28 (criterio de la propietaria) que solo la
    coma separa; esta decisión lo cambia para la entrada X,Y, y se pide a OGR-GUI que enmiende su spec 006 y su D-7
    (`Promps/2026_12_21_infrablock_pide_ogr_gui_espacio_seleccion_y_recorte.md`, blanda). Aquí, una copia local
    (`gui/point_entry.py`): sin coma ni «<», dos números separados por blancos (espacios, o un tabulador pegado) se
    escriben con una coma y van al lector de OGR-GUI, que lee los números y rechaza lo demás con sus reglas. Así
    «264.5 303», «264.5, 303» y «264.5,303» son el mismo punto, «@13 0» es relativo, «1,5» sigue siendo (1, 5), y se
    siguen rechazando el punto y coma, la coma decimal («264,5 303»: la coma separa «264» de «5 303», que no es un
    número), uno o tres números. El motivo dice las dos formas: «Escribe un punto como x, y o x y con punto decimal
    (1.5, 2.5 o 1.5 2.5), @dx, dy o @distancia<ángulo.»; la ayuda de la entrada, también. `StatusBar` toma el Intro
    de la entrada en lugar del de OGR-GUI y emite sus mismas señales. Lo prueba `tests/test_typed_points.py` (con el
    lector de OGR-GUI solo, «264.5 303» se rechazaba). [Cambio del 2026-12-22: OGR-GUI 0.2.7 lo hace igual, con el
    mismo motivo y la misma ayuda, y llega con la `v0.1.25` del núcleo; se quitan `gui/point_entry.py` y
    `gui/status_bar.py` (spec 001, decisión 61). Los tests siguen, sobre la entrada de OGR-GUI.]
31. **Lo rechazado queda seleccionado** (RF-3). Al rechazar, la entrada conserva el texto (D-14 de OGR-GUI), lo
    selecciona entero y se queda con el foco: lo siguiente que se teclea lo sustituye; una flecha o un clic quitan la
    selección para corregirlo. Copia local, pedida a OGR-GUI con la anterior. [Cambio del 2026-12-22: en OGR-GUI 0.2.7;
    la copia se quitó (spec 001, decisión 61).]
32. **La vista sigue a lo que se dibuja** (RF-35). Cuando el último punto de lo que dibuja la orden (sus vértices, los
    del arco, la base de un movimiento) queda fuera de la vista, la vista se centra en el rectángulo de lo dibujado en
    la orden, a la misma escala si cabe con el margen de «Encuadrar todo» y alejándose si no; nunca acerca, y no cuenta
    la sección que se va a sustituir (con ella, una sección a 270 m del círculo inicial quedaría diminuta). Lo que ya
    se ve no la mueve. Al cerrar, como antes: la sección nueva se encuadra si la vista no se tocó a mano
    (`SectionView.follow`, llamada en `command_changed`). Descartado: llamar a «Encuadrar todo» en cada vértice.
33. **El mensaje de la barra no queda debajo de otro texto** (RF-3, RF-35). `ElidingStatusBar` de OGR-GUI recorta el
    mensaje con «…» donde empiezan los indicadores, con dos defectos, de OGR-GUI (regla 6, dichos en la petición):
    busca los indicadores con `findChildren(QWidget, "", …)`, que en PySide6 solo encuentra los hijos **sin nombre**
    (los rótulos de esta ventana lo tienen: `slot_command`, `analysis_notes`…), y solo recorta al mostrar el mensaje y
    al cambiar la barra de tamaño, no cuando un rótulo permanente crece, se mueve, se enseña o se oculta. El mensaje se
    recortaba al sitio de la izquierda de SNAP y Qt lo cortaba a ras de la petición de la orden, sin «…»
    («…@distance<angEnter a vertex [u=undo…»). Aquí (`gui/status_bar.py`, copia local): el sitio cuenta todos los
    hijos, y un filtro de eventos en cada uno vuelve a recortar el mensaje cuando cambia, con el tiempo que le queda.
    [Cambio del 2026-12-22: OGR-GUI 0.2.7 corrige los dos defectos (`message_room` cuenta todos los widgets y
    `fit_message` recorta otra vez); la copia se quitó (spec 001, decisión 61) y los tests siguen, sobre su barra.]
34. **El botón derecho en la vista de la sección** (RF-3–RF-17). Atajos de las acciones del menú «Geometría» (regla 3),
    con su estado y el motivo de lo gris: con una orden de dibujo en curso, sus opciones de ese paso (deshacer
    vértice, cerrar, tabla, círculo, arco), «Terminar orden» y «Cancelar orden» (el texto del tutorial de inicio rápido
    del programa de referencia los pone en ese menú mientras se dibuja); sin orden, sobre una superficie, sus órdenes
    (spec 006, decisión 18); sobre la sección (dentro o a 8 píxeles de su contorno), «Añadir vértices», «Mover
    vértices», «Borrar vértices», «Simplificar…», «Limpiar…» y «Borrar sección»; en otro sitio, ninguno, como antes.
    En un diseñador manda su menú (spec 009, decisión 34). Lo prueba `tests/test_geometry_menu.py`.

## Decisiones del cambio del 2026-12-23 (Revisión 01, R01-35)

35. **Las guías son anotaciones** (RF-38). Cada contorno cerrado, un polígono; cada cadena abierta, una polilínea; en gris
    y con trazo fino, para que no se confundan con la sección. No hay marca de «guía» en el fichero: se editan, ocultan y
    borran como las demás. En el diálogo del DXF son un destino más, con una casilla por pieza y «Select All» y «Clear
    All». En la API, una operación propia, `dxf_guides`: `dxf_import` toma una sola pieza. Descartado: importar solo una,
    como la sección; un plano se calca entero.
36. **Se engancha a toda anotación de tramos rectos visible** (RF-39), venga o no de un DXF: lo dibujado a mano también
    sirve de guía. No a los círculos, los textos ni las cotas. La vista da al motor de enganches solo lo que está cerca
    del cursor, porque él mira cada tramo y un plano puede tener miles; el punto que sale es el mismo que con todos.
37. **La unión de líneas, en segundos** (RF-27). Tras cada unión se volvían a comparar todas las parejas: el tiempo crecía
    con el cubo del número de líneas (800 líneas, 4,6 s; unas 5000, del orden de veinte minutos con la ventana parada). Los
    extremos se buscan ahora en una tabla de celdas del tamaño de la tolerancia: 800 líneas, 0,02 s; 10 000, 0,3 s. El
    resultado es el mismo, pieza a pieza y en el mismo orden (`tests/test_tracing.py`, 150 dibujos al azar contra el
    procedimiento anterior).

## Dudas abiertas

- [DECIDIDO 2026-12-08, propietaria: tolerancias por defecto de «Simplificar» y «Limpiar»: 1e-4 de la
  diagonal del rectángulo que envuelve la sección.]
- [DECIDIDO 2026-12-08, propietaria: círculo con 8 segmentos como mínimo; aviso desde 400 vértices y
  máximo de 2000.]
- [DECIDIDO 2026-12-08, propietaria: lector y escritor de DXF propios, sin dependencias nuevas ni
  piezas compartidas.]
- [DECIDIDO 2026-12-08, en la reevaluación, para revisión: el orden antihorario del sostenimiento
  entre dos puntos de la sección es de la spec 009; esta spec normaliza la sección a antihoraria
  (RF-20) y numera sus tramos (RF-22), que es lo que la 009 necesita para decidir.]
