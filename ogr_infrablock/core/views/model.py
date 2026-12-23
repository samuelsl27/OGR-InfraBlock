# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The display options and the annotations of a project (spec 011, RF-19 to RF-21, RF-25; plan, «Opciones de
visualización y anotaciones en el proyecto»).

A registered part of the model, ``views`` (version 11 of the format)::

    {"display": {"excavation_colour": "#9aa5b1", "excavation_opacity": 0.25, "joint_colours": false,
                 "unused_joints": true, "projection": "equal_angle", "end_bolt_size": 100, "grayscale": false},
     "annotations": [{"kind", "view", "points", "text", "style", "decimals", "image", "hidden"}, …],
     "probability": {"values": "all", "size_mode": "extent", "size": 20.0, "outward": true, "fill": false,
                     "hatch": true, "colour": "#1f4fd8"}}

Spec 012, RF-15 (format 12): ``probability``, the options of the probability view.

Nothing of it changes a result: its fingerprint of the model is empty (decision 31), as the units of spec 001. The
points of an annotation are local x, y of the section in metres (the plane of the three 2D views); an image is kept
by its path, absolute and relative to the folder of the project (decision 28). A bad value is refused by its path.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field, replace
from typing import Any

from ogr_infrablock.core.messages import TYPE_NAMES, FieldError, Term
from ogr_infrablock.core.project.sections import (
    expect_bool,
    expect_choice,
    expect_number,
    expect_object,
    expect_text,
)

PROJECTIONS = ("equal_angle", "equal_area")
#: the 2D views an annotation belongs to (decision 27)
VIEWS = ("section", "perimeter", "end")
#: spec 001, decision 63 (R01-11, RF-2): the views of the window a file says it was saved in (``window.view``), those
#: of the selector of the window (spec 011, RF-1) in its order
VIEW_KEYS = ("section", "stereonet", "wedges3d", "multi", "ends", "front_perspective", "perimeter", "end", "axis_plot",
             "probability", "report")
LINES = ("solid", "dash", "dot")
#: kind → (least points, most points; None: no most) (decision 27)
KINDS: dict[str, tuple[int, int | None]] = {
    "text": (1, 1), "line": (2, 2), "arrow": (2, 2), "pencil": (2, None), "polyline": (2, None),
    "polygon": (3, None), "rectangle": (2, 2), "circle": (2, 2), "image": (2, 2), "dimension_length": (2, 2),
    "dimension_x": (2, 2), "dimension_y": (2, 2), "dimension_angle": (3, 3), "axes": (2, 2),
}
#: the name of each kind, a text of the interface (the messages say it); the circle has a key of its own, as «circle»
#: is the word of the command of the section, «círculo» in Spanish, and the kinds say their article (spec 014,
#: decision 37)
KIND_NAMES: dict[str, str] = {
    "text": "text box", "line": "line", "arrow": "arrow", "pencil": "pencil line", "polyline": "polyline",
    "polygon": "polygon", "rectangle": "rectangle", "circle": "circle annotation", "image": "image",
    "dimension_length": "length dimension", "dimension_x": "X dimension", "dimension_y": "Y dimension",
    "dimension_angle": "angle dimension", "axes": "axes",
}
#: the kinds with a fill
FILLED = ("polygon", "rectangle", "circle")
#: the kinds that write a measure
DIMENSIONS = ("dimension_length", "dimension_x", "dimension_y", "dimension_angle")
END_BOLT_SIZE = (50, 200)
#: the most decimals a dimension writes
MAX_DECIMALS = 6


def _at(path: str, key: str) -> str:
    return path + "." + key


def _item(path: str, index: int) -> str:
    return path + "[" + str(index) + "]"


def _colour(data: Any, path: str) -> str:
    text = expect_text(data, path)
    if len(text) != 7 or text[0] != "#" or any(c not in "0123456789abcdefABCDEF" for c in text[1:]):
        raise FieldError("joints.colour", path)
    return text.lower()


def _whole(data: Any, path: str, low: int, high: int) -> int:
    value = expect_number(data, path)
    if value != int(value) or not low <= value <= high:
        raise FieldError("views.whole", path, minimum=str(low), maximum=str(high))
    return int(value)


def _between(data: Any, path: str, low: float, high: float) -> float:
    value = expect_number(data, path)
    if not low <= value <= high:
        raise FieldError("field.between", path, minimum=f"{low:g}", maximum=f"{high:g}")
    return value


@dataclass(frozen=True)
class Display:
    """RF-19: the colour and the opacity of the excavation in 3D, the joint colours on the faces of the wedges, the
    joints that do not form the wedges in the stereonet, its projection, the size of the bolts of the end support
    designer (per cent) and the grayscale of every view."""

    excavation_colour: str = "#9aa5b1"
    excavation_opacity: float = 0.25
    joint_colours: bool = False
    unused_joints: bool = True
    projection: str = "equal_angle"
    end_bolt_size: int = 100
    grayscale: bool = False


DISPLAY_KEYS = ("excavation_colour", "excavation_opacity", "joint_colours", "unused_joints", "projection",
                "end_bolt_size", "grayscale")


def read_display(data: Any, path: str) -> Display:
    data = expect_object(data, path, DISPLAY_KEYS)
    size = _whole(data["end_bolt_size"], _at(path, "end_bolt_size"), *END_BOLT_SIZE)
    return Display(_colour(data["excavation_colour"], _at(path, "excavation_colour")),
                   _between(data["excavation_opacity"], _at(path, "excavation_opacity"), 0.0, 1.0),
                   expect_bool(data["joint_colours"], _at(path, "joint_colours")),
                   expect_bool(data["unused_joints"], _at(path, "unused_joints")),
                   expect_choice(data["projection"], _at(path, "projection"), PROJECTIONS),
                   int(size), expect_bool(data["grayscale"], _at(path, "grayscale")))


def write_display(value: Display) -> dict:
    return {key: getattr(value, key) for key in DISPLAY_KEYS}


@dataclass(frozen=True)
class Style:
    """How an annotation is drawn (RF-21): ``colour`` None is the ink of the theme; ``width`` of its line in pixels;
    the ``line`` style; its ``fill`` and the colour of it; its ``opacity``; and the font of its text."""

    colour: str | None = None
    width: float = 1.5
    line: str = "solid"
    fill: bool = False
    fill_colour: str = "#ffffff"
    opacity: float = 1.0
    font_size: float = 10.0
    bold: bool = False
    italic: bool = False


STYLE_KEYS = ("colour", "width", "line", "fill", "fill_colour", "opacity", "font_size", "bold", "italic")


def read_style(data: Any, path: str) -> Style:
    data = expect_object(data, path, STYLE_KEYS)
    colour = None if data["colour"] is None else _colour(data["colour"], _at(path, "colour"))
    return Style(colour, _between(data["width"], _at(path, "width"), 0.1, 20.0),
                 expect_choice(data["line"], _at(path, "line"), LINES), expect_bool(data["fill"], _at(path, "fill")),
                 _colour(data["fill_colour"], _at(path, "fill_colour")),
                 _between(data["opacity"], _at(path, "opacity"), 0.0, 1.0),
                 _between(data["font_size"], _at(path, "font_size"), 4.0, 96.0),
                 expect_bool(data["bold"], _at(path, "bold")), expect_bool(data["italic"], _at(path, "italic")))


def write_style(value: Style) -> dict:
    return {key: getattr(value, key) for key in STYLE_KEYS}


@dataclass(frozen=True)
class Annotation:
    """A drawing tool on a 2D view (RF-20, RF-21): its ``kind`` (:data:`KINDS`), the ``view`` it belongs to, its
    ``points`` (local x, y in metres), its ``text`` (a text box; a dimension: written instead of its value when
    given), its ``style``, the ``decimals`` of a dimension or of the axes, its ``image`` (``{"path", "relative",
    "angle"}``: decision 71, the degrees, anticlockwise, its two corners are turned) and whether it is ``hidden``."""

    kind: str
    points: tuple[tuple[float, float], ...]
    view: str = "section"
    text: str = ""
    style: Style = field(default_factory=Style)
    decimals: int = 2
    image: dict | None = None
    hidden: bool = False

    def moved(self, dx: float, dy: float) -> "Annotation":
        return replace(self, points=tuple((x + dx, y + dy) for x, y in self.points))


ANNOTATION_KEYS = ("kind", "view", "points", "text", "style", "decimals", "image", "hidden")


def read_points(data: Any, path: str, kind: str) -> tuple[tuple[float, float], ...]:
    """The points of an annotation of ``kind``: as many as it takes, each two finite numbers."""

    if not isinstance(data, list):
        raise FieldError("annotation.points", path, kind=Term(KIND_NAMES[kind]), count=_count_text(kind))
    least, most = KINDS[kind]
    if len(data) < least or (most is not None and len(data) > most):
        raise FieldError("annotation.points", path, kind=Term(KIND_NAMES[kind]), count=_count_text(kind))
    out = []
    for k, point in enumerate(data):
        at = _item(path, k)
        if not isinstance(point, (list, tuple)) or len(point) != 2:
            raise FieldError("section.not_point", at)
        out.append((expect_number(point[0], _item(at, 0)), expect_number(point[1], _item(at, 1))))
    return tuple(out)


def _count_text(kind: str) -> str:
    least, most = KINDS[kind]
    if most is None:
        return f"{least}+"
    return str(least) if least == most else f"{least}–{most}"


def read_annotation(data: Any, path: str) -> Annotation:
    data = expect_object(data, path, ANNOTATION_KEYS)
    kind = expect_choice(data["kind"], _at(path, "kind"), tuple(KINDS))
    decimals = _whole(data["decimals"], _at(path, "decimals"), 0, MAX_DECIMALS)
    image = data["image"]
    if image is not None:
        image = expect_object(image, _at(path, "image"), ("path", "relative", "angle"))
        image = {"path": expect_text(image["path"], _at(_at(path, "image"), "path")),
                 "relative": expect_text(image["relative"], _at(_at(path, "image"), "relative")),
                 "angle": _between(image["angle"], _at(_at(path, "image"), "angle"), -360.0, 360.0)}
    if kind == "image" and image is None:
        raise FieldError("field.missing", _at(path, "image"))
    return Annotation(kind, read_points(data["points"], _at(path, "points"), kind),
                      expect_choice(data["view"], _at(path, "view"), VIEWS), expect_text(data["text"], _at(path, "text")),
                      read_style(data["style"], _at(path, "style")), int(decimals), image,
                      expect_bool(data["hidden"], _at(path, "hidden")))


def write_annotation(value: Annotation) -> dict:
    return {"kind": value.kind, "view": value.view, "points": [list(p) for p in value.points], "text": value.text,
            "style": write_style(value.style), "decimals": value.decimals,
            "image": None if value.image is None else dict(value.image), "hidden": value.hidden}


#: spec 012, RF-15 (decision 23): which values the probability view writes, and how the size of its largest bar is given
PROBABILITY_VALUES = ("all", "min_max", "none")
SIZE_MODES = ("extent", "model")


@dataclass(frozen=True)
class ProbabilityDisplay:
    """Spec 012, RF-15: the options of the probability view: the ``values`` written; the size of the largest bar, a
    per cent of the extent of the section (``extent``) or a length in the model (``model``, m); drawn ``outward`` or
    into the excavation; filled, hatched and its colour."""

    values: str = "all"
    size_mode: str = "extent"
    size: float = 20.0
    outward: bool = True
    fill: bool = False
    hatch: bool = True
    colour: str = "#1f4fd8"


PROBABILITY_KEYS = ("values", "size_mode", "size", "outward", "fill", "hatch", "colour")


def read_probability(data: Any, path: str) -> ProbabilityDisplay:
    data = expect_object(data, path, PROBABILITY_KEYS)
    size = expect_number(data["size"], _at(path, "size"))
    if size <= 0.0:
        raise FieldError("field.positive", _at(path, "size"))
    return ProbabilityDisplay(expect_choice(data["values"], _at(path, "values"), PROBABILITY_VALUES),
                              expect_choice(data["size_mode"], _at(path, "size_mode"), SIZE_MODES), size,
                              expect_bool(data["outward"], _at(path, "outward")),
                              expect_bool(data["fill"], _at(path, "fill")),
                              expect_bool(data["hatch"], _at(path, "hatch")),
                              _colour(data["colour"], _at(path, "colour")))


def write_probability(value: ProbabilityDisplay) -> dict:
    return {key: getattr(value, key) for key in PROBABILITY_KEYS}


@dataclass(frozen=True)
class Views:
    display: Display = field(default_factory=Display)
    annotations: tuple[Annotation, ...] = ()
    probability: ProbabilityDisplay = field(default_factory=ProbabilityDisplay)


class ViewsPart:
    """The display options and the annotations as a registered part of the model (version 11 of the format). An older
    file takes the default: the options of the program and no annotation (RF-25)."""

    key = "views"
    since = 11

    def default(self) -> Views:
        return Views()

    def read(self, data: Any, path: str) -> Views:
        data = expect_object(data, path, ("display", "annotations", "probability"))
        where = _at(path, "annotations")
        items = data["annotations"]
        if not isinstance(items, list):
            raise FieldError("field.type", where, expected=Term(TYPE_NAMES[list]),
                         found=Term(TYPE_NAMES.get(type(items), type(items).__name__)))
        return Views(read_display(data["display"], _at(path, "display")),
                     tuple(read_annotation(item, _item(where, k)) for k, item in enumerate(items)),
                     read_probability(data["probability"], _at(path, "probability")))

    @staticmethod
    def write(value: Views) -> dict:
        return {"display": write_display(value.display),
                "annotations": [write_annotation(a) for a in value.annotations],
                "probability": write_probability(value.probability)}

    def fingerprint_data(self, value: Views) -> dict:
        return {}  # decision 31: nothing of it changes a result


VIEWS_PART = ViewsPart()


# ------------------------------------------------------------ what an annotation measures (RF-18, RF-20)


def length_of(points) -> float:
    """The length of a polyline (m)."""

    return sum(math.dist(points[k], points[k + 1]) for k in range(len(points) - 1))


def dimension_value(annotation: Annotation) -> float:
    """The value a dimension writes: the length AB, |Δx|, |Δy| (m), or the angle ABC at B (degrees)."""

    p = annotation.points
    if annotation.kind == "dimension_length":
        return math.dist(p[0], p[1])
    if annotation.kind == "dimension_x":
        return abs(p[1][0] - p[0][0])
    if annotation.kind == "dimension_y":
        return abs(p[1][1] - p[0][1])
    if annotation.kind == "dimension_angle":
        u = (p[0][0] - p[1][0], p[0][1] - p[1][1])
        v = (p[2][0] - p[1][0], p[2][1] - p[1][1])
        nu, nv = math.hypot(*u), math.hypot(*v)
        if nu == 0.0 or nv == 0.0:
            return 0.0
        cosine = max(-1.0, min(1.0, (u[0] * v[0] + u[1] * v[1]) / (nu * nv)))
        return math.degrees(math.acos(cosine))
    raise ValueError(f"{annotation.kind} is not a dimension")
