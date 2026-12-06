# Spec 015 — API, servidor MCP, cálculo por lotes y automatización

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

Fase 7 del roadmap de Block (`../../00_ROADMAP.md` desde la carpeta del
repositorio; no se versiona).

| Dependencia | Dónde | Tipo | Hecha cuando |
|---|---|---|---|
| I-001 Ventana, proyecto y esqueleto del programa | este repositorio | **dura** | `001-ventana-proyecto-y-esqueleto` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-005 Cuñas de perímetro y de frente | este repositorio | **dura** | `005-cunas-de-perimetro-y-de-frente` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-014 Informe y exportación | este repositorio | **dura** | `014-informe-y-exportacion` está en `spec/completed/` y marcada en el roadmap («Hecho») |

La necesitan (dependencia dura): ninguna todavía.

Última reevaluación: ninguna todavía (se hace con `/sdd-clarify` antes del plan,
y otra vez si cambia alguna dependencia).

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
  abrir, guardar y cerrar proyectos y para leer y cambiar cada dato de las specs 002 a 013.
- **RF-2** (ubicuo): EL SISTEMA tendrá operaciones de cálculo (cuñas, tensiones, probabilístico,
  combinaciones, barrido de orientaciones) y de resultados (lista de cuñas, datos de una cuña,
  resultados por tramo, lista crítica, informe, exportaciones de la spec 014).
- **RF-3** (ubicuo): EL SISTEMA validará cada operación con las mismas reglas que la ventana y
  devolverá los errores con el campo, el valor y el motivo, sin excepciones sin tratar.
- **RF-4** (ubicuo): EL SISTEMA hará que la API dé exactamente los mismos resultados que la ventana
  para el mismo proyecto.
- **RF-5** (ubicuo): EL SISTEMA hará que cada operación que cambia el proyecto entre en el historial
  de deshacer, para que la ventana pueda deshacerla.
- **RF-6** (ubicuo): EL SISTEMA usará en la API las unidades internas (kN, kPa, m, kN/m³, grados) y
  lo dirá en la descripción de cada operación.
- **RF-7** (ubicuo): EL SISTEMA dará los mensajes de la API en inglés o en español según el idioma
  pedido.

**Servidor MCP**

- **RF-8** (ubicuo): EL SISTEMA tendrá un servidor MCP (extra de instalación) con una herramienta por
  operación de la API, con descripción y esquema de parámetros.
- **RF-9** (estado): MIENTRAS la ventana del programa esté abierta, EL SISTEMA hará que las llamadas
  MCP actúen sobre sus proyectos abiertos, de modo que el usuario vea cada cambio y lo pueda deshacer.
- **RF-10** (ubicuo): EL SISTEMA dará una herramienta que diga dónde actúan las llamadas (ventana o
  proyectos propios del servidor) y su directorio de trabajo.
- **RF-11** (ubicuo): EL SISTEMA devolverá en el MCP los cálculos largos como trabajos con estado,
  progreso y cancelación.
- **RF-12** (ubicuo): EL SISTEMA dará por MCP una imagen de cualquier vista (spec 011) para que el
  agente la vea.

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
  límites de escalado, separaciones y capacidades del sostenimiento).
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
  API.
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
- Columna de un dato que el proyecto no usa (agua con «Sin agua»): se avisa en el registro.
- Dos clientes MCP a la vez sobre la misma ventana: las llamadas se ordenan; ninguna se pierde.
- Lote con un proyecto de versión de formato posterior: se anota y se salta (spec 001, RF-18).

## Fuera de alcance

- Lenguaje de guiones propio dentro del programa (se usa Python con la API).
- Plantillas fijas idénticas a las del programa de referencia.
- Cálculo distribuido en varios equipos.

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Igualdad entre API, MCP, lotes y ventana comprobada; Tutorial 17 rehecho con una hoja de
  automatización (freático de 0 a 90 m).
- Demostración manual de lotes y automatización en los dos idiomas.

## Dudas abiertas

- [NECESITA ACLARACIÓN: lista cerrada de operaciones de la API para la 0.1 (¿cuñas deterministas
  solo?) y para la 0.3.]
- [NECESITA ACLARACIÓN: ¿se admite leer y escribir .xlsx (dependencia nueva, licencia compatible) o
  la automatización trabaja en CSV?]
- [NECESITA ACLARACIÓN: nombre de la orden de consola del servidor MCP (p. ej. `ogr-infrablock-mcp`)
  y su directorio de trabajo por defecto.]
