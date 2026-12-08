# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""How the ground surface and the truncation surface cut a perimeter wedge (spec 006, RF-3, RF-5, RF-10,
RF-26, RF-29; plan, «El recorte de una cuña de perímetro es 2D» and «Qué superficies actúan»).

A perimeter wedge is its joint pyramid cut by the prism of its region in the section extruded along the axis
(spec 005, ``perimeter.region``). A surface is a polyline of the section extruded along the same axis (RF-2),
so cutting the wedge is cutting its region in the plane of the section: the polylines split the region into
pieces, and the pieces that touch the excavation are kept; the others are rock beyond a surface, seen from
the excavation (decision 4 of the spec). A surface that does not cross the region from side to side splits
nothing and cuts nothing (RF-5); with both surfaces the wedge is what is inside both (RF-10).

:func:`cut_region` is a planar subdivision: every side of the region and of the polylines is split where it
meets another; the pieces of polyline inside the region are kept, those with a loose end are pruned and the
loops that do not reach the contour of the region are dropped; then the faces are walked, each with the
kind of each of its sides (:class:`Side`). Points within 1e-9 of the size of the region are the same point.

Lengths in metres, in the local axes X, Y of the section.
"""

from __future__ import annotations

import math
from functools import lru_cache
from typing import NamedTuple, Sequence

import numpy as np

#: the kinds of a side of a piece: on the excavation (with the segments of the section it lies on), a side of
#: the cone of the joints, or a side made by a surface (with its origin)
EXCAVATION = "excavation"
JOINT = "joint"
CLIP = "clip"
#: the origins of a cut (the keys of the result: plan, «Modelo de datos»)
GROUND_SURFACE = "ground_surface"
TRUNCATION_SURFACE = "truncation_surface"
NEAR_END_PLANE = "near_end_plane"
FAR_END_PLANE = "far_end_plane"
GROUND_PLANE = "ground_plane"
SOURCES = (GROUND_SURFACE, TRUNCATION_SURFACE, NEAR_END_PLANE, FAR_END_PLANE, GROUND_PLANE)
#: two points closer than this fraction of the size of the region are the same point
SAME_TOL = 1e-9

Point = tuple[float, float]


class Side(NamedTuple):
    """The kind of a side of a piece: ``EXCAVATION`` with its ``segments`` (from 1), ``JOINT``, or ``CLIP``
    with the ``source`` of the surface."""

    kind: str
    segments: tuple[int, ...] = ()
    source: str | None = None

    def data(self) -> dict:
        if self.kind == EXCAVATION:
            return {"kind": EXCAVATION, "segments": list(self.segments)}
        if self.kind == CLIP:
            return {"kind": CLIP, "source": self.source}
        return {"kind": JOINT}


class Piece(NamedTuple):
    """A piece of a cut region: its ``points`` anticlockwise and the kind of each side (``sides[k]`` from
    point k to k + 1)."""

    points: tuple[Point, ...]
    sides: tuple[Side, ...]

    def data(self) -> dict:
        return {"points": [list(p) for p in self.points], "edges": [side.data() for side in self.sides]}


Cut = tuple[Sequence[Sequence[float]], bool, str]  # the vertices of a polyline, closed or not, its origin


def _cross(u, v) -> float:
    return float(u[0] * v[1] - u[1] * v[0])


def _signed_area(points) -> float:
    n = len(points)
    return 0.5 * math.fsum(_cross(points[i], points[(i + 1) % n]) for i in range(n))


def _meeting(a, b, c, d, eps: float) -> list[tuple[float | None, float | None]]:
    """The parameters on ab and on cd where the two segments meet: a crossing, an end of one on the other,
    or the ends of their overlap when they lie on one line."""

    r, s = b - a, d - c
    lr, ls = math.hypot(*r), math.hypot(*s)
    denom = _cross(r, s)
    found: list[tuple[float | None, float | None]] = []
    if abs(denom) > 1e-12 * lr * ls:
        t = _cross(c - a, s) / denom
        u = _cross(c - a, r) / denom
        if -eps / lr <= t <= 1.0 + eps / lr and -eps / ls <= u <= 1.0 + eps / ls:
            found.append((min(max(t, 0.0), 1.0), min(max(u, 0.0), 1.0)))
        return found
    if abs(_cross(r, c - a)) / lr > eps:
        return found  # parallel, apart
    for p, u in ((c, 0.0), (d, 1.0)):
        t = float((p - a) @ r) / (lr * lr)
        if -eps / lr <= t <= 1.0 + eps / lr:
            found.append((min(max(t, 0.0), 1.0), u))
    for p, t in ((a, 0.0), (b, 1.0)):
        u = float((p - c) @ s) / (ls * ls)
        if -eps / ls <= u <= 1.0 + eps / ls:
            found.append((t, min(max(u, 0.0), 1.0)))
    return found


def _strictly_inside(polygon: np.ndarray, q: np.ndarray, eps: float) -> bool:
    a, b = polygon, np.roll(polygon, -1, axis=0)
    step = b - a
    t = np.clip(np.einsum("ij,ij->i", q - a, step) / np.einsum("ij,ij->i", step, step), 0.0, 1.0)
    if np.linalg.norm(q - (a + t[:, None] * step), axis=1).min() <= eps:
        return False
    crossing = (a[:, 1] > q[1]) != (b[:, 1] > q[1])
    with np.errstate(divide="ignore", invalid="ignore"):
        x = a[:, 0] + (q[1] - a[:, 1]) * step[:, 0] / step[:, 1]
    return bool(np.count_nonzero(crossing & (x > q[0])) % 2)


def _merged(points: list[np.ndarray], sides: list[Side]) -> tuple[list[np.ndarray], list[Side]]:
    """The piece without the vertices where two sides of one kind go on straight (two collinear segments of
    the section become one side on both)."""

    changed = True
    while changed and len(points) > 3:
        changed = False
        n = len(points)
        for k in range(n):
            before, here, after = points[k - 1], points[k], points[(k + 1) % n]
            u, v = here - before, after - here
            first, second = sides[k - 1], sides[k]
            if first.kind != second.kind or first.source != second.source:
                continue
            if abs(_cross(u, v)) <= 1e-12 * float(np.hypot(*u)) * float(np.hypot(*v)) and float(u @ v) > 0.0:
                joined = Side(first.kind, tuple(sorted(set(first.segments) | set(second.segments))), first.source)
                points = points[:k] + points[k + 1:]
                if k == 0:
                    sides = sides[1:-1] + [joined]
                else:
                    sides = sides[:k - 1] + [joined] + sides[k + 1:]
                changed = True
                break
    return points, sides


def active_cuts(project) -> tuple[list[Cut], list]:
    """RF-26, RF-29: the surfaces of ``project`` that cut its perimeter wedges, as polylines with their origin,
    and why one does not: it does not fit the section of the moment (the section changed after it was put),
    or it is the ground surface of a shaft."""

    from ogr_infrablock.core.messages import say
    from ogr_infrablock.core.section.boundaries import GROUND, TRUNCATION

    section = project.section("section")
    boundaries = project.section("boundaries")
    cuts: list[Cut] = []
    notes = []
    if section is None:
        return cuts, notes
    for kind, surface, source, ignored in ((GROUND, boundaries.ground, GROUND_SURFACE, "boundaries.ground_ignored"),
                                           (TRUNCATION, boundaries.truncation, TRUNCATION_SURFACE,
                                            "boundaries.truncation_ignored")):
        if surface is None:
            continue
        if kind == GROUND and project.section("analysis").shaft:
            notes.append(say("boundaries.ground_in_shaft"))
            continue
        reason = _misfit(kind, surface.vertices, surface.closed, section.vertices)
        if reason is not None:
            notes.append(say(ignored, reason=reason))
            continue
        cuts.append((surface.vertices, surface.closed, source))
    return cuts, notes


def surface_misfit(kind: str, surface, section) -> object:
    """Why the surface of ``kind`` does not fit ``section`` (vertices), or None (spec 006, RF-26): what spec 007
    asks before taking it as a piezometric line."""

    return _misfit(kind, tuple(surface.vertices), bool(surface.closed), tuple(tuple(p) for p in section))


@lru_cache(maxsize=64)
def _misfit(kind: str, vertices: tuple, closed: bool, section: tuple):
    """Why a surface does not fit a section, or None: the same answer for the same values, kept for the
    calculations that follow an edit of something else (plan, «Rendimiento»)."""

    from ogr_infrablock.core.section.boundaries import check_surface

    return check_surface(kind, vertices, closed, section).said


def end_cuts(project) -> dict[str, tuple[float, str] | None]:
    """RF-15, RF-18: the plane that cuts the wedge of each end, (distance, origin), or None: the truncation
    plane of the end when it is on and, at the roof of a shaft (the near end, spec 003), the ground plane
    when it is on; of the two, the nearer the face."""

    boundaries = project.section("boundaries")
    near = []
    if boundaries.near_end.on:
        near.append((float(boundaries.near_end.distance), NEAR_END_PLANE))
    if boundaries.ground_plane.on and project.section("analysis").shaft:
        near.append((float(boundaries.ground_plane.distance), GROUND_PLANE))
    far = [(float(boundaries.far_end.distance), FAR_END_PLANE)] if boundaries.far_end.on else []
    return {"near": min(near) if near else None, "far": far[0] if far else None}


def region_sides(edge_segments: Sequence[Sequence[int]]) -> tuple[Side, ...]:
    """The kinds of the sides of the region of a wedge (spec 005, ``perimeter.Region.edge_segments``): on the
    excavation where it rests on segments of the section, a side of the cone of the joints elsewhere."""

    return tuple(Side(EXCAVATION, tuple(group)) if group else Side(JOINT) for group in edge_segments)


def cut_region(outline: Sequence[Sequence[float]], sides: Sequence[Side], cuts: Sequence[Cut]) -> list[Piece] | None:
    """RF-3, RF-10: the pieces of the region ``outline`` (anticlockwise; ``sides[k]`` the kind of its side from
    point k to k + 1) that touch the excavation once the polylines of ``cuts`` split it, or None when they
    split nothing."""

    polygon = np.asarray(outline, dtype=float)
    n = len(polygon)
    eps = SAME_TOL * float(np.ptp(polygon, axis=0).max())
    segments: list[tuple[np.ndarray, np.ndarray, Side]] = [(polygon[k], polygon[(k + 1) % n], sides[k])
                                                           for k in range(n)]
    low, high = polygon.min(axis=0) - eps, polygon.max(axis=0) + eps
    for vertices, closed, source in cuts:
        points = np.asarray(vertices, dtype=float)
        starts = points if closed else points[:-1]
        ends = np.roll(points, -1, axis=0) if closed else points[1:]
        # only the segments whose box meets the box of the region can cut it (plan, «Rendimiento»)
        near = ((np.minimum(starts, ends) <= high) & (np.maximum(starts, ends) >= low)).all(axis=1)
        for k in np.flatnonzero(near):
            segments.append((starts[k], ends[k], Side(CLIP, source=source)))
    params: list[list[float]] = [[0.0, 1.0] for _ in segments]
    for i in range(len(segments)):
        a, b, side_i = segments[i]
        for j in range(max(i + 1, n), len(segments)):
            c, d, side_j = segments[j]
            if i >= n and side_i.source == side_j.source:
                continue  # one polyline does not cut itself (spec 006, RF-1 and RF-9: it is simple)
            for t, u in _meeting(a, b, c, d, eps):
                params[i].append(t)
                params[j].append(u)
    vertices: list[np.ndarray] = []

    def vertex(p: np.ndarray) -> int:
        for index, v in enumerate(vertices):
            if abs(v[0] - p[0]) <= eps and abs(v[1] - p[1]) <= eps:
                return index
        vertices.append(p)
        return len(vertices) - 1

    edges: dict[tuple[int, int], Side] = {}
    for index, ((a, b, side), ts) in enumerate(zip(segments, params)):
        ts = sorted(ts)
        for t0, t1 in zip(ts, ts[1:]):
            p, q = a + t0 * (b - a), a + t1 * (b - a)
            if math.hypot(*(q - p)) <= eps:
                continue
            if index >= n and not _strictly_inside(polygon, 0.5 * (p + q), eps):
                continue  # a piece of polyline outside the region or along its contour
            u, v = vertex(p), vertex(q)
            if u != v:
                edges.setdefault((min(u, v), max(u, v)), side)
    if not any(side.kind == CLIP for side in edges.values()):
        return None
    # the loose ends of the polylines cut nothing
    while True:
        degree: dict[int, int] = {}
        for u, v in edges:
            degree[u] = degree.get(u, 0) + 1
            degree[v] = degree.get(v, 0) + 1
        loose = [key for key, side in edges.items() if side.kind == CLIP and min(degree[key[0]], degree[key[1]]) == 1]
        if not loose:
            break
        for key in loose:
            del edges[key]
    # the loops of polyline that do not reach the contour of the region cut nothing either
    neighbours: dict[int, list[int]] = {}
    for u, v in edges:
        neighbours.setdefault(u, []).append(v)
        neighbours.setdefault(v, []).append(u)
    component: dict[int, int] = {}
    for start in neighbours:
        if start in component:
            continue
        component[start] = start
        stack = [start]
        while stack:
            u = stack.pop()
            for w in neighbours[u]:
                if w not in component:
                    component[w] = start
                    stack.append(w)
    anchored = {component[u] for (u, _), side in edges.items() if side.kind != CLIP}
    edges = {key: side for key, side in edges.items() if component[key[0]] in anchored}
    if not any(side.kind == CLIP for side in edges.values()):
        return None
    neighbours = {}
    for u, v in edges:
        neighbours.setdefault(u, []).append(v)
        neighbours.setdefault(v, []).append(u)
    around = {u: sorted(ws, key=lambda w, u=u: math.atan2(vertices[w][1] - vertices[u][1],
                                                          vertices[w][0] - vertices[u][0]))
              for u, ws in neighbours.items()}
    # the faces, each on the left of its sides: from u → v, the next side at v is the one just clockwise of
    # v → u
    walked: set[tuple[int, int]] = set()
    pieces: list[Piece] = []
    for start, ends in around.items():
        for first in ends:
            if (start, first) in walked:
                continue
            cycle = []
            u, v = start, first
            while (u, v) not in walked:
                walked.add((u, v))
                cycle.append((u, v))
                ring = around[v]
                u, v = v, ring[ring.index(u) - 1]
            points = [vertices[a] for a, _ in cycle]
            if _signed_area(points) <= 0.0:
                continue  # the outside of the region
            piece_sides = [edges[(min(a, b), max(a, b))] for a, b in cycle]
            if not any(side.kind == EXCAVATION for side in piece_sides):
                continue  # rock beyond a surface
            points, piece_sides = _merged(points, piece_sides)
            pieces.append(Piece(tuple((float(p[0]), float(p[1])) for p in points), tuple(piece_sides)))
    return pieces
