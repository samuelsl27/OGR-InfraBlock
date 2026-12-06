# Spec 003 — Eje de la excavación y modo de análisis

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

Fase 2 del roadmap de Block (`../../00_ROADMAP.md` desde la carpeta del
repositorio; no se versiona).

| Dependencia | Dónde | Tipo | Hecha cuando |
|---|---|---|---|
| C-002 Orientaciones y planos | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.1.0` o posterior |
| I-002 Sección de la excavación | este repositorio | **dura** | `002-seccion-de-la-excavacion` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| C-006 Equilibrio de bloque rígido | OGR-CoreBlock | blanda | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.1.0` o posterior |
| C-009 Normas de diseño y coeficientes parciales | OGR-CoreBlock | blanda | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.3.0` o posterior |
| C-013 Escalado de bloques | OGR-CoreBlock | blanda | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.2.0` o posterior |

La necesitan (dependencia dura): I-005.

Última reevaluación: ninguna todavía (se hace con `/sdd-clarify` antes del plan,
y otra vez si cambia alguna dependencia).

## Contexto y objetivo

La orientación del eje es el dato que más cambia las cuñas: con las mismas juntas, girar el túnel
hace aparecer, desaparecer o cambiar de modo a cada cuña (Hoek y Brown 1980; Hoek, Kaiser y Bawden
1995). El programa de referencia la tiene siempre en el panel lateral, con flechas, y recalcula al
momento; además tiene un modo pozo vertical (plunge 90°), longitud finita del túnel, cálculo de
cuñas de frente sí o no, tamaño mínimo de cuña, FS de diseño, pesos específicos y sismo
pseudoestático con varias formas de dar su dirección (análisis de interfaz del programa de
referencia, `../Referencias/`, capturas 030, 032, 040, 041; su ayuda, «Tunnel Properties» y «End
Wedge Computation»). Esta spec fija esos datos generales de la excavación y el convenio de ejes que
usan todas las demás. El equilibrio que los usa es el de OGR-CoreBlock (spec 006).

## Usuarios / actores

- Geotécnico que estudia un túnel, una rampa inclinada, una caverna o un pozo.
- Proyectista que prueba orientaciones antes de fijar el trazado.

## Historias de usuario

- H1: Como geotécnico quiero cambiar trend y plunge del eje con flechas y ver las cuñas al instante.
- H2: Como geotécnico quiero analizar un pozo vertical con sus cuñas de techo y de fondo y los nombres
  por puntos cardinales.
- H3: Como geotécnico quiero limitar la longitud del túnel para que las cuñas no sean más largas que
  la excavación real.
- H4: Como geotécnico quiero añadir una fuerza sísmica en la dirección de deslizamiento de cada cuña
  o en una dirección fija.
- H5: Como geotécnico quiero ignorar las cuñas demasiado pequeñas o demasiado agudas.

## Requisitos funcionales (EARS)

**Eje y convenio de ejes**

- **RF-1** (ubicuo): EL SISTEMA definirá el eje por su trend (0–360°) y su plunge (0–90°), mirando a
  lo largo del eje desde la sección, con 0/0 por defecto.
- **RF-2** (ubicuo): EL SISTEMA tomará, con plunge 0, el eje Y de la sección como la vertical hacia
  arriba y, con plunge mayor que 0, como la dirección del trend del eje proyectada en el plano de la
  sección; el eje X será siempre perpendicular al eje del túnel y Z irá a lo largo del eje, positivo
  hacia el observador que mira la sección.
- **RF-3** (ubicuo): EL SISTEMA situará el origen z = 0 en el plano paralelo a la sección que
  contiene los vértices de las cuñas de perímetro.
- **RF-4** (evento): CUANDO el usuario cambie trend o plunge en el panel lateral o en «Input Data»/
  «Datos de entrada», EL SISTEMA recalculará las cuñas y redibujará las vistas (spec 001, RF-25).
- **RF-5** (ubicuo): EL SISTEMA tendrá en el panel flechas de paso de 1° (y de 10° con Mayús) y
  aceptará trend fuera de 0–360 normalizándolo.
- **RF-6** (no deseado): SI el plunge introducido está fuera de 0–90°, ENTONCES EL SISTEMA lo
  rechazará en línea con el motivo.

**Modo túnel o pozo**

- **RF-7** (ubicuo): EL SISTEMA tendrá dos modos, «Tunnel»/«Túnel» (por defecto) y «Vertical
  Shaft»/«Pozo vertical», en la configuración del proyecto.
- **RF-8** (estado): MIENTRAS el modo sea pozo, EL SISTEMA fijará el plunge en 90°, dejará editable
  solo el trend (que orienta el eje Y de la sección) y lo dirá junto al campo deshabilitado.
- **RF-9** (ubicuo): EL SISTEMA nombrará las cuñas de perímetro por sectores de 60° medidos en
  sentido horario desde el eje Y de la sección, según la posición de su centroide: «Roof»/«Techo»
  330–30°, «Upper Right»/«Hastial superior derecho» 30–90°, «Lower Right»/«Hastial inferior derecho»
  90–150°, «Floor»/«Solera» 150–210°, «Lower Left»/«Hastial inferior izquierdo» 210–270° y «Upper
  Left»/«Hastial superior izquierdo» 270–330°, con plunge menor que 70°.
- **RF-10** (ubicuo): EL SISTEMA nombrará las cuñas de perímetro, con plunge de 70° o más, por los
  ocho rumbos (N, NE, E, SE, S, SO, O, NO) de la dirección horizontal de su centroide.
- **RF-11** (ubicuo): EL SISTEMA llamará a las cuñas de frente «Near End»/«Frente cercano» [9] y
  «Far End»/«Frente lejano» [10] con plunge menor que 70°, y «Roof»/«Techo» [9] y «Floor»/«Fondo»
  [10] con plunge de 70° o más.

**Longitud y cuñas de frente**

- **RF-12** (ubicuo): EL SISTEMA tratará el túnel como infinitamente largo salvo que el usuario marque
  «Tunnel Length»/«Longitud del túnel» y dé una longitud (50 m al marcarla).
- **RF-13** (estado): MIENTRAS la longitud sea finita, EL SISTEMA reducirá las cuñas de perímetro cuya
  longitud z supere la del túnel hasta caber en ella (escalado de OGR-CoreBlock, spec 013) y situará
  los dos frentes a esa distancia.
- **RF-14** (ubicuo): EL SISTEMA calculará las cuñas de frente salvo que el usuario desmarque
  «Compute End Wedges»/«Calcular cuñas de frente» (marcado por defecto en túnel).
- **RF-15** (estado): MIENTRAS el cálculo de cuñas de frente esté desmarcado, EL SISTEMA dejará
  deshabilitadas las vistas y órdenes de frente con su motivo.

**FS de diseño, pesos y tamaño mínimo**

- **RF-16** (ubicuo): EL SISTEMA tendrá un FS de diseño (1 por defecto) que no cambia el FS calculado
  y se usa para la presión necesaria (spec 005), el filtro «FS < diseño» de las vistas, la
  probabilidad de rotura (spec 012) y el barrido de orientaciones (spec 013).
- **RF-17** (ubicuo): EL SISTEMA tendrá el peso específico de la roca (27 kN/m³ por defecto) y el del
  agua (9.81 kN/m³), este último usado solo por el agua por cota o por superficie (spec 007).
- **RF-18** (opcional): DONDE el usuario marque «Minimum Wedge Size»/«Tamaño mínimo de cuña», EL
  SISTEMA marcará como no válidas las cuñas de peso menor que el dado (1 kN por defecto) o de ángulo
  de vértice menor que el dado (0° por defecto), y dirá en la lista por qué no lo son.

**Sismo**

- **RF-19** (opcional): DONDE el usuario marque «Seismic Force»/«Fuerza sísmica», EL SISTEMA aplicará
  a cada cuña una fuerza pseudoestática igual al coeficiente sísmico por su peso, con el equilibrio
  de OGR-CoreBlock (spec 006).
- **RF-20** (ubicuo): EL SISTEMA dará cuatro formas de dirección sísmica: «Sliding direction»/«Según
  el deslizamiento de cada cuña» (por defecto), tres coeficientes con signo en los ejes locales X, Y,
  Z, tres coeficientes con signo Norte, Este y Abajo, o un coeficiente con su trend y plunge.
- **RF-21** (ubicuo): EL SISTEMA escribirá junto al resultado de una cuña con sismo la dirección y el
  coeficiente aplicados.

**Intersección de túneles**

- **RF-22** (opcional): DONDE el usuario quiera estudiar una intersección de galerías, EL SISTEMA lo
  permitirá dibujando la planta como sección en modo pozo con la longitud igual a la altura de la
  galería, y dará la plantilla de proyecto «Intersection»/«Intersección» que lo deja preparado.

## Requisitos no funcionales

- Validación numérica: con el Tutorial 01 del programa de referencia (eje 45/0) se obtienen los
  nombres de su tabla (Floor [1], Lower Right [3], Lower Left [6], Roof [8], Near End [9], Far End
  [10]; `04_resultados_y_salidas.md`).
- Validación del convenio: con la sección y las juntas del Tutorial 01, cambiar el trend en 180°
  (plunge 0) intercambia izquierda y derecha y los frentes cercano y lejano sin cambiar los FS; con
  una sección simétrica respecto a su eje Y, el conjunto de FS es el mismo.
- Validación del sismo (analítica, sobre el equilibrio de OGR-CoreBlock): con coeficiente k vertical
  hacia abajo, una cuña que desliza sin cohesión conserva su FS (el sismo equivale a un peso
  (1 + k)·W) y una con cohesión pasa a FS = (R_φ·(1 + k) + c·A) / (D·(1 + k)), con R_φ la parte
  friccional de la resistencia y D la fuerza motora sin sismo; tolerancia 1e-9 relativa.
- Rendimiento: un paso de la flecha recalcula y redibuja en menos de 400 ms sin tensiones in situ.
- API: leer y fijar el eje, el modo, la longitud, el sismo, el FS de diseño y el tamaño mínimo son
  operaciones de la API (spec 015). Idiomas EN/ES.

## UX

Guía de interfaz (`spec/constitution/guia-de-interfaz.md`): B3 (el eje siempre a mano en el panel:
RF-4, RF-5), B2 (recalcula al momento), B6 (trend o plunge deshabilitados en modo pozo dicen por qué:
RF-8, RF-15), B5 (sismo escrito junto al resultado: RF-21), B12 (unidades de pesos).

- [ ] La acción está en un menú y en el buscador de órdenes.
- [ ] Lo deshabilitado dice por qué.
- [ ] Cada número lleva su unidad o criterio.
- [ ] Cambiar el eje recalcula y redibuja.
- [ ] Las entradas numéricas seleccionan al entrar y validan en línea.
- [ ] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro.

## Casos límite

- Eje paralelo a la intersección de dos juntas: se forman cuñas prismáticas de longitud infinita
  (spec 005); con longitud finita, su longitud es la del túnel.
- Plunge 90° en modo túnel: se acepta y se nombra como pozo (RF-10, RF-11).
- Plunge exactamente 70°: cuenta como «casi vertical».
- Centroide exactamente en el límite de dos sectores: se asigna al sector que empieza en ese ángulo.
- Longitud finita menor que la altura de vértice de alguna cuña de frente: ver Dudas.
- Coeficiente sísmico 0 con la casilla marcada: equivale a sin sismo.

## Fuera de alcance

- Túneles curvos o en espiral (se estudian con el barrido de orientaciones, spec 013).
- Sismo dinámico o por acelerograma.
- La configuración probabilística del proyecto (spec 012) y la norma de diseño (OGR-CoreBlock 009).

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Nombres y numeración del Tutorial 01 reproducidos; pruebas de simetría en verde.
- Demostración manual en túnel, rampa (plunge 15°) y pozo, en los dos idiomas.

## Dudas abiertas

- [DECIDIDO 2026-12-06, propietaria: pesos específicos por defecto 27 kN/m³ (roca) y 9,81 kN/m³ (agua), en unidades del Sistema Internacional como el resto del programa.]
- [NECESITA ACLARACIÓN: en modo pozo, ¿se desmarca por defecto el cálculo de cuñas de frente, como en
  el tutorial de pozo del programa de referencia (Tutorial 17), o se calculan techo y fondo?]
- [NECESITA ACLARACIÓN: con longitud finita, ¿cómo se recorta una cuña de frente más profunda que la
  longitud del túnel?]
- [NECESITA ACLARACIÓN: nombres en español de los sectores («hastial superior derecho» o «derecha
  superior»), y si los nombres de pozo usan N/NE/… o Norte/Noreste/….]
- [NECESITA ACLARACIÓN: ¿entra la plantilla de intersección (RF-22) en la 0.x?]
