# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spanish of the messages of the core (``core/messages.py``; spec 001)."""

ES: dict[str, str] = {
    # reading a project file
    "The file is not valid JSON: {detail}": "El fichero no es JSON válido: {detail}",
    "The file is not UTF-8 text": "El fichero no es texto UTF-8",
    "The file is not an OGR InfraBlock project": "El fichero no es un proyecto de OGR InfraBlock",
    "The file is of format version {found}, later than this program's {current}: open it with a later "
    "OGR InfraBlock": "El fichero es de la versión {found} del formato, posterior a la {current} de este "
                      "programa: ábrelo con un OGR InfraBlock más reciente",
    "There is no conversion from format version {found}": "No hay conversión desde la versión {found} del formato",
    "Converted from format {old} to {new}; it will be saved in {new}":
        "Convertido del formato {old} al {new}; se guardará en el {new}",
    "{name} cannot be opened: {reason}": "{name} no se puede abrir: {reason}",
    "{name} cannot be saved: {reason}": "{name} no se puede guardar: {reason}",
    "{name} has changed on disk since it was opened or saved":
        "{name} ha cambiado en el disco desde que se abrió o se guardó",
    "{path}: this version does not know this field (a later version of the format, or a mistake)":
        "{path}: esta versión no conoce este campo (una versión posterior del formato, o un error)",
    "{path}: the field is missing": "{path}: falta el campo",
    "{path}: expected {expected}, found {found}": "{path}: se esperaba {expected} y hay {found}",
    "{path}: the value must be a finite number, not {found}": "{path}: el valor debe ser un número finito, no {found}",
    "{path}: «{found}» is not one of: {allowed}": "{path}: «{found}» no es ninguno de: {allowed}",
    "{path}: the format version must be a whole number from 1, not {found}":
        "{path}: la versión del formato debe ser un número entero desde 1, no {found}",
    # what a value is (the fields of the message above)
    "an object": "un objeto",
    "a list": "una lista",
    "a text": "un texto",
    "true or false": "verdadero o falso",
    "a whole number": "un número entero",
    "a number": "un número",
    # settings
    "{path}: at least one analysis must be active": "{path}: al menos un análisis debe estar activo",
    # the calculation
    "{analysis}: the calculation failed: {reason}": "{analysis}: el cálculo ha fallado: {reason}",
    "The calculation was cancelled: the results shown are out of date":
        "Se ha cancelado el cálculo: los resultados que se ven no corresponden al modelo",
    "{analysis}: analysis disabled in the project settings":
        "{analysis}: análisis desactivado en los ajustes del proyecto",
    # the section of the excavation (spec 002)
    "The section needs at least three vertices: it has {count}":
        "La sección necesita al menos tres vértices: tiene {count}",
    "The section has {count} vertices: at most {limit} are allowed":
        "La sección tiene {count} vértices: se admiten {limit} como máximo",
    "The section has no area: its vertices are on a line": "La sección no tiene área: sus vértices están en una recta",
    "The section crosses itself: segments {first} and {second} meet":
        "La sección se corta a sí misma: los tramos {first} y {second} se encuentran",
    "{path}: a vertex is two finite numbers, x and y": "{path}: un vértice son dos números finitos, x e y",
    "{count} repeated vertices were removed": "Se han quitado {count} vértices repetidos",
    "The section has {count} vertices: above {limit} the calculation and the drawing may be slow":
        "La sección tiene {count} vértices: por encima de {limit} el cálculo y el dibujo pueden ir lentos",
    "The X and Y of the section differ by more than four orders of magnitude, which may cause numerical problems: "
    "move it nearer the origin with Move Vertices":
        "Las X y las Y de la sección difieren en más de cuatro órdenes de magnitud, lo que puede dar problemas "
        "numéricos: acércala al origen con «Mover vértices»",
    "{path}: {reason}": "{path}: {reason}",
    "There is no section: draw one or use a template": "No hay sección: dibújala o usa una plantilla",
    "{path}: there is no vertex {number}": "{path}: no hay ningún vértice {number}",
    "{count} vertices were removed": "Se han quitado {count} vértices",
    "{joined} vertices were joined and {removed} collinear vertices removed":
        "Se han unido {joined} vértices y se han quitado {removed} vértices colineales",
    "The circle was made with {minimum} segments, the fewest allowed":
        "El círculo se ha hecho con {minimum} segmentos, el mínimo que se admite",
    "{path}: the floor must be below the centre and above the bottom of the circle (0 < h < R)":
        "{path}: la solera debe quedar por debajo del centro y por encima del fondo del círculo (0 < h < R)",
    "{path}: the three points of the arc are on a line": "{path}: los tres puntos del arco están en una recta",
    "{path}: the radius must be at least half the distance between the ends of the arc":
        "{path}: el radio debe ser al menos la mitad de la distancia entre los extremos del arco",
    "{path}: the centre cannot be the start of the arc": "{path}: el centro no puede ser el inicio del arco",
    "The file is a binary DXF: save it from the drawing program as a DXF in text (ASCII) form":
        "El fichero es un DXF binario: guárdalo desde el programa de dibujo como DXF de texto (ASCII)",
    "The file is not a DXF": "El fichero no es un DXF",
    "The DXF cannot be read at line {line}": "El DXF no se puede leer en la línea {line}",
    "No set of entities of the drawing forms a closed contour":
        "Ningún conjunto de entidades del dibujo forma un contorno cerrado",
    "The drawing has {count} closed contours: choose which is the section":
        "El dibujo tiene {count} contornos cerrados: elige cuál es la sección",
    "{path}: there is no contour {number}": "{path}: no hay ningún contorno {number}",
    "Line {line}: write two numbers, x and y, separated by a comma, a semicolon, a tab or spaces":
        "Línea {line}: escribe dos números, x e y, separados por una coma, un punto y coma, un tabulador o "
        "espacios",
    "There are no coordinates in the text": "No hay coordenadas en el texto",
    "{path}: must be greater than 0": "{path}: debe ser mayor que 0",
    "{path}: must be at least {minimum}": "{path}: debe ser al menos {minimum}",
    # the axis of the excavation and the mode of analysis (spec 003)
    "{path}: must be from {minimum} to {maximum}": "{path}: debe estar entre {minimum} y {maximum}",
    "{path}: three numbers are needed": "{path}: hacen falta tres números",
    "{path}: in vertical shaft mode the plunge is 90°: only the trend can be changed":
        "{path}: en modo pozo vertical el plunge es 90°: solo se puede cambiar el trend",
    "{path}: a design standard has {count} partial factors": "{path}: una norma de diseño tiene {count} coeficientes parciales",
    "{path}: there is no predefined design standard «{found}»": "{path}: no hay ninguna norma de diseño predefinida «{found}»",
    "{path}: a partial factor must be a finite number greater than 0 (that of the favourable variable actions "
    "may be 0)": "{path}: un coeficiente parcial debe ser un número finito mayor que 0 (el de las acciones "
                 "variables favorables puede ser 0)",
    "{path}: a design standard of the user needs a name that is not that of a predefined one":
        "{path}: una norma de diseño del usuario necesita un nombre que no sea el de una predefinida",
    "{path}: two design standards are called «{name}»": "{path}: dos normas de diseño se llaman «{name}»",
    "{path}: the standard chosen, «{name}», is not among the standards of the project":
        "{path}: la norma elegida, «{name}», no está entre las normas del proyecto",
    "There is no design standard «{name}»": "No hay ninguna norma de diseño «{name}»",
    "Lighter than the minimum wedge size": "Más ligera que el tamaño mínimo de cuña",
    "Smaller than a negligible wedge (Input Data, General)": "Menor que una cuña despreciable (Datos de entrada, General)",
    "Apex angle smaller than that of the minimum wedge size": "Ángulo de vértice menor que el del tamaño mínimo de cuña",
    # the joints and the combination (spec 004)
    "{path}: must be at least {minimum} and less than {maximum}":
        "{path}: debe ser al menos {minimum} y menor que {maximum}",
    "{path}: at least three joints are needed: there are {count}":
        "{path}: hacen falta al menos tres juntas: hay {count}",
    "{path}: the combination is three different joints, numbered from 1 to {count}":
        "{path}: la combinación son tres juntas distintas, numeradas de 1 a {count}",
    "{path}: joints {joints} use the joint property «{key}», which is not among the joint properties":
        "{path}: las juntas {joints} usan la propiedad de junta «{key}», que no está entre las propiedades de junta",
    "{path}: at least one joint property is needed": "{path}: hace falta al menos una propiedad de junta",
    "{path}: each joint property needs a key of its own": "{path}: cada propiedad de junta necesita una clave propia",
    "{path}: each joint property needs a name of its own": "{path}: cada propiedad de junta necesita un nombre propio",
    "{path}: a colour is written #rrggbb": "{path}: un color se escribe #rrggbb",
    "{path}: this strength model has {count} parameters": "{path}: este modelo de resistencia tiene {count} parámetros",
    "Joints {first} and {second} are parallel: they form no wedge":
        "Las juntas {first} y {second} son paralelas: no forman cuña",
    "There are only three joints: there is no other combination": "Solo hay tres juntas: no hay otra combinación",
    "What can be imported is one or more of: {allowed}": "Lo que se puede importar es uno o varios de: {allowed}",
    # importing joints (spec 004, RF-27)
    "{name} is neither a file of joints of the stereonet program nor a table of joints with the columns of an "
    "orientation": "{name} no es un fichero de juntas del programa de redes estereográficas ni una tabla de juntas "
                   "con las columnas de una orientación",
    "The file is of version {found} of the stereonet program: what is read are the projects of versions 7 and 8 and "
    "the results file of version 9": "El fichero es de la versión {found} del programa de redes estereográficas: se "
                                     "leen los proyectos de las versiones 7 y 8 y el fichero de resultados de la "
                                     "versión 9",
    "The file does not say its version of the stereonet program: what is read are the projects of versions 7 and 8 "
    "and the results file of version 9": "El fichero no dice de qué versión del programa de redes estereográficas es: "
                                         "se leen los proyectos de las versiones 7 y 8 y el fichero de resultados de "
                                         "la versión 9",
    "The file gives its orientations as «{found}», a format that is not known":
        "El fichero da sus orientaciones como «{found}», un formato que no se conoce",
    "The archive has a member whose name is not safe: «{found}»":
        "El archivo comprimido tiene un miembro cuyo nombre no es seguro: «{found}»",
    "The archive is too large to be read": "El archivo comprimido es demasiado grande para leerlo",
    "The file is cut short or damaged and cannot be read («{found}»)":
        "El fichero está cortado o dañado y no se puede leer («{found}»)",
    "The archive has no data of joints": "El archivo comprimido no tiene datos de juntas",
    "The table has no columns of an orientation (dip and dip direction, strike and dip, or trend and plunge of "
    "the pole): its first line is «{found}»": "La tabla no tiene las columnas de una orientación (buzamiento y "
                                             "dirección de buzamiento, rumbo y buzamiento, o trend y plunge del "
                                             "polo): su primera línea es «{found}»",
    "The set «{name}» has no poles: it has no mean plane": "La familia «{name}» no tiene polos: no tiene plano medio",
    "The set «{name}» has no weighted mean plane: some of its poles have no valid weight of Terzaghi":
        "La familia «{name}» no tiene plano medio ponderado: algunos de sus polos no tienen un peso de Terzaghi válido",
    "The set «{name}» has no mean plane: the quantity of its poles is 0":
        "La familia «{name}» no tiene plano medio: la cantidad de sus polos es 0",
    "There is nothing to import": "No hay nada que importar",
    # importing the properties of another project (spec 001, RF-38 to RF-41)
    "The project already has a property «{name}» with other data: replace it, or add this one with another name":
        "El proyecto ya tiene una propiedad «{name}» con otros datos: sustitúyela o añade esta con otro nombre",
    "The project has {count} properties called «{name}»: this one can only be added with another name":
        "El proyecto tiene {count} propiedades llamadas «{name}»: esta solo se puede añadir con otro nombre",
    "{path}: the property is chosen twice": "{path}: la propiedad está elegida dos veces",
    "«{name}» is replaced: {joints} use it and take its new values":
        "«{name}» se sustituye: la usan {joints}, que toman sus valores nuevos",
    "«{name}» is replaced: the support installed that uses it takes its new values":
        "«{name}» se sustituye: el sostenimiento instalado que la usa toma sus valores nuevos",
    "«{name}» comes without distributions: those of the property it replaces are lost":
        "«{name}» viene sin distribuciones: se pierden las de la propiedad que sustituye",
    "«{name}» gives the water by its elevation, in the coordinates of the project it comes from: check it against this "
    "section": "«{name}» da el agua por su cota, en las coordenadas del proyecto del que viene: compruébala con esta "
               "sección",
    "The table goes to Fisher: the distributions of dip and dip direction of the joints already there are kept, but "
    "stop acting": "La tabla pasa a Fisher: las distribuciones de buzamiento y dirección de las juntas que ya hay se guardan, "
              "pero dejan de actuar",
    "The table goes to Fisher: the dispersions of the joints already there start acting":
        "La tabla pasa a Fisher: las dispersiones de las juntas que ya hay empiezan a actuar",
    "With what is imported there would be {count} joints: at least three are needed":
        "Con lo importado quedarían {count} juntas: hacen falta al menos tres",
    "Line {line}: {reason}": "Línea {line}: {reason}",
    "Pole {line}: {reason}": "Polo {line}: {reason}",
    "the orientation is not a number": "la orientación no es un número",
    "the quantity is not a number of 0 or more": "la cantidad no es un número de 0 o más",
    "its traverse is not among those of the file": "su línea de muestreo no está entre las del fichero",
    "the rows of this kind of traverse are not imported": "las filas de este tipo de línea de muestreo no se importan",
    "the data format of its traverse is not known": "no se conoce el formato de datos de su línea de muestreo",
    "the orientation was out of its range and was normalised": "la orientación estaba fuera de rango y se ha normalizado",
    "the set is not a whole number from 1: the plane has no set":
        "la familia no es un número entero desde 1: el plano queda sin familia",
    "the set is not given by a name: the plane has no set": "la familia no viene por su nombre: el plano queda sin familia",
    "several sets have the name of its set: the plane has no set":
        "varias familias se llaman como la suya: el plano queda sin familia",
    "the weight of Terzaghi is not a number greater than 0: weighted, its set has no mean plane":
        "el peso de Terzaghi no es un número mayor que 0: ponderada, su familia no tiene plano medio",
    "code {code} of OGR-CoreBlock": "código {code} de OGR-CoreBlock",
    "Columns besides those of the orientation, the quantity, the traverse and the set":
        "Columnas además de las de la orientación, la cantidad, la línea de muestreo y la familia",
    "Filters": "Filtros",
    "Borehole surveys": "Levantamientos de sondeos",
    "Rows of oriented core": "Filas de testigo orientado",
    "Rows of curved boreholes": "Filas de sondeos curvos",
    "Rows of clinorule": "Filas de clinorregla",
    "Rows of traverses of a type that is not known": "Filas de líneas de muestreo de un tipo que no se conoce",
    "View states besides the first": "Estados de vista además del primero",
    "The windows of the sets": "Las ventanas de las familias",
    "Drawing tools": "Herramientas de dibujo",
    "Views": "Vistas",
    "The report": "El informe",
    "Pictures": "Imágenes",
    "Other files of the archive": "Otros ficheros del archivo comprimido",
    "The statistics of the sets: they are calculated here": "La estadística de las familias: se calcula aquí",
    "Traverses": "Líneas de muestreo",
    "Statistics of spacing": "Estadística de espaciado",
    "Statistics of persistence": "Estadística de persistencia",
    "Other data that are not known": "Otros datos que no se conocen",
    "Something else: {key}": "Otra cosa: {key}",
    # the API
    "There is no open project «{project_id}»": "No hay ningún proyecto abierto «{project_id}»",
    "The project has unsaved changes": "El proyecto tiene cambios sin guardar",
    "The project has never been saved: give a path": "El proyecto no se ha guardado nunca: indica una ruta",
    "There is nothing to undo": "No hay nada que deshacer",
    "There is nothing to redo": "No hay nada que rehacer",
    "There is no step {index} in the history": "No hay ningún paso {index} en el historial",
    "There is no operation «{name}»": "No hay ninguna operación «{name}»",
    "{operation} has no argument «{argument}»: it takes {arguments}":
        "{operation} no tiene el argumento «{argument}»: admite {arguments}",
    "{operation} needs the argument «{argument}»": "{operation} necesita el argumento «{argument}»",
    "{operation} failed unexpectedly ({kind}): {detail}": "{operation} falló de forma inesperada ({kind}): {detail}",
    "The file is not a spreadsheet that can be read ({detail})":
        "El fichero no es una hoja de cálculo que se pueda leer ({detail})",
    "The spreadsheet has no sheet «{name}»: it has {sheets}": "La hoja de cálculo no tiene la hoja «{name}»: tiene {sheets}",
    "There is no datum «{key}» in the project": "El proyecto no tiene el dato «{key}»",
    "Choose at least one datum that varies": "Elige al menos un dato que varíe",
    "The sheet has no row of keys: write it from a template of the program":
        "La hoja no tiene la fila de claves: escríbela a partir de una plantilla del programa",
    "The results in another sheet need a spreadsheet (.xlsx), not a CSV":
        "Los resultados en otra hoja necesitan una hoja de cálculo (.xlsx), no un CSV",
    "No errors found": "No se encontraron errores",
    "Errors found: {count}": "Errores encontrados: {count}",
    "{cell}: empty": "{cell}: vacía",
    "{cell}: not a number ({text})": "{cell}: no es un número ({text})",
    "{cell}: out of range: {reason}": "{cell}: fuera de rango: {reason}",
    "{cell}: the project has no datum «{key}»: the column is left out":
        "{cell}: el proyecto no tiene el dato «{key}»: la columna no se usa",
    "{cell}: {title}: the project does not use this datum ({reason}): the row is not computed; to use it, {action}":
        "{cell}: {title}: el proyecto no usa este dato ({reason}): la fila no se calcula; para usarlo, {action}",
    "{cell}: the project has no datum «{key}»: the row is not computed":
        "{cell}: el proyecto no tiene el dato «{key}»: la fila no se calcula",
    "{cell}: a column without a key: its values are not read": "{cell}: una columna sin clave: sus valores no se leen",
    "tick «Tunnel Length» in «Input Data»": "marca «Longitud del túnel» en «Datos de entrada»",
    "tick «Seismic Force» in «Input Data»": "marca «Fuerza sísmica» en «Datos de entrada»",
    "choose «Sliding direction» or «Trend and plunge» as the direction of «Seismic Force» in «Input Data»":
        "elige «Dirección de deslizamiento» o «Dirección e inmersión» como dirección de «Fuerza sísmica» en «Datos de "
        "entrada»",
    "choose «Trend and plunge» as the direction of «Seismic Force» in «Input Data»":
        "elige «Dirección e inmersión» como dirección de «Fuerza sísmica» en «Datos de entrada»",
    "choose «Local X, Y, Z» as the direction of «Seismic Force» in «Input Data»":
        "elige «X, Y, Z locales» como dirección de «Fuerza sísmica» en «Datos de entrada»",
    "choose «North, East, Down» as the direction of «Seismic Force» in «Input Data»":
        "elige «Norte, Este, Abajo» como dirección de «Fuerza sísmica» en «Datos de entrada»",
    "tick «Minimum Wedge Size» in «Input Data»": "marca «Tamaño mínimo de cuña» en «Datos de entrada»",
    "put the joint in the combination in use in «Input Data», or tick «All joint combinations»":
        "pon la junta en la terna en uso en «Datos de entrada», o marca «Todas las ternas de juntas»",
    "give the property to a joint of the combination in use in «Input Data»":
        "da la propiedad a una junta de la terna en uso en «Datos de entrada»",
    "give the property to a joint in «Input Data»": "da la propiedad a una junta en «Datos de entrada»",
    "choose «{type}» on the page «Water Pressure» of the property in «Input Data»":
        "elige «{type}» en la página «Presión de agua» de la propiedad en «Datos de entrada»",
    "give a property of the combination in use a water pressure by a water level or by a grid of heads, in «Input "
    "Data»":
        "da a una propiedad de la terna en uso una presión de agua por un nivel freático o por una malla de alturas, "
        "en «Datos de entrada»",
    "choose «Persistence» or «Trace Length» on the page «Joint Structure» of the property in «Input Data»":
        "elige «Persistencia» o «Longitud de traza» en la página «Estructura de la junta» de la propiedad en «Datos de "
        "entrada»",
    "tick «Use stresses in analysis» in «Field Stress»": "marca «Usar tensiones en el análisis» en «Tensiones in situ»",
    "choose «{type}» as the type of field stress in «Field Stress»":
        "elige «{type}» como tipo de campo en «Tensiones in situ»",
    "tick the limit in «Scale Wedges» («All Wedges»)": "marca el límite en «Escalar cuñas» («Todas las cuñas»)",
    "use the property in a bolt pattern or a spot bolt": "usa la propiedad en una malla de bulones o en un bulón suelto",
    "use the property in a shotcrete layer": "usa la propiedad en una capa de gunita",
    "tick «Apply a pressure on the ends» in «End Shotcrete and Pressure»":
        "marca «Aplicar una presión en los frentes» en «Gunita y presión de los frentes»",
    "Row {row}: empty, skipped": "Fila {row}: vacía, se salta",
    "Row {row}: no wedge: {reason}": "Fila {row}: ninguna cuña: {reason}",
    "No combination of joints forms a wedge": "Ninguna combinación de juntas forma cuña",
    "There is no project in the queue": "No hay ningún proyecto en la cola",
    "There is no job «{job_id}»": "No hay ningún trabajo «{job_id}»",
    "Give the project (project_id): {count} projects are open":
        "Indica el proyecto (project_id): hay {count} proyectos abiertos",
    "The pictures of the views are drawn by the window of OGR InfraBlock: open the program and call again":
        "Las imágenes de las vistas las dibuja la ventana de OGR InfraBlock: abre el programa y vuelve a llamar",
    "The view «{view}» cannot be shown now: {reason}": "La vista «{view}» no se puede mostrar ahora: {reason}",
    # spec 015, RF-24 (decision 44)
    "{path} is outside the working folder {workdir}: files are written only inside it":
        "{path} está fuera de la carpeta de trabajo {workdir}: los ficheros solo se escriben dentro de ella",
}
