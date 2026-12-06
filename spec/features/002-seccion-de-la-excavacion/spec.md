# Spec 002 — Sección de la excavación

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

Fase 1 del roadmap de Block (`../../00_ROADMAP.md` desde la carpeta del
repositorio; no se versiona).

| Dependencia | Dónde | Tipo | Hecha cuando |
|---|---|---|---|
| I-001 Ventana, proyecto y esqueleto del programa | este repositorio | **dura** | `001-ventana-proyecto-y-esqueleto` está en `spec/completed/` y marcada en el roadmap («Hecho») |

La necesitan (dependencia dura): I-003, I-005.

Última reevaluación: ninguna todavía (se hace con `/sdd-clarify` antes del plan,
y otra vez si cambia alguna dependencia).

## Contexto y objetivo

El modelo de OGR InfraBlock es una **sección transversal** de la excavación, perpendicular a su eje,
que se extruye a lo largo de él con sección constante (hipótesis del análisis de cuñas en
excavaciones: Hoek y Brown 1980; Hoek, Kaiser y Bawden 1995, capítulos de inestabilidad
controlada por la estructura). Todo lo demás son
datos. En el programa de referencia la sección se dibuja con el ratón o por una línea de órdenes
(«Enter vertex [t=table, i=circle, esc=cancel]»), con tabla de coordenadas, arcos y círculos
convertidos en polilínea (40 segmentos por defecto, o una longitud aproximada de segmento de 0.1),
desde DXF, y se edita añadiendo, moviendo y borrando vértices, con rejilla, enganches y límites de
vista (análisis de interfaz del programa de referencia, `../Referencias/`, capturas 014, 052,
110–112; su ayuda, temas de geometría). Esta spec define la sección, su dibujo, su edición, su
validación y su intercambio en DXF 2D. Las superficies del terreno y de truncamiento usan las mismas
herramientas y se especifican en la spec 006.

## Usuarios / actores

- Geotécnico que copia la sección de un plano (DXF) o la teclea desde una tabla.
- Proyectista que prueba variantes de la sección (ensanchar el hastial, rebajar la bóveda).

## Historias de usuario

- H1: Como geotécnico quiero importar la sección de un DXF y elegir qué polilínea es la excavación.
- H2: Como geotécnico quiero teclear o pegar las coordenadas en una tabla.
- H3: Como geotécnico quiero dibujar un círculo o un arco por centro y radio sin calcular a mano sus
  vértices.
- H4: Como proyectista quiero mover, añadir o borrar vértices y ver las cuñas recalculadas.
- H5: Como usuario quiero que el programa me diga por qué una sección no es válida.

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
  aceptará vértices con el ratón y por la entrada X,Y de OGR-GUI (absolutos, relativos `@dx, dy` y
  polares `@d<ángulo`).
- **RF-4** (evento): CUANDO el usuario pulse «u» o «Undo vertex»/«Deshacer vértice» durante el
  dibujo, EL SISTEMA quitará el último vértice introducido.
- **RF-5** (evento): CUANDO el usuario pulse «c», «Close»/«Cerrar» o haga clic sobre el primer
  vértice, EL SISTEMA cerrará la sección sin repetir el primer vértice.
- **RF-6** (evento): CUANDO el usuario pida la tabla («t» o «Coordinate Table»/«Tabla de
  coordenadas»), EL SISTEMA abrirá una tabla X, Y con los vértices ya introducidos, con insertar,
  borrar y añadir filas, cortar, copiar, pegar desde una hoja de cálculo e importar y exportar texto
  separado por comas, tabuladores o espacios.
- **RF-7** (evento): CUANDO la tabla aceptada describa una polilínea cuyo primer vértice coincida con
  el último, EL SISTEMA añadirá la sección cerrada y saldrá de la orden.
- **RF-8** (evento): CUANDO el usuario pida un círculo («i»), EL SISTEMA lo definirá por centro y
  punto o por centro y radio, y lo convertirá en polilínea por número de segmentos (40 por defecto)
  o por longitud aproximada de segmento (0.1 m por defecto).
- **RF-9** (evento): CUANDO el usuario pida un arco («a») durante el dibujo, EL SISTEMA lo definirá
  desde el último vértice por tres puntos, por centro y ángulo o por punto final y radio, y lo
  convertirá en polilínea con el número de segmentos elegido.
- **RF-10** (ubicuo): EL SISTEMA guardará con la sección, para cada tramo convertido desde un arco o
  un círculo, su definición original, para poder rehacerlo con otro número de segmentos.
- **RF-11** (ubicuo): EL SISTEMA tendrá una sección única por proyecto; añadir otra pedirá sustituir
  la existente (se deshace con Ctrl+Z).

**Edición**

- **RF-12** (evento): CUANDO el usuario elija «Add Vertices»/«Añadir vértices», EL SISTEMA insertará
  cada punto picado en el tramo más cercano de la sección o de una superficie.
- **RF-13** (evento): CUANDO el usuario elija «Move Vertices»/«Mover vértices», EL SISTEMA moverá
  los vértices elegidos (uno o por ventana) por dos puntos, por desplazamiento relativo, por
  distancia y ángulo o a un punto dado.
- **RF-14** (evento): CUANDO el usuario elija «Delete Vertices»/«Borrar vértices», EL SISTEMA borrará
  los vértices elegidos (uno o por ventana) y redibujará la sección con los que quedan.
- **RF-15** (evento): CUANDO el usuario elija «Delete Opening Section»/«Borrar sección», EL SISTEMA
  la borrará junto con el sostenimiento que depende de ella, y todo volverá con un solo Ctrl+Z.
- **RF-16** (evento): CUANDO el usuario elija «Simplify Boundary...»/«Simplificar contorno...», EL
  SISTEMA quitará los vértices cuya distancia a la recta de sus vecinos sea menor que una tolerancia
  dada, y dirá cuántos quitó.
- **RF-17** (evento): CUANDO el usuario elija «Geometry Cleanup...»/«Limpiar geometría...», EL
  SISTEMA unirá vértices más próximos que una tolerancia, quitará los repetidos y los tramos de
  longitud nula y los colineales, y dirá qué cambió.

**Validación**

- **RF-18** (no deseado): SI la sección queda abierta, tiene menos de tres vértices o área nula,
  ENTONCES EL SISTEMA no la aceptará y dirá el motivo.
- **RF-19** (no deseado): SI la sección se corta a sí misma, ENTONCES EL SISTEMA no la aceptará y
  marcará en la vista el punto de cruce.
- **RF-20** (ubicuo): EL SISTEMA guardará la sección en sentido antihorario y la reorientará si se
  introduce en sentido horario, sin avisar como error.
- **RF-21** (no deseado): SI las coordenadas X e Y difieren en más de cuatro órdenes de magnitud en
  valor absoluto, ENTONCES EL SISTEMA avisará del riesgo numérico y propondrá trasladarlas.
- **RF-22** (ubicuo): EL SISTEMA aceptará secciones no convexas (herraduras con solera, baúles con
  contrabóveda escalonada) y numerará sus tramos en orden antihorario desde el vértice de menor X y
  menor Y, numeración que usan el sostenimiento (spec 009) y el probabilístico (spec 012).

**Ayudas de dibujo**

- **RF-23** (ubicuo): EL SISTEMA tendrá rejilla de puntos o líneas con separación y color
  configurables, que desaparezca al alejarse lo bastante para no tapar el modelo.
- **RF-24** (ubicuo): EL SISTEMA tendrá enganche a vértices, a tramos, a la rejilla y a líneas de
  extensión, y modo ortogonal, conmutables desde la barra de estado (SNAP, GRID, ORTHO, OSNAP de
  OGR-GUI) y con F9, F8 y F3.
- **RF-25** (evento): CUANDO el usuario elija «View Limits...»/«Límites de vista...», EL SISTEMA
  encuadrará la vista de modo que contenga el rectángulo dado.

**DXF 2D**

- **RF-26** (evento): CUANDO el usuario importe un DXF, EL SISTEMA mostrará una vista previa de sus
  polilíneas y dejará asignar cada una a sección, superficie del terreno, superficie de
  truncamiento (spec 006) o polilínea guía de dibujo.
- **RF-27** (ubicuo): EL SISTEMA leerá polilíneas ligeras y antiguas, líneas y arcos del DXF, y unirá
  en un contorno cerrado los elementos cuyos extremos coincidan dentro de una tolerancia.
- **RF-28** (no deseado): SI el DXF tiene varios contornos cerrados, ENTONCES EL SISTEMA pedirá al
  usuario cuál es la sección en vez de tomar el primero.
- **RF-29** (no deseado): SI ningún conjunto de elementos forma un contorno cerrado, ENTONCES EL
  SISTEMA dirá dónde está el hueco mayor entre extremos y su distancia.
- **RF-30** (evento): CUANDO el usuario exporte a DXF 2D, EL SISTEMA escribirá la sección y, si
  existen, las superficies, cada una en su capa con nombre.

## Requisitos no funcionales

- Validación geométrica: área y perímetro de un círculo de radio 5 convertido con 40 segmentos
  coinciden con los del polígono regular inscrito (área = ½·n·r²·sen(2π/n)) con error relativo
  < 1e-12; un DXF exportado y vuelto a importar da los mismos vértices con error < 1e-9 m.
- Contraste: la sección del Tutorial 01 del programa de referencia, tecleada en la tabla, reproduce
  las coordenadas de su captura 052 (x 264–278, y 303–320).
- Rendimiento: mover un vértice redibuja la sección y recalcula las cuñas en menos de 400 ms con
  secciones de hasta 400 vértices.
- API: añadir, editar, validar, simplificar, importar y exportar la sección son operaciones con
  nombre de la API (spec 015).
- Idiomas EN/ES en mensajes y en la línea de órdenes (las letras de opción no cambian con el idioma).

## UX

Guía de interfaz (`spec/constitution/guia-de-interfaz.md`): B2 (cada cambio recalcula: H4), B7 (las
órdenes de dibujo en «Geometry»/«Geometría» y en el buscador; la letra de la línea de órdenes es un
atajo), B8 (entradas tolerantes: coma decimal, la entrada X,Y de OGR-GUI), B9 (deshacer en lugar de
confirmar el borrado de la sección), B6 (orden de editar deshabilitada sin sección, con su motivo).

- [ ] La acción está en un menú y en el buscador de órdenes.
- [ ] Lo deshabilitado dice por qué.
- [ ] Cada número lleva su unidad.
- [ ] Cambiar un vértice recalcula y redibuja.
- [ ] Las entradas numéricas seleccionan al entrar y validan en línea.
- [ ] Escape cancela solo la orden de dibujo en curso; todo se deshace.
- [ ] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro.

## Casos límite

- Sección con un vértice repetido consecutivo, con dos tramos colineales o con un tramo de longitud
  menor que la tolerancia: se limpia o se avisa (RF-17).
- Sección que se toca en un vértice sin cruzarse (forma de ocho): se rechaza como autointersección.
- Sección con un tramo muy largo frente al resto (10⁴ veces): se acepta; el número de tramos para el
  probabilístico se controla en la spec 012.
- Círculo con 3 segmentos o con longitud de segmento mayor que el radio: se acepta con el mínimo de 8
  segmentos y se avisa (ver Dudas).
- DXF con unidades distintas de metros, con bloques insertados o con polilíneas 3D de cota constante.
- Coordenadas negativas, o sección muy lejos del origen (coordenadas UTM).

## Fuera de alcance

- Varias excavaciones en un proyecto; secciones variables a lo largo del eje.
- La intersección de túneles se trata con el «truco» del pozo corto (spec 003), no con dos secciones.
- Superficies del terreno y de truncamiento (spec 006), sostenimiento (spec 009).
- Herramientas de anotación (spec 011).

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Las tres formas de entrada (ratón, tabla, DXF) y las tres de edición, demostradas a mano en los dos
  idiomas y los dos temas.
- La sección del Tutorial 01 reproducida desde la tabla y desde un DXF.

## Dudas abiertas

- [NECESITA ACLARACIÓN: tolerancias por defecto de «Simplificar» y «Limpiar» (¿1 mm, o relativa al
  tamaño de la sección, p. ej. 1e-4 de la diagonal?).]
- [NECESITA ACLARACIÓN: número mínimo de segmentos al convertir un círculo (propuesta: 8) y número
  máximo de vértices de una sección.]
- [NECESITA ACLARACIÓN: ¿se usa la pieza de lectura de DXF de otro programa de la suite (OGR Slip2D,
  OGR FEM2D) o una propia? Si se comparte, debería ir a OGR-GUI o a un paquete común.]
- [NECESITA ACLARACIÓN: el programa de referencia exige el orden antihorario del sostenimiento entre
  dos puntos de la sección; ¿basta con normalizar la sección a antihoraria (RF-20) o se deja elegir
  el sentido al poner el sostenimiento?]
