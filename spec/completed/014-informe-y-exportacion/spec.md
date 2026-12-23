# Spec 014 — Informe y exportación

> Estado: aprobada (2026-12-11) tras la reevaluación. La propietaria pidió reevaluarla contra el código, la
> bibliografía y la documentación, y seguir con plan, tareas e implementación hasta completarla. Las tres dudas
> abiertas se cierran con la evidencia de la referencia y del código en «Decisiones de la reevaluación» (1 a 36), para
> su revisión; 37 y 38, hallado al implementar.
>
> **Hecha (2026-12-12).** Validada con 1006 tests en verde (`tasks.md`, «Validación»); la propietaria dio el OK para
> cerrarla y pasarla a `spec/completed/`.
>
> **Corrección del 2026-12-12** tras revisar la propietaria un PDF de un caso: el PDF y la impresión con las páginas
> propias (decisión 39) y las tres claves de la decisión 37 resueltas como ella eligió (T25–T29).
>
> **Cambio del 2026-12-19** (R01-17 de la Revisión 01, a petición de la propietaria): la tabla de cuñas dice dónde
> actuó el tope del ángulo de Barton-Bandis (decisión 40, T30).
>
> **Cambio del 2026-12-21** (R01-06 de la Revisión 01, a petición de la propietaria): la tabla de cuñas dice qué cuñas no
> tienen una posición única (decisión 41, T31).
>
> **Cambio del 2026-12-23** (R01-38 de la Revisión 01, aprobado por la propietaria): la tabla de cuñas dice qué parte de las
> juntas se abre con tensiones y avisa si es mucha (decisión 42, T32).
>
> **Cambio (2) del 2026-12-23** (R01-24 de la Revisión 01, a petición de la propietaria): con una norma de diseño, el informe
> y la hoja «Summary» del libro dicen qué valores de las cuñas son característicos (decisión 43, T33).

## Dependencias

> **Se comprueban antes de empezar cualquier fase de esta spec** (clarificación,
> plan, tareas, implementación), como dice la regla 10 de `AGENTS.md`. Si una
> dependencia **dura** no está hecha, no se empieza: se avisa a la propietaria
> con la lista de lo que falta. Una **blanda** no bloquea: la spec se hace sin
> ella y la conecta cuando llega (el plan dice cómo). Antes del plan, además, la
> spec se **reevalúa** contra el estado actual del código y de las specs de las
> que depende (`/sdd-clarify`): el software avanza y lo escrito hoy puede haber
> quedado atrás.

Fase 5 del roadmap de Block (`../../00_ROADMAP.md` desde la carpeta del
repositorio; no se versiona).

| Dependencia | Dónde | Tipo | Hecha cuando |
|---|---|---|---|
| I-005 Cuñas de perímetro y de frente | este repositorio | **dura** | `005-cunas-de-perimetro-y-de-frente` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-011 Vistas | este repositorio | **dura** | `011-vistas` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-006 a I-010 (superficies, agua, tensiones, sostenimiento, escalado y filtros) | este repositorio | blandas | el informe repite lo que cada una deja en el modelo y en el resultado (sus RF-21, RF-13, RF-18, RF-26 y RF-15 lo pasaron aquí); las cinco están hechas |
| I-012 Análisis probabilístico, I-013 Orientación del túnel | este repositorio | blandas | el informe escribe el muestreo y la semilla usada (012, RF-3); la hoja de cálculo de sus exportaciones es de esta spec (012, decisión 34; 013, decisión 27); las dos están hechas |

Comprobada el 2026-12-11: I-005, I-006 a I-013 están en `spec/completed/` y el roadmap las marca «Hecho». Esta spec no
pide nada a OGR-CoreBlock: usa la `v0.1.4` fijada. El mapa del roadmap de Block (fila I-014: «—; I-005, I-011»)
coincide con esta tabla.

La necesitan (dependencia dura): I-015.

Última reevaluación: 2026-12-11 (`/sdd-clarify`), contra las specs 001 a 013 terminadas y su código (las operaciones
`*_get` de la API, que dan cada parte del modelo en unidades internas; el resultado «wedges» —cuñas con sus caras en
ejes globales, `critical`, `not_formed`, `notes`, `stress`, `bolts`—; los campos de cuña de la 005 y su filtro, una
preferencia del usuario —su decisión 9—, con la ventana «Wedge Information» que la 005 dejó «hasta el informe de la
014» y con Ctrl+I; la escena 3D del núcleo de la 011 —`core/views/scene.py`: excavación, superficies, cuñas y bulones
en ejes globales con el marco local—; la exportación de imágenes de la 011, que su decisión 38 reserva para el informe;
el escritor DXF R12 propio de la 002 y la decisión de la propietaria del 2026-12-08 de no añadir dependencias para el
DXF; los CSV de la 005, 012 y 013; el formato 13), la ayuda del programa de referencia («Info Viewer», «Exporting a 3D
DXF File», «Export Data for …», «Export Dataset») y el análisis de su interfaz (capturas 070–075,
`04_resultados_y_salidas.md`), todo en `../Referencias/`.

## Contexto y objetivo

El resultado de un análisis de cuñas acaba en un anejo de cálculo. El programa de referencia tiene un
«Info Viewer»: un informe HTML en otra pestaña con resumen del proyecto, datos generales, sismo,
escalado, juntas, propiedades, bulones, gunita, resumen del sostenimiento de perímetro y de frentes e
información de cuñas con los campos elegidos, que se guarda (HTML o texto), imprime, copia o abre en el
navegador; además exporta la geometría 3D a DXF, datos a otro programa suyo y hojas de cálculo desde el
analizador y el probabilístico (análisis de interfaz del programa de referencia, `../Referencias/`,
capturas 010, 070–075; su ayuda, «Info Viewer», «Exporting a 3D DXF File» y «Export»). Esta spec define
el informe, el resumen del proyecto que lo encabeza y las salidas de datos. Las imágenes de vistas son de
la spec 011, el DXF 2D de la 002, las listas del analizador y del barrido de las 004 y 013, y los datos
del probabilístico de la 012: aquí se reúnen en el informe y se fija la hoja de cálculo común.

## Usuarios / actores

- Geotécnico que redacta el anejo de estabilidad de cuñas.
- Revisor que necesita todos los datos de entrada para repetir el cálculo.
- Otros programas de la suite y hojas de cálculo que reciben los datos.

## Historias de usuario

- H1: Como geotécnico quiero un informe con los datos de entrada, el sostenimiento y la tabla de
  cuñas con los campos que elija, listo para el anejo.
- H2: Como revisor quiero que el informe diga todo lo que cambia el número (tensiones, filtros,
  escalado, semilla, norma) y qué fuerzas solo pueden subir el FS.
- H3: Como geotécnico quiero la tabla de cuñas y todo el proyecto en una hoja de cálculo.
- H4: Como delineante quiero la excavación, las cuñas y los bulones en un DXF 3D.

## Requisitos funcionales (EARS)

**Informe**

- **RF-1** (ubicuo): EL SISTEMA tendrá la vista «Info Viewer»/«Informe» (Ctrl+I) en el selector de vistas, que se
  rehace al cambiar el proyecto o sus resultados (decisiones 4, 5).
- **RF-2** (ubicuo): EL SISTEMA incluirá en el informe, por este orden: resumen del proyecto (título, autor, empresa,
  fecha, comentarios, fichero, versión del programa y de OGR-CoreBlock, unidades, tipo y modo de análisis, cuñas
  calculadas, terna, lo que no se usa y el FS mínimo y la presión máxima con su cuña), datos generales (eje,
  longitud, FS y norma de diseño, pesos específicos, tamaño mínimo), sismo, sección y superficies, juntas y terna,
  propiedades de junta, agua, tensiones in situ, escalado y filtros, propiedades de bulón y de gunita, resumen del
  sostenimiento de perímetro y de frentes, información de cuñas, probabilístico e imágenes (decisiones 1, 6, 7).
- **RF-3** (ubicuo): EL SISTEMA omitirá del informe los apartados que no se usen y dirá en el resumen cuáles no se
  usan (p. ej. «Not used: seismic force, water»/«Sin uso: fuerza sísmica, agua») (decisión 8).
- **RF-4** (ubicuo): EL SISTEMA dará en la información de cuñas una tabla con los campos de cuña de la spec 005
  elegidos para el informe y permitirá elegir qué apartados salen («Filter Headings»/«Filtrar apartados»), guardando
  las dos selecciones con el proyecto (decisiones 2, 7, 9).
- **RF-5** (ubicuo): EL SISTEMA marcará en el informe el FS de cada cuña en la que actúa algo que solo puede subirlo
  (tensiones in situ, sostenimiento, cohesión, escalado) y dará el FS sin cada una de esas fuerzas (decisión 10).
- **RF-6** (estado): MIENTRAS el análisis sea probabilístico, EL SISTEMA incluirá en el informe el método, las
  muestras, la semilla usada, las variables con sus distribuciones, la probabilidad de rotura de cada tramo y de cada
  cuña de frente y la tabla de las cuñas medias o de la muestra elegida (decisión 11).
- **RF-7** (opcional): DONDE el usuario elija vistas para el informe, EL SISTEMA añadirá al informe guardado, impreso o
  copiado una imagen de cada una (decisión 12).
- **RF-8** (ubicuo): EL SISTEMA generará el informe en el idioma activo y con las unidades del proyecto (decisión 4).
- **RF-15** (ubicuo): EL SISTEMA tendrá en «Project Settings» la página «Project Summary»/«Resumen del proyecto» con
  título, autor, empresa, fecha y comentarios, guardados con el proyecto (decisión 6).

**Salidas del informe**

- **RF-9** (ubicuo): EL SISTEMA guardará el informe como HTML autocontenido, como PDF y como texto, lo imprimirá con
  vista previa, lo copiará al portapapeles y lo abrirá en el navegador del sistema (decisiones 13, 14).

**Exportación de datos**

- **RF-10** (ubicuo): EL SISTEMA exportará la tabla de cuñas (los campos del informe o todos, una fila por cuña, una
  columna por campo con su unidad en la cabecera) a CSV y a hoja de cálculo (.xlsx) (decisiones 2, 3, 16, 17).
- **RF-11** (ubicuo): EL SISTEMA exportará a hoja de cálculo el libro completo del proyecto: resumen y datos generales,
  juntas y propiedades, tensiones, sostenimiento, la tabla de cuñas y una hoja por cuña, el mismo libro que dará el
  cálculo por lotes (spec 015) (decisión 18).
- **RF-12** (ubicuo): EL SISTEMA exportará a DXF 3D la excavación, las superficies, las cuñas y los bulones visibles
  (según la visibilidad de las vistas 3D y de los diseñadores), cada clase y cada cuña en su capa con nombre
  (decisiones 19, 21).
- **RF-13** (ubicuo): EL SISTEMA dejará elegir para el DXF 3D coordenadas locales (sección en XY, eje en Z) o globales
  (Este, Norte, cota) aplicando la orientación del eje (decisión 20).
- **RF-14** (ubicuo): EL SISTEMA exportará los datos del proyecto para otros programas de la suite en un JSON
  documentado y versionado con sección, eje, juntas con sus propiedades, terna, pesos específicos y norma de diseño
  (decisión 22).
- **RF-16** (ubicuo): EL SISTEMA escribirá en hoja de cálculo (.xlsx), además de CSV, las exportaciones que las specs
  012 y 013 dejaron para esta: las muestras y la vista de probabilidad, la lista crítica y la rejilla del gráfico del
  eje (decisión 17).

## Requisitos no funcionales

- Validación (decisiones 3, 32 a 35): para el Tutorial 01, cada número de la tabla del informe y del CSV es el mismo
  texto que da la lista de cuñas de la 005 con los mismos campos (test de igualdad), y la hoja de cálculo tiene los
  mismos números; el DXF 3D, leído con un lector de pares de códigos propio del test (independiente del escritor),
  devuelve los vértices de cada cuña con error < 1e-9 m y su volumen recalculado coincide con el del cálculo por
  lotes del programa de referencia (`_reference.py`) a 1e-9 relativo (las cuñas de frente a 1e-4, decisión 33); las coordenadas globales del DXF, giradas de
  vuelta, dan las locales a 1e-9 m.
- Rendimiento: el informe completo del Tutorial 01 se genera en menos de 2 s; con imágenes, menos de 5 s.
- Formatos abiertos: HTML, PDF, texto, CSV (UTF-8, coma y punto decimal fijos: decisión 16), .xlsx, DXF R12, JSON.
- API: el informe, sus ajustes y cada exportación son operaciones de la API (decisión 15; la 015 las expone).
  Idiomas EN/ES.
- Ningún nombre del programa de referencia en el informe ni en los ficheros exportados (regla 9; test sobre los
  ficheros escritos).

## UX

Guía de interfaz (`spec/constitution/guia-de-interfaz.md`): B5 (FS mínimo y presión máxima destacados en el resumen y
en la tabla), B11 (lo favorable marcado: RF-5), B12 (unidad en cada fila y columna: RF-10), lo que no se hace
(presentar un FS sin decir qué fuerzas favorables incluye).

- [x] La acción está en un menú y en el buscador de órdenes.
- [x] Lo deshabilitado dice por qué.
- [x] Cada número lleva su unidad o criterio.
- [x] Los colores de cuñas del informe coinciden con los de las vistas y se distinguen sin color.
- [x] Se lee entero en español e inglés, en tema claro y oscuro (el informe guardado e impreso, siempre claro).

## Casos límite

- Proyecto sin cuñas válidas: el informe sale con los datos y «No wedges form»/«No se forma ninguna cuña» con el
  motivo de cada código (decisión 25).
- Resultado desfasado o sin calcular: la ventana lo calcula como la lista de cuñas; si no se puede, el informe sale
  con los datos de entrada y dice por qué no hay resultados (decisión 25).
- Campos de cuñas sin ninguno elegido: se avisa y se usa el conjunto por defecto (decisión 9).
- Hoja de cálculo abierta por otro programa al exportar: se dice y no se pierde nada (escritura atómica: el fichero
  anterior queda como estaba y el informe sigue en la ventana; decisión 24).
- Nombres de capa DXF con caracteres no admitidos: no puede ocurrir, las capas tienen nombres fijos ASCII
  (decisión 21).
- Cuñas recortadas o escaladas en el DXF 3D: se exporta la forma final (decisión 19).
- Una vista elegida para las imágenes que no se puede mostrar (sin cuñas de frente, sin probabilístico): se deja fuera
  con su motivo (decisión 12).

## Fuera de alcance

- Edición del informe dentro del programa (se exporta y se edita fuera).
- Plantillas de informe personalizables, logotipo de empresa.
- Imágenes de vistas en sí (spec 011); la animación.
- PDF e impresión desde la API (necesitan Qt; decisión 15): la 015 decide si los ofrece.
- Leer el JSON de intercambio en otros programas (lo harán ellos cuando lo pidan).

## Criterios de finalización

- [x] Todos los RF con su test en verde y la suite entera en verde (`tasks.md`, «Validación»).
- [x] Informe del Tutorial 01 en HTML y PDF en los dos idiomas, revisado (capturas offscreen; la revisión a mano, con
  la propietaria); DXF 3D releído por el test (abrirlo en un programa de CAD, con la propietaria).

## Decisiones de la reevaluación

**Evidencia**

1. **El informe de la referencia** (capturas 070–075; su ayuda «Info Viewer»): título; «Project Summary» (fichero,
   título, cuñas calculadas, prismáticas, unidades); «General Input Data» (trend y plunge del eje, FS de diseño, pesos
   específicos de roca y agua); «Seismic Forces» y «Scale Wedges Settings» («Not Used» cuando no se usan); «Joint
   Orientations» (dip y dirección de cada junta); «Joint Properties» (por propiedad: tipo y presión de agua,
   ondulación, continuidad, modelo y parámetros); «Bolt Properties» y «Shotcrete Properties»; «Support Summary» (seis
   apartados: gunita, presión y bulones de perímetro y de frentes, «No … on Perimeter» si no hay); «Wedge Information»
   con los campos elegidos. Botones «Filter Headings» y «Filter Wedge Info» a su lado. Se guarda en HTML o en texto, se
   imprime, se copia y se abre en el navegador. Aquí el mismo esqueleto con lo que añade el borrador (sección y
   superficies, agua, tensiones, escalado y filtros, probabilístico, imágenes), en el orden de RF-2.
2. **La tabla de cuñas del informe**, como la de la referencia (captura 075): un campo por fila y una cuña por columna
   (seis cuñas y hasta 24 campos caben en una página así, no al revés); un campo por junta da tres filas («— J1»,
   «— J2», «— J3»), como la ventana «Wedge Information» de la 005. La cabecera de cada columna, «Roof [8]», con un
   cuadrado del color de la cuña en las vistas (se distingue sin color por el nombre y el número). La hoja de cálculo
   y el CSV de RF-10, al revés: una fila por cuña y una columna por campo (y por junta), que es lo que una hoja ordena
   y filtra.
3. **Mismos números que la lista.** Cada celda del informe es el texto de `value_text` de la 005 (los decimales de
   OGR-CoreBlock 012, «Stable», «Unreachable», «—»): el test compara texto con texto. El CSV y la hoja escriben el
   mismo número sin la unidad (que va en la cabecera).

**Informe (RF-1 a RF-8, RF-15)**

4. **Dónde se hace.** El informe se construye en la API, sin ventana, a partir de las operaciones `*_get` (cada parte
   del modelo en unidades internas) y del resultado: un documento de apartados con tablas de pares, rejillas, párrafos
   y notas, que se escribe en HTML o en texto. Las palabras pasan por un traductor que se le da: la ventana le da el
   suyo (idioma activo, RF-8); la API escribe en inglés, como todas sus operaciones (la 015 decidirá si su servidor
   ofrece otro idioma). Las unidades, las del proyecto.
5. **La vista.** «Info Viewer»/«Informe» es una página del selector de vistas (la referencia la abre como otra pestaña)
   con Ctrl+I, el atajo de la referencia: un visor de texto enriquecido de solo lectura, que se rehace cuando el
   proyecto o sus resultados cambian, en los colores del tema. **Ctrl+I pasa del «Wedge Information...» de la 005** (su
   RF-22: la ventana hacía de tabla completa «hasta el informe de la 014»), que se queda en «Analysis» sin atajo, para
   copiar la tabla de un vistazo.
6. **El resumen del proyecto** (era de la 001, su decisión 14) es una parte nueva del modelo, `summary` (título, autor,
   empresa, fecha y comentarios, texto libre), en una página «Project Summary» de «Project Settings», como la
   referencia. Va con el paso «Project settings» y queda fuera de la huella (no cambia ninguna cuña). La fecha es un
   texto que escribe el usuario (la página tiene «Today»/«Hoy»): un proyecto nuevo no la pone sola, para que dos
   proyectos por defecto sean iguales byte a byte (001). El apartado añade el fichero, la versión del programa y de
   OGR-CoreBlock, las unidades, el tipo (determinista o probabilístico) y el modo (túnel o pozo), las cuñas calculadas
   (de perímetro y de frente o solo de perímetro), la terna, lo que no se usa (decisión 8) y, destacados (B5), el FS
   mínimo y la presión máxima necesaria con la cuña que los da (`critical` del resultado).
7. **Los apartados** tienen clave y orden fijos: `summary`, `general`, `seismic`, `section`, `joints`, `properties`,
   `water`, `stress`, `scaling`, `bolts`, `shotcrete`, `support`, `wedges`, `probabilistic`, `images`. «Filter
   Headings» elige cuáles salen. La elección se guarda con el proyecto (RF-4) en una parte nueva, `report`, fuera de la
   huella, y se cambia en un paso «Report settings» (como las opciones de las vistas de la 011).
8. **Lo que no se usa (RF-3)**: el sismo apagado; el agua sin presión en ninguna propiedad de la terna y sin puntos en
   la rejilla; las tensiones apagadas; el escalado sin ningún límite, sin longitud de túnel y con todas las juntas de
   continuidad infinita, y los filtros sin aplicar; las propiedades de bulón y de gunita que ningún elemento instalado
   usa (la referencia lista la propiedad 1 aunque no haya bulones: aquí no, para que el anejo no hable de bulones que
   no hay); el sostenimiento sin nada instalado; el probabilístico en un análisis determinista; las imágenes sin
   ninguna vista elegida. Un apartado sin uso no sale, y la línea «Not used» del resumen lo nombra. Se separan de los
   apartados quitados con «Filter Headings», que no se nombran.
9. **Campos de cuña del informe.** La parte `report` guarda también los campos de la tabla del informe (RF-4), por
   defecto los del panel por defecto (FS, peso, presión necesaria, modo). Se eligen con «Report Wedge Data...»
   (también en el panel de la vista) con un botón «As in the Panel» que copia los del panel. El filtro del panel sigue
   siendo una preferencia del usuario (005, decisión 9): lo que el usuario mira en pantalla en todos sus proyectos no es
   lo mismo que lo que entrega en el anejo de este. Una lista vacía (escrita a mano o por la API) usa los campos por
   defecto y el informe lo dice (caso límite).
10. **Lo favorable (RF-5, B11).** En cada cuña en la que actúa, una fila «FS without …» bajo el FS: sin tensiones in
    situ (`fs_without_stress` de la 008), sin sostenimiento (`fs_unsupported` de la 009), sin cohesión (la cohesión y
    la resistencia a tracción de Mohr–Coulomb a cero en las propiedades de la terna) y sin escalado (sin límites, sin
    longitud de túnel y con continuidad infinita: la cuña mayor). Las dos últimas las calcula el informe con
    `compute_wedges` sobre una copia del proyecto (dos cálculos más, ~40 ms cada uno en el Tutorial 01); solo cuando la
    terna tiene cohesión o alguna cuña está escalada. El FS de esas cuñas lleva «†» y una nota bajo la tabla dice qué
    es. La 007 ya avisa del agua que sube el FS (`water_raises_fs`): su nota se repite en el informe.
11. **Probabilístico (RF-6).** Método, muestras, semilla usada (la del resultado, también con semilla al azar),
    escalado por posición, todas las ternas; una tabla de variables (nombre, distribución y parámetros, la dispersión
    de Fisher de las juntas); una tabla por tramo y por cuña de frente con muestras, válidas, que rompen, probabilidad
    de rotura y de deslizamiento (`probability_view`). La tabla de cuñas es la del cálculo con los valores medios (la
    012 la llama «cuñas medias») o la de la muestra elegida en la ventana, con una nota que dice cuál.
12. **Imágenes (RF-7)**: la parte `report` guarda las vistas elegidas (ninguna por defecto). Dibujarlas necesita la
    ventana (la exportación de la 011, su decisión 38), así que solo la ventana las añade, y solo al guardar, imprimir,
    copiar o abrir en el navegador (dibujar cada vista en cada cambio sería lento): la vista del informe dice cuántas
    se añadirán. Cada una se dibuja en el tamaño de la vista en la ventana, como «Export Image...» a 1×; una vista que
    no se puede mostrar se deja fuera con su motivo. La API dice que las imágenes las añade la ventana.
13. **Claro al imprimir.** El HTML guardado, el PDF, la impresión y la copia van siempre en colores claros (texto oscuro
    sobre blanco); la vista del informe en pantalla sigue el tema.

**Salidas del informe (RF-9) y API**

14. **Duda 2: el PDF con Qt.** El PDF se escribe con el documento de texto de Qt y su escritor de PDF (A4, márgenes de
    15 mm, texto seleccionable): Qt ya es dependencia (LGPL, compatible con AGPL) y no hace falta otra. La impresión
    con la vista previa de Qt; la copia, HTML y texto a la vez; el navegador, un fichero temporal abierto por el
    sistema (sin red). El texto (.txt), como la referencia.
15. **Operaciones de la API**: `report_get` (los apartados, campos e imágenes elegidos y qué apartados no se usan),
    `report_set` (paso «Report settings»), `report_generate` (HTML o texto, y lo escribe si se da una ruta),
    `wedges_export` (CSV o .xlsx según la extensión), `workbook_export`, `dxf3d_export`, `exchange_export`; el resumen
    del proyecto va con `settings_get` y `settings_set`. El PDF y la impresión solo desde la ventana (necesitan Qt, que la
    API no importa: 001, RF-4).

**Exportación de datos (RF-10 a RF-14, RF-16)**

16. **El CSV**: coma y punto decimal fijos, UTF-8, como los demás CSV del programa (005, RF-32; 012, RF-24; 013,
    RF-7). El borrador decía «según el idioma o fijos a elegir»: un CSV que cambia de separador con el idioma de la
    interfaz se lee distinto en cada idioma, y la hoja de cálculo ya lleva números.
17. **Duda 3: .xlsx sin dependencia nueva.** La hoja de cálculo es obligatoria (la referencia exporta a hoja de cálculo
    desde el analizador, el probabilístico y el barrido; la 012 y la 013 la pasaron aquí), escrita con un escritor
    propio de Office Open XML (un ZIP de XML, ECMA-376) con la biblioteca estándar, como el DXF de la 002 (decisión de
    la propietaria del 2026-12-08: sin dependencias nuevas para formatos de intercambio). Números como números, textos
    como cadenas, la primera fila en negrita. Las exportaciones de la 012 (muestras, vista de probabilidad) y de la 013
    (lista crítica, rejilla) escriben .xlsx cuando la ruta lo pide, con las mismas filas que su CSV (RF-16).
18. **El libro del proyecto (RF-11)**: hojas «Summary» (resumen, datos generales, ajustes), «Joints» (juntas y
    propiedades), «Field Stress», «Support» (propiedades y elementos instalados), «Wedges» (la tabla de RF-10 con todos
    los campos) y una por cuña («Roof [8]»: cada campo en una fila, los de junta en tres columnas). Los nombres de hoja
    pasan por el traductor y se recortan a 31 caracteres sin `[]:*?/\` (los corchetes del número pasan a paréntesis).
    La 015 llamará a la misma función para el cálculo por lotes.
19. **El DXF 3D (RF-12)**: DXF R12 en texto, como el 2D de la 002; cada cara convexa de la escena 3D de la 011 en
    triángulos `3DFACE` (en abanico desde su primer vértice, como la vista 3D) y cada bulón en una `LINE`. Lo que sale es
    la escena: la forma final de cada cuña (recortada y escalada: sus caras del resultado), las de frente en los
    extremos del túnel dibujado, sin la separación de las vistas. La visibilidad, la de la ventana (cuñas: todas, de
    perímetro, de frente, FS < diseño, elegidas, ninguna; bulones: los que cruzan cuñas, todos, ninguno, y el modo de
    rotura elegido); la API la recibe como argumentos (por defecto todas las cuñas y los bulones que cruzan cuñas).
20. **Coordenadas (RF-13)**: locales por defecto (la referencia solo tiene estas: «the Opening Section is parallel to
    the XY plane, and the Tunnel Axis is aligned with the Z-axis»; su ayuda) o globales (x Este, y Norte, z arriba: la
    escena ya está en ellas). Local = marco · global (001 y 003: el origen es el mismo).
21. **Capas**: `EXCAVATION`, `GROUND_SURFACE`, `TRUNCATION_SURFACE`, `WEDGE_<n>_<NOMBRE>` (p. ej. `WEDGE_8_ROOF`, el
    nombre inglés de la 003 sin espacios), `BOLTS` (los bulones que no actúan en una cuña) y `BOLTS_<n>` (los que actúan
    en la cuña n). Nombres fijos ASCII, los mismos en todos los idiomas (un formato de fichero, como `SECTION` en la 002),
    con el color ACI más próximo al de la vista. El caso límite de caracteres no admitidos no puede darse.
22. **Duda 1: el JSON de intercambio (RF-14).** Ningún programa de la suite lo lee hoy (OGR FEM2D y OGR SupraBlock no
    tienen importación de bloques). Se define uno pequeño y versionado, «ogr-block-exchange» versión 1, con lo que la
    referencia exporta para su programa 3D (su ayuda: geometría del túnel, peso específico, juntas de la terna,
    propiedades, unidades y norma de diseño): sección local, eje (trend, plunge, túnel o pozo), longitud, pesos
    específicos, todas las juntas con su propiedad, la terna, las propiedades (modelo y parámetros) y la norma; unidades
    internas (m, kN, kPa, grados) escritas en el fichero. Su forma está en el docstring de la operación y en el plan.
    Quien lo lea lo pedirá por escrito.
23. **Qué escribe cada exportación**: las cuñas válidas del resultado (las de la tabla del informe), con el número de la
    cuña escalada con su «s» (010, RF-8).
24. **Escritura atómica** (001, RF-10, `write_file`): un fichero abierto por otro programa no se puede reemplazar, el
    anterior queda como estaba y el mensaje lo dice («… could not be written: is it open in another program?»); el
    informe sigue en la ventana.

**Casos y validación**

25. **Sin cuñas o sin resultado.** Sin cuñas válidas, la información de cuñas dice «No wedges form» y lista cada código
    de `not_formed` con su motivo; el resumen no tiene FS mínimo. Un resultado desfasado o sin calcular se calcula
    como en `wedges_get`; si falla, el informe sale con los datos de entrada y el mensaje del fallo.
26. **Norma de diseño**: datos generales dan su nombre y sus coeficientes (los quince de OGR-CoreBlock C-009) cuando no
    es «none», y el FS de diseño; con una norma el FS es un factor de sobrediseño (003, RF-24) y el informe lo dice.
27. **El tamaño de las tablas largas**: la sección se da por sus vértices (todos), la rejilla de agua por sus puntos
    (todos), los elementos de sostenimiento uno por fila; no se resume nada (el revisor lo necesita para repetir el
    cálculo, H2).
28. **Acciones** (regla 3): «View → Info Viewer» (Ctrl+I) con el selector; «File → Save Report...», «File → Print
    Report...» y las exportaciones, entradas de «File» como las de la 002 y la 011, sin submenú («Export Wedge
    Table...», «Export Project Workbook...», «Export 3D DXF...», «Export Exchange Data...»); «Edit → Copy Report»,
    «View → Open Report in Browser»; «Analysis → Report Headings...», «Analysis → Report Wedge Data...»,
    «Analysis → Report Images...». Las del informe en gris con su motivo cuando no hay sección; la copia y la impresión
    funcionan con el informe en cualquier vista.
29. **El panel de la vista** del informe: «Report Headings...», «Report Wedge Data...», «Report Images...», «Save
    Report...», «Print Report...», «Copy Report» y «Open in Browser», y una línea de estado (resultado actual o
    desfasado, imágenes que se añadirán).
30. **Formato 14**: las partes `summary` y `report`. Un fichero de la versión 13 abre con las dos por defecto (resumen
    vacío; todos los apartados, los campos por defecto, ninguna imagen). Las dos quedan fuera de la huella.
31. **Regla 9**: el informe y los ficheros exportados no nombran el programa de referencia; un test pasa por la muestra
    de nombres de OGR-CoreBlock (`rule9.sample()`) cada fichero que escribe esta spec.
32. **Igualdad (RNF)**: Tutorial 01, todos los campos: cada celda del informe en texto `==` a `value_text` de la 005 para
    esa cuña y ese campo; el CSV `==` a lo mismo sin la unidad; la hoja, los mismos números.
33. **DXF**: las caras de cada cuña releídas forman un sólido cerrado cuyo volumen (teorema de la divergencia) es el del
    cálculo por lotes de la referencia (`QUICK_START_WEDGES`) a 1e-9 relativo en las de perímetro; en las de frente,
    a 1e-4 (*hallado al implementar*: la referencia las busca numéricamente y se queda por debajo del volumen exacto,
    43,98003 frente a 43,98333 m³, la anomalía ya anotada en la decisión 6 de la 005), y el del resultado a 1e-9; cada vértice releído está a < 1e-9 m de
    uno de la cuña de la escena; las globales, multiplicadas por el marco, dan las locales a 1e-9 m. Una cuña recortada
    (tutorial de superficies de la 006) y una escalada (tutorial de escalado de la 010) se exportan con el volumen del
    resultado.
34. **Hoja de cálculo**: el test la abre con `zipfile` y lee sus XML (independiente del escritor: espacios de nombres
    de ECMA-376); los números `==` a los del CSV.
35. **Rendimiento**: el informe del Tutorial 01 (todos los apartados y campos, con los dos recálculos de lo favorable) en
    menos de 2 s (test con tiempo); con dos imágenes en la ventana, menos de 5 s.
36. **Lo que sobra del borrador.** «Nombres de capa con caracteres no admitidos» no puede darse (decisión 21); el
    separador «según el idioma» se fija (decisión 16); «imágenes de las vistas abiertas» pasa a «las vistas elegidas»
    (decisión 12), porque una vista abierta en la sesión no es algo que el usuario elija para su anejo.

**Hallado al implementar (regla 6)**

37. **Tres claves con dos traducciones**, de specs anteriores (no se tocan aquí): «{path}: «{found}» is not one of:
    {allowed}» (`es_messages` «no es ninguno de», `es_support` «no es uno de»), «circle» (`es_section` «círculo»,
    `es_views` «un círculo») y «Data Type» (`es_probabilistic` «Tipo de dato», `es_orientation` «Dato»). El diccionario
    unido se queda con la última, así que en una de las dos pantallas se lee la otra. El test de choques de
    `test_i18n.py` solo miraba los diccionarios hasta la 008; esta spec le añade el suyo (sin choques) y deja los tres
    para que la propietaria decida. **Resuelto el 2026-12-12** con lo que eligió la propietaria: «no es ninguno de»
    (se quita la entrada de `es_support`); el círculo de las anotaciones tiene su clave, «circle annotation» («un
    círculo»), y «circle» queda para la orden de la sección («círculo»); «Tipo de dato» en el gráfico probabilístico y
    en el de orientación del túnel (se quita «Dato» de `es_orientation`). El test de choques mira ahora todos los
    diccionarios `es_*`.
38. **Los tests de tiempos de arranque (001) y de escalado (010)** fallan de vez en cuando en esta máquina (5,2 s frente
    a 5 s; 613–656 ms frente a 600 ms), también con el código de antes de esta spec (medido con `git stash` el
    2026-12-11): no es de este cambio.

**Corrección del 2026-12-12 (revisión de un PDF por la propietaria)**

39. **El PDF y la impresión con páginas propias.** La impresión de Qt de un documento sin páginas añade 2 cm de margen
    por lado a los 15 mm de la página: el texto quedaba en 14 cm de ancho en un A4, las vistas (680 px, los 18 cm de
    la página) salían cortadas por la derecha y las tablas partían las palabras («sostenimie-nto»). Además el título
    de una vista podía quedar al pie de una página y su imagen en la siguiente. Ahora el documento se maqueta en las
    páginas del propio dispositivo (su área útil, a 96 px por pulgada, la unidad de la ventana), un documento más
    ancho se dibuja más pequeño en lugar de cortarse, el título de una vista pasa a la página siguiente con ella y
    cada página lleva «n / total» al pie (`gui/report_print.py`, para el PDF y para la vista previa de impresión). En
    el HTML, la vista y su título van en un bloque con `page-break-inside: avoid`, que respeta el navegador al
    imprimir. Descartado: la impresión de Qt con tamaño de página fijado, que quita los márgenes de 2 cm pero no
    numera las páginas ni junta título e imagen. Los métodos de eficiencia del bulón se nombran como en el editor de
    OGR-CoreBlock («Linear Tension/Shear», «Binary (1 in modes A–D, 0 in E and F)»), no «Linear» y «Binary».
    La fila de cabecera de una tabla es su cabecera (`<thead>`): Qt no la parte entre páginas (la cabecera de la tabla
    de cuñas quedaba con «Hastial» al pie de una página y «inferior derecho [3]» en la siguiente) y la repite en cada
    página que ocupa la tabla, como hace el navegador al imprimir; la línea sobre una tabla (su título) pasa a la
    página siguiente con ella, como el título de una vista, y el título de una sección pasa con lo que encabeza
    («Imágenes de las vistas» quedaba solo al pie de una página; en el HTML, `page-break-after: avoid`).

**Cambio del 2026-12-19 (R01-17 de la Revisión 01)**

40. **El tope de Barton-Bandis en la tabla de cuñas (spec 005, decisión 12).** El panel de cuñas y la tabla de
    información de cuñas dicen en qué juntas se limitó a 70° el ángulo de Barton-Bandis; el informe no lo decía, y una
    cuña con juntas rugosas daba un FS fijado por el tope sin nota. La tabla de cuñas lleva ahora la fila «Barton-Bandis
    Angle» («Limited to 70° on J1, J3»; «—» en las demás), después de «Truncated by» y solo cuando el tope actúa en alguna
    cuña, como en la información de cuñas; mismas claves y mismo texto (`api/report/fields.py`,
    `angle_limited_text`). Descartado: un campo nuevo de la lista de campos de la 005, que son números con unidad que se
    eligen; esto es una nota, como el recorte. La hoja de cálculo y el CSV, que exportan campos, no cambian; el dato va
    en los datos de cada cuña de la API (`angle_limited`).

**Cambio del 2026-12-21 (R01-06 de la Revisión 01)**

41. **La posición no única en la tabla de cuñas (spec 005, decisión 20; spec 010, decisión 32).** Como el tope de
    Barton-Bandis (decisión 40): una fila «Position»/«Posición» al final de la tabla, solo cuando alguna cuña no tiene
    una posición única, con el texto corto de «Wedge Information» («Not unique: along 4.77 m; its FS depends on it (spot
    bolt)»; «—» en las demás), de `api/report/fields.py` (`position_text`). El dato, en los datos de cada cuña de la API
    (`position_range`, `position_bolts`); la hoja de cálculo y el CSV, que exportan campos, no cambian.

**Cambio del 2026-12-23 (R01-38 de la Revisión 01)**

42. **El área de junta que se abre, en la tabla de cuñas (spec 008, RF-25, RF-26, decisión 31).** Una fila «Open Joint
    Area»/«Área de junta abierta» detrás de «Truncated by» y antes de la de Barton-Bandis, solo con tensiones, con el % de cada
    cuña y el aviso corto en las que lo llevan, de `api/report/fields.py` (`open_area_text`), como en «Wedge Information». Las
    notas del resultado, que el informe ya repite, dicen el porqué. La hoja de cálculo y el CSV, que exportan campos, no cambian.

**Cambio (2) del 2026-12-23 (R01-24 de la Revisión 01)**

43. **Los valores característicos, en el informe y en el libro (spec 005, decisión 27).** El informe repite las notas del
    resultado y lleva la nueva sin más. El libro no las llevaba: la de la norma va al final de «Summary», porque sus hojas de
    cuñas dan el peso y las fuerzas sin otro sitio donde decirlo. El CSV sigue con su tabla sola, que otro programa lee.

## Dudas abiertas

Ninguna: las tres del borrador se cierran en las decisiones 22 (JSON de intercambio), 14 (PDF con Qt) y 17 (.xlsx sin
dependencia).
