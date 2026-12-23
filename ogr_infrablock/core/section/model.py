# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The section as a value of the project model and its check (spec 002, RF-18 to RF-22, RF-34;
plan, «Forma canónica al aceptar» and «Comprobar es una función que devuelve el motivo»).

:func:`check` takes the vertices as given (from the mouse, a table, a DXF, a template or the API)
and gives the section in canonical form — repeated consecutive vertices removed, anticlockwise,
starting at the vertex of least (X, Y) — with the notes it was accepted with, or the reason it is
refused and, for a section that crosses itself, the points where it does. :func:`section_of` is the
same for whoever puts a section: it raises :class:`SectionError` instead.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Sequence

from ogr_infrablock.core.messages import FieldError, ProjectError, Said, say
from ogr_infrablock.core.section import geometry

Point = geometry.Point

#: above this many vertices the section is accepted with a note (the owner's decision of 2026-12-08)
MANY_VERTICES = 400
#: above this many vertices the section is refused (the owner's decision of 2026-12-08)
MAX_VERTICES = 2000
#: two consecutive vertices closer than this fraction of the diagonal are the same vertex (RF-34)
REPEATED_TOL = 1e-9
#: an area below this fraction of the square of the diagonal is no area (RF-18)
AREA_TOL = 1e-12
#: RF-21: the larger coordinate of the centroid more than this many times the smaller (or the size)
FAR_RATIO = 1e4
#: R01-01: the revision of the search of the face of an end wedge, in the fingerprint of a section that is not convex
END_FACE_SEARCH = 2
#: R01-03 (spec 005, decision 17): the revision of the measure of the wedges (their thin parts measured with a finer
#: tolerance, the trace of a joint on the contour), in the fingerprint of every section: results kept before it no longer
#: belong to the model (spec 001, RF-12); which projects it changes cannot be known without computing them
WEDGE_MEASURE = 2
#: R01-06 (spec 005, decision 20; spec 010, decision 32): the revision of where a wedge is when it fits as large in several
#: places (the middle of its range), in the fingerprint of every section: results kept before it no longer belong to the
#: model (spec 001, RF-12); which projects it changes cannot be known without computing them
WEDGE_POSITION = 1
#: R01-37 (spec 005, decision 25): the revision of the apex angle of a wedge, which the minimum wedge size compares, in the
#: fingerprint of every section: results kept before it no longer belong to the model (spec 001, RF-12)
WEDGE_APEX_ANGLE = 1
#: R01-15 (spec 005, decision 26): the revision of how a wedge fails and of its normal forces with a passive support, in the
#: fingerprint of every section: results kept before it no longer belong to the model (spec 001, RF-12)
WEDGE_FAILURE = 1


@dataclass(frozen=True)
class Section:
    """The section of the excavation in canonical form: vertex n (from 1) is ``vertices[n - 1]`` and
    segment n runs from vertex n to vertex n + 1, the last back to the first (RF-22). Metres."""

    vertices: tuple[Point, ...]

    @property
    def count(self) -> int:
        return len(self.vertices)

    @property
    def area(self) -> float:
        return geometry.area(self.vertices)

    @property
    def perimeter(self) -> float:
        return geometry.perimeter(self.vertices)

    def segment(self, number: int) -> tuple[Point, Point]:
        """Segment ``number``, from 1 (RF-22)."""

        if not 1 <= number <= self.count:
            raise IndexError(f"no segment {number}")
        return geometry.segments(self.vertices)[number - 1]


@dataclass(frozen=True)
class Checked:
    """What :func:`check` found: the ``section`` (None when refused), the reason it was refused
    (``said``), the ``notes`` it was accepted with and the ``crossings`` (points where it crosses or
    touches itself)."""

    section: Section | None
    said: Said | None = None
    notes: tuple[Said, ...] = ()
    crossings: tuple[Point, ...] = ()


class SectionError(ProjectError):
    """A section that cannot be put: its reason and, if it crosses itself, where (RF-19)."""

    def __init__(self, said: Said, crossings: Sequence[Point] = ()) -> None:
        super().__init__(said)
        self.crossings = tuple(crossings)


def points_of(vertices: Any, path: str = "vertices") -> list[Point]:
    """The vertices as pairs of finite floats, or a :class:`FieldError` that names the first that is
    not (``vertices[2]``)."""

    if isinstance(vertices, (str, bytes)) or not hasattr(vertices, "__iter__"):
        raise FieldError("section.not_point", path)
    points = []
    for index, vertex in enumerate(vertices):
        where = f"{path}[{index}]"
        if isinstance(vertex, (str, bytes)) or not hasattr(vertex, "__len__") or len(vertex) != 2:
            raise FieldError("section.not_point", where)
        pair = []
        for value in vertex:
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                raise FieldError("section.not_point", where)
            pair.append(float(value))
        points.append((pair[0], pair[1]))
    return points


def _without_repeats(points: list[Point]) -> tuple[list[Point], int]:
    """The vertices without the consecutive ones that repeat the previous (and the last when it
    repeats the first), and how many went."""

    if len(points) < 2:
        return points, 0
    tol = REPEATED_TOL * geometry.diagonal(points)
    kept = [points[0]]
    for p in points[1:]:
        if math.hypot(p[0] - kept[-1][0], p[1] - kept[-1][1]) > tol:
            kept.append(p)
    while len(kept) > 1 and math.hypot(kept[-1][0] - kept[0][0], kept[-1][1] - kept[0][1]) <= tol:
        kept.pop()
    return kept, len(points) - len(kept)


def _on_a_line(points: list[Point], tol: float) -> bool:
    """Whether every vertex is within ``tol`` of the line through the first and the one farthest
    from it."""

    x0, y0 = points[0]
    far = max(points, key=lambda p: math.hypot(p[0] - x0, p[1] - y0))
    dx, dy = far[0] - x0, far[1] - y0
    length = math.hypot(dx, dy)
    if length == 0.0:
        return True
    return all(abs(dx * (y - y0) - dy * (x - x0)) / length <= tol for x, y in points)


def check(vertices: Any) -> Checked:
    """The section the vertices give, or why not (RF-18–RF-22, RF-34). Vertices that are not pairs
    of finite numbers raise :class:`FieldError` (an error of whoever gives them, not of the shape)."""

    points, repeated = _without_repeats(points_of(vertices))
    notes: list[Said] = []
    if repeated:
        notes.append(say("section.repeated", count=repeated))
    if len(points) < 3:
        return Checked(None, say("section.too_few", count=len(points)))
    if len(points) > MAX_VERTICES:
        return Checked(None, say("section.too_many", count=len(points), limit=MAX_VERTICES))
    size = geometry.diagonal(points)
    flat = geometry.area(points) <= AREA_TOL * size * size
    # vertices on one line have no area before they cross: said so, not as a crossing
    if flat and _on_a_line(points, REPEATED_TOL * size):
        return Checked(None, say("section.no_area"))
    crossings = geometry.crossings(points)
    if crossings:
        first, second, _ = crossings[0]
        return Checked(None, say("section.crosses", first=first + 1, second=second + 1),
                       crossings=tuple(dict.fromkeys(point for _, _, point in crossings)))
    if flat:
        return Checked(None, say("section.no_area"))
    if len(points) > MANY_VERTICES:
        notes.append(say("section.many", count=len(points), limit=MANY_VERTICES))
    cx, cy = geometry.centroid(points)
    big, small = max(abs(cx), abs(cy)), min(abs(cx), abs(cy))
    if big > FAR_RATIO * max(small, size):
        notes.append(say("section.far"))
    return Checked(Section(geometry.canonical(points)), notes=tuple(notes))


def section_of(vertices: Any) -> Section:
    """The section the vertices give, or :class:`SectionError` with the reason and the crossings."""

    checked = check(vertices)
    if checked.section is None:
        raise SectionError(checked.said, checked.crossings)
    return checked.section


# ------------------------------------------------------------ the part of the project model (T6: RF-32, RF-37)


class SectionPart:
    """The section as a registered part of the project model (spec 001, plan «El modelo es un
    valor inmutable … de secciones registradas»): ``{"vertices": [[x, y], …]}`` in metres and in
    canonical form, or ``null`` when the project has no section (RF-15, RF-37). It appeared in
    version 2 of the format; a file of version 1 takes the default section (RF-32)."""

    key = "section"
    since = 2

    def default(self) -> Section:
        from ogr_infrablock.core.section.templates import default_section

        return default_section()

    def read(self, data: Any, path: str) -> Section | None:
        from ogr_infrablock.core.project.sections import expect_object

        if data is None:
            return None
        data = expect_object(data, path, ("vertices",))
        where = f"{path}.vertices"
        if not isinstance(data["vertices"], list):
            raise FieldError("section.not_point", where)
        checked = check(points_of(data["vertices"], where))
        if checked.section is None:
            raise FieldError("section.invalid", where, reason=checked.said)
        return checked.section

    def write(self, value: Section | None) -> Any:
        if value is None:
            return None
        return {"vertices": [[x, y] for x, y in value.vertices]}

    def fingerprint_data(self, value: Section | None) -> Any:
        data = self.write(value)
        if value is not None:
            data["wedge_measure"] = WEDGE_MEASURE  # R01-03 (spec 005, decision 17)
            data["wedge_position"] = WEDGE_POSITION  # R01-06 (spec 005, decision 20)
            data["wedge_apex_angle"] = WEDGE_APEX_ANGLE  # R01-37 (spec 005, decision 25)
            data["wedge_failure"] = WEDGE_FAILURE  # R01-15 (spec 005, decision 26)
        if value is not None and not geometry.is_convex(value.vertices):
            # R01-01 of the first review (spec 005, decision 14): the face of an end wedge in a section that is not
            # convex is searched again; results kept before it no longer belong to the model (spec 001, RF-12). A
            # convex section keeps its fingerprint
            data["end_face_search"] = END_FACE_SEARCH
        return data


SECTION = SectionPart()
