# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spanish of the axis of the excavation and the mode of analysis (spec 003): the names of the wedges
by their position, the panel of the axis, «Input Data» and the pages «Excavation» and «Design» of the
project settings."""

ES: dict[str, str] = {
    # the names of the wedges by their position (RF-9 to RF-11; decision of the owner of 2026-12-08)
    "Roof": "Techo",
    "Upper Right": "Hastial superior derecho",
    "Lower Right": "Hastial inferior derecho",
    "Floor": "Solera",
    "Lower Left": "Hastial inferior izquierdo",
    "Upper Left": "Hastial superior izquierdo",
    "North": "Norte",
    "North East": "Noreste",
    "East": "Este",
    "South East": "Sureste",
    "South": "Sur",
    "South West": "Suroeste",
    "West": "Oeste",
    "North West": "Noroeste",
    "Near End": "Frente cercano",
    "Far End": "Frente lejano",
    "Bottom": "Fondo",
    # the steps of the history (RF-4, RF-25)
    "Tunnel axis": "Eje del túnel",
    "Input data": "Datos de entrada",
    # the panel of the axis (RF-4 to RF-6, RF-8)
    "Axis Panel": "Panel del eje",
    "Show or hide the panel of the tunnel axis": "Muestra u oculta el panel del eje del túnel",
    "Tunnel Axis": "Eje del túnel",
    "Trend": "Dirección (trend)",
    "Plunge": "Inmersión (plunge)",
    "Vertical shaft: the plunge is 90°; the trend orients the Y axis of the section":
        "Pozo vertical: la inmersión es 90°; la dirección orienta el eje Y de la sección",
    # «Input Data» (RF-12, RF-17 to RF-20, RF-25)
    "Input Data...": "Datos de entrada...",
    "Axis, length, unit weights, seismic force and minimum wedge size of the excavation":
        "Eje, longitud, pesos específicos, fuerza sísmica y tamaño mínimo de cuña de la excavación",
    "Input Data": "Datos de entrada",
    "General": "General",
    "Tunnel Axis Orientation": "Orientación del eje del túnel",
    "Tunnel Length": "Longitud del túnel",
    "Length": "Longitud",
    "Unit Weight": "Peso específico",
    "Rock": "Roca",
    "Water": "Agua",
    "Seismic Force": "Fuerza sísmica",
    "Direction": "Dirección",
    "Sliding direction": "Dirección de deslizamiento",
    "Local X, Y, Z": "X, Y, Z locales",
    "North, East, Down": "Norte, Este, Abajo",
    "Trend and plunge": "Dirección e inmersión",
    "Seismic coefficient": "Coeficiente sísmico",
    "Coefficient along X": "Coeficiente según X",
    "Coefficient along Y": "Coeficiente según Y",
    "Coefficient along Z": "Coeficiente según Z",
    "Coefficient to the North": "Coeficiente hacia el Norte",
    "Coefficient to the East": "Coeficiente hacia el Este",
    "Coefficient downwards": "Coeficiente hacia abajo",
    "Trend of the force": "Dirección de la fuerza",
    "Plunge of the force": "Inmersión de la fuerza",
    "Minimum Wedge Size": "Tamaño mínimo de cuña",
    "Weight": "Peso",
    "Minimum apex angle": "Ángulo de vértice mínimo",
    # decision 23 (R01-37)
    "A wedge with a smaller «Apex Angle» is not valid, even if it is large or unstable":
        "Una cuña con un «Ángulo de vértice» menor no es válida, aunque sea grande o inestable",
    # the volume of a negligible wedge (decision 20, R01-04)
    "Negligible Wedges": "Cuñas despreciables",
    "Smaller than": "Menores que",
    "A wedge of less volume is not valid, ticked or not the minimum wedge size: slivers the joints cut off the "
    "boundary. Lower it for a model at laboratory scale":
        "Una cuña de menos volumen no es válida, esté marcado o no el tamaño mínimo de cuña: astillas que las juntas "
        "cortan del contorno. Bájelo en un modelo a escala de laboratorio",
    # the pages «Excavation» and «Design» of the project settings (RF-7, RF-14, RF-16, RF-23, RF-24)
    "Excavation": "Excavación",
    "Analysis mode": "Modo de análisis",
    "Tunnel": "Túnel",
    "Vertical Shaft": "Pozo vertical",
    "Compute end wedges": "Calcular cuñas de frente",
    "Design": "Diseño",
    "Design factor of safety": "FS de diseño",
    # spec 003, decision 21 (R01-11, RF-3, RF-4): «Input Data» with «Apply» and the design factor of safety
    "The factor of safety the required support pressure is computed for; the same datum as in Project Settings":
        "El FS para el que se calcula la presión de sostenimiento necesaria; el mismo dato que en Ajustes del proyecto",
    "Input Data shows the model again: it changed outside the dialog, and what was not applied is lost":
        "Datos de entrada enseña otra vez el modelo: cambió fuera del diálogo, y lo no aplicado se ha perdido",
    # spec 003, decision 25 (R01-24, RF-2): what each partial factor of a design standard acts on
    "The whole weight of each wedge, whether it moves it or holds it, and the weight of the shotcrete. The field stress "
    "takes no partial factor": "Todo el peso de cada cuña, tanto si la mueve como si la sujeta, y el peso de la gunita. "
                               "Las tensiones in situ no llevan coeficiente parcial",
    "Nothing in this program: the whole weight takes the unfavourable factor, and the support pressures take none":
        "A nada en este programa: todo el peso lleva el coeficiente desfavorable, y las presiones de sostenimiento, "
        "ninguno",
    "Nothing in this program, which has no variable loads: the support pressures take no partial factor":
        "A nada en este programa, que no tiene cargas variables: las presiones de sostenimiento no llevan coeficiente "
        "parcial",
    "The cohesion and the tensile strength of the Mohr-Coulomb joints":
        "La cohesión y la resistencia a tracción de las juntas de Mohr-Coulomb",
    "tan φ of the Mohr-Coulomb joints, and the tangent of their waviness":
        "La tan φ de las juntas de Mohr-Coulomb y la tangente de su ondulación",
    "The weight of each wedge, not that of the shotcrete": "El peso de cada cuña, no el de la gunita",
    "The whole strength of the Barton-Bandis and power curve joints, with their waviness and tensile strength":
        "Toda la resistencia de las juntas de Barton-Bandis y de curva potencial, con su ondulación y su resistencia a "
        "tracción",
    "The whole strength of every joint, shear and tensile, with any model, on top of its other factors":
        "Toda la resistencia de cada junta, a corte y a tracción, con cualquier modelo, además de sus otros coeficientes",
    "The tensile and plate capacities of a bolt, the force of a simple bolt and the table of a user-defined one":
        "Las capacidades a tracción y de placa de un bulón, la fuerza de un bulón simple y la tabla de uno definido por el "
        "usuario",
    "The bond strength and the anchor capacity of a bolt: its pullout":
        "La adherencia y la capacidad de anclaje de un bulón: su arrancamiento",
    "The shear capacity of a bolt, if its property uses it": "La capacidad a corte de un bulón, si su propiedad la usa",
    "The seismic coefficient, whatever the direction of the force":
        "El coeficiente sísmico, sea cual sea la dirección de la fuerza",
    "The water force on the joints of each wedge. The program shows it without this factor":
        "La fuerza de agua en las juntas de cada cuña. El programa la enseña sin este coeficiente",
    "The shear strength of the shotcrete. Eurocode 7 does not deal with shotcrete: its standards leave it at 1":
        "La resistencia a corte de la gunita. El Eurocódigo 7 no trata la gunita: sus normas lo dejan en 1",
}
