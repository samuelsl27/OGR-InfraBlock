# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spanish of the section of the excavation (spec 002): steps of the history, menus, the view, the
drawing commands and their dialogs."""

ES: dict[str, str] = {
    # the steps of the history (api.ops.section.STEPS)
    "Add section": "Añadir sección",
    "Section template": "Plantilla de sección",
    "Delete section": "Borrar sección",
    "Add vertex": "Añadir vértice",
    "Move vertices": "Mover vértices",
    "Delete vertices": "Borrar vértices",
    "Simplify boundary": "Simplificar contorno",
    "Geometry cleanup": "Limpiar geometría",
    "Import DXF": "Importar DXF",
    # the view (RF-35)
    "Zoom All": "Encuadrar todo",
    "Frame the whole section in the view": "Encuadra toda la sección en la vista",
    "X: {x}   Y: {y} {unit}": "X: {x}   Y: {y} {unit}",
    # drawing (RF-3 to RF-5, RF-11)
    "Add Opening Section": "Añadir sección",
    "Draw the section with the mouse or by coordinates; it replaces the one there is":
        "Dibuja la sección con el ratón o por coordenadas; sustituye a la que haya",
    "Undo Vertex": "Deshacer vértice",
    "Take back the last vertex drawn": "Quita el último vértice dibujado",
    "Close Polygon": "Cerrar polígono",
    "Close the section or the truncation surface drawn and put it in the project":
        "Cierra la sección o la superficie de truncamiento dibujada y la pone en el proyecto",
    "Cancel Command": "Cancelar orden",
    "Stop the drawing command running": "Detiene la orden de dibujo en curso",
    "Enter a vertex": "Introduce un vértice",
    "undo": "deshacer",
    "close": "cerrar",
    "table": "tabla",
    "circle": "círculo",
    "arc": "arco",
    "cancel": "cancelar",
    "Only while drawing a section or a surface": "Solo mientras se dibuja una sección o una superficie",
    "Not at this step of the command": "No en este paso de la orden",
    "No drawing command is running": "No hay ninguna orden de dibujo en curso",
    "Start a drawing command to give it points": "Empieza una orden de dibujo para darle puntos",
    # the X,Y entry (decisions 30 and 31; Revision 01, R01-09): a space separates x and y as a comma does
    "Write a point as x, y or x y with a decimal point (1.5, 2.5 or 1.5 2.5), @dx, dy or @distance<angle.":
        "Escribe un punto como x, y o x y con punto decimal (1.5, 2.5 o 1.5 2.5), @dx, dy o @distancia<ángulo.",
    "Type a point and press Enter: x, y or x y with a decimal point, @dx, dy from the last point, or @distance<angle "
    "in degrees.":
        "Escribe un punto y pulsa Intro: x, y o x y con punto decimal, @dx, dy desde el último punto, o "
        "@distancia<ángulo en grados.",
    "The section was replaced: Ctrl+Z brings back the previous one":
        "Se ha sustituido la sección: Ctrl+Z recupera la anterior",
    # the table of coordinates (RF-6, RF-7)
    "Coordinate Table...": "Tabla de coordenadas...",
    "Type or paste the vertices in a table, or import them from a text file":
        "Teclea o pega los vértices en una tabla, o impórtalos de un fichero de texto",
    "Coordinate Table": "Tabla de coordenadas",
    "Insert Row": "Insertar fila",
    "Delete Rows": "Borrar filas",
    "Append Row": "Añadir fila",
    "Cut": "Cortar",
    "Copy": "Copiar",
    "Paste": "Pegar",
    "Import...": "Importar...",
    "Export...": "Exportar...",
    "Row {row}: write a number with a decimal point": "Fila {row}: escribe un número con punto decimal",
    "Import Coordinates": "Importar coordenadas",
    "Text files (*.txt *.csv *.dat);;All files (*)": "Ficheros de texto (*.txt *.csv *.dat);;Todos los ficheros (*)",
    "Export Coordinates": "Exportar coordenadas",
    "Comma-separated text (*.csv)": "Texto separado por comas (*.csv)",
    "Export DXF": "Exportar DXF",
    "DXF drawings (*.dxf)": "Dibujos DXF (*.dxf)",
    # circles (RF-8)
    "Circle...": "Círculo...",
    "Make the section a circle, by its centre and a point or its radius":
        "Hace de la sección un círculo, por su centro y un punto o por su radio",
    "Circle": "Círculo",
    "Centre and a point on the circle": "Centro y un punto del círculo",
    "Centre and radius": "Centro y radio",
    "Definition": "Definición",
    "Radius": "Radio",
    "Number of segments": "Número de segmentos",
    "Approximate segment length": "Longitud aproximada de segmento",
    "Enter the centre of the circle": "Introduce el centro del círculo",
    "Enter a point on the circle": "Introduce un punto del círculo",
    # arcs (RF-9)
    "Arc...": "Arco...",
    "Draw an arc from the last vertex": "Dibuja un arco desde el último vértice",
    "Arc": "Arco",
    "Three points": "Tres puntos",
    "Centre and angle": "Centro y ángulo",
    "End and radius": "Final y radio",
    "Angle (anticlockwise)": "Ángulo (antihorario)",
    "Radius (negative: clockwise)": "Radio (negativo: horario)",
    "The radius cannot be 0": "El radio no puede ser 0",
    "The angle cannot be 0": "El ángulo no puede ser 0",
    "Enter a point the arc goes through": "Introduce un punto por el que pasa el arco",
    "Enter the end of the arc": "Introduce el final del arco",
    "Enter the centre of the arc": "Introduce el centro del arco",
    # templates and deleting (RF-15, RF-31)
    "Section Template...": "Plantilla de sección...",
    "A circular, horseshoe or D-shaped section with its dimensions; it replaces the one there is":
        "Una sección circular, en herradura o en baúl con sus dimensiones; sustituye a la que haya",
    "Delete Opening Section": "Borrar sección",
    "Delete the section (Undo brings it back)": "Borra la sección (Deshacer la recupera)",
    "The section was deleted: Ctrl+Z brings it back": "Se ha borrado la sección: Ctrl+Z la recupera",
    "Section Template": "Plantilla de sección",
    "Circular": "Circular",
    "Horseshoe": "Herradura",
    "D-shaped": "Baúl",
    "Template": "Plantilla",
    "Centre X": "Centro X",
    "Centre Y": "Centro Y",
    "Depth of the floor below the centre": "Profundidad de la solera bajo el centro",
    "Width": "Anchura",
    "Height of the walls": "Altura de los hastiales",
    "Segments of a full circle": "Segmentos de la circunferencia completa",
    "The floor must be below the centre and above the bottom of the circle (0 < h < R)":
        "La solera debe quedar por debajo del centro y por encima del fondo del círculo (0 < h < R)",
    # adding vertices (RF-12)
    "Add Vertices": "Añadir vértices",
    "Add vertices on the segments of the section": "Añade vértices en los tramos de la sección",
    "Enter a point near the section to add a vertex there": "Introduce un punto cerca de la sección para añadir allí un vértice",
    "Finish Command": "Terminar orden",
    "End the command running, as Enter does": "Termina la orden en curso, como Intro",
    "Enter": "Intro",
    "done": "terminar",
    # choosing, moving and deleting vertices (RF-13, RF-14)
    "Move Vertices": "Mover vértices",
    "Move the vertices chosen by two points, a displacement, a distance and angle, or to a point":
        "Mueve los vértices elegidos por dos puntos, un desplazamiento, una distancia y un ángulo, o a un punto",
    "Delete Vertices": "Borrar vértices",
    "Delete the vertices chosen": "Borra los vértices elegidos",
    "Choose vertices with a click or a window": "Elige vértices con un clic o una ventana",
    "Choose at least one vertex": "Elige al menos un vértice",
    "Enter the base point": "Introduce el punto base",
    "Enter the second point": "Introduce el segundo punto",
    "the vertex": "el vértice",
    # simplify and clean up (RF-16, RF-17)
    "Simplify Boundary...": "Simplificar contorno...",
    "Remove the vertices nearly in line with their neighbours": "Quita los vértices casi alineados con sus vecinos",
    "Geometry Cleanup...": "Limpiar geometría...",
    "Join vertices that nearly repeat and remove the collinear ones":
        "Une los vértices casi repetidos y quita los colineales",
    "Simplify Boundary": "Simplificar contorno",
    "Geometry Cleanup": "Limpiar geometría",
    "Removes the vertices nearer the line of their two neighbours than the tolerance.":
        "Quita los vértices más cerca que la tolerancia de la recta de sus dos vecinos.",
    "Joins the consecutive vertices nearer than the tolerance and removes the collinear ones.":
        "Une los vértices consecutivos más cercanos que la tolerancia y quita los colineales.",
    "Tolerance": "Tolerancia",
    # DXF (RF-26 to RF-30)
    "Import DXF...": "Importar DXF...",
    "Take the section from a closed contour of a 2D DXF": "Toma la sección de un contorno cerrado de un DXF 2D",
    "Export DXF...": "Exportar DXF...",
    "Write the section to a 2D DXF": "Escribe la sección en un DXF 2D",
    "Drawing": "Dibujo",
    "Unit of the drawing": "Unidad del dibujo",
    "Tolerance to join ends": "Tolerancia para unir extremos",
    "Closed contours": "Contornos cerrados",
    "Contour {number}: {count} vertices": "Contorno {number}: {count} vértices",
    "The longest chain has a gap of {gap} between ({ax}, {ay}) and ({bx}, {by})":
        "La cadena más larga tiene un hueco de {gap} entre ({ax}, {ay}) y ({bx}, {by})",
    "{count} entities were not read: {kinds}": "No se han leído {count} entidades: {kinds}",
    "There is no closed contour to import": "No hay ningún contorno cerrado que importar",
    "Choose the contour that is the section": "Elige el contorno que es la sección",
    "The section was exported to {name}": "Se ha exportado la sección a {name}",
    # view limits (RF-25)
    "View Limits...": "Límites de vista...",
    "Frame a rectangle given by its corners": "Encuadra un rectángulo dado por sus esquinas",
    "View Limits": "Límites de vista",
    "X min": "X mín.",
    "Y min": "Y mín.",
    "X max": "X máx.",
    "Y max": "Y máx.",
    "X min must be less than X max": "X mín. debe ser menor que X máx.",
    "Y min must be less than Y max": "Y mín. debe ser menor que Y máx.",
    # the grid (RF-23)
    "Grid": "Rejilla",
    "Show or hide the grid of the view": "Muestra u oculta la rejilla de la vista",
    "Grid Options...": "Opciones de rejilla...",
    "Style, spacing and colour of the grid": "Estilo, separación y color de la rejilla",
    "Grid Options": "Opciones de rejilla",
    "Show grid": "Mostrar la rejilla",
    "Lines": "Líneas",
    "Dots": "Puntos",
    "Automatic spacing": "Separación automática",
    "Style": "Estilo",
    "Spacing": "Separación",
    "Colour of the theme": "Color del tema",
    "Colour": "Color",
    # the snaps (RF-24)
    # «Snap» is OGR-GUI's (its Spanish keeps «Snap», as the indicator of its status bar)
    "Snap to vertices, segments, the grid and extension lines":
        "Engancha a vértices, tramos, la rejilla y las líneas de extensión",
    "Ortho": "Ortogonal",
    "Draw only horizontal and vertical segments": "Dibuja solo tramos horizontales y verticales",
    "Object Snap": "Referencia a objetos",
    "Extension lines from the vertices near the cursor": "Líneas de extensión desde los vértices cercanos al cursor",
}
