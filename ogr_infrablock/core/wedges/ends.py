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
hull less its recesses: the triangle found against the hull is kept if it is inside the section; otherwise a
branch and bound keeps each side of the section off the triangle by one of five linear conditions (the
separating axis of two convex sets is a side of one of them) and a triangle wholly in a recess off a triangle
of the recess (R01-01 of the first review, spec 005, decision 14: before it two of those conditions had their
sign the wrong way, a triangle in a recess ended its branch and the search stopped at 64 programmes without
saying it). It is exact: the same h as the enumeration of every contact of the triangle with the section. The
reference program finds a triangle up to 1e-3 smaller (decision 6 of the spec): this one is the exact largest.

The faces are put at z = 0, the apex at z = +h (near) or −h (far): the views of spec 011 place them at the
ends. Lengths in metres.
"""

from __future__ import annotations

import heapq
import itertools
import math
from dataclasses import dataclass
from typing import Sequence

import numpy as np
from ogr_coreblock.geometry import BlockLayout, FaceKind

from ogr_infrablock.core.linear import linprog
from ogr_infrablock.core.wedges.perimeter import ANGLE_TOL, Pyramid, pyramid
from ogr_infrablock.core.wedges.solid import Solid, joint_half_spaces, to_global
from ogr_infrablock.core.wedges.truncation import SOURCES

#: the ends, with the sign of the side of the rock along Z
ENDS = {"near": 1.0, "far": -1.0}
#: R01-01 (RF-2): the most linear programmes the search of a triangle in a section with recesses solves; past it, the
#: wedge says how much larger it might be. The tutorials need 41 at most; 1406 the worst of 380 random sections
MAX_PROGRAMMES = 4000
#: R01-01 (RF-1): a branch that cannot beat the best triangle by more than this fraction of its h is not searched
GAP = 1e-9
#: R01-01: a determinant (of unit rows) below this is of planes that do not meet in a point
SINGULAR = 1e-12
#: R01-01: a point that breaks a unit row by less than this (in sizes of the section) keeps it
FEASIBLE = 1e-9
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


@dataclass(frozen=True)
class Search:
    """What the search of the face of an end wedge gives (R01-01; spec 005, decision 14): the largest ``triangle``
    it found (None: none of positive size), ``bound``, an apex height no triangle inside the section passes, the
    linear ``programmes`` it solved and whether it ``proved`` its triangle the largest (to :data:`GAP`): it is not
    when it stopped at the limit (RF-2), and then ``bound`` is above the triangle's."""

    triangle: Triangle | None
    bound: float
    programmes: int
    proved: bool


def largest_triangle(section: Sequence[Sequence[float]], shape: np.ndarray) -> Triangle | None:
    """RF-8: the largest p + h·``shape`` inside ``section`` (anticlockwise), or None when there is none
    of positive size."""

    return search_face(section, shape).triangle


def search_face(section: Sequence[Sequence[float]], shape: np.ndarray, limit: int = MAX_PROGRAMMES) -> Search:
    """RF-8 and R01-01: the search of the largest p + h·``shape`` inside ``section`` (anticlockwise), solving at most
    ``limit`` linear programmes.

    The root is the largest triangle inside the convex hull, the programme of before R01-01 (three rows a side,
    HiGHS): a section whose root triangle fits, as any convex one, keeps its numbers to the last figure. Otherwise
    the branch and bound of :class:`_Branches`."""

    polygon = np.asarray(section, dtype=float)
    shape = np.asarray(shape, dtype=float)
    size = float(np.ptp(polygon, axis=0).max())
    tol = INSIDE_TOL * size
    hull_m, hull_c = _sides(convex_hull(polygon))
    rows = [[m[0], m[1], float(m @ t)] for m in hull_m for t in shape]
    bounds = [float(c) for c in hull_c for _ in shape]
    found = linprog([0.0, 0.0, -1.0], A_ub=np.array(rows), b_ub=np.array(bounds),
                    bounds=[(None, None), (None, None), (0.0, None)], method="highs")
    if found.status != 0 or found.x[2] <= tol:
        return Search(None, 0.0, 1, True)
    x = found.x
    vertices = x[:2] + x[2] * shape
    if _cutting_side(polygon, vertices, tol) is None and _inside(polygon, vertices.mean(axis=0), tol):
        return Search(_triangle(x, shape), float(x[2]), 1, True)
    return _Branches(polygon, shape, size).search(x, limit)


def _triangle(x: np.ndarray, shape: np.ndarray) -> Triangle:
    vertices = x[:2] + x[2] * shape
    return Triangle((float(x[0]), float(x[1])), float(x[2]), tuple(tuple(map(float, v)) for v in vertices))


class _Branches:
    """The branch and bound past the root (R01-01; spec 005, decision 14).

    A triangle inside the convex hull is inside the section when no side of the section enters it. A side and the
    triangle are two convex sets, so they do not overlap when one side of one of them separates them (the theorem of
    the separating axis): both ends of the side out of one of the three sides of the triangle, or the triangle on the
    inner or the outer side of the line of the side; five linear conditions on (pₓ, p_y, h). A triangle no side
    enters but whose centre is out of the section lies wholly in a recess: it is kept off a triangle of the recess
    that overlaps it, with six conditions (three sides of each). Each condition is a single row a · p + b · h ≤ c: of
    the vertices of a figure only the one that goes furthest counts (h ≥ 0).

    Best first: a branch waits with the h of its parent and the deepest side is the one branched on. A branch adds one
    condition its parent's triangle breaks, so its largest triangle lies on that condition: :func:`_on_plane` finds
    it without a general solver. The search goes on in the coordinates of the section moved to the centre of its box
    and divided by its size."""

    def __init__(self, polygon: np.ndarray, shape: np.ndarray, size: float) -> None:
        self.centre = (polygon.min(axis=0) + polygon.max(axis=0)) / 2.0
        self.size = size
        self.polygon = (polygon - self.centre) / size
        self.shape = shape
        hull_m, hull_c = _sides(convex_hull(self.polygon))
        self.hull = (hull_m, hull_c)
        self.root = _unit_rows(np.vstack([np.column_stack([hull_m, (shape @ hull_m.T).max(axis=0), hull_c]),
                                          [[0.0, 0.0, -1.0, 0.0]]]))
        self.table = _unit_rows(_side_conditions(self.polygon, shape))
        self.recesses: np.ndarray | None = None  # the triangles of the recesses, when first needed

    def search(self, root: np.ndarray, limit: int) -> Search:
        best: tuple[float, np.ndarray] | None = None
        pending: list[tuple[float, int, tuple[int, ...]]] = []
        order = itertools.count()

        def grow(x: np.ndarray | None, chosen: tuple[int, ...]) -> None:
            nonlocal best
            if x is None or x[2] <= INSIDE_TOL or (best is not None and x[2] <= best[0] * (1.0 + GAP)):
                return  # a triangle of no size, or one that cannot beat the best: prune
            options = self._options(x)
            if options is None:
                best = (float(x[2]), x)
                return
            for option in options:
                heapq.heappush(pending, (-float(x[2]), next(order), chosen + (option,)))

        grow(np.array([*(root[:2] - self.centre) / self.size, root[2] / self.size]), ())
        tried: set[frozenset] = set()
        programmes = 1
        while pending and programmes < limit:
            bound, _, chosen = pending[0]
            if best is not None and -bound <= best[0] * (1.0 + GAP):
                break  # no branch left can beat the best
            heapq.heappop(pending)
            key = frozenset(chosen)
            if key in tried:
                continue
            tried.add(key)
            programmes += 1
            grow(_on_plane(np.vstack([self.root, self.table[list(chosen[:-1])]]), self.table[chosen[-1]]), chosen)
        height = 0.0 if best is None else best[0]
        left = [-b for b, _, chosen in pending if frozenset(chosen) not in tried]
        bound = max([height, *left])
        proved = bound <= height * (1.0 + GAP) or bound <= INSIDE_TOL
        triangle = None
        if best is not None:
            x = best[1]
            triangle = _triangle(np.array([*(x[:2] * self.size + self.centre), x[2] * self.size]), self.shape)
        return Search(triangle, bound * self.size, programmes, proved)

    def _options(self, x: np.ndarray) -> range | tuple[int, ...] | None:
        """The rows of the conditions to branch on for the triangle of ``x`` (each breaks it), or None when it is
        inside the section; an empty tuple when nothing separates it (the recess could not be cut in triangles)."""

        vertices = x[:2] + x[2] * self.shape
        side = _deepest_side(self.polygon, vertices, INSIDE_TOL)
        if side is not None:
            return range(5 * side, 5 * side + 5)
        if _inside(self.polygon, vertices.mean(axis=0), INSIDE_TOL):
            return None
        if self.recesses is None:
            self.recesses = _recess_triangles(self.polygon, *self.hull)
            if len(self.recesses):
                self.table = np.vstack([self.table, _unit_rows(_recess_conditions(self.recesses, self.shape))])
        if not len(self.recesses):
            return ()
        # the triangle of a recess that overlaps it most (the least overlap along the six axes)
        tri_m, tri_c = _sides(vertices)
        reach = np.einsum("kj,rvj->rkv", tri_m, self.recesses).min(axis=2) - tri_c[None, :]  # ≤ 0: overlap along w_k
        overlap = np.column_stack([-reach, _recess_overlap(self.recesses, vertices)]).min(axis=1)
        which = int(np.argmax(overlap))
        if overlap[which] <= 0.0:
            return ()
        first = 5 * len(self.polygon) + 6 * which
        return range(first, first + 6)


def _unit_rows(rows: np.ndarray) -> np.ndarray:
    """Rows (a₀, a₁, b, c) of a · p + b · h ≤ c scaled so that (a₀, a₁, b) has unit length."""

    return rows / np.linalg.norm(rows[:, :3], axis=1)[:, None]


def _side_conditions(polygon: np.ndarray, shape: np.ndarray) -> np.ndarray:
    """(5 n, 4): for side j of the section, rows 5 j + k (k = 0, 1, 2) say both its ends are out of side k of the
    triangle; 5 j + 3, the triangle on the inner side of its line; 5 j + 4, on the outer side."""

    a, b = polygon, np.roll(polygon, -1, axis=0)
    n = len(polygon)
    tri_m, _ = _sides(shape)
    rows = np.empty((n, 5, 4))
    for k in range(3):
        w = tri_m[k]
        rows[:, k] = [w[0], w[1], float(w @ shape[k]), 0.0]
        rows[:, k, 3] = np.minimum(a @ w, b @ w)
    m, c = _sides(polygon)  # out of the section
    reach = shape @ m.T  # (3, n)
    rows[:, 3] = np.column_stack([m, reach.max(axis=0), c])
    rows[:, 4] = np.column_stack([-m, -reach.min(axis=0), -c])
    return rows.reshape(5 * n, 4)


def _recess_conditions(recesses: np.ndarray, shape: np.ndarray) -> np.ndarray:
    """(6 r, 4): for triangle i of a recess, rows 6 i + k (k = 0, 1, 2) say its three vertices are out of side k of
    the triangle of the wedge; 6 i + 3 + j, the triangle of the wedge out of its side j."""

    tri_m, _ = _sides(shape)
    rows = np.empty((len(recesses), 6, 4))
    for k in range(3):
        w = tri_m[k]
        rows[:, k] = [w[0], w[1], float(w @ shape[k]), 0.0]
        rows[:, k, 3] = (recesses @ w).min(axis=1)
    for i, triangle in enumerate(recesses):
        m, c = _sides(triangle)
        rows[i, 3:] = np.column_stack([-m, -(shape @ m.T).min(axis=0), -c])
    return rows.reshape(6 * len(recesses), 4)


def _recess_overlap(recesses: np.ndarray, vertices: np.ndarray) -> np.ndarray:
    """(r, 3): how far the triangle ``vertices`` reaches into each side of each triangle of a recess (≤ 0: none)."""

    out = np.empty((len(recesses), 3))
    for i, triangle in enumerate(recesses):
        m, c = _sides(triangle)
        out[i] = c - (vertices @ m.T).min(axis=0)
    return out


def _on_plane(rows: np.ndarray, new: np.ndarray) -> np.ndarray | None:
    """The point (pₓ, p_y, h) of largest h of {``rows`` · (p, h) ≤ c} that is on the plane of the row ``new``, or None
    when there is none. It is a vertex where two of ``rows`` meet that plane: all the pairs are solved at once and the
    largest h of those that keep every row is taken (the region is bounded: the rows of the hull and h ≥ 0 are in
    ``rows``)."""

    first, second = np.triu_indices(len(rows), 1)
    matrix = np.empty((len(first), 3, 3))
    matrix[:, 0] = new[:3]
    matrix[:, 1] = rows[first, :3]
    matrix[:, 2] = rows[second, :3]
    keep = np.abs(np.linalg.det(matrix)) > SINGULAR
    if not keep.any():
        return None
    right = np.column_stack([np.full(len(first), new[3]), rows[first, 3], rows[second, 3]])[keep]
    points = np.linalg.solve(matrix[keep], right[..., None])[..., 0]
    points = points[(points @ rows[:, :3].T - rows[:, 3] <= FEASIBLE).all(axis=1)]
    if not len(points):
        return None
    return points[int(np.argmax(points[:, 2]))]


def _recess_triangles(polygon: np.ndarray, hull_m: np.ndarray, hull_c: np.ndarray) -> np.ndarray:
    """(r, 3, 2): the recesses of the section (the convex hull less the section) cut in anticlockwise triangles. A
    recess is the chain of the section between two vertices on the contour of the hull with vertices inside it, closed
    by the hull (its lid)."""

    on_hull = np.flatnonzero((polygon @ hull_m.T - hull_c).max(axis=1) >= -INSIDE_TOL)
    n = len(polygon)
    triangles: list[np.ndarray] = []
    for a, b in zip(on_hull, np.append(on_hull[1:], on_hull[0] + n)):
        if b - a >= 2:
            # the section is on the left of its chain; the recess, on the right: the chain backwards is anticlockwise
            triangles += _ears(polygon[np.arange(a, b + 1) % n][::-1])
    return np.array(triangles).reshape(-1, 3, 2)


def _ears(points: np.ndarray) -> list[np.ndarray]:
    """The triangles of a simple anticlockwise polygon by clipping its ears (Meisters 1975: a polygon of more than
    three vertices has two ears). A vertex on the line of its neighbours goes without a triangle. If no ear is found
    (vertices almost aligned) it stops with the triangles it has: a recess not wholly covered only leaves a triangle
    in it unseparated, never lets a triangle out of the section pass (that test does not use the recesses)."""

    left = list(range(len(points)))
    triangles: list[np.ndarray] = []
    while len(left) > 3:
        for k in range(len(left)):
            i0, i1, i2 = left[k - 1], left[k], left[(k + 1) % len(left)]
            turn = _cross(points[i1] - points[i0], points[i2] - points[i0])
            if abs(turn) <= SINGULAR:
                left.pop(k)  # a vertex on the line of its neighbours: no area
                break
            if turn < 0.0:
                continue  # a reflex vertex is no ear
            ear = points[[i0, i1, i2]]
            m, c = _sides(ear)
            others = points[[j for j in left if j not in (i0, i1, i2)]]
            if len(others) and (others @ m.T - c <= SINGULAR).all(axis=1).any():
                continue  # another vertex in it
            triangles.append(ear)
            left.pop(k)
            break
        else:
            return triangles
    if len(left) == 3 and _cross(points[left[1]] - points[left[0]], points[left[2]] - points[left[0]]) > SINGULAR:
        triangles.append(points[left])
    return triangles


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


def _clip(polygon: np.ndarray, triangle: np.ndarray, tol: float) -> tuple[np.ndarray, np.ndarray]:
    """The part (t₀, t₁) of each side of the section inside the triangle shrunk by ``tol`` (Cyrus and Beck 1978): the
    side enters it when t₁ > t₀."""

    m, c = _sides(triangle)
    start = polygon
    step = np.roll(polygon, -1, axis=0) - polygon
    across = step @ m.T  # (n, 3)
    room = (c - tol)[None, :] - start @ m.T
    flat = np.abs(across) < 1e-300
    with np.errstate(divide="ignore", invalid="ignore"):
        t = room / np.where(flat, 1.0, across)
    t0 = np.where(across < 0.0, t, -np.inf).max(axis=1).clip(min=0.0)
    t1 = np.where(across > 0.0, t, np.inf).min(axis=1).clip(max=1.0)
    t1 = np.where((flat & (room < 0.0)).any(axis=1), -np.inf, t1)
    return t0, t1


def _cutting_side(polygon: np.ndarray, triangle: np.ndarray, tol: float) -> int | None:
    """A side of the section (its index) that enters the triangle shrunk by ``tol``, or None: then the
    triangle is inside the section or wholly out of it (its centre says which)."""

    t0, t1 = _clip(polygon, triangle, tol)
    entering = np.flatnonzero(t1 - t0 > 0.0)
    return int(entering[0]) if len(entering) else None


def _deepest_side(polygon: np.ndarray, triangle: np.ndarray, tol: float) -> int | None:
    """R01-01: the side of the section that enters the triangle shrunk by ``tol`` deepest (the least distance to the
    sides of the triangle, at the ends and the middle of its part inside), or None when none enters."""

    t0, t1 = _clip(polygon, triangle, tol)
    entering = np.flatnonzero(t1 - t0 > 0.0)
    if not len(entering):
        return None
    m, c = _sides(triangle)
    start = polygon[entering]
    step = np.roll(polygon, -1, axis=0)[entering] - start
    depth = np.full(len(entering), -np.inf)
    for t in (t0[entering], t1[entering], (t0[entering] + t1[entering]) / 2.0):
        points = start + t[:, None] * step
        depth = np.maximum(depth, (c[None, :] - points @ m.T).min(axis=1))
    return int(entering[int(np.argmax(depth))])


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
