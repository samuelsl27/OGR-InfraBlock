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
    # decision 22 (R01-14)
    "The smallest angle between the line of intersection of two joints and the plane of the third. It is of the three "
    "joints: below this minimum none of their wedges is valid, the wide ones neither, even if they are unstable":
        "El menor ángulo entre la línea de intersección de dos juntas y el plano de la tercera. Es de las tres juntas: "
        "por debajo de este mínimo ninguna de sus cuñas es válida, tampoco las anchas, aunque sean inestables",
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
}
