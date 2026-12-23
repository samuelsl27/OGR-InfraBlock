# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The Spanish of the support (spec 009)."""

from __future__ import annotations

ES: dict[str, str] = {
    # the data of the model (RF-31, RF-32)
    "{path}: a point is two finite numbers, x and y": "{path}: un punto son dos números finitos, x e y",
    "{path}: a bolt type has six parameters": "{path}: un tipo de bulón tiene seis parámetros",
    "{path}: at least one bolt property is needed": "{path}: hace falta al menos una propiedad de bulón",
    "{path}: at least one shotcrete property is needed": "{path}: hace falta al menos una propiedad de gunita",
    "{path}: each property needs a key of its own": "{path}: cada propiedad necesita una clave propia",
    "{path}: there is no property «{key}»": "{path}: no hay ninguna propiedad «{key}»",
    "The property «{name}» is used by the support installed: it cannot be deleted":
        "La propiedad «{name}» la usa el sostenimiento puesto: no se puede borrar",
    "The pressure overlaps pressure {number} from ({x0}, {y0}) to ({x1}, {y1}): pressures cannot overlap":
        "La presión se solapa con la presión {number} de ({x0}, {y0}) a ({x1}, {y1}): las presiones no pueden "
        "solaparse",
    "There is no section: the support is installed on its perimeter":
        "No hay sección: el sostenimiento se pone en su contorno",
    "{path}: there is no {kind} {number}": "{path}: no hay {kind} {number}",
    "The end wedges are not computed: tick «Compute end wedges» in «Project Settings»":
        "Las cuñas de frente no se calculan: marque «Calcular cuñas de frente» en «Ajustes del proyecto»",
    # the steps of the history (RF-28, RF-31) and the names of the items in the messages
    "Support properties": "Propiedades del sostenimiento",
    "Add bolt pattern": "Añadir malla de bulones",
    "Add spot bolt": "Añadir bulón suelto",
    "Add shotcrete layer": "Añadir capa de gunita",
    "Add pressure": "Añadir presión",
    "Add end bolt pattern": "Añadir malla de bulones de frente",
    "Add end spot bolt": "Añadir bulón suelto de frente",
    "Edit bolt pattern": "Editar malla de bulones",
    "Edit spot bolt": "Editar bulón suelto",
    "Edit shotcrete layer": "Editar capa de gunita",
    "Edit pressure": "Editar presión",
    "Edit end bolt pattern": "Editar malla de bulones de frente",
    "Edit end spot bolt": "Editar bulón suelto de frente",
    "End support": "Sostenimiento de los frentes",
    "Delete support": "Borrar sostenimiento",
    "bolt pattern": "malla de bulones",
    "spot bolt": "bulón suelto",
    "shotcrete layer": "capa de gunita",
    "pressure": "presión",
    "end bolt pattern": "malla de bulones de frente",
    "end spot bolt": "bulón suelto de frente",
    # the window: the designers, the dialogs, the commands and «Bolt Information» (RF-1 to RF-31)
    "A grid of bolts on one or both faces of the tunnel":
        "Una retícula de bulones en uno o en los dos frentes del túnel",
    "A layer of shotcrete between two points of the boundary, anticlockwise":
        "Una capa de gunita entre dos puntos del contorno, en sentido antihorario",
    "A pattern of bolts between two points of the boundary, anticlockwise":
        "Una malla de bulones entre dos puntos del contorno, en sentido antihorario",
    "A support pressure, active or passive, between two points of the boundary or on all of it":
        "Una presión de sostenimiento, activa o pasiva, entre dos puntos del contorno o en todo él",
    "Active": "Activa",
    "Active (else passive)": "Activa (si no, pasiva)",
    "Add": "Añadir",
    "Add Bolt Pattern": "Añadir malla de bulones",
    "Add Bolt Pattern...": "Añadir malla de bulones...",
    "Add End Bolt Pattern": "Añadir malla de bulones de frente",
    "Add End Bolt Pattern...": "Añadir malla de bulones de frente...",
    "Add End Spot Bolt": "Añadir bulón suelto de frente",
    "Add End Spot Bolt...": "Añadir bulón suelto de frente...",
    "Add Pressure": "Añadir presión",
    "Add Pressure...": "Añadir presión...",
    "Add Shotcrete Layer": "Añadir capa de gunita",
    "Add Shotcrete Layer...": "Añadir capa de gunita...",
    "Add Spot Bolt": "Añadir bulón suelto",
    "Add Spot Bolt...": "Añadir bulón suelto...",
    "All Bolts": "Todos los bulones",
    "Anchorage Length": "Longitud de anclaje",
    "Anchorage Length (%)": "Longitud de anclaje (%)",
    "Angle with X": "Ángulo con X",
    "Angle with the local X axis": "Ángulo con el eje X local",
    "Apply a pressure on the ends": "Aplicar una presión en los frentes",
    "Apply pressures as boundary conditions": "Aplicar las presiones como condición de contorno",
    "Apply to": "Aplicar a",
    "Bolt Information": "Información de bulones",
    "Bolt Information...": "Información de bulones...",
    "Bolt Properties...": "Propiedades de bulón...",
    "Bolt Property": "Propiedad de bulón",
    "Bolt length": "Longitud del bulón",
    "Bolt property": "Propiedad de bulón",
    "Bolts Crossing Wedges": "Bulones que cortan cuñas",
    "Both End Wedges": "Las dos cuñas de frente",
    "Both ends": "Los dos frentes",
    "Choose the columns of «Bolt Information»": "Elegir las columnas de «Información de bulones»",
    "Click a bolt, a layer or a pressure in a designer to change it":
        "Pulse un bulón, una capa o una presión en un diseñador para cambiarlo",
    "Click the support to delete ({count} chosen)": "Pulse el sostenimiento que borrar ({count} elegidos)",
    "Click the support to delete in a designer and press Enter (Undo brings it back)":
        "Pulse en un diseñador el sostenimiento que borrar y pulse Intro (Deshacer lo recupera)",
    "Click the support to edit": "Pulse el sostenimiento que editar",
    "Compression": "Compresión",
    "Delete": "Borrar",
    "Delete Support": "Borrar sostenimiento",
    "Draw every bolt of the patterns": "Dibujar todos los bulones de las mallas",
    "Draw no bolt": "No dibujar ningún bulón",
    "Draw only the bolts that cross a wedge: those that act":
        "Dibujar solo los bulones que cortan una cuña: los que actúan",
    "Drilling point": "Punto de perforación",
    "Edit Bolt Pattern": "Editar malla de bulones",
    "Edit End Bolt Pattern": "Editar malla de bulones de frente",
    "Edit End Spot Bolt": "Editar bulón suelto de frente",
    "Edit Pressure": "Editar presión",
    "Edit Shotcrete Layer": "Editar capa de gunita",
    "Edit Spot Bolt": "Editar bulón suelto",
    "Edit Support": "Editar sostenimiento",
    "Efficiency": "Eficiencia",
    "End": "Frente",
    "End Shotcrete and Pressure": "Gunita y presión de los frentes",
    "End Shotcrete and Pressure...": "Gunita y presión de los frentes...",
    "End Support Designer": "Diseñador de sostenimiento de frentes",
    "End pattern {number}": "Malla de frente {number}",
    "End point": "Punto final",
    "End spot bolt {number}": "Bulón suelto de frente {number}",
    "Enter a point of the grid inside the section": "Indique un punto de la retícula dentro de la sección",
    "Enter the drilling point": "Indique el punto de perforación",
    "Enter the end point on the boundary (anticlockwise)":
        "Indique el punto final en el contorno (sentido antihorario)",
    "Enter the point of the bolt inside the section": "Indique el punto del bulón dentro de la sección",
    "Enter the point of the bolt on the boundary": "Indique el punto del bulón en el contorno",
    "Enter the start point on the boundary": "Indique el punto inicial en el contorno",
    "Every bolt that crosses a wedge with its lengths, failure mode, efficiency and force":
        "Cada bulón que corta una cuña con sus longitudes, modo de rotura, eficiencia y fuerza",
    "FS {with_support} with it, {without} without it": "FS {with_support} con él, {without} sin él",
    "Far End Wedge": "Cuña del frente lejano",
    "Far end": "Frente lejano",
    "Far end only": "Solo el frente lejano",
    "Filter Bolt Info": "Filtrar información de bulones",
    "Filter Bolt Info...": "Filtrar información de bulones...",
    "Floor only": "Solo la solera",
    "Force application": "Aplicación de la fuerza",
    "From a drilling point": "Desde un punto de perforación",
    "Hide other patterns": "Ocultar las otras mallas",
    "Horizontal spacing": "Separación horizontal",
    "In-plane spacing": "Separación en el plano",
    "Largest apex height of the end wedges: {height}": "Mayor altura de vértice de las cuñas de frente: {height}",
    "Largest apex height of the perimeter wedges: {height}":
        "Mayor altura de vértice de las cuñas de perímetro: {height}",
    "Layers on the ends": "Capas en los frentes",
    "Local plunge": "Plunge local",
    "Local trend": "Trend local",
    "Local trend and plunge": "Trend y plunge locales",
    "Name": "Nombre",
    "Near End Wedge": "Cuña del frente cercano",
    "Near end": "Frente cercano",
    "Near end only": "Solo el frente cercano",
    "No Bolts": "Ningún bulón",
    "No bolt crosses a wedge": "Ningún bulón corta una cuña",
    "Normal to the boundary": "Normal al contorno",
    "Normal to the face": "Normal al frente",
    "One bolt at a point of a face": "Un bulón en un punto de un frente",
    "One bolt at a point of the boundary": "Un bulón en un punto del contorno",
    "Only in the end support designer": "Solo en el diseñador de sostenimiento de frentes",
    "Only while picking the end of a pattern, layer or pressure":
        "Solo mientras se pica el final de una malla, una capa o una presión",
    "Opening Section": "Sección",
    "Orientation": "Orientación",
    "Out-of-plane angle": "Ángulo fuera del plano",
    "Out-of-plane offset": "Desfase fuera del plano",
    "Out-of-plane spacing": "Separación fuera del plano",
    "Passive": "Pasiva",
    "Pattern {number}": "Malla {number}",
    "Perimeter Support Designer": "Diseñador de sostenimiento de perímetro",
    "Pick points again": "Volver a picar los puntos",
    "Pick the point again": "Volver a picar el punto",
    "Point": "Punto",
    "Point of the grid": "Punto de la retícula",
    "Pressure: {value}": "Presión: {value}",
    "Pullout": "Arrancamiento",
    "Remove": "Quitar",
    "Reverse Direction": "Invertir el sentido",
    "Roof only": "Solo el techo",
    "Shear": "Corte",
    "Shotcrete Properties": "Propiedades de gunita",
    "Shotcrete Properties...": "Propiedades de gunita...",
    "Shotcrete Property {number}": "Propiedad de gunita {number}",
    "Shotcrete properties": "Propiedades de gunita",
    "Shotcrete property": "Propiedad de gunita",
    "Shotcrete: {name}": "Gunita: {name}",
    "Show the section, to draw and edit it": "Mostrar la sección, para dibujarla y editarla",
    "Show the wedge of the far end (the floor in a shaft) in the end support designer":
        "Mostrar la cuña del frente lejano (la solera en un pozo) en el diseñador de sostenimiento de frentes",
    "Show the wedge of the near end (the roof in a shaft) in the end support designer":
        "Mostrar la cuña del frente cercano (el techo en un pozo) en el diseñador de sostenimiento de frentes",
    "Show the wedges of both ends in the end support designer":
        "Mostrar las cuñas de los dos frentes en el diseñador de sostenimiento de frentes",
    "Simple force": "Fuerza simple",
    "Spot bolt {number}": "Bulón suelto {number}",
    "Start point": "Punto inicial",
    "Stripping": "Desgarro",
    "Support Force": "Fuerza de sostenimiento",
    "Support: FS {with_support} with it, {without} without it":
        "Sostenimiento: FS {with_support} con él, {without} sin él",
    "Switch to a support designer with support in it": "Pase a un diseñador de sostenimiento que tenga sostenimiento",
    "Tensile": "Tracción",
    "The face of the end wedges, to put their support":
        "La cara de las cuñas de frente, para ponerles el sostenimiento",
    "The point must be inside the section": "El punto tiene que estar dentro de la sección",
    "The section with the perimeter wedges, to put their support":
        "La sección con las cuñas de perímetro, para ponerles el sostenimiento",
    "The shotcrete layers and the pressure on the faces of the tunnel":
        "Las capas de gunita y la presión en los frentes del túnel",
    "The support pressures on the perimeter push the boundary of the stress analysis instead of leaving it free":
        "Las presiones de sostenimiento del perímetro empujan el contorno del cálculo de tensiones en lugar de "
        "dejarlo libre",
    "The support was deleted: Ctrl+Z brings it back": "Se borró el sostenimiento: Ctrl+Z lo recupera",
    "There is no support there": "Ahí no hay sostenimiento",
    "Thickness, shear strength and unit weight of each shotcrete property":
        "Espesor, resistencia al corte y peso específico de cada propiedad de gunita",
    "Turn round the stretch being picked, without starting again":
        "Invertir el tramo que se está picando, sin empezar de nuevo",
    "Type, capacities, orientation efficiency and shear of each bolt property":
        "Tipo, capacidades, eficiencia por orientación y corte de cada propiedad de bulón",
    "Used by the support installed: it cannot be deleted": "La usa el sostenimiento puesto: no se puede borrar",
    "User-defined": "Definido por el usuario",
    "Vertical spacing": "Separación vertical",
    "Wedge Length": "Longitud en la cuña",
    "Wedge Length (%)": "Longitud en la cuña (%)",
    "Whole perimeter": "Todo el perímetro",
    "active": "activa",
    "delete": "borrar",
    "passive": "pasiva",
    "reverse": "invertir",
    "{count} bolts": "{count} bulones",
    # R01-08 of the Revision 01 (decisions 34 to 39): the menus of the support, «Apply», what a bolt put in does
    "Edit Bolt Pattern {number}...": "Editar la malla de bulones {number}...",
    "Delete Bolt Pattern {number}": "Borrar la malla de bulones {number}",
    "Edit Shotcrete Layer {number}...": "Editar la capa de gunita {number}...",
    "Delete Shotcrete Layer {number}": "Borrar la capa de gunita {number}",
    "Edit Pressure {number}...": "Editar la presión {number}...",
    "Delete Pressure {number}": "Borrar la presión {number}",
    "Edit End Bolt Pattern {number}...": "Editar la malla de bulones de frente {number}...",
    "Delete End Bolt Pattern {number}": "Borrar la malla de bulones de frente {number}",
    "Only in a 3D view or a support designer": "Solo en una vista 3D o en un diseñador de sostenimiento",
    "{item} does not act: it crosses {wedges} in the section, not in 3D (the wedge does not reach it)":
        "{item} no actúa: corta {wedges} en la sección, no en 3D (la cuña no llega a él)",
    "{item} does not act: it ends inside {wedges}, without anchorage":
        "{item} no actúa: acaba dentro de {wedges}, sin anclaje",
    "{item} does not act: it does not leave the face of {wedges} (too short, or pointing out)":
        "{item} no actúa: no sale de la cara de {wedges} (corto, o apunta hacia fuera)",
    "{item} does not act: it crosses no wedge": "{item} no actúa: no corta ninguna cuña",
    # change (3) of 2026-12-21 (R01-19): the drawing of a dialog of a bolt (RF-34) and the sense of its angles (RF-35)
    "In the section": "En la sección",
    "In the plane of the bolt and the axis": "En el plano del bulón y del eje",
    "Side view": "De lado",
    "Axis": "Eje",
    "The points are picked after OK: the pattern is drawn here around the whole boundary from its top.":
        "Los puntos se pican después de pulsar OK: aquí la malla se dibuja en todo el contorno desde su punto más "
        "alto.",
    "The point is picked after OK: the bolt is drawn here at the top of the boundary.":
        "El punto se pica después de pulsar OK: aquí el bulón se dibuja en el punto más alto del contorno.",
    "The drilling point is picked after OK: drawn here at the centre of the section.":
        "El punto de perforación se pica después de pulsar OK: aquí se dibuja en el centro de la sección.",
    "The point is picked after OK: drawn here at the centre of the section.":
        "El punto se pica después de pulsar OK: aquí se dibuja en el centro de la sección.",
    "Local trend of the bolt, from its head on the face into the rock: clockwise seen from +Y (from above in a "
    "tunnel), from the direction of the axis (0°, towards the far end, the floor in a shaft) to +X (90°). At "
    "the near end, 180° with plunge 0° is normal to the face; the far end takes the mirror image across the "
    "section, so the same values tilt its bolts the same way sideways and up or down, into its own rock.":
        "Trend local del bulón, de su boca en la cara hacia la roca: en sentido horario visto desde +Y (desde "
        "arriba en un túnel), desde el sentido del eje (0°, hacia el frente lejano, la solera en un pozo) hacia "
        "+X (90°). En el frente cercano, 180° con plunge 0° es normal a la cara; el lejano toma la imagen "
        "reflejada a través de la sección: los mismos valores inclinan sus bulones igual hacia los lados y "
        "hacia arriba o abajo, dentro de su roca.",
    "Local trend of the bolt, from its head on the boundary into the rock: clockwise seen from +Y (from above "
    "in a tunnel), from the direction of the axis (0°, towards the far end, the floor in a shaft) to +X (90°, "
    "to the right of the section). In a horizontal tunnel, the trend of the axis plus this one is the trend of "
    "the bolt.\nA datum given from the rock towards the excavation: add 180° to its trend and change the sign "
    "of its plunge.":
        "Trend local del bulón, de su boca en el contorno hacia la roca: en sentido horario visto desde +Y "
        "(desde arriba en un túnel), desde el sentido del eje (0°, hacia el frente lejano, la solera en un pozo)"
        " hacia +X (90°, a la derecha de la sección). En un túnel horizontal, el trend del eje más este es el "
        "trend del bulón.\nUn dato dado de la roca hacia la excavación: súmele 180° al trend y cambie el signo "
        "del plunge.",
    "Local plunge of the bolt, from its head into the rock: positive towards −Y (downwards in a tunnel), "
    "negative towards +Y; −90° points straight along +Y (up into the roof of a tunnel).":
        "Plunge local del bulón, de su boca hacia la roca: positivo hacia −Y (hacia abajo en un túnel), "
        "negativo hacia +Y; −90° apunta derecho hacia +Y (arriba, a la clave de un túnel).",
    "Angle of the bolt in the section, anticlockwise from +X: 0° to the right, 90° up (+Y), 180° to the left. "
    "The bolt leaves its head on the boundary that way; it enters the rock if the angle points to it.":
        "Ángulo del bulón en la sección, en sentido antihorario desde +X: 0° a la derecha, 90° arriba (+Y), "
        "180° a la izquierda. El bulón sale de su boca en el contorno hacia ahí; entra en la roca si el ángulo "
        "apunta a ella.",
    "Tilts the bolt out of the section, in the plane of the bolt and the axis: positive towards +Z, towards "
    "whoever looks at the section and the near end (the roof in a shaft); negative towards the far end.\nA "
    "datum with the opposite sign convention: change its sign.":
        "Inclina el bulón fuera de la sección, en el plano del bulón y del eje: positivo hacia +Z, hacia quien "
        "mira la sección y el frente cercano (el techo en un pozo); negativo hacia el frente lejano.\nUn dato "
        "con el convenio de signo contrario: cámbiele el signo.",
    # spec 009, decision 44 (R01-11, RF-6): the bars of the designers
    "Perimeter Support": "Sostenimiento del perímetro",
    # decision 45 (R01-24): the force of a bolt with a design standard
    "Design standard: the support force of each bolt is a design value, from its capacities divided by the anchorage "
    "factors": "Norma de diseño: la fuerza de cada bulón es un valor de cálculo, con sus capacidades divididas por los "
               "coeficientes de anclaje",
}
