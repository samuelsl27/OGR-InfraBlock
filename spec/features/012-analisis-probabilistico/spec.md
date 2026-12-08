# Spec 012 — Análisis probabilístico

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

Fase 6 del roadmap de Block (`../../00_ROADMAP.md` desde la carpeta del
repositorio; no se versiona).

| Dependencia | Dónde | Tipo | Hecha cuando |
|---|---|---|---|
| C-010 Distribuciones, muestreo y resultados probabilísticos | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.3.0` o posterior |
| C-016c Editores comunes (parte c: distribuciones y normas) | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (su parte c: distribuciones y normas) (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.3.0` o posterior |
| I-005 Cuñas de perímetro y de frente | este repositorio | **dura** | `005-cunas-de-perimetro-y-de-frente` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-011 Vistas | este repositorio | **dura** | `011-vistas` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| C-011 Importación de juntas | OGR-CoreBlock | blanda | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.3.0` o posterior |

La necesitan (dependencia dura): ninguna todavía.

Última reevaluación: ninguna todavía (se hace con `/sdd-clarify` antes del plan,
y otra vez si cambia alguna dependencia).

## Contexto y objetivo

Las orientaciones de las familias, su resistencia, su continuidad y la capacidad del sostenimiento
varían; un FS determinista con valores medios no dice cuánto riesgo queda. El programa de referencia
muestrea las variables (Latin Hypercube por defecto, 10 000 muestras, semilla fija 10116), calcula las
cuñas de cada muestra y da los resultados **por tramo del perímetro**: presión de sostenimiento
máxima, profundidad (altura de vértice) y peso máximos, FS mínimo y probabilidad de rotura, a un
**percentil** elegido, dibujados como barras normales al contorno; además, la probabilidad de rotura
de las cuñas de frente, las cuñas medias, histogramas, acumuladas y dispersión por tramo o por cuña de
frente con ajuste de distribución, exportación de los datos y un modelo determinista creado desde una
muestra elegida (análisis de interfaz del programa de referencia, `../Referencias/`, capturas 017,
032–034, 090–099; su ayuda, «Probabilistic Analysis»; Tutoriales 07, 09 y 11). Esta spec define lo
propio de la excavación: qué se muestrea, cómo se reparten los resultados por el perímetro y cómo se
presentan. Las distribuciones, Fisher, Monte Carlo, Latin Hypercube, correlación, la probabilidad de
rotura y el ajuste son de OGR-CoreBlock (spec 010), y el cálculo de cuñas por lotes, de la spec 005.

## Usuarios / actores

- Geotécnico que diseña el sostenimiento con un nivel de confianza (p. ej. percentil 95).
- Revisor que necesita reproducir el resultado exacto.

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

- **RF-1** (ubicuo): EL SISTEMA tendrá el tipo de análisis «Deterministic»/«Determinista» (por
  defecto) o «Probabilistic»/«Probabilístico» en la configuración del proyecto.
- **RF-2** (estado): MIENTRAS el análisis sea probabilístico, EL SISTEMA habilitará el menú
  «Statistics»/«Estadística», el método de muestreo (Latin Hypercube por defecto, o Monte Carlo), el
  número de muestras y la semilla.
- **RF-3** (ubicuo): EL SISTEMA usará una semilla fija por defecto, editable, o una semilla nueva en
  cada cálculo, y escribirá en el informe la semilla usada para poder reproducirlo.

**Variables aleatorias**

- **RF-4** (ubicuo): EL SISTEMA permitirá dar distribución a la orientación de cada junta de la terna,
  por Fisher (K o desviación típica) o por dip y dip direction independientes, con importación de la
  media y K de OGR-CoreBlock (spec 011).
- **RF-5** (ubicuo): EL SISTEMA permitirá dar distribución a φ, cohesión, resistencia a tracción,
  parámetros de Barton-Bandis y de la curva potencial, ondulación, presión de agua y persistencia o
  traza de cada propiedad de junta, con correlación entre pares.
- **RF-6** (ubicuo): EL SISTEMA permitirá dar distribución a las capacidades de tracción, de placa y
  de anclaje de cada propiedad de bulón, a la resistencia, el espesor y el peso de cada gunita, y a
  σ1, σ2, σ3, E y ν de las tensiones in situ (spec 008).
- **RF-7** (opcional): DONDE el usuario marque «Random bolt offset»/«Desfase aleatorio de bulones», EL
  SISTEMA tomará el desfase fuera del plano de cada malla uniforme entre 0 y su separación fuera del
  plano en cada muestra.
- **RF-8** (ubicuo): EL SISTEMA tendrá «Show only used»/«Ver solo las usadas» en cada diálogo de
  variables, y no dejará añadir una variable de algo desactivado (tensiones sin marcar, continuidad
  infinita) sin decir por qué.

**Cálculo**

- **RF-9** (evento): CUANDO el usuario calcule, EL SISTEMA generará las muestras, calculará las cuñas
  de cada una por lotes en segundo plano, con progreso y Cancelar, y dará en el panel el número de
  muestras, de cuñas válidas y de roturas.
- **RF-10** (ubicuo): EL SISTEMA considerará rota una cuña válida de FS menor que el FS de diseño, y
  dará la probabilidad de rotura (roturas / muestras) y la de deslizamiento (roturas / válidas).
- **RF-11** (opcional): DONDE el usuario marque «Compute all joint combinations»/«Calcular todas las
  ternas», EL SISTEMA calculará el número de muestras para cada terna y combinará los resultados.
- **RF-12** (opcional): DONDE el usuario marque «Location dependent scaling»/«Escalado según la
  posición», EL SISTEMA colocará cada cuña escalada sobre los tramos donde puede apoyarse en lugar de
  suponerla en cualquier punto del alcance de la cuña sin escalar.

**Resultados por tramo de perímetro**

- **RF-13** (ubicuo): EL SISTEMA dará, para cada tramo de la sección, sobre todas las muestras, la
  presión de sostenimiento necesaria, la profundidad (altura de vértice) y el peso de las cuñas que se
  apoyan en él, su FS y su probabilidad de rotura.
- **RF-14** (ubicuo): EL SISTEMA tendrá la vista «Probability View»/«Vista de probabilidad»: la
  sección con barras normales a cada tramo, proporcionales al dato elegido (presión máxima,
  profundidad máxima, peso máximo, FS mínimo o probabilidad de rotura) al percentil elegido (100 por
  defecto), con sus valores, y la probabilidad de rotura de cada cuña de frente escrita en la vista.
- **RF-15** (ubicuo): EL SISTEMA tendrá opciones de la vista: valores en todos los tramos o solo
  mínimo y máximo, tamaño de la barra mayor (porcentaje de la extensión o longitud en el modelo),
  dibujo hacia dentro o hacia fuera, relleno, rayado y color.
- **RF-16** (evento): CUANDO el usuario elija un tramo en la vista, EL SISTEMA mostrará en 3D la cuña
  crítica de ese tramo al percentil elegido.

**Cuñas medias, elegidas y modelo determinista**

- **RF-17** (ubicuo): EL SISTEMA mostrará tras el cálculo las cuñas medias (las de los valores
  medios) en las demás vistas, con «Show Mean Wedges»/«Ver cuñas medias» para volver a ellas.
- **RF-18** (evento): CUANDO el usuario haga doble clic en un histograma, una acumulada o una
  dispersión, EL SISTEMA mostrará en todas las vistas la muestra más próxima a ese punto.
- **RF-19** (evento): CUANDO el usuario elija «Create Deterministic Model from Picked»/«Crear modelo
  determinista de la muestra», EL SISTEMA abrirá un proyecto determinista nuevo con los valores de
  esa muestra.

**Gráficos**

- **RF-20** (evento): CUANDO el usuario pida un histograma, EL SISTEMA dará a elegir dato (presión,
  profundidad, peso, FS o cualquier variable de entrada), lugar (un tramo, varios elegidos en la
  vista o una cuña de frente) e intervalos (30 por defecto, de 1 a 50 000), y dibujará media,
  desviación, mínimo y máximo.
- **RF-21** (ubicuo): EL SISTEMA permitirá superponer en un histograma la distribución de entrada (si
  es una variable) o el mejor ajuste por Kolmogorov-Smirnov (si es un resultado, OGR-CoreBlock 010),
  marcadores de valores y las roturas resaltadas.
- **RF-22** (ubicuo): EL SISTEMA tendrá acumuladas y dispersiones entre dos datos con recta de
  regresión, y un selector de tramo en la gráfica para cambiar de tramo sin rehacerla.
- **RF-23** (ubicuo): EL SISTEMA excluirá de medias, desviaciones y ajustes las cuñas infinitamente
  estables y las no válidas, y dirá cuántas excluyó.

**Exportación**

- **RF-24** (ubicuo): EL SISTEMA exportará a CSV y a hoja de cálculo los datos de las muestras
  (entradas y resultados por tramo y por cuña de frente, con terna y submuestra cuando se calculen
  todas) y los valores de la vista de probabilidad por tramo.
- **RF-25** (ubicuo): EL SISTEMA copiará los datos de cualquier gráfica al portapapeles.

## Requisitos no funcionales

- Reproducibilidad: con la misma semilla, método y número de muestras, dos cálculos dan resultados
  idénticos bit a bit, también entre la ventana y la API.
- Validación analítica: con todas las desviaciones nulas, cada muestra coincide con el determinista;
  con solo φ aleatoria en una cuña que desliza sin cohesión, FS = tan φ / tan φ_medio · FS_medio y su
  distribución es la transformada de la de φ (contraste con Kolmogorov-Smirnov, p > 0.05 con 10 000
  muestras).
- Validación con la referencia: Tutorial 07 (1000 muestras), tramo 9 (clave): presión necesaria media
  0.01129 MPa, desviación 0.00356, mínimo 0.00356, máximo 0.02898, ajuste lognormal; como el generador
  de números es otro, se exige la media dentro de ±3 errores típicos y la desviación dentro del 10 %
  [NECESITA ACLARACIÓN: ¿tolerancia aceptada?]. Tutorial 09: presión máxima en el techo 0.045 MPa.
- Rendimiento: 10 000 muestras del Tutorial 07 sin tensiones en menos de 60 s; el progreso se
  actualiza al menos cada segundo y Cancelar detiene en menos de 1 s.
- Calcular no marca el proyecto como modificado (spec 001, RF-20).
- API: variables, cálculo y resultados son operaciones de la API (spec 015). Idiomas EN/ES.

## UX

Guía de interfaz (`spec/constitution/guia-de-interfaz.md`): B5 (probabilidad de rotura y percentil
escritos junto al número), B6 (menú «Estadística» deshabilitado en determinista con su motivo), B11
(las cuñas infinitamente estables no deforman las estadísticas: RF-23), B2 (cálculo en segundo plano
con Cancelar), lo que no se hace (ventanas que no se cierran mientras calcula).

- [ ] La acción está en un menú y en el buscador de órdenes.
- [ ] Lo deshabilitado dice por qué.
- [ ] Cada número lleva su unidad o criterio (percentil, FS de diseño).
- [ ] El cálculo muestra progreso y Cancelar que para de verdad.
- [ ] Las entradas numéricas seleccionan al entrar y validan en línea.
- [ ] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro.

## Casos límite

- Muestras que no forman cuña en un tramo: cuentan como no válidas en ese tramo, no como estables.
- Un tramo en el que nunca se apoya una cuña: barra nula con «—».
- Distribución truncada que deja φ negativa o dip fuera de 0–90°: se rechaza al definirla.
- Fisher con K muy pequeño (orientaciones casi aleatorias): se acepta con aviso.
- 1 muestra; 100 000 muestras (aviso de memoria y tiempo antes de calcular).
- Percentil 0 y 100.

## Fuera de alcance

- Distribuciones, muestreo, correlación y ajuste en sí (OGR-CoreBlock 010).
- Análisis de fiabilidad de primer orden (FORM) o por estimación puntual.
- Probabilidad de rotura por unidad de longitud de túnel.

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Casos analíticos y Tutorial 07 dentro de tolerancia; reproducibilidad comprobada.
- Demostración manual del flujo del Tutorial 07 en los dos idiomas.

## Recibido de la spec 004 (reevaluación del 2026-12-08)

- La importación de juntas de la 004 (`core.joints.importing`, operación `joints_import`) importa las
  orientaciones medias; importar también la dispersión de cada familia (K de Fisher, `set_statistics` de
  OGR-CoreBlock 011) pasa a esta spec (el antiguo RF-28 de la 004), con la columna de Fisher de la tabla
  común (`JointOrientationTable.set_statistics`) y las distribuciones del editor de propiedades
  (`JointPropertiesEditor.set_probabilistic`), que la 004 no guarda todavía en la parte `joints`.
- «Calcular todas las combinaciones» en probabilístico usa la lista de ternas de la 004
  (`combinations.all_combinations`).

## Dudas abiertas

- [NECESITA ACLARACIÓN: número de muestras por defecto (10 000 en la referencia; 1000 en sus
  tutoriales) y semilla por defecto.]
- [NECESITA ACLARACIÓN: ¿se ofrece el generador de números como opción (la referencia ofrece dos) o
  se fija el de OGR-CoreBlock?]
- [NECESITA ACLARACIÓN: el escalado según la posición (RF-12) da resultados menos conservadores; ¿por
  defecto activado, como en la referencia?]
- [NECESITA ACLARACIÓN: ¿se guardan las muestras con el proyecto (spec 001, Dudas)?]
