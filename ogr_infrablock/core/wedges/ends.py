# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The end wedges (spec 005, RF-8, RF-9, RF-12; plan, «Cuña de frente»).

A face of the tunnel is a plane perpendicular to the axis; the rock is beyond it: on the side +Z at the near
end [9] (towards whoever looks at the section, spec 003, RF-11) and −Z at the far end [10]. A wedge of a code
rests on the face when every ray of its joint pyramid from the apex goes towards the face: its three edges
point there. Of the eight codes exactly one does so (each code turns the three lines of intersection one way,
and there is one choice that turns all three towards the face). Its section by the face is a triangle, the
same shape whatever the apex, scaled by the distance h from the apex to the face: p + h·T, with T the
section at unit distance. The largest wedge has the largest triangle inside the section of the tunnel.

For a convex section that is a linear programme in (pₓ, p_y, h): each vertex of the triangle on the inner side
of each side of the section (``scipy.optimize.linprog``, HiGHS). A section that is not convex is its convex
hull less its recesses: the triangle found against the hull is kept if it is inside the section (its vertices
in it, no vertex of the section strictly inside it); otherwise a side e of the section that cuts it is kept
off by one of five linear conditions (both ends of e outside one of the three sides of the triangle, or the
triangle wholly on one side of the line of e: the separating line of two convex sets is a side of one of
them) and each is solved in turn, branch and bound, keeping the largest valid triangle. The reference program
finds a triangle up to 1e-3 smaller (decision 6 of the spec): this one is the exact largest.

The faces are put at z = 0, the apex at z = +h (near) or −h (far): the views of spec 011 place them at the
ends. Lengths in metres.
"""

from __future__ import annotations

import heapq
import math
from dataclasses import dataclass
from typing import Sequence

import numpy as np
from ogr_coreblock.geometry import BlockLayout, FaceKind
from scipy.optimize import linprog

from ogr_infrablock.core.wedges.perimeter import ANGLE_TOL, Pyramid, pyramid
from ogr_infrablock.core.wedges.solid import Solid, joint_half_spaces, to_global
from ogr_infrablock.core.wedges.truncation import SOURCES

#: the ends, with the sign of the side of the rock along Z
ENDS = {"near": 1.0, "far": -1.0}
#: the most linear programmes the search of a triangle in a section with recesses may solve
MAX_PROGRAMMES = 64
#: a point within this fraction of the size of the section of a side is on it: above the feasibility
#: tolerance of HiGHS (1e-7), so that a triangle the programme puts on a side is not taken as cut by it
INSIDE_TOL = 1e-6


def towards_face(frame: np.ndarray, end: str) -> np.ndarray:
    """The direction from the rock to the face of ``end`` (global): −Z at the near end, +Z at the far one."""

    return -ENDS[end] * np.asarray(frame, dtype=float)[2]


def end_pyramid(joint_normals: np.ndarray, frame: np.ndarray, end: str) -> Pyramid | None:
    """RF-8: the joint pyramid whose three edges point to the face of ``end``, or None when no code has
    them all within the angular tolerance (an edge parallel to the face)."""

    towards = towards_face(frame, end)
    limit = math.sin(math.radians(ANGLE_TOL))
    for code in range(8):
        candidate = pyramid(joint_normals, code)
        if (candidate.edges @ towards > limit).all():
            return candidate
    return None


def unit_triangle(pyramid_: Pyramid, frame: np.ndarray, end: str) -> np.ndarray:
    """T (3, 2): the section of the pyramid by the face at unit distance from the apex, local x, y,
    anticlockwise."""

    frame = np.asarray(frame, dtype=float)
    towards = towards_face(frame, end)
    points = np.array([[e @ frame[0], e @ frame[1]] / (e @ towards) for e in pyramid_.edges])
    if _cross(points[1] - points[0], points[2] - points[0]) < 0.0:
        points = points[[0, 2, 1]]
    return points


def _cross(u, v) -> float:
    return float(u[0] * v[1] - u[1] * v[0])


def convex_hull(points: np.ndarray) -> np.ndarray:
    """The convex hull, anticlockwise, without collinear points (Andrew 1979, monotone chain)."""

    pts = sorted(map(tuple, np.asarray(points, dtype=float)))

    def half(sequence):
        chain = []
        for p in sequence:
            while len(chain) >= 2 and _cross(np.subtract(chain[-1], chain[-2]), np.subtract(p, chain[-2])) <= 0.0:
                chain.pop()
            chain.append(p)
        return chain

    lower, upper = half(pts), half(pts[::-1])
    return np.array(lower[:-1] + upper[:-1])


def _sides(polygon: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The outward unit normals m (n, 2) and c (n,) of the sides of an anticlockwise polygon: inside is
    m · x ≤ c."""

    a, b = polygon, np.roll(polygon, -1, axis=0)
    step = b - a
    m = np.column_stack([step[:, 1], -step[:, 0]]) / np.linalg.norm(step, axis=1)[:, None]
    return m, np.einsum("ij,ij->i", m, a)


@dataclass(frozen=True)
class Triangle:
    """The face of an end wedge: its apex projected on the face ``apex`` (local x, y), the distance ``h``
    from the apex to the face and its ``vertices`` (3, 2) = apex + h·T."""

    apex: tuple[float, float]
    h: float
    vertices: tuple[tuple[float, float], ...]


def largest_triangle(section: Sequence[Sequence[float]], shape: np.ndarray) -> Triangle | None:
    """RF-8: the largest p + h·``shape`` inside ``section`` (anticlockwise), or None when there is none
    of positive size."""

    polygon = np.asarray(section, dtype=float)
    shape = np.asarray(shape, dtype=float)
    size = float(np.ptp(polygon, axis=0).max())
    tol = INSIDE_TOL * size
    hull_m, hull_c = _sides(convex_hull(polygon))
    rows = [[m[0], m[1], float(m @ t)] for m in hull_m for t in shape]
    bounds = [float(c) for c in hull_c for _ in shape]
    best: tuple[float, np.ndarray] | None = None
    # best first: a branch waits with the bound of its parent, the largest first; a branch is the set of
    # conditions (side of the section, how it is kept off) it adds, never tried twice
    pending: list[tuple[float, int, frozenset]] = [(-math.inf, 0, frozenset())]
    tried: set[frozenset] = set()
    solved = 0
    while pending and solved < MAX_PROGRAMMES:
        bound, _, chosen = heapq.heappop(pending)
        if best is not None and -bound <= best[0] + tol:
            break  # no branch left can beat the best
        if chosen in tried:
            continue
        tried.add(chosen)
        solved += 1
        extra_rows, extra_bounds = _conditions(chosen, polygon, shape)
        found = linprog([0.0, 0.0, -1.0], A_ub=np.array(rows + extra_rows), b_ub=np.array(bounds + extra_bounds),
                        bounds=[(None, None), (None, None), (0.0, None)], method="highs")
        if found.status != 0:
            continue
        x = found.x
        if x[2] <= tol:
            continue  # a triangle of no size: no wedge on this branch
        if best is not None and x[2] <= best[0] + tol:
            continue  # it cannot beat the best: prune
        vertices = x[:2] + x[2] * shape
        cut = _cutting_side(polygon, vertices, tol)
        if cut is None:
            if _inside(polygon, vertices.mean(axis=0), tol):
                best = (float(x[2]), x)
            continue
        for option in range(5):
            heapq.heappush(pending, (-float(x[2]), len(tried) * 5 + option, chosen | {(cut, option)}))
    if best is None or best[0] <= tol:
        return None
    x = best[1]
    vertices = x[:2] + x[2] * shape
    return Triangle((float(x[0]), float(x[1])), float(x[2]), tuple(tuple(map(float, v)) for v in vertices))


def _inside(polygon: np.ndarray, point: np.ndarray, tol: float) -> bool:
    """Whether ``point`` is in the polygon or within ``tol`` of its contour (even-odd rule)."""

    a, b = polygon, np.roll(polygon, -1, axis=0)
    step = b - a
    t = np.clip(np.einsum("ij,ij->i", point - a, step) / np.einsum("ij,ij->i", step, step), 0.0, 1.0)
    if np.linalg.norm(point - (a + t[:, None] * step), axis=1).min() <= tol:
        return True
    crossing = (a[:, 1] > point[1]) != (b[:, 1] > point[1])
    with np.errstate(divide="ignore", invalid="ignore"):
        x = a[:, 0] + (point[1] - a[:, 1]) * step[:, 0] / step[:, 1]
    return bool(np.count_nonzero(crossing & (x > point[0])) % 2)


def _conditions(chosen: frozenset, polygon: np.ndarray, shape: np.ndarray) -> tuple[list, list]:
    """The linear conditions on (pₓ, p_y, h) that keep each side of ``chosen`` off the triangle: options 0 to
    2, both ends of the side outside that side of the triangle; 3, the triangle on the inner side of its line;
    4, on the outer side."""

    rows: list[list[float]] = []
    bounds: list[float] = []
    # the outward normals of the sides of the triangle are those of the shape (a positive scale)
    tri_m, _ = _sides(shape)
    for side, option in sorted(chosen):
        q0, q1 = polygon[side], polygon[(side + 1) % len(polygon)]
        if option < 3:
            w, t = tri_m[option], shape[option]
            rows += [[-w[0], -w[1], -float(w @ t)]] * 2
            bounds += [-float(w @ q0), -float(w @ q1)]
            continue
        step = q1 - q0
        n = np.array([step[1], -step[0]]) / math.hypot(*step)  # out of the section
        sign = 1.0 if option == 3 else -1.0
        rows += [[sign * n[0], sign * n[1], sign * float(n @ t)] for t in shape]
        bounds += [sign * float(n @ q0)] * 3
    return rows, bounds


def _cutting_side(polygon: np.ndarray, triangle: np.ndarray, tol: float) -> int | None:
    """A side of the section (its index) that enters the triangle shrunk by ``tol``, or None: then the
    triangle is inside the section or wholly out of it (its centre says which)."""

    m, c = _sides(triangle)
    a, b = polygon, np.roll(polygon, -1, axis=0)
    for index, (q0, q1) in enumerate(zip(a, b)):
        # clip the side to the inner triangle (Cyrus and Beck 1978)
        t0, t1 = 0.0, 1.0
        step = q1 - q0
        for normal, limit in zip(m, c - tol):
            across = float(normal @ step)
            room = float(limit - normal @ q0)
            if abs(across) < 1e-300:
                if room < 0.0:
                    t0, t1 = 1.0, 0.0
                    break
                continue
            t = room / across
            if across > 0.0:
                t1 = min(t1, t)
            else:
                t0 = max(t0, t)
        if t1 - t0 > 0.0:
            return index
    return None


def end_solid(pyramid_: Pyramid, frame: np.ndarray, end: str, triangle: Triangle,
              joint_numbers=(1, 2, 3), cut: tuple[float, str] | None = None) -> Solid:
    """The end wedge: the three joints through its apex and the face, whose half-space keeps the rock
    beyond it (its normal points to the opening). With ``cut`` (distance d in metres and the origin of the
    plane), a plane parallel to the face at d into the rock keeps the side of the face, a «clip» (spec 006,
    RF-15, RF-18)."""

    frame = np.asarray(frame, dtype=float)
    apex = to_global(frame, triangle.apex[0], triangle.apex[1], ENDS[end] * triangle.h)
    normals, ds = joint_half_spaces(pyramid_, apex)
    towards = towards_face(frame, end)
    kinds = (int(FaceKind.JOINT),) * 3 + (int(FaceKind.FREE),)
    sources = tuple(joint_numbers) + (0,)
    normals, ds = np.vstack([normals, towards]), np.append(ds, 0.0)
    segments: tuple[tuple[int, ...], ...] = ((), (), (), ())
    clips: tuple[str | None, ...] = (None,) * 4
    if cut is not None:
        distance, source = cut
        # the rock beyond the face is −towards · x ≥ 0; the plane keeps −towards · x ≤ d
        kinds += (int(FaceKind.CLIP),)
        sources += (SOURCES.index(source),)
        normals, ds = np.vstack([normals, -towards]), np.append(ds, float(distance))
        segments += ((),)
        clips += (source,)
    return Solid(normals, ds, BlockLayout(kinds, sources), segments, clips)
