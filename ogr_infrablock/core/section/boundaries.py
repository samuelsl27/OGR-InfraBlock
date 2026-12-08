# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The ground surface, the truncation surface and the planes that bound the wedges, as values of the
project model, and the check of a surface (spec 006, RF-1, RF-4, RF-5, RF-8, RF-9, RF-14, RF-17, RF-27,
RF-31; plan, «Una parte nueva del modelo» and «Comprobar una superficie es una función que devuelve el
motivo»).

A surface is a polyline in the local coordinates X, Y of the section (metres), extruded along the axis
as the section is (RF-2): the ground surface is open and above the section (Y up); the truncation surface
is open or closed. :func:`check_surface` takes the vertices as given (the mouse, a table, a DXF, the API)
and gives the surface, or why it is refused and the points to mark, with the notes it is accepted with —
the same reasons, whoever puts it, and the calculation asks it again with the section of the moment
(RF-26).

As in ``geometry``, every product is made relative to the centre of the box of the points and every
tolerance is relative to its diagonal.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Sequence

import numpy as np

from ogr_infrablock.core.messages import FieldError, ProjectError, Said, say
from ogr_infrablock.core.section import geometry
from ogr_infrablock.core.section.model import points_of

Point = geometry.Point

#: the two kinds of surface (the keys of the API and of the file)
GROUND = "ground"
TRUNCATION = "truncation"
KINDS = (GROUND, TRUNCATION)
#: as many vertices as a section may have (spec 002)
MAX_VERTICES = 2000
#: two points closer than this fraction of the diagonal are the same point (a contact)
CONTACT_TOL = 1e-9


@dataclass(frozen=True)
class Surface:
    """A surface: its ``vertices`` in order (vertex n, from 1, is ``vertices[n - 1]``; segment n joins
    vertex n to n + 1 and, when ``closed``, the last to the first). Metres."""

    vertices: tuple[Point, ...]
    closed: bool = False

    @property
    def count(self) -> int:
        return len(self.vertices)

    def moved(self, dx: float, dy: float) -> "Surface":
        return Surface(tuple((x + dx, y + dy) for x, y in self.vertices), self.closed)


@dataclass(frozen=True)
class Checked:
    """What :func:`check_surface` found: the ``surface`` (None when refused), why it was refused
    (``said``), the ``notes`` it was accepted with and the points to mark (``crossings``)."""

    surface: Surface | None
    said: Said | None = None
    notes: tuple[Said, ...] = ()
    crossings: tuple[Point, ...] = ()


# ------------------------------------------------------------ plane geometry


def _without_repeats(points: list[Point], closed: bool) -> tuple[list[Point], int]:
    if len(points) < 2:
        return points, 0
    tol = CONTACT_TOL * geometry.diagonal(points)
    kept = [points[0]]
    for p in points[1:]:
        if math.hypot(p[0] - kept[-1][0], p[1] - kept[-1][1]) > tol:
            kept.append(p)
    if closed:
        while len(kept) > 1 and math.hypot(kept[-1][0] - kept[0][0], kept[-1][1] - kept[0][1]) <= tol:
            kept.pop()
    return kept, len(points) - len(kept)


def _segments(points: np.ndarray, closed: bool) -> tuple[np.ndarray, np.ndarray]:
    """The starts and ends of the segments of a polyline."""

    if closed:
        return points, np.roll(points, -1, axis=0)
    return points[:-1], points[1:]


def _meet(a: np.ndarray, b: np.ndarray, c: np.ndarray, d: np.ndarray, eps: float) -> tuple[np.ndarray, np.ndarray]:
    """Whether the segment ab meets each segment cd (crossing, or an end of one within ``eps`` of the
    other), and a point where it does."""

    e = b - a
    f = d - c
    d1 = f[:, 0] * (a[1] - c[:, 1]) - f[:, 1] * (a[0] - c[:, 0])
    d2 = f[:, 0] * (b[1] - c[:, 1]) - f[:, 1] * (b[0] - c[:, 0])
    d3 = e[0] * (c[:, 1] - a[1]) - e[1] * (c[:, 0] - a[0])
    d4 = e[0] * (d[:, 1] - a[1]) - e[1] * (d[:, 0] - a[0])
    proper = (((d1 > 0) & (d2 < 0)) | ((d1 < 0) & (d2 > 0))) & (((d3 > 0) & (d4 < 0)) | ((d3 < 0) & (d4 > 0)))
    with np.errstate(invalid="ignore", divide="ignore"):
        t = np.where(proper, d1 / (d1 - d2), 0.0)
    points = a + t[:, None] * e
    full = np.ones(len(c))
    near = []
    for p, q0, q1 in ((c, a * full[:, None], b * full[:, None]), (d, a * full[:, None], b * full[:, None]),
                      (a * full[:, None], c, d), (b * full[:, None], c, d)):
        dist, _, _ = geometry._point_segment(p[:, 0], p[:, 1], q0[:, 0], q0[:, 1], q1[:, 0], q1[:, 1])
        near.append((dist, p))
    touch = np.zeros(len(c), dtype=bool)
    for dist, p in near:
        hit = (dist <= eps) & ~touch & ~proper
        points[hit] = p[hit]
        touch |= dist <= eps
    return proper | touch, points


def _self_crossings(points: np.ndarray, closed: bool, eps: float) -> list[tuple[int, int, np.ndarray]]:
    """Where the polyline meets itself: segments i < j (from 0) that are not neighbours and meet, or
    neighbours that turn back on each other."""

    if closed:
        return [(i, j, np.array(p)) for i, j, p in geometry.crossings([tuple(p) for p in points])]
    starts, ends = _segments(points, False)
    m = len(starts)
    found = []
    for k in range(m - 1):  # a spike: segment k + 1 turns back over segment k
        u, v = starts[k] - ends[k], ends[k + 1] - starts[k + 1]
        lu, lv = float(np.hypot(*u)), float(np.hypot(*v))
        if lu and lv and abs(float(u[0] * v[1] - u[1] * v[0])) / (lu * lv) * min(lu, lv) <= eps \
                and float(u @ v) > 0.0:
            found.append((k, k + 1, ends[k]))
    for i in range(m - 2):
        js = np.arange(i + 2, m)
        meet, where = _meet(starts[i], ends[i], starts[js], ends[js], eps)
        found += [(i, int(js[n]), where[n]) for n in np.flatnonzero(meet)]
    found.sort(key=lambda item: item[:2])
    return found


def _inside(polygon: np.ndarray, q: np.ndarray, eps: float) -> int:
    """1 strictly inside the polygon, 0 on its contour (within ``eps``), −1 outside."""

    a, b = polygon, np.roll(polygon, -1, axis=0)
    dist, _, _ = geometry._point_segment(q[0], q[1], a[:, 0], a[:, 1], b[:, 0], b[:, 1])
    if dist.min() <= eps:
        return 0
    crossing = (a[:, 1] > q[1]) != (b[:, 1] > q[1])
    with np.errstate(divide="ignore", invalid="ignore"):
        x = a[:, 0] + (q[1] - a[:, 1]) * (b[:, 0] - a[:, 0]) / (b[:, 1] - a[:, 1])
    return 1 if np.count_nonzero(crossing & (x > q[0])) % 2 else -1


def _into_section(points: np.ndarray, closed: bool, section: np.ndarray, eps: float) -> list[np.ndarray]:
    """RF-4, RF-31: where the polyline goes into the section — the points where it crosses the contour
    into it, or its first vertex inside — or nothing when it only touches it."""

    starts, ends = _segments(points, closed)
    s_starts, s_ends = section, np.roll(section, -1, axis=0)
    marks: list[np.ndarray] = []
    for a, b in zip(starts, ends):
        step = b - a
        length2 = float(step @ step)
        meet, where = _meet(a, b, s_starts, s_ends, eps)
        ts = sorted({0.0, 1.0} | {float(np.clip((p - a) @ step / length2, 0.0, 1.0)) for p in where[meet]})
        for t0, t1 in zip(ts, ts[1:]):
            if (t1 - t0) * math.sqrt(length2) <= eps:
                continue
            if _inside(section, a + 0.5 * (t0 + t1) * step, eps) == 1:
                ends_on = [a + t * step for t in (t0, t1) if _inside(section, a + t * step, eps) == 0]
                marks += ends_on or [a + t0 * step]
    return marks


def _below(points: np.ndarray, section: np.ndarray, eps: float) -> list[np.ndarray]:
    """RF-4: the points of a ground surface with the section above them (Y local up). Between two X of
    vertices the order of two polylines that do not cut each other does not change: the vertices of each
    against the other are enough."""

    marks = []
    s_starts, s_ends = section, np.roll(section, -1, axis=0)
    for q in points:  # the section above a vertex of the surface
        for a, b in zip(s_starts, s_ends):
            if min(a[0], b[0]) - eps <= q[0] <= max(a[0], b[0]) + eps:
                if abs(b[0] - a[0]) <= eps:
                    top = max(a[1], b[1])
                else:
                    top = a[1] + (q[0] - a[0]) * (b[1] - a[1]) / (b[0] - a[0])
                if top > q[1] + eps:
                    marks.append(q)
                    break
    p_starts, p_ends = _segments(points, False)
    for v in section:  # the surface under a vertex of the section
        for a, b in zip(p_starts, p_ends):
            if min(a[0], b[0]) - eps <= v[0] <= max(a[0], b[0]) + eps and abs(b[0] - a[0]) > eps:
                y = a[1] + (v[0] - a[0]) * (b[1] - a[1]) / (b[0] - a[0])
                if y < v[1] - eps:
                    marks.append(np.array([v[0], y]))
                    break
    return marks


def check_surface(kind: str, vertices: Any, closed: bool = False,
                  section: Sequence[Sequence[float]] | None = None) -> Checked:
    """The surface of ``kind`` (:data:`GROUND` or :data:`TRUNCATION`) the vertices give, or why not,
    against ``section`` (its vertices) when there is one (RF-4, RF-5, RF-31). Vertices that are not pairs
    of finite numbers raise :class:`FieldError` naming the first."""

    if kind not in KINDS:
        raise FieldError("field.choice", "kind", found=str(kind), allowed=", ".join(KINDS))
    closed = bool(closed)
    if kind == GROUND and closed:
        return Checked(None, say("surface.ground_closed"))
    points, repeated = _without_repeats(points_of(vertices), closed)
    notes: list[Said] = []
    if repeated:
        notes.append(say("surface.repeated", count=repeated))
    minimum = 3 if closed else 2
    if len(points) < minimum:
        return Checked(None, say("surface.too_few", minimum=minimum, count=len(points)))
    if len(points) > MAX_VERTICES:
        return Checked(None, say("surface.too_many", count=len(points), limit=MAX_VERTICES))
    every = list(points) + ([] if section is None else [tuple(map(float, p)) for p in section])
    cx, cy = geometry.centre(every)
    eps = CONTACT_TOL * geometry.diagonal(every)
    rel = np.array(points) - (cx, cy)

    def absolute(p) -> Point:
        return (float(p[0]) + cx, float(p[1]) + cy)

    crossings = _self_crossings(rel, closed, CONTACT_TOL * geometry.diagonal(points))
    if crossings:
        first, second, _ = crossings[0]
        return Checked(None, say("surface.crosses_itself", first=first + 1, second=second + 1),
                       crossings=tuple(dict.fromkeys(absolute(p) for _, _, p in crossings)))
    if closed and abs(geometry.signed_area([tuple(p) for p in rel])) <= 1e-12 * geometry.diagonal(points) ** 2:
        return Checked(None, say("surface.no_area"))
    surface = Surface(tuple(points), closed)
    if section is None:
        return Checked(surface, notes=tuple(notes))
    hull = np.array([tuple(map(float, p)) for p in section]) - (cx, cy)
    into = _into_section(rel, closed, hull, eps)
    if into:
        return Checked(None, say("surface.crosses_section"), crossings=tuple(dict.fromkeys(absolute(p) for p in into)))
    if kind == GROUND:
        under = _below(rel, hull, eps)
        if under:
            return Checked(None, say("surface.below_section"), crossings=tuple(dict.fromkeys(absolute(p) for p in under)))
        if rel[:, 0].min() > hull[:, 0].min() + eps or rel[:, 0].max() < hull[:, 0].max() - eps:
            notes.append(say("surface.short"))
    elif closed and any(_inside(rel, v, eps) == -1 for v in hull):
        return Checked(None, say("surface.not_around"))
    return Checked(surface, notes=tuple(notes))


def surface_of(kind: str, vertices: Any, closed: bool = False,
               section: Sequence[Sequence[float]] | None = None) -> Surface:
    """The surface the vertices give, or :class:`SurfaceError` with the reason and the points."""

    checked = check_surface(kind, vertices, closed, section)
    if checked.surface is None:
        raise SurfaceError(checked.said, checked.crossings)
    return checked.surface


class SurfaceError(ProjectError):
    """A surface that cannot be put: its reason and the points to mark (RF-4, RF-31)."""

    def __init__(self, said: Said, crossings: Sequence[Point] = ()) -> None:
        super().__init__(said)
        self.crossings = tuple(crossings)


# ------------------------------------------------------------ the planes (T2)


@dataclass(frozen=True)
class EndPlane:
    """A plane parallel to the section at ``distance`` (metres, 0 or more) from a face of the tunnel
    into the rock, acting when ``on`` (RF-14, RF-17). 1 m by default, as the reference program."""

    on: bool = False
    distance: float = 1.0


@dataclass(frozen=True)
class Boundaries:
    """What bounds the wedges (RF-8, RF-9, RF-14, RF-17): at most one ground surface and one truncation
    surface, the truncation planes of the near and the far end and the ground plane of the roof of a
    shaft."""

    ground: Surface | None = None
    truncation: Surface | None = None
    near_end: EndPlane = field(default_factory=EndPlane)
    far_end: EndPlane = field(default_factory=EndPlane)
    ground_plane: EndPlane = field(default_factory=EndPlane)

    def surface(self, kind: str) -> Surface | None:
        return self.ground if kind == GROUND else self.truncation


# ------------------------------------------------------------ the part of the project model (T2: RF-27)

#: the keys of the part in the file, in their order
_KEYS = ("ground_surface", "truncation_surface", "near_end_plane", "far_end_plane", "ground_plane")


def _at(path: str, key: str) -> str:
    return path + "." + key


class BoundariesPart:
    """The surfaces and the planes as a registered part of the project model (spec 001, plan «El modelo es un
    valor inmutable … de secciones registradas»), in metres::

        {"ground_surface": null | {"vertices": [[x, y], …]},
         "truncation_surface": null | {"vertices": [[x, y], …], "closed": false},
         "near_end_plane": {"on": false, "distance": 1.0}, "far_end_plane": {…}, "ground_plane": {…}}

    It appeared in version 6 of the format; an older file takes the default: none (RF-27). A surface is
    checked by itself when it is read; against the section, when the wedges are computed (RF-26). The
    fingerprint leaves out the distance of a plane that is off."""

    key = "boundaries"
    since = 6

    def default(self) -> Boundaries:
        return Boundaries()

    def _surface(self, data: Any, path: str, kind: str) -> Surface | None:
        from ogr_infrablock.core.project.sections import expect_bool, expect_object

        if data is None:
            return None
        keys = ("vertices",) if kind == GROUND else ("vertices", "closed")
        data = expect_object(data, path, keys)
        where = _at(path, "vertices")
        if not isinstance(data["vertices"], list):
            raise FieldError("section.not_point", where)
        closed = expect_bool(data["closed"], _at(path, "closed")) if kind == TRUNCATION else False
        checked = check_surface(kind, points_of(data["vertices"], where), closed)
        if checked.surface is None:
            raise FieldError("section.invalid", where, reason=checked.said)
        return checked.surface

    def _plane(self, data: Any, path: str) -> EndPlane:
        from ogr_infrablock.core.project.sections import expect_bool, expect_number, expect_object

        data = expect_object(data, path, ("on", "distance"))
        distance = expect_number(data["distance"], _at(path, "distance"))
        if distance < 0.0:
            raise FieldError("field.at_least", _at(path, "distance"), minimum=0)
        return EndPlane(expect_bool(data["on"], _at(path, "on")), distance)

    def read(self, data: Any, path: str) -> Boundaries:
        from ogr_infrablock.core.project.sections import expect_object

        data = expect_object(data, path, _KEYS)
        return Boundaries(self._surface(data["ground_surface"], _at(path, "ground_surface"), GROUND),
                          self._surface(data["truncation_surface"], _at(path, "truncation_surface"), TRUNCATION),
                          self._plane(data["near_end_plane"], _at(path, "near_end_plane")),
                          self._plane(data["far_end_plane"], _at(path, "far_end_plane")),
                          self._plane(data["ground_plane"], _at(path, "ground_plane")))

    @staticmethod
    def _write_surface(surface: Surface | None, kind: str) -> Any:
        if surface is None:
            return None
        written: dict[str, Any] = {"vertices": [[x, y] for x, y in surface.vertices]}
        if kind == TRUNCATION:
            written["closed"] = surface.closed
        return written

    def write(self, value: Boundaries) -> dict:
        return {"ground_surface": self._write_surface(value.ground, GROUND),
                "truncation_surface": self._write_surface(value.truncation, TRUNCATION),
                "near_end_plane": {"on": value.near_end.on, "distance": value.near_end.distance},
                "far_end_plane": {"on": value.far_end.on, "distance": value.far_end.distance},
                "ground_plane": {"on": value.ground_plane.on, "distance": value.ground_plane.distance}}

    def fingerprint_data(self, value: Boundaries) -> dict:
        written = self.write(value)
        for key in ("near_end_plane", "far_end_plane", "ground_plane"):
            if not written[key]["on"]:
                written[key] = {"on": False}
        return written


BOUNDARIES = BoundariesPart()
