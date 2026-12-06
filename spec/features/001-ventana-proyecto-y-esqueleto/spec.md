# Spec 001 — Ventana, proyecto y esqueleto del programa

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

Fase 1 del roadmap de Block (`../../00_ROADMAP.md` desde la carpeta del
repositorio; no se versiona).

| Dependencia | Dónde | Tipo | Hecha cuando |
|---|---|---|---|
| C-001 Esqueleto del paquete, runner de tests y reglas del repositorio | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.1.0` o posterior |
| C-012 Unidades | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.1.0` o posterior |
| C-009 Normas de diseño y coeficientes parciales | OGR-CoreBlock | blanda | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.3.0` o posterior |

La necesitan (dependencia dura): I-002, I-004, I-015.

Última reevaluación: ninguna todavía (se hace con `/sdd-clarify` antes del plan,
y otra vez si cambia alguna dependencia).

## Contexto y objetivo

El programa de referencia es una aplicación MDI clásica con diez menús, selector de vistas, panel
lateral con la orientación del túnel siempre a mano y la lista de cuñas filtrable (análisis de
interfaz del programa de referencia, `../Referencias/`, capturas 001, 010–020, 050, 070–074). Arranca
**vacío** y tiene fallos que no se copian (etiquetas corruptas, campos que no seleccionan su
contenido, atajos que dependen del foco). Esta spec fija el esqueleto en el que entran las demás: la
ventana con la apariencia de OGR-GUI (estética de OGR Slip2D), el proyecto y su fichero, varias vistas
y proyectos a la vez, deshacer, idioma, temas, cálculo automático, las capas
`core → api → {gui, mcp_server}` como en OGR Data y los tests que guardan las reglas del repositorio.

## Usuarios / actores

- Geotécnico de túneles y minería que dimensiona sostenimiento frente a cuñas.
- Revisor que abre un proyecto ajeno y comprueba datos y resultados.
- La API y el servidor MCP (spec 015), que usan el mismo proyecto sin ventana.

## Historias de usuario

- H1: Como geotécnico quiero que un proyecto nuevo abra ya una sección típica calculada para editar
  en lugar de dibujar desde cero.
- H2: Como geotécnico quiero cambiar la orientación del túnel desde un panel fijo y ver las cuñas
  recalculadas al momento.
- H3: Como geotécnico quiero ver a la vez la sección, la estereográfica y la vista 3D del mismo
  proyecto, y tener abiertos dos proyectos para compararlos.
- H4: Como revisor quiero la lista de cuñas con los datos que elija, en el color de cada cuña.
- H5: Como usuario quiero deshacer cualquier edición, en español o inglés, en tema claro u oscuro.

## Requisitos funcionales (EARS)

**Ventana**

- **RF-1** (ubicuo): EL SISTEMA mostrará una ventana principal hecha con las piezas de OGR-GUI
  (`ogr_ui`): barra de menús, barra de herramientas, área de vistas, panel lateral plegable y barra
  de estado.
- **RF-2** (ubicuo): EL SISTEMA ordenará los menús según el flujo de trabajo, como mucho nueve y
  ninguno de una sola entrada: «File»/«Archivo», «Edit»/«Editar», «View»/«Ver» (con las ventanas),
  «Geometry»/«Geometría», «Analysis»/«Análisis», «Support»/«Sostenimiento»,
  «Statistics»/«Estadística», «Tools»/«Herramientas» y «Help»/«Ayuda».
- **RF-3** (ubicuo): EL SISTEMA pondrá cada orden en un menú y en el buscador de órdenes de OGR-GUI;
  la barra de herramientas y los menús contextuales solo repetirán órdenes que ya estén en un menú.
- **RF-4** (ubicuo): EL SISTEMA hará que todo atajo de teclado funcione con el foco en cualquier
  parte de la ventana principal, no solo en la vista.
- **RF-5** (estado): MIENTRAS una orden esté deshabilitada, EL SISTEMA dirá por qué en la barra de
  estado al pasar sobre ella («Dibuja antes la sección», «Solo en análisis probabilístico»).
- **RF-6** (ubicuo): EL SISTEMA mostrará en la barra de estado las tres juntas que forman las cuñas,
  cada una en su color y con su orientación («J1: 45/180»), las coordenadas del cursor, la entrada
  de coordenadas X,Y de OGR-GUI y el FS mínimo del análisis con su criterio.
- **RF-7** (ubicuo): EL SISTEMA tendrá en el panel lateral, en todas las vistas, el grupo «Tunnel
  Axis Orientation»/«Orientación del eje» con trend y plunge editables con flechas de paso
  (spec 003).
- **RF-8** (ubicuo): EL SISTEMA tendrá en el panel lateral, en todas las vistas, la lista «Wedge
  Info»/«Información de cuñas» con cada cuña por su nombre y número («Roof wedge [8]»), su color y
  los datos elegidos en «Filter List...»/«Filtrar lista...» (campos de la spec 005).
- **RF-9** (ubicuo): EL SISTEMA guardará con el proyecto la selección de campos de la lista de
  cuñas, con un botón «Defaults»/«Por defecto» que deje nombre y número, FS y peso.
- **RF-10** (evento): CUANDO el usuario pulse sobre una cuña de la lista, EL SISTEMA la resaltará
  en todas las vistas abiertas del proyecto.

**Vistas y proyectos**

- **RF-11** (ubicuo): EL SISTEMA permitirá abrir varias vistas del mismo proyecto a la vez, en
  pestañas o en mosaico, con un selector de vista en la barra de herramientas y en «View»/«Ver»
  y atajos Ctrl+1…Ctrl+0 (las vistas, en la spec 011).
- **RF-12** (ubicuo): EL SISTEMA permitirá tener varios proyectos abiertos a la vez en la misma
  instancia del programa; abrir un fichero ya abierto activará su ventana en vez de abrir otra copia.
- **RF-13** (estado): MIENTRAS una vista necesite un resultado que no existe, EL SISTEMA la mostrará
  en el selector deshabilitada con su motivo, en vez de ocultarla.

**Proyecto**

- **RF-14** (evento): CUANDO el usuario cree un proyecto nuevo, EL SISTEMA le ofrecerá una sección de
  partida entre las plantillas «Circular», «Horseshoe»/«Herradura» y «D-shaped»/«Baúl», con sus
  dimensiones editables, y abrirá el proyecto calculado.
- **RF-15** (ubicuo): EL SISTEMA dará al proyecto nuevo tres juntas por defecto 45/180, 45/060 y
  45/300 con una propiedad Mohr-Coulomb (φ 35°, c 100 kPa, sin tracción), eje 0/0, peso específico
  de la roca 27 kN/m³ y FS de diseño 1, los valores por defecto del programa de referencia.
- **RF-16** (ubicuo): EL SISTEMA guardará el proyecto en un fichero JSON legible y versionado con la
  extensión `.ogrib`, que contendrá todos los datos de entrada, la selección de vistas y filtros y el
  número de versión del formato.
- **RF-17** (evento): CUANDO el usuario abra un fichero de una versión de formato anterior, EL
  SISTEMA lo convertirá a la actual y lo dirá en la barra de estado.
- **RF-18** (no deseado): SI el fichero está dañado o es de una versión posterior, ENTONCES EL
  SISTEMA no lo abrirá y dirá qué campo o qué versión lo impide.
- **RF-19** (evento): CUANDO el usuario cierre un proyecto con cambios sin guardar, EL SISTEMA
  preguntará una sola vez por ese proyecto, con «Guardar», «No guardar» y «Cancelar».
- **RF-20** (ubicuo): EL SISTEMA no contará como cambio del proyecto el cálculo de un resultado
  (determinista, probabilístico o barrido), solo la edición de datos.
- **RF-21** (ubicuo): EL SISTEMA tendrá el diálogo «Project Settings»/«Configuración del proyecto»
  con unidades, tipo de análisis (determinista o probabilístico, spec 012), modo (túnel o pozo,
  spec 003), cálculo de cuñas de frente y norma de diseño (OGR-CoreBlock, spec 009).
- **RF-22** (ubicuo): EL SISTEMA mostrará las unidades con la elección única de OGR-CoreBlock
  (spec 012) escrita junto a cada número, y cambiar de unidades no cambiará los valores internos.
- **RF-23** (ubicuo): EL SISTEMA guardará con el proyecto un resumen editable (título, autor,
  empresa, fecha, comentarios) que usa el informe (spec 014).

**Edición, cálculo, idioma y temas**

- **RF-24** (ubicuo): EL SISTEMA permitirá deshacer y rehacer toda edición del proyecto (Ctrl+Z,
  Ctrl+Y), incluidos el borrado de la sección y del sostenimiento, sin límite práctico en la sesión.
- **RF-25** (estado): MIENTRAS esté activo «Autocompute»/«Cálculo automático» (por defecto, sí), EL
  SISTEMA recalculará el análisis determinista y redibujará las vistas tras cada edición.
- **RF-26** (estado): MIENTRAS el cálculo automático esté desactivado o el análisis sea
  probabilístico, EL SISTEMA marcará los resultados como desfasados y calculará con «Compute»/
  «Calcular».
- **RF-27** (ubicuo): EL SISTEMA hará en segundo plano todo cálculo que pueda superar 1 s, con
  progreso y un «Cancel»/«Cancelar» que lo detenga en menos de 1 s y deje el resultado anterior.
- **RF-28** (ubicuo): EL SISTEMA tendrá toda la interfaz en inglés y en español, con cambio de idioma
  desde «View»/«Ver» sin reiniciar.
- **RF-29** (ubicuo): EL SISTEMA tendrá los temas claro y oscuro de OGR-GUI, con los colores de
  cuñas, juntas y estados legibles en los dos.
- **RF-30** (ubicuo): EL SISTEMA hará que toda entrada numérica seleccione su contenido al recibir el
  foco y acepte coma o punto decimal según el idioma.

**Capas**

- **RF-31** (ubicuo): EL SISTEMA separará el cálculo (sin Qt), la API sin ventana, la ventana y el
  servidor MCP, de modo que todo lo que haga la ventana lo pueda hacer la API (spec 015).
- **RF-32** (ubicuo): EL SISTEMA usará OGR-CoreBlock por una etiqueta fijada y no contendrá copia de
  su código; la versión fijada se verá en «Help»/«Ayuda» > «About»/«Acerca de».

**Esqueleto del repositorio (lo que comprueban los tests)**

- **RF-33** (ubicuo): EL SISTEMA tendrá un runner de tests propio (`tests/_runner.py`, sin pytest)
  que ejecute toda la suite sin pantalla y termine con el recuento de fallos.
- **RF-34** (no deseado): SI un archivo versionado contiene el nombre de la empresa del programa de
  referencia, de uno de sus programas o de sus extensiones de fichero, ENTONCES un test fallará
  nombrando el archivo y la línea (regla 9).
- **RF-35** (no deseado): SI un archivo de código no lleva la cabecera
  `SPDX-License-Identifier: AGPL-3.0-or-later`, ENTONCES un test fallará nombrándolo (regla 4).
- **RF-36** (no deseado): SI un texto visible no pasa por `tr()`, le falta el español o sobra una
  clave, ENTONCES un test fallará nombrando el texto (regla 2).
- **RF-37** (no deseado): SI el núcleo (`core`) o la API importan Qt, VTK, la ventana o `mcp`,
  ENTONCES un test de capas fallará nombrando el módulo.

## Requisitos no funcionales

- Rendimiento: con la herradura y tres juntas, editar y redibujar tarda < 400 ms; arrancar, < 5 s.
- Formato: el `.ogrib` se lee y se escribe sin pérdida (ida y vuelta idéntica tras normalizar) y no
  guarda resultados recalculables, salvo los del probabilístico si se decide (Dudas).
- Idiomas EN/ES completos, con los tests de textos y de menús de OGR-GUI en verde. Sin red ni
  telemetría.

## UX

Guía de interfaz del repositorio (`spec/constitution/guia-de-interfaz.md`, que concreta la de
OGR-CoreBlock y la de OGR-GUI): B1 (modelo válido desde el primer segundo: RF-14, RF-15), B2 (cada
cambio recalcula: RF-25, RF-27), B3 (eje del túnel siempre a mano: RF-7), B4 (mismos colores en
todas partes: RF-6, RF-8), B5 (FS mínimo en la barra de estado: RF-6), B6 (nada gris sin decir por
qué: RF-5, RF-13), B7 (una orden, un sitio: RF-3, RF-4), B8 (entradas tolerantes: RF-30), B9
(deshacer antes que confirmar: RF-24), B12 (unidades: RF-22).

- [ ] La acción está en un menú y en el buscador de órdenes.
- [ ] Lo deshabilitado dice por qué.
- [ ] Los colores de cuñas, juntas y estados coinciden en todas las vistas y se distinguen sin color.
- [ ] Cada número lleva su unidad o criterio.
- [ ] Cambiar un dato recalcula y redibuja (o muestra progreso y Cancelar).
- [ ] Las entradas numéricas seleccionan al entrar y validan en línea.
- [ ] Escape cierra solo el editor activo; todo se deshace.
- [ ] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro.
- [ ] Ningún nombre del programa de referencia (regla 9).

## Casos límite

- Plantilla con dimensiones que no forman sección válida (radio 0, hastial más alto que la anchura
  permite): se rechaza en el diálogo con el motivo.
- Proyecto sin sección (el usuario la borra): las vistas de cuñas quedan vacías con el texto «Dibuja
  la sección» y la lista de cuñas vacía; nada falla.
- Fichero de solo lectura (se abre y avisa al guardar); juntas paralelas (se abre y dice por qué no
  hay cuñas, spec 004).
- Cerrar el programa con un cálculo en marcha: se cancela y se pregunta por los cambios sin guardar.

## Fuera de alcance

- Las vistas, sus paneles y sus herramientas (spec 011); los cálculos (specs 003 a 013).
- Abrir ficheros del programa de referencia (Dudas).
- Una cinta de opciones (los dos programas de Block usan menús, como OGR Slip2D).

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde; lista de la sección UX marcada.
- Demostración manual: proyecto nuevo de cada plantilla, cambio de eje desde el panel, tres vistas en
  mosaico, dos proyectos abiertos, deshacer y rehacer, en los dos idiomas y los dos temas.

## Dudas abiertas

- [DECIDIDO 2026-12-06, propietaria: extensión `.ogrib`. Los resultados del análisis se guardan en el fichero junto al modelo, con la versión del programa y de OGR-CoreBlock que los calculó; al abrir, si el modelo o esas versiones no coinciden, se marcan como desfasados y se recalculan.]
- [DECIDIDO 2026-12-06, propietaria: unidades por defecto del Sistema Internacional, las mismas en los dos programas: kN, kPa, m, kN/m³ y grados (en el programa de referencia de taludes, «Metric, stress as kPa»). Los otros sistemas siguen disponibles.]
- [NECESITA ACLARACIÓN: plantilla por defecto y sus dimensiones (p. ej. herradura de 6 × 6 m, círculo
  de 5 m, baúl de 5 × 5 m); ¿se ofrece también la sección del caso de contraste del Tutorial 01?]
- [DECIDIDO 2026-12-06, propietaria: se guardan también los resultados del probabilístico (muestras y estadísticas), con su semilla, como el resto de resultados.]
- [NECESITA ACLARACIÓN: ¿se abre el formato de proyecto del programa de referencia (un zip legible)
  para importar sus ejemplos? Ayudaría a validar con los tutoriales sin teclearlos.]
- [NECESITA ACLARACIÓN: nombres de los menús («Geometry» o «Boundaries»; ¿«Input»/«Datos» aparte de
  «Analysis»?), iguales en lo posible a los de OGR SupraBlock.]
