# Spec 011 — Vistas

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

Fase 3 del roadmap de Block (`../../00_ROADMAP.md` desde la carpeta del
repositorio; no se versiona).

| Dependencia | Dónde | Tipo | Hecha cuando |
|---|---|---|---|
| C-014 Widget de estereográfica | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.2.0` o posterior |
| C-015 Vista 3D de bloques | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.2.0` o posterior |
| I-005 Cuñas de perímetro y de frente | este repositorio | **dura** | `005-cunas-de-perimetro-y-de-frente` está en `spec/completed/` y marcada en el roadmap («Hecho») |

La necesitan (dependencia dura): I-012, I-014.

Última reevaluación: ninguna todavía (se hace con `/sdd-clarify` antes del plan,
y otra vez si cambia alguna dependencia).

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

## Historias de usuario

- H1: Como geotécnico quiero ver las cuñas en 3D alrededor del túnel, separarlas de su hueco y girar
  el modelo.
- H2: Como geotécnico quiero cambiar las juntas desde la estereográfica y ver las cuñas al instante.
- H3: Como geotécnico quiero ver cada cuña por separado con sus datos.
- H4: Como geotécnico quiero medir una distancia o un ángulo entre puntos de las cuñas.
- H5: Como autor quiero anotar una vista con textos, cotas e imágenes y exportarla.

## Requisitos funcionales (EARS)

**Selector y vistas**

- **RF-1** (ubicuo): EL SISTEMA tendrá estas vistas, con su atajo: «Opening Section»/«Sección»
  (Ctrl+1), «Stereonet»/«Estereográfica» (Ctrl+2), «3D Wedge View»/«Vista 3D» (Ctrl+3),
  «Multi Perspective»/«Cuña a cuña» (Ctrl+4), «End Wedges»/«Cuñas de frente» (Ctrl+5),
  «Front, Perspective»/«Frontal y perspectiva» (Ctrl+6), los diseñadores de perímetro (Ctrl+7) y de
  frentes (Ctrl+8) (spec 009), el gráfico del eje del túnel (Ctrl+9, spec 013) y la vista de
  probabilidad (Ctrl+0, spec 012).
- **RF-2** (ubicuo): EL SISTEMA rotulará cada vista y cada panel de una vista múltiple con su nombre
  traducido y legible.

**Sección**

- **RF-3** (ubicuo): EL SISTEMA mostrará en la sección el contorno con sus vértices, las superficies
  (spec 006), los puntos de la malla de agua (spec 007), reglas en las unidades de longitud, rejilla y
  las herramientas de dibujo de la spec 002.

**Estereográfica**

- **RF-4** (ubicuo): EL SISTEMA mostrará en la estereográfica (hemisferio inferior, igual ángulo por
  defecto o igual área) las juntas como círculos máximos con su número y orientación, en su color,
  las no usadas en gris claro (ocultables), y el eje del túnel como trazo hasta su trend con una cruz
  en su plunge.
- **RF-5** (ubicuo): EL SISTEMA tendrá en el panel de la estereográfica el dip y la dip direction de
  cada junta de la terna con flechas, que recalculan al momento.

**Vista 3D**

- **RF-6** (ubicuo): EL SISTEMA mostrará en la vista 3D cuatro paneles —planta, perspectiva, alzado
  frontal (la sección) y lateral— con la excavación translúcida, las cuñas opacas en su color y con
  su número junto al vértice, la flecha del norte, el cubo de orientación y los ejes con reglas.
- **RF-7** (ubicuo): EL SISTEMA permitirá maximizar un panel, girar, desplazar y acercar en cada uno,
  encuadrar todo, y «Reset north»/«Norte arriba» en la perspectiva.
- **RF-8** (ubicuo): EL SISTEMA dará en la barra de estado las coordenadas del cursor en los paneles
  ortogonales: X, Z en planta; X, Y en el frontal; Z, Y en el lateral.
- **RF-9** (ubicuo): EL SISTEMA coloreará las caras de las cuñas por junta cuando el usuario lo
  elija, con los colores de junta de la spec 004.

**Cuña a cuña, frentes y frontal**

- **RF-10** (ubicuo): EL SISTEMA mostrará en «Cuña a cuña» una perspectiva por cuña válida con su
  nombre y FS arriba y sus datos filtrados (spec 001, RF-8) abajo, con las cámaras enlazadas o
  independientes.
- **RF-11** (ubicuo): EL SISTEMA mostrará en «Cuñas de frente» las dos cuñas de frente con la
  excavación y sus datos, y en «Frontal y perspectiva» la sección de frente junto a una perspectiva;
  mientras no se calculen las cuñas de frente («Calcular cuñas de frente» desmarcado, spec 003, RF-14),
  dejará estas vistas deshabilitadas con su motivo (recibido de la spec 003, su antiguo RF-15).

**Visibilidad, traslación y animación**

- **RF-12** (ubicuo): EL SISTEMA tendrá en el panel «Wedge Visibility»/«Cuñas visibles»: todas, de
  perímetro, de frente, las de FS < diseño, o una a una por casillas.
- **RF-13** (ubicuo): EL SISTEMA tendrá en el panel «Bolt Visibility»/«Bulones visibles» (spec 009,
  RF-27).
  Recibido de la spec 009 (2026-12-09, su decisión 11): mover los bulones sueltos en la vista 3D (su RF-14) y
  los bulones dibujados en 3D con su visibilidad (la parte 3D de su RF-27); la 009 da su posición en el resultado
  («bolts»: cabeza y final de cada bulón que actúa) y en el modelo.
- **RF-14** (ubicuo): EL SISTEMA tendrá en el panel un deslizador «Wedge Translation»/«Separar cuñas»
  que mueve todas las cuñas en su dirección de deslizamiento, hacia fuera o hacia dentro del hueco,
  con un botón que las devuelve a su sitio, y Mayús/Ctrl con la rueda para moverlas a pasos grandes
  o pequeños.
- **RF-15** (evento): CUANDO el usuario elija «Animation...»/«Animación...», EL SISTEMA animará el
  movimiento de las cuñas en su dirección de deslizamiento y el giro de la perspectiva, con velocidad
  regulable, parada y salida con Escape.

**Medida, contornos y datos**

- **RF-16** (evento): CUANDO el usuario elija «Length & Angles»/«Medir longitudes y ángulos», EL
  SISTEMA medirá en 3D la distancia entre dos puntos y el ángulo entre tres, con enganche a vértices
  y aristas de las cuñas, y dará sus coordenadas X, Y, Z.
- **RF-17** (ubicuo): EL SISTEMA dibujará sobre las caras de junta los contornos de tensiones
  (spec 008) o de presión de agua interpolada (spec 007) con su leyenda y su rango automático o
  fijado.
- **RF-18** (evento): CUANDO el usuario pase el ratón sobre una cuña, una junta o un bulón, EL SISTEMA
  dará sus datos principales en una etiqueta emergente (activable).
- **RF-19** (ubicuo): EL SISTEMA tendrá opciones de visualización (colores, transparencia, tamaño de
  bulones en la vista de frente hasta el 200 %, escala de grises, proyección de la estereográfica)
  guardadas con el proyecto, con «Defaults»/«Por defecto».

**Anotación**

- **RF-20** (ubicuo): EL SISTEMA tendrá en las vistas 2D las herramientas de anotación: texto,
  línea, flecha, lápiz, polilínea, polígono, rectángulo, círculo, imagen, cotas de longitud, de X, de
  Y y de ángulo, y ejes.
- **RF-21** (ubicuo): EL SISTEMA permitirá mover, cambiar de tamaño, dar formato (color, grosor,
  relleno, fuente), copiar, ocultar y borrar cada anotación, con deshacer, y las guardará con el
  proyecto en coordenadas del modelo.

**Salida**

- **RF-22** (ubicuo): EL SISTEMA copiará cualquier vista al portapapeles y la exportará como imagen
  (PNG y SVG en 2D, PNG en 3D) con la resolución elegida.

## Requisitos no funcionales

- Validación: los rótulos de las cuatro vistas 3D son «Top», «Perspective», «Front», «Side» en inglés
  y «Planta», «Perspectiva», «Alzado», «Perfil» en español (test de textos); la cuña [8] del
  Tutorial 01, separada al máximo, se desplaza en su dirección de deslizamiento 0/90 (test sobre las
  coordenadas).
- Rendimiento: la vista 3D con seis cuñas, la excavación y 500 bulones gira a 30 imágenes por segundo
  o más en el equipo de referencia; redibujar tras recalcular, menos de 400 ms.
- Idiomas EN/ES; temas claro y oscuro con contraste WCAG AA en los colores de cuña.

## UX

Guía de interfaz (`spec/constitution/guia-de-interfaz.md`): B10 (la 3D es para entender:
translúcido lo que contiene, opaco lo que se mueve, traslación, cubo de orientación, norte, ejes,
rótulos legibles: RF-6, RF-14), B3 (eje y juntas en el panel: RF-5), B4 (colores iguales en todas
las vistas: RF-9), B2 (cambiar juntas en la estereográfica recalcula), B7 (toda herramienta en un
menú; sin dependencia del foco).

- [ ] La acción está en un menú y en el buscador de órdenes.
- [ ] Lo deshabilitado dice por qué.
- [ ] Los colores de cuñas, juntas y estados coinciden con el resto de vistas y se distinguen sin
      color.
- [ ] Cada número lleva su unidad o criterio.
- [ ] Cambiar un dato recalcula y redibuja.
- [ ] Escape cierra solo la herramienta activa; todo se deshace.
- [ ] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro.

## Casos límite

- Sin sección: las vistas 3D muestran el texto «Dibuja la sección» y la estereográfica sigue viva.
- Cuñas muy alargadas (longitud z cien veces la sección): el encuadre automático las abarca.
- Modo pozo: la planta es la sección y los rótulos lo dicen.
- Una sola cuña visible en «Cuña a cuña».
- Imagen de anotación que falta al abrir el proyecto en otro equipo: se marca y se puede volver a
  enlazar.

## Fuera de alcance

- Los widgets de estereográfica y 3D en sí (OGR-CoreBlock 014 y 015).
- Diseñadores (spec 009), gráfico del eje (spec 013), vista de probabilidad e histogramas (spec 012).
- Vídeo de la animación.

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Demostración manual de cada vista con el Tutorial 01 en los dos idiomas y los dos temas.

## Recibido de la spec 004 (reevaluación del 2026-12-08)

- El color de cada junta es el de su número en la paleta de Okabe e Ito de OGR-CoreBlock
  (`gui.joint_values.joint_colour`), fijo, no editable (decisión de la propietaria del 2026-12-08): lo usan
  la estereográfica (RF-4), las caras de las cuñas (RF-9) y la barra de estado.
- La estereográfica de «Datos de entrada» ya dibuja las juntas (las de la terna en su color, las demás en
  gris discontinuo con una casilla para ocultarlas, sin guardar) y el eje con su trazo radial
  (`gui.joints_tab.JointsTab.stereonet_data`): la vista de esta spec puede partir de ella. La opción
  persistente «mostrar las juntas sin usar» y la edición arrastrando o desde el panel (RF-4, RF-5, B3) son
  de esta spec.

## Dudas abiertas

- [NECESITA ACLARACIÓN: ¿las anotaciones se guardan dentro del `.ogrib` (imágenes incluidas en base64)
  o enlazadas?]
- [NECESITA ACLARACIÓN: ¿«Front, Perspective» aporta algo frente a la vista 3D con un panel
  maximizado, o se suprime?]
- [NECESITA ACLARACIÓN: equipo de referencia para el requisito de imágenes por segundo.]
