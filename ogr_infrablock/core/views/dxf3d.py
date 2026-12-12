# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The 3D scene in a DXF (spec 014, RF-12, RF-13; decisions 19 to 21; plan, «DXF 3D propio»).

A DXF R12 (AC1009) in text form, as the 2D DXF of spec 002 (the DXF reference of its format, public since release
12): a table of layers, each with its colour of the AutoCAD Colour Index (ACI), and in the entities each face of the
scene as triangles ``3DFACE`` (fanned from its first vertex, as the 3D view fans it: the faces of the scene are convex
or can be fanned so) and each bolt as a ``LINE``. In metres (``$INSUNITS`` 6), with all the figures of a float so a
file read back gives the same vertices.

Coordinates: the global ones of the scene (x East, y North, z up) or the local ones (spec 003, RF-2: the section in
the plane XY, the axis along Z): a local point is the frame times the global one, the origin being the same (spec 003,
RF-3).
"""

from __future__ import annotations

from dataclasses import dataclass, field
import numpy as np

#: the colours of the AutoCAD Colour Index the layers take: the nearest to a colour of the views
ACI = {1: (255, 0, 0), 2: (255, 255, 0), 3: (0, 255, 0), 4: (0, 255, 255), 5: (0, 0, 255), 6: (255, 0, 255),
       7: (255, 255, 255), 8: (128, 128, 128), 9: (192, 192, 192), 30: (255, 127, 0), 140: (0, 127, 255)}
#: the colour of a layer whose colour is not given: a wedge by its number, round and round
WEDGE_ACI = (1, 30, 2, 3, 4, 140, 5, 6)


def aci(colour: str | None, default: int = 7) -> int:
    """The index of the AutoCAD Colour Index nearest to ``colour`` («#rrggbb»), or ``default``."""

    if not colour or not colour.startswith("#") or len(colour) != 7:
        return default
    rgb = np.array([int(colour[i:i + 2], 16) for i in (1, 3, 5)], dtype=float)
    return min(ACI, key=lambda k: float(np.sum((np.array(ACI[k], dtype=float) - rgb) ** 2)))


@dataclass
class Layer:
    """A layer: its ``name`` (fixed ASCII, decision 21), its ACI ``colour``, its ``faces`` (each a polygon (K, 3) in
    global coordinates) and its ``lines`` ((start, stop) each)."""

    name: str
    colour: int = 7
    faces: list = field(default_factory=list)
    lines: list = field(default_factory=list)


def layer_name(text: str) -> str:
    """A name of the interface as a layer name: upper case ASCII letters, digits and «_» (decision 21)."""

    out = "".join(c if c.isascii() and c.isalnum() else "_" for c in text.upper())
    while "__" in out:
        out = out.replace("__", "_")
    return out.strip("_") or "LAYER"


def _group(code: int, value) -> str:
    return f"{code:>3}\n{value}\n"


def _number(value: float) -> str:
    value = float(value)
    return repr(0.0 if value == 0.0 else value)


def triangles(polygon: np.ndarray) -> list[np.ndarray]:
    """A polygon fanned from its first vertex (the 3D view of OGR-CoreBlock fans its faces so)."""

    polygon = np.asarray(polygon, dtype=float)
    return [np.array([polygon[0], polygon[i], polygon[i + 1]]) for i in range(1, len(polygon) - 1)]


def write_dxf3d(layers: list[Layer], frame: np.ndarray | None = None) -> str:
    """The DXF of ``layers``; with ``frame`` (rows X, Y, Z of the local axes in the global ones), in local
    coordinates."""

    def place(points: np.ndarray) -> np.ndarray:
        points = np.asarray(points, dtype=float).reshape(-1, 3)
        return points if frame is None else points @ np.asarray(frame, dtype=float).T

    out = [_group(0, "SECTION"), _group(2, "HEADER"), _group(9, "$ACADVER"), _group(1, "AC1009"),
           _group(9, "$INSUNITS"), _group(70, 6), _group(0, "ENDSEC"),
           _group(0, "SECTION"), _group(2, "TABLES"),
           _group(0, "TABLE"), _group(2, "LTYPE"), _group(70, 1),
           _group(0, "LTYPE"), _group(2, "CONTINUOUS"), _group(70, 0), _group(3, "Solid line"), _group(72, 65),
           _group(73, 0), _group(40, 0.0), _group(0, "ENDTAB"),
           _group(0, "TABLE"), _group(2, "LAYER"), _group(70, len(layers))]
    for layer in layers:
        out += [_group(0, "LAYER"), _group(2, layer.name), _group(70, 0), _group(62, layer.colour),
                _group(6, "CONTINUOUS")]
    out += [_group(0, "ENDTAB"), _group(0, "ENDSEC"), _group(0, "SECTION"), _group(2, "ENTITIES")]
    for layer in layers:
        for polygon in layer.faces:
            for triangle in triangles(place(polygon)):
                corners = [triangle[0], triangle[1], triangle[2], triangle[2]]
                out += [_group(0, "3DFACE"), _group(8, layer.name)]
                for k, point in enumerate(corners):
                    out += [_group(10 + k, _number(point[0])), _group(20 + k, _number(point[1])),
                            _group(30 + k, _number(point[2]))]
        for start, stop in layer.lines:
            a, b = place(np.array([start, stop]))
            out += [_group(0, "LINE"), _group(8, layer.name), _group(10, _number(a[0])), _group(20, _number(a[1])),
                    _group(30, _number(a[2])), _group(11, _number(b[0])), _group(21, _number(b[1])),
                    _group(31, _number(b[2]))]
    out += [_group(0, "ENDSEC"), _group(0, "EOF")]
    return "".join(out)


def scene_layers(scene, wedges: set[int], bolts, colours: dict | None = None) -> list[Layer]:
    """The layers of ``scene`` (``core.views.scene.Scene3D``): the excavation, its surfaces, the wedges whose numbers
    are in ``wedges`` and the ``bolts`` given (``BoltSegment`` each), those that act on a wedge in a layer of that
    wedge (decision 21). ``colours``: the colour of each wedge by its number (the views')."""

    colours = colours or {}
    layers: list[Layer] = []
    if scene.excavation is not None:
        vertices, faces = scene.excavation
        layers.append(Layer("EXCAVATION", 8, [np.asarray(vertices)[list(f)] for f in faces]))
    for key, vertices, faces in scene.surfaces:
        name = "GROUND_SURFACE" if key == "ground" else "TRUNCATION_SURFACE"
        layers.append(Layer(name, 3 if key == "ground" else 4, [np.asarray(vertices)[list(f)] for f in faces]))
    for wedge in scene.wedges:
        if wedge.number not in wedges or not wedge.drawable:
            continue
        name = f"WEDGE_{wedge.number}_{layer_name(wedge.data.get('name', ''))}"
        colour = aci(colours.get(wedge.number), WEDGE_ACI[(wedge.number - 1) % len(WEDGE_ACI)])
        layers.append(Layer(name, colour, [wedge.vertices[list(f)] for f in wedge.faces]))
    free = Layer("BOLTS", 5)
    tied: dict[int, Layer] = {}
    for bolt in bolts:
        if bolt.wedge is None:
            free.lines.append((bolt.start, bolt.stop))
        else:
            tied.setdefault(bolt.wedge, Layer(f"BOLTS_{bolt.wedge}", 5)).lines.append((bolt.start, bolt.stop))
    if free.lines:
        layers.append(free)
    layers += [tied[n] for n in sorted(tied)]
    return layers
