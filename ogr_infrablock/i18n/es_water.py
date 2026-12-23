# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The Spanish of the water in the joints and of the grid of water pressures (spec 007)."""

from __future__ import annotations

ES: dict[str, str] = {
    # the grid of the model (RF-10, RF-21)
    "{path}: the points of the grid are a list of rows x, y, value":
        "{path}: los puntos de la malla son una lista de filas x, y, valor",
    "{path}: a point of the grid is three finite numbers: x, y and its value":
        "{path}: un punto de la malla son tres números finitos: x, y y su valor",
    "{path}: the grid has {count} points: at most {limit} are allowed":
        "{path}: la malla tiene {count} puntos: se admiten como mucho {limit}",
    "{path}: rows {first} and {second} of the grid are at the same place with different values":
        "{path}: las filas {first} y {second} de la malla están en el mismo sitio con valores distintos",
    "Line {line}: write {count} numbers separated by a comma, a semicolon, a tab or spaces":
        "Línea {line}: escribe {count} números separados por una coma, un punto y coma, un tabulador o espacios",
    # the step of the history (RF-20)
    "Water pressure grid": "Malla de presiones de agua",
    # the types of water pressure (RF-1) and the words of the messages
    "No Water": "Sin agua",
    "Constant": "Constante",
    "Elevation": "Por cota",
    "Ground/Truncation Surface": "Por superficie del terreno o de truncamiento",
    "Pressure Grid": "Por malla de presiones",
    "Distance Above Roof End": "Distancia sobre el frente de techo",
    "Ground/Truncation Plane": "Por plano del terreno o de truncamiento",
    "a tunnel": "un túnel",
    "a vertical shaft": "un pozo vertical",
    # the water of the wedges (RF-7, RF-13, RF-17)
    "The water pressure «{type}» of the joint property «{name}» is for {mode}: its joints have no water":
        "La presión de agua «{type}» de la propiedad de junta «{name}» es para {mode}: sus juntas no llevan agua",
    "The joint property «{name}» takes the ground or the truncation surface as its piezometric line, and there is "
    "none: its joints have no water":
        "La propiedad de junta «{name}» toma la superficie del terreno o la de truncamiento como línea piezométrica, "
        "y no hay ninguna: sus juntas no llevan agua",
    "The joint property «{name}» takes the {surface} as its piezometric line, and it does not fit the section: its "
    "joints have no water":
        "La propiedad de junta «{name}» toma la {surface} como línea piezométrica, y no encaja en la sección: sus "
        "juntas no llevan agua",
    "The joint property «{name}» takes the ground plane or the truncation plane at the roof end as its phreatic "
    "surface, and neither is on: its joints have no water":
        "La propiedad de junta «{name}» toma el plano del terreno o el de truncamiento del frente de techo como "
        "superficie freática, y ninguno está activo: sus juntas no llevan agua",
    "The joint property «{name}» measures the depth from the roof end, and the shaft has no length: tick Tunnel "
    "Length in Input Data; its joints have no water":
        "La propiedad de junta «{name}» mide la profundidad desde el frente de techo, y el pozo no tiene longitud: "
        "marca «Longitud del túnel» en «Datos de entrada»; sus juntas no llevan agua",
    "The joint property «{name}» takes the water pressure grid, which has no points: its joints have no water":
        "La propiedad de junta «{name}» toma la malla de presiones de agua, que no tiene puntos: sus juntas no "
        "llevan agua",
    "The axis plunges {plunge}°: the water pressure is taken in the section as in a horizontal tunnel, with the Y "
    "of the section as the elevation":
        "El eje tiene {plunge}° de inclinación: la presión de agua se toma en la sección como en un túnel "
        "horizontal, con la Y de la sección como cota",
    "The interpolation method gave no value at {count} of {total} points of the joints: the secondary methods were "
    "used there":
        "El método de interpolación no dio valor en {count} de {total} puntos de las juntas: allí se usaron los "
        "métodos secundarios",
    # the page «Water Pressure» of the joint properties (RF-1, RF-5)
    "Water Pressure": "Presión de agua",
    "Water pressure": "Presión de agua",
    "Zero pressure on the boundary": "Presión nula en el contorno",
    "The excavation drains: no pressure on its boundary, growing with the distance from it up to the hydrostatic "
    "one at the farthest point of each joint. It is an assumption, usually conservative: it gives more water than the "
    "seepage towards the excavation. In a wedge that goes into the rock deeper than the excavation is wide it can "
    "give less":
        "La excavación drena: presión nula en su contorno, que crece con la distancia a él hasta la hidrostática en "
        "el punto más alejado de cada junta. Es una hipótesis, prudente por lo general: da más agua que la "
        "filtración hacia la excavación. En una cuña que entra en la roca más que el ancho de la excavación puede "
        "dar menos",
    "Pressure": "Presión",
    "Elevation of the water table (Y)": "Cota del nivel freático (Y)",
    "Phreatic surface above the roof end": "Freático sobre el frente de techo",
    "Only in a tunnel: in a vertical shaft the section is horizontal":
        "Solo en túnel: en un pozo vertical la sección es horizontal",
    "This type is for a tunnel: in a vertical shaft its joints have no water":
        "Este tipo es para túnel: en un pozo vertical sus juntas no llevan agua",
    "This type is for a vertical shaft: in a tunnel its joints have no water":
        "Este tipo es para pozo vertical: en un túnel sus juntas no llevan agua",
    "The ground surface is the piezometric line": "La superficie del terreno es la línea piezométrica",
    "There is no ground surface: the truncation surface is the piezometric line":
        "No hay superficie del terreno: la de truncamiento es la línea piezométrica",
    "There is no ground or truncation surface that fits the section: its joints have no water":
        "No hay superficie del terreno ni de truncamiento que encaje en la sección: sus juntas no llevan agua",
    "The water pressure grid has no points: give them in Analysis → Water Pressure Grid...":
        "La malla de presiones de agua no tiene puntos: dalos en «Análisis → Malla de presiones de agua...»",
    "The water pressure grid has {count} points (Analysis → Water Pressure Grid...)":
        "La malla de presiones de agua tiene {count} puntos («Análisis → Malla de presiones de agua...»)",
    "The depth is measured from the roof end: tick Tunnel Length in the General tab":
        "La profundidad se mide desde el frente de techo: marca «Longitud del túnel» en la pestaña «General»",
    "The ground plane at the roof end is the phreatic surface":
        "El plano del terreno del frente de techo es la superficie freática",
    "The truncation plane of the roof end is the phreatic surface":
        "El plano de truncamiento del frente de techo es la superficie freática",
    "Neither the ground plane nor the truncation plane at the roof end is on: its joints have no water":
        "No está activo ni el plano del terreno ni el de truncamiento del frente de techo: sus juntas no llevan agua",
    "The perimeter wedges are taken at half the length of the shaft below its roof end":
        "Las cuñas de perímetro se toman a media longitud del pozo bajo su frente de techo",
    "A Y of the section: the pressure grows with the depth below it":
        "Una Y de la sección: la presión crece con la profundidad bajo ella",
    # the grid: its action, its dialog and the view (RF-10, RF-11, RF-15, RF-21)
    "Water Pressure Grid...": "Malla de presiones de agua...",
    "Points of measured or computed water pressures and how they are interpolated":
        "Puntos de presiones de agua medidas o calculadas y cómo se interpolan",
    "Water Grid Values": "Valores de la malla de agua",
    "Write the value of each point of the water pressure grid in the view":
        "Escribir en la vista el valor de cada punto de la malla de presiones de agua",
    "In a vertical shaft the section is horizontal: the water is given by depth (Joint Properties)":
        "En un pozo vertical la sección es horizontal: el agua se da por profundidad (Propiedades de junta)",
    "Water Pressure Grid": "Malla de presiones de agua",
    "Pore pressure": "Presión de poro",
    "Total head": "Altura piezométrica total",
    "Pressure head": "Altura de presión",
    "Thin plate spline": "Placa delgada",
    "Local thin plate spline": "Placa delgada local",
    "Chugh": "Chugh",
    "Modified Chugh": "Chugh modificado",
    "Delaunay triangulation (linear)": "Triangulación de Delaunay (lineal)",
    "Inverse distance": "Inverso de la distancia",
    "Linear by elevation": "Lineal por cota",
    "Where the method gives no value, the local thin plate spline, and then the inverse distance, give it":
        "Donde el método no da valor, lo dan la placa delgada local y, después, el inverso de la distancia",
    "Value of the points": "Valor de los puntos",
    "Interpolation": "Interpolación",
    "Rows {first} and {second} are at the same place with different values":
        "Las filas {first} y {second} están en el mismo sitio con valores distintos",
    # the panel and «Wedge Information» (RF-18)
    "The water raises its factor of safety": "El agua sube su factor de seguridad",
    "Water and FS": "Agua y FS",
    # the excavation that drains, what is interpolated and the pressure in the view (RF-23 to RF-27; R01-20)
    "The excavation drains": "La excavación drena",
    "Its boundary goes into the grid with zero pressure, a point every metre at most, for the perimeter wedges; the "
    "end wedges take zero pressure on their face. The grid is then interpolated by the modified Chugh method":
        "Su contorno entra en la malla con presión nula, un punto cada metro como mucho, para las cuñas de perímetro; "
        "las de frente toman presión nula en su cara. La malla se interpola entonces por Chugh modificado",
    "With the excavation draining, the other methods fall well below the pressure near it":
        "Con la excavación drenando, los otros métodos se quedan muy por debajo de la presión cerca de ella",
    "The values are interpolated as they are given and turned into pressure at each point of a joint (γw·(h − y) for "
    "a total head, γw·hp for a pressure head); a negative pressure is dropped only then.":
        "Los valores se interpolan tal como se dan y se pasan a presión en cada punto de una junta (γw·(h − y) con "
        "la altura total, γw·hp con la de presión); solo entonces se descarta una presión negativa.",
    "With the excavation draining, the pressure is taken linear between it and the nearest points, and near it the "
    "pressure grows faster than that: with no points near it, the small wedges may take less water than they have.":
        "Con la excavación drenando, la presión se toma lineal entre ella y los puntos más cercanos, y cerca de ella "
        "crece más deprisa: sin puntos cerca, las cuñas pequeñas pueden llevar menos agua de la que tienen.",
    "{path}: with the excavation draining, the grid is interpolated by the modified Chugh method ({allowed}), not by "
    "«{found}»":
        "{path}: con la excavación drenando, la malla se interpola por Chugh modificado ({allowed}), no por «{found}»",
    "The water pressure grid has no points": "La malla de presiones de agua no tiene puntos",
    "In a vertical shaft the water pressure grid is not used: the water is given by depth":
        "En un pozo vertical no se usa la malla de presiones de agua: el agua se da por profundidad",
    "Water Grid Pressure": "Presión de la malla de agua",
    "Colour the section with the water pressure the grid gives, as the perimeter wedges take it":
        "Colorear la sección con la presión de agua que da la malla, como la toman las cuñas de perímetro",
}
