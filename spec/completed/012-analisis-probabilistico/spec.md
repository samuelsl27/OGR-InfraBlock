# Spec 012 — Análisis probabilístico

> Estado: aprobada (2026-12-11) tras la reevaluación. La propietaria pidió reevaluarla contra el código, la
> bibliografía y la documentación, y seguir con plan, tareas e implementación hasta completarla; confirmó C-010 y
> C-016c con la `v0.1.3` el mismo día. Las cuatro dudas abiertas se cierran con la evidencia de la referencia en
> «Decisiones de la reevaluación» (1 a 40), para su revisión.
>
> **Hecha (2026-12-11).** Validada con 896 tests en verde (`tasks.md`, «Validación»); la propietaria confirmó C-010 y
> C-016c con la `v0.1.3` y dio el OK para cerrarla y pasarla a `spec/completed/`.
>
> **Corrección del 2026-12-12** tras el aviso de OGR-CoreBlock de la `v0.1.5` (histograma de valores casi iguales): un
> histograma que no se puede partir en intervalos lo dice en lugar de dar bordes NaN (y no tiene ajuste), y una
> variable constante no tiene ajuste (RF-20, RF-21; decisiones 41 y 42; T25–T27). La propietaria pidió el cambio el mismo día.
> Al validarla salieron tres casillas de la ventana de la gráfica sin español (decisión 43, T28).
>
> **Cambio del 2026-12-17** (por el aviso de OGR-CoreBlock de la `v0.1.14`, con lo de la `v0.1.9`): los procesos del
> grupo de cálculo terminan con el programa, termine como termine (decisión 44; tarea T29).
>
> **Cambio del 2026-12-18** (R01-30 de la Revisión 01, a petición de la propietaria): el grupo de procesos ya no se
> puede quedar parado para siempre cuando falta memoria; un hilo de BLAS por proceso, solo los procesos que caben en la
> memoria, un proceso que falla devuelve su trabajo a los demás, y este proceso solo lo dice mientras calcula
> (decisión 45; tareas T30 y T31). Lo mismo en el barrido de la spec 013 (su decisión 38).
>
> **Cambio (2) del 2026-12-18** (R01-02 de la Revisión 01, a petición de la propietaria): con «escalado según la
> posición», cada tramo toma la mayor cuña escalada de cada código que se apoya en él, buscada en continuo y con sus
> bulones en esa posición, en lugar de contar la cuña solo donde su volumen es máximo, que dejaba casi sin cuñas los
> demás tramos (del lado inseguro). Elegir un tramo enseña las cuñas colocadas sobre él; el diálogo explica la casilla;
> los resultados guardados con la casilla quedan desfasados (decisión 46, que sustituye a la 20; tareas T32 a T36).
>
> **Cambio del 2026-12-20** (R01-33 de la Revisión 01, a petición de la propietaria): la K de Fisher de cada familia,
> que la API ya importaba (decisión 8), se ofrece en el diálogo «Import Joints...», marcada por defecto y también en el
> determinista, y el resumen la enseña; la tabla pasa a Fisher solo si se trae alguna K, y al añadir a una tabla con otra
> estadística se dice antes qué cambia (decisión 47; tareas T39 a T43).
>
> **Cambio (2) del 2026-12-20** (R01-13 de la Revisión 01, a petición de la propietaria): el probabilístico con escalado
> hace menos trabajo por muestra — las cuñas colocadas de cada tramo se miden en lotes, la búsqueda deja fuera las
> partes que ninguna cuña alcanza, el sostenimiento usa el bloque ya medido, las muestras no hacen las caras de las vistas y los bloques del grupo tienen ~1 s de muestras — con
> el mismo resultado salvo el redondeo; mientras el grupo calcula, el diálogo dice cuánto falta (decisión 48; tareas T44
> a T50). Lo que cuesta cada llamada al núcleo se le pide a OGR-CoreBlock (blanda).
>
> **Cambio del 2026-12-21** (R01-25 de la Revisión 01, a petición de la propietaria): el desfase aleatorio de los
> bulones se queda como está, comprobado con las mismas entradas que la referencia; con la casilla desmarcada y mallas
> de perímetro, el diálogo de bulones dice que el resultado no prueba que la malla sujete las cuñas pequeñas, y la API
> lo dice en la descripción de la opción (decisión 49; tareas T51 a T54).
>
> **Cambio del 2026-12-22** (tras cerrarla, a petición de la propietaria): R01-11 de la Revisión 01. El motivo de las
> páginas «Sampling» y «Random Numbers» guarda su sitio: los campos no se mueven al cambiar el tipo de análisis
> (decisión 50, tarea T55).
>
> **Cambio del 2026-12-23** (tras cerrarla, a petición de la propietaria): R01-12 de la Revisión 01. Los extremos de un
> tramo se distinguen y van en la unidad del proyecto; el eje del histograma dice si son recuentos o proporciones, que se
> eligen con una casilla; los tramos se marcan arrastrando en la vista, y el botón derecho da sus gráficas; una sola
> etiqueta para los tramos seguidos con el mismo valor (RF-14, RF-16, RF-20, RF-21; decisiones 51 a 54; tareas T56 a T60).

## Dependencias

> **Se comprueban antes de empezar cualquier fase de esta spec** (clarificación,
> plan, tareas, implementación), como dice la regla 10 de `AGENTS.md`. Si una
> dependencia **dura** no está hecha, no se empieza: se avisa a la propietaria
> con la lista de lo que falta. Una **blanda** no bloquea: la spec se hace sin
> ella y la conecta cuando llega (el plan dice cómo). Antes del plan, además, la
> spec se **reevalúa** contra el estado actual del código y de las specs de las
> que depende (`/sdd-clarify`): el software avanza y lo escrito hoy puede haber
> quedado atrás.

Fase 6 del roadmap de Block (`../../00_ROADMAP.md` desde la carpeta del
repositorio; no se versiona).

| Dependencia | Dónde | Tipo | Hecha cuando |
|---|---|---|---|
| C-010 Distribuciones, muestreo y resultados probabilísticos | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta fijada trae su código (ver abajo) |
| C-016c Editores comunes (parte c: distribuciones y normas) | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (su parte c) (roadmap «Hecho») **y** la etiqueta fijada trae su código (ver abajo) |
| I-005 Cuñas de perímetro y de frente | este repositorio | **dura** | `005-cunas-de-perimetro-y-de-frente` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-011 Vistas | este repositorio | **dura** | `011-vistas` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-007 Agua, I-008 Tensiones in situ, I-009 Sostenimiento, I-010 Escalado y filtros | este repositorio | **dura** (añadidas en la reevaluación: sus datos son variables de esta spec —presión de agua, σ1–σ3 y ν, capacidades de bulones y gunita, desfase de mallas, persistencia y traza— y el escalado según la posición es el de la 010) | las cuatro están en `spec/completed/` y el roadmap las marca «Hecho» |
| C-011 Importación de juntas | OGR-CoreBlock | blanda (ya está: la usa la importación de la 004, que aquí trae además la K de Fisher) | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta fijada trae su código |
| I-014 Informe | este repositorio | blanda (RF-3, RF-24) | el informe escribe la semilla usada y los resultados que esta spec deja en el resultado; la hoja de cálculo (.xlsx) es suya (decisión 34) |

Comprobada el 2026-12-11: C-010 y C-016c están «Hecho» (2026-12-07 y 2026-12-08) en el roadmap de OGR-CoreBlock,
cuya columna «Versión» las pone en la 0.3.0; su código (`ogr_coreblock.statistics` —`Sampling`, `FisherVariable`,
`PlaneVariable`, `RandomVariable`, `fisher_k`, `value_statistics`, `fs_statistics`, `histogram`, `percentiles`,
`best_fit`, `distribution_density`— y, en `ogr_coreblock.ui.editors`, `DistributionEditor`, `DistributionDialog`,
`JointOrientationTable.set_statistics` y `JointPropertiesEditor.set_probabilistic`) viene ya en la etiqueta fijada
`v0.1.3` (el `CHANGELOG.md` de OGR-CoreBlock publica la spec 010 en la `v0.1.0` y la 016 en la `v0.1.1`; el `.venv` lo
importa). Se usan con la `v0.1.3` por la misma decisión de la propietaria del 2026-12-08 para las specs 003, 004 y 007,
confirmada para la 009, la 010 y la 011 (regla 10, punto 2: el código de la dependencia está en la etiqueta fijada
aunque la columna diga una versión posterior); **confirmado por la propietaria para esta spec el 2026-12-11**. I-005,
I-007, I-008, I-009, I-010 e I-011 están en `spec/completed/` y el roadmap las marca «Hecho». El mapa del roadmap de
Block (fila I-012: C-010, C-016c; C-011; I-005, I-011) coincide con esta tabla salvo I-007 a I-010, que la reevaluación
añade (decisión 1).

Nota del 2026-12-11 (aviso de OGR-CoreBlock, `../../Promps/2026_12_11_coreblock_avisa_infrablock_v0.1.3.md`): la `v0.1.4`
está publicada y es compatible; solo añade las reglas de la vista 3D en los ejes del programa (cambio de la 015 de
OGR-CoreBlock, RF-38), que toca a la spec 011 (su decisión 46), no a esta. Esta spec no usa nada de la `v0.1.4`: sigue con
la `v0.1.3` fijada; subir la etiqueta va en un commit propio (AGENTS.md, «Relación con OGR-CoreBlock», punto 2).

Nota del 2026-12-12 (aviso de OGR-CoreBlock, `../../Promps/2026_12_12_coreblock_avisa_infrablock_v0.1.5.md`): la `v0.1.5`
está fijada (commit `4140f97`, suite en verde). Su `histogram` (C-010, cambio del 2026-12-12) ya no lanza una excepción
con valores iguales salvo en las últimas cifras: abre media unidad por cada lado, y un rango que no se puede partir es
el código `HISTOGRAM_RANGE_INVALID` con los bordes en NaN. La corrección del 2026-12-12 (decisiones 41 y 42) usa ese
código: es dura sobre la `v0.1.5`, que es la fijada. Comprobado el 2026-12-12: C-010 «Hecho» en el roadmap de
OGR-CoreBlock y la `v0.1.5` en el `.venv`.

La necesitan (dependencia dura): ninguna todavía (blanda: 013, 014, 015).

Última reevaluación: 2026-12-11 (`/sdd-clarify`), contra las specs 001 a 011 terminadas y su código (el anfitrión
del cálculo —`core/project/compute.py`: `Analysis` con `may_be_long`, `compute(project, cancelled, progress)`, la
huella del modelo única y el resultado guardado con el proyecto—, los ajustes del proyecto con una casilla por análisis
registrado, `compute_wedges` y su `WedgeSet` —cada cuña con su `segments`, la cuña de la 010 escalada con su región, los
datos por tramo de `_segments`: altura de vértice, peso y presión máximos de las cuñas válidas de perímetro que se
apoyan en el tramo—, la parte `joints` con sus propiedades —agua de la 007, continuidad de la 010— y la importación de
la 004, las partes `support`, `stress` y `views`, el formato 11, la API, la ventana con su selector de vistas, la vista
de la sección con sus modos, el panel de la vista, los datos emergentes, «Wedge Information», el cálculo largo en
segundo plano de `ogr_ui.background.run_task` y el analizador de combinaciones), OGR-CoreBlock `v0.1.3` (lo citado
arriba), la ayuda del programa de referencia («Probabilistic Analysis Overview», «Probability View», «Probability of
Failure», «Mean Wedges», «Picked Wedges», «Histogram Plot», «Cumulative Plot», «Scatter Plot», «Data Type», «Best-Fit
Distribution», «Input Distribution», «Markers», «Sampler», «Show Failed Wedges», «Show Regression Line», «Copy Data to
Clipboard», «Export Dataset», «Probabilistic Joint Orientations», «Probabilistic Joint Properties», «Probabilistic Bolt
Properties», «Probabilistic Shotcrete Properties», «Probabilistic Field Stress», «Compute All Joint Combinations
(Probabilistic)», «Analysis Type», «Sampling», «Random Numbers», «Advanced Location Dependent Scaling», «Random
Variables», «Fisher Statistical Distribution», «Steps for a Typical Probabilistic Analysis»), sus Tutoriales 07, 09 y
11 con sus ficheros de ejemplo y el análisis de su interfaz (capturas 017, 032–034, 090–099; `_notas_sesion.md`), todo
en `../Referencias/`. Un prototipo del 2026-12-11 con `compute_wedges` y el muestreo de OGR-CoreBlock reproduce el
Tutorial 07 (decisión 5).

## Contexto y objetivo

Las orientaciones de las familias, su resistencia, su continuidad y la capacidad del sostenimiento
varían; un FS determinista con valores medios no dice cuánto riesgo queda. El programa de referencia
muestrea las variables (hipercubo latino por defecto, 10 000 muestras, semilla fija 10116), calcula las
cuñas de cada muestra y da los resultados **por tramo del perímetro**: presión de sostenimiento
máxima, profundidad (altura de vértice) y peso máximos, FS mínimo y probabilidad de rotura, a un
**percentil** elegido, dibujados como barras normales al contorno; además, la probabilidad de rotura
de las cuñas de frente, las cuñas medias, histogramas, acumuladas y dispersión por tramo o por cuña de
frente con ajuste de distribución, exportación de los datos y un modelo determinista creado desde una
muestra elegida (análisis de interfaz del programa de referencia, `../Referencias/`, capturas 017,
032–034, 090–099; su ayuda, «Probabilistic Analysis»; Tutoriales 07, 09 y 11). Esta spec define lo
propio de la excavación: qué se muestrea, cómo se reparten los resultados por el perímetro y cómo se
presentan. Las distribuciones, Fisher, Monte Carlo, hipercubo latino, la correlación, la probabilidad de
rotura y el ajuste son de OGR-CoreBlock (spec 010), y las cuñas de cada muestra, de `compute_wedges`
(specs 005 a 010).

## Usuarios / actores

- Geotécnico que diseña el sostenimiento con un nivel de confianza (p. ej. percentil 95).
- Revisor que necesita reproducir el resultado exacto.
- Agente o script que define variables, calcula y lee resultados por la API (spec 015).

## Historias de usuario

- H1: Como geotécnico quiero dar dispersión a las orientaciones y a la resistencia y ver, tramo a
  tramo, la presión de sostenimiento que cubre el 95 % de los casos.
- H2: Como geotécnico quiero el histograma de la presión en el tramo de la clave y su ajuste.
- H3: Como geotécnico quiero ver la cuña de una muestra concreta y convertirla en un modelo
  determinista.
- H4: Como revisor quiero obtener los mismos números al recalcular con la misma semilla.
- H5: Como geotécnico quiero ver la probabilidad de rotura de cada frente.

## Requisitos funcionales (EARS)

**Configuración**

- **RF-1** (ubicuo): EL SISTEMA tendrá el tipo de análisis «Deterministic»/«Determinista» (por defecto) o
  «Probabilistic»/«Probabilístico» en la página «Analysis»/«Análisis» de «Project Settings»; probabilístico es el
  análisis registrado «probabilistic» activo, y las cuñas deterministas («wedges») siguen calculándose: son las cuñas
  medias (decisión 2).
- **RF-2** (estado): MIENTRAS el análisis sea probabilístico, EL SISTEMA habilitará el menú «Statistics»/«Estadística»
  y las páginas «Sampling»/«Muestreo» (método: hipercubo latino por defecto o Monte Carlo; número de muestras, 10 000
  por defecto, de 1 a 100 000; escalado según la posición; todas las combinaciones) y «Random Numbers»/«Números
  aleatorios» de «Project Settings»; en determinista estarán en gris con su motivo (decisiones 3 y 4).
- **RF-3** (ubicuo): EL SISTEMA usará una semilla fija (10116 por defecto, editable, entero ≥ 0) o una semilla nueva
  del reloj en cada cálculo, y guardará en el resultado la semilla, el método y el número de muestras usados, que el
  panel y la API dan (el informe, con la spec 014) para poder reproducirlo (decisión 4).

**Variables aleatorias**

- **RF-4** (ubicuo): EL SISTEMA permitirá dar distribución a la orientación de cada junta, por Fisher (desviación
  típica en grados o K, con K = (81°/σ)²) o por buzamiento y dirección de buzamiento independientes, en la tabla de
  orientaciones de «Input Data» (la de OGR-CoreBlock 016 con sus columnas de estadística), a la que lleva
  «Statistics → Joint Orientations...»; la importación de juntas de la 004 podrá traer, con la media de cada familia,
  su K de Fisher (decisiones 6 a 8).
- **RF-5** (ubicuo): EL SISTEMA permitirá dar distribución, en cada propiedad de junta, a los parámetros de su modelo
  (c, φ y resistencia a tracción; JRC, JCS y φr; a, b, c y d), a la ondulación, a la presión de agua constante y a la
  persistencia o la longitud de traza, con la correlación de c y φ de Mohr-Coulomb (−0,5 por defecto), en el editor de
  propiedades de «Input Data», al que lleva «Statistics → Joint Properties...» (decisiones 6, 9 y 10).
- **RF-6** (ubicuo): EL SISTEMA permitirá dar distribución a las capacidades de cada propiedad de bulón (las de su
  tipo entre tracción, placa, anclaje y adherencia), a la resistencia, el espesor y el peso específico de cada gunita y,
  en las tensiones in situ, a σ1, σ2 y σ3 (campo constante) o a K_H y K_h (gravitatorio) y a ν, sin módulo de Young
  (spec 008, decisión 4), en los diálogos «Statistics → Bolt Properties... / Shotcrete Properties... / Field
  Stress...» (decisiones 11 y 12).
- **RF-7** (opcional): DONDE el usuario marque «Use random bolt offset»/«Desfase aleatorio de bulones» (diálogo de
  bulones), EL SISTEMA tomará en cada muestra el desfase fuera del plano de cada malla de perímetro uniforme en
  [0, su separación fuera del plano), como una variable más («Bolt offset (pattern n)») (decisión 13). MIENTRAS esté
  desmarcada y haya mallas de perímetro, EL SISTEMA dirá junto a la casilla que el resultado no prueba que la malla
  sujete las cuñas pequeñas (cambio del 2026-12-21, decisión 49).
- **RF-8** (ubicuo): EL SISTEMA tendrá «Show only used»/«Ver solo las usadas» en cada diálogo de variables, y no
  dejará dar distribución a algo que no actúa (tensiones sin usar, continuidad infinita, presión de agua que no es
  constante, un parámetro que no es del tipo de bulón), diciendo por qué; una distribución cuyos límites salen del
  rango del dato (φ negativa, buzamiento fuera de 0–90°) se rechaza al definirla (decisión 14).

**Cálculo**

- **RF-9** (evento): CUANDO el usuario pida «Compute» (F9) con el análisis probabilístico activo, EL SISTEMA generará
  las muestras, calculará las cuñas de cada una en segundo plano y en varios procesos, con progreso al menos cada
  segundo y «Cancel» que para en menos de 1 s, y dará en el panel el número de muestras y, del tramo o la cuña de
  frente elegidos, las cuñas válidas y las roturas; el cálculo automático no lo lanza (decisiones 15 a 17).
- **RF-10** (ubicuo): EL SISTEMA considerará rota una cuña válida de FS menor que el FS de diseño, y dará, por tramo y
  por cuña de frente, la probabilidad de rotura (roturas / muestras) y la de deslizamiento (roturas / válidas)
  (decisión 18).
- **RF-11** (opcional): DONDE el usuario marque «Compute all joint combinations»/«Calcular todas las combinaciones»
  (página «Sampling»), EL SISTEMA repartirá las muestras entre las combinaciones de tres juntas (N // C cada una,
  N ≥ C), calculará cada una con sus juntas y juntará los resultados; cada muestra lleva su combinación y su
  submuestra (decisión 19).
- **RF-12** (opcional): DONDE el usuario marque «Location dependent scaling»/«Escalado según la posición» (marcado por
  defecto), EL SISTEMA dará en cada tramo, de cada cuña escalada, el dato más desfavorable de las cuñas escaladas que se
  apoyan en ese tramo en las posiciones buscadas (presión, profundidad y peso mayores, FS menor), cada una la mayor que
  cumple los límites en su posición, con los bulones que la cruzan allí; la búsqueda será en continuo y nunca dará menos
  que la mayor de 30 posiciones a distancias iguales a lo largo de la cara. Sin marcar, contará la cuña escalada en todos
  los tramos de la cuña sin escalar. Al elegir un tramo, las vistas enseñarán las cuñas colocadas sobre él que dan el
  dato de la vista, y el diálogo explicará en una frase qué hace la casilla marcada y sin marcar (decisión 46, cambio
  del 2026-12-18, que sustituye a la 20).

**Resultados por tramo de perímetro**

- **RF-13** (ubicuo): EL SISTEMA dará, para cada tramo de la sección y cada muestra, la presión de sostenimiento
  necesaria, la profundidad (altura de vértice) y el peso máximos de las cuñas válidas de perímetro que se apoyan en
  él, su FS mínimo y si alguna rompe; una muestra sin cuña válida en el tramo no cuenta como válida en él (decisiones
  18 y 21).
- **RF-14** (ubicuo): EL SISTEMA tendrá la vista «Probability View»/«Vista de probabilidad» (Ctrl+0): la sección con
  una barra normal a cada tramo, proporcional al dato elegido en el panel (presión máxima, profundidad máxima, peso
  máximo, FS mínimo o probabilidad de rotura) al percentil elegido (100 por defecto; el FS mínimo al percentil p es el
  percentil 100 − p de los FS), con su valor (uno para los tramos seguidos que lo tienen igual, decisión 54), «—» en un
  tramo sin cuña, y la probabilidad de rotura de cada cuña de
  frente escrita en la vista (decisiones 21 y 22).
- **RF-15** (ubicuo): EL SISTEMA tendrá «Probability Display Options...»/«Opciones de la vista de probabilidad...»:
  valores en todos los tramos, solo el mínimo y el máximo, o ninguno; tamaño de la barra mayor (porcentaje de la
  extensión de la sección, 20 % por defecto, o longitud en el modelo); dibujo hacia fuera (por defecto) o hacia dentro;
  relleno, rayado y color; se guardan con el proyecto y no cambian ningún resultado (decisión 23).
- **RF-16** (evento): CUANDO el usuario elija un tramo en la vista de probabilidad, EL SISTEMA lo marcará, dará sus
  datos en el panel y mostrará en todas las vistas la muestra crítica de ese tramo al percentil elegido (la del valor
  del percentil) como muestra elegida (decisión 24). Los tramos se marcan con un clic, arrastrando a lo largo del
  perímetro o con Ctrl; con varios, la muestra es la del peor. CUANDO pida una gráfica (también con el botón derecho), sus
  parámetros se abrirán con ellos (decisión 53).

**Cuñas medias, elegidas y modelo determinista**

- **RF-17** (ubicuo): EL SISTEMA mostrará tras el cálculo las cuñas medias (las del modelo, con los valores medios) en
  las demás vistas, con «Show Mean Wedges»/«Ver cuñas medias» (menú «View») para volver a ellas desde una muestra
  elegida (decisión 2).
- **RF-18** (evento): CUANDO el usuario haga doble clic en un histograma, una acumulada o una dispersión, EL SISTEMA
  mostrará en todas las vistas, en el panel de las cuñas y en «Wedge Information» la muestra más próxima a ese punto,
  diciendo «Picked sample n»/«Muestra elegida n» (decisión 25).
- **RF-19** (evento): CUANDO el usuario elija «Create Deterministic Model from Picked»/«Crear modelo determinista de la
  muestra» (menú «File»), EL SISTEMA abrirá un proyecto nuevo, determinista y sin variables, con los valores de esa
  muestra; sin muestra elegida, la orden está en gris con su motivo (decisión 26).

**Gráficos**

- **RF-20** (evento): CUANDO el usuario pida un histograma, EL SISTEMA dará a elegir el dato (presión, profundidad,
  peso, FS o cualquier variable de entrada), el lugar (un tramo, varios tramos o una cuña de frente) y los intervalos
  (30 por defecto, de 1 a 50 000), y lo dibujará en una ventana no modal con la media, la desviación, el mínimo y el
  máximo (decisiones 27 y 28). SI los valores no se pueden partir en intervalos, ENTONCES EL SISTEMA no dibujará
  barras y lo dirá, con las estadísticas y la acumulada igual (decisión 41).
- **RF-21** (ubicuo): EL SISTEMA permitirá superponer en un histograma la distribución de entrada (si es una variable
  escalar) o el mejor ajuste por Kolmogorov-Smirnov (si es un resultado, OGR-CoreBlock 010), marcadores en los
  intervalos y las roturas resaltadas (decisión 29), y dibujarlo en proporciones; el eje dirá «Frequency»/«Frecuencia»
  para recuentos y «Relative Frequency»/«Frecuencia relativa» para proporciones (decisión 52). SI los valores son todos iguales (salvo en las últimas cifras),
  ENTONCES EL SISTEMA no ajustará ninguna distribución y lo dirá (decisión 42).
- **RF-22** (ubicuo): EL SISTEMA tendrá acumuladas (con un lector del valor y la probabilidad al hacer clic) y
  dispersiones entre dos datos con recta de regresión (coeficiente de correlación, ordenada α y pendiente β), y un
  selector de tramo en la ventana de la gráfica para cambiar de tramo sin rehacerla (decisión 30).
- **RF-23** (ubicuo): EL SISTEMA excluirá de medias, desviaciones, histogramas y ajustes las cuñas infinitamente
  estables y las muestras sin cuña válida, y dirá cuántas excluyó (decisión 31).

**Exportación**

- **RF-24** (ubicuo): EL SISTEMA exportará a CSV (menú «Statistics») los datos de las muestras (entradas y resultados
  por tramo y por cuña de frente, con combinación y submuestra cuando se calculen todas) y los valores de la vista de
  probabilidad por tramo, en las unidades del proyecto; la hoja de cálculo es de la spec 014 (decisión 34).
- **RF-25** (ubicuo): EL SISTEMA copiará al portapapeles los datos de cualquier gráfica (ordenados de menor a mayor en
  histogramas y acumuladas) (decisión 35).

**Modelo y API**

- **RF-26** (ubicuo): EL SISTEMA guardará en el proyecto (formato 12) la parte `probabilistic` (método, muestras,
  semilla, escalado según la posición, todas las combinaciones, desfase aleatorio y las variables de bulones, gunita y
  tensiones), las distribuciones de cada junta y de cada propiedad de junta en la parte `joints` y las opciones de la
  vista de probabilidad en `views`; un fichero de la versión 11 abre determinista y sin variables; el resultado del
  probabilístico se guarda con el proyecto, con sus muestras (decisión de la propietaria del 2026-12-06, spec 001)
  (decisiones 32 y 33).
- **RF-27** (ubicuo): EL SISTEMA dará por la API la configuración y las variables (`probabilistic_get`,
  `probabilistic_set`, cada cambio un paso que se deshace; las distribuciones de juntas, con `joints_set`), el cálculo
  (`compute`), las opciones de la vista (`probability_display_set`), los resultados por tramo al percentil
  (`probability_view`), los valores de un dato en un lugar con sus
  estadísticas, histograma y ajuste (`probabilistic_values`), la dispersión (`probabilistic_scatter`), la muestra más
  próxima a un valor (`probabilistic_nearest`), las cuñas de una muestra (`probabilistic_sample`), el modelo
  determinista de una muestra (`probabilistic_model`) y la exportación (`probabilistic_export`) (decisión 36).

## Requisitos no funcionales

- Reproducibilidad: con la misma semilla, método y número de muestras, dos cálculos dan resultados idénticos bit a bit,
  también en uno o en varios procesos y entre la ventana y la API (decisión 16).
- Validación analítica: con todas las variables fijas (límites relativos nulos), cada muestra coincide con el
  determinista; con solo φ aleatoria en una cuña que desliza sin cohesión, FS = tan φ / tan φ̄ · FS̄ (1e-9 relativo) y
  su distribución es la transformada de la de φ (Kolmogorov-Smirnov, p > 0,05 con 1000 muestras).
- Validación con la referencia, Tutorial 07 (su fichero: la sección del Tutorial 01, eje 0/0, juntas 45/180, 45/060 y
  45/300 con Fisher σ = 7°, 7° y 10°, φ normal 35°/5° con límites relativos 15° y 15°, c = 0,1 MPa, γ 0,027 MN/m³, FS de
  diseño 1, 1000 muestras, hipercubo latino, semilla 10116): las cuñas medias son las de su panel (suelo [1] estable,
  0,691 MN; suelo [3] FS 13,258, 0,628 MN; captura 092); en el tramo 9 (clave) la presión necesaria tiene media dentro
  de ±3 errores típicos de 0,01129 MPa, desviación dentro del 10 % de 0,00356 MPa y mejor ajuste lognormal (captura 097);
  las cuñas de frente cercana y lejana, probabilidad de rotura 0 (captura 092). El generador de números es otro
  (decisión 5).
- Rendimiento: 1000 muestras del Tutorial 07 en menos de 40 s en la máquina de desarrollo (32 hilos lógicos); el
  progreso se actualiza al menos cada segundo y «Cancel» detiene en menos de 1 s (decisión 17).
- Calcular no marca el proyecto como modificado (spec 001, RF-15).
- API: configuración, variables, cálculo y resultados son operaciones de la API (spec 015). Idiomas EN/ES.

## UX

Guía de interfaz (`spec/constitution/guia-de-interfaz.md`): B5 (probabilidad de rotura y percentil
escritos junto al número), B6 (menú «Estadística» deshabilitado en determinista con su motivo), B11
(las cuñas infinitamente estables no deforman las estadísticas: RF-23), B2 (cálculo en segundo plano
con Cancelar), lo que no se hace (ventanas que no se cierran mientras calcula).

- [x] La acción está en un menú y en el buscador de órdenes.
- [x] Lo deshabilitado dice por qué.
- [x] Cada número lleva su unidad o criterio (percentil, FS de diseño).
- [x] El cálculo muestra progreso y Cancelar que para de verdad.
- [x] Las entradas numéricas seleccionan al entrar y validan en línea.
- [x] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro.

## Casos límite

- Muestras que no forman cuña en un tramo: cuentan como no válidas en ese tramo, no como estables (RF-13).
- Un tramo en el que nunca se apoya una cuña: barra nula con «—» (RF-14).
- Distribución truncada que deja φ negativa o el buzamiento fuera de 0–90°: se rechaza al definirla (RF-8).
- Fisher con K muy pequeño (σ > 40°, orientaciones casi aleatorias): se acepta con un aviso en el resultado.
- 1 muestra: se calcula (la desviación es «—»); más de 100 000: se rechaza; más de 20 000: aviso de tiempo y memoria en
  el resultado.
- Percentil 0 y 100: el mínimo y el máximo (para el FS mínimo, al revés).
- Ninguna variable con distribución: el cálculo se niega y dice por qué (la referencia exige al menos una).
- Todas las combinaciones con menos muestras que combinaciones: se niega y dice cuántas hacen falta.
- Una muestra que da una cuña que no se puede calcular (un error del cálculo en esa muestra): cuenta como sin cuñas y se
  dice cuántas hubo.

## Fuera de alcance

- Distribuciones, muestreo, correlación y ajuste en sí (OGR-CoreBlock 010).
- Análisis de fiabilidad de primer orden (FORM) o por estimación puntual.
- Probabilidad de rotura por unidad de longitud de túnel.
- La hoja de cálculo (.xlsx) y el informe (spec 014); el servidor MCP (spec 015).
- El histograma 3D, el zoom y el desplazamiento propios de las gráficas de la referencia (la barra de herramientas de
  matplotlib los da).
- Elegir el generador de números aleatorios (decisión 4).

## Criterios de finalización

- [x] Todos los RF con su test en verde y la suite entera en verde (896 pasados, 0 fallos).
- [x] Casos analíticos y Tutorial 07 dentro de tolerancia; reproducibilidad comprobada.
- [x] Demostración del flujo del Tutorial 07 en los dos idiomas (capturas offscreen; la manual, con la propietaria).

## Recibido de la spec 004 (reevaluación del 2026-12-08)

- La importación de juntas de la 004 (`core.joints.importing`, operación `joints_import`) importa las
  orientaciones medias; importar también la dispersión de cada familia (K de Fisher, `set_statistics` de
  OGR-CoreBlock 011) pasa a esta spec (el antiguo RF-28 de la 004), con la columna de Fisher de la tabla
  común (`JointOrientationTable.set_statistics`) y las distribuciones del editor de propiedades
  (`JointPropertiesEditor.set_probabilistic`), que la 004 no guarda todavía en la parte `joints`.
- «Calcular todas las combinaciones» en probabilístico usa la lista de ternas de la 004
  (`combinations.all_combinations`).

## Recibido de las specs 008 y 010

- Spec 008, decisión 4: sin módulo de Young (no mueve ningún número); ν sí. Decisión 17: σ1, σ2, σ3 y ν entran aquí.
- Spec 010, RF-15 y decisión 22: el probabilístico hereda el escalado y los filtros por `compute_wedges`; el escalado
  según la posición y la continuidad aleatoria son de esta spec.

## Decisiones de la reevaluación

[PROPUESTO 2026-12-11 en la reevaluación, con su evidencia; la propietaria pidió adaptar la spec y seguir. Para su
revisión.]

**Dependencias y configuración**

1. **I-007 a I-010 pasan a duras.** Las variables de RF-5 a RF-7 son datos de esas specs (presión de agua constante,
   σ1–σ3 y ν, capacidades de bulones y gunita, desfase de mallas, persistencia y traza), y el escalado según la posición
   (RF-12) usa la cuña escalada de la 010. Las cuatro están hechas.
2. **El tipo de análisis es un análisis registrado (RF-1, RF-17).** La spec 001 (RF-23) previó que la 012 añadiera su
   casilla a «Analysis»; la referencia tiene «Analysis Type: Deterministic / Probabilistic». Se juntan: el análisis
   «probabilistic» se registra en el anfitrión, desmarcado por defecto, y la página «Analysis» lo muestra como el
   desplegable «Analysis type» en lugar de una casilla. Las cuñas deterministas («wedges») siguen activas: son las
   **cuñas medias** («the wedges corresponding to the mean probabilistic input data», ayuda «Mean Wedges»), así que no se
   calculan dos veces. El anfitrión gana `default_on` (el estado por defecto de su casilla).
3. **Las páginas de la referencia (RF-2).** «Sampling» (método, muestras, «Advanced Location Dependent Scaling») y
   «Random Numbers» (semilla) son de «Project Settings» y solo valen en probabilístico (capturas 033, 034). Aquí están
   siempre, en gris con su motivo en determinista (B6). «Compute all joint combinations» va también a «Sampling»: la
   referencia lo pone en la pestaña de orientaciones de «Input Data», pero lo que hace es repartir las muestras (ayuda
   «Compute All Joint Combinations (Probabilistic)»); la casilla de la referencia está en gris en determinista.
4. **Semilla y generador (eran dudas abiertas).** Por defecto, hipercubo latino, 10 000 muestras y la semilla fija 10116
   (la tabla de valores por defecto de la spec 001 y la referencia, captura 034; `DEFAULT_SEED` de OGR-CoreBlock). «Random
   (variable seed)» toma una semilla del reloj en cada cálculo (`Sampling(seed=None)`) y el resultado la guarda: para
   reproducirlo basta escribirla como semilla fija, como dice la ayuda «Random Numbers». **No se ofrece elegir el
   generador**: la referencia ofrece dos (Park-Miller y «Rand», que repite a los 32 768 números), OGR-CoreBlock da uno
   (PCG64 con una secuencia por variable, que no depende de las demás: spec 010, RF-11) y un desplegable de una opción no
   es un ajuste (regla 7). Consecuencia: los números de la referencia no se reproducen muestra a muestra (decisión 5).
5. **Evidencia del Tutorial 07 (prototipo del 2026-12-11).** Con su fichero (sección del Tutorial 01, juntas con
   Fisher 7°, 7° y 10°, φ normal 35/5 truncada a ±15°, 1000 muestras de hipercubo latino) y la presión por tramo de la
   decisión 21: en el tramo 9 media 0,011339 MPa (referencia 0,01129: 0,4 errores típicos), desviación 0,003816 MPa
   (referencia 0,00356: +7,2 %), mínimo 0,00321 y máximo 0,03240 (referencia 0,00356 y 0,02898: dependen del generador),
   mejor ajuste lognormal (como la referencia); cuñas de frente con probabilidad de rotura 0 (como la referencia). Las
   cuñas medias coinciden con su panel. La tolerancia del borrador (media ±3 errores típicos, desviación ±10 %; era
   duda) se mantiene: el error típico de la media con 1000 muestras es 0,00012 MPa y el de la desviación ~2 %, y el
   generador distinto mueve la desviación más que el azar de una sola corrida.

**Variables**

6. **Dónde se guardan las distribuciones.** Las de las juntas y sus propiedades, **con su dato** en la parte `joints`
   (cada junta su dispersión de Fisher o sus distribuciones de buzamiento y dirección; cada propiedad sus distribuciones
   por clave de parámetro y su correlación de c y φ), porque los editores comunes de OGR-CoreBlock 016 las llevan así
   (`JointRow.dip_stats`, `dip_direction_stats`, `dispersion`; `JointProperty.distributions`, `correlate`,
   `correlation`) y al borrar o reordenar juntas siguen con su fila. Las de bulones, gunita y tensiones, que los editores
   comunes no tienen, en la parte nueva `probabilistic`, por la clave de su propiedad (como la lista «statistics» del
   fichero de la referencia). La **media es siempre el valor del dato** (la referencia: «the mean input values entered in
   the Input Data dialog»; el editor de OGR-CoreBlock, `mean_fixed`): una distribución guarda su clase, desviación y
   límites relativos, no su media.
7. **Fisher o buzamiento y dirección, para toda la tabla.** La tabla común de OGR-CoreBlock elige el método para toda la
   tabla («none», «dip_dip_direction», «fisher») y si la dispersión es σ o K; la referencia lo elige junta a junta («Use
   Fisher Distribution»). Se sigue la tabla común (una junta con Fisher y otra con buzamiento y dirección no se puede
   hacer **[SIN FUENTE]** de que haga falta). σ y K se relacionan por K = (81°/σ)² (Butler 1992; ayuda «Fisher
   Statistical Distribution»; `fisher_k` de OGR-CoreBlock). Una dispersión vacía es una junta fija. **Cambio del 2026-12-24** (R02-16): «Datos de
   entrada» enseña la dispersión guardada tal cual y aceptarlo sin tocar nada deja el modelo idéntico; solo se convierte
   cuando el usuario cambia entre σ y K. La tabla se llenaba antes de saber que era una K y la convertía como si fuera
   una σ: 78,06 pasaba a 1,08.
8. **La K de Fisher al importar (RF-4).** `joints_import` gana `fisher`: con él, cada familia importada lleva su K
   (`set_statistics` de OGR-CoreBlock 011) y la tabla pasa a Fisher con K; las demás juntas quedan sin dispersión.
9. **Las variables de una propiedad de junta (RF-5).** Las de la ayuda («Phi, Tensile Strength, Cohesion, Water
   Pressure, Waviness» y la persistencia o la traza «to which you added a variability») y las de los otros dos modelos
   (que la referencia también admite en su fichero: JRC, JCS, φb… y los cuatro de la curva potencial). Se guardan por la
   clave del parámetro en OGR-CoreBlock (`cohesion`, `friction_angle`, …, `waviness_angle`) y dos claves propias,
   `water_pressure` (solo con agua de tipo constante) y `continuity_value` (solo con continuidad finita). Actúa la
   distribución del parámetro del **modelo elegido**; la `cohesion` de Mohr-Coulomb y la `c` de la curva potencial
   comparten clave en OGR-CoreBlock y, por tanto, distribución.
10. **Correlación (RF-5).** Solo la de c y φ de Mohr-Coulomb, con su coeficiente (−0,5 por defecto, `DEFAULT_CORRELATION`
    de OGR-CoreBlock; el fichero de la referencia guarda `m_MCcorrelation: -0.5` y `m_bUseMCcorrelation`). Es la que el
    editor común ofrece; «correlación entre pares» del borrador no tiene otra fuente.
11. **Bulones, gunita y tensiones (RF-6).** Bulones: las capacidades del tipo («Tensile Capacity, Plate Capacity, Anchor
    Capacity» de la ayuda; para los adheridos, la adherencia), es decir, los parámetros del tipo entre tracción, placa,
    anclaje y adherencia (la longitud adherida es geometría y la resistencia a corte solo actúa con su casilla: fuera).
    Gunita: «Shear Strength, Thickness, Unit Weight» de la ayuda. Tensiones: σ1, σ2 y σ3 del campo constante; en el
    gravitatorio, K_H y K_h (la referencia los guarda en su fichero; **[SIN FUENTE]** de que los muestree); ν en los dos.
    Sin E (spec 008, decisión 4).
12. **Los diálogos de bulones, gunita y tensiones.** Como los de la referencia (capturas 098, 099): la lista de
    propiedades a la izquierda, la tabla de sus variables (dato, distribución, media, desviación, límites) con «Add» y
    «Delete», y el editor de distribución de OGR-CoreBlock 016c debajo para la fila elegida; no modales, con «Apply».
13. **Desfase aleatorio (RF-7).** Una variable uniforme por malla de perímetro, en [0, su separación fuera del plano)
    (ayuda «Probabilistic Bolt Properties»; el fichero del Tutorial 09 guarda «use random bolt offset: yes»). La
    referencia lo dibuja en la dispersión como «Bolt Offset» (Tutorial 09, sección 6). Las mallas de frente no tienen
    separación fuera del plano: no se desfasan.
14. **Qué no se deja (RF-8).** Al definir: una variable de algo que no actúa (decisión 9 y tensiones sin usar), diciendo
    por qué; unos límites que salen del rango del dato (los de OGR-CoreBlock 005 para la resistencia, 0–90° para el
    buzamiento, > 0 para capacidades, espesores, pesos, continuidad y K, 0 ≤ ν < 0,5); y lo que OGR-CoreBlock 010
    rechaza (`check_distribution`). Si después cambia el dato y los límites salen del rango, el cálculo se niega diciendo
    qué variable. «Show only used» enseña solo las propiedades que usa algún bulón, gunita o junta de la combinación.

**Cálculo**

15. **Cada muestra es un proyecto (RF-9).** Para cada muestra, el proyecto con los valores muestreados en sus datos, y
    sus cuñas con `compute_wedges`, igual que el determinista (agua, tensiones, sostenimiento, escalado, recorte y
    filtros incluidos). Con todas las variables fijas cada muestra es el determinista, bit a bit (RNF).
16. **En varios procesos, reproducible.** Las muestras se generan en el proceso principal y se reparten por bloques a un
    grupo de procesos (`concurrent.futures`, tantos como hilos menos uno, hasta 31); cada bloque devuelve los datos por
    tramo de sus muestras, que se colocan por su número: el resultado no depende del número de procesos (RNF). Con pocas
    muestras (el cálculo previsto < 2 s) se calcula en el mismo proceso. La API acepta `workers` (1: en el mismo
    proceso).
17. **Rendimiento (era 10 000 muestras en 60 s).** Una muestra del Tutorial 07 tarda ~150 ms (la mitad, el equilibrio de
    OGR-CoreBlock con su presión necesaria por bisección; un tercio, los bloques de OGR-CoreBlock). En un proceso, 1000
    muestras tardan 149 s; con 16 procesos, 17 s más ~3 s de arranque (prototipo del 2026-12-11). 10 000 muestras, ~2,5
    min en la máquina de desarrollo; la referencia avisa de que «the calculation may take a few minutes». El RNF se fija
    en 1000 muestras en 40 s. **El cálculo automático no lanza el probabilístico** (spec 001, RF-19, para los análisis
    largos): un cálculo de minutos tras cada cambio con un diálogo modal delante no deja trabajar; la barra de estado
    dice «Probabilistic results not computed» y «Compute» (F9) lo calcula, como en el Tutorial 07 de la referencia
    («Select Compute»).
18. **Rotura y validez (RF-10, RF-13).** Una cuña rompe si es válida y su FS < FS de diseño (ayuda «Probability of
    Failure»: «Number of Failed Wedges = number of valid wedges with Factor of Safety < Design Factor of Safety»). En un
    tramo, la muestra es válida si alguna cuña válida de perímetro se apoya en él, y rompe si alguna de ellas rompe;
    probabilidad de rotura = roturas / muestras, de deslizamiento = roturas / válidas. En una cuña de frente, igual con
    esa cuña. Una cuña infinitamente estable es válida y no rompe.
19. **Todas las combinaciones (RF-11).** La referencia **divide** las muestras entre las combinaciones (ayuda y Tutorial
    11: «Because there are four different combinations of joints, [the program] will divide the number of samples by four…
    1000/4 = 250»; su primera frase dice lo contrario, «the number of samples… is the number of samples used for each
    combination»: **anomalía de la referencia, regla 6**; se sigue el ejemplo numérico y el Tutorial 11, que sube a 4000
    para tener 1000 por combinación). Se sacan N // C muestras de las variables y cada combinación las calcula todas con
    sus tres juntas (la submuestra es el número de la muestra; «Subsample… corresponds to the Sample number», ayuda
    «Export Dataset»). Los resultados por tramo son los de las N // C × C muestras.
20. **Escalado según la posición (RF-12; era duda abierta).** La ayuda («Advanced Location Dependent Scaling»): sin la
    casilla, la cuña escalada «can exist anywhere within the extents of the unscaled version», conservador; con ella, se
    sitúan las cuñas escaladas sobre partes del contorno y los resultados son menos conservadores. Aquí: con la casilla,
    una cuña escalada cuenta en los tramos en que se apoya en la posición de volumen máximo de la 010 (los `segments` de
    la cuña, como el determinista); sin ella, en todos los tramos de la cuña sin escalar (que la cuña guarda ahora como
    `extent_segments`). **[SIN FUENTE]** del algoritmo de la referencia, que no se publica. Por defecto marcada, como en la
    captura 033 y los Tutoriales 09 y 11 («Ensure the Advanced Location Dependent Scaling box is checked»).
    **Sustituida por la decisión 46 (2026-12-18)** en lo que hace la casilla marcada; sin marcar, sigue igual.
21. **El dato de un tramo en una muestra (RF-13, RF-14).** La presión necesaria, la profundidad y el peso máximos, y el FS
    mínimo, de las cuñas válidas de perímetro que se apoyan en él (la presión, de las que tienen una finita), como los
    datos por tramo de la 005 (`_segments`). Es lo que reproduce el Tutorial 07 (decisión 5). Los percentiles y las
    estadísticas del tramo se toman sobre sus muestras válidas («all support pressure values computed for a particular
    segment»).
22. **El FS mínimo al percentil (RF-14).** Al percentil 100, el FS mínimo; al p, el percentil 100 − p de los FS del tramo
    (el que deja por debajo el (100 − p) %), contando las cuñas infinitamente estables como FS infinito (dice «stable»).
    La probabilidad de rotura no tiene percentil (ayuda «Percentile Option»: «excluding Probability of Failure»).
23. **Opciones de la vista (RF-15).** Las de la ayuda («Display: Values, Show All Values, and/or Minimum and Maximum
    Values; Size of Largest Value: % of Extents, or [length] in Model; Drawing Style: Draw on Opposite Side, Fill, Hatch,
    Fill Style, and Colour»). Por defecto, todos los valores, 20 % de la extensión, hacia fuera, rayado azul (captura 092).
    Van en la parte `views` (formato 12), sin huella del modelo.
24. **Elegir un tramo (RF-16).** La muestra crítica del tramo al percentil es la de su valor más próximo al del percentil
    (la primera si hay varias). Las vistas muestran esa muestra como «muestra elegida» (decisión 25); la referencia
    actualiza la vista 3D al elegir el tramo (Tutorial 09, «click on the right-most roof segment so it turns red. The 3D
    Wedge View should be updated»).
25. **La muestra elegida (RF-16, RF-18).** Se calcula otra vez con `compute_wedges` desde su proyecto (decisión 15: los
    mismos números que en el cálculo) y sustituye a las cuñas medias en las vistas 3D, los diseñadores, el panel de las
    cuñas y «Wedge Information» hasta «Show Mean Wedges», un cambio del modelo o un cálculo nuevo. El panel y la barra de
    estado dicen «Picked sample n». En una gráfica, el punto más próximo al doble clic: en un histograma o una acumulada,
    la muestra de valor más próximo al de la abscisa; en una dispersión, la de menor distancia en la escala de los ejes.
26. **Modelo de la muestra (RF-19).** Un proyecto nuevo con los datos de la muestra (cada variable con su valor
    muestreado; con todas las combinaciones, su combinación), el análisis determinista y sin distribuciones: un modelo
    determinista es el de «exactly known» datos (ayuda «Analysis Type»). Se abre en otra ventana sin fichero.

**Gráficos y exportación**

27. **Los datos de una gráfica (RF-20).** Calculados: presión, profundidad, peso, FS (ayuda «Data Type»), y la
    probabilidad no (es un número por tramo). De entrada: cada columna de las muestras (buzamiento y dirección de cada
    junta, cada parámetro, cada capacidad, cada desfase). Lugar: un tramo, varios tramos o una cuña de frente; las
    variables de entrada no tienen lugar.
28. **Varios tramos (RF-20).** Por muestra, el valor crítico entre los tramos elegidos (máxima presión, profundidad y peso,
    mínimo FS): un punto por muestra, para poder elegirla con doble clic. La referencia elige los tramos con una ventana
    sobre la vista («Pick Segments»); aquí, una lista de tramos con selección múltiple en el diálogo, y los tramos elegidos
    en la vista de probabilidad (con Ctrl) como selección inicial. **[SIN FUENTE]** de si la referencia junta los valores
    de todos los tramos o toma el crítico por muestra.
29. **Superposiciones (RF-21).** La distribución de entrada, la densidad de la variable (`distribution_density`)
    escalada al histograma; no para las orientaciones con Fisher (Tutorial 07: «the Input Distribution cannot be
    displayed… a two-dimensional plot of only one component»). El mejor ajuste, `best_fit` de OGR-CoreBlock, escrito al
    pie («FIT: Lognormal mean=… s.d.=… min=… max=…», captura 097). Las roturas en rojo sobre el total (ayuda «Show Failed
    Wedges»): en un histograma de un resultado o de una entrada, las muestras que rompen en el lugar. Marcadores: un punto
    en el centro de cada intervalo de la curva superpuesta.
30. **Acumulada y dispersión (RF-22).** La acumulada es la frecuencia relativa acumulada (`histogram.cumulative`); el
    lector («Sampler») es una línea vertical que se mueve con el clic y dice el valor y la probabilidad. La dispersión
    dibuja las muestras válidas en los dos datos, en rojo las que rompen, y la recta de mínimos cuadrados y = α + β x con
    el coeficiente de correlación de Pearson (ayuda «Scatter Plot»). El selector de tramo de la ventana de la gráfica
    («Segment To View», captura 097) rehace la gráfica con el mismo dato en otro tramo.
31. **Excluidas (RF-23).** `value_statistics` y `best_fit` de OGR-CoreBlock dejan fuera las infinitas y las no válidas;
    el pie dice cuántas muestras, cuántas válidas, cuántas infinitamente estables y cuántas sin cuña.
32. **Formato 12 (RF-26).** Parte nueva `probabilistic`: `{"method", "samples", "seed": {"random", "value"},
    "location_scaling", "all_combinations", "random_bolt_offset", "variables": {"bolts": {clave: {parámetro:
    distribución}}, "shotcrete": {…}, "stress": {…}}}`. En `joints`: `"statistics": {"method", "fisher_option"}`, en cada
    junta `"dip_stats"`, `"dip_direction_stats"` y `"dispersion"` (número o null) y en cada propiedad `"distributions"`,
    `"correlate"` y `"correlation"`. Una distribución: `{"kind", "std", "relative_minimum", "relative_maximum"}` con las
    claves de clase de OGR-CoreBlock (`normal`, `lognormal`…). En `views`: `"probability"` (decisión 23). En `settings`, la
    casilla `probabilistic`. Migración 11 → 12: todo lo nuevo con su valor por defecto (determinista, sin variables).
33. **Huellas.** Lo nuevo de `joints` no entra en la huella del modelo (no cambia las cuñas medias), y la parte
    `probabilistic` tampoco: el análisis probabilístico tiene **su propia huella**, la del modelo más todas las juntas y
    propiedades (todas cuentan con «todas las combinaciones»), sus distribuciones y la parte `probabilistic`. El anfitrión
    gana la huella propia de un análisis (`Analysis.fingerprint`); cambiar una distribución deja desfasado solo el
    probabilístico. Cambiar la semilla aleatoria no deja desfasado nada que ya esté calculado.
34. **CSV y no hoja de cálculo (RF-24).** La referencia exporta a Excel (ayuda «Export Dataset», «Probability View →
    Export to Excel»). Escribir .xlsx pide una dependencia nueva, cuya decisión es de la spec 014 (su duda abierta); aquí,
    CSV con comas, cabecera con la unidad de cada columna y punto decimal, que abre cualquier hoja de cálculo. Dos
    exportaciones: «Export Samples...» (una fila por muestra: número, combinación y submuestra con todas las
    combinaciones, las entradas y, por tramo y por cuña de frente, presión, profundidad, peso y FS) y «Export Probability
    View...» (una fila por tramo: sus extremos, válidas, roturas, probabilidades y los cuatro datos al percentil).
35. **Portapapeles (RF-25).** «Copy Data» en el menú contextual y en la barra de la ventana de la gráfica: texto separado
    por tabuladores, ordenado de menor a mayor en histogramas y acumuladas (ayuda «Copy Data to Clipboard»); en una
    dispersión, los pares (x, y) en el orden de las muestras.
36. **API (RF-27).** `probabilistic_get` (configuración, variables con su nombre, dato, media y distribución, y el estado
    del resultado), `probabilistic_set` (tipo, método, muestras, semilla, casillas y variables de bulones, gunita y
    tensiones; un paso «Probabilistic settings»), `probability_view(datum, percentile)`, `probabilistic_values(datum,
    segments | end, bins, fit)`, `probabilistic_scatter(x, y, segments | end)`, `probabilistic_nearest(datum, value,
    segments | end | y, y_value)`, `probabilistic_sample(sample)`, `probabilistic_model(sample)` (abre un proyecto) y
    `probabilistic_export(path, what, datum, percentile)`. Las distribuciones de juntas, con `joints_set` (y
    `input_data_set`); la K al importar, con `joints_import(fisher=True)`.

**Otras**

37. **Unidades.** Las distribuciones se guardan en unidades internas (kPa, kN, m, kN/m³, grados) y se muestran en las del
    proyecto (la desviación y los límites como incrementos: en la escala del dato, sin desplazamiento).
38. **Avisos del resultado.** El resultado lleva sus notas: muestras con error de cálculo, Fisher con σ > 40°, más de
    20 000 muestras, y que la semilla aleatoria usó la que dice.
39. **La vista de probabilidad sin resultado.** En el selector, gris con su motivo («Compute the probabilistic analysis
    first» o «The analysis is deterministic»), como las demás vistas que necesitan un cálculo (spec 011).
40. **Anomalía de la referencia (regla 6): el fichero del Tutorial 07 guarda «fisher k val: 70» con «fisher stdv: 7».**
    K = (81/7)² = 133,9; 70 es el valor que queda de antes («fisher option: 0» elige la desviación). Se valida con la
    desviación, que es la que el tutorial escribe.

**Corrección del 2026-12-12 (aviso de OGR-CoreBlock, `v0.1.5`)**

41. **Un rango que no se puede partir (RF-20).** El `histogram` de la `v0.1.5` da `valid` en falso y los bordes en NaN
    (`HISTOGRAM_RANGE_INVALID`) cuando el rango de los valores no se puede partir en los intervalos pedidos: valores de
    1e16 o más, o un rango que desborda. Antes, `histogram_data` daba esos bordes NaN, cuentas y roturas a cero y, con
    ajuste, la curva en NaN, sin avisar (con el NumPy del `.venv`, `np.histogram` con bordes NaN no lanza: devuelve
    ceros). Ahora no hay barras (`edges`, `counts`, `failed` y `curve` vacíos, como sin valores) y el resultado lleva la
    nota «The range of the values cannot be divided into intervals: no histogram is drawn», que la ventana escribe al
    pie. Las estadísticas y la acumulada se dan igual: no dependen de los intervalos. El ajuste no (`fit` vacío): se
    dibuja sobre las barras (RF-21) y, además, `best_fit` de la `v0.1.5` lanza `ValueError: All-NaN slice encountered`
    con un rango que desborda (`[-1,5e308, 1,5e308, 0]`), **anomalía de OGR-CoreBlock** (regla 6) que se le avisa en la
    respuesta a su aviso, sin tocar su código. Descartado: lanzar un error, que quitaría también las estadísticas y la
    acumulada, que sí valen.
42. **Una variable constante no tiene ajuste (RF-21).** Con valores iguales salvo en la última cifra (dos cuñas que
    empatan a 1e-15, caso del aviso: 0,7002075382097 y 0,7002075382097 + 2e-16), `best_fit` de OGR-CoreBlock da
    «normal» con una desviación de 1e-16 y la curva sale toda a 0; con valores exactamente iguales da «Ninguna» y el pie
    escribía «FIT: None mean=… s.d.=0…». El núcleo deja al programa decidir qué es constante a efectos de la gráfica.
    Ahora, si el mayor y el menor de los valores finitos difieren en no más de 1e-12 · max(|mín|, |máx|, 1), la variable
    es constante: no se ajusta (`fit` es «none» con la media y sin dispersión, sin curva) y, si se pidió el ajuste, el
    resultado lleva la nota «All the values are equal: no distribution is fitted», que la ventana escribe al pie en
    lugar de la línea «FIT». Es la regla de OGR SupraBlock (su spec 014, RF-8, `_equal` de `api/ops/charts.py`), con
    el mismo texto, para que los dos programas digan lo mismo. 1e-12 relativo queda muy por encima del ruido de redondeo
    (≈ 1e-16 relativo) y muy por debajo de cualquier dispersión con sentido en presiones, profundidades, pesos o FS.
    Un caso real: con solo variables de resistencia aleatorias, la profundidad y el peso de un tramo son los mismos en
    todas las muestras. Descartado: una tolerancia absoluta, que no sirve a la vez para FS (≈ 1) y para pesos en kN.
43. **Las casillas de la ventana de la gráfica en español (regla 2).** «Input Distribution», «Markers» y «Sampler» no
    tenían español: el texto llegaba a `tr()` por una variable (`tr(texts[name])`) y el test de las claves solo ve los
    literales y las tablas que declara. Las casillas pasan a una tabla del módulo (`OPTION_TEXTS` de `gui/charts.py`)
    que el test declara, como las demás de la ventana, y tienen su español: «Distribución de entrada», «Marcadores» y
    «Lector» (el nombre del lector en la decisión 30). Hallado al validar la corrección; la propietaria pidió
    corregirlo el 2026-12-12.

## Decisiones del cambio del 2026-12-17 (OGR-CoreBlock `v0.1.9`, spec 018)

44. **Los procesos del grupo terminan con el programa.** Con el arranque «spawn», los procesos de un
    `ProcessPoolExecutor` sobrevivían a un programa que terminaba de golpe (matado por el sistema, abortado por Qt) y se
    quedaban esperando trabajo para siempre (R01-36 de OGR SupraBlock). OGR-CoreBlock `v0.1.9` trae
    `ogr_coreblock.processes.watch_parent`: el inicializador del grupo (`_start_worker`) la llama **lo primero**, antes
    de leer el proyecto, porque un proceso que aún no la ha instalado no está vigilado. Mientras el programa vive no
    cambia nada; el cierre ordenado y la cancelación siguen como estaban. Lo prueba `test_parent_watch.py` (el vigilante
    lo prueba el núcleo). Descartado: pasarla como `initializer` del grupo, porque el nuestro ya lo es y lee el
    proyecto.

## Decisiones del cambio del 2026-12-18 (R01-30 de la Revisión 01)

45. **Un grupo de procesos que no se bloquea** (`core/processes.py`, común con el barrido de la spec 013). Un cálculo
    del Tutorial 14 de la referencia se quedó parado para siempre, sin error ni CPU, y «Cancelar» no lo despertaba.
    Causa, leída en CPython 3.12 y medida: con «spawn», en Windows el padre escribe el arranque de cada proceso por una
    tubería anónima de 4096 bytes; el hijo lee la primera parte, importa el módulo principal y solo después lee el
    objeto del proceso; y el padre conserva abierto el extremo de lectura (bpo-33929). Ese objeto llevaba en los
    `initargs` el proyecto escrito (5068 bytes en el tutorial pequeño de los tests, decenas de kB con cientos de
    vértices): un hijo que moría al importar (`MemoryError`) dejaba al padre escribiendo a nadie dentro de `submit`, con
    el cerrojo del grupo cogido. Y la memoria se la comía el propio programa: `OMP_NUM_THREADS` se ponía en el hijo
    después de importar NumPy, sin efecto, y cada proceso reservaba sitio para 32 hilos de BLAS (1,56 GB cada uno,
    48 GB con 31). Lo que se exige (RF-1 a RF-7 del R01-30):
    1. **Un hilo de BLAS** (`OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS` a 1) en el entorno mientras se
       crean los procesos, que lo heredan, y como estaba después: el BLAS de este proceso ya está cargado y no lo vuelve
       a leer. Como `one_blas_thread` de OGR FEM2D. El hijo lo pone otra vez lo primero.
    2. **Solo los procesos que caben en la memoria libre** (la menor entre la física y la virtual libres de Windows, o
       `MemAvailable` en Linux; sin dato, sin límite), dejando 1 GiB o el 20 % de la libre, lo que sea más, a
       300 MiB por proceso (medido con un hilo: ~0,1 GB reservados y 0,15 GB en uso); otra vez antes de cada proceso.
       Si no caben dos, no hay grupo. Es la regla de `ogr_core.processes.workers_for_memory`, sin depender de `ogr-core`.
    3. **Un proceso que falla devuelve su trabajo**: el que no arranca, muere, o no devuelve su bloque a tiempo (20
       veces lo esperado, 4 veces la primera muestra, y no menos de 30 s; arrancar, 90 s; una creación, 30 s) se termina
       y su bloque vuelve a la cola; el grupo sigue con los demás. Un bloque perdido dos veces, o que da error en el
       hijo, se calcula en este proceso. Sin procesos vivos, el resto se calcula aquí. Descartado: abandonar el grupo
       entero al primer fallo, que con poca memoria hacía el cálculo hasta treinta veces más lento.
    4. **«Cancelar» en < 5 s**, también mientras se crean los procesos: los crea un hilo aparte, el bucle de espera mira
       «Cancelar» cada 0,2 s, y una creación parada se abandona y su hilo se despierta (`CancelSynchronousIo`).
    5. **Este proceso solo lo dice mientras calcula**, en la ventana de progreso: «Calculando solo en este proceso
       (motivo): quedan unos N s / min», con el tiempo de las muestras que faltan por lo que tardó cada una aquí, cada
       segundo como mucho. El motor lo dice por `notice` del anfitrión del cálculo (`notices_to`, como `cancelled` y
       `progress`); la ventana lo escribe en una línea propia bajo la barra del diálogo de OGR-GUI
       (`gui/calculation_notice.py`), porque su «fase» solo admite textos fijos. Si OGR-GUI llega a tener un texto libre
       en su diálogo, esa línea pasa a ser suya (blanda). **Cambio del 2026-12-24** (R02-12): quien pasa el mensaje a la
       ventana se crea en el hilo de la ventana, antes de lanzar el cálculo (`run_noticed`); creado en el del cálculo,
       escribía en el diálogo desde allí y la ventana dejaba de responder para siempre. El resultado lo dice además en sus notas: procesos perdidos y
       por qué, el grupo que no pudo seguir y por qué, y menos procesos de los pedidos por la memoria. Las notas viejas
       (`probabilistic.serial`) siguen en el catálogo: los proyectos guardados las llevan.
    6. **Al acabar**, cada proceso recibe la orden de terminar y el que siga vivo a los 2 s se termina; el resultado ya
       está guardado.
    7. **El proyecto no viaja en el objeto del proceso**: lleva solo su tubería y los nombres de dos funciones (lo
       escrito al crear un proceso son 1339 + 553 bytes y nunca espera); el proyecto va por la tubería propia del proceso
       cuando dice que puede leerlo, y el hijo importa el motor después de `watch_parent`.

    Descartado: seguir con `ProcessPoolExecutor` y un vigilante, porque un fallo de un proceso rompe el grupo entero y
    una creación parada deja cogido el cerrojo que también piden `shutdown` y el hilo de gestión del grupo (colgaría
    además la salida del programa). La API, el MCP y el formato `.ogrib` no cambian.

## Decisiones del cambio (2) del 2026-12-18 (R01-02 de la Revisión 01)

46. **La mayor cuña escalada de cada tramo** (`scaling.place`, `compute_wedges(positions=True)`; sustituye a la
    decisión 20 con la casilla marcada). Con juntas de persistencia o traza limitada, la cuña escalada es más pequeña que
    la pared y puede estar en cualquier sitio de ella; contarla solo donde su volumen es máximo dejaba los demás tramos
    casi sin cuñas: en el tutorial de combinaciones avanzadas de la referencia, presión máxima en el hastial izquierdo 23
    kPa frente a 75, y probabilidad de rotura del techo 0,27 a 0,75 frente a 1; en el de sostenimiento probabilístico,
    presión máxima media por muestra un 20 % menor y un 1 % de muestras con una cuña suelta entre bulones frente a un 35 %.
    Del lado inseguro. Lo que se exige:
    1. **«Se apoya en el tramo»** como en el determinista (005, RF-20): la región de la cuña tiene un lado sobre él, por
       corto que sea. Es la regla de la referencia, hallada por comparación en la revisión (30 centros a distancias
       iguales, k/29, a lo largo de la cara de la cuña sin escalar; en cada uno la mayor cuña que cumple los límites;
       cada tramo, la mayor de las que lo tocan, aunque sea por un extremo): predice 44 de 45 pesos por tramo de tres
       variantes de su tutorial de escalado a menos del 1,1 % (`_reference.POSITION_PERSISTENCE_WEIGHTS`).
    2. **La familia de cuñas**: las de centro c en la cara de la cuña mayor, cada una con el mayor factor que cumple los
       límites (decisión 4 de la 010). Bastan: todo vértice q dentro de la cuña mayor está en un rayo de su vértice p a
       un centro c; en un rayo las cuñas están encajadas (el cono en q = c + s (p − c) está dentro del de un s mayor) y
       toda medida que se limita crece al encajar, así que la mayor que cumple y se apoya en un tramo es la mayor de su
       rayo (teoría de bloques: la cuña como traslación del cono de juntas, Goodman y Shi 1985, cap. 8).
    3. **La búsqueda en continuo**: los 30 centros k/29 (nunca menos que la mayor de ellos); las cuñas con un extremo de
       la huella en cada vértice de la sección dentro de la cara (un poco dentro del tramo siguiente, 1e-7 de la cara),
       cada una la mayor de una recta de vértices encajados (la recta del vértice por un lado del cono): ahí empieza o
       deja de tocarse un tramo, y ahí tiene sus picos el volumen a lo largo de la cara; un afinado alrededor del mejor
       centro de cada tramo; y la cuña del determinista. Con los 30 centros solos el tramo 4 de la variante de 3 m da
       14,6 kN donde cabe una de 24,1 en el borde. Descartado: una rejilla densa fija (no contiene los 30 y puede quedar
       por debajo) y bisecar cada cambio de tramo (≥ 10 pasos para llegar a lo que da la recta del vértice en uno).
    4. **La medida de la búsqueda se queda corta a ratos** (hallado al implementar, regla 6): la persistencia que mide
       `_Curved` (el bloque de OGR-CoreBlock con los semiespacios movidos sobre las partes convexas de la cuña mayor)
       sale hasta un 0,3 % menor que la de la región dada en tramos enteros de posiciones, hasta que un extremo de la
       huella pasa un vértice de la sección, y deja pasar cuñas que en la región dada superan su límite (en la variante
       de 3 m, centro 0,275: 2,9987 frente a 3,0046 m con s = 0,5005; iguales desde s = 0,5010). Afecta también a la
       búsqueda del determinista de la 010, que `_Exact` corrige al final. Por eso las candidatas de cada tramo se miden
       otra vez sobre la cuña dada (`_Exact`), de la mayor a la menor por lo que pueden llegar a medir, hasta que
       ninguna puede ser mayor; se queda la mayor que sigue apoyándose en el tramo. Dos a menos de 1e-4 de volumen son
       iguales: se queda la de huella más centrada en el tramo.
    5. **Una cara plana de varios tramos alineados**: todas las posiciones dan la misma cuña (homotecia sobre un punto de
       una cara recta); cada tramo, la centrada en él sin salirse de la cara. De un tramo, la del determinista.
    6. **El dato del tramo** (decisión 21): de cada código, su cuña colocada en el tramo; luego el máximo de presión,
       profundidad y peso y el mínimo de FS entre los códigos. Las colocadas van en el mismo lote de equilibrio que las
       demás (agua, tensiones in situ, sostenimiento con los bulones que las cruzan con el desfase de la muestra,
       filtros) y se recortan con las superficies como la del determinista; cuentan en los tramos para los que se
       eligieron en los que aún se apoyan. Los datos de bulones del resultado son los de las cuñas del determinista.
    7. **El determinista no cambia**: `compute_wedges(project)` da lo mismo; las colocadas (`WedgeSet.positions`, con
       `placed_on`) se piden con `positions=True` y no entran en `data()` (el formato `.ogrib` no cambia). Las cuñas de
       frente no cambian (no tienen tramos). Sin la casilla, como hasta ahora.
    8. **Elegir un tramo** (RF-16): `probabilistic_sample` admite `segment`; con la casilla, cada cuña escalada que tiene
       una colocada en ese tramo se enseña allí (`wedges_on_segment`). La ventana le pasa el tramo elegido en la vista de
       probabilidad; un doble clic en una gráfica no tiene tramo y enseña las del determinista.
    9. **El diálogo** («Sampling»): bajo la casilla, una línea (y su *tooltip*): «Marcada, cada tramo toma la más
       desfavorable de las cuñas escaladas que pueden apoyarse en él, estén donde estén; sin marcar, cada cuña escalada
       cuenta en todos los tramos de la cuña sin escalar.» (texto del punto 14) Se quita «más conservador»: sin marcar es lo prudente solo sin bulones. El catálogo de la API, igual.
    10. **Los resultados guardados antes** con la casilla quedan desfasados: la huella del probabilístico lleva la regla de
        colocación (`analysis.PLACEMENT`) con la casilla marcada; sin ella no cambia.
    11. **Tiempo** (R01-13, blanda): la búsqueda añade filas de `block` de OGR-CoreBlock; cada etapa va en una llamada. En
        un proceso, de 1,0 a 1,7 s por muestra en el tutorial de sostenimiento probabilístico y de 1,4 a 2,3 s en el de
        combinaciones avanzadas (equipo cargado por otras sesiones). Lo baja la vectorización de `block` que pide R01-13.
    12. **La cuña del determinista** sigue saliendo de sus 13 centros (R01-36, blanda): si en un tramo esta búsqueda halla
        una mayor, se queda con ella (es la mayor que se apoya en ese tramo). Desde el cambio del 2026-12-18 de la 010
        (decisión 31, R01-36) la del determinista es la mayor de verdad (sus cuñas de los vértices son las de este punto,
        en una clase común), y sigue siendo una de las posiciones; las cuñas de cada muestra con escalado tardan más en
        la misma proporción que el determinista.
    13. **Validación** (en la carpeta de la revisión): con solo los 30 centros, el tutorial de sostenimiento
        probabilístico de la referencia sale como ella (media de la presión máxima por muestra a 1,1 errores típicos y
        un 35,0 % de muestras con FS 0 frente a un 35,4 %); en continuo, un 4,5 % más de presión media y un 31,9 % de FS
        0, del lado seguro: halla cuñas mayores que los 30 centros no ven. El dato de un tramo es el de la mayor cuña por
        volumen (RF-12): en un 14 % de las muestras de ese tutorial la presión máxima sale menor en continuo, porque la
        cuña mayor del tramo está cruzada por bulones (anotado para la revisión de la propietaria).
    14. **El dato más desfavorable de las posiciones** (decisión de la propietaria, el mismo día: «lo que tenga más rigor
        geotécnico en pro de la seguridad»; sustituye a los puntos 4 a 6 y 8 en lo que da el tramo). Al validar salió
        que, con el dato de la mayor cuña por volumen, en un 14 % de las muestras del tutorial de sostenimiento
        probabilístico la presión máxima de un tramo salía menor que con los 30 centros (la mayor cuña, cruzada por
        bulones; una menor en otra posición, no). Ahora cada posición buscada (los 30 centros, las rectas de los
        vértices, sin podar ninguna, el afinado y la del determinista) da la mayor cuña que cumple los límites ahí,
        medida sobre la cuña dada, y cuenta con su equilibrio completo en todos los tramos en que se apoya; el tramo
        toma, como la decisión 21, la presión, profundidad y peso máximos y el FS mínimo. No se toman cuñas menores que
        la mayor de su posición (una diminuta cabe siempre entre bulones). En una cara plana, si actúan sostenimiento,
        agua o tensiones (que cambian con el sitio), también los 30 centros a lo largo de la cara. Elegir un tramo
        enseña, de cada cuña escalada, la colocada que da el dato de la vista (`wedges_on_segment(datum)`,
        `probabilistic_sample(datum)`). `PLACEMENT` pasa a 2. Validado: en el tutorial de combinaciones avanzadas sale
        igual que con la regla anterior y que la referencia (17,32 frente a 17,33 kPa de media, 75 % de FS 0,
        probabilidad 1 en el techo y el hastial izquierdo); en el de sostenimiento probabilístico (3000 muestras), 7,57
        kPa de presión máxima media por muestra (+21 % sobre la referencia) y un 53,7 % de muestras con FS 0 (35,4 % en
        la referencia): del lado seguro, por elección de la propietaria. El tiempo por muestra sube (en un proceso, de
        1,0 a 3,9 s en el primero y de 1,4 a 3,7 s en el segundo): lo baja R01-13.

## Decisiones del cambio del 2026-12-20 (R01-33 de la Revisión 01)

47. **La K de Fisher al importar, desde la ventana** (RF-4; completa la decisión 8). La API ya la importaba
    (`joints_import(fisher=True)`), pero el diálogo «Import Joints...» de la spec 004 no la pedía ni la enseñaba: con el
    archivo de juntas del tutorial de importación de la referencia había que teclear a mano las tres K que su modelo
    guarda. Lo que se hace:
    1. **La casilla** «Fisher K of the sets» en el grupo «Import», bajo «Weighted (Terzaghi)», **marcada por defecto**;
       se puede usar con «Sets» elegido y alguna familia con K; si no, gris con su motivo («Only the sets bring it:
       choose Sets», «No set of the file has a Fisher K»). El resumen da la K de cada familia con plano medio, con dos
       decimales, o «no Fisher K»; con «Weighted», la ponderada (pesos de Terzaghi normalizados a N, Diederichs 1990).
       Descartado: importarla siempre (no se podría evitar) y un paso aparte después de importar.
    2. **La tabla pasa a Fisher con K solo si alguna junta importada trae K** (`imported_joints`): con solo planos o
       familias sin K se queda como estaba. Antes pasaba igualmente y convertía las σ: cambiaba la tabla sin traer nada.
    3. **También en el determinista**: la K se guarda como dispersión de la junta, que no entra en la huella del modelo
       (decisión 33): ningún resultado queda desfasado y está al pasar a probabilístico. La referencia ofrece su casilla
       solo en el probabilístico; aquí no, para no tener que importar otra vez al cambiar.
    4. **Añadir con K a una tabla con otra estadística** (la estadística es de toda la tabla, decisión 7): pasa a Fisher
       igualmente; si estaba en «buzamiento y dirección» con distribuciones, se guardan pero dejan de actuar; si estaba
       sin estadística con dispersiones guardadas, empiezan a actuar. El diálogo lo dice en una línea antes de importar
       y `joints_import` lo devuelve en `notes` (`fisher_note`, mensajes `import.fisher_stops` e
       `import.fisher_starts`). Con σ no se dice nada: K = (81/σ)² es la misma distribución (Butler 1992). Descartado:
       dejar la tabla como estaba (la K no actuaría) y negarse. La descripción de la herramienta `joints_import` del
       servidor MCP cambia con ella (`test_automation_adoption.py`, `LATER`).
    5. **Una familia de un polo o de polos iguales** no tiene K (K = (N − 1)/(N − R), Fisher 1953: N = 1 no la define y
       R = N la hace infinita): su junta queda fija, como los planos sueltos y los del usuario.
    6. **Validación**: el archivo de juntas del tutorial de importación de los ejemplos privados, importado desde la
       ventana con las opciones por defecto, da las K que guarda el modelo del tutorial de la referencia (78.0566,
       50.7021 y 68.3342, a cuatro decimales; `_reference.IMPORT_TUTORIAL_FISHER_K`) a 1e-4 (medido 2,7e-5); el test se
       salta sin los ejemplos privados.

## Decisiones del cambio (2) del 2026-12-20 (R01-13 de la Revisión 01)

48. **Menos llamadas al núcleo por muestra, el mismo resultado** (RNF de rendimiento; RF-9). Con la decisión 46, una
    muestra con escalado según la posición construye cientos de cuñas, cada una con su llamada a `geometry.block` de
    OGR-CoreBlock, que cuesta ~2,6 ms fijos y 0,08 ms por fila más (medido con la cuña de techo del tutorial de
    sostenimiento probabilístico de la referencia). En un proceso, una muestra de ese tutorial tardaba 3,9 s, la del
    tutorial de combinaciones avanzadas 4,1 s y la del de importación de juntas (85 tramos) 19,1 s. Lo que se hace:
    1. **El mismo resultado, salvo el redondeo.** El núcleo calcula cada fila de un lote por su cuenta, pero sus sumas
       cambian la última cifra con el tamaño del lote (una misma cuña sola y repetida 2 o 9 veces: otra última cifra del
       área de una cara en 60 de 210 casos). Lo que junta cuñas en una llamada da cada número a 1e-9 relativo (1e-12
       absoluto) y lo mismo en todo lo que se decide; lo que solo evita repetir una llamada da lo mismo bit a bit.
       Comprobado con el resultado completo de antes y después (el probabilístico de cuatro tutoriales con semilla fija
       y las cuñas con sus posiciones de 25 proyectos). Descartado: menos centros o tolerancias más gruesas, que
       cambiarían las cuñas de las decisiones 46 y de la 31 de la spec 010.
    2. **Varias cuñas en una llamada** (`solid.measures_many`): las de la misma disposición (tipos y partes) y tolerancia
       van juntas; cada una sale con las formas que tendría sola; las que no se miden enteras con la tolerancia por
       defecto se miden otra vez con la fina, juntas también, y lo que sigue (dejar fuera una parte fina: spec 005,
       decisión 17) va de una en una.
    3. **`place` mide sus cuñas en dos pasadas** (`scaling._exact_all`): todas las cuñas dadas en los factores de la
       búsqueda en lote; después, para las que no quedan en su límite, los tres pasos de margen de todas a la vez; luego
       cada una decide como antes, en el mismo orden, y `refine` sigue de una en una. `_Exact` guarda la región y la
       medida de cada factor: lo que antes se medía dos veces se mide una.
    4. **La búsqueda sin las partes que ninguna cuña de la llamada alcanza** (`_Curved.layout`). La cuña escalada es
       la homotecia de la mayor respecto a su centro: su región es el cono de vértice q = c + s (p − c) con los mismos
       lados; una parte convexa de la mayor cuyo triángulo queda fuera de ese cono (más allá de un lado por más que el
       redondeo, en sus tres vértices) está vacía, y el núcleo da el mismo bloque sin ella. Prueba conservadora: una
       parte que se queda de más es lo de antes.
    5. **El primer corte de un rayo con la sección de una vez** (`perimeter._first_hit`): todos los lados a la vez,
       con las mismas operaciones de cada lado y el primer lado de menor t; bit a bit.
    6. **El sostenimiento usa el bloque ya medido** (`Measures.core`, leído por `wedge_loads` cuando la cuña es la misma
       que se midió).
    7. **Las muestras sin las caras de las vistas** (`compute_wedges(faces=False)`): el resultado no las guarda.
    8. **Bloques del grupo de ~1 s de muestras** (`engine.block_size`: entre 1 y 4, por lo que tardó la primera): con
       muestras de segundos, los bloques de 4 dejaban casi todos los procesos parados mientras acababan los últimos.
       El límite de tiempo de un bloque (decisión 45) se calcula con ese tamaño. Los bloques vuelven a su sitio (decisión
       16): no cambia el resultado.
    9. **Cuánto falta** (RF-9: el progreso): mientras el grupo calcula, la línea del aviso del diálogo de progreso
       (decisión 45) dice «About N s left» / «About N min left», con las muestras que faltan por lo que tardaron las
       hechas desde el primer bloque (el arranque de los procesos no cuenta), una vez por segundo como mucho, desde el
       segundo bloque (`processes.Remaining`). Cuando sigue este proceso solo, manda el aviso de la decisión 45.
    10. **Lo que queda es del núcleo**: el coste fijo de cada llamada. Se le pide (blanda,
       `Block/Promps/2026_12_20_infrablock_pide_coreblock_block_mas_barato.md`), con el aviso de la última cifra del
       lote (su spec 004, RF-23, promete los mismos números). Descartado aquí: hacer a la vez las búsquedas de
       `scale_perimeter` y de `place` de un código (estimado ~15 % más, reescribiendo como generadores las búsquedas de la
       decisión 46 y de la 31 de la spec 010) y dejar vivos los procesos entre cálculos (4,6 GB ocupados para ahorrar los
       3,7 s del arranque).
    11. **Validación**: véase «Cambio (2) del 2026-12-20» en `tasks.md`.

## Decisiones del cambio del 2026-12-21 (R01-25 de la Revisión 01)

49. **El desfase aleatorio: comprobado, y lo que deja sin probar desmarcado** (RF-7; completa la decisión 13). La
    revisión atribuyó primero al desfase la diferencia del tutorial de sostenimiento probabilístico de la referencia; era
    la colocación de la cuña (decisión 46). Lo que se hace:
    1. **El desfase no cambia**: una variable uniforme por malla de perímetro en [0, su separación fuera del plano]. Se
       comprueba con las tres corridas de ese tutorial que guarda la referencia con la misma semilla (posición y
       desfase, solo desfase, solo posición): las mismas entradas de cada muestra (persistencias y desfase) en este
       programa, con la regla de colocación de la referencia (los 30 centros fijos y, en cada tramo, el dato de la mayor
       cuña que se apoya en él, calculada fuera del programa con las colocadas de `compute_wedges(positions=True)`) y con
       la entregada (decisión 46, punto 14). La validación anterior de la revisión («FS 0 entre el 30 y el 40 %») era
       para la regla de la referencia; con la más desfavorable sale más, del lado seguro, y se reescribe así: con la regla
       de la referencia, el porcentaje de FS 0 a ±1 punto y la media de la presión máxima a menos de 3 errores típicos
       de la diferencia muestra a muestra (o cada diferencia explicada); con la entregada, nunca menos.
    2. **La línea bajo la casilla** «Use Random Bolt Offset» del diálogo de bulones, en el color de aviso (lo que no está
       del lado de la seguridad se avisa: guía de interfaz), **mientras esté desmarcada y el proyecto tenga mallas de
       perímetro**, las únicas que se desfasan: «Unticked, every sample leaves the perimeter patterns where they are
       along the tunnel: the result does not show that they hold the small wedges that may fall between their bolts.»
       Sin mallas de perímetro (solo bulones sueltos o mallas de frente) no sale: la casilla no movería nada. Se mira al
       abrir el diálogo, al cambiar la casilla y cada vez que vuelve a ser la ventana activa (no es modal). Se dice qué
       queda sin probar, sin mandar marcarla. Descartado: el *tooltip* (no se lee sin el ratón) y una línea siempre
       visible (falsa sin mallas de perímetro).
    3. **La API** dice lo mismo en la descripción de `random_bolt_offset` de `probabilistic_set`, para quien la usa sin
       ventana; el test de contrato del servidor MCP admite ese texto (`test_automation_adoption.py`, `_as_before`).
    4. **Nada numérico cambia**: ni el cálculo, ni la huella, ni el formato.
    5. **Fuera** (para la propietaria): decirlo también en las notas del resultado, que vería quien no abre el diálogo
       de bulones (la casilla está desmarcada por defecto).
    6. **Validación**: véase «Cambio del 2026-12-21» en `tasks.md`.

## Decisión del cambio del 2026-12-22 (R01-11 de la Revisión 01)

50. **El motivo que guarda su sitio (RF-2, B6).** En «Project Settings», el motivo de «Sampling» y «Random Numbers» («The
    analysis is deterministic…») se escondía al elegir «Probabilistic» y los campos subían una línea (20 px), y bajaban
    al volver. Ahora el motivo conserva su texto y su alto escondido (`setRetainSizeWhenHidden`): los campos están en
    el mismo sitio en los dos tipos. La fila «Statistics» de la tabla de orientaciones de juntas, que aparece entre un
    proyecto determinista y uno probabilístico (no con el diálogo abierto), es de OGR-CoreBlock: se le pide que la deje
    en su sitio, gris con su motivo (petición blanda del 2026-12-22). Descartado: un hueco propio encima de la tabla
    (vacío en el determinista).

## Decisiones del cambio del 2026-12-23 (R01-12 de la Revisión 01)

51. **Los extremos de un tramo (RF-20).** Se escriben en la unidad de longitud del proyecto (iban siempre en metros) y con
    los menos decimales, los mismos en toda la lista, que distinguen los dos extremos de cada tramo: sin decimales, 43 de
    los 85 tramos del tutorial de importación de juntas de la referencia tenían los dos iguales. Los tramos seguidos de una
    gráfica se nombran como un intervalo («5–16»).
52. **Recuentos o proporciones (RF-21).** El eje decía «Relative Frequency» y las barras eran recuentos. Siguen siéndolo
    por defecto, con «Frequency»; la casilla «Relative Frequency» divide las barras, las roturas y la curva por las
    muestras dibujadas, y las barras suman 1. Descartada la densidad (la barra por su anchura suma 1): su altura depende
    de la unidad.
53. **Marcar tramos en la vista (RF-16).** Arrastrar marca los tramos entre el primero y el del puntero por el lado más
    corto desde la posición anterior, y volver atrás los quita; con Ctrl se suman a los marcados. El botón derecho da las
    tres gráficas y las opciones de la vista, las mismas órdenes de los menús. Con varios tramos, la muestra elegida es la
    del peor valor (era la del número más alto), y con más de tres el panel da los datos de ese. El diálogo de los
    parámetros dice cómo se marcan. Descartado: un rectángulo, que cogería tramos del otro lado de la sección.
54. **Una etiqueta por grupo (RF-14).** Los tramos seguidos (también del último al primero) cuyo valor se lee igual llevan
    una sola, en el tramo donde está la mitad de su longitud; la que taparía a otra se aleja a lo largo de su barra. En el
    tutorial de importación de juntas, de 85 etiquetas a 18, y ninguna tapa a otra.

## Dudas abiertas

Ninguna. Las decisiones marcadas **[SIN FUENTE]** (7, 11, 20, 28) y las anomalías de la referencia (19, 40) quedan para la
revisión de la propietaria.
