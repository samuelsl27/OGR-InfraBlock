# Spec 003 — Eje de la excavación y modo de análisis

> Estado: aprobada (2026-12-08) tras la reevaluación. La propietaria pidió reevaluarla contra el
> código, la bibliografía y la documentación, y seguir con plan, tareas e implementación hasta
> completarla. Contestó las cuatro dudas que eran suyas (reparto con la 005, norma de diseño, cuñas
> de frente en pozo, nombres en español); el resto de las respuestas están en «Decisiones de la
> reevaluación», con su evidencia, para su revisión.
>
> **Hecha (2026-12-08).** Validada con 318 tests en verde (`tasks.md`, «Validación»); la propietaria
> dio por buenas las capturas de la validación y la cerró.
>
> **Cambio del 2026-12-21** (tras cerrarla, a petición de la propietaria): R01-04 de la Revisión 01. El volumen de una
> cuña despreciable es un dato del modelo, 1e-4 m³ por defecto, que actúa siempre (la spec 005 deja no válida la cuña de
> menos volumen, su decisión 19): en «Datos de entrada → General», la API, la automatización, el informe y el fichero
> (formato 15). RF-29, decisión 20, tareas T15 a T17.
>
> **Cambio del 2026-12-22** (tras cerrarla, a petición de la propietaria): R01-11 de la Revisión 01. «Datos de entrada»
> deja de ser modal y gana «Apply», sigue al modelo mientras está abierto y enseña el FS de diseño, el mismo dato que
> «Ajustes del proyecto» (`input_data_set` lo toma). RF-25 precisado, decisión 21, tareas T18 a T20.
>
> **Cambio (4) del 2026-12-23** (tras cerrarla, a petición de la propietaria): Revisión 01, R01-24. «Diseño» dice a qué se
> aplica cada coeficiente parcial en este programa, y cuáles no se aplican a nada (RF-23; decisión 25; tareas T26 y T27).

## Dependencias

> **Se comprueban antes de empezar cualquier fase de esta spec** (clarificación,
> plan, tareas, implementación), como dice la regla 10 de `AGENTS.md`. Si una
> dependencia **dura** no está hecha, no se empieza: se avisa a la propietaria
> con la lista de lo que falta. Una **blanda** no bloquea: la spec se hace sin
> ella y la conecta cuando llega (el plan dice cómo). Antes del plan, además, la
> spec se **reevalúa** contra el estado actual del código y de las specs de las
> que depende (`/sdd-clarify`): el software avanza y lo escrito hoy puede haber
> quedado atrás.

Fase 2 del roadmap de Block (`../../00_ROADMAP.md` desde la carpeta del
repositorio; no se versiona).

| Dependencia | Dónde | Tipo | Hecha cuando |
|---|---|---|---|
| C-002 Orientaciones y planos | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.1.0` o posterior |
| I-002 Sección de la excavación | este repositorio | **dura** | `002-seccion-de-la-excavacion` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| C-009 Normas de diseño y coeficientes parciales | OGR-CoreBlock | **dura** desde el 2026-12-08 (decisión de la propietaria: la norma entra en esta spec) | hecha en OGR-CoreBlock (roadmap «Hecho») **y** su código está en la etiqueta fijada (ver abajo) |
| C-016c Editores comunes: distribuciones y normas | OGR-CoreBlock | **dura** desde el 2026-12-08 (la página de la norma usa su editor) | igual que C-009 |
| C-006 Equilibrio de bloque rígido | OGR-CoreBlock | blanda | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.1.0` o posterior |
| C-013 Escalado de bloques | OGR-CoreBlock | blanda | hecha en OGR-CoreBlock (roadmap «Hecho») **y** su código está en la etiqueta fijada |
| C-007 Presiones de agua sobre una junta | OGR-CoreBlock | blanda | igual que C-013 |

Comprobada el 2026-12-08: C-002 «Hecho» (2026-12-06) y la etiqueta fijada es `v0.1.1`; I-002 está en
`spec/completed/` y el roadmap la marca «Hecho» (2026-12-08). C-006, C-007, C-009, C-013 y C-016c están
«Hecho» en el roadmap de OGR-CoreBlock y su código viene en la `v0.1.1` (su `CHANGELOG.md`: la `v0.1.1`
publica las specs 001 a 016), aunque la columna «Versión» de ese roadmap las pone en la 0.2.0 o la 0.3.0.
**Decisión de la propietaria del 2026-12-08** (regla 10, punto 2): se usan ya con la `v0.1.1`. Se avisa
a OGR-CoreBlock de que su columna «Versión» no dice lo que publicó la `v0.1.1`.

La necesitan (dependencia dura): I-005.

Última reevaluación: 2026-12-08 (`/sdd-clarify`), contra las specs 001 y 002 terminadas y su código,
OGR-CoreBlock `v0.1.1` (`orientation.local_axes`, `mechanics.block_equilibrium`, `design`,
`geometry.scale_block`, `water.water_table_pressure`, `ui.editors.DesignStandardEditor`), las specs
004, 005, 007, 009, 010, 011 y 012 en borrador, el análisis de interfaz del programa de referencia y su
ayuda («Tunnel Properties», «End Wedge Computation», «Wedge Naming», «Wedge Numbering») y su manual
de teoría (§2.1.5 y §7), en `../Referencias/`.

## Contexto y objetivo

La orientación del eje es el dato que más cambia las cuñas: con las mismas juntas, girar el túnel
hace aparecer, desaparecer o cambiar de modo a cada cuña (Hoek y Brown 1980; Hoek, Kaiser y Bawden
1995). El programa de referencia la tiene siempre en el panel lateral, con flechas, y recalcula al
momento; además tiene un modo pozo vertical (plunge 90°), longitud finita del túnel, cálculo de
cuñas de frente sí o no, tamaño mínimo de cuña, FS de diseño, norma de diseño, pesos específicos y
sismo pseudoestático con varias formas de dar su dirección (análisis de interfaz del programa de
referencia, `../Referencias/`, capturas 030, 032, 040, 041; su ayuda, «Tunnel Properties» y «End
Wedge Computation»).

Esta spec fija esos **datos generales de la excavación**, el **convenio de ejes** que usan todas las
demás y las **funciones del núcleo que los traducen** a lo que necesita el cálculo de OGR-CoreBlock:
los ejes locales, el nombre de una cuña por su posición, la fuerza sísmica, los valores de cálculo de
la norma, el límite de longitud y el filtro de tamaño mínimo. Las cuñas no existen hasta la spec 005,
que depende de esta: la 005 **aplica** estas funciones a sus cuñas (decisión de la propietaria del
2026-12-08). Aquí cada función se prueba sobre bloques sintéticos con el equilibrio, el escalado y el
agua de OGR-CoreBlock, para que ningún ajuste quede sin mover un número (regla 7).

## Usuarios / actores

- Geotécnico que estudia un túnel, una rampa inclinada, una caverna o un pozo.
- Proyectista que prueba orientaciones antes de fijar el trazado.
- La spec 005 (y después la 007, 009, 010, 012 y 013), que lee estos datos y llama a estas funciones.

## Historias de usuario

- H1: Como geotécnico quiero cambiar trend y plunge del eje con flechas y ver las cuñas al instante.
- H2: Como geotécnico quiero analizar un pozo vertical con sus cuñas de techo y de fondo y los nombres
  por puntos cardinales.
- H3: Como geotécnico quiero limitar la longitud del túnel para que las cuñas no sean más largas que
  la excavación real.
- H4: Como geotécnico quiero añadir una fuerza sísmica en la dirección de deslizamiento de cada cuña
  o en una dirección fija.
- H5: Como geotécnico quiero ignorar las cuñas demasiado pequeñas o demasiado agudas.
- H6: Como proyectista quiero calcular con los coeficientes parciales del Eurocódigo 7 o con una
  norma mía.

## Requisitos funcionales (EARS)

**Eje y convenio de ejes**

- **RF-1** (ubicuo): EL SISTEMA definirá el eje por su trend (0–360°) y su plunge (0–90°), mirando a
  lo largo del eje desde la sección, con 0/0 por defecto.
- **RF-2** (ubicuo): EL SISTEMA usará los ejes locales del eje de OGR-CoreBlock (spec 002, RF-18:
  `local_axes`): X = (cos t, −sin t, 0), horizontal a la derecha de quien mira hacia el trend;
  Y = (sin p·sin t, sin p·cos t, cos p), la vertical hacia arriba con plunge 0 y la dirección del trend
  proyectada en el plano de la sección con plunge mayor que 0; Z = (−cos p·sin t, −cos p·cos t, sin p),
  a lo largo del eje, hacia el observador que mira la sección (ejes globales x Este, y Norte, z arriba;
  triedro directo, decisión de la propietaria del 2026-12-06).
- **RF-3** (ubicuo): EL SISTEMA tomará las coordenadas (x, y) de la sección como las locales X, Y del
  plano z = 0, con el origen de la sección en el origen global: un punto local (x, y, z) está en
  x·X + y·Y + z·Z. Con plunge 0 la cota de un punto de la sección es su y. Las cuñas de perímetro
  ponen su vértice en z = 0 (spec 005, RF-4).
- **RF-4** (evento): CUANDO el usuario cambie trend o plunge en el panel del eje o en «Input
  Data»/«Datos de entrada», EL SISTEMA lo hará en un paso del historial, recalculará lo desfasado
  (spec 001, RF-19) y redibujará.
- **RF-5** (ubicuo): EL SISTEMA tendrá en el panel del eje flechas de paso de 1° (y de 10° con Mayús)
  y aceptará trend fuera de 0–360 normalizándolo.
- **RF-6** (no deseado): SI el plunge introducido está fuera de 0–90°, ENTONCES EL SISTEMA lo
  rechazará en línea con el motivo (panel, diálogo y API).

**Modo túnel o pozo**

- **RF-7** (ubicuo): EL SISTEMA tendrá dos modos, «Tunnel»/«Túnel» (por defecto) y «Vertical
  Shaft»/«Pozo vertical», en la página «Excavation»/«Excavación» de los ajustes del proyecto.
- **RF-8** (estado): MIENTRAS el modo sea pozo, EL SISTEMA calculará con plunge 90°, dejará editable
  solo el trend (que orienta el eje Y de la sección) y lo dirá junto al campo deshabilitado; el plunge
  del túnel se conserva y vuelve al volver al modo túnel.
- **RF-9** (ubicuo): EL SISTEMA nombrará una cuña de perímetro, con plunge menor que 70°, por el
  sector de 60° en que cae la dirección, desde el centroide de la sección hasta el de la cuña en el
  plano de la sección, medida en sentido horario desde el eje Y: «Roof»/«Techo» 330–30°, «Upper
  Right»/«Hastial superior derecho» 30–90°, «Lower Right»/«Hastial inferior derecho» 90–150°,
  «Floor»/«Solera» 150–210°, «Lower Left»/«Hastial inferior izquierdo» 210–270° y «Upper
  Left»/«Hastial superior izquierdo» 270–330°.
- **RF-10** (ubicuo): EL SISTEMA nombrará una cuña de perímetro, con plunge de 70° o más, por el
  rumbo de la dirección horizontal (global) desde el centroide de la sección hasta el de la cuña, en
  ocho sectores de 45° centrados en «North»/«Norte», «North East»/«Noreste», «East»/«Este», «South
  East»/«Sureste», «South»/«Sur», «South West»/«Suroeste», «West»/«Oeste» y «North
  West»/«Noroeste».
- **RF-11** (ubicuo): EL SISTEMA llamará a las cuñas de frente, con plunge menor que 70°, «Near
  End»/«Frente cercano» [9] la del frente del lado +Z (hacia el observador) y «Far End»/«Frente
  lejano» [10] la del lado −Z, y con plunge de 70° o más «Roof»/«Techo» [9] y «Bottom»/«Fondo» [10].

Ponerles el nombre a las cuñas calculadas es de la spec 005 (su RF-7).

**Longitud y cuñas de frente**

- **RF-12** (ubicuo): EL SISTEMA tratará el túnel como infinitamente largo salvo que el usuario marque
  «Tunnel Length»/«Longitud del túnel» y dé una longitud mayor que 0 (50 m al marcarla).
- **RF-13** (estado): MIENTRAS la longitud sea finita, EL SISTEMA dará como límite de la cuña su
  extensión a lo largo del eje (límite de extensión del escalado de OGR-CoreBlock, spec 013, en la
  dirección Z) igual a la longitud. Escalar cada cuña y situar los frentes es de la spec 005 (su RF-6).
- **RF-14** (ubicuo): EL SISTEMA calculará las cuñas de frente salvo que el usuario desmarque
  «Compute End Wedges»/«Calcular cuñas de frente» (página «Excavación»), marcada por defecto también
  en modo pozo (decisión de la propietaria del 2026-12-08).
- **RF-15** (pasa a las specs 009 y 011): deshabilitar con su motivo las vistas y órdenes de frente
  mientras no se calculan es de quien las trae (009, RF-3; 011, RF-11).

**FS de diseño, pesos y tamaño mínimo**

- **RF-16** (ubicuo): EL SISTEMA tendrá un FS de diseño mayor que 0 (1 por defecto), en la página
  «Design»/«Diseño» de los ajustes, que no cambia el FS calculado y se da al equilibrio de
  OGR-CoreBlock para la presión necesaria (spec 005); lo usan también el filtro «FS < diseño» de las
  vistas (011), la probabilidad de rotura (012) y el barrido de orientaciones (013).
- **RF-17** (ubicuo): EL SISTEMA tendrá el peso específico de la roca (27 kN/m³ por defecto) y el del
  agua (9,81 kN/m³), mayores que 0; el de la roca da el peso de cada cuña (W = γ·V) y el del agua solo
  actúa en el agua por cota o por superficie (spec 007).
- **RF-18** (opcional): DONDE el usuario marque «Minimum Wedge Size»/«Tamaño mínimo de cuña», EL
  SISTEMA dará como no válida una cuña de peso menor que el dado (1 kN por defecto) o de ángulo de
  vértice menor que el dado (0° por defecto, de 0 a 90°), con el motivo y el límite que no pasa, y dirá
  junto al ángulo que quita también cuñas grandes o inestables (decisión 23);
  listarla en gris es de la spec 005 (su RF-17).

**Sismo**

- **RF-19** (opcional): DONDE el usuario marque «Seismic Force»/«Fuerza sísmica», EL SISTEMA aplicará
  a cada cuña una fuerza pseudoestática igual al coeficiente sísmico por su peso, con el equilibrio de
  OGR-CoreBlock (spec 006); un coeficiente 0 equivale a no tener sismo.
- **RF-20** (ubicuo): EL SISTEMA dará cuatro formas de dirección sísmica: «Sliding
  direction»/«Dirección de deslizamiento» (por defecto: la de movimiento de cada cuña, con un
  coeficiente k ≥ 0), tres coeficientes con signo en los ejes locales X, Y, Z, tres coeficientes con
  signo Norte, Este y Abajo, o un coeficiente k ≥ 0 con su trend y su plunge (−90 a 90°); con tres
  coeficientes, la fuerza es su suma vectorial (manual de teoría del programa de referencia, §2.1.5).
- **RF-21** (pasa a la spec 005): escribir junto al resultado de una cuña con sismo la dirección y el
  coeficiente aplicados. Esta spec da, de cada cuña, el coeficiente y la dirección que se le aplican.

**Norma de diseño**

- **RF-22** (pasa a una spec posterior): la plantilla de proyecto «Intersección» (decisión 12).
- **RF-23** (ubicuo): EL SISTEMA tendrá en la página «Diseño» la norma de diseño («No standard»/«Sin
  norma» por defecto) con el editor común de OGR-CoreBlock (spec 016c): las predefinidas (sin norma y
  las cuatro del Eurocódigo 7 de la spec 009 de OGR-CoreBlock) y las del usuario (añadir desde otra,
  borrar, importar y exportar), guardadas en el proyecto por su nombre y sus quince coeficientes.
- **RF-24** (estado): MIENTRAS la norma no sea «Sin norma», EL SISTEMA dará al cálculo los valores de
  cálculo de OGR-CoreBlock (spec 009): el peso por γG/γγ, la resistencia de cada junta por
  `design_joint`, el coeficiente sísmico por su factor y la fuerza del agua por el suyo, y dirá junto
  al FS de diseño que el FS pasa a ser un factor de sobrediseño, que debe ser mayor que 1.

**Datos de entrada, API y fichero**

- **RF-25** (evento): CUANDO el usuario elija «Analysis → Input Data...»/«Análisis → Datos de
  entrada...» (Ctrl+D), EL SISTEMA abrirá un diálogo con la pestaña «General» (eje, longitud, pesos
  específicos, sismo y tamaño mínimo; las de juntas las trae la spec 004) que al aceptarse hace un
  paso del historial «Input data»/«Datos de entrada», con Aceptar en gris y el motivo mientras un
  valor no vale. *(Precisado el 2026-12-22, decisión 21: el diálogo no es modal, «Apply» hace el paso y recalcula con
  él abierto, sigue al modelo mientras está abierto y enseña también el FS de diseño.)*
- **RF-26** (ubicuo): EL SISTEMA dará en la API leer y fijar el eje, la longitud, los pesos, el sismo y
  el tamaño mínimo (`excavation_get`, `excavation_set`), y el modo, las cuñas de frente, el FS de
  diseño y la norma con los ajustes (`settings_get`, `settings_set`); cada cambio es un paso, recalcula
  y un valor que no vale se rechaza por su ruta sin cambiar el proyecto.
- **RF-27** (ubicuo): EL SISTEMA guardará estos datos en el fichero (versión 3 del formato, partes
  `analysis` y `excavation`) y abrirá los de la versión 2 con los valores por defecto (spec 001,
  RF-8). Un valor que no actúa (la longitud desmarcada, el sismo o el tamaño mínimo apagados, las
  normas del usuario no elegidas, el nombre de la norma) se guarda pero no deja desfasados los
  resultados.
- **RF-28** (evento): CUANDO el usuario elija «Hacer de estos los valores por defecto» en los ajustes,
  EL SISTEMA guardará también el modo, las cuñas de frente, el FS de diseño y la norma, nunca el eje ni
  los datos de entrada (spec 001, decisión 8).
- **RF-29** (ubicuo; cambio del 2026-12-21): EL SISTEMA tendrá el volumen de una cuña despreciable (1e-4 m³ por
  defecto, 0 o más), que actúa marcado o no el tamaño mínimo, en la pestaña «General» de «Datos de entrada», en
  `excavation_get`/`excavation_set` (`negligible_volume`), como variable de la automatización, en el informe y en el
  fichero (versión 15); la spec 005 deja no válida la cuña de menos volumen (decisión 20).

## Requisitos no funcionales

**Validación numérica** (regla 1; cada caso con su referencia externa):

- Convenio de ejes: con trend 0 y plunge 0, X Este, Y arriba, Z Sur (manual de teoría del programa
  de referencia, §7); con plunge 90 y trend t, Y horizontal hacia t (su ayuda, «Tunnel Axis
  Orientation»); un punto de la sección de una rampa va al global por la fórmula de RF-3. Tolerancia
  1e-12.
- Nombres: los límites de los sectores de la tabla de la ayuda («Wedge Naming»), a ±1e-9°.
- Sismo (analítica, sobre el equilibrio de OGR-CoreBlock): con coeficiente k vertical hacia abajo,
  dado de las cuatro formas, una cuña que desliza sin cohesión conserva su FS (el sismo equivale a un
  peso (1 + k)·W) y una con cohesión pasa a FS = (R_φ·(1 + k) + c·A) / (D·(1 + k)), con R_φ la parte
  friccional de la resistencia y D la fuerza motora sin sismo; tolerancia 1e-9 relativa.
- Norma: deslizamiento plano con Mohr-Coulomb, FS = (W_d·cos α·tan φ/γφ′ + c·A/γc′) / (γRe·W_d·sin α)
  con W_d = W·γG/γγ (EN 1997-1:2004, anejo A, tablas A.3, A.4 y A.14; Frank et al. 2004), con
  «Sin norma», DA1-C2 y DA2; tolerancia 1e-9 relativa.
- Longitud: un bloque de caras por el centro, escalado por homotecia con el límite de extensión a
  lo largo del eje, queda con extensión igual a la longitud (OGR-CoreBlock 013, fórmula cerrada
  s = L / extensión); tolerancia 1e-9 relativa.
- Peso específico del agua: p = γw·(h − z) en un punto por debajo del nivel (OGR-CoreBlock 007,
  hidrostática); tolerancia 1e-12 relativa.
- Los nombres de la tabla del Tutorial 01 y la simetría del convenio (girar 180° el trend intercambia
  izquierda y derecha y los frentes) necesitan cuñas: pasan a la spec 005.

**Otros**

- Rendimiento: un paso de la flecha del panel pone el cambio en el proyecto, recalcula y redibuja en
  menos de 400 ms sin tensiones in situ (test de tiempos, como el de la spec 002).
- Idiomas EN/ES; tema claro y oscuro.

## UX

Guía de interfaz (`spec/constitution/guia-de-interfaz.md`): B3 (el eje siempre a mano en el panel:
RF-4, RF-5), B2 (recalcula al momento), B6 (plunge deshabilitado en modo pozo dice por qué: RF-8;
Aceptar en gris con el motivo: RF-25), B12 (unidades de pesos y longitudes del sistema del
proyecto), B8 (Escape deshace solo el campo abierto).

- [x] La acción está en un menú y en el buscador de órdenes.
- [x] Lo deshabilitado dice por qué.
- [x] Cada número lleva su unidad o criterio.
- [x] Cambiar el eje recalcula y redibuja.
- [x] Las entradas numéricas seleccionan al entrar y validan en línea.
- [x] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro.

## Casos límite

- Plunge 90° en modo túnel: se acepta y se nombra como pozo (RF-10, RF-11).
- Plunge exactamente 70°: cuenta como «casi vertical».
- Dirección exactamente en el límite de dos sectores: se asigna al sector que empieza en ese ángulo
  (30° es «Hastial superior derecho»; 22,5° es «Noreste»).
- Centroide de la cuña en el centroide de la sección (dirección nula): la dirección se toma como +Y,
  así que es «Techo» con plunge < 70° y el rumbo del trend con plunge ≥ 70°.
- Trend negativo o de más de 360°: se normaliza (−10 → 350, 725 → 5).
- Coeficiente sísmico 0 con la casilla marcada, o tres coeficientes nulos: equivale a sin sismo.
- Tamaño mínimo con peso 0 y ángulo 0: ninguna cuña deja de valer.
- Norma de usuario con todos los coeficientes 1: calcula como sin norma, pero el FS es de sobrediseño
  (OGR-CoreBlock 009, RF-14).
- Fichero de la versión 2: abre con los valores por defecto de esta spec y se guarda en la 3.
- Eje paralelo a la intersección de dos juntas (cuña prismática) y longitud finita menor que la
  altura de vértice de una cuña de frente: de la spec 005 (ver sus dudas).

## Fuera de alcance

- Aplicar todo esto a las cuñas: spec 005 (y 007, 009, 010, 012, 013 lo que les toca).
- La plantilla de intersección de galerías (RF-22): una spec posterior. Mientras, se puede estudiar a
  mano con el modo pozo y la longitud igual a la altura de la galería.
- Túneles curvos o en espiral (se estudian con el barrido de orientaciones, spec 013).
- Sismo dinámico o por acelerograma.
- La configuración probabilística del proyecto (spec 012).

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Los casos de «Validación numérica» en verde.
- Demostración manual en túnel, rampa (plunge 15°) y pozo, en los dos idiomas (capturas offscreen).

## Decisiones de la reevaluación

**De la propietaria (2026-12-08)**

1. **Reparto con la 005.** Esta spec trae los datos, el convenio, las funciones que los traducen y su
   interfaz; la 005 los aplica a sus cuñas. Lo que necesita cuñas para probarse (nombres del Tutorial
   01, simetría, sismo escrito junto al resultado, escalado a la longitud) pasa a la 005.
2. **Norma de diseño ahora**, con el código de C-009 y C-016c de la `v0.1.1` (RF-23, RF-24).
3. **Cuñas de frente en pozo**: la casilla queda como esté, marcada por defecto (RF-14).
4. **Nombres en español**: hastiales y los ocho rumbos con su nombre completo (RF-9, RF-10).

**Respuestas de la clarificación, con su evidencia**

5. **Desfasado: el convenio ya está en el núcleo.** `ogr_coreblock.orientation.local_axes` (C-002,
   RF-18) implementa RF-2 tal cual y dice que es el de este programa; la discrepancia de la ayuda
   («Z positivo mirando a lo largo del eje», en la página del sismo) la resolvió la propietaria el
   2026-12-06 a favor del manual de teoría (§7: trend Norte da x Este, y arriba, z Sur). RF-2 lo cita.
6. **Contradicción con la regla 7.** Un ajuste que no mueve ningún número hasta la 005 incumpliría la
   regla. Se cumple como en la spec 001 (análisis de prueba): cada dato tiene su función en el núcleo
   y un test que la lleva a OGR-CoreBlock sobre un bloque sintético y mueve el número (sismo, norma,
   FS de diseño y peso de la roca en el equilibrio; longitud en el escalado; peso del agua en la
   presión; tamaño mínimo en la validez; modo en los ejes y los nombres).
7. **Ambigüedad: «según la posición de su centroide».** El ángulo se mide desde el centroide del área
   de la sección (el «alrededor del túnel» de la ayuda) en el plano de la sección; en pozo, el rumbo es
   el de la proyección horizontal global de esa dirección, que nunca es nula porque X es horizontal e Y
   tiene componente horizontal sin p ≥ sin 70°.
8. **Ambigüedad: frente cercano.** «Cercano» supone al observador mirando la sección (ayuda, «Wedge
   Naming»): es el frente del lado +Z (RF-2). En pozo el observador mira hacia abajo: el cercano es el
   techo [9].
9. **Modo pozo y plunge guardado.** El plunge del túnel no se pierde al pasar a pozo (RF-8): el modo
   vive en los ajustes y el plunge en los datos de entrada, y el cálculo toma 90°. En la API, fijar el
   plunge en modo pozo se rechaza con el motivo. Descartado: escribir 90 en el plunge al pasar a pozo,
   que perdería el del túnel.
10. **Dos partes del modelo.** `analysis` (modo, cuñas de frente, FS de diseño y norma: son ajustes,
    van en «Ajustes del proyecto» como pedía la decisión 15 de la spec 001 y se guardan como valores por
    defecto del usuario) y `excavation` (eje, longitud, pesos, sismo y tamaño mínimo: datos del modelo,
    en «Datos de entrada», como en el programa de referencia). El FS de diseño va en los ajustes (decisión
    15 de la 001), no en «Datos de entrada» como en el programa de referencia.
11. **RF-15 sale.** Las vistas y órdenes de frente no existen hasta la 009 y la 011; la 009 ya lo
    tiene (su RF-3) y a la 011 se le añade en su RF-11.
12. **RF-22 sale.** «Plantilla de proyecto» no existe en el programa y la duda de si entra en la 0.x
    seguía abierta: pasa a una spec posterior (se anota en el roadmap como pendiente).
13. **Peso específico del agua** se queda (la 007, RF-16, lo toma de aquí): su test lo lleva a la
    presión hidrostática de OGR-CoreBlock 007.
14. **Sismo con tres componentes.** El núcleo toma un coeficiente k ≥ 0 y una dirección; tres
    coeficientes con signo dan k = |k⃗| y la dirección k⃗/|k⃗| (suma vectorial, manual de teoría,
    §2.1.5). «Norte, Este, Abajo» es el vector (Este, Norte, −Abajo) en los ejes globales.
15. **Límite de longitud.** OGR-CoreBlock 013 limita la «extensión» de un bloque a lo largo de una
    dirección: con la dirección Z y la longitud del túnel es la longitud z de la cuña. Esta spec da el
    límite; la 005 escala.
16. **Duda de la longitud y las cuñas de frente** (cuña de frente más profunda que el túnel): es de la
    geometría de las cuñas, pasa a la 005.
17. **Desfasado: «Input Data»** no existía: lo trae esta spec (RF-25), con Ctrl+D como el programa de
    referencia (libre en la tabla de acciones). El panel lateral es de la 011 (decisión 14 de la 001);
    hasta entonces el panel del eje es un panel acoplable a la derecha, que se muestra y se oculta
    desde «Ver», y la 011 lo meterá en su panel lateral.
18. **Unidades.** Pesos específicos en kN/m³ y longitudes en m por dentro; en pantalla, las del sistema
    del proyecto (B12) con `ValueBox` de OGR-CoreBlock. El coeficiente sísmico no tiene unidad.
19. **«Bottom» y no «Floor» para la cuña de frente [10] de un pozo.** El programa de referencia dice
    «Floor» para las dos, pero la clave inglesa es la de la traducción: «Floor» es «Solera» (sector) y
    no puede ser además «Fondo». Se cambia solo el inglés de la cuña de frente.

## Decisión del cambio del 2026-12-21 (R01-04 de la Revisión 01)

20. **El volumen de una cuña despreciable, dato del modelo (RF-29).** La spec 005 (decisión 19) deja no válida toda cuña
    de menos de 1e-4 m³, el umbral medido en los resultados del programa de referencia. Fijo, un modelo a escala de
    laboratorio (una sección de 0,1 m) no tendría ninguna cuña: el usuario tiene que poder bajarlo.
    - **El dato**: `Excavation.negligible_volume` (m³, `NEGLIGIBLE_VOLUME` = 1e-4), 0 o más (`field.at_least`; con 0
      solo queda el suelo de 1e-9 m³ de lo que se puede medir). Actúa siempre, así que está **fuera** del grupo «Minimum
      Wedge Size», que se desmarca: un grupo propio «Negligible Wedges» / «Cuñas despreciables» con «Smaller than» /
      «Menores que» y el volumen en la unidad del sistema (m³, ft³), con un consejo que dice qué es y cuándo bajarlo.
    - **El fichero, versión 15**: la parte `excavation` lleva `negligible_volume`. Un fichero de la 14 o anterior se
      convierte con 1e-4 m³ (el comportamiento nuevo; el de antes era el defecto) y la muestra de la versión actual pasa
      a ser `tests/data/format_v15.ogrib`. La huella de la excavación lleva siempre el volumen, así que **los resultados
      guardados antes salen desfasados** en todo proyecto: no se puede saber sin calcularlos cuáles cambian (como
      `wedge_measure`, decisión 17 de la 005). El probabilístico y el barrido leen la misma huella.
    - **La API**: `excavation_set(negligible_volume=…)` (un paso «Input data», recalcula, rechaza un negativo por su ruta)
      y `input_data_set`; su texto en el catálogo; la guía del MCP lo nombra. **La automatización** (spec 015): la
      variable `excavation.negligible_volume`, del grupo «Tunnel», siempre en uso. **El informe** (spec 014): una fila de
      «Datos generales», «Negligible Wedges: Smaller than 0.000100 m³».
    - **Descartados**: un ajuste del programa (depende de la escala del modelo, no de quien lo usa); dentro del grupo del
      tamaño mínimo (desmarcado por defecto, no actuaría); una clave opcional sin subir la versión (el formato no admite
      claves que faltan: decisión 27 de la 001).

## Decisión del cambio del 2026-12-22 (R01-11 de la Revisión 01)

21. **«Datos de entrada» sin modal, con «Apply», y el FS de diseño (RF-25).** Se abría con `open()`, modal para la
    ventana, con Aceptar y Cancelar; las vistas no se podían tocar, y el tutorial del pozo del programa de referencia
    cambia diez veces la distancia del nivel freático mirando el resultado. El FS de diseño estaba solo en «Ajustes del
    proyecto», y la referencia lo tiene en la pestaña «General» de este diálogo.
    - **No modal, con «Apply»**: `show()`; botones Aplicar, Aceptar y Cancelar. «Apply» pone los datos en un paso «Input
      data» (si algo cambia) y recalcula lo rápido con el diálogo abierto; Aceptar pone lo que falte y cierra. Las
      vistas se giran y se cambian con él abierto. Pedirlo otra vez lo trae delante en la pestaña pedida.
    - **Sigue al modelo**: si el modelo cambia por otro camino con el diálogo abierto (deshacer, el panel del eje, otro
      diálogo), el diálogo se rehace con el modelo en la misma pestaña y el mismo sitio, y la barra de estado dice que lo
      no aplicado se ha perdido; su propio «Apply» no lo rehace. Si no, «Apply» escribiría encima, sin decirlo, el cambio
      hecho fuera.
    - **El FS de diseño** en una fila de «General», tras el eje (sin grupo propio: el diálogo cabe en 1366 × 768): el mismo dato que «Ajustes del proyecto → Diseño»
      (`analysis.design_fs`, > 0), en el mismo paso «Input data»; con una norma de diseño, una nota a su lado dice que
      es un factor de sobrediseño. La norma se queda en «Ajustes del proyecto». `input_data_set(design_fs=…)` lo toma en el mismo
      paso; la guía del MCP lo dice y el contrato del MCP lo admite.
    - **Comprobado contra la referencia** (regla 1): el tutorial del pozo hecho como lo cuenta, la longitud a 10 m y la
      distancia del nivel freático de 0 a 90 m con «Apply» cada vez sin cerrar el diálogo; a 0 y 10 m, el FS de sus
      capturas (tres decimales); a 90 m, el de su fichero terminado (cuatro).
    - **Descartados**: modal con «Apply» (las vistas seguirían sin poder tocarse); no seguir al modelo (pérdida
      silenciosa); mover el FS de diseño fuera de «Ajustes del proyecto» (rompe sus valores por defecto, RF-28).

## Decisión del cambio del 2026-12-23 (R01-14 de la Revisión 01)

22. **El ángulo de vértice mínimo quita todas las cuñas de las tres juntas o ninguna, y se dice (RF-18).** El ángulo es de
    las tres juntas (spec 005, RF-12, decisión 24), así que el mínimo no separa las cuñas afiladas de las anchas.
    - **Medido** en las 218 cuñas de perímetro de los modelos del programa de referencia: con un mínimo de 20° quedan
      fuera 26; en 10 de ellas el ángulo interior de la cuña pasa de 20°, y 4 de esas 10 tienen FS < 1. Con 10° o menos,
      una, de 2e-4 m³.
    - **Se dice** en el dato emergente del campo de «Datos de entrada» y en la ayuda de `excavation_set`. El filtro sigue
      igual, y 0° por defecto no quita nada.

## Decisión del cambio (2) del 2026-12-23 (R01-37 de la Revisión 01)

23. **El ángulo mínimo compara el de cada cuña (RF-18).** Sustituye a la decisión 22: el ángulo ya no es de las tres juntas
    (spec 005, decisión 25), así que el mínimo puede quitar unas cuñas de la terna y dejar otras.
    - **Evidencia** (regla 1): dos ternas calculadas con el programa de referencia con mínimos de 20°, 30°, 44,9° y 45,1°.
      Quita justo las cuñas cuyo ángulo escrito es menor, también las de frente: las mismas que aquí. Con el ángulo al
      plano (19,43° y 44,71°) no quedaría ninguna.
    - **Se dice** en el dato emergente del campo y en la ayuda de `excavation_set`.

## Decisión del cambio (3) del 2026-12-23 (R01-23 de la Revisión 01)

24. **Los datos emergentes de «General» no se pierden al teclear (RF-18, RF-25, RF-29).** Los del FS de diseño, el ángulo de
    vértice mínimo y el volumen despreciable desaparecían con la primera tecla: la caja escribe en el suyo el motivo de un
    valor malo, vacío si es bueno. Ahora el texto queda siempre, detrás del motivo si lo hay, y también en la etiqueta: lo
    que ya hacían los ángulos de los bulones (spec 009, decisión 42), con el mismo código (`gui/value_tips.py`).

## Decisión del cambio (4) del 2026-12-23 (R01-24 de la Revisión 01)

25. **A qué se aplica cada coeficiente parcial (RF-23, RF-24).** El editor de normas de OGR-CoreBlock enseña los quince
    coeficientes de una norma, y lo que hace cada uno depende del programa. El editor admite ese texto (`factor_uses`, su
    spec 016, RF-34 a RF-36): dato emergente de cada fila y, bajo la tabla, el del coeficiente elegido. Los quince están en
    `gui/factor_uses.py` y dicen lo que hace el código.
    - **Tres no se aplican a nada, y lo dicen** (regla 7): el de las acciones permanentes favorables, porque todo el peso
      lleva el desfavorable (EN 1997-1:2004, 2.4.2(9)P, nota: las acciones de un mismo origen llevan un solo coeficiente), y
      los dos de las variables, que el programa no tiene. No se ocultan: son de la norma, que se comparte entre programas.
    - **Sin coeficiente**: las presiones de sostenimiento instaladas y las tensiones in situ (spec 008, decisión 22).
    - **El peso de la gunita** lleva el de las acciones desfavorables y no el del peso específico, que es del terreno.
    - Descartado: escribirlo solo en la ayuda. Quien cambia un coeficiente está en esta página.

## Dudas abiertas

- [DECIDIDO 2026-12-06, propietaria: pesos específicos por defecto 27 kN/m³ (roca) y 9,81 kN/m³ (agua), en unidades del Sistema Internacional como el resto del programa.]
- [DECIDIDO 2026-12-08, propietaria: en modo pozo «Calcular cuñas de frente» queda como esté (marcada por defecto): se calculan techo [9] y fondo [10].]
- [DECIDIDO 2026-12-08 (decisión 16): la cuña de frente más profunda que la longitud del túnel pasa a la spec 005.]
- [DECIDIDO 2026-12-08, propietaria: «Hastial superior derecho»…, y en pozo los rumbos con su nombre completo (Norte, Noreste…).]
- [DECIDIDO 2026-12-08 (decisión 12): la plantilla de intersección (RF-22) no entra en esta spec.]
- [DECIDIDO 2026-12-08, propietaria: la norma de diseño entra en esta spec con la `v0.1.1`.]
