# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The Spanish of the ground surface, the truncation surface and the planes that bound the wedges
(spec 006)."""

from __future__ import annotations

ES: dict[str, str] = {
    # the check of a surface (RF-4, RF-5, RF-31)
    "The surface needs at least {minimum} vertices: it has {count}":
        "La superficie necesita al menos {minimum} vértices: tiene {count}",
    "The surface has {count} vertices: at most {limit} are allowed":
        "La superficie tiene {count} vértices: se admiten como mucho {limit}",
    "The ground surface is an open polyline: it cannot be closed":
        "La superficie del terreno es una polilínea abierta: no se puede cerrar",
    "{count} repeated vertices of the surface were removed": "Se quitaron {count} vértices repetidos de la superficie",
    "The closed surface has no area: its vertices are on a line":
        "La superficie cerrada no tiene área: sus vértices están en una recta",
    "The surface crosses itself: segments {first} and {second} meet":
        "La superficie se cruza consigo misma: se tocan los tramos {first} y {second}",
    "The surface goes into the section: it may touch it, not cut it":
        "La superficie entra en la sección: puede tocarla, no cortarla",
    "The ground surface passes below the section: it must be above it":
        "La superficie del terreno pasa por debajo de la sección: tiene que estar por encima",
    "The closed truncation surface does not go round the section":
        "La superficie de truncamiento cerrada no rodea la sección",
    "The surface does not span the section from side to side: the wedges that go out past its ends are not "
    "truncated": "La superficie no abarca la sección de lado a lado: las cuñas que salgan por sus extremos no se "
                 "recortan",
}
ES.update({
    # what the surfaces and planes do to the wedges (RF-15, RF-26, RF-29)
    "The ground surface does not truncate the wedges: {reason}":
        "La superficie del terreno no recorta las cuñas: {reason}",
    "The truncation surface does not truncate the wedges: {reason}":
        "La superficie de truncamiento no recorta las cuñas: {reason}",
    "In a vertical shaft the ground surface does not truncate the wedges: the ground is the plane at the roof end":
        "En un pozo vertical la superficie del terreno no recorta las cuñas: el terreno es el plano del techo",
    "A truncation plane at the face removes it entirely": "Un plano de truncamiento en el frente la quita entera",
    "The surfaces could not be cut out of wedge [{number}]: it is given whole":
        "No se pudo recortar la cuña [{number}] por las superficies: se da entera",
})
ES.update({
    # the API (RF-24, RF-28, RF-30)
    "There is no {surface}: add it first": "No hay {surface}: añádela primero",
    "ground surface": "superficie del terreno",
    "truncation surface": "superficie de truncamiento",
    "{path}: the ground surface is an open chain of the drawing, not a closed contour":
        "{path}: la superficie del terreno es una cadena abierta del dibujo, no un contorno cerrado",
    "{path}: give a closed contour or an open chain, not both":
        "{path}: da un contorno cerrado o una cadena abierta, no los dos",
    "{path}: there is no open chain {number}": "{path}: no hay cadena abierta {number}",
    "The drawing has {count} open chains: choose one": "El dibujo tiene {count} cadenas abiertas: elige una",
    # the steps of the history
    "Add ground surface": "Añadir superficie del terreno",
    "Change ground surface": "Cambiar superficie del terreno",
    "Move ground surface": "Mover superficie del terreno",
    "Delete ground surface": "Borrar superficie del terreno",
    "Add truncation surface": "Añadir superficie de truncamiento",
    "Change truncation surface": "Cambiar superficie de truncamiento",
    "Move truncation surface": "Mover superficie de truncamiento",
    "Delete truncation surface": "Borrar superficie de truncamiento",
    "End truncation planes": "Planos de truncamiento de frente",
    "End ground plane": "Plano del terreno en el techo",
})
ES.update({
    # the actions of the menu «Geometry» (RF-1, RF-9, RF-14, RF-17, RF-24)
    "Add Ground Surface": "Añadir superficie del terreno",
    "Draw the ground surface above the section, or type its vertices; it replaces the one there is":
        "Dibuja la superficie del terreno sobre la sección o teclea sus vértices; sustituye a la que haya",
    "Edit Ground Surface...": "Editar superficie del terreno...",
    "Change the vertices of the ground surface in a table": "Cambia los vértices de la superficie del terreno en una tabla",
    "Move Ground Surface": "Mover superficie del terreno",
    "Move the ground surface by two points or a displacement":
        "Mueve la superficie del terreno por dos puntos o un desplazamiento",
    "Delete Ground Surface": "Borrar superficie del terreno",
    "Delete the ground surface (Undo brings it back)": "Borra la superficie del terreno (Deshacer la recupera)",
    "Add Truncation Surface": "Añadir superficie de truncamiento",
    "Draw an open or closed surface that truncates the perimeter wedges; bolts go through it":
        "Dibuja una superficie abierta o cerrada que recorta las cuñas de perímetro; los bulones la atraviesan",
    "Edit Truncation Surface...": "Editar superficie de truncamiento...",
    "Change the vertices of the truncation surface in a table":
        "Cambia los vértices de la superficie de truncamiento en una tabla",
    "Move Truncation Surface": "Mover superficie de truncamiento",
    "Move the truncation surface by two points or a displacement":
        "Mueve la superficie de truncamiento por dos puntos o un desplazamiento",
    "Delete Truncation Surface": "Borrar superficie de truncamiento",
    "Delete the truncation surface (Undo brings it back)": "Borra la superficie de truncamiento (Deshacer la recupera)",
    "End Truncation Planes...": "Planos de truncamiento de frente...",
    "Truncate the end wedges with a plane at a distance from each face":
        "Recorta las cuñas de frente con un plano a una distancia de cada frente",
    "End Ground Plane...": "Plano del terreno en el techo...",
    "The ground as a plane at a distance above the roof face of a vertical shaft":
        "El terreno como un plano a una distancia sobre el frente de techo de un pozo vertical",
    # why an action is grey (B6)
    "In a vertical shaft the ground is a plane at the roof end: use End Ground Plane...":
        "En un pozo vertical el terreno es un plano en el techo: usa Plano del terreno en el techo...",
    "There is no ground surface": "No hay superficie del terreno",
    "There is no truncation surface": "No hay superficie de truncamiento",
    "The end wedges are not computed: turn them on in Project Settings":
        "Las cuñas de frente no se calculan: actívalas en la configuración del proyecto",
    "Only in a vertical shaft: choose it in Project Settings":
        "Solo en un pozo vertical: elígelo en la configuración del proyecto",
    # the drawing commands and what they say
    "Enter a vertex of the ground surface": "Introduce un vértice de la superficie del terreno",
    "Enter a vertex of the truncation surface": "Introduce un vértice de la superficie de truncamiento",
    "The surface was replaced: Ctrl+Z brings back the previous one":
        "Se sustituyó la superficie: Ctrl+Z recupera la anterior",
    "The surface was deleted: Ctrl+Z brings it back": "Se borró la superficie: Ctrl+Z la recupera",
    # the dialogs of the planes
    "End Truncation Planes": "Planos de truncamiento de frente",
    "A plane parallel to the section, at a distance from the face into the rock, truncates the end wedge; bolts "
    "may go through it.": "Un plano paralelo a la sección, a una distancia del frente dentro de la roca, recorta la "
                          "cuña de frente; los bulones pueden atravesarlo.",
    "Near end truncation": "Truncamiento del frente cercano",
    "Far end truncation": "Truncamiento del frente lejano",
    "Distance from the face": "Distancia al frente",
    "End Ground Plane": "Plano del terreno en el techo",
    "The ground as a plane parallel to the section, at a distance above the roof face of the shaft: it truncates "
    "the roof wedge, and the support of the face does not go through it.":
        "El terreno como un plano paralelo a la sección, a una distancia sobre el frente de techo del pozo: recorta "
        "la cuña de techo, y el sostenimiento del frente no lo atraviesa.",
    "Ground plane at the roof end": "Plano del terreno en el techo",
})
ES.update({
    # «Import as» in the DXF dialog (RF-30)
    "Import as": "Importar como",
    "Section": "Sección",
    "Ground surface": "Superficie del terreno",
    "Truncation surface": "Superficie de truncamiento",
    "Polyline {number}: {count} vertices": "Polilínea {number}: {count} vértices",
    "Open polylines": "Polilíneas abiertas",
    "Closed contours and open polylines": "Contornos cerrados y polilíneas abiertas",
    "There is no open polyline to import": "No hay ninguna polilínea abierta que importar",
    "There is nothing to import": "No hay nada que importar",
    "Choose the piece that is the surface": "Elige la pieza que es la superficie",
})
ES.update({
    # the mark of a cut in the panel and the table of the wedges (RF-21)
    "Truncated by {what}": "Recortada por {what}",
    "Truncated By": "Recortada por",
    "the ground surface": "la superficie del terreno",
    "the truncation surface": "la superficie de truncamiento",
    "the near end truncation plane": "el plano de truncamiento del frente cercano",
    "the far end truncation plane": "el plano de truncamiento del frente lejano",
    "the ground plane at the roof end": "el plano del terreno en el techo",
})
