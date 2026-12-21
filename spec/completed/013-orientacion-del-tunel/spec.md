# Spec 013 — Orientación del túnel

> Estado: aprobada (2026-12-11) tras la reevaluación. La propietaria pidió reevaluarla contra el código, la
> bibliografía y la documentación, y seguir con plan, tareas e implementación hasta completarla. Las tres dudas
> abiertas se cierran con la evidencia de la referencia en «Decisiones de la reevaluación» (1 a 36), para su revisión.
>
> **Hecha (2026-12-11).** Validada con 950 tests en verde (`tasks.md`, «Validación»); la propietaria dio el OK para
> cerrarla y pasarla a `spec/completed/`.
>
> **Cambio del 2026-12-17** (por el aviso de OGR-CoreBlock de la `v0.1.14`, con lo de la `v0.1.9`): los procesos del
> grupo de cálculo terminan con el programa, termine como termine (decisión 37; tarea T20).
>
> **Cambio del 2026-12-18** (R01-30 de la Revisión 01): el grupo de procesos del barrido es el de la spec 012, que no se
> puede quedar parado para siempre cuando falta memoria (decisión 38; tarea T21).
>
> **Cambio del 2026-12-21** (R01-04 de la Revisión 01): la anomalía 2 (c) no era de la referencia. Las cuñas de menos de
> 1e-4 m³ ya no son válidas (spec 005, decisión 19) y las 14 filas de su captura de la presión mínima son las 14
> primeras de aquí (decisión 39; tarea T22).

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
| I-011 Vistas | este repositorio | **dura** (añadida en la reevaluación: el gráfico del eje es una vista de su selector, con Ctrl+9, que la 011 dejó libre para esta spec —su decisión 2—, y del panel de la vista) | `011-vistas` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-012 Análisis probabilístico | este repositorio | blanda | `012-analisis-probabilistico` está en `spec/completed/` y marcada en el roadmap («Hecho»); de ella se toma el grupo de procesos (su decisión 16) y el análisis largo que solo calcula cuando se pide (su decisión 17) |
| I-006 a I-010 (superficies, agua, tensiones, sostenimiento, escalado y filtros) | este repositorio | blandas | entran por `compute_wedges` (RF-5); las cinco están hechas |
| I-014 Informe, I-015 API y MCP | este repositorio | blandas | la hoja de cálculo (.xlsx) es de la 014 (decisión 27); el servidor MCP expone las operaciones de la API (decisión 29) |

Comprobada el 2026-12-11: I-005, I-006 a I-012 están en `spec/completed/` y el roadmap las marca «Hecho». Esta spec no
pide nada a OGR-CoreBlock: usa la `v0.1.4` fijada (sus mapas de color no hacen falta: el gráfico es de matplotlib, que
ya es dependencia desde la 012). El mapa del roadmap de Block (fila I-013: «—; I-005 (I-012 para el probabilístico)»)
coincide con esta tabla salvo I-011, que la reevaluación añade (decisión 1).

La necesitan (dependencia dura): ninguna todavía (blanda: 014, 015).

Última reevaluación: 2026-12-11 (`/sdd-clarify`), contra las specs 001 a 012 terminadas y su código (el anfitrión del
cálculo —`core/project/compute.py`: `Analysis` con `may_be_long`, `default_on` y su huella propia; su docstring ya prevé
que la 013 registre su análisis—, la huella del modelo, el formato 12 con los resultados guardados por análisis,
`compute_wedges` y su `WedgeSet` —número de cada cuña, 1 a 8 de perímetro por su código y 9, 10 de frente, su modo, sus
juntas de deslizamiento, FS, presión necesaria, volumen, peso, área expuesta y altura de vértice, la validez de los
filtros de la 010—, el analizador de combinaciones de la 005 —que tampoco se guarda—, el eje del modelo con su panel
—`apply_axis`— y el modo pozo —`axis_of`: plunge 90—, la ventana con su selector de vistas, el panel de la vista, la
vista de probabilidad de la 012 como página del selector, el grupo de procesos y el cálculo largo en segundo plano de
`ogr_ui.background.run_task`), la ayuda del programa de referencia («Tunnel Orientation Analyzer», «Tunnel Axis Plot»,
«User Data», «Tunnel Axis Orientation»), su Tutorial 15 con su fichero de ejemplo y el análisis de su interfaz
(capturas 100–104; `_notas_sesion.md`, `03_dialogos_de_entrada.md`, `04_resultados_y_salidas.md`), todo en
`../Referencias/`. Un prototipo del 2026-12-11 con `compute_wedges` barre el Tutorial 15 entero (37 × 10 orientaciones,
diez ternas) y lo contrasta con las capturas (decisión 2).

## Contexto y objetivo

Cuando el trazado tiene margen, la mejor decisión de sostenimiento es orientar bien la excavación
respecto a las familias de juntas (Hoek y Brown 1980; Hoek, Kaiser y Bawden 1995). El programa de
referencia tiene dos herramientas: el **analizador de orientaciones**, que barre trend y plunge del eje
(por defecto 0–360° en 36 intervalos y 0–90° en 9) para la terna actual o todas, y lista las
orientaciones y ternas que dan el valor crítico (mínimo o máximo) de un dato (número de cuñas por modo,
FS mínimo, volumen, peso, área, presión máxima para el FS de diseño); y el **gráfico del eje**, que
dibuja ese dato frente a trend y plunge como contornos o como barras 3D (o una curva si solo varía uno),
con la orientación actual marcada y arrastrable y datos definidos por el usuario (análisis de interfaz
del programa de referencia, `../Referencias/`, capturas 100–104; su ayuda; Tutorial 15). Esta spec
define los dos, que son propios de una excavación; cada punto del barrido es el cálculo de cuñas de la
spec 005 con ese eje.

## Usuarios / actores

- Proyectista que elige el trazado de una caverna, una galería o una rampa.
- Geotécnico de minería que estudia un túnel curvo o una rampa en espiral.
- Agente o script que barre orientaciones y lee el resultado por la API (spec 015).

## Historias de usuario

- H1: Como proyectista quiero ver de un vistazo qué orientaciones del eje piden menos sostenimiento.
- H2: Como proyectista quiero la lista de las orientaciones y ternas más desfavorables para evitarlas.
- H3: Como geotécnico quiero hacer doble clic en el gráfico y que el modelo pase a esa orientación.
- H4: Como geotécnico quiero dibujar un dato mío, combinación de los del programa.
- H5: Como geotécnico quiero ver sobre el gráfico las orientaciones de los tramos de una rampa real.

## Requisitos funcionales (EARS)

**Datos que se barren**

- **RF-1** (ubicuo): EL SISTEMA ofrecerá como dato, en este orden: número de cuñas que caen, que deslizan
  por la junta 1, la 2 y la 3 de la terna, que deslizan por las juntas 1 y 2, 1 y 3, 2 y 3, que se
  levantan y de FS menor que el de diseño; FS mínimo; volumen, peso, área expuesta y altura de vértice
  máximos; y presión máxima para el FS de diseño (decisiones 4 a 6, 8).
- **RF-2** (ubicuo): EL SISTEMA calculará cada dato sobre la selección de cuñas elegida: todas, de
  perímetro, de frente o una por su número, con los filtros de la spec 010 y el tamaño mínimo de la 003
  (decisión 7).
- **RF-3** (ubicuo): EL SISTEMA definirá el barrido por modo (trend y plunge, solo trend con el plunge
  del eje del modelo, solo plunge con el trend del eje del modelo), mínimo, máximo y número de
  intervalos de cada uno (0–360° en 36 y 0–90° en 9 por defecto), con la misma configuración para el
  analizador y el gráfico; en un pozo, solo trend (decisiones 9, 10).
- **RF-4** (opcional): DONDE el usuario marque «Consider All Joint Combinations»/«Considerar todas las
  ternas», EL SISTEMA calculará cada orientación con cada terna; el analizador dará una fila por terna y
  orientación, y el gráfico, en cada orientación, el valor peor entre ternas (o el mejor, o la media, a
  elegir) guardando qué terna lo da (decisión 11).
- **RF-5** (ubicuo): EL SISTEMA hará cada punto del barrido con el mismo modelo que el cálculo normal
  (sección, superficies, agua, tensiones, sostenimiento, escalado y filtros), de modo que coincida bit a
  bit con el cálculo determinista con ese eje y esa terna.

**Analizador de orientaciones**

- **RF-6** (evento): CUANDO el usuario pulse «Compute Critical Orientations»/«Calcular orientaciones
  críticas», EL SISTEMA barrerá en segundo plano y listará las orientaciones y ternas que dan el valor
  crítico (mínimo o máximo, a elegir), con columnas terna, juntas, trend, plunge y valor (decisión 12).
- **RF-7** (ubicuo): EL SISTEMA permitirá ordenar la lista por cualquier columna, copiarla y exportarla
  a CSV, y mostrará también las N filas siguientes en valor (10 por defecto) (decisiones 12, 27).
- **RF-8** (evento): CUANDO el usuario elija una fila y pulse «Use»/«Usar», EL SISTEMA pondrá esa
  orientación y esa terna en el modelo, en un paso que se deshace.
- **RF-9** (estado): MIENTRAS el modelo haya cambiado después de calcular, EL SISTEMA marcará la lista
  como desfasada (decisión 16).

**Gráfico del eje**

- **RF-10** (ubicuo): EL SISTEMA tendrá la vista «Tunnel Axis Plot»/«Gráfico del eje» (Ctrl+9) con su
  configuración (la de RF-3 y RF-4) en «Tunnel Axis Plot Settings...»/«Configuración del gráfico del
  eje...» y en su panel.
- **RF-11** (ubicuo): EL SISTEMA dibujará, si varían trend y plunge, contornos del dato sobre el plano
  trend–plunge con leyenda en franja (por defecto para datos reales) o barras 3D (por defecto para
  recuentos), conmutables desde el panel (decisión 22).
- **RF-12** (ubicuo): EL SISTEMA dibujará, si varía uno solo, una curva del dato con un segundo dato
  opcional como tamaño de burbuja (decisión 23).
- **RF-13** (ubicuo): EL SISTEMA marcará la orientación actual del eje en el gráfico (cruz en
  contornos, banderola en barras, punto en curvas) y permitirá arrastrar la cruz y el punto (decisión 20).
- **RF-14** (evento): CUANDO el usuario haga doble clic en el gráfico o elija «Go to Minimum»/«Ir al
  mínimo» o «Go to Maximum»/«Ir al máximo» del menú contextual, EL SISTEMA pondrá esa orientación en
  el modelo y recalculará (decisiones 20, 21).
- **RF-15** (evento): CUANDO el usuario pase el ratón por el gráfico, EL SISTEMA dará trend, plunge y
  valor del dato en el nudo más próximo, con la terna que lo da (decisión 24).
- **RF-16** (ubicuo): EL SISTEMA dibujará por defecto la presión máxima para el FS de diseño.
- **RF-17** (ubicuo): EL SISTEMA permitirá definir datos de usuario como una expresión con nombre de
  los datos de RF-1, del trend y el plunge, de números, operadores y funciones matemáticas elementales,
  con validación en línea, y los añadirá a la lista de datos del gráfico y del analizador (decisión 15).
- **RF-18** (ubicuo): EL SISTEMA permitirá superponer en el gráfico los puntos de orientación de un
  trazado real (lista trend, plunge con etiqueta), para un túnel curvo o una rampa (decisión 14).

**Cálculo**

- **RF-19** (ubicuo): EL SISTEMA hará los barridos en segundo plano con progreso y Cancelar, y
  guardará con el proyecto la configuración y el último resultado, marcado como desfasado si el modelo
  cambia; cambiar el eje del modelo no lo deja desfasado (decisiones 16 a 18).
- **RF-20** (estado): MIENTRAS el analizador busque, con todas las ternas, el mínimo de la presión
  máxima o el máximo del FS mínimo, EL SISTEMA explicará bajo la lista que otra terna de la misma
  orientación puede ser peor y que el gráfico del eje con la terna peor da la orientación que menos
  pide (decisión 13).
- **RF-21** (ubicuo): EL SISTEMA dirá antes de calcular cuántos cálculos son (orientaciones × ternas)
  y una estimación del tiempo (decisión 19).

## Requisitos no funcionales

- Validación: cada punto del barrido es igual (bit a bit) al cálculo determinista con ese eje y esa
  terna (RF-5); con una sección simétrica respecto a su eje Y y plunge 0, el FS mínimo y la presión
  máxima de todas las cuñas son periódicos de 180° en trend (a 1e-9 relativo).
- Validación con la referencia (Tutorial 15: sección del Tutorial 01, cinco juntas, todas las ternas;
  decisión 2): en 45/0, la presión máxima de cada terna igual a su analizador de combinaciones a tres
  decimales; las 14 primeras filas del mínimo del FS mínimo (su tutorial) y las 6 primeras del mínimo de
  la presión máxima (captura 102) iguales en terna, trend y plunge; los máximos locales del gráfico de
  presión máxima con la terna peor por encima de 0,18 MPa (ningún vecino mayor a lo largo del trend ni del plunge) en
  los seis nudos de la captura 104.
- Rendimiento: el barrido por defecto (37 × 10 orientaciones) del Tutorial 15 con una terna y sin
  tensiones tarda menos de 10 s con el grupo de procesos en la máquina de desarrollo (test con tiempo).
- API: configuración, barrido, lista crítica, datos del gráfico, uso de una orientación y exportación son
  operaciones de la API (spec 015). Idiomas EN/ES.

## UX

Guía de interfaz (`spec/constitution/guia-de-interfaz.md`): B3 (la orientación se cambia también desde
el gráfico: RF-13, RF-14), B5 (el valor crítico destacado con su criterio; el FS de diseño en el nombre
del dato y la unidad en la leyenda), B2 (barridos en segundo plano con Cancelar), B6 (opciones de
contornos y barras deshabilitadas si solo varía un ángulo, la burbuja si varían los dos, con su motivo).

- [x] La acción está en un menú y en el buscador de órdenes.
- [x] Lo deshabilitado dice por qué.
- [x] Cada número lleva su unidad o criterio.
- [x] El cálculo muestra progreso y Cancelar que para de verdad.
- [x] Las entradas numéricas seleccionan al entrar y validan en línea.
- [x] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro.

## Casos límite

- Plunge 90°: el trend orienta el eje Y de la sección (spec 003, RF-8), así que cada trend es otra
  sección en planta y se calcula; lo que se calcula una vez es un trend y el mismo más 360° (decisión 3).
- Orientaciones en que no se forma ninguna cuña de la selección: recuentos 0 y los demás datos sin valor
  («—», sin color) (decisión 8).
- Una cuña que ninguna presión lleva al FS de diseño: su punto no tiene presión máxima y se dice cuántos
  hubo (decisión 8).
- Intervalos 0, mínimo igual o mayor que el máximo, plunge fuera de 0–90°: se rechazan en línea y por la
  API con la ruta del campo.
- Datos de usuario que dividen por cero (o dan un valor no real) en alguna orientación: ese punto vacío y
  aviso con cuántos (decisión 15).
- Modo pozo: el barrido de plunge no aplica; solo trend (que orienta la sección), y los modos con plunge
  quedan en gris con su motivo (decisión 10).
- Un punto cuyo cálculo falla: queda sin cuñas y se dice cuántos (como las muestras de la 012).
- Menos de cuatro juntas: «todas las ternas» no aplica (una sola terna) y queda en gris con su motivo.

## Fuera de alcance

- Optimización continua (búsqueda del óptimo fuera de la rejilla).
- Probabilístico en cada orientación.
- La hoja de cálculo (.xlsx) y el informe (spec 014); el servidor MCP (spec 015).
- El gráfico del eje en una «New View Window» de la spec 011 (sus vistas son la estereográfica y las 3D).
- Importar el trazado (RF-18) de un fichero: se escribe en una tabla.

## Criterios de finalización

- [x] Todos los RF con su test en verde y la suite entera en verde (950 pasados, 0 fallos).
- [x] Igualdad con el determinista, simetría y Tutorial 15 dentro de tolerancia.
- [x] Demostración de analizador y gráfico en los dos idiomas (capturas offscreen; la manual, con la propietaria).

## Decisiones de la reevaluación

**Dependencias y evidencia**

1. **I-011 pasa a dura.** El gráfico del eje es una página del selector de vistas de la 011 (su decisión 2 dejó Ctrl+9
   libre para esta spec) y tiene su página en el panel de la vista, como la vista de probabilidad de la 012. Sin la 011
   no hay dónde ponerlo. Está hecha.
2. **Evidencia del Tutorial 15 (prototipo del 2026-12-11).** Con su fichero (sección del Tutorial 01, eje 45/0, J1
   60/030, J4 50/180 y J5 55/005 rugosas —c 0,01 MPa, φ 35°—, J2 60/150 y J3 60/270 lisas —φ 20°—, γ 0,027 MN/m³, FS de
   diseño 1, «All Wedges» y «consider all combinations: yes» en su bloque de orientaciones) se barrieron 37 × 10
   orientaciones con cada una de las diez ternas con `compute_wedges` (3700 cálculos, 43 ms cada uno):
   - (a) En 45/0, la presión máxima de cada terna coincide con su analizador de combinaciones (imagen del tutorial) a
     tres decimales: 0,075 (1, 2, 4), 0,051 (2, 4, 5), 0,032 (1, 2, 3), 0,029 (2, 3, 5), 0,017 (1, 2, 5), 0,013 (1, 3, 4),
     0,010 (3, 4, 5), 0,001 (1, 4, 5), 0,000 (1, 3, 5) y 0,000 (2, 3, 4) MPa.
   - (b) El mínimo del FS mínimo con todas las ternas: las 14 filas que enseña su tutorial (terna 1 —1, 2, 3— en trend 0
     con plunge 0 a 90 y en trend 10 con plunge 0 a 30, FS 0) son las 14 primeras de aquí, en el mismo orden.
   - (c) El mínimo de la presión máxima (captura 102): sus 6 primeras filas (terna 5 —1, 3, 5— en 0/0, 0/10, 0/20, 0/90,
     10/0, 10/10) son las 6 primeras de aquí. De las 8 siguientes que enseña, dos (20/0, 20/20) dan también 0 aquí.
     **Anomalía de la referencia (regla 6):** las otras seis (10/20, 20/30, 30/0, 30/20, 40/10, 40/20) tienen aquí una
     cuña de techo que cae de menos de 2 N (≤ 5,9e-5 m³) y pide menos de 0,15 kPa: la referencia no cuenta esas cuñas
     diminutas (su fichero no activa el tamaño mínimo), aquí sí, como en todo el programa (el umbral de la 005, RF-17,
     es 1e-9 m³). Quien quiera descartarlas activa el tamaño mínimo de la 003. No se cambia. **Corregido el
     2026-12-21 (decisión 39)**: no era una anomalía; la referencia deja fuera toda cuña de menos de 1e-4 m³ y ahora
     también este programa.
   - (d) El gráfico de presión máxima con todas las ternas (capturas 103, 104): sus seis máximos (330/50, 310/40,
     300/30, 290/20, 220/40, 240/30 leídos de los contornos) son los máximos locales de aquí con el **valor peor
     (máximo) entre ternas** (0,269, 0,232, 0,207, 0,204, 0,226 y 0,193 MPa), con la mancha de 60–100/0 y el valle de
     trend 10–30; con la media entre ternas el máximo sería 0,077 MPa, que no da los verdes de su leyenda. **Anomalía de
     la referencia (regla 6):** su etiqueta en la cruz de 45/0 dice 0,023 MPa, que no es el máximo entre ternas (0,075)
     sino la media de las diez (0,0227). Aquí la etiqueta da el valor dibujado. La escala de su leyenda (0,015–0,375 MPa)
     es una elección de su dibujo, no un dato. El requisito del borrador («0,023 MPa en 45/0 y la escala 0,015–0,375 a
     una unidad de la última cifra») se cambia por (a)–(d).
3. **Plunge 90° (era un caso límite del borrador).** El borrador decía que con plunge 90 todos los trend dan el mismo eje
   y se calcula una vez. No es así: el trend orienta el eje Y de la sección (ayuda «Tunnel Axis Orientation»: «the Trend
   must correspond to the Y-axis of the Opening Section»; spec 003, RF-8), y la referencia da valores distintos en 0/90 y
   10/90 (captura 102). Se calcula cada trend. Lo que sí es el mismo cálculo es un trend y el mismo más 360° (el eje se
   guarda con el trend en [0°, 360°)): se calcula una vez y se copia.

**Datos (RF-1, RF-2)**

4. **La lista de datos** es la de la referencia (captura 101: «Num. Falling wedges», «Num. sliding on joint 1/2/3»,
   «Num. sliding on joints 1 and 2 / 1 and 3 / 2 and 3», «Num. Lifting wedges», «Num. < FS=1.000», «Min. Factor of
   Safety», «Wedge Volume», «Wedge Weight», «Excavation Area», «Max. Pressure for FS=1.000») más la **altura de vértice**
   del borrador, que es un criterio de orden del analizador de combinaciones (005, RF-29). «Excavation Area» es el área
   expuesta de la cuña (su «Excavation Face Area»; aquí `exposed_area`, «Exposed Area»/«Área expuesta»). El FS de diseño
   se escribe en el nombre de los dos datos que lo usan (B5).
5. **Mínimo y máximo entre las cuñas de la selección.** La ayuda: «Max. Pressure refers to the maximum required pressure
   among the Wedge Selection. Min. Factor of Safety refers to the minimum Factor of Safety among the Wedge Selection», y
   llama al volumen «Maximum Wedge Volume». Volumen, peso, área y altura de vértice: el máximo; FS: el mínimo (infinito si
   todas son estables: «Stable»); presión: el máximo. Recuentos: las cuñas válidas de la selección en ese modo.
6. **«Junta 1, 2, 3» es el papel en la terna**, como en los nombres de la referencia y en el resto del programa (004:
   los papeles de la terna). Con todas las ternas, la junta 1 de cada terna. «FS menor que el de diseño»: estrictamente
   menor («Num. < FS»).
7. **La selección** (RF-2): todas, de perímetro (1–8), de frente (9, 10) o una por su número (la ayuda: «any individual
   wedge»; por número porque el nombre de una cuña cambia con la orientación: 003, RF-9). Los filtros de modos y códigos
   de la 010 y el tamaño mínimo de la 003 entran por `compute_wedges`: una cuña excluida no es válida y no cuenta.
8. **Sin cuña o sin presión.** Sin ninguna cuña válida en la selección, los recuentos son 0 y los demás datos no tienen
   valor («—»; el caso límite del borrador). Una cuña que ninguna presión lleva al FS de diseño (presión NaN, 005, RF-14)
   deja su punto sin presión máxima (no se puede decir cuánta pide) y una nota dice en cuántos puntos.

**Barrido (RF-3, RF-4)**

9. **Una configuración para el analizador y el gráfico.** El fichero de la referencia guarda un solo bloque de
   orientaciones (modo, rangos, intervalos, selección, todas las ternas) y sus dos diálogos enseñan los mismos campos
   (capturas 100 y la imagen de «Tunnel Axis Plot Settings»): aquí una parte del modelo, `orientation`, que los dos
   editan. Por defecto, trend y plunge, 0–360° en 36, 0–90° en 9, todas las cuñas y la terna del modelo (la casilla de la
   referencia, desmarcada por defecto en su diálogo).
10. **El ángulo fijo de un barrido de un ángulo** es el del eje del modelo (la referencia: «Trend only (constant
    Plunge)»). En un pozo (003, RF-8: plunge 90, el trend orienta la sección) el barrido es solo de trend; los modos con
    plunge quedan en gris con su motivo y una configuración guardada con ellos se calcula como solo trend, con una nota.
11. **Todas las ternas.** En el analizador, una fila por terna y orientación (la lista de la referencia: captura 102,
    filas de la terna 5). En el gráfico, en cada orientación el **valor peor** entre ternas, con la terna que lo da
    (evidencia 2d; era RF-4 del borrador); peor es el mínimo para el FS mínimo y el máximo para los demás datos y para
    los de usuario. Se puede elegir «el mejor» o «la media» (cada uno mueve el número: regla 7); la media es lo que da la
    etiqueta de la referencia (anomalía de 2d).

**Analizador (RF-6 a RF-9, RF-20)**

12. **La lista.** Las filas con el valor crítico, todas (los empates: la referencia lista cada terna y orientación que
    da 0), en el orden de la referencia (terna, trend, plunge: captura 102 y su tutorial), y después las N siguientes en
    valor (del borrador, RF-7; 0 deja solo los empates), destacadas aparte (B5). Un valor sin número («—») no entra. La
    lista se ordena por cualquier columna pulsando su cabecera; «Copy List» la copia con tabuladores y «Export CSV...» la
    escribe, en las unidades del proyecto.
13. **Duda 1 (el mínimo de la presión con todas las ternas): se explica.** La referencia lo desaconseja («not
    recommended when Consider all Joint Combinations is checked… there may be other joint combinations with the same
    tunnel orientation that could have greater Max. Pressure»). No se impide (puede servir para ver qué ternas no piden
    nada); bajo la lista una nota lo explica y remite al gráfico del eje con la terna peor (decisión 11), que es la
    respuesta a «qué orientación pide menos contando todas las ternas» (RF-20).

**Duda 2 y duda 3**

14. **Duda 2: RF-18 entra**, sencillo: una lista de puntos (trend, plunge, etiqueta) en la parte `orientation`, escrita
    en una tabla del diálogo de configuración, dibujada sobre los contornos y la curva con su etiqueta. En las barras 3D
    no se dibuja (taparía las barras) y el panel lo dice (B6). La referencia no lo tiene; el borrador sí.
15. **Duda 3: un evaluador seguro.** La expresión se lee con el analizador sintáctico de Python y solo se aceptan
    números, los nombres de los datos de RF-1 (`falling`, `sliding_1`, `sliding_2`, `sliding_3`, `sliding_12`,
    `sliding_13`, `sliding_23`, `lifting`, `below_design`, `min_fs`, `volume`, `weight`, `exposed_area`, `apex_height`,
    `max_pressure`), `trend` y `plunge`, los operadores + − × ÷, la potencia (`^` o `**`), el signo menos y los
    paréntesis, y las funciones `abs`, `sqrt`, `exp`, `ln`, `log10`, `sin`, `cos`, `tan`, `asin`, `acos`, `atan` (en
    grados, como todos los ángulos del programa), `min`, `max` y `pow`. Lo demás se rechaza diciendo qué y dónde; nunca
    se ejecuta código. Los valores son los internos (kN, kPa, m, m², m³), que el diálogo enseña junto a cada nombre; un
    dato de usuario no tiene unidad. Se evalúa en cada terna y orientación (como un dato más) y entra en el analizador y
    en el gráfico. Un nombre de dato de usuario es único y no puede ser el de un dato del programa. La referencia: un
    diálogo con pestañas de variables, funciones y operadores (ayuda «User Data»).

**Resultado y cálculo (RF-19, RF-21)**

16. **Un análisis «a demanda» del anfitrión.** El barrido es un análisis registrado en el anfitrión de la 001 (su
    docstring ya lo prevé), con el resultado guardado con el proyecto y su estado (actual, desfasado, sin calcular), pero
    **sin casilla en «Project Settings»** y fuera de «Compute» y del cálculo automático: es una herramienta que se lanza
    desde el analizador o el gráfico (la referencia calcula el gráfico al abrirlo y el analizador con su botón). Su
    huella es la del modelo **sin el eje** (trend y plunge: el barrido los cambia, y mover el eje desde el gráfico no lo
    deja desfasado) y sin la terna cuando se calculan todas (entonces cuentan todas las juntas), más el modo, los rangos,
    los intervalos, la casilla de todas las ternas y el ángulo fijo del eje en un barrido de un ángulo. La selección, el
    dato, el criterio, la manera de juntar ternas, los datos de usuario y el trazado se calculan del resultado: no lo
    dejan desfasado.
17. **Qué se guarda.** Por orientación, terna y número de cuña (1 a 10): un código de modo (−1 sin cuña válida; 0
    estable, 1 cae, 2 se levanta, 3–5 desliza por la junta 1, 2 o 3, 6–8 por las juntas 1 y 2, 1 y 3, 2 y 3) y su FS,
    presión necesaria, volumen, peso, área expuesta y altura de vértice. Todo dato, selección, dato de usuario y lista
    crítica sale de ahí sin recalcular. Con el Tutorial 15 y todas las ternas son unos 260 000 números (~5 MB de JSON
    con sangría, como el probabilístico de 1000 muestras).
18. **Procesos.** Como la 012 (su decisión 16): los puntos en bloques a un grupo de procesos, en este si el cálculo
    previsto es corto (< 2 s); el resultado no depende de cuántos procesos lo calculan. Progreso por punto y Cancelar
    entre bloques.
19. **La estimación (era del RNF del borrador: «se dice al empezar el tiempo estimado»).** El analizador y el diálogo
    de configuración dicen cuántos cálculos son y cuánto tardarán: un cálculo de cuñas con el eje del modelo se cronometra
    (con tensiones incluye el cálculo de contorno, que se rehace en cada orientación) y se multiplica por el número de
    cálculos y se divide entre los procesos.

**Gráfico (RF-10 a RF-16)**

20. **Cambiar el eje desde el gráfico.** Doble clic, «Go to Minimum/Maximum» y soltar la cruz arrastrada ponen el eje en
    un paso «Tunnel axis» (el del panel del eje, `excavation_set`), redondeado a 0,1°, y el cálculo automático de la 001
    recalcula las cuñas. Se arrastra la cruz de los contornos y el punto de la curva (la ayuda: «cross-hair… can be
    interactively clicked on and dragged»); la banderola de las barras no, porque el ratón gira el gráfico 3D (la ayuda:
    «A 3D Chart can be rotated… by clicking and holding the left mouse button»).
21. **En la curva** (un ángulo) el doble clic y el mínimo o el máximo cambian solo ese ángulo; el otro sigue siendo el
    del eje (decisión 10). Mínimo y máximo son los del nudo de la rejilla.
22. **Contornos o barras.** Por defecto, barras para los recuentos y contornos para los demás datos (la ayuda: «a Contour
    Plot will be generated if your Data to Plot is decimal data… a 3D Chart… if your Data to Plot is integer»); el panel
    conmuta; con un solo ángulo los dos en gris con su motivo. La leyenda de los contornos en una franja bajo el gráfico
    con el nombre del dato y su unidad (captura 104). Un punto sin valor queda sin color.
23. **Burbuja** (la ayuda: «Bubble Size»): un segundo dato, ninguno por defecto, como tamaño del marcador de la curva;
    en gris con su motivo si varían los dos ángulos. El tamaño mínimo y máximo de la burbuja de la referencia (en sus
    «Display Options») no se ofrece: un tamaño fijo legible.
24. **Lo que dice el ratón.** Trend, plunge y valor del nudo más próximo (la etiqueta de la referencia da la orientación
    del nudo, captura 104) y, con todas las ternas, la terna que da ese valor; en una línea del panel y como globo.
25. **Desfasado.** Un resultado desfasado se dibuja igual con un aviso encima y el botón «Compute» del panel (RF-9 y
    RF-19); sin resultado, el gráfico dice por qué y cómo calcularlo. La ventana no calcula sola al abrir la vista (un
    barrido de diez ternas tarda): el botón está en el panel y en el analizador.
26. **Colores.** El mapa «turbo» de matplotlib, del azul al rojo como la referencia, y el gris de la opción «Grayscale»
    de las vistas (011) cuando está marcada; el fondo y el texto, los del tema.

**Exportación, API y formato**

27. **CSV ahora; la hoja de cálculo, con el informe.** La referencia exporta a su hoja de cálculo («Export Excel»); la
    012 pasó la hoja de cálculo a la 014 (su decisión 34) y aquí igual: CSV de la lista y de la rejilla del gráfico, en
    las unidades del proyecto.
28. **Formato 13.** La parte `orientation` (modo, rangos e intervalos, selección, todas las ternas, manera de juntar
    ternas, datos de usuario, trazado) y el resultado «orientation». Un fichero de la versión 12 abre igual con la parte
    por defecto. La parte queda fuera de la huella del modelo (no cambia ninguna cuña).
29. **Operaciones de la API**: `orientation_get` (la parte, los datos que hay, el número de cálculos, la estimación y el
    estado), `orientation_set` (un paso «Tunnel orientation settings»), `orientation_compute` (con progreso, Cancelar y
    procesos), `orientation_plot` (la rejilla de un dato con su terna, la orientación actual, el mínimo y el máximo),
    `orientation_critical` (la lista), `orientation_use` (eje y terna en un paso «Use orientation»),
    `orientation_export` (CSV) y `user_data_check` (la expresión, para validar en línea). El servidor MCP las expone con
    la 015.
30. **Menús.** «Analysis → Tunnel Orientation Analyzer...» y «Analysis → Tunnel Axis Plot Settings...» (los de la
    referencia), «View → Tunnel Axis Plot» con Ctrl+9 y el selector; el panel de la vista con «Settings...», «User
    Data...», contornos o barras, «Data to Plot», burbuja, «Compute» y lo que dice el ratón. El analizador no es modal,
    como el de combinaciones.
31. **Menos de cuatro juntas**: una sola terna; la casilla de todas las ternas en gris con su motivo y, guardada marcada,
    no cambia nada (el resultado es el de la terna del modelo).

**Validación**

32. **Bit a bit (RF-5)**: cada punto del barrido es el `WedgeSet` de `compute_wedges` del proyecto con ese eje y esa
    terna; el test compara cada número guardado con el de un cálculo aparte.
33. **Simetría**: una sección simétrica respecto a su eje Y con plunge 0 da en t y t + 180° las mismas cuñas, espejadas
    (las de frente se cambian): FS mínimo y presión máxima de todas las cuñas iguales a 1e-9 relativo.
34. **Tutorial 15**: (a) a (d) de la decisión 2, en un test con tiempo (3700 cálculos con el grupo de procesos).
35. **Rendimiento**: con una terna, 370 cálculos del Tutorial 15 a ~43 ms son ~16 s en un proceso; con el grupo de
    procesos de la máquina de desarrollo (32 hilos), menos de 10 s (test con tiempo). El borrador no decía con cuántos
    procesos.
36. **Lo que sobra del borrador.** «Probabilístico en cada orientación» sigue fuera; el punto «el modo pozo: solo trend»
    queda (decisión 10); el plunge 90 se corrige (decisión 3).

## Decisiones del cambio del 2026-12-17 (OGR-CoreBlock `v0.1.9`, spec 018)

37. **Los procesos del grupo terminan con el programa.** Con el arranque «spawn», los procesos de un
    `ProcessPoolExecutor` sobrevivían a un programa que terminaba de golpe (matado por el sistema, abortado por Qt) y se
    quedaban esperando trabajo para siempre (R01-36 de OGR SupraBlock). OGR-CoreBlock `v0.1.9` trae
    `ogr_coreblock.processes.watch_parent`: el inicializador del grupo (`_start_worker`) la llama **lo primero**, antes
    de leer el proyecto, porque un proceso que aún no la ha instalado no está vigilado. Mientras el programa vive no
    cambia nada; el cierre ordenado y la cancelación siguen como estaban. Lo prueba `test_parent_watch.py` (el vigilante
    lo prueba el núcleo). Descartado: pasarla como `initializer` del grupo, porque el nuestro ya lo es y lee el
    proyecto.

## Decisiones del cambio del 2026-12-18 (R01-30 de la Revisión 01)

38. **El grupo de la spec 012, decisión 45.** El barrido tenía una copia del grupo del probabilístico, con los mismos
    dos defectos: el proyecto en el objeto del proceso (un proceso que muere al arrancar deja al padre parado para
    siempre) y el límite de hilos de BLAS puesto cuando ya no hace efecto. Usa ahora el grupo común
    (`core/processes.py`), con todo lo de esa decisión: un hilo de BLAS, los procesos que caben en la memoria (además
    de los 16 como mucho y uno por cada 24 puntos de este barrido), un proceso que falla devuelve su trabajo, «Cancelar»
    también mientras se crean, el aviso en la ventana de progreso de «Computing the orientations» cuando sigue solo
    este proceso, y las mismas notas en el resultado. La estimación de RF-21 no cambia.

## Decisión del cambio del 2026-12-21 (R01-04 de la Revisión 01)

39. **Las 14 filas de la presión mínima del tutorial de orientaciones (decisión 2 (c), corregida).** La spec 005
    (decisión 19) deja no válida toda cuña de menos volumen que la despreciable del modelo (1e-4 m³ por defecto, spec
    003, decisión 20), el umbral medido en los resultados de la referencia. Las seis filas que aquí tenían una cuña de
    techo de menos de 2 N (≤ 5,9e-5 m³) dan ahora 0, y las 14 filas de su captura 102 (terna 5 en 0/0, 0/10, 0/20, 0/90,
    10/0, 10/10, 10/20, 20/0, 20/20, 20/30, 30/0, 30/20, 40/10 y 40/20) son las 14 primeras de aquí, **en su orden**.
    El test (`test_orientation_timing.py`) pasa de afirmar la diferencia a afirmar la captura entera: un test de
    validación que se acerca a la referencia, no uno que se afloja. El barrido no cambia de código: calcula con
    `compute_wedges`.

## Dudas abiertas

Ninguna: las tres del borrador se cierran en las decisiones 13, 14 y 15.
