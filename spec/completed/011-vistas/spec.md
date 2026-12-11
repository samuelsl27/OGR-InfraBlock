# Spec 011 — Vistas

> Estado: aprobada (2026-12-11) tras la reevaluación; hecha el mismo día. La propietaria pidió reevaluarla contra el código, la
> bibliografía y la documentación, y seguir con plan, tareas e implementación hasta completarla. Las tres dudas
> abiertas se cierran con la evidencia de la referencia en «Decisiones de la reevaluación» (1 a 40), para su
> revisión.
>
> **Hecha (2026-12-11).** Validada con 823 tests en verde, 65 de esta spec (`tasks.md`, «Validación»); la propietaria
> confirmó C-014 y C-015 con la `v0.1.2`, dio por buenas las decisiones de la reevaluación (1 a 40) y las capturas, y
> la cerró. La anomalía del test de tiempos de la 010 (anotada en la validación) queda para ella.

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

La necesitan (dependencia dura): I-012, I-014.

Última reevaluación: 2026-12-11 (`/sdd-clarify`), contra las specs 001 a 010 terminadas y su código (la vista de la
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
  «Perfil» (decisión 6).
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
  flecha del norte, el cubo de orientación y los ejes (decisiones 9 a 12; las reglas de los paneles ortogonales se
  piden a OGR-CoreBlock, decisión 36).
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
- **RF-13** (ubicuo): EL SISTEMA dibujará en 3D los bulones según «Bolt Visibility»/«Bulones visibles»: los que
  cortan cuñas (atados a su cuña, se mueven con ella), todos, ninguno, o los de un modo de rotura del bulón; en el
  color de su propiedad, como los diseñadores (spec 009, RF-27; decisión 19).
  Recibido de la spec 009 (2026-12-09, su decisión 11): mover los bulones sueltos (su RF-14), aquí con «Move Spot
  Bolts...»/«Mover bulones sueltos...» (decisión 20), y los bulones dibujados en 3D con su visibilidad (la parte 3D
  de su RF-27); la 009 da su posición en el resultado («bolts»: cabeza y final de cada bulón que actúa) y en el modelo.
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
  (a 10 px), o al punto de la cara de cuña bajo el cursor, dará la longitud entre los dos primeros, su trend y
  plunge, sus coordenadas X, Y, Z locales y, con un tercero, el ángulo en el segundo, y dibujará la medida en todos
  los paneles; Escape la termina (decisión 23).
- **RF-17** (ubicuo): EL SISTEMA dibujará sobre las caras de junta, cuando el usuario lo elija («Contours»/
  «Contornos» del panel), los contornos de tensión normal, tangencial, σ1, σ3, σx, σy o τxy (spec 008) o de presión
  de agua (spec 007), con su leyenda, su rango automático o fijado y su paleta («Contour Options...»/«Opciones de
  contornos...» de OGR-GUI) y los triángulos de la malla si se piden (decisión 24).
- **RF-18** (evento): CUANDO el usuario pase el ratón sobre una cuña (3D y diseñadores), un bulón, un vértice de la
  sección o una anotación (2D), EL SISTEMA dará sus datos principales en una etiqueta emergente, con el modo
  «Max»/«Máx.», «Min»/«Mín.» o «None»/«Ninguno» de «View → Data Tips»/«Ver → Datos emergentes», una preferencia
  del usuario (decisión 25).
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
- Reglas en los paneles ortogonales 3D, arrastrar con asas los extremos de un bulón suelto en 3D, datos emergentes de
  un bulón en 3D y rotular «Top» la vista de un pozo: piden a OGR-CoreBlock poder elegir y arrastrar segmentos,
  reglas y nombres de panel (decisión 36, petición escrita en `../../Promps/`).
- Texto automático de las cajas de texto (los datos del informe, spec 014); orden de dibujo entre anotaciones
  («traer al frente»); «aplicar a todas» en el formato.

## Criterios de finalización

- [x] Todos los RF con su test en verde y la suite entera en verde (823 tests, 2026-12-11).
- [x] Capturas offscreen de cada vista con el Tutorial 01 en los dos idiomas y los dos temas; la demostración manual,
  con la propietaria.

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
    referencia renombra «Side/Top/Side» por encima de 70°).
13. **Órdenes de la vista 3D** (RF-7): las de OGR-CoreBlock (doble clic maximiza, «Four views»…) más dos que la
    referencia tiene y OGR-CoreBlock no: «Reset Rotation» (la perspectiva de partida, «the default viewing angle») y
    «North Up» (una perspectiva que mira al norte, 30° hacia abajo, con el norte arriba). Las dos cambian la cámara
    del panel de perspectiva por la API pública de la cámara de OGR-CoreBlock. Todas en «View» (regla 3) y las de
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
    sería otra petición a OGR-CoreBlock (decisión 36).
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
    cuñas (OGR-CoreBlock elige bloques); en la estereográfica, el texto de estado de OGR-CoreBlock.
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
    geometría (B10); cambiar colores, visibilidad o la medida conserva las cámaras.
34. **El encuadre de la vista 3D** es el de OGR-CoreBlock (las cuñas visibles; el contexto si no hay ninguna): cuñas muy
    alargadas quedan dentro (caso límite).
35. **«Zoom All»** de «View» encuadra la vista activa (la sección como hasta ahora; en las 3D, todos sus paneles).

**Lo que toca a otras piezas**

36. **Petición a OGR-CoreBlock** (regla de la relación con el núcleo): elegir y arrastrar segmentos (las asas de un bulón
    suelto, los extremos de la medida), datos emergentes de un segmento, reglas en los paneles ortogonales, nombres de
    panel del programa (un pozo: «Side/Top/Side») y fijar la cámara de un panel por la API. Queda escrita en
    `../../Promps/2026_12_11_infrablock_pide_coreblock_vista_3d.md`; esta spec funciona sin ella (decisiones 13, 20, 23).
37. **Decimales** (001, decisión 3: «los decimales no van al fichero: son del usuario, en las opciones de
    visualización»): los números de las vistas siguen los decimales por magnitud de OGR-CoreBlock 012 (los de toda la
    ventana); las cotas tienen los suyos en su formato (la referencia: «the number of decimal places» de una cota).
    Una opción global de decimales no está en ninguna página de la referencia **[SIN FUENTE]**: queda fuera.
38. **Informe (014)**: toma las imágenes de las vistas con la misma función de exportación (RF-22).
39. **Probabilístico (012) y orientación (013)**: añaden sus vistas al selector (decisión 2) y pueden usar la vista 3D
    con las cuñas medias.
40. **Anomalía de la referencia (regla 6)**: sus rótulos de las vistas 3D salen corruptos (letras desplazadas una
    posición, `_notas_sesion.md`); aquí son los de OGR-CoreBlock, traducidos (RF-2).

## Dudas abiertas

Ninguna. Las tres del borrador se cierran en las decisiones 17 («Frontal y perspectiva» se mantiene), 28 (anotaciones
en el `.ogrib`, imágenes por su ruta) y 32 (el equipo de la propietaria). Las marcadas **[SIN FUENTE]** quedan para
su revisión.
