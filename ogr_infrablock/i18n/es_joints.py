# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spanish of the joints and the combination (spec 004): the steps of the history, the menu «Joints», the
tabs of «Input Data», the import of joints and the status bar."""

ES: dict[str, str] = {
    # the steps of the history (RF-13, RF-27, RF-31)
    "Joints": "Juntas",
    "Joint combination": "Combinación de juntas",
    "Import joints": "Importar juntas",
    # the tabs of «Input Data» (RF-33)
    "Joint Orientations": "Orientaciones de juntas",
    "Joint Properties": "Propiedades de junta",
    # the tab «Joint Properties»: what a joint that opens gives (RF-35)
    "On a joint that opens only the tensile strength acts, not the cohesion. With field stress, the part in more "
    "tension than this strength resists nothing, and the rest of the three joints also resists in shear.":
        "En una junta que se abre solo actúa la resistencia a tracción, no la cohesión. Con tensiones in situ, la "
        "parte con más tracción que esta resistencia no resiste nada, y el resto de las tres juntas resiste además al "
        "corte.",
    "d also acts as the tensile strength: on a joint that opens only d acts, not c or the curve. With field stress, the "
    "part in more tension than d resists nothing, and the rest of the three joints also resists in shear.":
        "d actúa además como resistencia a tracción: en una junta que se abre solo actúa d, no c ni la curva. Con "
        "tensiones in situ, la parte con más tracción que d no resiste nada, y el resto de las tres juntas resiste "
        "además al corte.",
    # the tab «Joint Orientations» (RF-1, RF-5, RF-9–RF-13, RF-29)
    "Joint Combination": "Combinación de juntas",
    "and": "y",
    "Previous": "Anterior",
    "Next": "Siguiente",
    "The previous combination of three joints": "La combinación de tres juntas anterior",
    "The next combination of three joints": "La combinación de tres juntas siguiente",
    "Show unused joints": "Mostrar las juntas sin usar",
    "At least three joints are needed: there are {count}": "Hacen falta al menos tres juntas: hay {count}",
    "Three joints: a single combination": "Tres juntas: una sola combinación",
    "Combination {index} of {count}": "Combinación {index} de {count}",
    "A joint of the combination was deleted: the combination is 1, 2 and 3 again":
        "Se ha borrado una junta de la combinación: la combinación vuelve a ser 1, 2 y 3",
    # the menu «Joints» (RF-13, RF-27, RF-33)
    "Joint Orientations...": "Orientaciones de juntas...",
    "Dip, dip direction and property of each joint, and the three joints that form the wedges":
        "Buzamiento, dirección de buzamiento y propiedad de cada junta, y las tres juntas que forman las cuñas",
    "Joint Properties...": "Propiedades de junta...",
    "Strength model and parameters of the joint properties":
        "Modelo de resistencia y parámetros de las propiedades de junta",
    "Import Joints...": "Importar juntas...",
    "Take joints from a file of the stereonet program or from a CSV table":
        "Toma juntas de un fichero del programa de redes estereográficas o de una tabla CSV",
    "Previous Joint Combination": "Combinación de juntas anterior",
    "Go to the previous combination of three joints": "Pasa a la combinación de tres juntas anterior",
    "Next Joint Combination": "Combinación de juntas siguiente",
    "Go to the next combination of three joints": "Pasa a la combinación de tres juntas siguiente",
    # the status bar (RF-34)
    "The three joints that form the wedges": "Las tres juntas que forman las cuñas",
    # «Import Joints» (RF-27)
    "Import Joints": "Importar juntas",
    "All files (*)": "Todos los ficheros (*)",
    "CSV tables (*.csv)": "Tablas CSV (*.csv)",
    "Joint file": "Fichero de juntas",
    "Browse...": "Examinar...",
    "Import": "Importar",
    "Sets": "Familias",
    "Individual planes": "Planos sueltos",
    "User planes": "Planos del usuario",
    "Weighted (Terzaghi)": "Ponderado (Terzaghi)",
    "The mean plane of each set with the weights of Terzaghi for the bias of the lines of survey":
        "El plano medio de cada familia con los pesos de Terzaghi por el sesgo de las líneas de muestreo",
    "Joints of the project": "Juntas del proyecto",
    "Replace the joints": "Sustituir las juntas",
    "Append to the joints": "Añadir a las juntas",
    "Add duplicate planes": "Añadir planos repetidos",
    "The file has none": "El fichero no tiene",
    "Sets: {count}": "Familias: {count}",
    "{name}: {poles} poles, mean plane {mean}": "{name}: {poles} polos, plano medio {mean}",
    "no mean plane": "sin plano medio",
    "Fisher K of the sets": "K de Fisher de las familias",
    "{name}: {poles} poles, mean plane {mean}, Fisher K {k}": "{name}: {poles} polos, plano medio {mean}, K de Fisher {k}",
    "{name}: {poles} poles, mean plane {mean}, no Fisher K": "{name}: {poles} polos, plano medio {mean}, sin K de Fisher",
    "Only the sets bring it: choose Sets": "Solo la traen las familias: elige Familias",
    "No set of the file has a Fisher K": "Ninguna familia del fichero tiene K de Fisher",
    "Each set takes the Fisher K of its poles as the dispersion of its joint, and the table of orientations goes to "
    "Fisher with K": "Cada familia toma la K de Fisher de sus polos como dispersión de su junta, y la tabla de "
                     "orientaciones pasa a Fisher con K",
    "Planes: {count}": "Planos: {count}",
    "User planes: {count}": "Planos del usuario: {count}",
    "Rows left out:": "Filas omitidas:",
    "Notices:": "Avisos:",
    "Not imported:": "No se importa:",
    "Choose a file of joints": "Elige un fichero de juntas",
    "The file cannot be read": "El fichero no se puede leer",
    "Choose what to import from what the file has": "Elige qué importar de lo que tiene el fichero",
    "{added} joints imported; {left} left out as repeated": "{added} juntas importadas; {left} omitidas por repetidas",
}
