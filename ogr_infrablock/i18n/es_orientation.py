# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The Spanish of the orientation of the tunnel (spec 013): the messages of its core and the texts of its window."""

ES: dict[str, str] = {
    # the messages of the core (core/messages.py)
    "{path}: must be an angle from {minimum}° to {maximum}°": "{path}: debe ser un ángulo de {minimum}° a {maximum}°",
    "{path}: the maximum must be greater than the minimum, {minimum}°":
        "{path}: el máximo debe ser mayor que el mínimo, {minimum}°",
    "{path}: the range can span {span}° at most": "{path}: el rango puede abarcar {span}° como mucho",
    "{path}: a datum of the user needs a name": "{path}: un dato de usuario necesita un nombre",
    "{path}: the name «{name}» is already a datum": "{path}: el nombre «{name}» ya es un dato",
    "In a vertical shaft only the trend is swept: the plunge is 90°":
        "En un pozo vertical solo se barre la dirección: la inmersión es 90°",
    "{count} points of the sweep could not be computed: they count as points without wedges":
        "{count} puntos del barrido no se pudieron calcular: cuentan como puntos sin cuñas",
    "The sweep could not use several processes ({reason}): it ran in one":
        "El barrido no pudo usar varios procesos ({reason}): se hizo en uno",
    "{path}: the expression is empty": "{path}: la expresión está vacía",
    "{path}: the expression is not valid at character {position}: {detail}":
        "{path}: la expresión no es válida en el carácter {position}: {detail}",
    "{path}: «{name}» is not a datum (character {position})": "{path}: «{name}» no es un dato (carácter {position})",
    "{path}: «{name}» is not a function of the list (character {position})":
        "{path}: «{name}» no es una función de la lista (carácter {position})",
    "{path}: «{what}» is not allowed in an expression (character {position})":
        "{path}: «{what}» no está permitido en una expresión (carácter {position})",
    "{path}: {name} takes {count} arguments": "{path}: {name} lleva {count} argumentos",
    "There are three joints: one combination only": "Hay tres juntas: una sola terna",
    "The sweep of orientations has not been computed: compute it in the plot of the axis or in the analyzer of "
    "orientations": "El barrido de orientaciones no está calculado: calcúlelo en el gráfico del eje o en el analizador "
                    "de orientaciones",
    "{path}: there is no datum «{name}»": "{path}: no hay ningún dato «{name}»",
    "In {count} points a wedge cannot reach the design factor of safety with any pressure: they have no maximum "
    "pressure": "En {count} puntos una cuña no llega al FS de diseño con ninguna presión: no tienen presión máxima",
    "In {count} points the datum of the user gives no real value (a division by zero, the root of a negative number): "
    "they have no value": "En {count} puntos el dato de usuario no da un valor real (una división por cero, la raíz de "
                          "un número negativo): no tienen valor",
    "With every combination this list is of each combination apart: another combination of the same orientation may "
    "need more pressure or have a lower factor of safety. The plot of the axis with the worst combination gives the "
    "orientation that needs least": "Con todas las ternas, esta lista es de cada terna por separado: otra terna de la "
                                    "misma orientación puede pedir más presión o tener un FS menor. El gráfico del eje "
                                    "con la terna peor da la orientación que menos pide",
    "{name} cannot be written: {reason}": "{name} no se puede escribir: {reason}",
    # the analysis (core/orientation/analysis.py) and the steps of the API
    "Tunnel Orientation": "Orientación del túnel",
    "Tunnel orientation settings": "Configuración de la orientación del túnel",
    "Use orientation": "Usar orientación",
    # the data (core/orientation/data.py)
    "Num. Falling Wedges": "Núm. de cuñas que caen",
    "Num. Sliding on Joint 1": "Núm. que deslizan por la junta 1",
    "Num. Sliding on Joint 2": "Núm. que deslizan por la junta 2",
    "Num. Sliding on Joint 3": "Núm. que deslizan por la junta 3",
    "Num. Sliding on Joints 1 and 2": "Núm. que deslizan por las juntas 1 y 2",
    "Num. Sliding on Joints 1 and 3": "Núm. que deslizan por las juntas 1 y 3",
    "Num. Sliding on Joints 2 and 3": "Núm. que deslizan por las juntas 2 y 3",
    "Num. Lifting Wedges": "Núm. de cuñas que se levantan",
    "Num. with FS < {fs}": "Núm. con FS < {fs}",
    "Min. Factor of Safety": "FS mínimo",
    "Max. Wedge Volume": "Volumen máximo de cuña",
    "Max. Wedge Weight": "Peso máximo de cuña",
    "Max. Exposed Area": "Área expuesta máxima",
    "Max. Apex Height": "Altura de vértice máxima",
    "Max. Pressure for FS={fs}": "Presión máxima para FS={fs}",
    # the lists (api/ops/orientation.py)
    "Combination": "Terna",
    "Tunnel Trend": "Dirección del túnel",
    "Tunnel Plunge": "Inmersión del túnel",
    # the window: actions (gui/actions.py)
    "Tunnel Axis Plot": "Gráfico del eje",
    "A datum of the wedges against the trend and the plunge of the axis: contours, 3D bars or a curve":
        "Un dato de las cuñas frente a la dirección y la inmersión del eje: contornos, barras 3D o una curva",
    "Contour View": "Vista de contornos",
    "The plot of the axis as contours over the trend and the plunge":
        "El gráfico del eje como contornos sobre la dirección y la inmersión",
    "Chart View": "Vista de barras",
    "The plot of the axis as 3D bars, turned with the mouse": "El gráfico del eje como barras 3D, que se giran con el "
                                                              "ratón",
    "Go to Minimum": "Ir al mínimo",
    "Put the axis of the model at the orientation of the least value of the plot":
        "Pone el eje del modelo en la orientación del valor menor del gráfico",
    "Go to Maximum": "Ir al máximo",
    "Put the axis of the model at the orientation of the largest value of the plot":
        "Pone el eje del modelo en la orientación del valor mayor del gráfico",
    "Tunnel Orientation Analyzer...": "Analizador de orientaciones del túnel...",
    "The orientations of the axis and the combinations that give the least or the largest value of a datum":
        "Las orientaciones del eje y las ternas que dan el valor menor o el mayor de un dato",
    "Tunnel Axis Plot Settings...": "Configuración del gráfico del eje...",
    "The trends and plunges swept, the wedges, the combinations and the alignment drawn over the plot":
        "Las direcciones e inmersiones barridas, las cuñas, las ternas y el trazado dibujado sobre el gráfico",
    "Axis Plot User Data...": "Datos de usuario del gráfico del eje...",
    "Data of your own for the plot and the analyzer: expressions of the data of the wedges":
        "Datos propios para el gráfico y el analizador: expresiones de los datos de las cuñas",
    "Compute Orientations": "Calcular orientaciones",
    "Sweep the orientations of the axis: the wedges of each one, in the background":
        "Barre las orientaciones del eje: las cuñas de cada una, en segundo plano",
    "Export Axis Plot Data...": "Exportar los datos del gráfico del eje...",
    "The datum of the plot in every orientation, to a CSV file": "El dato del gráfico en cada orientación, a un fichero "
                                                                 "CSV",
    # the window (gui/orientation_window.py, gui/axis_plot.py, gui/view_panel.py)
    "Computing the orientations": "Calculando las orientaciones",
    "The orientations were not computed: cancelled": "Las orientaciones no se calcularon: cancelado",
    "Only in the plot of the axis": "Solo en el gráfico del eje",
    "One angle is swept: the plot is a curve": "Se barre un solo ángulo: el gráfico es una curva",
    "No orientation has a value of this datum": "Ninguna orientación tiene un valor de este dato",
    "Out of date: the model has changed since the orientations were computed (Compute Orientations computes them "
    "again)": "Desfasado: el modelo ha cambiado desde que se calcularon las orientaciones (Calcular orientaciones las "
              "calcula de nuevo)",
    "Trend (°)": "Dirección (°)",
    "Plunge (°)": "Inmersión (°)",
    "Trend {trend}°, plunge {plunge}°: {value}": "Dirección {trend}°, inmersión {plunge}°: {value}",
    "joints {joints}": "juntas {joints}",
    "Settings...": "Configuración...",
    "User Data...": "Datos de usuario...",
    "Data to Plot": "Dato del gráfico",
    "Bubble Size": "Tamaño de burbuja",
    "Only in a curve: sweep one angle in the settings": "Solo en una curva: barra un solo ángulo en la configuración",
    "{orientations} orientations × {combinations} combinations: {calculations} calculations":
        "{orientations} orientaciones × {combinations} ternas: {calculations} cálculos",
    "Out of date: compute the orientations again": "Desfasado: calcule de nuevo las orientaciones",
    "the worst combination": "la terna peor",
    "the best combination": "la terna mejor",
    "the mean of the combinations": "la media de las ternas",
    "Every combination: each orientation shows {how}": "Todas las ternas: cada orientación muestra {how}",
    "{title}: {value} at trend {trend}°, plunge {plunge}°": "{title}: {value} en dirección {trend}°, inmersión {plunge}°",
    "Turn the chart with the mouse; the values under the pointer are in the contour view":
        "Gire el gráfico con el ratón; los valores bajo el puntero están en la vista de contornos",
    "The alignment is drawn over the contours and the curve, not over the bars":
        "El trazado se dibuja sobre los contornos y la curva, no sobre las barras",
    # the dialogs (gui/orientation_dialogs.py)
    "Trend and Plunge": "Dirección e inmersión",
    "Trend only (constant Plunge)": "Solo dirección (inmersión constante)",
    "Plunge only (constant Trend)": "Solo inmersión (dirección constante)",
    "The worst combination": "La terna peor",
    "The best combination": "La terna mejor",
    "The mean of the combinations": "La media de las ternas",
    "abs(x): absolute value": "abs(x): valor absoluto",
    "sqrt(x): square root": "sqrt(x): raíz cuadrada",
    "exp(x): e to the x": "exp(x): e elevado a x",
    "ln(x): natural logarithm": "ln(x): logaritmo neperiano",
    "log10(x): logarithm in base 10": "log10(x): logaritmo en base 10",
    "sin(x): sine of x degrees": "sin(x): seno de x grados",
    "cos(x): cosine of x degrees": "cos(x): coseno de x grados",
    "tan(x): tangent of x degrees": "tan(x): tangente de x grados",
    "asin(x): arc sine, in degrees": "asin(x): arco seno, en grados",
    "acos(x): arc cosine, in degrees": "acos(x): arco coseno, en grados",
    "atan(x): arc tangent, in degrees": "atan(x): arco tangente, en grados",
    "min(x, y): the smaller": "min(x, y): el menor",
    "max(x, y): the larger": "max(x, y): el mayor",
    "pow(x, y): x to the y": "pow(x, y): x elevado a y",
    "+ add": "+ suma",
    "- subtract": "- resta",
    "* multiply": "* producto",
    "/ divide": "/ cociente",
    "^ power": "^ potencia",
    "( open": "( abre",
    ") close": ") cierra",
    "Tunnel Orientations": "Orientaciones del túnel",
    "Tunnel Axis": "Eje del túnel",
    "Min.": "Mín.",
    "Max.": "Máx.",
    "Num. Intervals": "Núm. de intervalos",
    "Wedge {number}": "Cuña {number}",
    "Wedge Selection": "Selección de cuñas",
    "Consider All Joint Combinations": "Considerar todas las ternas",
    "Not swept: the axis of the model gives this angle": "No se barre: el eje del modelo da este ángulo",
    "{calculations} calculations of the wedges: about {seconds} s": "{calculations} cálculos de cuñas: unos {seconds} s",
    "Tunnel Axis Plot Settings": "Configuración del gráfico del eje",
    "With every combination, each orientation shows": "Con todas las ternas, cada orientación muestra",
    "Alignment drawn over the plot": "Trazado dibujado sobre el gráfico",
    "Label": "Etiqueta",
    "Add Point": "Añadir punto",
    "Delete Point": "Borrar punto",
    "A point of the alignment has a trend or a plunge that is not a number":
        "Un punto del trazado tiene un trend o un plunge que no es un número",
    "Tunnel Orientation Analyzer": "Analizador de orientaciones del túnel",
    "Critical Data": "Dato crítico",
    "Data Type": "Dato",
    "Critical Value": "Valor crítico",
    "Also the next": "Y además los siguientes",
    "The orientations listed after those of the critical value, by value":
        "Las orientaciones que se listan tras las del valor crítico, por valor",
    "Compute Critical Orientations": "Calcular orientaciones críticas",
    "Use": "Usar",
    "Copy List": "Copiar lista",
    "Press Compute Critical Orientations": "Pulse Calcular orientaciones críticas",
    "Critical value": "Valor crítico",
    "{critical} value: {value}, in {count} orientations and combinations (in bold)":
        "Valor {critical}: {value}, en {count} orientaciones y ternas (en negrita)",
    "Out of date: the model has changed since the orientations were computed":
        "Desfasado: el modelo ha cambiado desde que se calcularon las orientaciones",
    "Compute the critical orientations first": "Calcule antes las orientaciones críticas",
    "The list of orientations is on the clipboard": "La lista de orientaciones está en el portapapeles",
    "Critical orientations": "Orientaciones críticas",
    "User Data": "Datos de usuario",
    "Existing User Data": "Datos de usuario existentes",
    "Equation": "Ecuación",
    "Trend of the axis (°)": "Dirección del eje (°)",
    "Plunge of the axis (°)": "Inmersión del eje (°)",
    "Variables": "Variables",
    "Functions": "Funciones",
    "Operators": "Operadores",
    "Choose a datum of the list first": "Elija antes un dato de la lista",
    "Write a name and an equation of the data": "Escriba un nombre y una ecuación de los datos",
    "Valid equation": "Ecuación válida",
}
