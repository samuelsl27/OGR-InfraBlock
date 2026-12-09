# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The Spanish of the scaling of the wedges and of the filters of modes and codes (spec 010)."""

from __future__ import annotations

ES: dict[str, str] = {
    # the messages of the core (RF-4, RF-13, RF-17)
    "{path}: a limit for each of the three joints of the combination":
        "{path}: un límite para cada una de las tres juntas de la combinación",
    "{path}: a wedge is numbered from 1 to 10": "{path}: una cuña se numera de 1 a 10",
    "{path}: one value, true or false, for each of the eight joint codes":
        "{path}: un valor, verdadero o falso, para cada uno de los ocho códigos de juntas",
    "Excluded by the failure mode filter: sliding on joints 1 and 2":
        "Excluida por el filtro de modos: desliza por las juntas 1 y 2",
    "Excluded by the failure mode filter: sliding on joints 1 and 3":
        "Excluida por el filtro de modos: desliza por las juntas 1 y 3",
    "Excluded by the failure mode filter: sliding on joints 2 and 3":
        "Excluida por el filtro de modos: desliza por las juntas 2 y 3",
    "Excluded by the failure mode filter: sliding on joint 1 only":
        "Excluida por el filtro de modos: desliza solo por la junta 1",
    "Excluded by the failure mode filter: sliding on joint 2 only":
        "Excluida por el filtro de modos: desliza solo por la junta 2",
    "Excluded by the failure mode filter: sliding on joint 3 only":
        "Excluida por el filtro de modos: desliza solo por la junta 3",
    "Excluded by the failure mode filter: infinitely stable": "Excluida por el filtro de modos: infinitamente estable",
    "Excluded by the failure mode filter: falling": "Excluida por el filtro de modos: cae",
    "Excluded by the failure mode filter: lifting": "Excluida por el filtro de modos: se levanta",
    "Excluded by the joint code filter: code {joint_code}": "Excluida por el filtro de códigos: código {joint_code}",
    "Wedge [{number}] could not be scaled: it is given at its largest size":
        "La cuña [{number}] no se pudo escalar: se da con su tamaño máximo",
    # the modes of the filter (RF-12)
    "Sliding on joints 1 and 2": "Desliza por las juntas 1 y 2",
    "Sliding on joints 1 and 3": "Desliza por las juntas 1 y 3",
    "Sliding on joints 2 and 3": "Desliza por las juntas 2 y 3",
    "Sliding on joint 1 only": "Desliza solo por la junta 1",
    "Sliding on joint 2 only": "Desliza solo por la junta 2",
    "Sliding on joint 3 only": "Desliza solo por la junta 3",
    "Infinitely stable": "Infinitamente estable",
    # the steps of the history (RF-4, RF-9, RF-12)
    "Scale wedges": "Escalar cuñas",
    "Maximize wedges": "Maximizar las cuñas",
    "Failure mode filter": "Filtro de modos de rotura",
    # the page «Joint Structure» of the joint properties (RF-1)
    "Joint Structure": "Estructura de la junta",
    "Continuity": "Continuidad",
    "Value": "Valor",
    "The joint is infinitely long: the wedges are the largest the excavation allows":
        "La junta es infinitamente larga: las cuñas son las mayores que permite la excavación",
    "No face of this joint on a wedge is longer than this in any direction":
        "Ninguna cara de esta junta en una cuña es más larga que esto en ninguna dirección",
    "The trace of this joint along the excavation is not longer than this":
        "La traza de esta junta a lo largo de la excavación no es más larga que esto",
    # what scaled a wedge (RF-8)
    "Scaling Parameter": "Parámetro de escala",
    "Scaled By": "Escalada por",
    "Trace length of J{joint} {orientation}": "Longitud de traza de J{joint} {orientation}",
    "Persistence of J{joint} {orientation}": "Persistencia de J{joint} {orientation}",
    "Excavation face area": "Área en la excavación",
    "Apex height": "Altura de vértice",
    "Out-of-plane length": "Longitud fuera del plano",
    "Tunnel length": "Longitud del túnel",
    "Not scaled": "Sin escalar",
    # the dialog «Scale Wedges» (RF-3 to RF-5, RF-9 to RF-11)
    "Scale Wedges...": "Escalar cuñas...",
    "Scale Wedges": "Escalar cuñas",
    "Limit the size of the wedges by the traces, persistences, volume, weight, area, apex height or length seen in "
    "the excavation": "Limita el tamaño de las cuñas por las trazas, persistencias, volumen, peso, área, altura de "
                      "vértice o longitud vistos en la excavación",
    "Trace Lengths": "Longitudes de traza",
    "Maximum Persistence": "Persistencia máxima",
    "Wedge Data": "Datos de la cuña",
    "Current Values": "Valores actuales",
    "Scaling Values": "Valores límite",
    "Joint {number}: {orientation}": "Junta {number}: {orientation}",
    "Face Area": "Área expuesta",
    "Out of Plane Length": "Longitud fuera del plano",
    "Wedge to Scale": "Cuña a escalar",
    "All Wedges": "Todas las cuñas",
    "Maximize": "Maximizar",
    "Untick every limit of every wedge: the wedges are the largest again (the continuity of the joints and the "
    "tunnel length stay)": "Desmarca todos los límites de todas las cuñas: las cuñas vuelven a ser las mayores (la "
                           "continuidad de las juntas y la longitud del túnel siguen)",
    "Apply": "Aplicar",
    "Tick the box to give this limit": "Marca la casilla para dar este límite",
    "An end wedge has no length along the axis of the tunnel":
        "Una cuña de frente no tiene longitud a lo largo del eje del túnel",
    "{what}: give a value greater than 0": "{what}: da un valor mayor que 0",
    "Scale Wedge {wedge}...": "Escalar la cuña {wedge}...",
    # the dialog «Failure Mode Filter» (RF-12 to RF-14)
    "Failure Mode Filter...": "Filtro de modos de rotura...",
    "Failure Mode Filter": "Filtro de modos de rotura",
    "Leave out the wedges of the failure modes or joint codes you choose":
        "Deja fuera las cuñas de los modos de rotura o códigos de juntas que elijas",
    "Joints of the combination: {names}": "Juntas de la combinación: {names}",
    "joint {role} is J{number} {orientation}": "la junta {role} es J{number} {orientation}",
    "Apply Failure Mode Filter": "Aplicar el filtro de modos",
    "Apply Joint Code Filter": "Aplicar el filtro de códigos",
    "Allow: {mode}": "Permitir: {mode}",
    "Allow joint code {code} (wedge {number})": "Permitir el código {code} (cuña {number})",
    "A wedge the filters exclude is not valid: it is grey, with the reason, and is left out of the critical wedges":
        "Una cuña que los filtros excluyen no es válida: sale en gris, con el motivo, y no cuenta para las cuñas "
        "críticas",
    "Filter: {count} of {total} wedges excluded": "Filtro: {count} de {total} cuñas excluidas",
    "The filters exclude no wedge of this combination": "Los filtros no excluyen ninguna cuña de esta combinación",
    # the continuity of a joint property (RF-1)
    "Infinite": "Infinita",
    "Persistence": "Persistencia",
    "Trace Length": "Longitud de traza",
}
