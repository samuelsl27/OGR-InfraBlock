# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The Spanish of the perimeter and end wedges and of the combination analyzer (spec 005)."""

from __future__ import annotations

ES: dict[str, str] = {
    # the analysis (RF-21)
    "Wedges": "Cuñas",
    # the messages of the core (RF-3, RF-8, RF-17, RF-25)
    "The pyramid of its joints holds the direction of the axis: an infinitely long (prismatic) wedge, which is "
    "not computed": "La pirámide de sus juntas contiene la dirección del eje: una cuña infinitamente larga "
                    "(prismática), que no se calcula",
    "The pyramid of its joints touches the section at a single point: no wedge forms":
        "La pirámide de sus juntas toca la sección en un solo punto: no se forma cuña",
    "Its parts are too thin to be measured with the precision of the calculation: a numerical failure, not a wedge "
    "that does not form": "Sus partes son demasiado finas para medirlas con la precisión del cálculo: es un fallo "
                          "numérico, no una cuña que no se forme",
    "Its joint J{joint} has no face on the wedge: it is not a wedge of the three joints":
        "Su junta J{joint} no tiene cara en la cuña: no es una cuña de las tres juntas",
    "A very thin part of wedge [{number}] could not be measured and is left out: its lengths and traces may be a "
    "little longer": "Una parte muy fina de la cuña [{number}] no se pudo medir y queda fuera: sus longitudes y trazas "
                     "pueden ser algo mayores",
    "No end wedge [{number}] forms: no code has the three edges of its pyramid towards the face":
        "No se forma la cuña de frente [{number}]: ningún código tiene las tres aristas de su pirámide hacia el "
        "frente",
    "End wedge [{number}]: the search of its largest face stopped after {programmes} linear programmes without "
    "proving it; a wedge up to {percent} % larger in volume may fit":
        "Cuña de frente [{number}]: la búsqueda de su mayor cara se detuvo tras {programmes} programas lineales sin "
        "demostrarla; podría caber una cuña hasta un {percent} % mayor en volumen",
    "No end wedge [{number}] was found: the search of its face stopped after {programmes} linear programmes":
        "No se halló la cuña de frente [{number}]: la búsqueda de su cara se detuvo tras {programmes} programas "
        "lineales",
    "Smaller than 1e-9 m³: too small to be a wedge": "Menor que 1e-9 m³: demasiado pequeña para ser una cuña",
    "There is no wedge {number}: the wedges are {numbers}": "No hay cuña {number}: las cuñas son {numbers}",
    "The wedges are not computed for the model in use: compute first":
        "Las cuñas no están calculadas para el modelo actual: calcula primero",
    # the failure modes (RF-15) and the words of a value (RF-14, RF-16)
    "Unconditionally stable": "Estable sin condiciones",
    "Falling": "Cae",
    "Lifting": "Se levanta",
    "Sliding on joint {i}": "Desliza sobre la junta {i}",
    "Sliding on the intersection of joints {i} and {j}": "Desliza por la intersección de las juntas {i} y {j}",
    "Not valid": "No válida",
    "Stable": "Estable",
    "Unreachable": "Inalcanzable",
    # the columns of the analyzer (RF-28)
    "Joints": "Juntas",
    "Wedge": "Cuña",
    "Factor of Safety": "Factor de seguridad",
    "Required Pressure": "Presión necesaria",
    "Weight": "Peso",
    "Volume": "Volumen",
    "Apex Height": "Altura de vértice",
    "Failure Mode": "Modo de rotura",
    # the data of a wedge (RF-10, RF-11)
    "Wedge Volume": "Volumen de la cuña",
    "Wedge Weight": "Peso de la cuña",
    "Wedge z-Length": "Longitud z de la cuña",
    "Excavation Face Area": "Área expuesta en la excavación",
    "Required Support Pressure": "Presión de sostenimiento necesaria",
    "Resisting Force": "Fuerza resistente",
    "Driving Force": "Fuerza motora",
    "Shear Force": "Fuerza de corte",
    "Apex Angle": "Ángulo de vértice",
    # decision 25 (R01-37)
    "The smallest angle between the line of intersection of two joints and the third joint, or 180° minus it when the "
    "line leans away from the next edge of the wedge. Two wedges of the same three joints may have different ones":
        "El menor ángulo entre la línea de intersección de dos juntas y la tercera junta, o 180° menos ese ángulo "
        "cuando la línea se aleja de la arista siguiente de la cuña. Dos cuñas de las mismas tres juntas pueden tener "
        "ángulos distintos",
    "Sliding Joint Orientations": "Orientaciones de las juntas de deslizamiento",
    "Sliding Direction (East, North, Up)": "Dirección de deslizamiento (Este, Norte, Arriba)",
    "Sliding Direction (Trend, Plunge)": "Dirección de deslizamiento (trend, plunge)",
    "Joint Code": "Código de juntas",
    "Joint Area": "Área de la junta",
    "Joint Persistence": "Persistencia de la junta",
    "Joint Trace Length": "Longitud de traza de la junta",
    "Joint Normal Force": "Fuerza normal en la junta",
    "Joint Water Force": "Fuerza de agua en la junta",
    "Joint Shear Strength": "Resistencia al corte de la junta",
    # the panel of the wedges and the status bar (RF-19, RF-22, RF-23)
    "Wedges Panel": "Panel de cuñas",
    "Show or hide the panel of the wedges": "Muestra u oculta el panel de las cuñas",
    "Filter List...": "Filtrar lista...",
    "Filter Wedge Info...": "Filtrar datos de cuñas...",
    "Choose the data the panel and the table of the wedges show":
        "Elige los datos que muestran el panel y la tabla de las cuñas",
    "The wedges are not computed: use Compute (F9) or Auto Compute":
        "Las cuñas no están calculadas: usa Calcular (F9) o Calcular automáticamente",
    "Out of date: the model has changed since they were computed":
        "Desfasadas: el modelo ha cambiado desde que se calcularon",
    "lowest FS": "menor FS",
    "most pressure": "mayor presión",
    "Not valid: {reason}": "No válida: {reason}",
    "Code {code}: {reason}": "Código {code}: {reason}",
    "Seismic force: k = {k} in the direction of sliding": "Sismo: k = {k} en la dirección de deslizamiento",
    "Seismic force: k = {k} towards {trend}/{plunge}": "Sismo: k = {k} hacia {trend}/{plunge}",
    "Lowest FS: {wedge} {fs}": "Menor FS: {wedge} {fs}",
    "Most pressure: {wedge} {pressure}": "Mayor presión: {wedge} {pressure}",
    "Every wedge is stable": "Todas las cuñas son estables",
    "The wedge of least factor of safety and that of the largest required pressure":
        "La cuña de menor factor de seguridad y la de mayor presión necesaria",
    # «Wedge Information» and its filter (RF-22)
    "Wedge Information...": "Información de cuñas...",
    "Wedge Information": "Información de cuñas",
    "Every datum of every wedge in a table you can copy": "Todos los datos de cada cuña en una tabla que se puede copiar",
    "Copy the table as text with tabs, which a spreadsheet pastes":
        "Copia la tabla como texto con tabuladores, que una hoja de cálculo pega",
    "The table of the wedges is on the clipboard": "La tabla de las cuñas está en el portapapeles",
    "Filter Wedge Info": "Filtrar datos de cuñas",
    "The data the panel and the table of the wedges show:": "Los datos que muestran el panel y la tabla de las cuñas:",
    "Select All": "Marcar todos",
    "Clear All": "Desmarcar todos",
    "Defaults": "Por defecto",
    # the combination analyzer (RF-26 to RF-32)
    "Combination Analyzer...": "Analizador de combinaciones...",
    "Combination Analyzer": "Analizador de combinaciones",
    "The wedges of every combination of three joints, sorted, and the worst":
        "Las cuñas de cada terna de juntas, ordenadas, y la más desfavorable",
    "There are only three joints: there is no other combination to analyse":
        "Solo hay tres juntas: no hay otra terna que analizar",
    "{joints} joints: {count} combinations of three": "{joints} juntas: {count} ternas",
    "Compute Combinations": "Calcular combinaciones",
    "Computing the combinations": "Calculando las combinaciones",
    "The combinations were not computed: cancelled": "No se calcularon las combinaciones: cancelado",
    "Sort By": "Ordenar por",
    "Then By": "Después por",
    "Show": "Mostrar",
    "Ascending": "Ascendente",
    "Descending": "Descendente",
    "All Wedges": "Todas las cuñas",
    "Perimeter Wedges": "Cuñas de perímetro",
    "End Wedges": "Cuñas de frente",
    "Use selected combination": "Usar la combinación elegida",
    "Choose a row of the list first": "Elige antes una fila de la lista",
    "That is the combination of the model already": "Esa ya es la terna del modelo",
    "Compute the combinations first": "Calcula antes las combinaciones",
    "Compute the combinations to see the worst one": "Calcula las combinaciones para ver la más desfavorable",
    "Largest required pressure: {wedge} of joints {joints}, {value}":
        "Mayor presión necesaria: {wedge} de las juntas {joints}, {value}",
    "Least factor of safety: {wedge} of joints {joints}, {value}":
        "Menor factor de seguridad: {wedge} de las juntas {joints}, {value}",
    "There is no valid wedge in the list": "No hay ninguna cuña válida en la lista",
    "Every valid wedge of the list is stable and needs no pressure":
        "Todas las cuñas válidas de la lista son estables y no necesitan presión",
    "Combinations without a wedge in the list: {joints}": "Ternas sin ninguna cuña en la lista: {joints}",
    "{count} combinations without a wedge in the list": "{count} ternas sin ninguna cuña en la lista",
    "One Row per Combination": "Una fila por terna",
    "Of each combination, its most critical wedge among those shown, by the two criteria":
        "De cada terna, su cuña más crítica de las que se muestran, según los dos criterios",
    "Out of date: the model has changed since the list was computed":
        "Desfasada: el modelo ha cambiado desde que se calculó la lista",
    "The list of combinations is on the clipboard": "La lista de combinaciones está en el portapapeles",
    "Export CSV...": "Exportar CSV...",
    "Export CSV": "Exportar CSV",
    "CSV files (*.csv)": "Ficheros CSV (*.csv)",
    "Combinations": "Combinaciones",
    "The list cannot be written: {reason}": "No se puede escribir la lista: {reason}",
    "Exported to {name}": "Exportado a {name}",
    # change of 2026-12-17 (decision 12): the limit of the angle of Barton-Bandis
    "Barton-Bandis angle limited to {angle}° on {joints}": "Ángulo de Barton-Bandis limitado a {angle}° en {joints}",
    "Limited to {angle}° on {joints}": "Limitado a {angle}° en {joints}",
    "Barton-Bandis Angle": "Ángulo de Barton-Bandis",
    # change of 2026-12-21 (decision 20, R01-06): where else a wedge is as large
    "Position not unique: as large anywhere along {length}, its centre from {start} to {end}; given in the middle":
        "Posición no única: igual de grande en cualquier punto de {length}, con el centro de su cara de {start} a "
        "{end}; se da en el medio",
    "Position not unique: the same volume, with another shape, along about {length} of its face, its centre from "
    "{start} to {end}; given nearest the middle of the face":
        "Posición no única: el mismo volumen, con otra forma, a lo largo de unos {length} de su cara, con el centro de "
        "{start} a {end}; se da lo más cerca del medio de la cara",
    "Position not unique: as large anywhere in the face of the largest wedge, up to {length} from here; given at its "
    "centre":
        "Posición no única: igual de grande en cualquier sitio de la cara de la cuña mayor, hasta a {length} de aquí; "
        "se da en su centro",
    "Its factor of safety depends on where it is: a spot bolt reaches it in that range":
        "Su FS depende de dónde esté: un bulón suelto la alcanza en ese recorrido",
    "Not unique: along {length}": "No única: a lo largo de {length}",
    "Not unique: along about {length} of its face": "No única: a lo largo de unos {length} de su cara",
    "Not unique: up to {length} away": "No única: hasta a {length}",
    "{text}; its FS depends on it (spot bolt)": "{text}; su FS depende de ella (bulón suelto)",
    "Position": "Posición",
    # change of 2026-12-20 (decision 18): the panel as a table, and the codes without a wedge folded
    "Its name and its number, in its colour": "Su nombre y su número, en su color",
    "z-Length": "Longitud z",
    "Resisting": "Resistente",
    "Driving": "Motora",
    "Scaling": "Escalado",
    "1 code": "1 código",
    "{count} codes": "{count} códigos",
    "1 end": "1 frente",
    "{count} ends": "{count} frentes",
    "{first} and {second}": "{first} y {second}",
    "{what} without a wedge": "{what} sin cuña",
    "Show or hide why these codes and ends form no wedge": "Muestra u oculta por qué estos códigos y frentes no forman cuña",
    # decision 27 (R01-24): characteristic and design values with a design standard
    "Design standard: the wedge weight and the joint water force are characteristic values (the calculation takes them "
    "×{weight} and ×{water}); the other forces, the seismic coefficient and the required support pressure come from the "
    "design values":
        "Norma de diseño: el peso de la cuña y la fuerza de agua de las juntas son valores característicos (el cálculo "
        "los toma ×{weight} y ×{water}); las demás fuerzas, el coeficiente sísmico y la presión necesaria salen de los "
        "valores de cálculo",
    "Where the field stress governs, the normal forces on the joints are those of the stresses, which take no partial "
    "factor": "Donde gobiernan las tensiones in situ, las fuerzas normales de las juntas son las de las tensiones, que no "
              "llevan coeficiente parcial",
    "Characteristic value: with the design standard, the calculation takes it ×{factor}":
        "Valor característico: con la norma de diseño, el cálculo lo toma ×{factor}",
    "Design value: from the calculation with the partial factors of the design standard":
        "Valor de cálculo: sale del cálculo con los coeficientes parciales de la norma de diseño",
    "Design value: from the calculation with the partial factors of the design standard. Where the field stress governs, "
    "it is the force of the stresses, which take no partial factor":
        "Valor de cálculo: sale del cálculo con los coeficientes parciales de la norma de diseño. Donde gobiernan las "
        "tensiones in situ, es la fuerza de las tensiones, que no llevan coeficiente parcial",
    "The one that brings the design values of the design standard to the design factor of safety; no partial factor is "
    "applied to the pressure itself":
        "La que lleva los valores de cálculo de la norma de diseño al FS de diseño; a la propia presión no se le aplica "
        "ningún coeficiente parcial",
}
