# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The Spanish of the field stress (spec 008)."""

from __future__ import annotations

ES: dict[str, str] = {
    # the data of the model (RF-5, RF-9, RF-12)
    "{path}: must be a whole number from {minimum} to {maximum}":
        "{path}: debe ser un número entero de {minimum} a {maximum}",
    "{path}: σ2 cannot be greater than σ1": "{path}: σ2 no puede ser mayor que σ1",
    "{path}: σ3 cannot be greater than σ2": "{path}: σ3 no puede ser mayor que σ2",
    "{path}: the lines of σ1 and σ3 must be perpendicular: they make {angle}°":
        "{path}: las direcciones de σ1 y σ3 deben ser perpendiculares: forman {angle}°",
    "{path}: the minor horizontal stress ratio cannot be greater than the major one":
        "{path}: la razón de la tensión horizontal menor no puede ser mayor que la de la mayor",
    # the types of field (RF-3)
    "Gravitational": "Gravitacional",
    # what the field stress does to the wedges (RF-7, RF-17, RF-22, RF-23)
    "The field stress does not act on the end wedges: the stress analysis is that of the section, as if the "
    "excavation were infinitely long":
        "Las tensiones in situ no actúan sobre las cuñas de frente: el cálculo de tensiones es el de la sección, como "
        "si la excavación fuera infinitamente larga",
    "The required support pressure is computed without the field stress":
        "La presión de sostenimiento necesaria se calcula sin las tensiones in situ",
    "Only the stressed factor of safety is given: the required support pressure is the larger of that without the "
    "field stress and that which brings the stressed factor of safety to the design one":
        "Se da solo el FS con tensiones: la presión de sostenimiento necesaria es la mayor de la de sin tensiones in situ "
        "y la que lleva el FS con tensiones al de diseño",
    "The required support pressure of wedges {wedges} is that with the field stress: the stresses do not clamp a "
    "wedge harder as the pressure grows, so the pressure holds their push by itself":
        "La presión de sostenimiento necesaria de las cuñas {wedges} es la de con tensiones in situ: las tensiones no "
        "aprietan más la cuña al crecer la presión, así que la presión sujeta por sí sola su empuje",
    "Wedges with more than {percent} % of their joint area open in tension: {wedges}. Their factor of safety with field "
    "stress may be too high, because the tension that is released is not passed on to the rest of the joints":
        "Cuñas con más del {percent} % del área de sus juntas abierta por tracción: {wedges}. Su FS con tensiones puede "
        "ser demasiado alto, porque la tracción que se suelta no se reparte al resto de las juntas",
    "Wedges to design with the factor of safety without field stress, which is lower: {wedges}":
        "Cuñas que conviene diseñar con el FS sin tensiones, que es menor: {wedges}",
    "The axis plunges {plunge}°: the depth of the gravitational field stress is taken in the section as in a "
    "horizontal excavation; its change along the axis is not represented":
        "El eje tiene {plunge}° de inmersión: la profundidad del campo gravitacional se toma en la sección como en una "
        "excavación horizontal; su variación a lo largo del eje no se representa",
    "The gravitational field stress does not apply to a vertical shaft, whose section gives no depth: the wedges "
    "have no field stress":
        "El campo gravitacional no vale en un pozo vertical, cuya sección no da profundidad: las cuñas no llevan "
        "tensiones in situ",
    "The ground is nearer the section than its size: the stress analysis, that of an infinite medium, does not "
    "represent the ground surface":
        "El terreno está más cerca de la sección que su tamaño: el cálculo de tensiones, de un medio infinito, no "
        "representa la superficie del terreno",
    "The excavation is less than three times as long as it is wide: the end effects, which are not computed, change "
    "the stresses around it":
        "La excavación es menos de tres veces más larga que ancha: los efectos de los frentes, que no se calculan, "
        "cambian las tensiones a su alrededor",
    "The section has {segments} segments, more than the {elements} elements asked: the stress analysis uses one per "
    "segment":
        "La sección tiene {segments} segmentos, más que los {elements} elementos pedidos: el cálculo de tensiones usa "
        "uno por segmento",
    # the stresses through the API (RF-24)
    "The project does not use the field stress: tick «Use stresses in analysis» in «Field Stress»":
        "El proyecto no usa las tensiones in situ: marca «Usar tensiones en el análisis» en «Tensiones in situ»",
    "There is no perimeter wedge [{number}]: the field stress acts only on the perimeter wedges":
        "No hay cuña de perímetro [{number}]: las tensiones in situ solo actúan sobre las cuñas de perímetro",
    "There is no section: the stresses around it cannot be computed":
        "No hay sección: no se pueden calcular las tensiones a su alrededor",
    # the step of the history (RF-24)
    "Field stress": "Tensiones in situ",
    # the warning and the dialog «Field Stress» (RF-1 to RF-6, RF-9, RF-16, RF-22)
    "Field Stress...": "Tensiones in situ...",
    "The stresses around the excavation that clamp the wedges: their field and their analysis":
        "Las tensiones alrededor de la excavación que sujetan las cuñas: su campo y su cálculo",
    "Field Stress": "Tensiones in situ",
    "The field stress clamps the wedge in its socket: it can only raise its factor of safety. Do not use it for the "
    "long-term factor of safety: any movement of the wedge loses the effect of the stress.":
        "Las tensiones in situ sujetan la cuña en su hueco: solo pueden aumentar su factor de seguridad. No las uses "
        "para el factor de seguridad a largo plazo: cualquier movimiento de la cuña pierde el efecto de las tensiones.",
    "Do not show this warning again": "No volver a mostrar este aviso",
    "Use stresses in analysis": "Usar tensiones en el análisis",
    "Without it the wedges carry only their weight and the forces applied":
        "Sin ella las cuñas solo llevan su peso y las fuerzas aplicadas",
    "Not in a vertical shaft: its section is horizontal and gives no depth":
        "No en un pozo vertical: su sección es horizontal y no da profundidad",
    "Field stress type": "Tipo de campo",
    "Constant field (compression +)": "Campo constante (compresión +)",
    "σ{n} magnitude": "Magnitud de σ{n}",
    "σ{n} trend": "Dirección (trend) de σ{n}",
    "σ{n} plunge": "Inmersión (plunge) de σ{n}",
    "σ2 is perpendicular to σ1 and σ3": "σ2 es perpendicular a σ1 y σ3",
    "Gravitational field": "Campo gravitacional",
    "The ground surface is the ground: its height at each X is taken":
        "La superficie del terreno es el terreno: se toma su altura en cada X",
    "Ground surface elevation (Y)": "Cota del terreno (Y)",
    "Trend of the major horizontal stress": "Dirección de la tensión horizontal mayor",
    "Major horizontal stress ratio σH/σv": "Razón de la tensión horizontal mayor σH/σv",
    "Minor horizontal stress ratio σh/σv": "Razón de la tensión horizontal menor σh/σv",
    "σv is the unit weight of the rock ({weight}, Input Data) by the depth below the ground; one principal stress is "
    "vertical":
        "σv es el peso específico de la roca ({weight}, Datos de entrada) por la profundidad bajo el terreno; una "
        "tensión principal es vertical",
    "Advanced": "Avanzado",
    "Rock mass Poisson's ratio": "Coeficiente de Poisson del macizo",
    "Boundary elements of the section, shared by length: more is closer and slower":
        "Elementos de contorno de la sección, repartidos por longitud: más es más preciso y más lento",
    "Number of boundary elements": "Número de elementos de contorno",
    "Triangles of each joint face, each sampled at its centroid":
        "Triángulos de cada cara de junta, cada uno muestreado en su centroide",
    "Number of joint sample points": "Número de puntos de muestreo por junta",
    "Report only the stressed factor of safety": "Dar solo el FS con tensiones",
    "Give the factor of safety with stresses even where it is lower than without them (not for design)":
        "Dar el factor de seguridad con tensiones aunque sea menor que sin ellas (no para el diseño)",
    "Used only with the constant field": "Solo se usa con el campo constante",
    "Used only with the gravitational field": "Solo se usa con el campo gravitacional",
    # the marks (RF-18)
    "FS with field stress": "FS con tensiones in situ",
    "The factors of safety of the perimeter wedges include the field stress, which can only raise them: not for the "
    "long term":
        "Los factores de seguridad de las cuñas de perímetro incluyen las tensiones in situ, que solo pueden "
        "aumentarlos: no para el largo plazo",
    "No field stress: end wedge": "Sin tensiones in situ: cuña de frente",
    "Field stress: FS {with_stress} with it, {without} without it":
        "Tensiones in situ: FS {with_stress} con ellas, {without} sin ellas",
    # the part of the joints that opens (RF-25, RF-26)
    "Open Joint Area": "Área de junta abierta",
    "{percent} % of its joint area opens in tension: its factor of safety with field stress may be too high.":
        "Se abre por tracción el {percent} % del área de sus juntas: su FS con tensiones puede ser demasiado alto.",
    "{percent} % of its joint area opens in tension: its factor of safety with field stress may be too high. Design with "
    "the one without field stress, {fs}.":
        "Se abre por tracción el {percent} % del área de sus juntas: su FS con tensiones puede ser demasiado alto. Diseña "
        "con el FS sin tensiones, {fs}.",
    "{percent} %: FS may be too high": "{percent} %: el FS puede ser demasiado alto",
    "{percent} %: FS may be too high; design with {fs}":
        "{percent} %: el FS puede ser demasiado alto; diseña con {fs}",
    "Not applied: end wedge": "No se aplican: cuña de frente",
    "FS {with_stress} with it, {without} without it": "FS {with_stress} con ellas, {without} sin ellas",
}
