# Spec 001 — Ventana, proyecto y esqueleto

> Estado: aprobada (2026-12-07) tras la reevaluación. La propietaria pidió reevaluarla contra el
> código, la bibliografía y la documentación, y seguir con plan, tareas e implementación. Eligió
> el mismo criterio que aprobó para S-001 (OGR SupraBlock). Las respuestas de la clarificación
> están en «Decisiones de la reevaluación», con su evidencia.
>
> **Cambio del 2026-12-17** (tras cerrarla, a petición de la propietaria, por el aviso de OGR-CoreBlock de la `v0.1.14`,
> que sustituye a los de la `v0.1.9` a la `v0.1.13`): los rótulos de la barra de estado que crecen no ensanchan la
> ventana (`StatusLabel`, decisión 47) y las tablas del programa se leen enteras (`ogr_ui.columns`, decisión 48).
> Tareas T34 a T36.
>
> **Cambio del 2026-12-19** (tras cerrarla, a petición de la propietaria, al completar R01-18 de la Revisión 01 y por los
> avisos de OGR-CoreBlock de la `v0.1.18` y la `v0.1.19`): se fija la `v0.1.19` (decisión 49), las páginas del editor de
> propiedades de junta no guardan un número fuera de rango (decisión 50) y la lupa sigue al tema sin rehacerla aquí
> (decisión 51). Tareas T37 a T39.
>
> **Cambio del 2026-12-20** (tras cerrarla, a petición de la propietaria): defecto de la Revisión 01 (R01-27, RF-1 y
> RF-3). Las celdas de las tablas guardan lo tecleado desde la primera tecla (arreglo de OGR-CoreBlock `v0.1.10`;
> aquí, el test en la ventana: decisión 52) y los diálogos no cambian de tamaño ni mueven sus botones al cambiar un
> dato (decisión 53, copia local hasta la pieza de OGR-GUI). Tareas T40 a T43. Con el mismo cambio, la spec 002
> (decisión 29): lo tecleado en el dibujo durante una orden va a la entrada X,Y.
>
> **Cambio (2) del 2026-12-20** (tras cerrarla, a petición de la propietaria): defecto de la Revisión 01 (R01-05). Los
> decimales de cada número dependen de la unidad del sistema, no solo de la magnitud: en MPa, MN y las unidades
> imperiales grandes se escriben con los decimales que hacen falta para leer lo que se lee en kPa (decisión 54). RF-25
> no cambia de texto: lo que se escribe a la vez en el nuevo sistema lleva ahora sus decimales. Tareas T44 a T47.
>
> **Cambio del 2026-12-21** (tras cerrarla, a petición de la propietaria): tema oscuro, tema claro y español de la
> Revisión 01 (R01-28). Las flechas de los campos numéricos, la fila elegida de una lista, la pestaña activa y los
> rótulos apagados de la barra de estado se leen en los dos temas (copia local de lo que se pide a OGR-GUI, decisión
> 55); el cambio de tema da sus colores a las ventanas abiertas (decisión 56); un proyecto nuevo nombra sus
> propiedades en el idioma de la ventana (decisión 57); la barra de estado cabe en 1280 px (decisión 58, ya resuelto);
> un dato de color se dibuja a 3:1 del lienzo (decisión 59). Tareas T48 a T52. Con el mismo cambio, las specs 006
> (decisión 17), 009 (43), 011 (63, 64) y 015 (59).
>
> **Cambio (2) del 2026-12-21** (tras cerrarla, a petición de la propietaria, por los avisos de OGR-CoreBlock de la
> `v0.1.23` y la `v0.1.24`): se fija la `v0.1.24` (decisión 60); los diálogos fijos pasan a la pieza común de OGR-GUI
> 0.2.6 y a `EditorDialog` del núcleo, y se quita la copia local (decisión 53, corregida), y el esquema de color del
> tema lo dice ya OGR-GUI (decisión 55 (e), quitada). Tareas T53 a T55. Con el mismo cambio, las specs 005 (decisión
> 17: las colas finas las mide el núcleo) y 009 (decisión 33: sin eficiencia, un bulón en el modo F no da fuerza).
>
> **Cambio del 2026-12-22** (tras cerrarla, por el aviso de OGR-CoreBlock de la `v0.1.25`): se fija la `v0.1.25`, que
> trae OGR-GUI 0.2.7 con lo que se le pidió en R01-09 y R01-28 (decisión 61); se quitan las copias locales de la
> decisión 55 (el estilo, la marca de la pestaña y los rótulos apagados) y de la spec 002 (decisiones 30, 31 y 33: la
> entrada X,Y y el recorte del mensaje). Tarea T56.
>
> **Cambio (2) del 2026-12-22** (tras cerrarla, a petición de la propietaria): ventanas, diálogos y menús de la
> Revisión 01 (R01-11). Cada ventana de proyecto abre con el tamaño y el estado de la usada la última vez y se
> recuerda al cerrar, y «Window» las pone en cascada o en mosaico (decisión 62); el fichero guarda la vista en que se
> guardó, fuera del modelo (formato 17, decisión 63); «View» en submenús de 20 entradas como mucho (decisión 64); la
> barra con los iconos de la suite (decisión 65); los diálogos de archivo empiezan en la carpeta del proyecto y un
> nombre con otra extensión pregunta antes de reemplazar (decisión 66); los botones de texto con borde (decisión 67,
> copia local de lo pedido a OGR-GUI). Tareas T57 a T63. Con el mismo cambio, las specs 003 (decisión 21: «Input Data»
> con «Apply» y el FS de diseño), 009 (44: las barras de los diseñadores), 010 (33: el valor actual en «Scale
> Wedges») y 012 (50: el motivo que guarda su sitio).
>
> **Cambio del 2026-12-23** (tras cerrarla, a petición de la propietaria): función nueva de la Revisión 01 (R01-34).
> «File ▸ Import Properties...» trae las propiedades de junta, bulón y gunita de otro proyecto, con sus distribuciones
> (RF-38 a RF-41, decisiones 68 a 71). Tareas T64 a T67. Con el mismo cambio, las propiedades de las specs 004, 009 y
> 012 se leen y se ponen sin cambiar su modelo ni el formato del fichero.
>
> **Cambio del 2026-12-24** (tras cerrarla, a petición de la propietaria, por los avisos de OGR-CoreBlock de la
> `v0.1.26` y la `v0.1.27`): se fija la `v0.1.27`, con OGR-GUI 0.2.8 (decisión 72). Tareas T68 y T69. Con el mismo
> cambio, la spec 011 (decisión 75: los números y los contornos en 3D, del núcleo) y la 009 (nota en la decisión 43).
>
> **Cambio (2) del 2026-12-24** (tras cerrarla, a petición de la propietaria): el logo del programa como icono de la
> aplicación y de sus ventanas (decisión 73). Tarea T70.
>
> **Cambio (3) del 2026-12-24** (tras cerrarla, a petición de la propietaria): el menú «Help» / «Ayuda» abre la
> documentación en el navegador (F1) y «About OGR InfraBlock» pasa a un diálogo como el de OGR Slip2D (RF-31, decisión
> 74). Tareas T71 y T72.
>
> **Cambio del 2026-12-25** (tras cerrarla, a petición de la propietaria, por el aviso de OGR-CoreBlock de la
> `v0.1.31`): se fija la `v0.1.31`, con OGR-GUI 0.2.11, y se quita la copia local del borde de los botones de texto
> (decisión 75). Tareas T73 y T74. Con el mismo cambio, la spec 004 (decisión 17: los ficheros de juntas de las versiones
> 7 y 9).
>
> **Cambio (2) del 2026-12-25** (tras cerrarla, a petición de la propietaria): ninguna institución en el programa, sus
> instaladores, sus README ni la cabecera de sus archivos (RF-3, RF-31, decisión 76), con la `v0.1.32` de OGR-CoreBlock.
> Tarea T75.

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
| Runner y comprobación de la regla 9 como piezas del paquete (`ogr_coreblock.testing`), petición de S-001 que cita esta spec (cambio de C-001) | OGR-CoreBlock | **dura** para RF-1 y RF-2 | la petición está respondida en `../../Promps/` y la etiqueta que fija este repositorio la incluye |
| Buscador de órdenes común, petición de S-001 que cita esta spec, y la de I-001 que se suma a ella (2026-12-07, en `../../Promps/`) | OGR-GUI (llega por el extra `[gui]` de OGR-CoreBlock) | **dura** para RF-28 | OGR-GUI lo publica en una etiqueta, OGR-CoreBlock la fija en su `[gui]` y la etiqueta de OGR-CoreBlock que fija este repositorio la incluye |

C-009 (normas de diseño) deja de ser dependencia de esta spec: la norma de diseño va con el FS de
diseño a la spec I-003, que ya la tiene como blanda (decisión 15). C-002 (orientaciones) no es
dependencia: las juntas en la barra de estado pasan a I-004 (decisión 14).

La necesitan (dependencia dura): I-002, I-004, I-015.

[DECIDIDO 2026-12-07, propietaria: seguir con esta spec aunque las dependencias duras no cuenten
todavía como hechas. Ese día C-001 y C-012 están «Hecho» en el roadmap de OGR-CoreBlock, pero no
existe ninguna etiqueta publicada (falta la `v0.1.0` que fija `pyproject.toml`), ni
`ogr_coreblock.testing`, ni el buscador de órdenes de OGR-GUI. Hasta que salgan se prueba contra el
árbol del núcleo (`--dev-core`), que no vale como evidencia de versión: la spec no se valida ni se
cierra sin la `v0.1.0` fijada.]

[2026-12-07, más tarde: OGR-CoreBlock responde la petición del runner y la regla 9 con
`ogr_coreblock.testing` en su árbol (`2026_12_07_coreblock_avisa_infrablock_testing.md`). Falta que
la `v0.1.0` lo traiga etiquetado; la etiqueta espera a que la suite de este programa y la de OGR
SupraBlock pasen con `runner.cli` contra el árbol que se etiquete.]

[2026-12-08: OGR-CoreBlock etiquetó la `v0.1.0` (con C-001, C-012 y `ogr_coreblock.testing`) y este
repositorio la tiene instalada: esas tres dependencias duras cuentan como hechas (T32). OGR-GUI
publicó el buscador de órdenes en `ogr-gui` v0.2.1 (su respuesta está en `../../Promps/`), pero la
`v0.1.0` de OGR-CoreBlock fija `ogr-gui` v0.2.0: RF-28 espera a la etiqueta de OGR-CoreBlock que
suba esa fijación (T31).]

[2026-12-08, más tarde: OGR-CoreBlock etiquetó la `v0.1.1`, compatible, con `ogr-gui` v0.2.1 en su
`[gui]`. Este repositorio la fija y la tiene instalada: el buscador de órdenes cuenta como hecho.]

Última reevaluación: 2026-12-07 (`/sdd-clarify`), contra C-001, C-002, C-009 y C-012 terminadas y
sus avisos a OGR InfraBlock en `../../Promps/`; OGR-GUI `v0.2.0` (`ogr_ui`); la spec S-001 de OGR
SupraBlock (aprobada ese día) y su código de las tareas T1–T11; las specs 002–015 de este
repositorio donde se cruzan; y el análisis de interfaz, las notas de sesión, la ayuda y los
ejemplos instalados del programa de referencia en `../Referencias/`.

## Contexto y objetivo

OGR InfraBlock calcula las cuñas que forman tres familias de juntas alrededor de una excavación
subterránea. Esta spec crea lo que las demás necesitan para existir: el paquete con su runner de
tests y las reglas de la suite comprobadas por tests (regla 9, cabecera de licencia, `tr()`, toda
acción en un menú), el modelo de proyecto y su fichero `.ogrib`, la ventana principal con la
apariencia de OGR-GUI, deshacer y rehacer, idioma, temas, buscador de órdenes, el diálogo de ajustes
del proyecto y el **anfitrión del cálculo**: el mecanismo por el que cada análisis (cuñas de
perímetro y de frente, spec 005; tensiones in situ, 008; probabilístico, 012) se registra, se
recalcula al cambiar el modelo, guarda sus resultados y los marca como desfasados.

Esta spec **no calcula ninguna cuña** ni dibuja ninguna vista: dependen de ella la sección (002),
el eje (003), las juntas (004), las cuñas (005) y las vistas (011). El proyecto por defecto se
completa y se calcula a medida que llegan sus specs.

Lo que se toma del programa de referencia: cálculo automático al cambiar algo, unidades guardadas
en el proyecto, deshacer y rehacer, varios proyectos abiertos a la vez. Lo que se mejora: un
proyecto nuevo no es un documento vacío (B1), abrir un fichero no lanza otra copia del programa,
ninguna orden depende del foco (allí los atajos solo funcionan con el foco en la vista), nada sale
gris sin decir por qué, los resultados se guardan con el fichero (decisión de la propietaria del
2026-12-06), calcular no marca el proyecto como modificado (allí el probabilístico sí lo hace) y
cambiar de unidades no toca los datos (análisis de interfaz en `../Referencias/`,
`01_ventana_y_flujo_de_trabajo.md`, `02_menus_y_barras.md`, `03_dialogos_de_entrada.md`,
`05_lecturas…`, `_notas_sesion.md`; capturas 001, 010–020, 030–035, 110–113).

Usa de OGR-CoreBlock la 012 (unidades) y su runner común; de OGR-GUI (`ogr_ui`), temas, `tr()`,
`Preferences`, `PreferencesDialog`, la barra de estado, `disabled_reasons`, `background`,
`file_folders`, `dialog_size` y los ayudantes de test `testing.menus` y `testing.texts`.

## Usuarios / actores

- Geotécnico de túneles y minería que dimensiona sostenimiento frente a cuñas.
- Revisor que abre un proyecto ajeno y comprueba datos y resultados.
- La API, sin ventana, que hace todo lo que hace la ventana; el servidor MCP y el cálculo por lotes
  la exponen en la spec 015.

## Historias de usuario

- H1: Como geotécnico quiero que al abrir el programa haya un proyecto válido, para editar un caso
  en vez de construirlo desde cero.
- H2: Como geotécnico quiero guardar y abrir proyectos en un fichero legible, y tener varios
  abiertos en el mismo programa, para comparar alternativas.
- H3: Como geotécnico quiero deshacer cualquier cambio del modelo, para probar sin miedo.
- H4: Como usuario quiero encontrar cualquier orden escribiendo su nombre, para no buscarla en los
  menús.
- H5: Como usuario quiero saber siempre si lo que veo está calculado con el modelo actual.
- H6: Como usuario quiero la interfaz en español o en inglés y en tema claro u oscuro.

## Requisitos funcionales (EARS)

Esqueleto y reglas:

- **RF-1** (ubicuo): EL SISTEMA tendrá `tests/_runner.py`, que correrá la suite con el runner común de OGR-CoreBlock (el mismo comportamiento que C-001, RF-8 a RF-17, RF-27 y RF-29 a RF-31: en paralelo por defecto, en serie cada 100 commits, tests de tiempos al final y solos, ventanas cerradas entre tests, ajustes aislados) y terminará con sus totales y `Failed: 0` como veredicto; con `--dev-core` lo dirá antes y después de los totales.
- **RF-2** (ubicuo): EL SISTEMA tendrá un test que recorre todo archivo versionado (contenido de texto, nombre, ruta y metadatos de imágenes y PDF) y falla, con archivo, línea y nombre, ante el nombre de la empresa del programa de referencia, de cualquiera de sus programas o de sus extensiones de fichero, con la lista común de OGR-CoreBlock armada a partir de fragmentos y sin excepciones por línea; las palabras ordinarias de la geotecnia («dip», «slide», «sliding»…) están permitidas.
- **RF-3** (ubicuo): EL SISTEMA tendrá tests que fallan, nombrando el archivo o el texto: si un archivo Python o YAML de la integración continua no empieza por las dos líneas de licencia de la suite (`# SPDX-License-Identifier: AGPL-3.0-or-later` y `# Copyright (C) 2026 Samuel Sáez López`); si un texto visible no pasa por `tr()`, no tiene su español o una clave sobra (`ogr_ui.testing.texts`); y si una acción no está en la barra de menús o está deshabilitada sin su porqué (`ogr_ui.testing.menus`).
- **RF-4** (ubicuo): EL SISTEMA separará las capas `core → api → {gui, mcp_server}`, y un test fallará, nombrando el módulo y la importación, si `core` importa Qt, VTK, `ogr_ui`, `ogr_coreblock.ui`, `ogr_coreblock.units`, `mcp` o una capa superior; si `api` importa Qt, VTK, `ogr_ui`, `ogr_coreblock.ui`, `mcp`, `gui` o `mcp_server`; o si algún módulo nombra `ogr_core` (OGR-Core).

Proyecto y fichero:

- **RF-5** (evento): CUANDO el programa arranque o el usuario elija «Nuevo», EL SISTEMA abrirá el proyecto por defecto: cada sección del modelo con los valores por defecto que da su spec, que juntos forman el caso de la tabla «Proyecto por defecto», con los ajustes por defecto del usuario si los hay (RF-26), y lo calculará si el cálculo automático está activo.
- **RF-6** (ubicuo): EL SISTEMA guardará el proyecto en un fichero de extensión `.ogrib`, JSON válido según RFC 8259 (sin `NaN` ni `Infinity`) y en UTF-8, con: el identificador y la versión del formato (un entero), la versión del programa y la de OGR-CoreBlock que lo escribieron, la clave del sistema de unidades (OGR-CoreBlock 012), los ajustes del proyecto, cada sección del modelo en unidades internas y los resultados de cada análisis con la huella del modelo y las versiones del programa y de OGR-CoreBlock que los calcularon. Los decimales y demás opciones de visualización no se guardan en él.
- **RF-7** (ubicuo): EL SISTEMA escribirá en los resultados un valor no finito como la cadena `"inf"`, `"-inf"` o `"nan"` y lo leerá de vuelta igual; en los datos del modelo no admitirá valores no finitos.
- **RF-8** (evento): CUANDO el usuario abra un fichero de una versión anterior del formato, EL SISTEMA lo convertirá paso a paso a la actual (una sección que falta toma los valores por defecto de su spec), lo dirá en la barra de estado («Convertido del formato N al M; se guardará en el M») y no reescribirá el fichero hasta que el usuario guarde.
- **RF-9** (no deseado): SI el fichero no es válido (JSON roto, otro formato, versión posterior, un campo que esta versión no conoce, un campo que falta, un valor fuera de rango o no finito en los datos), ENTONCES EL SISTEMA no abrirá nada, dirá qué campo (con su ruta en el fichero) o qué versión lo impide y por qué, y dejará como estaban los proyectos abiertos.
- **RF-10** (ubicuo): EL SISTEMA guardará escribiendo primero un fichero temporal en la misma carpeta y sustituyendo después el anterior, de modo que un fallo al guardar deje intacto el fichero que había; el fallo se dirá con su motivo y ofrecerá «Guardar como».
- **RF-11** (no deseado): SI al guardar el fichero ha cambiado en disco desde que se abrió o se guardó por última vez, ENTONCES EL SISTEMA lo dirá y ofrecerá sobrescribir, guardar como o cancelar.
- **RF-12** (evento): CUANDO se abra un fichero cuyos resultados guardados no correspondan a la huella del modelo o a las versiones del programa y de OGR-CoreBlock en uso, EL SISTEMA los marcará como desfasados y los recalculará si el cálculo automático está activo; si no lo está, los mostrará como «Resultados sin calcular».
- **RF-13** (evento): CUANDO el usuario abra un fichero teniendo otro proyecto abierto, EL SISTEMA lo abrirá en otra ventana del mismo proceso; si ese fichero ya está abierto, activará su ventana en lugar de abrirlo otra vez.
- **RF-14** (evento): CUANDO se lance el programa con un fichero (desde el explorador o la línea de órdenes) y ya haya un proceso del programa abierto por el mismo usuario, EL SISTEMA le pasará el fichero a ese proceso por un canal local del sistema operativo (sin red) y el nuevo proceso terminará; si el proceso abierto no responde en 2 s, el nuevo abrirá el fichero por su cuenta.
- **RF-15** (evento): CUANDO el usuario cierre un proyecto con cambios del modelo sin guardar, EL SISTEMA preguntará una sola vez por ese proyecto con «Guardar», «No guardar» y «Cancelar»; el cálculo de un resultado (determinista, probabilístico o barrido) y los cambios solo de visualización no cuentan, y un proyecto devuelto con deshacer al estado guardado no tiene cambios.
- **RF-16** (evento): CUANDO el usuario salga del programa, EL SISTEMA cancelará el cálculo en marcha y preguntará, proyecto a proyecto, por los que tengan cambios; «Cancelar» en cualquiera detiene la salida.
- **RF-17** (ubicuo): EL SISTEMA ofrecerá en «File» / «Archivo»: «New» / «Nuevo» (Ctrl+N), «Open...» / «Abrir...» (Ctrl+O), «Open Recent» / «Abrir reciente» (los 8 últimos; uno que ya no existe se quita de la lista y se dice), «Open File Location» / «Abrir la carpeta del fichero» (deshabilitada con su motivo si el proyecto no se ha guardado), «Save» / «Guardar» (Ctrl+S), «Save As...» / «Guardar como...» (Ctrl+Shift+S), «Close» / «Cerrar» (Ctrl+W), «Preferences...» / «Preferencias...» y «Exit» / «Salir» (Ctrl+Q).

Deshacer, cálculo y ajustes:

- **RF-18** (ubicuo): EL SISTEMA permitirá deshacer y rehacer (Ctrl+Z, Ctrl+Y) toda edición del modelo y de los ajustes del proyecto, con una entrada con nombre por diálogo aceptado o aplicado o por orden, hasta 200 pasos por proyecto, cada proyecto con su historial; el historial se ve en un desplegable junto a «Deshacer» y en «Edit» / «Editar» > «History...» / «Historial...», desde donde se vuelve a un punto concreto. El historial no se guarda en el fichero.
- **RF-19** (evento): CUANDO cambie el modelo (una edición, deshacer, rehacer o abrir un fichero) y el cálculo automático esté activo, EL SISTEMA recalculará los análisis activos y avisará a las vistas y a la barra de estado; la huella del modelo no incluye las unidades, los nombres, los colores ni la visualización.
- **RF-20** (opcional): DONDE el usuario desmarque «Auto Compute» / «Cálculo automático» en «Analysis» / «Análisis» (marcado por defecto; preferencia del usuario, no del proyecto), EL SISTEMA no recalculará hasta la orden «Compute» / «Calcular» (F9), la barra de estado dirá «Resultados sin calcular» mientras los resultados no correspondan al modelo, y al volver a marcarlo recalculará lo desfasado.
- **RF-21** (no deseado): SI un análisis falla al calcular, ENTONCES EL SISTEMA dirá en la barra de estado cuál y por qué, mantendrá abierto el proyecto sin tocarlo y seguirá con los demás análisis.
- **RF-22** (ubicuo): EL SISTEMA hará en segundo plano, con progreso y un «Cancel» / «Cancelar» que lo detiene y deja los resultados anteriores marcados como desfasados, todo cálculo que pueda tardar más de 1 s (`ogr_ui.background`).
- **RF-23** (ubicuo): EL SISTEMA tendrá «Project Settings...» / «Ajustes del proyecto...» (Ctrl+J) en «Analysis» / «Análisis», un diálogo con árbol de páginas al que cada spec añade la suya (una página sin campos no se muestra). Esta spec trae «Units» / «Unidades» (los seis sistemas de OGR-CoreBlock 012, por defecto «Metric, stress as kPa», con la lista de unidades que resulta) y «Analysis» / «Análisis» (una casilla por análisis registrado, marcada por defecto; las specs 005, 008 y 012 añaden la suya).
- **RF-24** (no deseado): SI el usuario intenta aceptar los ajustes con todos los análisis desmarcados, ENTONCES EL SISTEMA no lo aceptará y dirá en la página que al menos uno debe estar activo.
- **RF-25** (evento): CUANDO el usuario cambie el sistema de unidades, EL SISTEMA no cambiará ningún valor interno y escribirá a la vez en el nuevo sistema todo número que muestre (campos, tablas, barra de estado, gráficas e informe), con el símbolo de su unidad (OGR-CoreBlock 012).
- **RF-26** (ubicuo): EL SISTEMA tendrá en el diálogo de ajustes «Defaults...» / «Por defecto...» con «Make current settings the default» / «Hacer de estos los valores por defecto» (los guarda como ajustes de los proyectos nuevos, también el del arranque) y «Restore original program defaults» / «Restaurar los de fábrica» (pone los de fábrica en el diálogo y olvida los del usuario); los datos del modelo (sección, eje, juntas…) no son ajustes y no les afecta.
- **RF-27** (estado): MIENTRAS un análisis esté desmarcado en los ajustes, EL SISTEMA no lo calculará y lo dirá donde se muestren sus resultados («Análisis desactivado en los ajustes del proyecto»).

Ventana:

- **RF-28** (ubicuo): EL SISTEMA tendrá un buscador de órdenes (Ctrl+K, «Find Command...» / «Buscar orden...» en «View» / «Ver» y su botón en la barra de herramientas; el texto es el de OGR-GUI) que encuentra por su nombre, en el idioma activo y en inglés, sin distinguir mayúsculas ni tildes, toda acción de los menús (también las dinámicas, como los recientes) y la ejecuta; una acción deshabilitada aparece con su motivo y no se ejecuta; Escape cierra solo el buscador.
- **RF-29** (estado): MIENTRAS una orden esté deshabilitada, EL SISTEMA dirá por qué en la barra de estado al pasar sobre ella (`ogr_ui.disabled_reasons`) y en el buscador de órdenes.
- **RF-30** (ubicuo): EL SISTEMA tendrá una ventana principal por proyecto con barra de menús, barra de herramientas (Nuevo, Abrir, Guardar, Deshacer con su historial, Rehacer, Calcular, Ajustes del proyecto, Buscar orden; cada uno con el icono de la suite y su nombre y atajo en la sugerencia — cambio del 2026-12-22, decisión 65; antes, «todos con su texto, sin iconos») y la barra de estado de OGR-GUI; sin cinta. El área de vistas y el panel lateral los trae la spec 011.
- **RF-31** (ubicuo): EL SISTEMA ordenará los menús según el flujo: «File» / «Archivo», «Edit» / «Editar», «View» / «Ver», «Analysis» / «Análisis», «Geometry» / «Geometría», «Joints» / «Juntas», «Support» / «Sostenimiento», «Statistics» / «Estadística», «Tools» / «Herramientas», «Window» / «Ventana», «Help» / «Ayuda»; un menú aparece con la spec que trae su primera orden, nunca vacío ni con entradas «llegará más tarde». Esta spec trae Archivo, Editar, Ver, Análisis, Ventana (los proyectos abiertos) y Ayuda («Help Topics» / «Temas de ayuda», F1, que abre en el navegador la documentación en el idioma de la interfaz, y «About» / «Acerca de», con las versiones del programa, de OGR-CoreBlock y de OGR-GUI, el autor y la licencia — cambio del 2026-12-24, decisión 74).
- **RF-32** (ubicuo): EL SISTEMA mostrará en la barra de estado el estado del cálculo («Ready» / «Listo», «Computing...» / «Calculando...», «Results not computed» / «Resultados sin calcular», el error de RF-21) y los avisos de esta spec, y dejará en ella el sitio de lo que traen otras specs (las tres juntas en su color, spec 004; el FS mínimo con su criterio, spec 005; coordenadas y entrada X,Y, specs 002 y 011).
- **RF-33** (evento): CUANDO el usuario cambie el idioma (inglés o español) o el tema (claro u oscuro) en «Preferencias...» (`ogr_ui` `PreferencesDialog`), EL SISTEMA aplicará el tema al momento y el idioma sin reiniciar, rehaciendo las ventanas con los mismos proyectos, historiales y resultados, y recordará los dos en la siguiente sesión (`ogr_ui.Preferences`).
- **RF-34** (ubicuo): EL SISTEMA no tendrá ninguna orden que dependa de dónde esté el foco: todas responden desde el menú, el buscador y su atajo con el foco en cualquier parte de la ventana, también justo después de cerrar un diálogo.

Las propiedades de otro proyecto (cambio del 2026-12-23):

- **RF-38** (evento): CUANDO el usuario elija otro proyecto en «File ▸ Import Properties...» / «Importar propiedades...», EL SISTEMA enseñará sus propiedades de junta, bulón y gunita, con sus datos en las unidades del proyecto abierto y cómo están respecto a él (no está, está igual, hay otra con ese nombre), para marcar cuáles importar. Leerá los ficheros de cualquier versión del formato.
- **RF-39** (evento): CUANDO una propiedad elegida se llame como otra del proyecto con otros datos, EL SISTEMA preguntará si la sustituye o la añade con otro nombre; sin respuesta no importará nada.
- **RF-40** (ubicuo): EL SISTEMA importará cada propiedad entera, con sus distribuciones y el mismo valor físico sean cuales sean las unidades de los dos proyectos, y dirá antes de importar qué cambia en lo que había y qué necesita que este proyecto no tiene.
- **RF-41** (ubicuo): La importación será un solo paso del historial y tendrá sus operaciones en la API: una que lee sin cambiar nada y otra que importa.

API:

- **RF-35** (ubicuo): EL SISTEMA dará en la API, sin ventana, cada operación de esta spec (nuevo, abrir, guardar, cerrar y validar un proyecto; leer y cambiar los ajustes; calcular; deshacer, rehacer e historial), y la ventana las usará en lugar de repetirlas; el servidor MCP y el cálculo por lotes las exponen en la spec 015.

## Requisitos no funcionales

- Rendimiento: del arranque a la ventana con el proyecto por defecto, < 5 s en el PC de desarrollo
  (test de tiempos; el borrador ya pedía 5 s). El objetivo de B2 (editar y redibujar en < 400 ms con
  la herradura y tres juntas) lo miden las specs 005 y 011, que traen el cálculo y las vistas.
- Fichero: abrir y guardar sin cambios da los mismos bytes (orden fijo de las claves, sangría de 2,
  salto de línea final); cada versión del formato tiene un fichero de ejemplo en los tests que debe
  seguir abriendo.
- Validación: esta spec no tiene cálculo propio. Lo externo que comprueba son las unidades (de
  OGR-CoreBlock 012, ya validadas contra NIST SP 811). Los datos del proyecto por defecto los
  contrasta cada spec con la captura y las notas de sesión del programa de referencia.
- Idiomas: inglés y español completos; los nombres de interfaz se fijan en las dos lenguas.
- Sin red ni telemetría: el canal de RF-14 es local del sistema operativo (tubería con nombre en
  Windows, socket local en Linux y macOS), propio del usuario, y no abre ningún puerto.

## Proyecto por defecto

El caso con que arranca el programa de referencia (captura 001, `_notas_sesion.md` y
`03_dialogos_de_entrada.md` en `../Referencias/`), salvo dos cambios: las unidades de la suite
(decisión de la propietaria del 2026-12-06) y una sección de partida (el programa de referencia
arranca sin sección; la guía de interfaz pide un caso válido). Cada spec define y prueba su parte;
esta tabla es el contraste de conjunto (RF-5).

| Sección (spec) | Valores |
|---|---|
| Ajustes (001) | Métrico, tensiones en kPa; todos los análisis registrados activos |
| Sección (002) | Una plantilla de partida (circular, herradura o baúl, con sus dimensiones): la fija la spec 002 |
| Eje y modo (003) | Túnel; trend 0°, plunge 0°; longitud infinita (si se activa, 50 m); FS de diseño 1; norma «Ninguna»; peso específico de la roca 27 kN/m³ y del agua 9,81 kN/m³; sin sismo; sin tamaño mínimo de cuña (si se activa, peso 1 kN y ángulo de vértice 0°); cuñas de frente calculadas |
| Juntas (004) | J1 45/180, J2 45/060, J3 45/300, combinación 1-2-3, todas con «Joint Property 1» |
| Propiedad de junta (004) | «Joint Property 1»: Mohr-Coulomb, φ = 35°, c = 100 kPa, resistencia a tracción 0 kPa, presión de agua constante 0 kPa, continuidad infinita, ondulación 0° |
| Probabilístico (012) | Determinista; si se activa: hipercubo latino, 10 000 muestras, semilla constante 10116 |
| Sostenimiento (009), agua (007), tensiones (008) | Ninguno |

Resultado de referencia que se puede contrastar cuando lleguen 002 y 005: con un círculo de 15 m de
radio (40 tramos) y estas juntas, el programa de referencia da seis cuñas de perímetro, la de suelo
[1] estable y la inferior izquierda [2] con FS 15,597 (notas de sesión, «Crear un caso nuevo»).

## UX

Reglas de la guía de interfaz (`spec/constitution/guia-de-interfaz.md`, que remite a la de
OGR-CoreBlock): B1 (modelo válido al abrir: RF-5), B2 (cada cambio recalcula: RF-19, RF-22), B5
(estado del cálculo a la vista: RF-32), B6 (nada gris sin decir por qué: RF-17, RF-29), B7 (una
orden, un sitio fiable: RF-28, RF-31, RF-34), B8 (Escape cierra solo el editor activo), B9 (deshacer
antes que confirmar, sin otra instancia: RF-13, RF-14, RF-18), B12 (unidades coherentes: RF-25).

Lista por pieza (Block):
- [x] La acción está en un menú y en el buscador de órdenes.
- [x] Lo deshabilitado dice por qué.
- [x] Los colores de cuñas, juntas y estados coinciden con el resto de vistas y se distinguen también sin color. (No aplica en 001: no hay vistas.)
- [x] Cada número lleva su unidad o criterio.
- [x] Cambiar un dato recalcula y redibuja (o muestra progreso y Cancelar).
- [x] Las entradas numéricas seleccionan al entrar y validan en línea. (No aplica en 001: no hay entradas numéricas.)
- [x] Escape cierra solo el editor activo; todo se deshace.
- [x] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro. (Validación del 2026-12-08, tras rehacer el icono del buscador al cambiar de tema.)
- [x] Ningún nombre del programa de referencia (regla 9).

Lista de OGR-GUI que aplica: Diálogo (título, unidades, validación al escribir, botón con verbo,
cabe en 1366×728, «Restaurar»); Acción y entrada de menú (deshabilitada con su porqué, mismo icono y
nombre que en los otros programas); Barra de estado (el color nunca solo, «…» legible entero);
Proceso largo (hilo, Cancelar de verdad); Texto (corto, verbo en el botón).

## Casos límite

- Fichero ya abierto: se activa su ventana (RF-13), también si llega desde el explorador (RF-14).
- Fichero de solo lectura o en una carpeta sin permiso: Guardar dice por qué y ofrece Guardar como
  (RF-10).
- Fichero cambiado en disco por otro programa, la API o el MCP mientras está abierto (RF-11).
- Ruta o nombre con «ñ», tildes o espacios, o en una carpeta sincronizada (OneDrive).
- Fichero con un campo desconocido o de una versión posterior (RF-9); de una versión posterior del
  programa con el mismo formato: se abre y sus resultados se recalculan (RF-12).
- FS infinito de una cuña estable en los resultados (RF-7).
- Todos los análisis desmarcados (RF-24).
- Cambio de unidades con el proyecto abierto: los valores internos no cambian (RF-25); se deshace y
  marca el proyecto como cambiado, pero no deja desfasados los resultados (RF-19).
- Deshacer tras abrir otro proyecto: cada proyecto tiene su historial (RF-18); deshacer hasta el
  estado guardado deja el proyecto sin cambios (RF-15); al pasar de 200 pasos se pierde el más viejo.
- Calcular (también el probabilístico) no marca el proyecto como cambiado (RF-15).
- Cálculo automático desactivado y fichero guardado: el fichero guarda los resultados con su huella,
  y al abrirlo se ven como desfasados (RF-12).
- Un análisis que falla (RF-21); salir con un cálculo en marcha (RF-16).
- Lista de recientes con ficheros borrados o movidos (RF-17).
- El proceso abierto que no responde al recibir un fichero (RF-14).
- Cambio de idioma con un diálogo abierto o un cálculo en marcha: se aplica al cerrar el diálogo y
  al terminar o cancelar el cálculo.
- Proyecto sin sección, juntas paralelas, plantillas imposibles: de las specs 002, 004 y 005.

## Fuera de alcance

- Importar los modelos del programa de referencia: exigiría nombrar sus extensiones en el diálogo de
  abrir (regla 9); los casos de contraste se teclean en los tests.
- Atajos de teclado configurables por el usuario.
- Asistente con IA dentro del programa y comprobación de actualizaciones (sin red).
- Autoguardado y recuperación tras un cierre inesperado (ningún programa de la suite lo tiene; spec
  propia si se quiere).
- Asociar la extensión al programa en el instalador de Windows (RF-14 cubre el lanzamiento con un
  fichero).
- Lo que pasa a otras specs (decisiones 13 y 14): plantillas de sección (002); panel del eje, modo
  túnel o pozo, cuñas de frente, FS y norma de diseño (003); juntas en la barra de estado (004); FS
  mínimo en la barra de estado (005); área de vistas, selector de vistas, varias vistas a la vez,
  panel lateral con la lista de cuñas y su filtro (011); tipo de análisis probabilístico (012);
  resumen del proyecto (014); servidor MCP y cálculo por lotes (015).

## Criterios de finalización

- [x] Todos los RF con su test en verde y la suite entera en verde, con la `v0.1.0` de OGR-CoreBlock
      fijada (no con `--dev-core`). (2026-12-08: con la `v0.1.1`, 105 tests.)
- [x] El proyecto por defecto abre con los datos de la tabla que ya tengan su spec. (En 001, solo los
      ajustes: unidades y análisis activos.)
- [x] Demostración manual del flujo nuevo → editar ajustes → guardar → abrir otro → deshacer, y de
      abrir un fichero desde el explorador con el programa abierto, en los dos idiomas y los dos
      temas. (Capturas aceptadas el 2026-12-07; la propietaria da por buena la demostración el
      2026-12-08.)
- [x] Lista UX marcada.

## Decisiones de la reevaluación

[DECIDIDO 2026-12-07, propietaria: reevaluar con el mismo criterio que S-001 y escribir aquí el mismo
diseño (las dos preguntas de ese día). Las respuestas concretas de abajo son de la reevaluación con
ese criterio; las propias de este programa (menús, 18; Ctrl+J, 7; arranque en 5 s, 11) quedan para
su revisión. El número es el de la lista de la clarificación.]

**Ambigüedades**

1. **Runner (RF-1).** Igual que el de OGR-CoreBlock (C-001), sin copiarlo. La suite usa un runner
   común en un paquete y un `tests/_runner.py` fino en cada programa. El de OGR-CoreBlock vive en su
   `tests/`, fuera del paquete: S-001 ya pidió que lo publique como `ogr_coreblock.testing` antes de
   la `v0.1.0`, y la petición cita I-001. [CAMBIO 2026-12-07: OGR-CoreBlock lo publica en su árbol
   como `ogr_coreblock.testing` (`runner.cli`, `rule9`, `header`; aviso en `../../Promps/`) para la
   `v0.1.0`. `tests/_runner.py` llama a `runner.cli` con lo que el repositorio dice de sí mismo; el
   aviso de `--dev-core` (`DEV CORE` antes y después de los totales) y la negativa a medir otro árbol
   u otra versión (código 2) son del runner común. La cabecera de RF-3 se comprueba también con la
   pieza común.] Descartado: copiarlo (dos runners que se separan; principio 1 de Block).
2. **Versión del núcleo en el fichero (RF-6).** Se guarda `ogr_coreblock.__version__` (la etiqueta es
   «v» más esa versión). Con `--dev-core` se escribe la del árbol, y el runner avisa de que esa
   corrida no vale como evidencia.
3. **Unidades y decimales (RF-6).** Se guarda la clave del sistema (`UnitSystem.key`, «metric_kpa»),
   como el programa de referencia (guarda las unidades en el proyecto) y como S-001. Los valores van
   siempre en unidades internas (aviso de C-012). Los decimales no van al fichero: son del usuario,
   en las opciones de visualización (spec 011).
4. **Resultados (RF-6).** Una sección por análisis, con la huella del modelo y las versiones que los
   calcularon (decisión del 2026-12-06), también las muestras del probabilístico (decisión del mismo
   día en este programa). Su contenido lo define cada análisis (005, 008, 012, 013).
5. **Qué es un cambio del modelo (RF-15, RF-19).** Las unidades se guardan, se deshacen y marcan el
   proyecto como cambiado, pero quedan fuera de la huella del modelo: no dejan desfasados los
   resultados. Calcular nunca marca el proyecto como cambiado (el borrador, RF-20; el programa de
   referencia sí lo hace con el probabilístico, y su análisis de interfaz lo señala como fallo). El
   cálculo automático es una preferencia del usuario: ni se guarda en el proyecto ni se deshace.
6. **Cálculo automático (RF-20).** Activo por defecto, como el «Autocompute» del programa de
   referencia (menú «Analysis»). Aquí: casilla en «Análisis», preferencia del usuario; atajo de
   «Calcular»: F9, como S-001 y OGR FEM2D.
7. **Ajustes del proyecto (RF-23).** Ctrl+J, el atajo del programa de referencia, que no choca con
   ninguno de esta spec. El nombre en español es «Ajustes del proyecto», como S-001 (el borrador
   decía «Configuración del proyecto»): las specs 003 y 012 lo cambian en su reevaluación.
8. **Valores por defecto del usuario (RF-26).** Son ajustes, no datos del modelo: el proyecto por
   defecto conserva sección, eje y juntas (B1). Se aplican a los proyectos nuevos.
9. **Varios proyectos y varias vistas (RF-13).** Una ventana por proyecto dentro del mismo proceso,
   como S-001. Las varias vistas del mismo proyecto (pestañas o mosaico, Ctrl+1…Ctrl+0) van dentro
   de cada ventana y son de la spec 011. «Ventana» lista los proyectos abiertos; la 011 añade sus
   vistas. Descartado: una ventana MDI con documentos y vistas mezclados, como el programa de
   referencia: dos niveles de documentos difíciles de seguir.
10. **Qué recalcula y redibuja esta spec (RF-19).** El anfitrión recalcula los análisis registrados y
    avisa a quien escucha; en esta spec solo escucha la barra de estado. Las vistas, la lista de
    cuñas y la estereográfica se suscriben en la spec 011.
11. **Rendimiento.** El arranque se mide hasta la ventana con el proyecto por defecto (sin VTK todavía:
    llega con la 011), < 5 s como pedía el borrador. Los 400 ms de B2 los miden la 005 y la 011.
12. **Buscador (RF-28).** Busca también las órdenes dinámicas y las deshabilitadas (con su motivo, sin
    ejecutarlas), sin distinguir mayúsculas ni tildes. La clave de `tr()` es el texto inglés.

**Contradicciones**

13. **Dependencia circular.** El borrador ponía en la 001 un proyecto nuevo «calculado» con una
    sección de plantilla (RF-14), las juntas por defecto (RF-15), la lista de cuñas (RF-8–RF-10), el
    panel del eje (RF-7) y el FS mínimo (RF-6), pero las secciones, las juntas y las cuñas son de las
    specs 002–005, que dependen de esta. Esta spec trae el anfitrión del cálculo y el proyecto por
    defecto como datos: cada spec trae sus valores por defecto, y la tabla «Proyecto por defecto»
    queda como contraste de conjunto.
14. **Lo que sale de la 001.** Plantillas de sección → 002 (ya trata la sección y la tabla de
    coordenadas). Panel del eje → 003 (sus RF-4 y RF-5 ya lo tienen). Juntas en la barra de estado →
    004 (necesita orientaciones, C-002). FS mínimo en la barra de estado → 005. Área de vistas,
    selector, varias vistas, vistas deshabilitadas con su motivo, panel lateral con la lista de
    cuñas, su filtro («Filter List…», «Por defecto») y el resaltado en todas las vistas → 011 (ya trae
    los paneles; la 005 da los datos, su RF-19). Resumen del proyecto → 014 (lo usa el informe).
15. **Páginas de ajustes.** Cada página la define una sola spec. Modo túnel o pozo, cuñas de frente,
    FS de diseño y norma de diseño → 003 (sus RF-7, RF-14 y RF-16; C-009 ya es blanda allí; aviso de
    C-009). Tipo de análisis determinista o probabilístico, muestreo y semilla → 012 (su RF-1). Por
    eso C-009 deja de ser dependencia de la 001.
16. **Idioma sin reiniciar (RF-33).** OGR-GUI guarda el idioma y reinicia (`ogr_ui.user_prefs`); el
    borrador pedía «sin reiniciar». Se sigue el camino de OGR Data y S-001: rehacer las ventanas con
    el mismo proyecto, historial y resultados. `PreferencesDialog` ya emite `language_changed`.
17. **Regla 9 sin excepciones (RF-2).** Como C-001: los nombres se arman a partir de fragmentos y la
    lista no se escribe en ningún archivo versionado; vive en OGR-CoreBlock (petición de S-001).
18. **Menús (RF-31).** El borrador pedía nueve como mucho, con «Ver» que incluía las ventanas, y el
    programa de referencia tiene diez (File, Edit, View, Boundaries, Analysis, Support, Statistics,
    Tools, Window, Help). Se igualan a S-001 en lo común (Archivo, Editar, Ver, Análisis, Juntas,
    Sostenimiento, Ventana, Ayuda) y se añaden los propios: «Geometry» / «Geometría» (sección,
    terreno y truncamiento, como pedía la spec 002), «Statistics» / «Estadística» (spec 012) y
    «Tools» / «Herramientas» (anotación, spec 011). «Ventana» lista los proyectos abiertos (decisión
    9). Ninguno aparece vacío.
19. **Importar modelos de la referencia.** Fuera de alcance (regla 9; decisión 38). Se cierra la duda.

**Casos límite**

20. **Abrir desde el explorador (RF-14).** Canal local del sistema (Qt `QLocalServer`: tubería con
    nombre en Windows), sin red ni puertos, como S-001. B9: abrir otro proyecto no lanza otra copia.
21. **Fichero cambiado en disco (RF-11).** Se comprueba al guardar, por el contenido, no con un
    vigilante continuo.
22. **Salir con varios proyectos (RF-16).** Una pregunta por proyecto (el borrador, RF-19).
23. **Autoguardado.** Fuera de alcance; la escritura atómica (RF-10) evita el fichero roto.
24. **Recientes (RF-17).** Ocho, en las preferencias del usuario (`ogr_ui.Preferences`, aislables en
    los tests con `OGR_SETTINGS_DIR`, regla 5). El programa de referencia tiene «Recent Folders» y
    «Recent File»; aquí solo ficheros, como el resto de la suite.
25. **Resultados de otra versión con el cálculo automático apagado (RF-12).** Se marcan desfasados y no
    se recalculan hasta «Calcular».
26. **FS infinito en JSON (RF-7).** `"inf"`/`"nan"` como cadenas en los resultados; en los datos, un no
    finito es un error.
27. **Campos desconocidos (RF-9).** Se rechazan nombrándolos: nada se pierde en silencio.
28. **Otra versión del programa con el mismo formato.** Se abre; sus resultados se recalculan (RF-12).
29. **Rutas con tildes y OneDrive.** UTF-8 sin escapar y un test con «ñ» en la ruta.
30. **Historial (RF-18).** 200 pasos; volver al estado guardado deja el proyecto sin cambios (huella
    del documento comparada con la guardada).
31. **Fallo de un análisis (RF-21).** Se dice y no se cierra nada.
32. **API (RF-35).** Esta spec trae a la API sus operaciones y la ventana las usa (el borrador, RF-31).
33. **Versión anterior del formato (RF-8).** El formato empieza en la versión 1, con su fichero de
    ejemplo. Cada spec que añada una sección sube la versión y trae su conversión (falta la sección →
    sus valores por defecto).
34. **Entradas numéricas (borrador, RF-30).** Seleccionar al entrar y aceptar coma o punto es de cada
    campo numérico: lo cumplen las specs que traen campos (002 en adelante), con la lista UX. Esta
    spec no tiene ninguno.

**Choques con la constitución**

35. **Regla 7.** Los ajustes cuyo efecto no llega en esta spec salen de ella (15). Quedan las unidades,
    cuyo cambio se prueba en lo que muestra el programa (RF-25), y las casillas de análisis, que
    aparecen con cada análisis registrado (RF-23); en esta spec se prueban con análisis de prueba
    registrados solo en los tests.
36. **Regla 1 y principio 3.** Sin fórmulas propias; la validación numérica de las cuñas va a la 005.
37. **Lo común se pide.** Runner y lista de la regla 9 → OGR-CoreBlock; buscador de órdenes → OGR-GUI
    (peticiones de S-001, que citan esta spec). El modelo, el fichero, el historial y el anfitrión
    del cálculo se escriben aquí con el mismo diseño que S-001 (decisión de la propietaria del
    2026-12-07): `AGENTS.md` pone «modelo, fichero, deshacer (spec 001)» en `core/project/`. Queda
    como riesgo (plan): si las dos copias crecen igual, se propondrá moverlas a OGR-CoreBlock.
38. **Regla 9 e importación.** Los filtros del diálogo de abrir nombrarían las extensiones prohibidas.
39. **Cabecera (RF-3).** Dos líneas, como OGR-CoreBlock y S-001. Se corrige la regla 4 de `AGENTS.md`
    y `ogr_infrablock/__init__.py`.

**Desfasado**

40. **`pyproject.toml`.** La licencia pasa a la forma SPDX (`license = "AGPL-3.0-or-later"`, con
    `setuptools>=77`), como OGR-CoreBlock: la forma de tabla deja de admitirse el 2027-02-18. La
    versión se escribe una vez, en `ogr_infrablock/__init__.py`. La fijación `v0.1.0` se queda; hasta
    que exista la etiqueta, el plan dice cómo se monta el `.venv` sin ella.
41. **Unidades (C-012).** Por defecto «Metric, stress as kPa» (`DEFAULT_SYSTEM`); seis sistemas (el
    programa de referencia de túneles ofrece cinco, sin psf; el núcleo tiene los seis de los dos
    programas). La conversión se hace solo en la frontera: la API y la interfaz importan
    `ogr_coreblock.units` y `core` no (RF-4).
42. **Normas (C-009).** Ver 15. Cuando llegue (spec 003), la norma se guarda por su nombre y sus quince
    coeficientes, como pide el aviso de C-009.
43. **C-001 ha crecido** (tiempos, binarios, dos líneas de cabecera): recogido en RF-1 a RF-3.
44. **OGR-GUI 0.2.0**: las piezas que se usan están en «Contexto».
45. **Orientaciones (C-002, aviso punto 10).** El borrador mostraba «J1: 45/180» sin declarar C-002:
    pasa a la 004, que la tiene como dura.
46. **Proyecto por defecto completo**: la tabla de arriba, de la captura, las notas y los diálogos.

## Consecuencias en otros documentos (2026-12-07)

Hechas al aprobar las decisiones:

- Roadmap de Block (`../../00_ROADMAP.md`): C-009 deja de ser blanda de I-001; I-001 cita las dos
  peticiones de S-001.
- Regla 4 de `AGENTS.md` y `ogr_infrablock/__init__.py`: cabecera de dos líneas (decisión 39).
- Respuestas de este programa a los avisos de OGR-CoreBlock sobre unidades, normas y orientaciones
  (punto 10) en `../../Promps/`.

Pendientes para la reevaluación de cada spec (no se tocan ahora: están en borrador):

- 002: recibe las plantillas de sección y la sección del proyecto por defecto.
- 003: recibe la norma de diseño (página de ajustes) y el nombre «Ajustes del proyecto».
- 004: recibe las juntas en la barra de estado.
- 005: el FS mínimo en la barra de estado; su RF-19 cita la lista del panel de la 011.
- 011: recibe el área de vistas, el selector, varias vistas, el panel lateral con la lista de cuñas,
  su filtro y el resaltado.
- 012: recibe el tipo de análisis en los ajustes y el nombre «Ajustes del proyecto».
- 014: recibe el resumen del proyecto.

## Decisiones del cambio del 2026-12-17 (OGR-CoreBlock `v0.1.14`, OGR-GUI `0.2.3`)

47. **Los rótulos de la barra de estado no ensanchan la ventana.** Un `QLabel` pide su texto entero como ancho mínimo,
    y los permanentes de la barra se suman al de la ventana: con un texto largo (las notas de un probabilístico de
    muchas muestras) OGR SupraBlock vio una ventana de 2 247 240 px que Windows no pudo crear (su R01-36). OGR-GUI
    0.2.2 trae `ogr_ui.widgets.StatusLabel`, de tamaño independiente de su texto, que lo corta con «…» y lo da entero
    en su ayuda. Son `StatusLabel` el estado del cálculo (RF-32), las notas de los análisis (RF-21, RF-27) y los huecos
    de la barra que llenan las demás specs (`status_slot`). Descartado: limitar a mano el ancho de cada rótulo
    (OGR-GUI ya lo resuelve igual para la suite).
48. **Las tablas se leen enteras.** `fit_columns` de `ogr_ui.columns` en las siete tablas propias (información de
    cuñas y de bulones, analizador de combinaciones, analizador de orientaciones y la alineación del gráfico del eje,
    variables aleatorias y tabla de coordenadas): cada columna tan ancha como su cabecera y sus celdas, lo que sobra
    para todas, una cabecera larga en dos líneas y, si falta sitio, la tabla se desplaza. Se quitan sus políticas
    propias (`resizeColumnsToContents`, `Stretch`, `ResizeToContents`), que pisan el ajuste. La tabla de juntas hereda
    de `JointOrientationTable` y lo recibe del núcleo; el árbol de la automatización no es una tabla y se queda como
    está. Lo comprueba `cuts` de `ogr_ui.testing.columns` con la letra de la interfaz, en inglés y en español: antes
    del cambio cortaba «Máx. relativo» en la tabla de variables y la etiqueta de la alineación.

## Decisiones del cambio del 2026-12-19 (OGR-CoreBlock `v0.1.19`, OGR-GUI `0.2.5`)

49. **Se fija la `v0.1.19` de OGR-CoreBlock** (desde la `v0.1.14`), en un commit propio: `pyproject.toml` y la versión
    que comprueba `test_runner.py`; el entorno, reinstalado desde la etiqueta (`ogr-coreblock` 0.1.19, `ogr-gui` 0.2.5,
    `mcp` 2.3.0). Trae, de la `v0.1.15`, el eje de la eficiencia «Linear» y el bulón que se acorta (spec 009,
    decisiones 32 y 33); de la `v0.1.16`, `JointStrength` (no hace falta aquí); de la `v0.1.17`, BS 8006-1:2010 la
    última en la lista de normas (la lista es común) y `factor_uses` (opcional); de la `v0.1.18`, el número fuera de
    rango que se queda en su cuadro (decisión 50) y el halo de los rótulos de la estereográfica; de la `v0.1.19`,
    OGR-GUI 0.2.5 (`interface_fonts()` con las fuentes de iconos: `test_columns.py` deja de depender del orden). **El
    extra `[mcp]` pasa a `mcp>=2.1,<2.4`**, como el del núcleo: el SDK 2.4.0 ya no escribe las claves `title` del
    esquema de cada herramienta, y el contrato congelado de la spec 015 (`tests/data/mcp_contract.json`) lleva 490.
    Descartado: fijar solo la `v0.1.15`, que basta para el cálculo; los avisos piden la última y las intermedias no
    cambian ningún cálculo de este programa (con la `v0.1.19` instalada y nada más tocado, la suite pasa).
50. **Un número fuera de rango no se guarda en la propiedad.** Desde la `v0.1.18` (spec 016 de OGR-CoreBlock, RF-37)
    un `ValueBox` deja escrito el número fuera de su rango, con su motivo, y lo devuelve. El editor de propiedades de
    junta del núcleo guarda en la propiedad mostrada lo que muestran sus campos mientras se editan, y también lo de las
    páginas de este programa: con «-5» en «Water Pressure» o «-2» en «Joint Structure», al elegir otra propiedad (con
    sus cuadros válidos) el editor quedaba sin motivo y OK habilitado, con el número dentro sin que se viera. Las dos
    páginas conservan ahora el último número válido de la propiedad. Repasados los nueve archivos de `gui/` con
    `ValueBox`: los demás leen al aplicar tras `invalid_reason()`, o el número no llega al proyecto (el diálogo de
    escalado convierte un límite no positivo en «sin límite», como cuando Qt lo recortaba a 0). Descartado: impedir
    cambiar de propiedad mientras haya un motivo (el editor es del núcleo; OGR SupraBlock resolvió igual sus familias).
51. **La lupa sigue al tema sola.** OGR-GUI 0.2.4 rehace el icono de la acción del buscador al cambiar el tema, al
    volver al bucle de eventos (lo que este programa le avisó el 2026-12-08). Se quitan `MainWindow.follow_theme` y su
    llamada en `change_theme`, que lo rehacían aquí (la validación del 2026-12-08); el test del tema cambiado en vivo pasa
    por el bucle de eventos antes de mirar el icono, y comprueba que la ventana ya no lo rehace.

## Decisiones del cambio del 2026-12-20 (Revisión 01)

52. **Una celda abierta con una tecla guarda esa tecla** (B8; las tablas de las specs 002, 004, 007, 012 y 013). La
    revisión tecleó «65» en el buzamiento de una junta elegido con un clic y quedó «5», un dato válido que nada
    avisaba: la primera tecla abría el editor y la selección aplazada de la `ValueBox` del núcleo (B8: el valor se
    selecciona al entrar) llegaba después y la segunda tecla la sustituía. OGR-CoreBlock lo arregló en la `v0.1.10`
    (`EntrySelection`: la selección se anula si llega una tecla antes; petición de OGR SupraBlock del 2026-12-15, que
    cita esta revisión), y la `v0.1.19` fijada lo trae. Faltaba el test **en esta ventana**:
    `tests/test_typed_cells.py`, con eventos reales, tecla a tecla y 20 ms entre teclas, sin llamar a `createEditor`
    a mano (que no pasa por el camino que fallaba). Cubre la tabla de juntas de «Input Data» (buzamiento, dirección
    y la dispersión del probabilístico: «65», «0.5» y «-30»; −30° de buzamiento se rechaza y la celda conserva su
    valor, y en la dirección queda 330°), B8 tal cual con doble clic y F2 (el valor entero seleccionado), y las tablas
    de texto de Qt, que nunca fallaron: coordenadas, malla de agua y alineación del gráfico del eje. Con la selección
    aplazada de antes puesta en memoria, los de la tabla de juntas fallan («65» da «5»). Descartado: una compensación
    local, como la que tuvo OGR SupraBlock mientras esperaba: el núcleo ya lo hace.
53. **Un diálogo no cambia de tamaño ni mueve sus botones al cambiar un dato o de pestaña** (UX; los diálogos de las
    specs 002 a 012). Qt pone como mínimo de una ventana el de su diseño cada vez que lo recalcula y la agranda si lo
    pasa; `open_at_content_size` abre al tamaño del contenido y `FormDialog` a su mínimo, así que lo que aparecía
    movía OK justo cuando se iba a pulsar: el motivo en rojo de un número vacío (+18 px en «Field Stress», las mallas
    y los bulones sueltos de perímetro y de frente y «Section Template»; +33 px en «View Limits», con dos líneas), la
    peor combinación y el aviso «Out of date» del analizador (+30 y +20 px), el tipo «Grouted dowel» de «Bolt
    properties» (+23 px de ancho), y la página «Joint Properties» de «Input Data», que el editor del núcleo mide solo
    al enseñarse (+172 px de ancho). Ahora, `gui/steady_dialogs.py`: el contenido de cada diálogo en una zona
    desplazable; al enseñarse por primera vez, el diálogo fija su mínimo en lo que pide entonces su contenido entero
    y abre a ese tamaño; después, lo que aparece ocupa sitio dentro y lo que no cabe se desplaza. El motivo y los
    botones quedan fuera, siempre a la vista. Antes de medir enseña una vez cada página de sus pestañas, al ancho con
    el que abrirá y sin pintar, para que cuente el mínimo que piden al enseñarse; y los formularios abren con una
    línea de más para el motivo mientras no lo hay, de modo que el primero de una línea no saca la barra. Lo usan
    `FormDialog` (con sus 16 subclases), «Input Data», el analizador de combinaciones, «Shotcrete Properties» y los
    `EditorDialog` del núcleo que crea este programa («Bolt properties» y el editor de una distribución de sus
    botones). Es la pieza que OGR SupraBlock pidió a OGR-GUI y a OGR-CoreBlock el 2026-12-19 (petición abierta,
    blanda, copiada a este programa), copiada de la suya (su R01-39, del mismo autor y con la misma licencia) con los
    dos añadidos; con la etiqueta, se quita el módulo y se llama a la común en los mismos sitios. Los `EditorDialog`
    que el núcleo abre por su cuenta (la distribución de un parámetro del editor de juntas) esperan a esa etiqueta.
    Lo prueba `tests/test_steady_dialogs.py`: cada diálogo que abre una acción de la ventana, y los que abren una orden
    o una edición, recorridas sus casillas, opciones, desplegables, pestañas y números (vacíos y fuera de rango), en
    inglés y en español, al tamaño de apertura y en su mínimo: el mismo tamaño y OK en el mismo sitio. Sin la pieza,
    fallan. Descartado: esperar a OGR-GUI (prioridad alta); reservar solo el sitio del motivo (no cubre el analizador
    ni los anchos); abrir con holgura (un motivo de dos líneas la agota). [Cambio (2) del 2026-12-21: la pieza común
    llegó con la `v0.1.22` del núcleo y se quitó la copia (decisión 60).]

## Decisiones del cambio (2) del 2026-12-20 (Revisión 01, R01-05)

54. **Decimales según la unidad (RF-25; B12).** Los decimales eran los de OGR-CoreBlock 012 por magnitud (tensión,
    fuerza, peso y peso específico 2), iguales en los seis sistemas. En kPa bastan; en MPa, la unidad de los ejemplos de
    la referencia, la presión necesaria se leía «0.03 MPa» en el techo del tutorial de inicio (0,031820) y en la [6]
    (0,02595), «0.01 MPa» en la [10] (0,005474) y «0.00498 MPa» en la [9] (el cero falso del núcleo, con tres cifras),
    en un mismo panel; el peso específico de la roca, «0.03 MN/m³». Ahora, para cada sistema y magnitud,
    d = máx(d₀, ⌈d₀ + log₁₀ f⌉), con d₀ los decimales del núcleo y f una unidad del sistema en la interna: un paso del
    último decimal nunca es mayor que uno de la unidad interna con los suyos (0,01 kPa, 0,01 kN), y una presión de 1 kPa
    se lee con tres cifras en todos los sistemas. Sale MPa, MN, MN/m y MN/m³ con 5; toneladas con 3 (los que escribe la
    referencia en toneladas); tons y kips 3, tons/ft y kips/ft 4, tons/ft² y ksf 4, tons/ft³ y kips/ft³ 5; kPa, psf y
    lbs como antes (no se baja de d₀); longitudes, áreas, volúmenes, ángulos, FS, escala y números sin unidad, como
    antes. Fijos por unidad, no por valor: las columnas quedan alineadas, y el cero de verdad se escribe con los
    decimales de su unidad («0.00000 MPa»); un valor no nulo que se escribiría como cero sigue con la regla del núcleo.
    Un solo sitio lo decide: `api/units.decimals_of(units)` (el `Decimals` del núcleo para el sistema); `api/units.write`
    y `number` lo usan si no se les dan decimales, y `SectionWindow.units()` lo pasa a `Units`, que usan los diálogos y
    los editores del núcleo; el diálogo de estadísticas escribía con los decimales por defecto y pasa a `units.text`.
    Así la barra de estado, el panel, la tabla de cuñas, el analizador, las vistas, el informe, los CSV y los diálogos
    escriben el mismo valor con el mismo texto. No cambian las cajas de número (guardan 8 decimales), las cotas (spec
    011), las gráficas, el formato `.ogrib` (los decimales no se guardan: decisión 3) ni hay opción de decimales (spec
    011, decisión 37). Validación: las presiones necesarias del tutorial de inicio que publica la referencia,
    0,031820274, 0,004978158 y 0,005474 MPa, se leen «0.03182 MPa», «0.00498 MPa» y «0.00547 MPa» en todos esos sitios;
    en kPa, como antes. Lo prueban `tests/test_units.py` (la tabla, la regla con los factores exactos, el cero) y
    `tests/test_decimals_by_unit.py` (la ventana). Descartado: los 3 decimales que escribe la referencia en MPa (la [9]
    con una cifra, «0.005»), 4 (dos cifras de 1 a 10 kPa), cifras significativas (columnas desalineadas) y corregir cada
    sitio que escribe. Lo común se pide a OGR-CoreBlock como valor por defecto de C-012 (dependencia blanda,
    `../../Promps/2026_12_20_infrablock_pide_coreblock_decimales_segun_unidad.md`); hasta su etiqueta, se hace aquí con
    su API pública (`Decimals` y el argumento `decimals` de `format` y de `Units`), sin copiar código; con ella,
    `decimals_of` llamará a la del núcleo.

## Decisiones del cambio del 2026-12-21 (Revisión 01, R01-28)

Tema y español. La propietaria pidió el 2026-12-21 reevaluarlo contra el código, la bibliografía y la documentación y
llevarlo hasta el final (la spec de la revisión, fuera del repositorio, con su plan y sus tareas). Dependencias
comprobadas (regla 10): las specs que corrige (001, 006, 009, 011, 012, 015) en `spec/completed/` y «Hecho»; de
OGR-CoreBlock, nada nuevo con la `v0.1.19` fijada (OGR-GUI 0.2.5); de OGR-GUI, lo que se pide es blando. Medido con el
criterio de WCAG 2.1 (1.4.3: 4,5:1 un texto; 1.4.11: 3:1 un elemento gráfico o un estado) en la ventana en Windows,
con el estilo `windows11` y la pantalla al 150 %. Sin cambio de cálculo, de formato ni de huella. Tareas T48 a T52.

55. **Lo que falta en la hoja de OGR-GUI, con una copia local** (RF-33; `gui/theme.py`, `gui/status_bar.py`). (a) Las
    flechas de un campo numérico: la hoja da caja y relleno a `QSpinBox` sin decir nada de sus botones y Qt pide las
    flechas al estilo de debajo, que con `windows11` no las dibuja y con `Fusion` deja un punto (0 y 3 píxeles a 3:1
    en el botón). Un estilo intermedio sobre el de la plataforma (`ProgramStyle`, puesto al arrancar en
    `apply_saved_look`) las dibuja como un triángulo del color del texto, gris si no se puede subir o bajar. (b) La
    fila elegida de una lista: con `windows11` su fondo es un gris del estilo (1,03 en oscuro y 1,09 en claro contra
    la lista); el mismo estilo la pinta con el color de selección del tema y una barra de 3 px a la izquierda (6,77 y
    5,06). (c) La pestaña activa solo cambiaba de fondo (1,24 y 1,27): una línea de 2 px arriba, de 4,70 y 3,98 contra
    la de al lado, sin cambiar su alto, en la hoja de cada ventana (no en la de la aplicación: `current_theme` de
    OGR-GUI la compara con las suyas). (d) Los rótulos apagados de la barra (ORTHO, OSNAP) tenían 4,04 y 4,08 y el
    aspecto de un botón deshabilitado: texto de 6,80 y 8,02 con un borde de su color. (e) El esquema de color del
    tema, que dibuja el cuadro de una casilla sin marcar (1,34 en oscuro): copia de OGR-GUI 0.2.6, que solo actúa
    mientras `ogr_ui.themes` no lo hace; se apaga sola al fijar OGR-CoreBlock `v0.1.22` o posterior [cambio (2) del
    2026-12-21: con la `v0.1.24` fijada se quita (decisión 60)]. Pedido a OGR-GUI
    (`Promps/2026_12_21_infrablock_pide_ogr_gui_flechas_pestana_y_fila_elegida.md`, blanda); cuando llegue, se quitan
    `gui/theme.py` (salvo `apply`) y `gui/status_bar.py` [cambio del 2026-12-22: llegó con OGR-GUI 0.2.7 y la `v0.1.25`
    del núcleo, y se quitaron (decisión 61)]. Descartado: imágenes en la hoja (archivos por color y tema;
    es elección de OGR-GUI); triángulos con bordes en la hoja (Qt los dibuja rectos); cambiar a `Fusion` o
    `windowsvista` (cambia toda la ventana y `Fusion` tampoco las dibuja). Los tests devuelven el estilo y el esquema
    (`tests/_gui.py`, regla 5).
56. **Un cambio de tema da sus colores a las ventanas abiertas** (RF-33). La barra de estado de OGR-GUI tiene
    `retheme()` y el programa no la llamaba: tras cambiar de tema, las coordenadas quedaban en el color del anterior
    (1,27 sobre la barra nueva), con el separador y los rótulos apagados. `MainWindow.apply_theme_colours()` pone otra
    vez la hoja de la ventana, llama a `retheme()` de su barra y vuelve a dar sus datos a la vista de delante (una vista
    3D lleva colores del tema en sus datos; las demás, al enseñarse, porque el tema está en su clave); las ventanas de
    vistas heredan la hoja. Un test recorre todos los widgets de una ventana con sus páginas visitadas y una ventana de
    vistas abierta y no admite ningún color del tema anterior. Descartado: rehacer las ventanas como al cambiar de
    idioma (pierde las ventanas de vistas, el encuadre y lo desplegado).
57. **Los nombres con que nace un proyecto, en el idioma de la ventana** (RF-5, RF-33). «Joint Property 1», «Bolt
    Property 1» y «Shotcrete Property 1» salían en inglés en español, mientras los editores comunes nombran las que se
    añaden en el idioma de la ventana («Propiedad de junta 2»). `project_new` recibe el traductor de la ventana
    (`tr`, el argumento traductor de la API, spec 015) y, con él, nombra así esas tres; sin él o en inglés, como
    siempre. Son datos: un proyecto creado en español los guarda en español; un nombre ya guardado o puesto por el
    usuario nunca se traduce. El proyecto nace sin modificar y sin paso de deshacer. Descartado: guardar la clave
    inglesa y traducirla al enseñarla (el informe, la automatización y la API dirían otro nombre que la ventana).
58. **La barra de estado cabe en 1280 px** (RF-32). Ya resuelto por la decisión 47 (`StatusLabel`): el mínimo medido con
    una orden en curso es 1089 px en español y 1060 en inglés, y la ventana no se queda ancha al acabar. Un test lo
    guarda con todos los textos de la barra largos en español, una orden en curso y un mensaje largo.
59. **Un dato de color se dibuja a 3:1 del lienzo** (RF-33). El azul de los bulones por defecto (`#1f4fd8`) tenía 2,49
    sobre el lienzo oscuro, y el comentario que decía «3:1 en los dos temas» era falso; el ocre de la gunita, 2,32 sobre
    el claro. `gui/wedge_colours.shown_colour` dibuja un color dado por el usuario (propiedad de bulón o de gunita,
    barras de la vista de probabilidad) con el mismo tono mezclado con blanco (lienzo oscuro) o negro (claro) lo justo
    para 3:1; uno que ya llega se dibuja tal cual. Lo usan los diseñadores, los bulones 3D (spec 011) y la vista de
    probabilidad (spec 012). El dato no cambia, ni en el fichero ni en el informe. Descartado: otro color por defecto
    (no arregla los del usuario; uno de 3:1 en los dos lienzos es un gris medio). El color de las cuñas y la luz de los
    contornos son de otra spec de la revisión.

## Decisiones del cambio (2) del 2026-12-21 (OGR-CoreBlock `v0.1.24`, OGR-GUI `0.2.6`)

Por los avisos de OGR-CoreBlock de la `v0.1.23` (que sustituye a los de la `v0.1.20` a la `v0.1.22`) y de la `v0.1.24`
(`Promps/`). Dependencias comprobadas (regla 10): el roadmap de OGR-CoreBlock marca publicadas la `v0.1.22` (spec 016,
RF-38, con `ogr-gui` 0.2.6), la `v0.1.23` (spec 004, RF-15 a RF-17) y la `v0.1.24` (spec 008, cambio del 2026-12-20,
RF-11 y RF-15); la etiqueta fijada pasa a ser la `v0.1.24`. Tareas T53 a T55.

60. **Se fija la `v0.1.24` de OGR-CoreBlock** (desde la `v0.1.19`): `pyproject.toml` y la versión que comprueba
    `test_runner.py`; el entorno, reinstalado desde la etiqueta (`ogr-coreblock` 0.1.24, `ogr-gui` 0.2.6, no editable).
    El extra `[mcp]` sigue en `mcp>=2.1,<2.4`. Lo que trae y lo que cambia aquí:
    - **Los diálogos fijos** (decisión 53). OGR-GUI 0.2.6 da `ogr_ui.dialog_size.hold_buttons` y
      `SteadyScrollArea` con los dos añadidos de este programa (cada página de las pestañas enseñada antes de medir y
      el sitio de una línea para el motivo, `reserve`), y `EditorDialog` del núcleo ya mete su editor en esa zona
      (spec 016 del núcleo, RF-38). Se borra `gui/steady_dialogs.py`; `FormDialog`, «Input Data», el analizador de
      combinaciones y «Shotcrete Properties» llaman a la pieza común en los mismos sitios y con los mismos mínimos;
      los `hold_editor` sobre «Bolt properties» y el editor de una distribución se quitan (lo hace el núcleo; con la
      copia encima, OGR-GUI da `ValueError` y el diálogo no se abre). Los `EditorDialog` que el núcleo abre por su
      cuenta (la distribución de un parámetro del editor de juntas) quedan fijos también. `tests/test_steady_dialogs.py`
      no cambia: mide lo que se ve.
    - **El esquema de color del tema** (decisión 55 (e)): `apply_theme` de OGR-GUI 0.2.6 lo dice y
      `forget_color_scheme` lo devuelve al sistema; `gui/theme.py` deja su copia y `apply` y `forget_scheme` llaman a
      las de OGR-GUI. Lo demás de la decisión 55 sigue pedido a OGR-GUI.
    - **Las partes finas** (`v0.1.23`; spec 005, decisión 17, corregida): cambia resultados de cuñas con colas.
    - **Sin eficiencia, un bulón en el modo F no da fuerza** (`v0.1.24`; spec 009, decisión 33, corregida): cambia
      resultados, del lado seguro.
    - Sin efecto aquí: la cara de un bloque delante de una superficie del contexto en su mismo plano (`v0.1.20`: la
      vista 3D lo hace sola) y la prueba de OpenGL de un programa congelado (`v0.1.21`: este programa no tiene
      ejecutable; cuando lo tenga, su `__main__` atenderá `PROBE_OPTION` antes que nada).
    Ni el formato ni el modelo cambian; los resultados guardados con otra versión del núcleo se marcan desfasados y se
    recalculan al abrir (decisión 3). Descartado: fijar solo la `v0.1.23` (el aviso de la `v0.1.24` pide saltar con lo
    de los dos en el mismo cambio) y conservar la copia local como red de seguridad (el diálogo no se abre con las dos).

## Decisiones del cambio del 2026-12-22 (OGR-CoreBlock `v0.1.25`, OGR-GUI `0.2.7`)

Por el aviso de OGR-CoreBlock de la `v0.1.25` (`Promps/2026_12_22_coreblock_avisa_suprablock_e_infrablock_v0.1.25.md`),
que responde al de OGR-GUI de su `v0.2.7`, que a su vez cierra las dos peticiones de este programa del 2026-12-21
(R01-09 y R01-28). Dependencias comprobadas (regla 10): la etiqueta `v0.1.25` de OGR-CoreBlock existe (PR #88, sobre
`9729b63`) y su `[gui]` fija `ogr-gui` `v0.2.7`; nada de `ogr_coreblock` cambia. Tarea T56.

61. **Se fija la `v0.1.25` de OGR-CoreBlock** (desde la `v0.1.24`): `pyproject.toml`, la versión que comprueba
    `test_runner.py`, `AGENTS.md` y los dos README; el entorno, reinstalado desde las etiquetas (`ogr-coreblock` 0.1.25,
    `ogr-gui` 0.2.7, no editable). OGR-GUI 0.2.7 hace lo que hacían las copias locales, que se quitan:
    - **La entrada X,Y** (spec 002, decisiones 30 y 31): `ogr_ui.point_entry.read_point` lee también dos números
      separados por blancos, con el mismo motivo y la misma ayuda (su español viene con OGR-GUI), y deja lo rechazado
      seleccionado entero y con el foco. Se borra `gui/point_entry.py`; las dos claves de `i18n/es_section.py`, que
      sobran, se quitan.
    - **El recorte del mensaje** (spec 002, decisión 33): `ElidingStatusBar.message_room` cuenta los widgets con nombre
      y `fit_message` recorta otra vez el mensaje cuando uno cambia. Con lo de la entrada y lo de los rótulos, se borra
      `gui/status_bar.py`: la ventana usa `OgrStatusBar` tal cual.
    - **Los rótulos apagados de la barra** (decisión 55 (d)): `toggle_off` a 4,5:1 y con borde, en OGR-GUI.
    - **El estilo** (decisión 55 (a) y (b)): `ogr_ui.themes.install_style`, que pone `SuiteStyle` (las flechas de un
      campo numérico y la fila elegida con una barra de `selection_mark`), lo llama `apply_saved_look` al arrancar, una
      vez; los tests lo quitan con `remove_style` (`tests/_gui.py`, regla 5). Se van `ProgramStyle`, `install_style`,
      `remove_style`, `installed` y `platform_style` de `gui/theme.py`, que se queda con `apply` y `forget_scheme`.
    - **La pestaña activa** (decisión 55 (c)): la línea de 2 px está en las hojas de los temas de OGR-GUI; la ventana ya
      no pone hoja propia (`window_sheet` se va) y `apply_theme_colours` solo llama a `retheme()` y a sus vistas
      (decisión 56).
    Los tests de R01-09 y R01-28 se quedan y miden lo mismo sobre lo que da OGR-GUI; los tres centinelas que avisaban de
    que había llegado (el espacio, el sitio del mensaje y la pestaña sin la hoja propia) pasan a comprobar que las
    copias no están y que la pestaña de al lado no lleva la marca. Ni el formato ni el modelo ni el cálculo cambian; los
    resultados guardados con la `v0.1.24` se marcan desfasados al abrir por la versión del núcleo (decisión 3).
    Descartado: conservar las copias como red de seguridad (harían lo mismo dos veces: la entrada leería dos veces cada
    punto y el estilo quedaría uno sobre otro).

## Decisiones del cambio (2) del 2026-12-22 (Revisión 01, R01-11)

Defectos de uso de la Revisión 01 (R01-11, «ventanas, diálogos y menús»), medidos en la ventana con OGR-CoreBlock
`v0.1.25` y OGR-GUI 0.2.7. Dependencias comprobadas (regla 10): las specs 001, 003, 009, 010, 011 y 012 en
`spec/completed/` y «Hecho» en el roadmap; lo de OGR-GUI que se usa (`window_places`, `file_folders`, `resources.icons`,
`command_search`) está en la 0.2.7 fijada. Blanda: el borde de los botones de texto en el tema de OGR-GUI (petición
del 2026-12-22). Tareas T57 a T63.

62. **Dónde abre la ventana de un proyecto, y cómo se ponen las ventanas** (RF-13). Cada ventana abría a 1100 × 700 en
    una esquina, también desde una maximizada, y nada se recordaba. Ahora el controlador la coloca antes de enseñarla
    con `ogr_ui.window_places`: el tamaño y el estado (maximizada o no) de la ventana de proyecto activada la última
    vez, desplazada 32 px; sin ninguna abierta, los de la última que se cerró (preferencia `main_window_geometry`,
    guardada al cerrar cada una, también para otra sesión); la primera de todas, el 85 % de la pantalla o 1100 × 700 si
    es pequeña. «Window» gana «Cascade», «Tile Side by Side» y «Tile Stacked»: las ventanas de proyecto (no las de
    vistas) en el área disponible de la pantalla de la activa, en el orden de «Window»; una maximizada vuelve a normal;
    si una ventana no puede ser tan estrecha (o tan baja) como su casilla, se hacen menos columnas (filas) y las demás
    van a la fila (columna) siguiente. Grises con una sola ventana, con su motivo. Descartado: pestañas (enseñan un
    proyecto cada vez, y comparar pide dos a la vista; cambiarían la base de la ventana, cuyos menús, paneles y barra
    de estado son de cada proyecto; la guía de este programa pide varios proyectos y vistas a la vez); un área de
    documentos dentro de una ventana (rehace la ventana entera).
63. **La vista en que se guardó un proyecto, en su fichero** (RF-6 a RF-8). Un proyecto guardado en 3D abría en la
    sección. El fichero pasa a la versión **17**: el sobre gana, tras `results`, el bloque `"window": {"view": <clave>}`,
    una de las once vistas del selector (`core.views.model.VIEW_KEYS`, la misma tupla que `gui.views_window.VIEWS`);
    una clave desconocida se rechaza por su ruta (`window.view`, decisión 27). Un fichero de la 16 se convierte con
    `section` (`tests/data/format_v17.ogrib`). No es del modelo: no entra en la huella ni en el historial, y cambiar de
    vista no marca el proyecto como modificado; se escribe al guardar con la vista de ese momento. La API lo lleva en
    el documento (`Document.window`): `project_open` lo lee y `project_save` lo escribe, así que un lote conserva la del
    fichero; un proyecto nuevo, `section`. Al abrir, la ventana enseña esa vista; si no se puede (B6), la sección y el
    motivo en la barra de estado. Descartado: guardarla en el modelo (cada cambio de vista sería un paso y una
    pregunta al cerrar); en las preferencias por ruta (se pierde al copiar el fichero).
64. **«View» en submenús** (RF-31). Tenía 67 entradas en su primer nivel. Ahora 19, y ningún nivel pasa de 20: Find
    Command…; «Select View ▸» (las once vistas con sus atajos); Zoom All; View Limits…; «Grid and Snap ▸»; «Toolbars and
    Panels ▸»; Filter Wedge Info…; Display Options…; Grayscale; «Data Tips ▸»; «3D View ▸» (cámara, traslación, cuñas
    visibles, reglas, animación); «Measure ▸» (Length & Angles y sus tres «Snap to…», que dejan de ser el submenú
    «Measure Snap»); «Bolts ▸» (cuáles se dibujan, modo de rotura, diagramas, intersecciones, bulones sueltos);
    «Contours ▸» (los nueve contornos y Contour Options…); «Water Grid ▸»; «End Wedge Visibility ▸»; «Tunnel Axis Plot
    ▸»; «Probability ▸»; Open Report in Browser. La tabla de acciones dice el submenú de cada una (`ActionSpec.submenu`,
    `VIEW_SUBMENUS`); ninguna cambia de clave, atajo ni texto, y el buscador de órdenes las encuentra con su ruta («View
    › 3D View»). Descartado: más menús en la barra (RF-31 fija los menús); un tercer nivel.
65. **Iconos en la barra** (RF-30). Los ocho botones llevan el icono de la suite (`ogr_ui.resources.icons`:
    `new_project`, `open_project`, `save`, `undo`, `redo`, `find_command`, `compute`, `project_settings`), solo icono,
    con el nombre y el atajo en la sugerencia; se rehacen al cambiar el tema (un icono guarda los colores del tema en
    que se hizo). Sustituye a la decisión del 2026-12-08 («cada botón con su texto»). La barra cabe en 1280 px.
    Descartado: icono y texto (no cabría).
66. **Dónde empiezan los diálogos de archivo, y qué nombre se escribe** (RF-10, RF-17). La ventana no se daba a
    `ogr_ui.file_folders`, que buscaba el proyecto donde esta ventana no lo tiene: los diálogos empezaban en
    Documentos. Ahora `file_folders.attach` con las preferencias y la ruta del documento: la última carpeta de esa
    ventana, la del proyecto, la última del programa (también de otra sesión) o Documentos, la primera que exista;
    abrir o guardar un proyecto la recuerda. Si el nombre elegido no acaba en `.ogrib` se escribe con `.ogrib` (un
    archivo de otro tipo elegido no se toca) y, si ese archivo existe, el programa pregunta antes de reemplazarlo
    (`questions.ask_replace`): el diálogo del sistema preguntó por otro. Descartado: cambiar la extensión elegida.
67. **Los botones de texto con borde** (UX). Las hojas de los temas de OGR-GUI dan a todo `QToolButton` un borde
    transparente; fuera de una barra, un botón de texto («Copy», «Paste», «Assign property to selected rows:» de la tabla
    de juntas del núcleo, la distribución de un dato) parece un rótulo. Copia local (`gui/text_buttons.py`) hasta que
    el tema lo dé (petición blanda del 2026-12-22): un filtro de la aplicación da a cada botón con texto fuera de una
    barra, sin `autoRaise`, al pulirlo, una hoja propia con borde del color `muted` del tema (6,7:1 y 6,0:1 en los
    diálogos claro y oscuro) y `selection_mark` bajo el puntero, rehecha al cambiar el tema. No toca la hoja de la
    aplicación (`current_theme` la compara con las de los temas). Descartado: hojas botón a botón (los del núcleo
    quedarían sin borde); el color `mid` de la paleta (1,7:1 y 1,2:1).

## Decisiones del cambio del 2026-12-23 (Revisión 01, R01-34)

68. **Se lee el fichero, no la ventana, y sin sus resultados** (RF-38). El fichero se lee como al abrirlo, con sus
    migraciones; los resultados se descartan antes: son casi todo su peso y ninguna propiedad depende de ellos. Si está
    abierto con cambios sin guardar, se dice y no se leen. El diálogo no es modal y empieza sin nada marcado; si el
    proyecto cambia mientras tanto, las filas se vuelven a comparar antes de importar. Fuera de alcance: leer las
    propiedades de otros programas (regla 9) y una biblioteca común a la suite.
69. **Un nombre ocupado se pregunta propiedad a propiedad** (RF-39). En la API, sin `if_same_name` (`replace` o `add`)
    se rechaza nombrando la propiedad. En el diálogo, cada fila trae su desplegable y empieza en «Add as «Rough (2)»»,
    que no cambia nada de lo que había. Sustituir conserva la clave y el sitio de la propiedad del proyecto, así que lo
    que la usa toma los valores nuevos. Una igual a la que ya hay no se repite. Dos del fichero con el mismo nombre no se
    pisan, y si el proyecto tiene varias con ese nombre no se puede sustituir. Descartado: una sola casilla «sobrescribir»
    para todas.
70. **Las distribuciones van con su propiedad, y nada se convierte** (RF-40). Las de una junta están dentro de la
    propiedad; las de un bulón o una gunita, en la parte `probabilistic` por la clave, y se ponen con la clave nueva
    (quitando las que esa clave tuviera). El fichero guarda unidades internas: entre un proyecto en MPa y otro en kPa no
    cambia ningún número. Avisos: las juntas o el sostenimiento que usan la sustituida, las distribuciones que se
    pierden, un agua que este proyecto no puede dar y una cota, que está en las coordenadas del otro proyecto. El número
    de cada muestra sale de la semilla y de la clave (spec 012): si la clave cambia al importar, las muestras son otras
    con la misma distribución.
71. **Un paso, «Import properties»** (RF-41). `properties_import_read` y `properties_import`; la ventana importa con la
    segunda y saca los avisos de la misma importación sin aplicarla, para no repetir las reglas.

## Decisiones del cambio del 2026-12-24 (OGR-CoreBlock `v0.1.27`, OGR-GUI `0.2.8`)

Por el aviso de OGR-CoreBlock de la `v0.1.27` (`Promps/2026_12_23_coreblock_avisa_suprablock_e_infrablock_v0.1.27.md`),
que incluye el de la `v0.1.26`. Dependencias comprobadas (regla 10): la etiqueta `v0.1.27` existe (PR #91, sobre
`16b8097`) y su `[gui]` fija `ogr-gui` `v0.2.8`. Tareas T68 y T69.

72. **Se fija la `v0.1.27` de OGR-CoreBlock** (desde la `v0.1.25`): `pyproject.toml`, `test_runner.py`, `AGENTS.md` y los
    dos README; el entorno, reinstalado desde las etiquetas. Lo que cambia aquí:
    - **Los números y los contornos de las vistas 3D** los hace el núcleo: se quita `gui/view3d_local.py` (spec 011,
      decisión 75).
    - **Los métodos de eficiencia** ya están en español en el núcleo, con las mismas palabras: salen de la lista de
      diferencias de `test_i18n.py`. Las dos claves se quedan en `i18n/es_report.py`: el informe de la API y del servidor
      MCP se traduce sin interfaz, solo con el catálogo del programa (`i18n.words`), y sin ellas saldrían en inglés.
    - **La fila de la estadística** de la tabla de juntas está siempre en su sitio, en gris con su motivo en el análisis
      determinista (antes, escondida).
    - **Las casillas numéricas** (OGR-GUI 0.2.8): una coma, una cifra que saca el número del rango o un decimal de más
      no entran, y un aviso bajo la casilla dice por qué.
    Ni el formato ni el modelo ni el cálculo cambian; los resultados guardados con la `v0.1.25` se marcan desfasados al
    abrir por la versión del núcleo (decisión 3). Sin adoptar, por ser opcional: `bolt_diagram` en lugar de
    `core/views/diagrams.py`, `Decimals.of_system` en lugar de la cuenta de la decisión 54 y `NumberBox` en los
    `QDoubleSpinBox` de `gui/annotation_dialogs.py`, `gui/charts.py` y `gui/view_panel.py`. `gui/text_buttons.py`
    (decisión 67) sigue: su borde llega con OGR-GUI 0.2.9, que esta etiqueta no trae.

## Decisiones del cambio (2) del 2026-12-24 (icono de la aplicación)

73. **El logo de OGR InfraBlock es el icono de la aplicación**, como en OGR SupraBlock. El juego es el de la suite, sin
    redibujar: 11 PNG de 16 a 512 px (los de 16, 24 y 32, dibujos ajustados a su tamaño, no el grande reducido), el
    `.ico` y el SVG, en `gui/icons/app/` y dentro del paquete instalado (`package-data` de `pyproject.toml`).
    - `gui/app_icon.py` da el icono con todos sus tamaños (`app_icon()`). El controlador lo pone en la aplicación
      (`QApplication.setWindowIcon`), de donde lo toman los diálogos y las ventanas sin padre; la ventana de proyecto y
      la de vistas lo ponen además ellas mismas.
    - **En Windows**, `__main__.py` da al proceso su identificador (`OpenGeoRock.OGRInfraBlock`,
      `set_windows_app_id()`) antes de crear la primera ventana; sin él, la barra de tareas enseña el icono de Python. Si
      falla, el programa arranca igual. En otros sistemas no hace nada.

## Decisiones del cambio (3) del 2026-12-24 (menú «Ayuda»)

A petición de la propietaria. Tareas T71 y T72.

74. **La documentación en el navegador, y «Acerca de» como en OGR Slip2D** (RF-31).
    - **«Help Topics» / «Temas de ayuda» (F1, que estaba libre)** abre la página de este programa en el sitio de la suite:
      `https://opengeorock.org/es/docs/infrablock/index.html` con la interfaz en español y
      `https://opengeorock.org/docs/infrablock/index.html` en inglés y en cualquier otro idioma. Las dos direcciones están
      solo en `gui/documentation.py`. La barra de estado dice qué dirección se abre; sin navegador, la da para escribirla
      a mano, sin diálogo.
    - **Por qué no es la llamada de red que prohíbe `AGENTS.md`.** El programa no envía ni recibe nada: entrega una
      dirección pública al navegador del sistema, y solo cuando el usuario lo pide. Al arrancar no se abre nada, y la
      dirección no lleva datos del usuario ni del proyecto. Es el criterio de OGR Slip2D.
    - **«About OGR InfraBlock»** (`gui/about_dialog.py`) era un aviso con cuatro líneas. Ahora: el icono de la aplicación
      (si lo hay; sin él no queda hueco), el nombre, la suite, la versión, el núcleo, la interfaz, la licencia, el autor,
      el sitio web con su enlace (la institución se quitó: decisión 76), qué hace el programa, qué permite la licencia y
      el aviso de que los resultados deben comprobarse. No lleva fecha de compilación: el repositorio no guarda ninguna. Se abre con
      `open()`. El enlace pasa por la misma función que la ayuda, y se vuelve a escribir al cambiar de tema, porque Qt le
      da el color al leer el texto.
    - Descartado: la documentación dentro del programa (la ayuda va en la web) y un `QTextBrowser` como el de OGR
      Slip2D, que mete el texto en un recuadro con su propia barra de desplazamiento.

## Decisiones del cambio del 2026-12-25 (OGR-CoreBlock `v0.1.31`, OGR-GUI `0.2.11`)

Por el aviso de OGR-CoreBlock de la `v0.1.31` (`Promps/2026_12_25_coreblock_avisa_suprablock_e_infrablock_v0.1.31.md`), que
incluye los de la `v0.1.28` a la `v0.1.30`. Dependencias comprobadas (regla 10): la etiqueta `v0.1.31` existe (PR #95,
sobre `0e11f84`) y su `[gui]` fija `ogr-gui` `v0.2.11`. Tareas T73 y T74.

75. **Se fija la `v0.1.31` de OGR-CoreBlock** (desde la `v0.1.27`): `pyproject.toml`, `test_runner.py`, `AGENTS.md` y los
    dos README; el entorno, reinstalado desde las etiquetas. Lo que cambia aquí:
    - **El giro vertical de las vistas 3D sigue al cursor**: arrastrar hacia abajo levanta el ojo y enseña el modelo desde
      arriba; hacia arriba, lo baja. Antes iba al revés. Lo hace el núcleo; aquí, un test en la ventana del programa.
    - **El borde de los botones de texto lo dan los temas** (OGR-GUI 0.2.9): se quita `gui/text_buttons.py` (decisión 67)
      con su filtro de la aplicación. Sus tests se quedan, midiendo el borde dibujado: a 3:1 o más en los dos temas, y sin
      él los botones de la barra y las flechas.
    - **La importación de juntas** lee también las versiones 7 y 9 (spec 004, decisión 17).
    Ni el formato ni el modelo ni el cálculo cambian; los resultados guardados con la `v0.1.27` se marcan desfasados al
    abrir por la versión del núcleo (decisión 3). Sin adoptar, por ser opcional: el grosor de las aristas en 3D. Los
    símbolos de la estereográfica y la orden «Wireframe» salen ya en el diálogo y en el menú del núcleo.

## Decisión del cambio (2) del 2026-12-25 (sin institución)

76. **La Universidad Politécnica de Cartagena no figura como institución** (indicación de la propietaria del 2026-12-25):
    la universidad es solo donde se hace el doctorado y no tiene otra vinculación con la suite.
    - «About OGR InfraBlock» pierde la fila de la institución (cambia la decisión 74); el editor de los instaladores, su
      `README.txt` y su página de bienvenida nombran solo al autor (spec 016); los README la quitan de los colaboradores,
      de la cita y del pie. En el equipo sigue diciendo dónde se hace el doctorado.
    - La cabecera de cada archivo pasa a `# Copyright (C) 2026 Samuel Sáez López` (RF-3), que exige la `v0.1.32` de
      OGR-CoreBlock: se fija en el mismo commit.
    - La 0.1.1 publicada no se corrige: sale con la próxima versión (decisión de la propietaria del mismo día).

## Dudas abiertas

- [DECIDIDO 2026-12-06, propietaria: extensión `.ogrib`. Los resultados del análisis se guardan en el fichero junto al modelo, con la versión del programa y de OGR-CoreBlock que los calculó; al abrir, si el modelo o esas versiones no coinciden, se marcan como desfasados y se recalculan.]
- [DECIDIDO 2026-12-06, propietaria: unidades por defecto del Sistema Internacional, las mismas en los dos programas: kN, kPa, m, kN/m³ y grados («Metric, stress as kPa»). Los otros sistemas siguen disponibles.]
- [DECIDIDO 2026-12-06, propietaria: se guardan también los resultados del probabilístico (muestras y estadísticas), con su semilla, como el resto de resultados.]
- [DECIDIDO 2026-12-06, propietaria: el buscador de órdenes va en **Ctrl+K**; Ctrl+Q sigue siendo «Salir».]
- [DECIDIDO 2026-12-07, en la reevaluación con el criterio de S-001 que eligió la propietaria: la plantilla por defecto y sus dimensiones pasan a la spec 002 con las plantillas (decisión 14); allí sigue la duda de si se ofrece también la sección del caso de contraste del Tutorial 01.]
- [DECIDIDO 2026-12-07, en la reevaluación con el criterio de S-001 que eligió la propietaria: no se importan los modelos del programa de referencia (regla 9, decisión 38).]
- [DECIDIDO 2026-12-07, en la reevaluación con el criterio de S-001 que eligió la propietaria (a revisar por ella): menús de RF-31, iguales a los de OGR SupraBlock en lo común (decisión 18).] [REVISADO 2026-12-08, propietaria: se quedan así.]
- [DECIDIDO 2026-12-08, propietaria, en la validación: las entradas que abren un diálogo terminan en tres puntos «...», como OGR-GUI y el resto de la suite, no en «…»; se avisa a OGR SupraBlock. El botón del buscador de órdenes de la barra lleva su texto, como los demás, no la lupa.]
