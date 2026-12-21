# Spec 015 — API, servidor MCP, cálculo por lotes y automatización

> Estado: aprobada (2026-12-12) tras la reevaluación. La propietaria pidió reevaluarla contra el código, la
> bibliografía y la documentación, y seguir con plan, tareas e implementación hasta completarla. Las tres dudas
> abiertas se cierran con la evidencia de la referencia y del código en «Decisiones de la reevaluación» (1 a 40), para
> su revisión.
>
> **Hecha (2026-12-12).** Validada (`tasks.md`, «Validación»): T1–T17 hechas; la propietaria dio el OK para cerrarla y
> pasarla a `spec/completed/`.
>
> **Cambio del 2026-12-14** (tras cerrarla, a petición de la propietaria, por el aviso de OGR-CoreBlock
> `../../Promps/2026_12_14_coreblock_avisa_infrablock_y_suprablock_v0.1.7_automatizacion.md`): la maquinaria de la
> automatización (mensajes, llamada por nombre, trabajos, canal con la ventana, servidor MCP y su lado en la ventana)
> pasa a ser la de OGR-CoreBlock `v0.1.7` (C-017), y con ella cambia lo que ve un agente: el servidor MCP solo escribe
> dentro de su carpeta de trabajo (RF-24), sus herramientas son de mundo cerrado (RF-25), un «cancelar» del agente no
> para lo que lanzó el usuario (RF-26) y sus peticiones esperan a que acabe (RF-27). RF-10 da la carpeta resuelta.
> Decisiones 41 a 52; tareas T18 a T27. Validado el 2026-12-14 (`tasks.md`), con la demostración manual del
> diálogo con un agente (decisión 51) dada por buena por la propietaria.
>
> **Cambio del 2026-12-20** (tras cerrarla, a petición de la propietaria): defecto de la Revisión 01 (R01-29), del lado
> inseguro. La hoja del tutorial de automatización determinista, con la propiedad de junta en «Sin agua» (como nace un
> proyecto nuevo), calculaba los tres túneles en seco y el registro empezaba por «No errors found»: las decisiones 23
> y 29 y el caso límite del agua lo daban por bueno con una nota. Ahora un valor que la ejecución no aplicaría es
> siempre un error de su fila, que no se calcula, y el dato dice qué hay que activar; las marcas de uso se corrigen y
> el diálogo explica la cursiva. Decisiones 53 a 58; tareas T28 a T33.
>
> **Cambio (2) del 2026-12-21** (tras cerrarla, a petición de la propietaria; Revisión 01, R01-28): lo que escriben el
> lote y la automatización se nombra en el idioma del traductor (decisión 59), y `project_new` lo recibe para los
> nombres de un proyecto nuevo (spec 001, decisión 57). Tarea T34. Sin cambio del contrato del servidor MCP.

## Dependencias

> **Se comprueban antes de empezar cualquier fase de esta spec** (clarificación,
> plan, tareas, implementación), como dice la regla 10 de `AGENTS.md`. Si una
> dependencia **dura** no está hecha, no se empieza: se avisa a la propietaria
> con la lista de lo que falta. Una **blanda** no bloquea: la spec se hace sin
> ella y la conecta cuando llega (el plan dice cómo). Antes del plan, además, la
> spec se **reevalúa** contra el estado actual del código y de las specs de las
> que depende (`/sdd-clarify`): el software avanza y lo escrito hoy puede haber
> quedado atrás.

Fase 7 del roadmap de Block (`../../00_ROADMAP.md` desde la carpeta del
repositorio; no se versiona).

| Dependencia | Dónde | Tipo | Hecha cuando |
|---|---|---|---|
| I-001 Ventana, proyecto y esqueleto del programa | este repositorio | **dura** | `001-ventana-proyecto-y-esqueleto` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-005 Cuñas de perímetro y de frente | este repositorio | **dura** | `005-cunas-de-perimetro-y-de-frente` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-014 Informe y exportación | este repositorio | **dura** | `014-informe-y-exportacion` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-002 a I-013 (los datos y los cálculos que la API expone) | este repositorio | blandas | RF-1 y RF-2 exponen lo que cada una dejó en la API; las doce están hechas |
| C-017 Automatización común (solo para el cambio del 2026-12-14) | OGR-CoreBlock | **dura** | el roadmap de OGR-CoreBlock la marca «Hecho» y `pyproject.toml` fija la `v0.1.7` o una posterior |

Comprobada el 2026-12-12: I-001, I-005 e I-014 (y las blandas I-002 a I-013) están en `spec/completed/` y el roadmap
las marca «Hecho». Esta spec no pide nada a OGR-CoreBlock: usa la `v0.1.4` fijada. El mapa del roadmap de Block (fila
I-015: «—; I-001, I-005, I-014») coincide con esta tabla.

La necesitan (dependencia dura): ninguna.

Comprobada el 2026-12-14 para el cambio: la propietaria decidió empezarlo ese día aunque el roadmap de OGR-CoreBlock
aún decía de C-017 «Implementada y validada» (regla 10); al comprobarlo antes de la reevaluación, el mismo día, ya la
marca **«Hecho» (2026-12-14), versión 0.1.7**, y `pyproject.toml` fija la `v0.1.7` (commit `bac9e8c`, suite en
verde: 1062 pasados).

Reevaluación del cambio: 2026-12-14 (`/sdd-clarify`), contra la spec C-017 (`spec/completed/017-automatizacion-comun/`
de OGR-CoreBlock: E1–E5, R1–R20, RF-1 a RF-58), su `CHANGELOG.md` (`v0.1.7`: lo estable, los ocho códigos y la guía
de adopción), el código de la `v0.1.7` instalado en el `.venv` (`ogr_coreblock.automation`, `.automation.mcp`,
`ogr_coreblock.ui.agent_bridge`) y nuestras copias de hoy (`core/messages.py`, `api/catalog.py`, `api/ops/__init__.py`,
`api/language.py`, `api/jobs.py`, `api/bridge.py`, `mcp_server/server.py`, `mcp_server/cli.py`,
`gui/agent_bridge.py`, `client.py`) con sus tests. Decisiones 41 a 52.

Última reevaluación antes del cambio: 2026-12-12 (`/sdd-clarify`), contra las specs 001 a 014 terminadas y su código (la API de la 001
con sus 97 operaciones de las specs 001 a 014 en `api/ops/`, la tabla `OPERATIONS` y `call`, el espacio de trabajo,
los mensajes del núcleo como plantillas inglesas con su traducción en `i18n/`, el historial por instantáneas, el
anfitrión del cálculo con sus análisis largos y a demanda, la instancia única por canal local de la 001 —su decisión
20—, el libro del proyecto de la 014 —su RF-11, «la misma función que llamará el cálculo por lotes de la 015»—, la hoja
de cálculo propia de la 014 —su decisión 17— y las imágenes de las vistas que dibuja la ventana —su decisión 12—, el
`mcp` 2.3 instalado en el `.venv` por el extra `[mcp]`), la ayuda del programa de referencia («Batch Compute»,
«Overview of Automate from Excel», «Automate from Excel: Deterministic/Probabilistic Analysis», Tutoriales 12, 13, 14
y 17), sus ejemplos instalados (libros de resultados y registro de errores de los Tutoriales 12 a 14) y el análisis de
su interfaz (`02_menus_y_barras.md`), todo en `../Referencias/`; y los servidores MCP de OGR Data y OGR Slip2D.

## Contexto y objetivo

Un análisis de cuñas se repite muchas veces: con cada sección de un proyecto, con cada orientación de
un tramo, con cada profundidad de un pozo. El programa de referencia tiene «Batch Compute» (calcula una
cola de ficheros y escribe un libro de resultados por fichero: hoja general, de tensiones y una por
cuña) y «Automate from Excel» (una plantilla de hoja de cálculo en la que cada fila es un caso y cada
columna un dato; escribe los resultados, guarda opcionalmente cada caso como proyecto y deja un
registro de errores por celda) (análisis de interfaz del programa de referencia, `../Referencias/`,
capturas 010, 015; su ayuda, «Automation»; Tutoriales 12, 13, 14 y 17). En la suite, además, todo
programa tiene una **API sin ventana** con operaciones con nombre y un **servidor MCP** con una
herramienta por operación, como OGR Data y OGR Slip2D. Esta spec define esa API, el servidor, el
cálculo por lotes y la automatización desde hoja de cálculo, mejorándola: el usuario elige qué datos
varían por filas en lugar de una plantilla fija.

## Usuarios / actores

- Geotécnico que estudia muchas variantes sin repetir clics.
- Programador o ingeniero que usa el programa desde Python.
- Un agente de IA que maneja el programa por MCP.

## Historias de usuario

- H1: Como geotécnico quiero calcular de una vez todos los proyectos de una carpeta y tener sus
  resultados en una hoja.
- H2: Como geotécnico quiero una hoja en la que cada fila cambie el eje, el buzamiento de una junta o
  la cota del freático, y recoger el FS y la presión de cada cuña por fila.
- H3: Como programador quiero abrir un proyecto, cambiar datos, calcular y leer resultados desde
  Python sin ventana.
- H4: Como agente quiero las mismas operaciones por MCP, y ver los cambios en la ventana si está
  abierta.

## Requisitos funcionales (EARS)

**API**

- **RF-1** (ubicuo): EL SISTEMA tendrá una API sin ventana con operaciones con nombre para crear,
  abrir, guardar, cerrar y listar proyectos y para leer y cambiar cada dato de las specs 002 a 014 (decisiones 5, 6).
- **RF-2** (ubicuo): EL SISTEMA tendrá operaciones de cálculo (cuñas, tensiones, probabilístico,
  combinaciones, barrido de orientaciones, lotes, automatización) y de resultados (lista de cuñas, datos de una cuña,
  resultados por tramo, lista crítica, informe, exportaciones de la spec 014).
- **RF-3** (ubicuo): EL SISTEMA validará cada operación con las mismas reglas que la ventana y
  devolverá los errores con el campo, el valor y el motivo, sin excepciones sin tratar (decisión 7).
- **RF-4** (ubicuo): EL SISTEMA hará que la API dé exactamente los mismos resultados que la ventana
  para el mismo proyecto.
- **RF-5** (ubicuo): EL SISTEMA hará que cada operación que cambia el proyecto entre en el historial
  de deshacer, para que la ventana pueda deshacerla.
- **RF-6** (ubicuo): EL SISTEMA usará en la API las unidades internas (kN, kPa, m, kN/m³, grados) y
  lo dirá en la descripción de cada operación.
- **RF-7** (ubicuo): EL SISTEMA dará los mensajes de la API en inglés o en español según el idioma
  pedido (decisión 8).

**Servidor MCP**

- **RF-8** (ubicuo): EL SISTEMA tendrá un servidor MCP (extra de instalación, orden `ogr-infrablock-mcp`) con una
  herramienta por operación de la API, con descripción y esquema de parámetros (decisiones 12, 13).
- **RF-9** (estado): MIENTRAS la ventana del programa esté abierta, EL SISTEMA hará que las llamadas
  MCP actúen sobre sus proyectos abiertos, de modo que el usuario vea cada cambio y lo pueda deshacer (decisión 14).
- **RF-10** (ubicuo): EL SISTEMA dará una herramienta que diga dónde actúan las llamadas (ventana o
  proyectos propios del servidor) y su directorio de trabajo, resuelto como ruta absoluta (cambio del 2026-12-14,
  decisión 47).
- **RF-11** (ubicuo): EL SISTEMA devolverá en el MCP los cálculos largos como trabajos con estado,
  progreso y cancelación (decisión 16).
- **RF-12** (estado): MIENTRAS la ventana del programa esté abierta, EL SISTEMA dará por MCP una imagen de cualquier
  vista (spec 011) para que el agente la vea; sin ventana, la herramienta dirá que la imagen la dibuja la ventana
  (decisión 17).

Añadidos del cambio del 2026-12-14 (C-017 de OGR-CoreBlock):

- **RF-24** (no deseado): SI una llamada MCP da una ruta en la que la operación escribe, o junto a la que escribe sus
  resultados, y esa ruta, resuelta desde la carpeta de trabajo, cae fuera de ella, o pide guardar sin ruta un proyecto
  cuyo fichero está fuera, ENTONCES EL SISTEMA rechazará la llamada sin escribir nada y dirá la ruta y la carpeta;
  las rutas que la operación solo lee las aceptará en cualquier carpeta (decisión 44).
- **RF-25** (ubicuo): EL SISTEMA declarará todas las herramientas MCP de mundo cerrado: ninguna llega a entidades
  externas (decisión 45).
- **RF-26** (evento): CUANDO un agente cancele un trabajo que se calcula en la ventana, EL SISTEMA parará solo el
  cálculo que lanzó el canal y quitará de la cola las peticiones del agente para ese proyecto que aún no empezaron;
  nunca parará un cálculo que lanzó el usuario (decisión 48).
- **RF-27** (estado): MIENTRAS la ventana calcule algo que lanzó el usuario, EL SISTEMA hará esperar en la cola las
  peticiones del agente hasta que acabe, en vez de ejecutarlas durante ese cálculo (decisión 48).

**Cálculo por lotes**

- **RF-13** (evento): CUANDO el usuario elija «Batch Compute...»/«Cálculo por lotes...», EL SISTEMA
  permitirá añadir a una cola proyectos sueltos o una carpeta, calcularlos en segundo plano con
  progreso por fichero y Cancelar.
- **RF-14** (ubicuo): EL SISTEMA escribirá por cada proyecto un libro de resultados (el de la spec
  014, RF-11) en una carpeta con su nombre junto al proyecto, sin modificar el proyecto.
- **RF-15** (ubicuo): EL SISTEMA escribirá un libro resumen con una fila por proyecto: FS mínimo, cuña
  crítica, presión máxima y avisos.
- **RF-16** (no deseado): SI un proyecto de la cola no abre o falla, ENTONCES EL SISTEMA lo anotará en
  el registro con el motivo y seguirá con el siguiente.

**Automatización desde hoja de cálculo**

- **RF-17** (evento): CUANDO el usuario elija «Automate from Spreadsheet...»/«Automatizar desde hoja
  de cálculo...», EL SISTEMA partirá del proyecto activo y le dejará elegir qué datos varían (eje,
  longitud, FS de diseño, pesos, sismo, orientación y propiedades de cada junta, agua, tensiones,
  límites de escalado, separaciones y capacidades del sostenimiento) (decisión 23).
- **RF-18** (evento): CUANDO el usuario pida la plantilla, EL SISTEMA escribirá una hoja con una
  columna por dato elegido, con su nombre, su unidad y el valor del proyecto como primera fila.
- **RF-19** (evento): CUANDO el usuario calcule una hoja rellena, EL SISTEMA calculará cada fila como
  un caso del proyecto con esos valores y escribirá los resultados elegidos (por defecto FS, presión
  necesaria, peso, modo y altura de vértice de cada cuña) en columnas a la derecha o en otra hoja.
- **RF-20** (ubicuo): EL SISTEMA escribirá un registro de errores que diga, por celda, si está vacía,
  no es numérica o está fuera de rango, y no calculará las filas con error.
- **RF-21** (opcional): DONDE el usuario lo marque, EL SISTEMA guardará cada caso como proyecto en la
  carpeta de resultados.
- **RF-22** (estado): MIENTRAS el análisis sea probabilístico, EL SISTEMA calculará cada fila como un
  probabilístico completo y escribirá su resumen por tramo y por cuña de frente.
- **RF-23** (estado): MIENTRAS haya más de tres juntas y el usuario marque «todas las ternas», EL
  SISTEMA calculará cada fila con cada terna y dará una fila de resultados por terna.

## Requisitos no funcionales

- Validación: para el Tutorial 01, los resultados por la API, por MCP, por lotes y por la ventana son
  idénticos; una hoja de 10 filas que repite el proyecto con el eje de 0° a 90° en pasos de 10° da en
  cada fila lo mismo que calcular a mano ese eje; un lote de tres proyectos da lo mismo que calcular
  cada uno.
- Rendimiento: 100 filas deterministas sin tensiones en menos de 30 s.
- Capas: la API no importa Qt, la ventana ni `mcp` (spec 001, RF-37); el servidor MCP solo llama a la
  API. Desde el cambio del 2026-12-14, la maquinaria es la de OGR-CoreBlock (`ogr_coreblock.automation` sin Qt ni
  `mcp`, `ogr_coreblock.automation.mcp` con `mcp`, `ogr_coreblock.ui.agent_bridge` con Qt): aquí quedan las
  operaciones, el catálogo, los mensajes, la guía, las herramientas propias y los adaptadores (decisión 42).
- Contrato con los agentes (cambio del 2026-12-14): las herramientas MCP de antes del cambio quedan guardadas en los
  tests; después solo difieren en lo que dicen las decisiones 45 y 47 (decisión 47).
- Documentación: cada operación con su descripción en inglés y su ejemplo; la guía del servidor MCP
  explica las unidades y lo que cambia el número, como la de OGR Slip2D.
- Hojas de cálculo en .xlsx y CSV; sin macros. Idiomas EN/ES en la interfaz de lotes y automatización.

## UX

Guía de interfaz (`spec/constitution/guia-de-interfaz.md`): B2 (lotes en segundo plano con
Cancelar), B9 (lo que hace el MCP en la ventana se deshace: RF-5, RF-9), B12 (unidad en cada columna
de la plantilla: RF-18), lo que no se hace (ventanas que no se cierran mientras calcula).

- [ ] La acción está en un menú y en el buscador de órdenes.
- [ ] Lo deshabilitado dice por qué.
- [ ] Cada número lleva su unidad.
- [ ] El cálculo muestra progreso y Cancelar que para de verdad.
- [ ] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro.

## Casos límite

- Hoja con filas vacías intercaladas: se saltan y se anota.
- Fila que deja la sección sin cuñas: resultados «N/A» con el motivo.
- Columna de un dato que el proyecto no usa (agua con «Sin agua»): se avisa en el registro. *(Cambiado el
  2026-12-20, decisión 53: un valor distinto del del proyecto es un error de su fila, que no se calcula, con lo que
  hay que activar; el valor del proyecto pasa en silencio.)*
- Dos clientes MCP a la vez sobre la misma ventana: las llamadas se ordenan; ninguna se pierde.
- Lote con un proyecto de versión de formato posterior: se anota y se salta (spec 001, RF-18).
- Ruta de escritura con `..` o un enlace que sale de la carpeta de trabajo: se compara la ruta resuelta y se rechaza
  (RF-24).
- Guardar sin ruta un proyecto abierto desde fuera de la carpeta de trabajo: se rechaza; abrirlo, no (RF-24).
- El agente cancela mientras el usuario calcula en la ventana: el cálculo del usuario sigue; las peticiones del
  agente para ese proyecto se quitan de la cola y responden «cancelado» (RF-26).
- Un error que llega por el canal con un código que el otro lado no conoce (ventana y servidor de versiones
  distintas): `api.internal` con el código recibido (decisión 52).

## Fuera de alcance

- Lenguaje de guiones propio dentro del programa (se usa Python con la API).
- Plantillas fijas idénticas a las del programa de referencia.
- Cálculo distribuido en varios equipos.
- Un servidor MCP por red (HTTP): solo `stdio` (decisión 12).

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Igualdad entre API, MCP, lotes y ventana comprobada; Tutorial 17 rehecho con una hoja de
  automatización (freático de 0 a 90 m).
- Demostración manual de lotes y automatización en los dos idiomas.
- Cambio del 2026-12-14: RF-24 a RF-27 con su test; el contrato de las herramientas igual al guardado salvo lo de las
  decisiones 45 y 47; `check_messages` y `program_problems` sin nada; la demostración manual del diálogo de progreso
  con un agente (C-017, R14), apuntada en el aviso de OGR-CoreBlock.

## Decisiones de la reevaluación

**Evidencia**

1. **El cálculo por lotes de la referencia** (su ayuda «Batch Compute», Tutorial 12, `02_menus_y_barras.md`): «File →
   Batch Compute»; un diálogo con la cola («File Queue», botón Abrir para elegir ficheros), el avance («Completed
   Files») y los avisos («Warnings»); por cada modelo, una carpeta con su nombre junto a él con un libro «Results»
   (hoja general, hoja de tensiones, una hoja por cuña; en probabilístico, un túnel por fila). Sus ejemplos instalados
   del Tutorial 12 lo muestran con tres modelos. Aquí: la misma carpeta con el libro del proyecto de la 014 (RF-11 de
   la 014, que ya escribe resumen, juntas, tensiones, sostenimiento, escalado, probabilístico y una hoja por cuña) y,
   como mejora, un libro resumen con una fila por proyecto (RF-15).
2. **La automatización de la referencia** (su ayuda «Overview of Automate from Excel», «… Deterministic/Probabilistic
   Analysis»; Tutoriales 13 y 14 y sus ficheros): dos plantillas fijas de hoja de cálculo (determinista y
   probabilística), una hoja por grupo (general, orientación de juntas, resistencia, agua, estructura, tensiones,
   escalado), una fila por túnel con su nombre; la orientación de las juntas solo es automatizable con tres juntas y
   las propiedades con tres o menos; las superficies y la malla de agua no lo son; un registro «Error Log» por fichero
   con el número de errores, la celda y el motivo (vacía o fuera de rango), «No errors found» si no hay; guardar cada
   caso como modelo («Results<nombre>[n]»); con más de una terna, un libro por fila con una fila por terna. Aquí el
   usuario elige los datos (RF-17, mejora de la spec) en una hoja; el registro, los casos guardados y las ternas,
   como la referencia (decisiones 26 a 30).
3. **El Tutorial 17** (pozo vertical) baja la longitud a 10 m y sube la distancia del freático sobre el frente de 10 en
   10 m de 0 a 90 m, y dice que la automatización lo haría solo. La spec 007 transcribió sus resultados de los casos
   (10 m, 0 m) y (10 m, 10 m) (`tests/_reference.py`, `SHAFT_TUTORIAL`): son la validación externa de la
   automatización (regla 1): una hoja de diez filas de 0 a 90 m da en las filas 0 y 10 los números publicados y en
   cada fila lo que da el proyecto calculado con ese valor.
4. **El código de hoy.** La API de la 001 tiene 97 operaciones de las specs 001 a 014 (`api/ops/`, tabla
   `OPERATIONS`, `call`): RF-1 y RF-2 están casi enteros. Faltan: listar los proyectos abiertos; docstring en doce
   operaciones `*_get`, `undo` y `redo`; `call` deja pasar cualquier excepción; ningún idioma que no sea el inglés;
   `mcp_server/` está vacío; no hay lotes ni automatización. El `pyproject.toml` ya declara el extra `[mcp]` (`mcp`
   ≥ 2.1, < 3; licencia MIT, compatible con AGPL) y el `.venv` tiene la 2.3.

**API (RF-1 a RF-7)**

5. **Lista cerrada de operaciones** (duda 1). La división «0.1 solo deterministas / 0.3» del borrador ha quedado
   atrás: las specs 002 a 014 ya dejaron sus operaciones. La lista es la de `OPERATIONS` más las de esta spec:
   `project_list` (los proyectos abiertos), `automation_variables`, `automation_template`, `automation_run` y
   `batch_run`. Las de la ventana sola (`view_image`, decisión 17) no son de la API.
6. **Catálogo de operaciones** (`api/catalog.py`): de cada operación, su clase (`read`: no cambia nada; `edit`: un
   paso del historial; `compute`: guarda resultados, sin paso; `file`: escribe un fichero; `project`: crea, abre,
   guarda o cierra) y su **ejemplo** (los argumentos de una llamada real). Un test los ejecuta todos en orden sobre el
   proyecto del Tutorial 01: cada ejemplo funciona (la documentación no miente), cada `edit` añade exactamente un paso
   (RF-5) y cada `read` deja el proyecto como estaba. La clase da también las anotaciones MCP (solo lectura,
   destructiva).
7. **Errores** (RF-3). `call` comprueba los argumentos contra la firma antes de llamar (uno que sobra o que falta:
   `api.argument`, con su nombre) y convierte cualquier excepción que no sea un error del proyecto en `api.internal`
   (con su tipo y su texto): nunca una excepción sin tratar; la cancelación de un cálculo pasa tal cual. Un error se
   da como `{code, message, field, value, reason}`: `field`, la ruta del campo (`excavation.trend`) cuando la tiene;
   `value`, el valor rechazado cuando el mensaje lo nombra; `reason`, el texto. La validación es la del núcleo, la
   misma que usa la ventana.
8. **Idioma** (RF-7). Las operaciones siguen en inglés y la capa `api` no importa los diccionarios (`i18n`: test de
   capas de la 001, RF-4). `api/language.py` reescribe un resultado o un error con un traductor que se le da (cada
   mensaje con su código y sus campos, los términos también), como las exportaciones de la 014 reciben `tr`;
   `i18n.words(language)` da ese traductor sin Qt. Lo usan la fachada de Python (`Api(language="es")`) y el servidor
   MCP (`--language`, y la herramienta `language_set`).
9. **Python** (H3). `ogr_infrablock.client.Api`, un frente como la ventana y el servidor MCP (importa `api` e `i18n`,
   no Qt ni `mcp`): un objeto con su espacio de trabajo cuyos métodos son las operaciones
   (`api.excavation_set(p, trend=30)`), con el idioma elegido y los errores como `ApiError` en ese idioma.
10. **Igualdad** (RF-4). La ventana ya edita y calcula por las operaciones de la API (001, RF-35): un test compara las
    cuñas del Tutorial 01 por la API, por la ventana, por el MCP (cliente en memoria del SDK) y por lotes (el libro).
11. **Deshacer** (RF-5). Toda operación de clase `edit` pasa por `Document.edit` (un paso con nombre): el test del
    catálogo lo comprueba en todas; por el MCP con la ventana abierta el paso entra en el historial de la ventana y se
    deshace con Ctrl+Z (test del puente).

**Servidor MCP (RF-8 a RF-12)**

12. **Orden, transporte y directorio** (duda 3). `ogr-infrablock-mcp` (y `python -m ogr_infrablock.mcp_server`), por
    `stdio`, con `--workdir` (por defecto, la carpeta actual, como OGR Data: una ruta relativa de cualquier
    herramienta se toma desde ahí), `--language en|es`, `--log-file`, `--no-window` (no se conecta a la ventana) y
    `--version`. Sin el SDK instalado dice cómo instalar el extra y sale con el código 3. Nada por la salida estándar,
    que es el protocolo.
13. **Herramientas generadas de las operaciones**, no escritas a mano: el esquema sale de la firma de cada operación
    (los tipos, por el SDK), la descripción de su docstring con una línea de unidades (RF-6) y la de cada parámetro de
    una tabla de parámetros comunes (`project_id`, `compute`, `path`…) o del propio docstring, que nombra los demás (un
    test lo exige). Los parámetros que no se pueden mandar (funciones de cancelación, avance, traducción) no se
    publican. Escribirlas a mano (OGR Data, OGR Slip2D) daría 102 herramientas que se separan de la API: el test de
    OGR Data lo vigila; aquí no puede pasar. `project_id` se puede omitir con un solo proyecto abierto. Se añaden las
    propias del servidor: `server_info`, `language_set`, `job_get`, `job_cancel`, `job_list`, `view_image`; la guía
    corta va en las instrucciones del servidor y la entera como recurso `ogr-infrablock://guide`.
14. **La ventana como destino** (RF-9). La ventana abre al arrancar un canal local del sistema (tubería con nombre en
    Windows, socket Unix en los demás), con la dirección y una clave aleatoria en un fichero de descubrimiento en la
    carpeta de ajustes del usuario, solo legible por él, y lo cierra al salir. El servidor MCP, en cada llamada, mira
    si hay ventana: si la hay, le manda la operación y sus argumentos; si no, la hace en sus proyectos propios. Ningún
    puerto ni red (AGENTS.md; como la instancia única de la 001, su decisión 20): la biblioteca estándar
    (`multiprocessing.connection`) autentica con la clave. Descartado el TCP local con testigo de OGR Slip2D: abre un
    puerto.
15. **Lo que hace la ventana con una llamada.** La ejecuta en su hilo, una cada vez y en el orden de llegada (dos
    clientes: se ordenan, ninguna se pierde), con la misma `call` de sus acciones; después: un proyecto nuevo o abierto,
    en su ventana; uno cerrado, su ventana cerrada; otro cambio, la ventana del proyecto lo muestra y calcula como
    tras un cambio suyo (con «Autocompute» si está activo). Los cálculos largos corren con el diálogo de avance de la
    ventana, que tiene Cancelar.
16. **Trabajos** (RF-11). `compute`, `orientation_compute`, `combinations_compute`, `batch_run` y `automation_run`
    corren en un hilo del servidor: si terminan en 2 s se responde el resultado; si no, `{job_id, state: running}`.
    `job_get` da el estado (`running`, `done`, `failed`, `cancelled`), el avance (hecho y total; por la ventana no se
    conoce: `null`), el resultado o el error; `job_cancel` lo para (por la ventana, como su Cancelar); `job_list` los
    lista. Mientras un trabajo calcula sobre los proyectos propios, las demás llamadas esperan su turno.
17. **Imágenes** (RF-12). `view_image(view, project_id)` devuelve el PNG de una vista de la 011 (`section`,
    `stereonet`, `wedges3d`, `multi`, `ends`, `front_perspective`, `perimeter`, `end`, `axis_plot`,
    `probability`) dibujado por la ventana, como las imágenes del informe (014, decisión 12); la ventana vuelve a su
    vista. Sin ventana dice que la imagen la dibuja la ventana y que se abra el programa: la API no dibuja (núcleo y
    API sin Qt; la 014 llegó a lo mismo con las imágenes del informe). El RF-12 pasa a ser de estado.

**Cálculo por lotes (RF-13 a RF-16)**

18. **`batch_run(paths, summary_path)`**: cada ruta es un `.ogrib` o una carpeta (sus `.ogrib`, sin subcarpetas). Cada
    proyecto se abre en un espacio de trabajo propio del lote (nunca en los de la ventana: el fichero no cambia y nada
    se guarda), se calculan sus análisis activos (también el probabilístico; el barrido de orientaciones es a demanda y
    no entra) y se escribe `<carpeta del proyecto>/<nombre>/<nombre>.xlsx` con `workbook_export` (014, RF-11).
19. **El resumen** (RF-15), en .xlsx o CSV por su sufijo (por defecto `batch summary.xlsx` en la carpeta del primer
    proyecto): una fila por proyecto: proyecto, fichero, estado («Computed», «Failed», «Not opened», «Not computed»),
    FS mínimo y su cuña, presión necesaria máxima y su cuña (en las unidades del proyecto, con la unidad en la
    cabecera), probabilidad de fallo máxima (si es probabilístico), avisos (notas del resultado y análisis que fallaron)
    y el libro escrito.
20. **Errores** (RF-16): un fichero que no abre (también de formato posterior, `file.newer`) o un cálculo que falla
    queda en su fila con el motivo y el lote sigue. Cancelar para tras el proyecto en curso: los que faltan quedan
    «Not computed» y el resumen se escribe igual.
21. **Ventana**: «File → Batch Compute...» abre un diálogo no modal: la cola (Añadir ficheros, Añadir carpeta, Quitar,
    Vaciar), el libro resumen (ruta con «Examinar»), «Compute» (en segundo plano, avance por fichero y Cancelar) y el
    registro (una línea por proyecto con su estado y su motivo) con «Open Results Folder». «Compute» en gris dice por
    qué (cola vacía).
22. **El idioma de los libros**: el de la ventana desde la ventana (como la exportación de la 014); inglés, o el del
    servidor, desde la API y el MCP.

**Automatización (RF-17 a RF-23)**

23. **Los datos que varían** (RF-17; `core/automation/variables.py`): una lista que se arma del proyecto activo: cada
    dato es una ruta en el modelo tal como lo escribe el fichero (`excavation.trend`, `joints.joints.1.dip`,
    `joints.properties.1.water.distance`…) con su nombre inglés, su magnitud de OGR-CoreBlock 012, su valor y si el
    proyecto lo usa. Grupos: eje (trend y plunge; en pozo solo el trend), longitud, FS de diseño, pesos específicos,
    sismo (coeficiente, dirección y componentes), tamaño mínimo, cada junta (buzamiento y dirección), cada propiedad
    (los parámetros de su modelo de resistencia, ondulación, presión, cota o distancia del agua, continuidad),
    tensiones (constantes y gravitatorias, Poisson), límites de escalado de todas las cuñas, cada propiedad de bulón
    (los parámetros de su tipo) y de gunita, separaciones y longitudes de las mallas, presiones de sostenimiento. No
    son automatizables, como en la referencia, la geometría (sección y superficies), la malla de agua ni las
    elecciones (tipos y casillas): se preparan en el proyecto. Un dato que el proyecto no usa (agua «Sin agua»,
    longitud sin marcar, límite apagado) se puede elegir y la ejecución lo avisa en el registro. *(Cambiado el
    2026-12-20, decisión 53: una fila que le da un valor distinto del del proyecto no se calcula; decisión 55: no se
    listan los datos que el modo de la excavación nunca usa.)*
24. **Un valor en el proyecto**: la parte del modelo escrita, con el valor en su ruta, se lee otra vez con el lector
    del fichero: la misma validación que la ventana (RF-3); un valor rechazado da el error de esa celda con su motivo
    («must be from 0 to 90»).
25. **Unidades**: la plantilla y la hoja en el sistema de unidades del proyecto (cabecera «Trend (°)», «Rock Unit
    Weight (kN/m³)»), pasadas a las internas con OGR-CoreBlock 012; el parámetro `a` de la curva potencial, cuya unidad
    depende de `b`, en unidades internas, y su cabecera lo dice.
26. **La plantilla** (RF-18), .xlsx o CSV: fila 1, «Case» y el nombre con su unidad de cada dato; fila 2, la clave de
    cada dato («key»: es lo que lee el cálculo, y así una hoja en español o con columnas movidas se lee igual); fila 3,
    el caso «Project» con los valores del proyecto; desde ahí, los casos del usuario (la columna «Case» es su nombre,
    vacía: su número).
27. **Leer la hoja** (duda 2): .xlsx sin dependencias nuevas (`core/report/xlsx_read.py`: la primera hoja, números,
    cadenas compartidas y en línea, el valor guardado de una fórmula; ECMA-376 como el escritor de la 014) y CSV (coma,
    punto y coma o tabulador; con punto y coma se acepta la coma decimal).
28. **Calcular** (RF-19): cada fila es una copia del proyecto con sus valores (el proyecto activo no cambia ni su
    historial), calculada con sus análisis activos. Los resultados, por cada cuña que se forma en alguna fila (por su
    número) y cada dato elegido (los de la 005, por defecto FS, presión necesaria, peso, modo y altura de vértice): «A
    la derecha» (en la misma hoja, tras los datos) o «En otra hoja» («Cases» y «Results»; en CSV solo a la derecha), en
    `<hoja> results.xlsx` (o .csv) en la carpeta de resultados (por defecto `<hoja> results` junto a la hoja). Los
    números, con todas sus cifras en las unidades del proyecto (una hoja calcula con ellos; la referencia también los
    escribe enteros), y las palabras de la lista de cuñas donde no hay número («Stable», «Unreachable», el modo). Una
    cuña que no se forma en una fila, «N/A»; una fila sin ninguna cuña, «N/A» y su motivo en el registro.
29. **El registro** (RF-20): `<hoja> errors.txt` en la carpeta de resultados, en el idioma de quien lo pide: «No errors
    found» o el número de errores y una línea por celda («C5: empty», «D7: not a number (abc)», «E4: out of range:
    must be from 0 to 90»); además las filas vacías saltadas, las columnas cuya clave no existe y los datos que el
    proyecto no usa. Una fila con error no se calcula: sus resultados, «N/A». *(Cambiado el 2026-12-20, decisiones 53
    y 54: el valor de un dato que el proyecto no usa, distinto del suyo, y el de una clave que el proyecto no tiene son
    errores de su celda; las columnas sin clave, una nota.)*
30. **Casos guardados** (RF-21): `<caso> [n].ogrib` en la carpeta de resultados, con sus valores y sus resultados.
31. **Probabilístico** (RF-22): con el análisis probabilístico activo, cada fila es un probabilístico completo (con el
    muestreo y la semilla del proyecto); se escriben, además de los datos de cuña del modelo medio, la probabilidad de
    fallo de cada tramo y de cada cuña de frente (la vista de probabilidad de la 012).
32. **Todas las ternas** (RF-23): con más de tres juntas, la casilla «All joint combinations» calcula cada fila con cada
    terna (el orden del analizador de la 005) y da una fila por caso y terna («Joints» = «1-2-4»); con tres o menos, la
    casilla está en gris y dice por qué.
33. **Ventana**: «Analysis → Automate from Spreadsheet...» abre un diálogo no modal: los datos por grupos con casillas
    (con su valor y su unidad; los que el proyecto no usa, en cursiva con el motivo en su ayuda), los datos de cuña
    del resultado (por defecto los cinco), «Write Template...», la hoja que calcular («Examinar»), dónde van los
    resultados, «Save each case as a project», «All joint combinations», la carpeta de resultados, «Compute» (avance
    por fila y Cancelar) y el registro con «Open Results Folder». Lo gris dice por qué (sin sección, sin datos
    elegidos, sin hoja).
34. **Rendimiento**: 100 filas deterministas sin tensiones en menos de 30 s (test de tiempos).

**Casos límite**

35. Filas vacías intercaladas: se saltan y se anotan (decisión 29).
36. Fila sin cuñas: «N/A» con el motivo (decisión 28).
37. Dato que el proyecto no usa: aviso en el registro (decisión 23). *(Cambiado el 2026-12-20: decisión 53.)*
38. Dos clientes MCP sobre la ventana: en orden (decisión 15).
39. Proyecto de formato posterior en el lote: «Not opened» con el motivo de la 001 (decisión 20).

**Capas**

40. `core/automation/variables.py` y `core/report/xlsx_read.py` (sin Qt; las magnitudes por su nombre: el núcleo no
    convierte unidades); `api/catalog.py`, `api/language.py`, `api/bridge.py` (cliente y servidor del canal, solo
    biblioteca estándar), `api/jobs.py`, `api/ops/batch.py`, `api/ops/automation.py` (sin Qt, `mcp` ni `i18n`);
    `client.py` (frente de Python: `api` e `i18n`); `mcp_server/` (solo la API, `i18n` y el SDK);
    `gui/agent_bridge.py`, `gui/batch_dialog.py`, `gui/automation_dialog.py`, `gui/automation_window.py`. El test de
    capas lo comprueba, con la capa `client` nueva. Desde el cambio del 2026-12-14, `api/language.py`, `api/bridge.py`
    y `api/jobs.py` ya no existen y `api/program.py` es nuevo (decisión 42).

## Decisiones del cambio del 2026-12-14 (C-017 de OGR-CoreBlock)

41. **Evidencia.** La spec C-017 de OGR-CoreBlock (E3: lo que ve un agente se mantiene y solo se añade; E5: leer en
    cualquier carpeta, escribir solo en la de trabajo; R1–R20), su `CHANGELOG.md` (`v0.1.7`, «Guía de adopción»), el
    código de la `v0.1.7` instalado y la comprobación en seco que hizo OGR-CoreBlock sobre `3583e74`: con el núcleo,
    nuestros 106 esquemas de herramienta salen iguales; las anotaciones solo añaden `openWorldHint` falso, y solo
    cambia el texto de las cuatro herramientas del servidor.
42. **Qué sustituye a qué.** La maquinaria de mensajes de `core/messages.py` → `ogr_coreblock.automation.messages`
    (el catálogo se queda aquí); `call` de `api/ops/__init__.py` → `automation.calls.call`; `api/language.py` →
    `automation.calls` (`translate`, `error_info`); `api/jobs.py` → `automation.jobs`; `api/bridge.py` →
    `automation.bridge`; `mcp_server/server.py` y `mcp_server/cli.py` → `automation.mcp.server` y `.cli` (aquí quedan
    la descripción del servidor y las dos herramientas propias); `gui/agent_bridge.py` → `ogr_coreblock.ui.agent_bridge`
    (aquí quedan el adaptador de la aplicación y la imagen de una vista). Se borran las tres copias de `api/`. Se
    conserva `client.py` (C-017, R19). `api.ops.call(workspace, name, **arguments)` sigue como envoltorio de una línea:
    la ventana y los tests la usan. Descartado: copiar las mejoras del núcleo en nuestras copias (dos copias que se
    separan, lo que C-017 vino a quitar).
43. **Mensajes.** `MESSAGES` sigue siendo el diccionario código → plantilla inglesa (lo leen el test de textos y la
    traducción, como diccionario) y `CATALOGUE = Messages(MESSAGES)` es el catálogo del núcleo. `Term` y `Said` son
    los del núcleo; `say`, `said_of(message)`, `ProjectError` y `FieldError(code, path, **fields)` siguen siendo
    nuestros, como envoltorios finos que derivan de los del núcleo, para que el resto del código no cambie. Un `Said`
    solo se forma con `say` o `said_of` (el informe formaba uno a mano: pasa por `said_of`). Nuevo mensaje
    `mcp.outside_workdir` («{path} is outside the working folder {workdir}: files are written only inside it», la
    plantilla que recomienda el núcleo) con su español. Un test exige `check_messages(CATALOGUE) == []`. Descartado:
    `MESSAGES = Messages({...})`, como propone el aviso: obligaría a cambiar los lectores que lo usan como diccionario
    (`MESSAGES[code]`, `{**MESSAGES}`) sin ganar nada.
44. **Rutas (RF-24).** Cada operación declara qué parámetros de ruta lee y cuáles escribe (C-017, E5, RF-57):
    - leídos (en cualquier carpeta): `project_open.path`, `project_validate.path`, `dxf_read.path`, `dxf_import.path`,
      `joints_import_read.path`, `joints_import.path`, `water_grid_read.path`;
    - escritos (solo dentro de la carpeta de trabajo): `path` de `dxf_export`, `water_grid_export`,
      `orientation_export`, `probabilistic_export`, `report_generate`, `wedges_export`, `workbook_export`,
      `dxf3d_export`, `exchange_export`, `automation_template` y `project_save`; `automation_run.sheet` y
      `.results_folder`; `batch_run.paths` y `.summary_path`;
    - `project_save` sin ruta escribe el fichero de origen del proyecto: se comprueba ese fichero.

    `batch_run.paths` y `automation_run.sheet` se leen, pero se declaran escritos: el lote escribe el libro de cada
    proyecto en una carpeta junto a él (decisión 18) y la automatización sus resultados junto a la hoja si no se da
    otra carpeta (decisión 28), así que aceptarlos fuera dejaría escribir fuera. Es la suposición de la comprobación en
    seco del núcleo («file» → escritos), revisada una por una. Descartado: declararlos leídos, que deja escribir fuera
    de la carpeta por la puerta de atrás (C-017, H3). La imagen de una anotación (`{"path", "relative"}`, dentro de
    los campos abiertos) no es un parámetro de ruta: no se declara ni se resuelve, como hoy. Para los agentes es un
    cambio de contrato (antes se escribía en cualquier ruta absoluta): lo dicen `server_info`, la guía del servidor y
    los dos README; el repositorio no tiene `CHANGELOG.md` (versión 0.0.0, sin publicaciones) y no se crea uno para
    esto.
45. **Mundo cerrado (RF-25).** Sin `openWorldHint`, el protocolo MCP toma una herramienta por de mundo abierto: hasta
    ahora decíamos algo falso de las nuestras (ninguna sale de la máquina, AGENTS.md). Todas lo declaran falso, también
    las propias (C-017, R3).
46. **El programa.** `api/program.py` da `PROGRAM = Program("ogr-infrablock", "OGR InfraBlock", __version__,
    OPERATIONS, CATALOGUE, CATALOG, cancelled=(CalculationCancelled,), translator_argument="tr", error=ApiError)`.
    `api/catalog.py` conserva sus tablas y añade `READ_PATHS`, `WRITE_PATHS`, `WRITES_ORIGIN` (`project_save`),
    `OPEN_ENDED` (`display_set` y `probability_display_set` → `options`; `annotation_add` y `annotation_edit` →
    `fields`, con sus textos de hoy), `OPENS_PROJECT` (`project_new`, `project_open`, `probabilistic_model`),
    `CLOSES_PROJECT` (`project_close`) y `CATALOG`, el `Catalog` del núcleo; `PATHS` desaparece (lo sustituyen los dos
    primeros). Un test exige `program_problems(PROGRAM) == []`.
47. **Servidor MCP y su contrato.** `build_server(PROGRAM, DESCRIPTION, …)` del núcleo; `DESCRIPTION`
    (`ServerDescription`: texto, instrucciones, guía, código fuente, línea de unidades, unidades y el espacio de
    trabajo propio que calcula tras cada cambio) en `mcp_server/guide.py`. El idioma: el traductor del servidor es
    `i18n.words(idioma)` (ninguno en inglés) y `language_set` lo cambia en marcha (`server.state.words`); `server_info`
    añade `language` con el argumento `info`. `language_set` y `view_image` se registran con `server.state.own` y
    conservan su texto. La orden queda en `cli.main(PROGRAM, DESCRIPTION, argv, extra=--language, build=…)`, con las
    mismas salidas (2 y 3). Antes de cambiar nada se guarda el contrato de hoy (`contract`) en
    `tests/data/mcp_contract.json`; después, un test lo compara: solo pueden diferir `openWorldHint` (decisión 45) y
    el texto de `server_info`, `job_get`, `job_cancel` y `job_list` (pierden el «RF-n:», y el de `server_info` dice
    que los ficheros solo se escriben dentro de la carpeta). `server_info` da la carpeta resuelta (RF-10). El tamaño
    máximo de un mensaje del canal pasa de 64 MiB al del núcleo, 256 MiB (C-017, R8). Descartado conservar los
    64 MiB: no protegen nada más (el otro extremo conoce la clave) y un resultado probabilístico grande cabe mejor.
48. **La ventana (RF-26, RF-27).** `AgentBridge(host, PROGRAM, handlers={"view_image": …}, runners={"batch_run": …,
    "automation_run": …})` del núcleo; `host` es un adaptador de `InfraBlockApp` (`workspace`, `windows()`,
    `show_project` —la ventana del proyecto, abierta o activada—, `close_quietly`, `changed`, `refresh`) y los
    `runners` son `run_cancellable` (se cancelan con el `task_worker` que pone OGR-GUI). Cambia lo que hacía nuestra
    copia: un «cancelar» del agente llamaba al Cancelar de todas las ventanas del proyecto y paraba también el cálculo
    del usuario, sin aviso (C-017, R4: contra el control de la persona y B2); y una petición que llegaba mientras el
    usuario calculaba podía ejecutarse dentro de ese cálculo, cambiando el modelo mientras se lee (C-017, anomalía A1).
49. **Cliente Python.** Sigue aquí (C-017, R19), con `translate` y `error_info` del núcleo y nuestro catálogo.
50. **Tests.** Se borran los que solo prueban la maquinaria, que ya prueba el núcleo: `test_api_jobs.py`, los dos de
    `test_bridge.py` sin ventana (canal, clave, descubrimiento huérfano). `test_messages.py` se conserva: prueba los
    términos de nuestros mensajes por la ventana (`gui.said`), y es la evidencia de la spec 007, RF-22. Se conservan, adaptados, los que prueban nuestras operaciones, nuestro catálogo, nuestras herramientas y nuestra
    ventana. Nuevos: el contrato (decisión 47), `check_messages` y `program_problems`, RF-24 por el MCP (escritura
    fuera rechazada, lectura fuera aceptada, guardar sin ruta fuera rechazado, `..` que sale) y RF-26 y RF-27 con
    nuestra ventana (un cálculo del usuario simulado con su `task_worker`: la petición del agente espera y su
    cancelar no lo para).
51. **La demostración manual** del diálogo de progreso pedido por un agente, con su Cancelar (C-017, R14): con la
    plataforma `offscreen` el diálogo no se ve, así que la hace la propietaria con la ventana abierta; su resultado se
    apunta en el aviso de OGR-CoreBlock y en «Validación».
52. **Versiones distintas.** Un error que llega por el canal con un código que el otro lado no conoce es
    `api.internal` con el código recibido y su inglés, no un `KeyError` (C-017, R1; aviso
    `2026_12_13_coreblock_avisa_infrablock_y_suprablock_codigo_desconocido_por_el_canal.md`): llega con el canal del
    núcleo, sin código propio.

## Decisiones del cambio del 2026-12-20 (Revisión 01, R01-29)

Evidencia: la hoja del tutorial de automatización determinista del programa de referencia (tres túneles con presiones
de agua de 0,1 a 0,3 MPa) y sus resultados instalados. Con la propiedad en «Sin agua», 4 casos calculados, 0 errores,
«No errors found» y una nota; el FS de la cuña [2] del primer túnel, 26,43 (en seco) en vez de 0,0. Con agua
constante, los 44 FS y presiones de los tres túneles iguales a los publicados. La referencia no tiene un tipo «sin
agua» (la constante 0 es su «sin agua»), por eso su tutorial funciona con el modelo base; y su ayuda pide comprobar
que el registro dice «No errors found»: esa línea es en la que se confía.

53. **Un valor que el proyecto no usaría rechaza su fila, y el dato dice qué activar** (RF-19, RF-20). Un valor de un
    dato con `used` falso que no es el del proyecto (tolerancia relativa 10⁻⁹: la ida y vuelta de las unidades de la
    plantilla) es un error de su celda —«O4: Joint Property «p1» — Water Pressure: the project does not use this datum
    (The water pressure of the property is of another type): the row is not computed; to use it, choose «Constant» on
    the page «Water Pressure» of the property in «Input Data»»— y la fila no se calcula («N/A»). El valor del proyecto
    (la fila «Project» de la plantilla) pasa en silencio. Cada motivo tiene su acción, un mensaje del catálogo
    (`automation.use.*`, `Variable.action`): marcar «Tunnel Length», «Seismic Force», «Minimum Wedge Size», «Use
    stresses in analysis», «Apply a pressure on the ends» o el límite de «Scale Wedges»; elegir la dirección del sismo,
    el tipo de agua de la propiedad, una continuidad finita o el tipo de tensiones; poner la junta en la terna o marcar
    «All joint combinations»; dar la propiedad a una junta; usar la propiedad de bulón o de gunita. Descartado: activar
    lo que falta (cambia el modelo preparado y no hay una sola respuesta: qué tipo de agua, con o sin presión nula en el
    contorno); calcular y avisar (lo de antes, del lado inseguro); rechazar la hoja entera (una columna en cursiva con
    el valor del proyecto no estorba).
54. **Ningún valor se ignora en silencio** (RF-20). El valor de una columna cuya clave el proyecto no tiene es un error
    de su celda («E7: the project has no datum «joints.joints[9].dip»: the row is not computed»); sin ningún valor, la
    nota de antes («the column is left out»). Una columna sin clave no es un dato (sirve para notas): una nota en su
    celda de la fila de claves («F2: a column without a key: its values are not read»). La ejecución lee todas las
    columnas de la hoja, también las que pasan de la última clave. Así «No errors found» solo se escribe si se aplicó
    cada valor de cada columna con clave.
55. **Las marcas de uso, corregidas** (RF-17; la decisión 53 depende de ellas). El coeficiente sísmico solo cuenta con
    «Sliding direction» y «Trend and plunge» (con «Local X, Y, Z» y «North, East, Down» actúan sus tres componentes);
    el peso específico del agua, solo si una propiedad de la terna en uso tiene agua por cota, por superficie, por
    distancia o por plano, o la malla es de alturas (total o de presión): la constante y la malla de presiones no lo
    usan (spec 007). No se listan los datos que el modo de la excavación nunca usa, como la inmersión de un pozo (spec
    003, RF-8): el agua por cota y el campo gravitacional en un pozo, el agua por distancia en un túnel (spec 007,
    decisión 2; spec 008, RF-22). En un pozo con el campo gravitacional guardado, las tensiones constantes y Poisson
    salen «del otro tipo» y su acción es elegir «Constant».
56. **Con «All joint combinations»** (más de tres juntas, RF-23) cada junta está en alguna terna: las marcas se calculan
    con todas (`variables(project, every_combination=True)`) y una propiedad sin junta dice «No joint has this
    property». `automation_variables` toma `all_combinations` para dar las mismas marcas, y el diálogo las pide al
    marcar la casilla.
57. **El diálogo explica la cursiva** (decisión 33). Bajo la lista de datos, «In italics: data the project does not use
    now (their tip says why and what to change). A row of the sheet that gives one of them a value other than the
    project's is not computed.»; la ayuda de las tres columnas de un dato en cursiva da el motivo y «To use it, …»; al
    escribir la plantilla con datos en cursiva, el registro del diálogo los nombra y lo recuerda. Descartado: impedir
    elegirlos (una hoja puede llevar el valor del proyecto, y el usuario puede activarlos después).
58. **API y agentes.** Cada dato de `automation_variables` da `action` (en inglés, como `reason`; su mensaje, traducible,
    en `templates.action`); el texto de `automation_run` y de `automation_variables` dice la regla, y la guía del
    servidor MCP también («Read the log: «No errors found» means every value was applied»). El test del contrato
    (decisión 47) admite esos dos textos y el argumento `all_combinations` de `automation_variables`, como admitió el
    cambio de la spec 012 del 2026-12-18. Tests que cambian porque comprobaban lo de antes: la nota de la longitud sin
    marcar de `test_api_automation.py::test_rf20…` (ahora su valor es el del proyecto y pasa en silencio; el rechazo
    tiene su test), la ayuda de la cursiva de `test_automation_window.py::test_rf17_to_rf19…` y el agua por distancia
    en un túnel de `test_automation_variables.py`, que ya no se lista.

## Decisiones del cambio (2) del 2026-12-21 (Revisión 01, R01-28)

59. **Los nombres de lo que escribe una ejecución, por su traductor** (RF-13, RF-19). El lote escribía «batch summary.xlsx»
    y la automatización «<hoja> results», «<hoja> results.xlsx» y «<hoja> errors.txt» en cualquier idioma, aunque las
    dos reciben ya el traductor de la ventana. Ahora, con él: «resumen del lote.xlsx», «<hoja> resultados»,
    «<hoja> resultados.xlsx» y «<hoja> errores.txt»; sin él (el servidor MCP en inglés, el cliente en inglés), los de
    siempre. El diálogo del lote enseña el nombre traducido. `project_new` recibe el mismo argumento traductor (spec
    001, decisión 57). El traductor sigue oculto al servidor MCP (`HIDDEN`): el contrato no cambia, tampoco las
    descripciones de las herramientas.

## Dudas abiertas

Ninguna: las tres del borrador se cierran en las decisiones 5 (lista de operaciones), 27 (.xlsx sin dependencia y
CSV) y 12 (orden `ogr-infrablock-mcp`, directorio de trabajo por defecto la carpeta actual).
