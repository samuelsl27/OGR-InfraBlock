# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Where a wedge may be when it is not the only place it fits as large (spec 005, decision 20; spec 010, decision 32;
R01-06 of the first review).

The largest end wedge has one apex height h, but the apices p with that h can make a segment: a triangle that spans
the width between two parallel walls slides up and down them (the linear programme of ``ends.search_face`` gives an end
of it). A scaled perimeter wedge whose footprint is on a straight stretch of the face of the largest wedge is the same
wedge anywhere along that stretch (a translation), and a scaled end wedge anywhere inside the face of the largest (a
homothety about its centroid, spec 010, decision 4). Here:

- :func:`end_slide`: the segment of the end triangle — its contacts with the section (its vertices on sides, vertices of
  the section on its sides), the directions it can slide along keeping all of them (perpendicular to the normal of one
  contact, pushing none) and how far: exact against the sides of the convex hull, and, with recesses, checked with the
  test of the search (no side of the section enters the triangle, its centre inside) up to the first that fails;
- :func:`straight_slide`: the stretch of a straight footprint within the face of the largest wedge;
- :func:`end_area`: the centroids a scaled end wedge may have inside the face of the largest (and along its slide);
- :func:`reaches`: whether a spot bolt crosses a wedge somewhere in its range (RF-3 of R01-06), a linear programme in the
  point of the bolt and the point of the range.

A :class:`Range` is what a wedge says of it: ``kind`` «line» (the same wedge along a segment), «face» (the same volume
along the face, another shape: a volume or weight limit on a curved face, spec 010, decision 32) or «area» (a scaled
end wedge), the ``points`` of the centre of its face at the limits (local x, y), and a ``length``.

Lengths in metres, in the local axes X, Y of the section (spec 003).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np

from ogr_infrablock.core.linear import linprog
from ogr_infrablock.core.section import geometry
from ogr_infrablock.core.wedges.ends import INSIDE_TOL, Triangle, _cutting_side, _inside, _sides, convex_hull

#: a range shorter than this fraction of the size of the section is a single place
POSITION_TOL = 1e-6
#: a direction that moves a contact out by more than this (unit vectors) breaks it
DIRECTION_TOL = 1e-9
#: with recesses, the steps of the search of the first place the triangle no longer fits, then the halvings
SCAN_STEPS = 64
HALVINGS = 50
#: RF-3: a spot bolt reaches a wedge when it goes this fraction of the size of the section inside it
REACH = 1e-6


@dataclass(frozen=True)
class Slide:
    """A segment of places: from ``low`` (≤ 0) to ``high`` (≥ 0) metres along the unit ``direction`` (local x, y)
    from the place found."""

    direction: tuple[float, float]
    low: float
    high: float

    @property
    def length(self) -> float:
        return self.high - self.low

    @property
    def middle(self) -> float:
        return 0.5 * (self.low + self.high)

    def at(self, point, t: float) -> tuple[float, float]:
        p = np.asarray(point, dtype=float) + t * np.asarray(self.direction)
        return float(p[0]), float(p[1])


@dataclass(frozen=True)
class Range:
    """RF-2 of R01-06: where a wedge may be — ``kind`` («line», «face» or «area»), the ``points`` of the centre of its
    face at the limits (two for «line» and «face», the corners for «area»; local x, y in metres) and the ``length``
    (of the segment, of the face it spans, or the farthest corner from where it is given)."""

    kind: str
    points: tuple[tuple[float, float], ...]
    length: float

    def data(self) -> dict:
        return {"kind": self.kind, "points": [list(point) for point in self.points], "length": self.length}


# ------------------------------------------------------------ an end wedge


def _contacts(polygon: np.ndarray, vertices: np.ndarray, tol: float) -> np.ndarray:
    """(k, 2): the normals of the contacts of the triangle ``vertices`` with the section, each the direction a move
    must not have a positive part along: a vertex of the triangle on a side (its outward normal) and a vertex of the
    section on a side of the triangle, between its ends (the outward normal of that side)."""

    m, c = _sides(polygon)
    a = polygon
    step = np.roll(polygon, -1, axis=0) - polygon
    length2 = np.einsum("ij,ij->i", step, step)
    out = []
    # a vertex of the triangle on a side of the section
    gap = vertices @ m.T - c  # (3, n)
    along = np.einsum("kij,ij->ki", vertices[:, None, :] - a[None], step) / length2[None]
    slack = tol / np.sqrt(length2)[None]
    on = (np.abs(gap) <= tol) & (along >= -slack) & (along <= 1.0 + slack)
    out += [m[j] for j in np.flatnonzero(on.any(axis=0))]
    # a vertex of the section on a side of the triangle (not at its ends)
    w, wc = _sides(vertices)
    tri_step = np.roll(vertices, -1, axis=0) - vertices
    tri_length2 = np.einsum("ij,ij->i", tri_step, tri_step)
    gap = polygon @ w.T - wc  # (n, 3)
    along = np.einsum("nkj,kj->nk", polygon[:, None, :] - vertices[None], tri_step) / tri_length2[None]
    slack = tol / np.sqrt(tri_length2)[None]
    on = (np.abs(gap) <= tol) & (along > slack) & (along < 1.0 - slack)
    out += [w[k] for k in np.flatnonzero(on.any(axis=0))]
    return np.array(out).reshape(-1, 2)


def _reach(polygon: np.ndarray, vertices: np.ndarray, direction: np.ndarray, convex: bool, tol: float) -> float:
    """How far the triangle ``vertices`` moves along ``direction`` and stays inside the section: against the sides of the
    convex hull, exactly; with recesses, up to the first place where a side enters it or its centre leaves the section
    (the test of ``ends.search_face``)."""

    hull_m, hull_c = _sides(convex_hull(polygon))
    towards = hull_m @ direction
    ahead = towards > 1e-12
    if not ahead.any():
        return 0.0
    room = (hull_c[ahead, None] - hull_m[ahead] @ vertices.T) / towards[ahead, None]
    far = max(0.0, float(room.min()))
    if convex or far <= 0.0:
        return far
    centre = vertices.mean(axis=0)

    def fits(t: float) -> bool:
        moved = vertices + t * direction
        return _cutting_side(polygon, moved, tol) is None and _inside(polygon, centre + t * direction, tol)

    if fits(far):
        return far
    good = 0.0
    for t in np.linspace(0.0, far, SCAN_STEPS + 1)[1:]:
        if not fits(float(t)):
            bad = float(t)
            break
        good = float(t)
    else:  # pragma: no cover - the far end failed, so some step does
        return good
    for _ in range(HALVINGS):
        mid = 0.5 * (good + bad)
        if fits(mid):
            good = mid
        else:
            bad = mid
    return good


def end_slide(section: Sequence[Sequence[float]], triangle: Triangle) -> Slide | None:
    """R01-06, decision 1: the segment the face ``triangle`` of an end wedge (the largest, of apex height h) can slide
    along inside ``section`` keeping its size, or None when it is the only place (or it touches nothing: a scaled one)."""

    polygon = np.asarray(section, dtype=float)
    size = float(np.ptp(polygon, axis=0).max())
    tol = INSIDE_TOL * size
    vertices = np.asarray(triangle.vertices, dtype=float)
    normals = _contacts(polygon, vertices, tol)
    if not len(normals):
        return None
    convex = geometry.is_convex(polygon)
    best: Slide | None = None
    seen: list[np.ndarray] = []
    for normal in normals:
        along = np.array([-normal[1], normal[0]]) / float(np.linalg.norm(normal))
        if any(abs(float(along @ d)) > 1.0 - 1e-12 for d in seen):
            continue  # the same line as one tried
        seen.append(along)
        reach = {}
        for sign in (1.0, -1.0):
            way = sign * along
            pushes = float((normals @ way).max()) > DIRECTION_TOL  # it would break some contact
            reach[sign] = 0.0 if pushes else _reach(polygon, vertices, way, convex, tol)
        slide = Slide((float(along[0]), float(along[1])), -reach[-1.0], reach[1.0])
        if best is None or slide.length > best.length:
            best = slide
    if best is None or best.length <= POSITION_TOL * size:
        return None
    return best


def moved(triangle: Triangle, slide: Slide, t: float) -> Triangle:
    """The face ``triangle`` moved by ``t`` along ``slide``."""

    shift = t * np.asarray(slide.direction)
    vertices = np.asarray(triangle.vertices, dtype=float) + shift
    apex = np.asarray(triangle.apex, dtype=float) + shift
    return Triangle((float(apex[0]), float(apex[1])), triangle.h, tuple(tuple(map(float, v)) for v in vertices))


def end_line(triangle: Triangle, slide: Slide) -> Range:
    """RF-2: the range of the centroid of the face ``triangle`` (the one in the middle of ``slide``)."""

    centre = np.asarray(triangle.vertices, dtype=float).mean(axis=0)
    shift = slide.middle
    return Range("line", (slide.at(centre, slide.low - shift), slide.at(centre, slide.high - shift)), slide.length)


def end_area(largest: Triangle, scaled: Triangle, factor: float, slide: Slide | None) -> Range:
    """RF-2 (spec 010, decision 32): a scaled end wedge (``scaled``, by ``factor`` about the centroid of ``largest``)
    has the same size wherever its face is inside the face of the largest: its centroid in the face of the largest
    shrunk by 1 − s about its centroid, along the ``slide`` of the largest when it has one."""

    vertices = np.asarray(largest.vertices, dtype=float)
    centre = vertices.mean(axis=0)
    corners = centre + (1.0 - factor) * (vertices - centre)
    if slide is not None:
        middle = slide.middle
        corners = np.vstack([corners + (t - middle) * np.asarray(slide.direction) for t in (slide.low, slide.high)])
    hull = convex_hull(corners) if len(corners) > 3 else corners
    given = np.asarray(scaled.vertices, dtype=float).mean(axis=0)
    farthest = float(np.linalg.norm(hull - given, axis=1).max())
    return Range("area", tuple((float(x), float(y)) for x, y in hull), farthest)


# ------------------------------------------------------------ a scaled perimeter wedge on a straight footprint


def straight_slide(face: Sequence[Sequence[float]], outline: Sequence[Sequence[float]],
                   size: float) -> tuple[Slide, tuple[float, float]] | None:
    """Spec 010, decision 32: the slide of a perimeter wedge whose region ``outline`` (its apex and the two ends of a
    straight footprint) lies on one straight stretch of ``face`` (the chain of the face of the largest wedge, aligned
    vertices already one), and the middle of its footprint; None when the footprint is not straight or cannot move."""

    if len(outline) != 3:
        return None
    a, b = np.asarray(outline[1], dtype=float), np.asarray(outline[2], dtype=float)
    length = float(np.linalg.norm(b - a))
    if length <= 0.0:
        return None
    e = (b - a) / length
    tol = INSIDE_TOL * size
    points = np.asarray(face, dtype=float)
    for k in range(len(points) - 1):
        p, q = points[k], points[k + 1]
        offsets = [abs(float(e[0] * (x - a)[1] - e[1] * (x - a)[0])) for x in (p, q)]
        if max(offsets) > tol:
            continue
        s0, s1 = sorted((float((p - a) @ e), float((q - a) @ e)))
        if s0 <= tol and s1 >= length - tol:
            low, high = min(0.0, s0), max(0.0, s1 - length)
            if high - low <= POSITION_TOL * size:
                return None
            middle = a + 0.5 * length * e
            return Slide((float(e[0]), float(e[1])), low, high), (float(middle[0]), float(middle[1]))
    return None


def line_range(middle, slide: Slide, shift: float = 0.0) -> Range:
    """RF-2: the range of the middle of a footprint (``middle``, moved by ``shift`` along ``slide`` since)."""

    return Range("line", (slide.at(middle, slide.low - shift), slide.at(middle, slide.high - shift)), slide.length)


# ------------------------------------------------------------ RF-3 of R01-06: the spot bolts


def reaches(normals: np.ndarray, ds: np.ndarray, heads: np.ndarray, ends_: np.ndarray, offsets: np.ndarray,
            size: float) -> np.ndarray:
    """RF-3 of R01-06: for each bolt (``heads`` to ``ends_``, global), whether it goes inside the convex wedge
    nᵢ · x ≤ dᵢ moved by some point of the convex hull of ``offsets`` (global displacements from where it is given),
    by at least :data:`REACH` of ``size``: a linear programme in λ (the point of the bolt) and μ (the weights of the
    offsets), x − Σ μⱼ oⱼ inside with a margin."""

    normals = np.asarray(normals, dtype=float)
    ds = np.asarray(ds, dtype=float)
    offsets = np.asarray(offsets, dtype=float).reshape(-1, 3)
    margin = REACH * size
    out = np.zeros(len(heads), dtype=bool)
    k = len(offsets)
    for i, (head, end) in enumerate(zip(np.asarray(heads, dtype=float), np.asarray(ends_, dtype=float))):
        # n · (h + λ (e − h) − Σ μ o) ≤ d − margin
        rows = np.column_stack([normals @ (end - head), -(normals @ offsets.T)])
        bound = ds - margin - normals @ head
        found = linprog(np.zeros(1 + k), A_ub=rows, b_ub=bound, A_eq=np.concatenate([[0.0], np.ones(k)])[None],
                        b_eq=[1.0], bounds=[(0.0, 1.0)] + [(0.0, None)] * k, method="highs")
        out[i] = found.status == 0
    return out


def convex_half_spaces(solid) -> tuple[np.ndarray, np.ndarray] | None:
    """The half-spaces of ``solid`` (``solid.Solid``) when it is one convex part (an end wedge, a perimeter wedge on a
    straight footprint); None otherwise."""

    parts = solid.layout.parts
    if not parts:
        return np.asarray(solid.normals, dtype=float), np.asarray(solid.ds, dtype=float)
    if len(parts) != 1:
        return None
    row = np.asarray(parts[0], dtype=float)
    used = row != 0.0
    sign = np.where(row[used] < 0.0, -1.0, 1.0)
    return np.asarray(solid.normals, dtype=float)[used] * sign[:, None], np.asarray(solid.ds, dtype=float)[used] * sign
