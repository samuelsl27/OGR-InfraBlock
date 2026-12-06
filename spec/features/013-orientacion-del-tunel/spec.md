# Spec 013 — Orientación del túnel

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
| I-005 Cuñas de perímetro y de frente | este repositorio | **dura** | `005-cunas-de-perimetro-y-de-frente` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-012 Análisis probabilístico | este repositorio | blanda | `012-analisis-probabilistico` está en `spec/completed/` y marcada en el roadmap («Hecho») |

La necesitan (dependencia dura): ninguna todavía.

Última reevaluación: ninguna todavía (se hace con `/sdd-clarify` antes del plan,
y otra vez si cambia alguna dependencia).

## Contexto y objetivo

Cuando el trazado tiene margen, la mejor decisión de sostenimiento es orientar bien la excavación
respecto a las familias de juntas (Hoek y Brown 1980; Hoek, Kaiser y Bawden 1995). El programa de
referencia tiene dos herramientas: el **analizador de orientaciones** («Tunnel Orientation
Analyzer»), que barre trend y plunge del eje (por defecto 0–360° en 36 intervalos y 0–90° en 9) para
la terna actual o todas, y lista las orientaciones y ternas que dan el valor crítico (mínimo o
máximo) de un dato (número de cuñas por modo, FS mínimo, volumen, peso, área, presión máxima para el
FS de diseño); y el **gráfico del eje** («Tunnel Axis Plot»), que dibuja ese dato frente a trend y
plunge como contornos o como barras 3D (o una curva si solo varía uno), con la orientación actual
marcada y arrastrable y datos definidos por el usuario (análisis de interfaz del programa de
referencia, `../Referencias/`, capturas 100–104; su ayuda, «Tunnel Orientation Analyzer» y «Tunnel
Axis Plot»; Tutorial 15). Esta spec define los dos, que son propios de una excavación; usan el
cálculo de cuñas por lotes de la spec 005.

## Usuarios / actores

- Proyectista que elige el trazado de una caverna, una galería o una rampa.
- Geotécnico de minería que estudia un túnel curvo o una rampa en espiral.

## Historias de usuario

- H1: Como proyectista quiero ver de un vistazo qué orientaciones del eje piden menos sostenimiento.
- H2: Como proyectista quiero la lista de las orientaciones y ternas más desfavorables para evitarlas.
- H3: Como geotécnico quiero hacer doble clic en el gráfico y que el modelo pase a esa orientación.
- H4: Como geotécnico quiero dibujar un dato mío, combinación de los del programa.

## Requisitos funcionales (EARS)

**Datos que se barren**

- **RF-1** (ubicuo): EL SISTEMA ofrecerá como dato: número de cuñas que caen, que deslizan por cada
  junta, que deslizan por cada par de juntas, que se levantan y de FS menor que el de diseño; FS
  mínimo; volumen; peso; área expuesta; altura de vértice; y presión máxima para el FS de diseño.
- **RF-2** (ubicuo): EL SISTEMA calculará cada dato sobre la selección de cuñas elegida: todas, de
  perímetro, de frente o una por su nombre, con los filtros de la spec 010.
- **RF-3** (ubicuo): EL SISTEMA definirá el barrido por modo (trend y plunge, solo trend con plunge
  fijo, solo plunge con trend fijo), mínimo, máximo y número de intervalos de cada uno (0–360° en 36
  y 0–90° en 9 por defecto).
- **RF-4** (opcional): DONDE el usuario marque «Consider all joint combinations»/«Todas las ternas»,
  EL SISTEMA calculará cada orientación con cada terna y tomará en cada orientación el valor crítico
  entre ternas, guardando cuál lo da.
- **RF-5** (ubicuo): EL SISTEMA hará cada punto del barrido con el mismo modelo que el cálculo normal
  (sección, superficies, agua, tensiones, sostenimiento, escalado y filtros), de modo que coincida con
  el cálculo determinista en esa orientación.

**Analizador de orientaciones**

- **RF-6** (evento): CUANDO el usuario pulse «Compute critical orientations»/«Calcular orientaciones
  críticas», EL SISTEMA barrerá en segundo plano y listará las orientaciones y ternas que dan el valor
  crítico (mínimo o máximo, a elegir), con columnas terna, juntas, trend, plunge y valor.
- **RF-7** (ubicuo): EL SISTEMA permitirá ordenar la lista, copiarla y exportarla a CSV y a hoja de
  cálculo, y mostrará también las N orientaciones siguientes en valor (10 por defecto).
- **RF-8** (evento): CUANDO el usuario elija una fila y pulse «Use»/«Usar», EL SISTEMA pondrá esa
  orientación y esa terna en el modelo, con deshacer.
- **RF-9** (estado): MIENTRAS el modelo cambie tras calcular, EL SISTEMA marcará la lista como
  desfasada.

**Gráfico del eje**

- **RF-10** (ubicuo): EL SISTEMA tendrá la vista «Tunnel Axis Plot»/«Gráfico del eje» con su
  configuración (la de RF-3 y RF-4) en «Tunnel Axis Plot Settings...»/«Configuración del gráfico del
  eje...» y en su panel.
- **RF-11** (ubicuo): EL SISTEMA dibujará, si varían trend y plunge, contornos del dato sobre el plano
  trend–plunge con leyenda en franja (por defecto para datos reales) o barras 3D (por defecto para
  recuentos), conmutables desde el panel.
- **RF-12** (ubicuo): EL SISTEMA dibujará, si varía uno solo, una curva del dato con un segundo dato
  opcional como tamaño de burbuja.
- **RF-13** (ubicuo): EL SISTEMA marcará la orientación actual del eje en el gráfico (cruz en
  contornos, banderola en barras, punto en curvas) y permitirá arrastrarla.
- **RF-14** (evento): CUANDO el usuario haga doble clic en el gráfico o elija «Go to minimum»/«Ir al
  mínimo» o «Go to maximum»/«Ir al máximo» del menú contextual, EL SISTEMA pondrá esa orientación en
  el modelo y recalculará.
- **RF-15** (evento): CUANDO el usuario pase el ratón por el gráfico, EL SISTEMA dará trend, plunge y
  valor del dato en ese punto.
- **RF-16** (ubicuo): EL SISTEMA dibujará por defecto la presión máxima para el FS de diseño.
- **RF-17** (ubicuo): EL SISTEMA permitirá definir datos de usuario como una expresión con nombre de
  los datos de RF-1 y de los números, operadores y funciones matemáticas elementales, con validación
  en línea, y los añadirá a la lista de datos.
- **RF-18** (ubicuo): EL SISTEMA permitirá superponer en el gráfico los puntos de orientación de un
  trazado real (lista trend, plunge con etiqueta), para un túnel curvo o una rampa.

**Cálculo**

- **RF-19** (ubicuo): EL SISTEMA hará los barridos en segundo plano con progreso y Cancelar, y
  guardará con el proyecto la configuración y el último resultado, marcado como desfasado si el modelo
  cambia.

## Requisitos no funcionales

- Validación: cada punto del barrido es igual (bit a bit) al cálculo determinista con ese eje (RF-5);
  con una sección simétrica respecto a su eje Y y plunge 0, el gráfico es periódico de 180° en trend
  para datos que no distinguen izquierda y derecha (FS mínimo, presión máxima).
- Validación con la referencia: Tutorial 15 (sección del Tutorial 01, cinco juntas, todas las ternas):
  FS mínimo crítico 0 en varias orientaciones; en el gráfico de presión máxima para FS 1, el valor en
  trend 45° plunge 0° es 0.023 MPa y la escala va de 0.015 a 0.375 MPa (capturas 103 y 104), a una
  unidad de la última cifra.
- Rendimiento: el barrido por defecto (37 × 10 orientaciones) con una terna y sin tensiones tarda
  menos de 10 s; con tensiones, el cálculo de la sección se rehace por orientación y se dice al
  empezar el tiempo estimado.
- API: barrido, lista crítica y datos del gráfico son operaciones de la API (spec 015). Idiomas EN/ES.

## UX

Guía de interfaz (`spec/constitution/guia-de-interfaz.md`): B3 (la orientación se cambia también desde
el gráfico: RF-13, RF-14), B5 (el valor crítico destacado con su criterio), B2 (barridos en segundo
plano con Cancelar), B6 (opciones de 3D deshabilitadas si solo varía un ángulo, con su motivo).

- [ ] La acción está en un menú y en el buscador de órdenes.
- [ ] Lo deshabilitado dice por qué.
- [ ] Cada número lleva su unidad o criterio.
- [ ] El cálculo muestra progreso y Cancelar que para de verdad.
- [ ] Las entradas numéricas seleccionan al entrar y validan en línea.
- [ ] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro.

## Casos límite

- Plunge 90°: todos los trend dan el mismo eje; se calcula una vez y se replica.
- Orientaciones en que no se forma ninguna cuña de la selección: valor «—», sin color.
- Intervalos 0 o rango nulo: se rechazan en línea.
- Datos de usuario que dividen por cero en alguna orientación: ese punto vacío y aviso.
- Modo pozo: el barrido de plunge no aplica; solo trend (que orienta la sección).

## Fuera de alcance

- Optimización continua (búsqueda del óptimo fuera de la rejilla).
- Probabilístico en cada orientación.

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Igualdad con el determinista, simetría y Tutorial 15 dentro de tolerancia.
- Demostración manual de analizador y gráfico en los dos idiomas.

## Dudas abiertas

- [NECESITA ACLARACIÓN: el analizador de la referencia no recomienda buscar el mínimo de la presión
  máxima con todas las ternas; ¿se avisa, se impide o se explica?]
- [NECESITA ACLARACIÓN: ¿entra RF-18 (puntos de un trazado real) en la 0.x?]
- [NECESITA ACLARACIÓN: ¿qué funciones admiten los datos de usuario? Debe ser un evaluador seguro, sin
  código arbitrario.]
