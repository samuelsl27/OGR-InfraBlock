# Spec 011 — Vistas

> Estado: aprobada (2026-12-11) tras la reevaluación; hecha el mismo día. La propietaria pidió reevaluarla contra el código, la
> bibliografía y la documentación, y seguir con plan, tareas e implementación hasta completarla. Las tres dudas
> abiertas se cierran con la evidencia de la referencia en «Decisiones de la reevaluación» (1 a 40), para su
> revisión.
>
> **Hecha (2026-12-11).** Validada con 823 tests en verde, 65 de esta spec (`tasks.md`, «Validación»); la propietaria
> confirmó C-014 y C-015 con la `v0.1.2`, dio por buenas las decisiones de la reevaluación (1 a 40) y las capturas, y
> la cerró. La anomalía del test de tiempos de la 010 (anotada en la validación) queda para ella.
>
> **Cambio del 2026-12-11** (tras cerrarla, a petición de la propietaria, sin spec aparte): OGR-CoreBlock respondió a la
> petición de la decisión 36 con la `v0.1.3` (fijada en el commit `6127a56`). Los bulones sueltos se mueven con asas
> en 3D, los extremos de la medida se arrastran con enganche, los bulones dan su dato emergente en 3D, los paneles de un
> eje de 70° o más se rotulan como la referencia y las cámaras se fijan con la función pública (RF-2, RF-13, RF-16,
> RF-18 cambiados; decisiones 41 a 48; tareas T19 a T27). Las reglas de los paneles ortogonales siguen fuera: las de
> OGR-CoreBlock numeran a lo largo de la pantalla y en dos paneles darían −Z (decisión 46, devuelto a OGR-CoreBlock).
> La propietaria pidió el 2026-12-11 redactar spec, plan y tareas del cambio e implementarlo entero. Implementado y
> validado el mismo día (T19 a T27; `tasks.md`, «Validación del cambio del 2026-12-11»). Las decisiones 41 a 48 y las
> capturas quedan para su revisión.
>
> **Cambio del 2026-12-11 (2)**: OGR-CoreBlock publicó la `v0.1.4` (su RF-38: las reglas toman el signo y el nombre de
> los ejes del programa), fijada aquí en el commit `4449d97`. La propietaria pidió seguir con el aviso: las reglas de
> los paneles ortogonales entran (RF-6 cambiado; decisiones 49 a 53; tareas T28 a T30). La decisión 53 corrige una
> anomalía de esta spec hallada con las reglas: el alzado no seguía el trend del eje.
>
> **Cambio del 2026-12-17** (por el aviso de OGR-CoreBlock de la `v0.1.14`, con lo de la `v0.1.12`): la vista 3D
> encuadra el túnel con sus cuñas y tiene «Encuadrar todo» en su menú contextual (decisión 54; tareas T31 y T32).
>
> **Cambio del 2026-12-20** (tras cerrarla, a petición de la propietaria): defecto de la Revisión 01 (R01-26). La vista
> 3D no se repintaba tras un cambio hasta que se movía con el ratón: el defecto era de OGR-CoreBlock (de la `v0.1.3` a
> la `v0.1.9`) y su `v0.1.10` lo corrigió; este programa lo lleva desde la `v0.1.14`. Lo nuevo aquí es el test de la
> ventana (decisión 55; tareas T33 y T34). Ningún archivo de `ogr_infrablock/` cambia.
>
> **Cambio (2) del 2026-12-20** (tras cerrarla, a petición de la propietaria): defecto de experiencia de uso de la
> Revisión 01 (R01-07). El panel de la vista se quedaba con 567 px en todas las vistas (también en la sección, donde
> dice una línea) y la lista de cuñas con 56. Ahora el panel del eje y el de la vista toman el alto de su contenido y
> la lista el resto (decisión 56); en los diseñadores de sostenimiento el panel de la vista ofrece qué cuñas y qué
> bulones dibujan, y «Wedge Visibility» decide también las cuñas del diseñador de perímetro (RF-12 cambiado; decisión
> 57); y el reparto de los paneles se recuerda (decisión 58). Tareas T35 a T38. La tabla de cuñas es de la spec 005
> (decisión 18).
>
> **Cambio (3) del 2026-12-20** (tras cerrarla, a petición de la propietaria): el sostenimiento en las vistas 3D
> (Revisión 01, R01-08). Todo bulón tiene su menú (editar, borrar, propiedades) y su doble clic (decisión 59); los
> diagramas de fuerza de los bulones y sus intersecciones con las cuñas, con dos órdenes y su leyenda (decisión 60); la
> gunita de perímetro translúcida en su color (decisión 61); y el dato emergente de un bulón con su longitud en la cuña,
> su anclaje, su fuerza y su eficiencia (RF-18 ampliado; decisión 62). Tareas T39 a T42. Lo de los diseñadores es de la
> spec 009 (decisiones 34 a 39).
>
> **Cambio (4) del 2026-12-21** (tras cerrarla, a petición de la propietaria; Revisión 01, R01-28): las aristas de las
> cuñas con contornos (decisión 63) y los nombres de las vistas de un eje empinado y de la planta de un pozo, sin rótulo
> arriba (decisión 64). Tareas T43 y T44. Los bulones en 3D, a 3:1 del lienzo (spec 001, decisión 59).
>
> **Cambio (5) del 2026-12-22** (tras cerrarla, a petición de la propietaria; Revisión 01, R01-10): el número de cada
> cuña junto a su vértice (RF-26, decisión 65), los contornos con el color exacto de la leyenda (RF-17 ampliado, decisión
> 66), la leyenda ajustada al rango central (RF-27, decisión 67) y la cuña entera en cada panel de «Multi Perspective»,
> que ya lo estaba y tiene ahora su test (decisión 68); las caras sin valores, en gris (decisión 69). Tareas T45 a T50. Los colores de las cuñas son de la spec 005
> (decisión 21).
>
> **Cambio (6) del 2026-12-23** (tras cerrarla, a petición de la propietaria; Revisión 01, R01-35): una imagen puesta a
> escala por dos puntos conocidos (RF-28, decisiones 70 y 71, formato 18), pintada bajo la sección (decisión 72), que no
> se mueve por descuido ni tapa los menús de lo calcado (decisión 73) y que se lee una sola vez (decisión 74). Tareas T51
> a T55. Las guías de un DXF son de la spec 002 (decisiones 35 a 37). Dependencias comprobadas ese día (regla 10): las de
> la tabla, sin cambios, con la `v0.1.25` fijada.
>
> **Cambio (7) del 2026-12-24** (tras cerrarla, a petición de la propietaria, por el aviso de OGR-CoreBlock de la
> `v0.1.27`): los números junto al vértice y los contornos sin luz los dibuja el núcleo; se quita la copia local
> (decisión 75). RF-17 y RF-26 no cambian. Tareas T56 y T57.

## Dependencias

> **Se comprueban antes de empezar cualquier fase de esta spec** (clarificación,
> plan, tareas, implementación), como dice la regla 10 de `AGENTS.md`. Si una
> dependencia **dura** no está hecha, no se empieza: se avisa a la propietaria
> con la lista de lo que falta. Una **blanda** no bloquea: la spec se hace sin
> ella y la conecta cuando llega (el plan dice cómo). Antes del plan, además, la
> spec se **reevalúa** contra el estado actual del código y de las specs de las
> que depende (`/sdd-clarify`): el software avanza y lo escrito hoy puede haber
> quedado atrás.

Fase 3 del roadmap de Block (`../../00_ROADMAP.md` desde la carpeta del
repositorio; no se versiona).

| Dependencia | Dónde | Tipo | Hecha cuando |
|---|---|---|---|
| C-014 Widget de estereográfica | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta fijada trae su código (ver abajo) |
| C-015 Vista 3D de bloques | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta fijada trae su código (ver abajo) |
| I-005 Cuñas de perímetro y de frente | este repositorio | **dura** | `005-cunas-de-perimetro-y-de-frente` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-006 Superficies y truncamiento | este repositorio | blanda (ya está) | las caras de recorte en otro color en 3D (su RF-22) y las superficies extruidas |
| I-007 Agua | este repositorio | blanda (ya está) | los contornos de presión sobre las caras de junta (su RF-15) |
| I-008 Tensiones in situ | este repositorio | blanda (ya está) | los contornos de tensión sobre las caras de junta (sus RF-19 y RF-20), con `wedge_stress_get` |
| I-009 Sostenimiento | este repositorio | blanda (ya está) | los bulones en 3D con su visibilidad (su RF-27), mover los bulones sueltos (su RF-14), los datos emergentes de un bulón |
| I-010 Escalado y filtros | este repositorio | blanda (ya está) | la «s» en 3D, el menú contextual de una cuña en 3D y las cuñas filtradas en gris (su RF-8, RF-10, RF-14) |
| I-012 Probabilístico, I-013 Orientación del túnel | este repositorio | blandas | traen sus vistas (Ctrl+0 y Ctrl+9) al selector de esta spec |

Comprobada el 2026-12-11: C-014 y C-015 están «Hecho» (2026-12-07) en el roadmap de OGR-CoreBlock, cuya columna
«Versión» las pone en la 0.2.0; su código (`ogr_coreblock.ui.stereonet`, `ogr_coreblock.ui.view3d`) viene ya en la
etiqueta fijada `v0.1.2` (el `CHANGELOG.md` de OGR-CoreBlock lo publica en la `v0.1.0`, y el `.venv` lo importa). Se
usan con la `v0.1.2` por la misma decisión de la propietaria del 2026-12-08 para las specs 003, 004 y 007, confirmada
para la 009 y la 010 el 2026-12-09 (regla 10, punto 2: el código de la dependencia está en la etiqueta fijada aunque
la columna diga una versión posterior); **confirmado por la propietaria para esta spec el 2026-12-11**. I-005 a I-010
están en `spec/completed/` y el roadmap las marca «Hecho». El mapa del roadmap de Block (fila I-011: C-014, C-015;
I-005) coincide con esta tabla; las blandas que añade la reevaluación son lo que las specs 006 a 010 dejaron aquí.

Comprobada otra vez el 2026-12-11 para el cambio (decisiones 41 a 48): lo que usa es el cambio del 2026-12-11 de C-015
(sus RF-23 a RF-37: segmentos que se eligen, asas, dato emergente de un segmento, reglas, nombres de panel,
`set_camera`, `set_data(..., keep_cameras=True)`), publicado en la `v0.1.3` de OGR-CoreBlock (PR #31 y #32) y fijado aquí
en el commit `6127a56` (suite entera: 823 pasados, 0 fallos). El roadmap de OGR-CoreBlock lo da «Implementado … y
publicado en la `v0.1.3`», con la serie de tiempos y la demostración manual pendientes. Para esta spec era una
dependencia **blanda** (decisión 36: «esta spec funciona sin ella»), así que no bloquea; C-014 y C-015 siguen «Hecho»
y en la etiqueta fijada.

La necesitan (dependencia dura): I-012, I-014.

Última reevaluación: 2026-12-11, por segunda vez, para el cambio: contra OGR-CoreBlock `v0.1.3`
(`ogr_coreblock.ui.view3d`: `Segments3D` con `pickable` y `tips`, `Handle3D`, `View3DData.handles`, `panel_names`,
`ruler_origin` y `ruler_unit`, `View3DOptions.show_rulers`, `View3DWidget.set_camera`, `set_data(..., keep_cameras)`,
`segment_at`, `handle_at` y las señales `segment_selection_changed`, `handle_moved`, `handle_released` y
`handle_cancelled`), el aviso de OGR-CoreBlock (`../../Promps/2026_12_11_coreblock_avisa_infrablock_v0.1.3.md`), el
código de esta spec tal como quedó al cerrarla y la ayuda del programa de referencia («Perimeter Support: Spot
Bolts», «End Support: Spot Bolts», «Length and Angle Measurement», «Snap», «Data Tips», «3D Wedge View», «3D
Coordinates»). La primera, el 2026-12-11 (`/sdd-clarify`), contra las specs 001 a 010 terminadas y su código (la vista de la
sección y sus modos de diseñador —`gui/section_view.py`, `gui/support_window.py`, Ctrl+1, Ctrl+7, Ctrl+8—, los paneles
acoplables del eje y de las cuñas —«hasta que la 011 traiga el panel lateral»—, la estereográfica de «Datos de
entrada» —`gui/joints_tab.py`—, el resultado «wedges» —cada cuña con su vértice, su región, su dirección, sus juntas,
sus recortes, su escala y los bulones que actúan con su cabeza y su final—, los sólidos de las cuñas como semiespacios
de OGR-CoreBlock —`core/wedges/solid.py`—, `wedge_stress_get`, la presión de agua de cada junta, los colores de cuña y
de junta, las preferencias del usuario —`gui/app.py`—, el formato 10, el anfitrión del cálculo y el arranque en menos
de 5 s «sin VTK todavía: llega con la 011»), OGR-CoreBlock `v0.1.2` (`StereonetWidget` con sus campos y su arrastre,
`View3DWidget` con cuatro vistas, separación, arrastre, selección, datos rápidos, campos escalares, órdenes como
acciones, PNG y portapapeles; su cámara pública —`camera`, `project`, `ray`, `standard`, `orbit`—), OGR-GUI
(`ContourSettings`, `ContourOptionsDialog`, `ColourScaleLegend`, `DataTipMode`), las specs 012 a 015 en borrador, la
ayuda del programa de referencia («Views», «Sidebar», «3D Wedge View», «Multi-Perspective View», «End Wedges View»,
«Front/Perspective View», «3D Coordinates», «Rotating the Model», «Moving the Wedges», «Wedge Visibility», «Bolt
Visibility», «Resizing the Views», «Zoom and Pan», «Length and Angle Measurement», «Wedge Animation», «Display
Options», «Set Defaults», «Data Tips», «Viewing Stress Contours», «Stereonet View», «Exporting Images», «Copying to
the Clipboard», «Spot Bolts», «Drawing Tools» con sus doce herramientas y sus seis páginas de edición) y el análisis
de su interfaz (capturas 012, 013, 018, 050–056, 112, 113; `01`, `02`, `04`, `_notas_sesion.md`), todo en
`../Referencias/`.

## Contexto y objetivo

Las cuñas de una excavación se entienden en 3D, pero se dibujan y se sostienen en la sección. El
programa de referencia tiene diez vistas del mismo modelo en un selector (Ctrl+1…Ctrl+0): sección,
estereográfica (con las juntas editables desde el panel), 3D en cuatro vistas (planta, perspectiva,
alzado frontal y lateral), una perspectiva por cuña, cuñas de frente, frontal y perspectiva, los dos
diseñadores de sostenimiento, el gráfico del eje del túnel y la vista de probabilidad; con
visibilidad de cuñas y de bulones, traslación de las cuñas con un deslizador, animación, medida de
longitudes y ángulos en 3D, contornos sobre las juntas y herramientas de anotación (análisis de
interfaz del programa de referencia, `../Referencias/`, capturas 012, 013, 018, 050–055, 113; su
ayuda, «Viewing and Display Options» y «Drawing Tools»). Sus etiquetas de las cuatro vistas 3D salen
corruptas («Sno» por Top). Esta spec define las vistas de geometría y de cuñas y sus herramientas;
los diseñadores son de la spec 009, el gráfico del eje de la 013 y la vista de probabilidad de la 012.
La estereográfica y la vista 3D de bloques son los widgets de OGR-CoreBlock (specs 014 y 015): aquí
se dice qué muestran en una excavación.

## Usuarios / actores

- Geotécnico que revisa la forma y la posición de las cuñas.
- Autor de un informe que prepara figuras anotadas.
- Agente o script que lee la geometría de las cuñas y las anotaciones por la API (spec 015).

## Historias de usuario

- H1: Como geotécnico quiero ver las cuñas en 3D alrededor del túnel, separarlas de su hueco y girar
  el modelo.
- H2: Como geotécnico quiero cambiar las juntas desde la estereográfica y ver las cuñas al instante.
- H3: Como geotécnico quiero ver cada cuña por separado con sus datos.
- H4: Como geotécnico quiero medir una distancia o un ángulo entre puntos de las cuñas.
- H5: Como autor quiero anotar una vista con textos, cotas e imágenes y exportarla.
- H6: Como geotécnico quiero ver a la vez la sección y las cuñas en 3D.

## Requisitos funcionales (EARS)

**Selector y vistas**

- **RF-1** (ubicuo): EL SISTEMA tendrá estas vistas en «View»/«Ver» y en un desplegable de la barra de herramientas,
  con su atajo: «Opening Section»/«Sección» (Ctrl+1), «Stereonet»/«Estereográfica» (Ctrl+2), «3D Wedge View»/«Vista
  3D» (Ctrl+3), «Multi Perspective»/«Cuña a cuña» (Ctrl+4), «End Wedges»/«Cuñas de frente» (Ctrl+5), «Front,
  Perspective»/«Frontal y perspectiva» (Ctrl+6) y los diseñadores de perímetro (Ctrl+7) y de frentes (Ctrl+8) de la
  spec 009; Ctrl+9 y Ctrl+0 quedan para el gráfico del eje (spec 013) y la vista de probabilidad (spec 012), que
  traerán sus vistas al mismo selector (decisión 2). Las vistas 3D se crean la primera vez que se eligen (decisión 3).
- **RF-2** (ubicuo): EL SISTEMA rotulará cada vista y cada panel de una vista múltiple con su nombre traducido y
  legible: los de OGR-CoreBlock, «Plan», «Perspective», «Front», «Side» / «Planta», «Perspectiva», «Alzado»,
  «Perfil» (decisión 6). [Cambio del 2026-12-11] Con el eje a 70° de inmersión o más, el alzado se rotula «Side»/
  «Perfil», como hace la referencia («the "front" view becomes the "top" view»: la que mira a lo largo del eje es aquí
  la planta, que conserva su nombre; decisión 47).
- **RF-23** (evento): CUANDO el usuario elija «New View Window»/«Nueva ventana de vista» (menú «Window»), EL SISTEMA
  abrirá otra ventana del mismo proyecto con su propio selector de las vistas que solo muestran (estereográfica y las
  cuatro vistas 3D), que sigue cada cambio del modelo, aparece en «Window» y se cierra con la ventana del proyecto
  (decisión 4).

**Sección**

- **RF-3** (ubicuo): EL SISTEMA mostrará en la sección el contorno con sus vértices, las superficies (spec 006), los
  puntos de la malla de agua (spec 007), reglas horizontal y vertical en la unidad de longitud del proyecto,
  rejilla y las herramientas de dibujo de la spec 002 (decisión 7).

**Estereográfica**

- **RF-4** (ubicuo): EL SISTEMA mostrará en la estereográfica (hemisferio inferior, igual ángulo por defecto o igual
  área, opción de visualización) las juntas como círculos máximos con su número y orientación («J1 60/030»), las de
  la combinación en su color, las no usadas en gris claro discontinuo (ocultables, opción de visualización), y el eje
  del túnel como trazo hasta su trend con una cruz en su plunge.
- **RF-5** (ubicuo): EL SISTEMA tendrá junto a la estereográfica el dip y la dip direction de cada junta de la
  combinación con flechas de 1°, y permitirá arrastrar su círculo; cada cambio es un paso «Joint orientation» que se
  deshace y recalcula al momento (decisión 8).

**Vista 3D**

- **RF-6** (ubicuo): EL SISTEMA mostrará en la vista 3D cuatro paneles —planta, perspectiva, alzado y perfil— con la
  excavación translúcida a lo largo de las cuñas, las superficies del terreno y de truncamiento extruidas, las cuñas
  opacas en su color con su número («8», «8s» escalada) junto al vértice, las cuñas de frente en los extremos, la
  flecha del norte, el cubo de orientación y los ejes (decisiones 9 a 12), y reglas en los paneles ortogonales con el
  nombre y el signo de los ejes locales X, Y, Z y en la unidad de longitud del proyecto, que se encienden y apagan con
  «Rulers in Orthogonal Views»/«Reglas en las vistas ortogonales» (menú «View»; encendidas por defecto) y solo se
  dibujan con el eje horizontal o vertical a 5° (decisiones 49 a 52, cambio del 2026-12-11 (2)).
- **RF-7** (ubicuo): EL SISTEMA permitirá maximizar un panel (doble clic) y volver a los cuatro, girar, desplazar y
  acercar en cada uno, «Zoom All»/«Encuadrar todo», «Previous View»/«Vista anterior», cada una de las cuatro vistas
  sola, «Reset Rotation»/«Restablecer el giro» y «North Up»/«Norte arriba» en la perspectiva, desde el menú «View» y
  el menú contextual (decisión 13).
- **RF-8** (ubicuo): EL SISTEMA dará en la barra de estado, en la unidad de longitud del proyecto, las coordenadas
  locales del cursor en los paneles ortogonales: X, Z en planta; X, Y en alzado; Z, Y en perfil (decisión 14).
- **RF-9** (ubicuo): EL SISTEMA coloreará las caras de junta de las cuñas con los colores de junta de la spec 004
  cuando el usuario lo elija («Show Joint Colours»/«Colores de junta», opción de visualización); las caras de
  recorte de la spec 006 van siempre en gris (decisión 15).

**Cuña a cuña, frentes y frontal**

- **RF-10** (ubicuo): EL SISTEMA mostrará en «Cuña a cuña» una perspectiva por cuña válida o filtrada, con su nombre
  y FS arriba y sus datos elegidos (spec 005, «Filter Wedge Info») abajo, con las cámaras enlazadas (por defecto) o
  independientes (decisión 16).
- **RF-11** (ubicuo): EL SISTEMA mostrará en «Cuñas de frente» las dos cuñas de frente con la excavación y sus datos,
  y en «Frontal y perspectiva» el alzado junto a una perspectiva; mientras no se calculen las cuñas de frente
  («Calcular cuñas de frente» desmarcado, spec 003, RF-14), dejará «Cuñas de frente» deshabilitada con su motivo
  (recibido de la spec 003, su antiguo RF-15; decisión 17).

**Visibilidad, traslación y animación**

- **RF-12** (ubicuo): EL SISTEMA tendrá en el panel de la vista «Wedge Visibility»/«Cuñas visibles»: todas, de
  perímetro, de frente, las de FS < diseño, las elegidas por casillas, o ninguna; y «Hide Wedge»/«Ocultar cuña» y
  «Show All Wedges»/«Mostrar todas las cuñas» en el menú contextual de una cuña (decisión 18).
  [Cambio (2) del 2026-12-20] La misma elección decide las cuñas que dibuja el diseñador de perímetro, y está en su
  panel; el diseñador de frentes ofrece en el panel sus cuñas de frente (cercana, lejana, las dos); los dos, la
  visibilidad de los bulones de la spec 009 (RF-27) (decisión 57).
- **RF-13** (ubicuo): EL SISTEMA dibujará en 3D los bulones según «Bolt Visibility»/«Bulones visibles»: los que
  cortan cuñas (atados a su cuña, se mueven con ella), todos, ninguno, o los de un modo de rotura del bulón; en el
  color de su propiedad, como los diseñadores (spec 009, RF-27; decisión 19).
  Recibido de la spec 009 (2026-12-09, su decisión 11): mover los bulones sueltos (su RF-14) y los bulones dibujados
  en 3D con su visibilidad (la parte 3D de su RF-27); la 009 da su posición en el resultado («bolts»: cabeza y final
  de cada bulón que actúa) y en el modelo.
  [Cambio del 2026-12-11] CUANDO el usuario elija «Move Spot Bolts»/«Mover bulones sueltos» (orden marcable de «View»
  y del menú contextual de una vista 3D y de un bulón suelto), EL SISTEMA pondrá en cada bulón suelto, de perímetro y
  de frente, un asa roja en su cabeza y una azul en su final. Arrastrar la cabeza trasladará el bulón entero sin
  cambiar su longitud ni su orientación: la de un bulón de perímetro va sobre la excavación y la de un bulón de
  frente sobre el plano de su frente. Arrastrar el final cambiará su orientación y su longitud. Al soltar, el bulón
  cambiará en un paso que se deshace. Escape cancelará el arrastre en curso, y la misma orden o Escape sin arrastre
  terminarán el modo. «Edit Spot Bolts...»/«Editar bulones sueltos...» (la lista de antes) seguirá como alternativa de
  teclado. El menú contextual de un bulón suelto en 3D tendrá «Move Spot Bolts», «Edit Spot Bolt…» y «Delete Spot
  Bolt» (decisiones 42 y 43).
  [Cambio (3) del 2026-12-20, decisiones 59 a 61] Todo bulón (de malla, suelto, de frente) tiene su menú con editar,
  borrar y sus propiedades, y su doble clic; las órdenes «Bolt Force Diagrams» y «Bolt–Joint Intersections» dibujan el
  diagrama de fuerza sobre cada bulón y la intersección con su cuña; la gunita de perímetro se dibuja translúcida.
- **RF-14** (ubicuo): EL SISTEMA tendrá en el panel un deslizador «Wedge Translation»/«Separar cuñas» que mueve todas
  las cuñas en su dirección de deslizamiento, hacia fuera o hacia dentro del hueco, con un botón y una orden de menú
  que las devuelven a su sitio, y Mayús/Ctrl con la rueda para moverlas a pasos grandes (10 %) o pequeños (1 %)
  (decisión 21).
- **RF-15** (evento): CUANDO el usuario elija «Animation...»/«Animación...», EL SISTEMA animará el movimiento de las
  cuñas en su dirección de deslizamiento (salen y vuelven) y el giro de la perspectiva, cada uno con su botón de
  empezar y parar y su velocidad, en un diálogo no modal que se cierra con Escape y deja las cuñas en su sitio
  (decisión 22).

**Medida, contornos y datos**

- **RF-16** (evento): CUANDO el usuario elija «Length & Angles»/«Medir longitudes y ángulos» en una vista 3D, EL
  SISTEMA tomará puntos con clics enganchados al vértice más cercano de las cuñas, de la excavación o de los bulones
  (a 10 px), o al punto de la cara de cuña bajo el cursor. Dará la longitud entre los dos primeros, su trend y
  plunge, sus componentes y sus coordenadas X, Y, Z locales y, con un tercero, el ángulo en el segundo, y dibujará la
  medida en todos los paneles. Escape la terminará (decisión 23).
  [Cambio del 2026-12-11] Desde el segundo punto, EL SISTEMA pondrá un asa en cada punto: roja la primera, azul la
  última y una gris para el vértice B compartido. Al arrastrar un asa, la lectura cambiará en vivo y el asa se enganchará
  al vértice dibujado más cercano a 10 px. «Snap to Wedges»/«Enganchar a las cuñas», «Snap to Excavation»/«Enganchar a
  la excavación» y «Snap to Bolts»/«Enganchar a los bulones» (encendidas al empezar; en «View» y en el menú contextual
  mientras se mide) dirán a qué se enganchan las asas y los clics (decisión 44).
- **RF-17** (ubicuo): EL SISTEMA dibujará sobre las caras de junta, cuando el usuario lo elija («Contours»/
  «Contornos» del panel), los contornos de tensión normal, tangencial, σ1, σ3, σx, σy o τxy (spec 008) o de presión
  de agua (spec 007), con su leyenda, su rango automático o fijado y su paleta («Contour Options...»/«Opciones de
  contornos...» de OGR-GUI) y los triángulos de la malla si se piden (decisión 24). MIENTRAS haya contornos, EL SISTEMA
  dibujará las caras sin iluminación, con el color exacto de la leyenda, y lo que las rodea en líneas (cambio del
  2026-12-22, decisión 66), y las caras sin valores en gris (decisión 69).
- **RF-18** (evento): CUANDO el usuario pase el ratón sobre una cuña (3D y diseñadores), un bulón (3D y diseñadores;
  en 3D, cambio del 2026-12-11, decisión 45), un vértice de la
  sección o una anotación (2D), EL SISTEMA dará sus datos principales en una etiqueta emergente, con el modo
  «Max»/«Máx.», «Min»/«Mín.» o «None»/«Ninguno» de «View → Data Tips»/«Ver → Datos emergentes», una preferencia
  del usuario (decisión 25).
  [Cambio (3) del 2026-12-20, decisión 62] Con «Max», el de un bulón que actúa da también su longitud en la cuña, su
  anclaje, su fuerza y su eficiencia.
- **RF-19** (ubicuo): EL SISTEMA tendrá «Display Options...»/«Opciones de visualización...» con el color y la opacidad
  de la excavación, los colores de junta en 3D, las juntas sin usar en la estereográfica, la proyección de la
  estereográfica, el tamaño de los bulones en el diseñador de frentes (50 a 200 %) y la escala de grises (también en
  «View → Grayscale»), guardadas con el proyecto, y «Defaults»/«Por defecto» para hacer de las actuales las de los
  proyectos nuevos o volver a las del programa (decisión 26).

**Anotación**

- **RF-20** (ubicuo): EL SISTEMA tendrá en el menú «Tools»/«Herramientas», para las vistas 2D (sección y
  diseñadores), las herramientas de anotación: texto, línea, flecha, lápiz, polilínea, polígono, rectángulo,
  círculo, imagen, cotas de longitud, de X, de Y y de ángulo, y ejes, con los puntos por clic o por la entrada X,Y y
  el enganche de la spec 002 (decisión 27).
- **RF-21** (ubicuo): EL SISTEMA permitirá elegir una anotación con un clic, moverla arrastrándola, cambiar su tamaño
  arrastrando un punto de control, darle formato (color, grosor, estilo de línea, relleno y su color, opacidad,
  fuente, texto y decimales de una cota), copiarla, ocultarla, mostrar todas y borrarla, cada cambio en un paso que se
  deshace, y las guardará con el proyecto en coordenadas del modelo; una imagen se guarda por su ruta (decisión 28).

**Salida**

- **RF-22** (ubicuo): EL SISTEMA copiará la vista activa al portapapeles («Copy View»/«Copiar vista», Ctrl+C) y la
  exportará como imagen («Export Image...»/«Exportar imagen...» en «File»): PNG y SVG en las vistas 2D y la
  estereográfica, PNG en las 3D, con la escala elegida (1× a 4× el tamaño en pantalla) (decisión 29).

**Datos y API**

- **RF-24** (ubicuo): EL SISTEMA dará en el resultado «wedges» las caras de cada cuña (polígonos globales con su
  clase: junta y su número, cara en la excavación, recorte y su origen) y, en la API, leer y poner las opciones de
  visualización (`views_get`, `display_set`, un paso «Display options»), añadir, cambiar, borrar y mostrar u ocultar
  anotaciones (`annotation_add`, `annotation_edit`, `annotation_delete`, `annotations_shown`, cada una un paso) y la
  presión de agua en los triángulos de las caras de junta de una cuña (`wedge_water_get`) (decisión 30).
- **RF-25** (ubicuo): EL SISTEMA guardará las opciones de visualización y las anotaciones en el proyecto (formato 11;
  un fichero de la versión 10 abre con las opciones por defecto y sin anotaciones), fuera de la huella del modelo:
  no dejan desfasados los resultados (decisión 31).
- **RF-26** (ubicuo): EL SISTEMA pondrá en las vistas 3D el número de cada cuña visible junto a su vértice (el opuesto a
  la excavación), con su centro a menos de 20 px de él, sin quitar ninguno porque caiga cerca de otro (decisión 65).
- **RF-27** (opcional): DONDE el usuario lo pida, EL SISTEMA ajustará la leyenda de los contornos al rango central de los
  datos y dirá qué deja fuera (decisión 67).
- **RF-28** (evento): CUANDO el usuario pida «Scale Image...»/«Escalar la imagen...» con una imagen elegida, EL SISTEMA
  le hará marcar dos puntos en ella y escribir sus coordenadas, y la colocará con esa escala, posición y giro, sin
  deformarla, en un paso que se deshace; SI los dos puntos son el mismo o la imagen no se puede leer, lo dirá y no
  cambiará nada (decisión 70).

## Requisitos no funcionales

- Validación con la referencia (regla 1): la geometría que dibuja la vista 3D es la de las cuñas: de los polígonos de
  las caras del resultado salen los volúmenes y las áreas en la excavación del Tutorial 01 de la tabla de
  `04_resultados_y_salidas.md` (89,024; 36,972; 77,904; 39,148; 43,980; 43,980 m³ y 66,00; 42,78; 70,39; 34,91;
  48,03; 48,03 m², a media unidad de la última cifra); las cuñas de perímetro tienen su vértice en z = 0 local
  («3D Coordinates» de la ayuda) y las de frente su cara en el extremo del túnel dibujado.
- Validación de la traslación: la cuña [8] del Tutorial 01, separada al máximo, se desplaza en su dirección de
  deslizamiento 0/90 (hacia abajo, test sobre las coordenadas: el desplazamiento es la diagonal de las cuñas por
  (0, 0, −1)).
- Validación de la medida y de las coordenadas: soluciones cerradas (distancias, trend y plunge y ángulos entre
  vértices conocidos; coordenadas del cursor de un panel ortogonal con su cámara).
- Los rótulos de las cuatro vistas 3D son «Plan», «Perspective», «Front», «Side» en inglés y «Planta», «Perspectiva»,
  «Alzado», «Perfil» en español (test de textos).
- Rendimiento (decisión 32): en el equipo de la propietaria (el de los tests), una imagen de la vista 3D con seis
  cuñas, la excavación y 500 bulones se pinta en menos de 33 ms (30 imágenes por segundo); redibujar la vista 3D tras
  recalcular, menos de 400 ms; el programa sigue mostrando su primera ventana en menos de 5 s (VTK no se carga hasta
  la primera vista 3D).
- Idiomas EN/ES; temas claro y oscuro con contraste WCAG AA en los colores de cuña (los de la spec 005).

## UX

Guía de interfaz (`spec/constitution/guia-de-interfaz.md`): B10 (la 3D es para entender:
translúcido lo que contiene, opaco lo que se mueve, traslación, cubo de orientación, norte, ejes,
rótulos legibles: RF-6, RF-14), B3 (eje y juntas en el panel: RF-5), B4 (colores iguales en todas
las vistas: RF-9), B2 (cambiar juntas en la estereográfica recalcula), B7 (toda herramienta en un
menú; sin dependencia del foco), B6 («Cuñas de frente» gris con su motivo), B9 (anotaciones y opciones se
deshacen).

- [x] La acción está en un menú y en el buscador de órdenes (lo que elige el panel de la vista, también en submenús
      de «View»).
- [x] Lo deshabilitado dice por qué.
- [x] Los colores de cuñas, juntas y estados coinciden con el resto de vistas y se distinguen sin
      color (cada cuña con su número; las filtradas en gris con su número).
- [x] Cada número lleva su unidad o criterio.
- [x] Cambiar un dato recalcula y redibuja.
- [x] Escape cierra solo la herramienta activa; todo se deshace (opciones y anotaciones, pasos del historial).
- [x] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro (capturas offscreen; la revisión con
      pantalla, con la propietaria).

## Casos límite

- Sin sección: las vistas 3D muestran el texto «Draw the opening section»/«Dibuja la sección» y la estereográfica
  sigue viva.
- Resultado desfasado o sin calcular: las vistas 3D dibujan la excavación y dicen que las cuñas no están calculadas
  (no dibujan cuñas de otro modelo).
- Cuñas muy alargadas (longitud z cien veces la sección): el encuadre automático las abarca.
- Modo pozo: la planta es la sección y el título de la vista 3D lo dice (decisión 12).
- Una sola cuña visible en «Cuña a cuña»; ninguna: el texto de OGR-CoreBlock «No blocks to show».
- Imagen de anotación que falta al abrir el proyecto en otro equipo: se dibuja su marco con «Image not found» y su
  nombre, y «Relink Image...»/«Volver a enlazar la imagen...» la vuelve a buscar (decisión 28).
- Equipo sin OpenGL: las vistas 3D dicen por qué no arrancan (OGR-CoreBlock 015, RF-15); todo lo demás sigue.

## Fuera de alcance

- Los widgets de estereográfica y 3D en sí (OGR-CoreBlock 014 y 015).
- Diseñadores (spec 009), gráfico del eje (spec 013), vista de probabilidad e histogramas (spec 012).
- Vídeo de la animación; exportar la geometría 3D a DXF (la ayuda lo tiene; puede ir con la 014).
- Reglas en los paneles ortogonales 3D con un eje inclinado más de 5° (decisión 50): su cifra no sería la coordenada.
- El ángulo de la medida en el plano de cada panel ortogonal (la ayuda «Length and Angle Measurement»): la ayuda no dice
  hacia dónde crece desde el eje horizontal de cada vista **[SIN FUENTE]** (decisión 44). Enganchar las asas de un
  bulón suelto (la referencia no lo hace) y mover con asas un bulón de una malla.
- Texto automático de las cajas de texto (los datos del informe, spec 014); orden de dibujo entre anotaciones
  («traer al frente»); «aplicar a todas» en el formato.

## Criterios de finalización

- [x] Todos los RF con su test en verde y la suite entera en verde (823 tests, 2026-12-11).
- [x] Capturas offscreen de cada vista con el Tutorial 01 en los dos idiomas y los dos temas; la demostración manual,
  con la propietaria.
- [x] Cambio del 2026-12-11: RF-2, RF-13, RF-16 y RF-18 cambiados, cada uno con su test en verde, y la suite en verde
  con OGR-CoreBlock `v0.1.3` (823 tests sin los de tiempos; tres de tiempos de las specs 006 y 010 fallan con la
  máquina cargada, también sin el cambio: `tasks.md`). Capturas offscreen de las asas de los bulones y de la medida.

## Recibido de la spec 004 (reevaluación del 2026-12-08)

- El color de cada junta es el de su número en la paleta de Okabe e Ito de OGR-CoreBlock
  (`gui.joint_values.joint_colour`), fijo, no editable (decisión de la propietaria del 2026-12-08): lo usan
  la estereográfica (RF-4), las caras de las cuñas (RF-9) y la barra de estado.
- La estereográfica de «Datos de entrada» ya dibuja las juntas (las de la terna en su color, las demás en
  gris discontinuo con una casilla para ocultarlas, sin guardar) y el eje con su trazo radial
  (`gui.joints_tab.JointsTab.stereonet_data`): la vista de esta spec puede partir de ella. La opción
  persistente «mostrar las juntas sin usar» y la edición arrastrando o desde el panel (RF-4, RF-5, B3) son
  de esta spec.

## Recibido de las specs 001, 002, 003, 006, 007, 008, 009 y 010

- 001 (decisiones 3, 9, 10 y 11): el área de vistas y el panel lateral; varias vistas del mismo proyecto a la vez
  (RF-23); las vistas se suscriben a cada recálculo; los decimales «en las opciones de visualización» (decisión 37);
  VTK llega con esta spec y el arranque sigue en menos de 5 s.
- 002: el selector, las reglas y las herramientas de anotación (RF-1, RF-3, RF-20, RF-21); las polilíneas guía de un
  DXF son anotaciones.
- 003 (su RF-15): «Cuñas de frente» gris con su motivo sin cuñas de frente (RF-11).
- 006 (su RF-22): las caras de recorte en otro estilo en 3D (RF-9: gris).
- 007 (su RF-15) y 008 (sus RF-19 y RF-20): los contornos sobre las caras de junta (RF-17).
- 009 (sus RF-14 y RF-27, decisiones 11, 27 y 28): los bulones en 3D, su visibilidad por modo de rotura, mover los
  bulones sueltos y los datos emergentes de un bulón (RF-13, RF-18).
- 010 (sus RF-8, RF-10 y RF-14): «8s» en 3D, «Scale Wedge [n]...» en el menú contextual de una cuña en 3D y las
  cuñas filtradas en gris (RF-6, RF-10).

## Decisiones de la reevaluación

[PROPUESTO 2026-12-11 en la reevaluación, con su evidencia; la propietaria pidió adaptar la spec y seguir. Para su
revisión.]

**Selector, ventanas y panel**

1. **Las vistas en un área central con su selector.** El área central de la ventana es una pila de vistas: la de la
   sección (con sus modos de diseñador de la 009, que conservan Ctrl+1, Ctrl+7 y Ctrl+8) y las nuevas. Cada vista es
   una acción marcable de «View» con su atajo (regla 3) y una entrada del desplegable de la barra («the current view
   can be changed at any time by selecting it in the drop-down on the toolbar or using View > Select View», ayuda
   «Views»). El desplegable dice por qué una vista está gris (B6).
2. **Ctrl+9 y Ctrl+0 sin vista aún.** El gráfico del eje (013) y la probabilidad (012) no existen: sus atajos quedan
   libres en la tabla de acciones hasta que sus specs traigan sus vistas al mismo selector. Una acción gris sin vista
   detrás no aporta nada (regla 7).
3. **VTK se carga con la primera vista 3D** (era el arranque «sin VTK todavía» de la 001, decisión 11). La ventana
   crea cada vista 3D la primera vez que se elige; el arranque no cambia.
4. **Varias vistas a la vez (RF-23, de la 001, decisión 9).** La referencia es MDI («New Window», «Tile»); la 001
   descartó mezclar documentos y vistas. Aquí: «Window → New View Window» abre una ventana secundaria del mismo
   proyecto, con su desplegable de las vistas que solo muestran (estereográfica, Vista 3D, Cuña a cuña, Cuñas de
   frente, Frontal y perspectiva) y los controles de OGR-CoreBlock bajo cada vista 3D (separación, opacidad). La
   sección y los diseñadores quedan en la ventana principal, donde viven sus órdenes de dibujo **[SIN FUENTE]**. Se
   listan en «Window» bajo su proyecto y se cierran con él.
5. **El panel lateral son los paneles acoplables** (de las 003 y 005: «hasta que la 011 traiga el panel lateral»).
   La referencia tiene un panel con secciones que cambian con la vista («Sidebar»: el eje siempre, «Wedge Info»
   siempre, y según la vista visibilidad, traslación o las juntas). Aquí: los paneles del eje y de las cuñas siguen, y
   un tercero, «View Panel»/«Panel de la vista», cambia con la vista: en las 3D, visibilidad de cuñas y de bulones,
   traslación, contornos y medida; en las demás dice que la vista no tiene opciones. Se muestra y oculta desde «View».

**Lo que dibujan las vistas**

6. **Rótulos de los paneles** (era «Top»): los nombres son los de OGR-CoreBlock 015 («Plan»/«Planta»), que este
   programa no cambia (regla de OGR-CoreBlock); dicen lo mismo y son legibles. El test de textos los comprueba.
7. **Reglas de la sección** (RF-3): una banda arriba y otra a la izquierda con marcas en el paso de la rejilla y su
   valor en la unidad de longitud del proyecto, como la vista de la sección de la referencia («ejes en m»,
   `_notas_sesion.md`). Siempre visibles; se exportan con la vista.
8. **Juntas desde la estereográfica** (RF-5): los campos y el arrastre son los de OGR-CoreBlock 014 (`set_fields_visible`,
   `plane_edited`, paso de 1°); cada cambio va por `joints_set` en un paso «Joint orientation», como las flechas del
   eje (003, B3). Se editan las tres de la combinación (la referencia: «spinners Dip / Dip Dir de cada junta» de la
   terna); las demás se ven y no se arrastran.
9. **La geometría de las cuñas va en el resultado** (RF-24). Las caras de cada cuña salen del bloque de OGR-CoreBlock
   que ya se calcula para sus medidas (`face_polygons` de todas sus partes, sin las particiones), en coordenadas
   globales con su clase («joint» y su número, «free», «clip» y su origen). Guardarlas evita rehacer las cuñas al
   dibujar (el escalado tarda hasta 400 ms) y deja la geometría en la API (spec 015). Un resultado sin caras (otra
   versión del programa) está desfasado: el anfitrión lo recalcula (001: un resultado de otra versión no vale).
10. **Dónde está cada cosa** (ayuda «3D Coordinates»): la sección en z = 0 local, los vértices de las cuñas de
    perímetro en ese plano («the apex of each Perimeter Wedge lies in the same plane … z = 0»). El túnel dibujado va
    de la menor a la mayor z local de las cuñas de perímetro, con un margen de una décima parte del tamaño de la
    sección a cada lado (la mitad del tamaño de la sección a cada lado si no hay ninguna) **[SIN FUENTE]** para el
    margen. Las cuñas de frente se calculan con su cara en z = 0 (005): se dibujan con la cara en el extremo cercano
    (la mayor z) o en el lejano (la menor), y sus bulones con ellas.
11. **La dirección en la que se separa una cuña** es la de su movimiento (resultado, «direction»; la ayuda: «the
    direction of movement is always the sliding direction»). Una cuña que no se mueve (infinitamente estable) se
    separa por la normal media de su cara en la excavación, hacia el hueco, para que también se pueda separar (B10)
    **[SIN FUENTE]**.
12. **Lo que se ve en 3D**: la excavación como tubo translúcido (sin tapas: es un hueco) en el color y la opacidad de
    las opciones; las superficies del terreno y de truncamiento extruidas a lo largo del túnel en sus colores de la
    006, translúcidas; las cuñas válidas en su color y las filtradas (010) en gris con su número; las no válidas por
    tamaño no se dibujan. En un pozo (plunge 90) la planta mira la sección: el título de la vista lo dice («Vertical
    shaft: the plan view shows the section»), porque los nombres de los paneles son de OGR-CoreBlock (decisión 6; la
    referencia renombra «Side/Top/Side» por encima de 70°). (Cambio del 2026-12-11: los nombres de panel, decisión 47.)
13. **Órdenes de la vista 3D** (RF-7): las de OGR-CoreBlock (doble clic maximiza, «Four views»…) más dos que la
    referencia tiene y OGR-CoreBlock no: «Reset Rotation» (la perspectiva de partida, «the default viewing angle») y
    «North Up» (una perspectiva que mira al norte, 30° hacia abajo, con el norte arriba). Las dos cambian la cámara
    del panel de perspectiva por la API pública de la cámara de OGR-CoreBlock (desde el cambio del 2026-12-11, con
    `set_camera`: decisión 41). Todas en «View» (regla 3) y las de
    OGR-CoreBlock también en el menú contextual.
14. **Coordenadas del cursor** (RF-8; ayuda «3D Coordinates»: «Top view X, Z; Front view X, Y; Side view Z, Y»): el
    punto bajo el cursor en el plano de la pantalla que pasa por el centro del panel, en ejes locales, con los dos
    ejes del plano de la vista (los que menos miran a lo largo de ella). En la perspectiva no hay coordenadas (como
    la referencia, salvo con la medida).
15. **Colores de junta y recortes** (RF-9; ayuda «Display Options»: «Show Joint Colours»; 006 RF-22): con la opción,
    cada cara de junta en el color de su junta; las caras en la excavación en el color de la cuña; las de recorte en
    gris siempre (el «otro estilo» que pedía la 006) **[SIN FUENTE]** para el gris.
16. **Cuña a cuña** (RF-10; ayuda «Multi-Perspective View»: hasta 8 perspectivas, «wedge name and number, Factor of
    Safety, and any other wedge information … configured with the Wedge Information Filter»): una perspectiva por
    cuña dibujable (las válidas y las filtradas), en una rejilla de hasta cuatro columnas, con el nombre y el FS en el
    título y los campos de «Filter Wedge Info» debajo. Con las cámaras enlazadas, girar una gira las demás (la
    dirección, no el encuadre); se desenlazan con una casilla del panel **[SIN FUENTE]** (la referencia tiene «Reset
    Rotation» con Mayús para todas).
17. **«Frontal y perspectiva» se mantiene** (era duda abierta). La referencia la da porque en la vista de cuatro
    paneles no se pueden poner el alzado y la perspectiva uno junto a otro en grande («it is NOT possible to tile the
    Front and Perspective panes», ayuda «Front/Perspective View»); con OGR-CoreBlock pasa lo mismo (cuatro o uno). Son
    dos vistas de OGR-CoreBlock lado a lado: cuesta poco con las piezas de «Cuña a cuña». No depende de las cuñas de
    frente: solo «Cuñas de frente» se deshabilita sin ellas (la RF-11 decía las dos).

**Panel de la vista**

18. **Visibilidad de cuñas** (RF-12; ayuda «Wedge Visibility»: All, Perimeter, End, Individual, FOS < Design, User
    Defined, No Wedges): un desplegable con todas, de perímetro, de frente, FS < diseño, elegidas (con sus casillas,
    que se recuerdan) y ninguna; una cuña sola es «elegidas» con una casilla. Es estado de la ventana, no del
    proyecto (como la cuña de frente que muestra el diseñador de la 009) **[SIN FUENTE]**. El FS de diseño es el de la
    003.
19. **Bulones en 3D** (RF-13; ayuda «Bolt Visibility»: Intersecting Wedges, All, None, Failure Mode): la visibilidad es
    la de los diseñadores (009, RF-27: una preferencia del usuario) más un modo de rotura opcional (solo los que
    cortan cuñas con ese modo). «All» dibuja todas las filas de las mallas a lo largo del túnel dibujado, los bulones
    sueltos y los de los frentes; los que cortan una cuña van atados a ella (OGR-CoreBlock 015: «los bulones de un
    bloque se mueven con él»). En el color de su propiedad, como en los diseñadores (B4); el modo de rotura va en el
    filtro y en «Bolt Information».
20. **Mover los bulones sueltos** (RF-13, de la 009 RF-14; ayuda «Spot Bolts»: en 3D, asas en la cabeza y el final).
    (Sustituida por la decisión 42, cambio del 2026-12-11: asas en 3D; la lista queda como alternativa de teclado.)
    La vista de OGR-CoreBlock no elige ni arrastra segmentos; arrastrar asas se pide a OGR-CoreBlock (decisión 36).
    Mientras, «Move Spot Bolts...» abre una lista de los bulones sueltos (de perímetro y de frente) con su punto, su
    desfase z, su orientación y su longitud; elegir uno abre su diálogo de la 009 (RF-28), que cambia lo mismo que las
    asas (el punto en el contorno, el desfase a lo largo del túnel, la orientación y la longitud), y la vista 3D lo
    redibuja al aplicar.
21. **Traslación** (RF-14; ayuda «Moving the Wedges»): el deslizador del panel mueve la separación de OGR-CoreBlock
    (−100 % a 100 % de la diagonal de las cuñas, positivo hacia fuera); Mayús+rueda 10 %, Ctrl+rueda 1 % (la
    referencia: «SHIFT … larger, CTRL … smaller»); «Reset Wedge Translation»/«Devolver las cuñas a su sitio» en el
    panel, en «View» y en el menú contextual (deshace también los arrastres). Arrastrar una cuña sola con el ratón es
    de OGR-CoreBlock (`draggable`).
22. **Animación** (RF-15; ayuda «Wedge Animation»: botones de empezar y parar la traslación y el giro, velocidad,
    Escape sale): un diálogo no modal; la traslación va de 0 a 100 % y vuelve, la perspectiva gira sobre la vertical;
    velocidad de 1 a 10; al cerrarlo las cuñas vuelven a donde estaban.

**Medida, contornos, datos y opciones**

23. **Medir** (RF-16; ayuda «Length and Angle Measurement»: dos extremos arrastrables enganchados a los vértices,
    longitud, trend/plunge, coordenadas de los extremos y, en los ortogonales, componentes y ángulo en el plano): aquí
    por clics en cualquier panel —enganche al vértice dibujado más cercano a 10 px (cuñas, excavación, bulones), si no
    al punto de la cara de cuña bajo el cursor, si no al plano de la pantalla por el centro del panel—, dos puntos para
    la longitud y un tercero para el ángulo ABC; un cuarto clic empieza otra medida. Los datos van en el panel de la
    vista y en la barra de estado; la medida se dibuja como segmentos en todos los paneles. Arrastrar los extremos
    sería otra petición a OGR-CoreBlock (decisión 36). (Cambio del 2026-12-11: los extremos se arrastran y los datos
    suman las componentes, decisión 44.)
24. **Contornos** (RF-17; ayuda «Viewing Stress Contours»: Normal Stress, Shear Stress, Sigma 1, Sigma 3, Sigma X,
    Sigma Y, Tau XY, «Display Elements», leyenda, «Contour Options»): los valores son los de la 008
    (`wedge_stress_get`, solo cuñas de perímetro y con el campo en uso) y, para el agua, la presión de la 007 en los
    centros de los triángulos de cada cara de junta (`wedge_water_get`, la misma malla de muestreo de la 008, con la
    presión nula en el contorno de la excavación cuando la propiedad lo dice). Se dibujan sobre las caras de junta con
    la leyenda de OGR-CoreBlock y los ajustes de OGR-GUI (`ContourSettings`, `ContourOptionsDialog`): rango automático
    (todo el rango) o fijado, bandas y paleta. Las caras con contornos se mueven con su cuña. Un contorno que no se
    puede dar (sin tensiones en uso, sin agua) dice por qué y no se dibuja.
25. **Datos emergentes** (RF-18; ayuda «Data Tips»: Max, Min, None; «the default … in the Preferences dialog»): una
    preferencia del usuario en «View → Data Tips» (de OGR-GUI, `DataTipMode`). «Min»: el nombre con su número y el FS
    de una cuña, la propiedad de un bulón, las coordenadas de un vértice, la clase de una anotación; «Max»: además los
    campos de «Filter Wedge Info», la longitud y el modo de rotura de un bulón, la longitud de una polilínea. En 3D, solo
    cuñas (OGR-CoreBlock elige bloques); en la estereográfica, el texto de estado de OGR-CoreBlock. (Cambio del
    2026-12-11: también los bulones en 3D, decisión 45.)
26. **Opciones de visualización** (RF-19; ayuda «Display Options» y «Set Defaults»): en el proyecto (la referencia
    guarda la vista con el fichero), con un botón «Defaults» que guarda las actuales como las de los proyectos nuevos
    (una preferencia del usuario, como los ajustes por defecto de la 001, RF-26) o vuelve a las del programa. La
    escala de grises convierte a gris los colores de cuñas, juntas, bulones y gunita de todas las vistas y se vuelve
    atrás al quitarla («all previous colour settings are restored when Grayscale is toggled off»). El tamaño de bulón
    es el de los puntos del diseñador de frentes (la referencia: hasta 200 %).
27. **Herramientas de anotación** (RF-20; ayuda «Drawing Tools»): las doce de la referencia menos «Measure» (que en
    2D es la cota de longitud): texto (un punto y su texto), línea y flecha (dos puntos), lápiz (arrastrando), polilínea
    y polígono (puntos y Enter), rectángulo (dos esquinas), círculo (centro y un punto), imagen (un fichero: centrada en
    la vista con su proporción), cotas de longitud, de X y de Y (dos puntos) y de ángulo (tres: el ángulo en el
    segundo), y ejes (dos esquinas, con marcas y coordenadas del modelo). Cada anotación pertenece a la vista 2D en la
    que se dibuja (sección, diseñador de perímetro o de frentes) **[SIN FUENTE]**.
28. **Editar y guardar anotaciones** (RF-21; ayuda «Edit Tools», «Format», «Copy», «Delete», «Tool Visibility»,
    «Image»): sin orden en marcha, un clic elige la anotación bajo el cursor y muestra sus puntos de control; arrastrar
    el cuerpo la mueve y un punto lo cambia; doble clic abre «Format»; Supr la borra; el menú contextual da formato,
    copiar (un poco arriba y a la derecha), ocultar y borrar; «Show All Annotations»/«Mostrar todas las anotaciones» y
    «Hide All Annotations» en «Tools». **Dudas cerradas**: van dentro del `.ogrib` (en coordenadas del modelo) y una
    imagen por su **ruta**, como la referencia («imported image files are not saved directly … the filename path … is
    saved»): absoluta y relativa a la carpeta del proyecto; al abrir se busca primero la relativa. Una que falta se
    marca y se vuelve a enlazar (caso límite).
29. **Exportar y copiar** (RF-22; ayuda «Exporting Images», «Copying to the Clipboard»): la vista activa entera (en
    las de varios paneles, todos sus paneles, mejora sobre la referencia, que copia solo el panel activo). Ctrl+C copia
    la vista cuando el foco no está en un campo de texto (Qt da el atajo al campo). La escala multiplica el tamaño en
    pantalla; el SVG es vectorial (sección, diseñadores y estereográfica).

**Modelo, API y formato**

30. **API** (RF-24): `views_get` (las opciones y las anotaciones como las escribe el fichero), `display_set` (las
    opciones que se nombran, paso «Display options»), `annotation_add` (paso «Add annotation»), `annotation_edit`
    (puntos, formato, texto o visibilidad, paso «Edit annotation»), `annotation_delete` (varias, paso «Delete
    annotations»), `annotations_shown` (todas, paso «Show annotations» u «Hide annotations») y `wedge_water_get`
    (decisión 24). La geometría de las cuñas va en `wedges_get` (decisión 9).
31. **Formato 11** (RF-25): una parte nueva, `views`, con `display` y `annotations`; su huella del modelo es vacía
    (no cambia ningún resultado, como las unidades de la 001). Migración 10 → 11 con las opciones por defecto y sin
    anotaciones; `tests/data/format_v11.ogrib`.
32. **Rendimiento y equipo de referencia** (era duda abierta): el equipo de la propietaria donde corre la suite (el de
    los tests de tiempos de todas las specs). 30 imágenes por segundo es una imagen en menos de 33 ms; OGR-CoreBlock
    midió ~11 ms con 200 bloques. Redibujar tras recalcular, < 400 ms (B2).
33. **Las vistas no recalculan**: leen el resultado que el anfitrión deja (001); un resultado desfasado no se dibuja
    (caso límite) y con «Auto Compute» se rehace al momento. Las vistas 3D solo vuelven a encuadrar cuando cambia la
    geometría (B10); cambiar colores, visibilidad o la medida conserva las cámaras. (Cambio del 2026-12-11: la geometría
    que cuenta es lo que se encuadra —excavación, superficies y cuñas—; mover un bulón no vuelve a encuadrar,
    decisión 41.)
34. **El encuadre de la vista 3D** es el de OGR-CoreBlock (las cuñas visibles; el contexto si no hay ninguna): cuñas muy
    alargadas quedan dentro (caso límite).
35. **«Zoom All»** de «View» encuadra la vista activa (la sección como hasta ahora; en las 3D, todos sus paneles).

**Lo que toca a otras piezas**

36. **Petición a OGR-CoreBlock** (regla de la relación con el núcleo): elegir y arrastrar segmentos (las asas de un bulón
    suelto, los extremos de la medida), datos emergentes de un segmento, reglas en los paneles ortogonales, nombres de
    panel del programa (un pozo: «Side/Top/Side») y fijar la cámara de un panel por la API. Queda escrita en
    `../../Promps/2026_12_11_infrablock_pide_coreblock_vista_3d.md`; esta spec funciona sin ella (decisiones 13, 20, 23).
    (Respondida con la `v0.1.3`: cambio del 2026-12-11, decisiones 41 a 48.)
37. **Decimales** (001, decisión 3: «los decimales no van al fichero: son del usuario, en las opciones de
    visualización»): los números de las vistas siguen los decimales por magnitud de OGR-CoreBlock 012 (los de toda la
    ventana); las cotas tienen los suyos en su formato (la referencia: «the number of decimal places» de una cota).
    Una opción global de decimales no está en ninguna página de la referencia **[SIN FUENTE]**: queda fuera.
    (Cambio del 2026-12-20, Revisión 01: los decimales por magnitud dependen además de la unidad del sistema; spec 001,
    decisión 54.)
38. **Informe (014)**: toma las imágenes de las vistas con la misma función de exportación (RF-22).
39. **Probabilístico (012) y orientación (013)**: añaden sus vistas al selector (decisión 2) y pueden usar la vista 3D
    con las cuñas medias.
40. **Anomalía de la referencia (regla 6)**: sus rótulos de las vistas 3D salen corruptos (letras desplazadas una
    posición, `_notas_sesion.md`); aquí son los de OGR-CoreBlock, traducidos (RF-2).

## Cambio del 2026-12-11 (después de cerrarla): lo nuevo de la vista 3D de OGR-CoreBlock `v0.1.3`

OGR-CoreBlock respondió a la petición de la decisión 36 con el cambio del 2026-12-11 de su C-015 (RF-23 a RF-37),
publicado en la `v0.1.3` y fijado aquí en el commit `6127a56`. La propietaria pidió el 2026-12-11 cambiar esta spec, el
plan y las tareas para usarlo. Antes, la spec se reevaluó contra la `v0.1.3`, su aviso y la ayuda de la referencia
(sección «Dependencias»). Cambian RF-2, RF-13, RF-16 y RF-18. RF-6 sigue sin reglas (decisión 46). No cambia el
formato: lo nuevo son órdenes y estados de la ventana, no del proyecto.

[PROPUESTO 2026-12-11 en la reevaluación del cambio, con su evidencia. Para la revisión de la propietaria.]

41. **Cámaras con la función pública y encuadre solo cuando cambia lo que se encuadra** (decisiones 13 y 33; plan,
    riesgo «Los cambios de cámara usan el objeto que devuelve `canvas.camera`»). «Reset Rotation», «North Up», las
    cámaras enlazadas de «Cuña a cuña» y la animación fijan la cámara con `set_camera(clave, cámara, remember)`, y
    dejan de escribir en el objeto de `camera(clave)`: el aviso de OGR-CoreBlock dice que dejemos de hacerlo.
    Redibujar sin encuadrar es `set_data(datos, keep_cameras=True)`, en lugar de guardar las cámaras y volver a
    ponerlas. Hasta ahora, «la geometría» de la decisión 33 era la escena entera, así que mover un bulón o cambiar el
    sostenimiento volvía a encuadrar. Con asas que se sueltan sobre la vista eso no sirve: la vista saltaría al soltar.
    La geometría pasa a ser lo que se encuadra: el tubo de la excavación, las superficies extruidas y los vértices de
    las cuñas dibujadas. Alternativa descartada: no encuadrar nunca tras el primer dibujo. Una sección nueva o un eje
    girado quedarían fuera de la vista (B10).
42. **Mover los bulones sueltos con asas** (RF-13; sustituye a la decisión 20; ayuda «Perimeter Support: Spot Bolts» y
    «End Support: Spot Bolts»).
    - **La orden.** «Move Spot Bolts» pasa a ser una orden marcable de «View», del menú contextual de una vista 3D y
      del de un bulón suelto. Es la orden de la referencia («Select Move Spot Bolts from the View menu. Or …
      right-click … ON a spot bolt»). La gobierna la ventana del proyecto: sus vistas 3D muestran las asas mientras
      está marcada.
    - **Las asas.** Cada bulón suelto (de perímetro y de frente) se dibuja en esos modos desde el modelo, en una capa
      propia sin atar a ninguna cuña, y se quita de las demás capas para no dibujarlo dos veces. Lleva dos asas, como
      la referencia: «a red cube at the start point, and a blue cube at the end point».
      - La cabeza (roja) mueve los dos extremos: «the entire bolt will be translated (ie. the length and orientation of
        the bolt will not change)». La de un bulón de perímetro va sobre la excavación («can only be moved along the
        surface of the Opening Section boundary»: `constraint="surface"`). La de un bulón de frente va sobre el plano
        de su frente dibujado (la z del extremo, decisión 10; `constraint="plane"`) **[SIN FUENTE]** para el plano: la
        ayuda de los frentes remite a la del perímetro.
      - El final (azul) es libre: «can be moved to any 3-dimensional location … to change the orientation and / or
        length». Va en el plano de la pantalla que pasa por donde empezó, y en los paneles ortogonales conserva la
        profundidad, como aconseja la ayuda.
      - Una capa sin atar se puede agarrar también con las cuñas separadas. Las cuñas se mueven y el bulón no, como
        el bulón suelto del modelo, que no es de ninguna cuña.
    - **Al soltar.** La ventana calcula el bulón nuevo en ejes locales.
      - La cabeza da el punto: el más cercano del contorno, para un bulón de perímetro (lo que la 009 ya hace con
        `spot_position`), y su desfase z. Un bulón de frente da su punto (x, y), que debe quedar dentro de la sección.
        Si no queda dentro, no cambia nada: el bulón vuelve a su sitio y la barra de estado dice por qué.
      - La orientación no cambia al trasladar el bulón. Una «normal» giraría al llegar a otro tramo del contorno, así
        que la orientación «normal» (con su inclinación fuera del plano) pasa a «trend y plunge» con la dirección
        dibujada. Las demás clases ya son iguales en todo el contorno y se quedan como estaban.
      - El final da la dirección de la cabeza al final, como «trend y plunge» locales (decisión 6 de la 009; en el
        frente lejano, deshecho el espejo en Z), y la longitud, la distancia entre los dos.
      - Es un paso de la 009 que se deshace («Edit spot bolt»/«Edit end spot bolt», `support_edit`). Una longitud que
        el modelo no acepta lo dice y deja el bulón como estaba.
    - **Mientras se arrastra**, la ventana no le da datos nuevos a la vista: eso cancelaría el arrastre (aviso de
      OGR-CoreBlock). La barra de estado dice la longitud y la orientación en vivo («the length, orientation and
      coordinates of the bolt are displayed»). Escape cancela el arrastre (OGR-CoreBlock). Sin arrastre, Escape o la
      misma orden terminan el modo.
    - **La lista de antes** pasa a llamarse «Edit Spot Bolts...»/«Editar bulones sueltos...» y queda como alternativa
      de teclado (B7). Abre el diálogo de la 009, que cambia también la longitud y la propiedad.
    - **Alternativas descartadas.** Atar las asas a los bulones que actúan sobre una cuña: el mismo bulón suelto sale
      una vez por cada cuña que corta, y sus asas desaparecen con la cuña separada. Enganchar las asas a vértices: la
      referencia no lo hace con los bulones.
43. **El menú contextual de un bulón en 3D** (RF-13; ayuda: «right-click directly ON a spot bolt, and select Edit Spot
    Bolt … Delete Spot Bolt … The right-click shortcut is available on … 3D views»). Los bulones de la vista se pueden
    elegir (`pickable`). Un clic los marca y un clic con el botón derecho sobre uno (`segment_at`) da, si es suelto,
    «Move Spot Bolts», «Edit Spot Bolt N...» (el diálogo de la 009) y «Delete Spot Bolt N» (un paso «Delete
    support»), antes de las órdenes de la vista. Sobre un bulón de una malla sale el menú de la vista de siempre (la
    referencia solo da el atajo de los sueltos). Elegir un bulón no hace nada más: no hay panel de un bulón en 3D.
44. **Medida con extremos arrastrables** (RF-16; amplía la decisión 23; ayuda «Length and Angle Measurement» y «Snap»).
    - **Clics y asas.** Los clics siguen poniendo A, B y C: la referencia empieza con la herramienta en z = 0 y dos
      extremos, y aquí se conserva el tercer punto para el ángulo. Desde el segundo punto, cada punto tiene un asa:
      A roja y el último azul, como «coloured red or blue, to identify the start and end points», y B, cuando hay
      tres, gris **[SIN FUENTE]**: el color de selección del tema claro es un azul como el del final y no se
      distinguían (captura offscreen del 2026-12-11). El asa de B mueve el final de AB y el principio de BC.
    - **Lo que se lee.** Mientras se arrastra, la lectura del panel y de la barra de estado cambia en vivo («the
      length, angle and coordinate data … will be interactively updated»). Al soltar, el punto queda en la medida y la
      vista recibe los datos sin encuadrar (decisión 41). Un clic sobre un asa la arrastra y no pone otro punto.
    - **El enganche.** Las asas se enganchan al vértice dibujado más cercano a 10 px (OGR-CoreBlock dibuja el asa
      enganchada más grande y llena: «the cube will become larger, and will change from a dotted to solid line
      mode»).
      - Tres órdenes marcables dicen a qué se engancha, en un submenú «Measure Snap»/«Enganche de la medida» de
        «View» y en el menú contextual mientras se mide: «Snap to Wedges», «Snap to Excavation» y «Snap to Bolts». Es
        la referencia: «By default, the Snapping mode is toggled ON for all entities … right click and you can toggle
        the snap mode on or off for the tunnel, wedge or bolt vertices».
      - Valen para las asas (clases `blocks`, `surfaces` y `segments` de OGR-CoreBlock) y para los clics. No se
        guardan con el proyecto: la referencia las cambia en el menú contextual.
      - La clase `surfaces` de OGR-CoreBlock lleva también el terreno y el truncamiento extruidos, y `segments` las
        otras partes de la medida. Es más de lo que nombra la referencia («tunnel»), y se acepta: son vértices
        dibujados del modelo.
    - **Componentes.** La lectura suma las componentes de A→B en X, Y y Z locales. La ayuda: «In the orthogonal views,
      the components of the length in the viewing plane, will be listed (Top View = X, Z lengths, Front View = X, Y
      lengths, Side View = Z, Y lengths)». La lectura es una para toda la vista, así que da las tres. El ángulo en el
      plano de cada panel queda fuera, porque la ayuda dice desde qué eje se mide pero no hacia dónde crece
      **[SIN FUENTE]**.
45. **El dato emergente de un bulón en 3D** (RF-18; amplía la decisión 25; ayuda «Data Tips»: bolts en «2D views … and
    3D views»; «Min … bolt property name …»; «Max … a complete list of support properties … For pattern bolts … spacing
    and orientation»). Cada bulón dibujado lleva su texto (`Segments3D.tips`), el mismo que en los diseñadores (009,
    `support_tip`). «Min» da su propiedad. «Max» suma su longitud, el espaciado de su malla y, para el que actúa sobre
    una cuña, esa cuña y su modo de rotura. Con «None», ninguno (`tips=None`). La medida no lleva dato emergente.
46. **Reglas de los paneles ortogonales: todavía no** (RF-6; anomalía de OGR-CoreBlock, regla 6). *Sustituida por la
    decisión 49 con la `v0.1.4` (cambio del 2026-12-11 (2)).*
    - **Por qué no encajan.** Las reglas de la `v0.1.3` numeran «a lo largo del eje horizontal (abajo) y vertical
      (izquierda) de la pantalla», desde `ruler_origin` y en `ruler_unit`. Con las cámaras de la `v0.1.3` y los ejes
      locales de la 003 (túnel de trend 0 y plunge 0, comprobado el 2026-12-11), la pantalla de cada panel va así:
      - en la planta, a la derecha va +X y hacia arriba −Z;
      - en el alzado, a la derecha +X y hacia arriba +Y;
      - en el perfil, a la derecha −Z y hacia arriba +Y.

      Las reglas darían −Z en la planta y el perfil, donde la barra de estado (RF-8) y la referencia («3D
      Coordinates»: «Top view X, Z … Side view Z, Y») dan Z. Ni el origen ni la unidad pueden cambiar el signo de un
      solo eje: un factor negativo cambiaría todos.
    - **Qué se hace.** No se ofrecen. La orden `show_rulers` de OGR-CoreBlock no se pone en los menús de esta ventana
      y sigue apagada. Se devuelve a OGR-CoreBlock con la evidencia, en la respuesta de su aviso: que una regla numere
      el eje local del programa más alineado con su borde, con su signo; por ejemplo, con los ejes locales en
      `View3DData`.
    - **Alternativa descartada.** Encenderlas así: dos de las seis reglas contradirían la barra de estado.
47. **Nombres de panel con el eje empinado** (RF-2; amplía la decisión 12; ayuda «3D Wedge View», «Naming of Orthogonal
    Views»: «If the plunge is 70 degrees to 90 degrees … the views are named Side / Top / Side (ie. the "front" view
    becomes the "top" view …)»).
    - **Por qué cambia el nombre.** Los paneles de la referencia miran a lo largo de los ejes locales: su «Front» mira
      a lo largo del eje del túnel (por eso pasa a ser «Top» en un pozo). Los de OGR-CoreBlock miran a lo largo de
      los globales: la planta siempre hacia abajo y el alzado en horizontal hacia el trend. Desde 70°, el panel que
      mira (casi) a lo largo del eje es la planta, que ya es una vista desde arriba y conserva su nombre. El alzado
      mira de lado y se rotula «Side»/«Perfil» (`panel_names={"front": tr("Side")}`), como los dos «Side» de la
      referencia.
    - **El reparto que propone OGR-CoreBlock** (`{"plan": "Side", "front": "Top", "side": "Side"}`) toma los nombres
      por la posición del panel y llamaría «Side» a la planta, que mira hacia abajo. Se le devuelve con esta
      evidencia.
    - **Lo que no cambia.** El título del pozo (decisión 12) sigue diciendo que la planta muestra la sección. Al
      cambiar de idioma, la vista recibe otra vez los datos sin encuadrar.
48. **Lo que queda de la decisión 36.** Llegaron, y entran con este cambio, cuatro de los cinco puntos pedidos:
    segmentos que se eligen y arrastran (decisiones 42 a 44), el dato emergente de un segmento (45), los nombres de
    panel (47) y la cámara (41). Las reglas (46) vuelven a OGR-CoreBlock, y con ellas el reparto de los nombres (47),
    en la sección «Respuesta de OGR InfraBlock» de
    `../../Promps/2026_12_11_coreblock_avisa_infrablock_v0.1.3.md`.

## Cambio del 2026-12-11 (2): las reglas en los ejes del programa (OGR-CoreBlock `v0.1.4`)

OGR-CoreBlock aprobó y publicó su RF-38 (la `v0.1.4`, compatible), con el que respondió a la decisión 46. Fijada aquí en
el commit `4449d97` (suite: 896 pasados, 0 fallos). La propietaria pidió el 2026-12-11 seguir con el aviso. Cambia RF-6.
No cambia el formato.

[PROPUESTO 2026-12-11, con su evidencia. Para la revisión de la propietaria.]

49. **Las reglas, en los ejes locales** (RF-6; sustituye a la decisión 46). La vista recibe los ejes de la 003
    (`ruler_axes`: «X», «Y», «Z» con los vectores de `scene.frame`, en globales), el origen global (el de las coordenadas
    locales de la barra de estado, RF-8: `frame @ punto`) y la unidad de longitud del proyecto (`ruler_unit`: el factor
    de metros a ella y su símbolo). Cada regla toma el eje más alineado con su borde, con su signo y su nombre: con un
    túnel de trend 0 y plunge 0, la planta da X abajo y Z a la izquierda creciendo hacia abajo, el alzado X e Y, el perfil
    Z (creciendo hacia la izquierda) e Y; lo mismo que la barra de estado y la referencia («3D Coordinates»: «Top view X,
    Z … Front view X, Y … Side view Z, Y»). Los nombres «X», «Y», «Z» no se traducen.
50. **Solo con el eje horizontal o vertical (a 5°)** (era la duda que el aviso deja al programa). La cifra de una regla
    es la distancia a lo largo de su borde: con el eje inclinado θ, el eje local que va con él no está en el plano de la
    pantalla y la cifra se queda en cos θ de la coordenada (a 10°, un 1,5 % menos por metro, según el aviso). Hasta 5° el
    error es de un 0,4 % (cos 5° = 0,996); por encima, la regla diría una coordenada que no es. Por eso las reglas se
    dibujan con plunge ≤ 5° o ≥ 85° (un pozo es 90°); en otro caso la orden está en gris con su motivo («The axis
    plunges {plunge}°: a ruler would not give the coordinate; the status bar does»). La barra de estado da siempre la
    coordenada exacta (RF-8). Alternativa descartada: dibujarlas a cualquier plunge con un aviso: una regla con el
    nombre «Z (m)» que no da Z no se corrige con un texto aparte.
51. **La orden** (regla 3). «Rulers in Orthogonal Views» es una orden marcable de «View», en el grupo de las de la vista
    3D, gris fuera de una vista 3D, como las demás (B6). Es una preferencia de la ventana (`view_state`), no del
    proyecto: encendida al abrir. La orden propia del menú contextual de OGR-CoreBlock (`show_rulers`) dice lo mismo, y
    la ventana la sigue (regla 7: apagarla quita las reglas del dibujo).
52. **Lo que vuelve a OGR-CoreBlock.** Nada de las reglas. Se responde al aviso con el commit de la `v0.1.4`, el
    resultado de la suite y estas decisiones (en la sección «Respuesta de OGR InfraBlock (2)» de
    `../../Promps/2026_12_11_coreblock_avisa_infrablock_v0.1.3.md`).
53. **Anomalía de esta spec (regla 6), hallada con las reglas: el alzado no miraba a lo largo del túnel.** Las cámaras
    de OGR-CoreBlock se hacen con sus primeros datos, vacíos, y miran al Norte; después la vista solo las encuadra
    («each looking where it looked»). Así el alzado miraba al Norte con cualquier trend, en contra de la decisión 9 (el
    alzado a lo largo del eje, como la referencia), y las reglas del alzado y el perfil no salían (OGR-CoreBlock solo
    las dibuja en un panel que mira como su vista). Se corrige: con los primeros datos, y cada vez que cambia el trend,
    la planta, el alzado, el perfil y la perspectiva vuelven a su vista con el trend nuevo (`standard` de OGR-CoreBlock,
    sin guardarlas en «Previous View»); lo demás que cambia sigue sin mover las cámaras (decisión 41). Una perspectiva
    girada por el usuario vuelve a la de inicio al cambiar el trend: el modelo entero ha girado.

## Cambio del 2026-12-17: el encuadre de todo (OGR-CoreBlock `v0.1.12`)

54. **La vista 3D encuadra el túnel con sus cuñas.** OGR-CoreBlock `v0.1.12` añade `View3DOptions.frame`
    (`"blocks"`, por defecto, o `"all"`: los bloques, el entorno mostrado y los segmentos dibujados) y la orden
    `zoom_fit_all` («Encuadrar todo»), y vuelve a encuadrar al cambiar de tamaño (RF-39, RF-40 de su spec 015). Las
    vistas de este programa se crean con `frame="all"`, así que la primera imagen, las vistas tipo y el cambio de tamaño
    muestran la excavación entera con sus cuñas, y las cámaras que pone el programa al cambiar el rumbo (decisión 53)
    también. En el menú contextual, «Encuadrar todo» va junto a «Encuadrar» (que encuadra las cuñas) y «Vista
    anterior». Como «Encuadrar», no está en la barra de menús: es una orden de la vista, igual que hasta ahora.
    Descartado: dejar `"blocks"` (con un túnel largo la primera imagen no mostraba dónde están las cuñas).

## Cambio del 2026-12-20: la vista 3D se repinta sola (Revisión 01, R01-26; OGR-CoreBlock `v0.1.10`)

55. **Las vistas 3D pintan el resultado del momento, sin esperar al ratón** (RF-6, RF-10, RF-11, RF-14, RF-19, RF-23).
    La revisión vio que, tras cambiar un dato (un escalado, otra terna), el panel de cuñas daba los valores nuevos y la
    vista 3D seguía con las cuñas anteriores hasta girarla o acercarla. La causa estaba en OGR-CoreBlock: la llamada
    que pide el repintado tras marcar la escena como pendiente había quedado detrás de un `return` en la `v0.1.3`.
    OGR-CoreBlock la devolvió a su sitio en la `v0.1.10` (petición de OGR SupraBlock del 2026-12-15, que cita esta) y lo
    prueba sobre el widget suelto: un repintado tras cada llamada que cambia la escena, uno con varias seguidas y
    ninguno con la vista oculta. Este programa no tenía compensación que quitar.

    Lo que faltaba era el test **en esta ventana**: `tests/test_view3d_repaint.py`, con la ventana enseñada offscreen,
    VTK sin pintar (`set_rendering_allowed(False)`, devuelto después) y un filtro que guarda los datos y las opciones
    que cada lienzo tenía al pintar. El criterio no es el número que da el código hoy, sino que lo pintado sea lo que la
    ventana enseña en ese momento (las cuñas de la escena). Cubre un resultado nuevo en las cuatro páginas 3D y en una
    ventana de vistas, los tres escalados de la revisión (las cuñas pintadas son las de la escena y los tres dibujos
    difieren), el deslizador de separación y la opacidad, una cuña elegida con el ratón, varios cambios seguidos (un
    repintado) y una página detrás de la sección (ninguno, y el resultado nuevo al enseñarla). Con el defecto puesto
    en memoria, cinco de los siete tests fallan.

    «Multi Perspective» puede repintar una tesela dos veces tras un cambio: la vez que pide la vista y otra de Qt,
    porque la rejilla reparte otra vez el ancho de las teselas (unos píxeles) y una tesela movida o redimensionada se
    repinta. Las dos veces pinta el resultado nuevo, así que el test lo admite. Que las teselas bailen unos píxeles con
    cada cambio es una **anomalía menor (regla 6)** que no se corrige aquí: queda para la propietaria.

    Descartado: compensar aquí con `canvas.update()` tras cada cambio, porque el núcleo ya lo hace y una segunda petición
    solo se juntaría con la primera; y copiar el test del núcleo, porque prueba el widget, no que este programa le dé
    sus datos por un camino que pida el repintado.

## Cambio (2) del 2026-12-20: el panel lateral (Revisión 01, R01-07)

56. **El panel del eje y el de la vista toman el alto de su contenido; la lista de cuñas, el resto** (decisión 5).
    Medido en la ventana real con la letra de Windows a 1920×1009 (una pantalla de 1080 maximizada): eje 112 px, vista
    567 px en todas las vistas (un `QStackedWidget` mide su página más alta; en la sección solo dice una línea) y cuñas
    229 px, de los que la lista recibía 56. Ahora las páginas del panel de la vista van en una zona desplazable cuyo
    alto máximo es el de la página que enseña a su ancho (las demás páginas no cuentan: política `Ignored`); el panel
    no crece en vertical (`Maximum`) y, cuando cambia de página o de alto, pide el suyo a la ventana (`resizeDocks`,
    tras una vuelta del bucle de eventos para que la columna vea su máximo nuevo), que lo toma de la lista. El panel
    del eje, igual, con el alto de sus campos y su nota. El de las cuñas es el único que crece; su tabla conserva un
    mínimo (la cabecera y tres cuñas de tres líneas): lo que no cabe entonces del panel de la vista se desplaza dentro
    de él (pantallas de 768). La zona es tan ancha como la página más ancha, como antes: la columna no cambia de ancho
    con la vista y nada se corta de lado. En las vistas 3D, la lista de casillas de «Chosen Wedges» solo aparece con
    esa elección (el programa de referencia enseña su botón de elegir solo con su «User Defined»), y «Show triangles» y
    «Contour Options...» solo con algún contorno (con «No Contours» estaban grises y a la vista). Resultado, Tutorial 01
    a 1920×1009, en inglés y en español: se leen enteras las seis cuñas en todas las vistas (en 3D, la lista 293 px y
    el panel de la vista 340 px sin desplazarse); la caverna, las cuatro. A 1366×697, en 3D, la lista conserva su mínimo
    (156 px: dos o tres cuñas) y el panel de la vista se desplaza. Descartado: un solo panel con todo (cambia esta decisión 5 y las órdenes de «View» de cada panel);
    proporciones fijas (en la sección sobra la mitad).
57. **Los diseñadores ofrecen en el panel sus cuñas y sus bulones** (RF-12, RF-13; spec 009, RF-27). La ayuda del
    programa de referencia («Wedge Visibility», «Perimeter Support Designer», «End Support Designer») da la visibilidad
    de cuñas en los dos diseñadores, la de la vista 3D en el de perímetro y una propia («End Wedge Visibility») en el
    de frentes, «independent of» la otra. Aquí el panel de la vista enseña en el diseñador de perímetro «Wedge
    Visibility» (la misma elección que las vistas 3D, `view_state.wedges`, que ahora también decide qué cuñas de
    perímetro dibuja y numera: `build_scene` recibe la regla del núcleo, `wedge_shown`) y en el de frentes «End Wedge
    Visibility»/«Cuñas de frente visibles» (cercana, lejana, las dos: las órdenes de «View» de la spec 009); en los dos,
    «Bolt Visibility» con las tres de los diseñadores (la preferencia de la spec 009, RF-27). El modo de rotura, la
    separación, los contornos y la medida, que son de las vistas 3D, no aparecen. El submenú «Wedge Visibility» de
    «View» y «Show All Wedges» quedan habilitados en el diseñador de perímetro (regla 3); fuera, dicen «Only in a 3D view
    or the perimeter support designer». Los bulones siguen su propia visibilidad aunque su cuña esté oculta, como en 3D.
    Descartado: una visibilidad aparte para el diseñador de perímetro (la referencia la comparte); el modo de rotura en
    los diseñadores (la referencia lo da en las vistas 3D).
58. **El reparto de los paneles se recuerda** (preferencia del usuario `main_window_state`). Al cerrar una ventana de
    proyecto se guarda `saveState` (qué paneles se ven, en qué lado, flotantes o no, su ancho y su alto; versión 1) y
    cada ventana nueva lo toma; al cambiar de idioma, la ventana rehecha toma el de la vieja. Las órdenes «View → …
    Panel» quedan marcadas según lo que se ve. El alto recordado vale dentro de la decisión 56. Un estado que no se lee
    (otra versión, datos rotos) se ignora y quedan los paneles de partida. La ayuda del programa de referencia
    («Sidebar»): «the program will remember the change». Descartado: guardarlo en el proyecto (es de la pantalla de cada
    uno). El tamaño de la ventana de proyecto sigue sin recordarse (la pieza común `ogr_ui.window_places` no se usa
    aquí): queda anotado para la revisión de ventanas (R01-11).

## Cambio (3) del 2026-12-20 (Revisión 01, R01-08): el sostenimiento en las vistas 3D

La propietaria pidió el 2026-12-20 reevaluar R01-08 de la Revisión 01 (fuera del repositorio) contra el código, la
bibliografía y la documentación y llevarlo hasta el final. Dependencias comprobadas (regla 10): 009 y 011 hechas; de
OGR-CoreBlock, lo que trae la `v0.1.19` fijada (`support.force_diagram`, spec 008, RF-8; `Segments3D` con un color por
segmento y atado a un bloque, y `Surface3D` con su opacidad, spec 015). Sin cambio de formato ni de huella: lo nuevo son
órdenes y estado de la ventana. Cambian RF-13 (decisiones 59 a 61) y RF-18 (decisión 62). La parte de los diseñadores,
en la spec 009 (decisiones 34 a 39). Tareas T39 a T42.

59. **El menú y el doble clic de todo bulón en 3D** (RF-13; amplía la decisión 43). La decisión 43 daba menú solo a los
    bulones sueltos; el tutorial de sostenimiento de perímetro de la referencia edita la malla y las propiedades con el
    botón derecho «on ANY bolt in the pattern in any pane» («is only available as a right-click shortcut» en 3D). Ahora,
    sobre cualquier bulón: «Move Spot Bolts» si es suelto (como antes), «Edit … N...», «Delete … N» y «Bolt
    Properties...» de su elemento (las mismas órdenes que en el diseñador, decisión 34 de la 009) y las dos órdenes de
    la decisión 60; debajo, el menú de la vista. La gunita (una superficie del contexto, que la vista no elige) y la
    presión (que no se dibuja en 3D, tampoco en la referencia) se editan en el diseñador. **Un doble clic justo sobre un
    bulón** abre la edición de su elemento; en el resto del panel sigue maximizándolo (RF-7; el tutorial: «Maximize the
    Perspective view by double-clicking»). Descartado: hacer de la gunita un bloque elegible (se separaría con las cuñas
    y se rotularía como ellas).
60. **Los diagramas de fuerza y las intersecciones** (RF-13; la ayuda «Bolt Force Diagrams»: «displayed directly on the
    bolts … through the Display Options dialog or the right-click menu»; el tutorial: «Support Force Diagram» y
    «Bolt-Joint Intersection» en el menú de un bulón). Dos órdenes marcables, «Bolt Force Diagrams»/«Diagramas de fuerza
    de los bulones» y «Bolt–Joint Intersections»/«Intersecciones bulón-junta», en «View», en el menú de un bulón y como
    casillas en el panel de las vistas 3D (grises fuera de ellas). No se guardan con el proyecto, como el modo de rotura
    de la decisión 19: el tutorial pide quitarlas al acabar.
    - **El diagrama** (`core/views/diagrams.py`, sin Qt): sobre cada bulón dibujado, la capacidad a tracción a la
      distancia x de la cabeza (OGR-CoreBlock, `force_diagram`, con las propiedades de cálculo de la norma que usa el
      equilibrio) en 41 puntos, cada tramo en el color del modo que la limita: los de la ayuda como los dibuja OGR
      SupraBlock (su spec 010, decisión 11: arranque verde, tracción rojo, desconchado cian, compresión azul oscuro,
      corte magenta, definido por el usuario amarillo, fuerza simple verde oscuro). Un bulón que actúa por corte se
      dibuja constante a su fuerza («a constant (shear) support force»); uno que actúa a compresión, con su diagrama en
      el color de ese modo **[SIN FUENTE]**. El diagrama se levanta perpendicular al bulón en el plano que forma con el
      eje del túnel (con la X local si va a lo largo del eje) y la mayor capacidad dibujada mide un quinto del bulón más
      largo **[SIN FUENTE]**; una línea de la cabeza y otra del final lo cierran. Se mueve con la cuña, como su bulón.
      La leyenda (el color y el nombre de cada modo: nunca el color solo, B4) va en el panel mientras están encendidos:
      la vista 3D del núcleo no tiene leyenda para segmentos.
    - **La intersección**: una cruz de tres trazos en los ejes locales, de un 4 % del bulón **[SIN FUENTE]**, en el
      color de tinta del tema, donde cada bulón que actúa sale de su cuña (la cabeza más su longitud dentro, a lo largo
      del bulón: el resultado «bolts»), atada a la cuña.
    - El dibujo se escribe aquí con piezas públicas del núcleo y se pide a OGR-CoreBlock como pieza común (blanda:
      `../../Promps/2026_12_20_infrablock_pide_coreblock_diagrama_de_bulon.md`). Descartado: guardarlas en las opciones
      de visualización (cambiaría el formato 11); esperar al núcleo.
61. **La gunita en 3D** (RF-13; el tutorial: «semi-transparent shading on the perimeter where the shotcrete has been
    applied. The colour corresponds to the shotcrete colour … only the colour of the innermost layer»). La escena
    (`Scene3D.shotcrete`) parte el contorno por los extremos de todas las capas de perímetro y da a cada tramo cubierto
    la capa más interior que lo cubre (la última de la lista: la que el diseñador dibuja más adentro), une los
    contiguos de una misma capa y extruye cada uno a lo largo del túnel dibujado, separado de la excavación hacia el
    hueco un 0,4 % del tamaño de la sección **[SIN FUENTE]** (la `v0.1.19` no aparta las superficies coincidentes;
    la `v0.1.20` sí). Se dibuja como superficie del contexto, opacidad 0,5 **[SIN FUENTE]**, en el color de su propiedad
    y gris con la escala de grises. La de los frentes no se dibuja en 3D: la referencia no lo describe y su cara es la
    de una cuña, que se separa; sigue en la leyenda del diseñador de frentes. Descartado: una superficie por capa (se
    mezclarían los colores donde se solapan).
62. **El dato emergente de un bulón en 3D** (RF-18; amplía la decisión 45; el tutorial: «Bolt Property Type, … Wedge
    Length, Anchorage Length, Bolt Failure Mode, Support Force, and Bolt Efficiency»). Con «Max», un bulón que actúa
    suma «Wedge length 0.083 m · anchorage 4.917 m» y «Force 0.08754 MN · efficiency 0.8754» en las unidades del
    proyecto (B12). Los trae el bulón de la escena (`BoltSegment.inside`, `anchored`, `force`, `efficiency`, del
    resultado). «Min» sigue con la propiedad.

## Cambio (4) del 2026-12-21 (Revisión 01, R01-28): contornos y pozo

63. **Una cuña con contornos conserva sus aristas** (RF-17). Con contornos, las caras de junta de cada cuña son una
    malla de triángulos y la vista dibuja aristas solo con «Mostrar los triángulos»; sin ella no había ninguna, y la
    cuña perdía su forma donde los tonos bajos de la escala se funden con el fondo. Ahora cada cuña con contornos lleva
    sus aristas (las de sus caras, sin las que separan trozos coplanares de una cara: `wedge_edges`) como segmentos del
    color de la tinta del tema, atados a su bloque de contornos (se separan con él). Con «Mostrar los triángulos», como
    antes. La luz de las caras y el color de la leyenda son de otra spec de la revisión.
64. **Los nombres de las vistas de un eje empinado y de la planta de un pozo** (RF-2; cambia la decisión 47). Las dos
    vistas laterales se llamaban «Side» las dos, como en la referencia. Ahora cada una dice hacia dónde mira: «Perfil
    hacia {azimut}°», el alzado hacia la dirección del eje y el perfil hacia esa dirección menos 90°
    (`camera.view_direction` de OGR-CoreBlock). La planta de un pozo se llama «Planta: sección del pozo» y la vista ya
    no pone arriba «Pozo vertical: la planta muestra la sección», que caía sobre la brújula del panel de perspectiva.

## Cambio (5) del 2026-12-22 (Revisión 01, R01-10): números, contornos y leyenda en 3D

65. **El número de una cuña, junto a su vértice** (RF-26). OGR-CoreBlock pone el rótulo de un bloque en el vértice más
    alejado en pantalla del centro del bloque, y quita el que tape a otro. En una cuña ese vértice es una esquina de su
    traza en la excavación, compartida o casi con la cuña vecina: medido en seis modelos, el número caía de 5 a 275 px
    del vértice, a veces sobre otra cuña, y en dos modelos faltaban la [9] y la [10] en la perspectiva. Ahora va junto al
    vértice de la cuña (`WedgeSolid.apex`; con la cuña cortada por una superficie, el vértice dibujado más cercano a él),
    por el lado de fuera; si ese sitio está ocupado, gira alrededor del vértice; si no queda ninguno libre, el que menos
    tapa, y nunca se quita. Lleva un halo del color del fondo, para leerse sobre una cara oscura, y sale más pálido
    cuando el vértice queda detrás de otra cuña. No hay número si el vértice está fuera del panel. Descartado: esconder
    los números de los vértices tapados (la vista dejaría cuñas visibles sin número).
66. **Los contornos, con el color de la leyenda** (RF-17). Las caras con valores tenían luz y, delante, la excavación
    translúcida: ningún píxel tenía un color de la leyenda (0 en el modelo de tensiones de la revisión; 73 078 ahora).
    MIENTRAS hay contornos, ninguna cara tiene luz, y la excavación, el terreno y la gunita se dibujan en líneas. Como sin
    luz las caras de un mismo color se funden, todas las cuñas llevan sus aristas (amplía la decisión 63), también las de
    frente. Las caras sin valores (las libres y las de las cuñas sin contorno), en la decisión 69.
    Descartado: quitar la luz y dejar la excavación translúcida (su color se mezcla con el de la cara).
67. **La leyenda, en el rango central si se pide** (RF-27). «Fit Legend to Central Range»/«Ajustar la leyenda al rango
    central», en «View Panel» y en «View ▸ Contours»: la leyenda automática deja fuera el 2 % del área de las caras con los
    valores menores y el 2 % con los mayores. Por área y no por triángulos, para que dividir más una esquina no mueva la
    leyenda. El 98 % es el de OGR-GUI para su máximo automático (`ContourField.fit_percentile`). Apagada al empezar: el
    extremo importa (decisión 24). Las caras de los extremos toman el color del extremo de la leyenda, y una nota en el
    panel dice de dónde a dónde van los datos. En gris con su motivo si no hay contornos o si el rango está fijado en
    «Contour Options...». Es de la ventana, como el contorno elegido: no se guarda.
68. **La cuña entera en cada panel de «Multi Perspective»**. Se cumple desde la decisión 54 (el encuadre de todo): medido
    en seis modelos, ninguna cuña cortada, tampoco girada (0 de 324 encuadres). Los trazos negros que la revisión vio
    sueltos son las aristas de las caras finas de la cola de una cuña. Un test lo guarda.
69. **Con contornos, las caras sin valores van en gris** (RF-17; decisión de la propietaria del 2026-12-23). Las caras en
    la excavación y todas las de una cuña sin contorno llevan el gris de las caras de recorte: un color de cuña o de junta
    podía leerse como un valor (el morado de la [9] se parece al extremo bajo de la escala). Cada cuña se reconoce por su
    número y sus aristas; al quitar los contornos vuelven los colores. Con la
    paleta «Greyscale» de «Contour Options...», que el usuario elige, el gris sí está en la escala. Descartado: conservar el color de la cuña, como el
    programa de referencia.

Los dos primeros son una copia local (`gui/view3d_local.py`) sobre la vista de OGR-CoreBlock hasta que él los traiga
(petición del 2026-12-22, blanda): un test falla cuando deje de hacer falta. [Cambio del 2026-12-24: llegó con la
`v0.1.26` del núcleo y la copia se quitó, decisión 75.]

Dependencias comprobadas el 2026-12-22 (regla 10): las de la tabla, sin cambios, con la `v0.1.25` fijada; reevaluada ese
día contra ella y contra el código. Nada nuevo es duro.

## Cambio (6) del 2026-12-23 (Revisión 01, R01-35): una imagen a escala

70. **Dos puntos fijan escala, giro y posición** (RF-28). Son cuatro coordenadas para cuatro incógnitas: la única semejanza
    que lleva un par de puntos al otro. Sin giro, o no se cumplen los dos puntos o hay que deformar la imagen, y un plano
    escaneado casi nunca está recto. Las proporciones son las del fichero, aunque se hubiera estirado a mano. Los puntos se
    marcan sin enganches (la rejilla los movería); un clic fuera de la imagen y un punto tecleado se rechazan con su
    motivo. Después, un solo diálogo con las cuatro coordenadas, que dice la escala y el giro antes de aceptar: un giro
    raro delata una coordenada mal escrita. Conviene que los puntos estén lejos uno de otro: el error de marcarlos se
    multiplica con la distancia. En la API, `image_scale`, con los puntos en píxeles del fichero; su tamaño se lee de la
    cabecera (PNG, JPEG, BMP y GIF), sin Qt ni dependencias nuevas. Descartado: un diálogo tras cada punto, que no deja ver
    el resultado de los dos.
71. **Formato 18**: `image` gana `angle` (grados, antihorario). Las esquinas guardadas siguen siendo la superior izquierda
    y la inferior derecha de la imagen, giradas ese ángulo. Una imagen de un fichero anterior se abre con cero. Volver a
    enlazar la imagen conserva su sitio y su giro. `tests/data/format_v18.ogrib`.
72. **Las imágenes, debajo de todo menos de la rejilla** (cambia la decisión 27, que las pintaba encima): opacas, tapaban
    la sección calcada. Las demás anotaciones siguen encima. Con una imagen a la vista, la sección, las superficies, lo que
    se dibuja y los puntos marcados llevan un borde del color del lienzo: en el tema oscuro sus líneas son claras y se
    perdían sobre un plano escaneado. «Zoom All» encuadra también las anotaciones visibles.
73. **La imagen no estorba**: sobre la sección, una superficie o un elemento del sostenimiento, el botón derecho y el doble
    clic son los suyos, no los de la imagen de debajo. Arrastrar una anotación empieza al pasar de 4 píxeles: un clic que
    temblaba uno sacaba de su sitio una imagen a escala, sin avisar.
74. **La imagen se lee una vez** mientras su fichero no cambia (antes, en cada repintado), con hasta 1 GB de memoria (Qt
    admite 256 MB: un plano grande escaneado pasa de ahí). La que está pero no se puede leer lo dice así, y no «Image not
    found».

## Cambio (7) del 2026-12-24 (OGR-CoreBlock `v0.1.27`): sin la copia local de la vista 3D

75. **Los números y los contornos, del núcleo** (RF-17, RF-26). OGR-CoreBlock trae desde la `v0.1.26` lo que se le pidió
    (su spec 015, RF-42 y RF-43): cada cuña da su vértice (`Block3D.label_point`, de `WedgeSolid.apex`) y las vistas
    piden `flat_fields`. Se borra `gui/view3d_local.py`, que tocaba partes privadas del núcleo. Las caras con contornos
    de una cuña son otro bloque («c8» de «w8») y llevan el mismo vértice: así el núcleo sabe que son trozos de una y
    ninguna tapa el vértice de la otra. Los tests de las decisiones 65 y 66 se quedan y miden lo mismo sobre lo que
    dibuja el núcleo; el centinela de la copia se va con ella. Descartado: dar el vértice solo a la cuña (con contornos,
    sus propias caras harían pálido su número).

## Dudas abiertas

Ninguna. Las tres del borrador se cierran en las decisiones 17 («Frontal y perspectiva» se mantiene), 28 (anotaciones
en el `.ogrib`, imágenes por su ruta) y 32 (el equipo de la propietaria). Las marcadas **[SIN FUENTE]** quedan para
su revisión.
