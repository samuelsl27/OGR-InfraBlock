# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Where the largest perimeter wedge of a code sits, in the plane of the section (spec 005, RF-1 to RF-5;
plan, «El vértice de la cuña máxima de perímetro se halla en 2D» and «La región de la cuña en la sección»).

The joint pyramid of a code is the cone {v : aᵢ · v ≤ 0}, aᵢ the outward normals of the three half-spaces of
the code (OGR-CoreBlock 004, ``code_half_spaces``); its edges are aᵢ × aⱼ turned so that the third normal
leaves them inside (Goodman and Shi 1985, ch. 8). A wedge of the code is the part of the rock inside a
translate of that cone, apex p, that the excavation closes off; the excavation is the section extruded
along the axis Z. Projected on the plane of the section the cone is a plane cone; when it is 180° or more
wide, the pyramid holds the direction of the axis and the wedge never closes (a prismatic wedge, not
computed: decision 7). Otherwise every ray of the cone from p meets the section if and only if the cone holds
the section, and the largest wedge is that of the smallest translate of the plane cone that holds it: each of
its two sides touches the section at a vertex, nA · p = min nA · v and nB · p = min nB · v (nA, nB the inner
normals of its sides). This is the maximum key block of block theory as the theory manual of the reference
program applies it (§7: 3.375 m³ for the roof wedge of its 3 × 3 m tunnel).

A ray from p that meets the convex hull of the section meets the section too: it goes in through the hull,
or through the lid of a recess and then hits the section inside it (decision 5). So the apex is the same for
a section that is not convex, and the wedge takes the rock of the recesses between p and the excavation: its
region in the section is the polygon p → A → (the chain of the section that faces p) → B → p, with A and B
the vertices the sides touch. The region is cut into triangles (ear clipping), the convex parts OGR-CoreBlock
puts together (spec 004, RF-19).

Lengths in metres, in the local axes X, Y of the section (spec 003); directions without unit.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

import numpy as np
from ogr_coreblock.geometry import code_half_spaces

#: an angle within this of 180° (or a direction within this of the axis), in degrees, is the limit of a
#: prismatic wedge: the angular tolerance of «parallel» of OGR-CoreBlock 002
ANGLE_TOL = 1e-4
#: two values of n · v within this fraction of the size of the section are the same contact
CONTACT_TOL = 1e-9
#: a region whose area is below this fraction of the square of the size of the section is no wedge
AREA_TOL = 1e-12

#: decision 25: two edges seen within this angle of each other (radians) are seen on one line
SAME_LINE = 1e-6
#: decision 25: the dot product of two directions that is zero but for the rounding
DOT_TOL = 1e-12

#: the pairs of joints of the three edges of a pyramid, (i, j, k): the edge of i and j, k the third
EDGE_PAIRS = ((0, 1, 2), (0, 2, 1), (1, 2, 0))


@dataclass(frozen=True)
class Pyramid:
    """The joint pyramid of a code (spec 005, RF-1): ``normals`` (3, 3), the outward unit normals aᵢ of the
    half-spaces of the three joints (global axes x East, y North, z up); ``edges`` (3, 3), its unit edges
    from the apex into the wedge, in the order of :data:`EDGE_PAIRS` (joints 1-2, 1-3, 2-3)."""

    code: int
    normals: np.ndarray
    edges: np.ndarray


def code_text(code: int) -> str:
    """«011»: joint 1 first, 1 for its lower half-space (RF-3)."""

    return format(int(code), "03b")


def pyramid(joint_normals: np.ndarray, code: int) -> Pyramid:
    """The joint pyramid of ``code`` (0 to 7) of three joints given by their upward normals (3, 3)
    (``plane_normal`` of OGR-CoreBlock 002). The three normals must be independent (no two joints parallel:
    spec 004, RF-29)."""

    normals = np.asarray(code_half_spaces(np.asarray(joint_normals, dtype=float), np.zeros(3), int(code)).normals[0])
    edges = []
    for i, j, k in EDGE_PAIRS:
        edge = np.cross(normals[i], normals[j])
        edge /= np.linalg.norm(edge)
        if normals[k] @ edge > 0.0:
            edge = -edge
        edges.append(edge)
    return Pyramid(int(code), normals, np.array(edges))


def apex_angle(pyramid_: Pyramid, frame: np.ndarray, end: bool = False) -> float:
    """RF-12 (decision 25): the apex angle of a wedge, in degrees, the one the minimum wedge size compares.

    For each edge of the pyramid, the angle between the edge and the plane of the opposite joint, asin |ê · â| (Priest
    1985), or 180° minus it when the projection of the edge on that plane does not go towards the next edge (their dot
    product is not positive); the least of the three. The next edge is the following one as the three are seen on the
    section of ``frame`` (the local axes X, Y, Z as rows), clockwise for a perimeter wedge and anticlockwise for an end
    wedge (``end``). When two edges are seen on one line (a joint parallel to the axis) or one as a point, the order is
    not defined: the least of the two orders.

    Which angle and which next edge are not in any publication: they were found from the results of the reference
    program (decision 25 gives how many wedges agree)."""

    edges = [None, None, None]  # edges[k]: the one opposite to joint k
    for edge, (_, _, k) in zip(pyramid_.edges, EDGE_PAIRS):
        edges[k] = edge
    edges = np.array(edges)
    normals = pyramid_.normals
    seen = edges @ np.asarray(frame, dtype=float)[:2].T
    turns = [math.atan2(y, x) for x, y in seen]
    order = sorted(range(3), key=turns.__getitem__, reverse=not end)
    after = {order[i]: order[(i + 1) % 3] for i in range(3)}
    orders = [after]
    if (any(math.hypot(x, y) <= math.sin(math.radians(ANGLE_TOL)) for x, y in seen)
            or any(abs(math.remainder(turns[a] - turns[b], 2.0 * math.pi)) < SAME_LINE for a, b in after.items())):
        orders.append({b: a for a, b in after.items()})
    least = 180.0
    for k in range(3):
        across = float(edges[k] @ normals[k])
        angle = math.degrees(math.asin(min(1.0, abs(across))))
        projection = edges[k] - across * normals[k]
        for following in orders:
            towards = float(projection @ edges[following[k]]) > DOT_TOL
            least = min(least, angle if towards else 180.0 - angle)
    return least


# ------------------------------------------------------------ the plane cone (RF-2, RF-3)


@dataclass(frozen=True)
class PlaneCone:
    """The projection of a joint pyramid on the plane of the section: the rays ``side_a`` and ``side_b``
    (unit, local x, y) with the cone between them, anticlockwise from A to B, less than 180° wide."""

    side_a: np.ndarray
    side_b: np.ndarray

    @property
    def normal_a(self) -> np.ndarray:
        """The inner normal of side A (towards B)."""

        return np.array([-self.side_a[1], self.side_a[0]])

    @property
    def normal_b(self) -> np.ndarray:
        """The inner normal of side B (towards A)."""

        return np.array([self.side_b[1], -self.side_b[0]])


def plane_cone(pyramid_: Pyramid, frame: np.ndarray) -> PlaneCone | None:
    """The projection of the pyramid on the plane of the section of ``frame`` (the local axes X, Y, Z as
    rows), or None when the wedge is prismatic: an edge along the axis, or a cone 180° or more wide (RF-3)."""

    frame = np.asarray(frame, dtype=float)
    flat = pyramid_.edges @ frame[:2].T  # (3, 2): the local x, y of each edge
    size = np.linalg.norm(flat, axis=1)
    if (size <= math.sin(math.radians(ANGLE_TOL))).any():
        return None
    angles = np.degrees(np.arctan2(flat[:, 1], flat[:, 0])) % 360.0
    order = np.argsort(angles)
    ordered = angles[order]
    gaps = [(ordered[(i + 1) % 3] - ordered[i]) % 360.0 for i in range(3)]
    widest = int(np.argmax(gaps))
    if gaps[widest] <= 180.0 + ANGLE_TOL:
        return None
    # the cone goes anticlockwise from the edge after the widest gap to the one before it
    side_a = flat[order[(widest + 1) % 3]] / size[order[(widest + 1) % 3]]
    side_b = flat[order[widest]] / size[order[widest]]
    return PlaneCone(side_a, side_b)


# ------------------------------------------------------------ the region of the wedge (RF-1, RF-2, RF-5)


@dataclass(frozen=True)
class Region:
    """Where the wedge is in the section (local x, y, metres): its ``apex`` p and its ``outline``, the polygon
    p → A → … → B, anticlockwise, with collinear vertices removed. ``edge_segments[k]`` are the segments of
    the section (numbered from 1, spec 002, RF-22) that edge k of the outline (from vertex k to k + 1) lies
    on, empty for the two sides of the cone (edges 0 and the last); ``triangles`` are its convex parts, as
    indices of the outline; ``segments``, every segment the wedge rests on."""

    apex: tuple[float, float]
    outline: tuple[tuple[float, float], ...]
    edge_segments: tuple[tuple[int, ...], ...]
    triangles: tuple[tuple[int, int, int], ...]

    @property
    def segments(self) -> tuple[int, ...]:
        return tuple(sorted({s for group in self.edge_segments for s in group}))


def _cross(u, v) -> float:
    return float(u[0] * v[1] - u[1] * v[0])


def _area(points) -> float:
    n = len(points)
    return 0.5 * math.fsum(_cross(points[i], points[(i + 1) % n]) for i in range(n))


def apex_of(vertices: np.ndarray, cone: PlaneCone) -> tuple[np.ndarray, int, int]:
    """RF-2: the apex p of the smallest translate of ``cone`` that holds the section, and the vertices A and
    B (indices) its sides touch; of several on a side, the nearest to p."""

    reach_a, reach_b = vertices @ cone.normal_a, vertices @ cone.normal_b
    apex = np.linalg.solve(np.array([cone.normal_a, cone.normal_b]), np.array([reach_a.min(), reach_b.min()]))
    tol = CONTACT_TOL * float(np.ptp(vertices, axis=0).max())
    on_a = np.flatnonzero(reach_a <= reach_a.min() + tol)
    on_b = np.flatnonzero(reach_b <= reach_b.min() + tol)
    touch_a = int(min(on_a, key=lambda i: float((vertices[i] - apex) @ cone.side_a)))
    touch_b = int(min(on_b, key=lambda i: float((vertices[i] - apex) @ cone.side_b)))
    return apex, touch_a, touch_b


def region(section: Sequence[Sequence[float]], cone: PlaneCone) -> Region | None:
    """RF-1, RF-5: the region of the largest wedge of ``cone`` in ``section`` (its vertices in canonical
    form, anticlockwise: spec 002, RF-20), or None when it has no area (a corner of the section narrower
    than the cone holds the apex)."""

    vertices = np.asarray(section, dtype=float)
    n = len(vertices)
    apex, touch_a, touch_b = apex_of(vertices, cone)
    if touch_a == touch_b:
        return None
    # the two chains of the section from A to B: the one that faces p gives the smaller region
    chains = []
    for step in (-1, 1):
        chain, i = [touch_a], touch_a
        while i != touch_b:
            i = (i + step) % n
            chain.append(i)
        polygon = [apex] + [vertices[i] for i in chain]
        chains.append((abs(_area(polygon)), chain))
    chain = min(chains, key=lambda item: item[0])[1]
    size = float(np.ptp(vertices, axis=0).max())
    points = [tuple(map(float, apex))] + [tuple(map(float, vertices[i])) for i in chain]
    groups: list[tuple[int, ...]] = [()]  # edge 0: side A of the cone
    for a, b in zip(chain, chain[1:]):
        # segment k (from 1) joins the vertices of index k − 1 and k
        groups.append((a + 1,) if (a + 1) % n == b else (b + 1,))
    groups.append(())  # the last edge: side B
    if abs(_area(points)) <= AREA_TOL * size * size:
        return None
    if _area(points) < 0.0:  # anticlockwise, keeping p first
        points = [points[0]] + points[:0:-1]
        groups = [()] + [groups[k] for k in range(len(groups) - 2, 0, -1)] + [()]
    points, groups = _without_collinear(points, groups)
    return Region(points[0], tuple(points), tuple(groups), tuple(triangulate(points)))


def apex_height(section: Sequence[Sequence[float]], apex: Sequence[float]) -> float:
    """RF-12: the shortest distance, in the plane of the section, from the apex to the contour of the
    excavation (the reference's help, «Apex Height»). Metres."""

    a = np.asarray(section, dtype=float)
    b = np.roll(a, -1, axis=0)
    p = np.asarray(apex, dtype=float)
    step = b - a
    t = np.clip(np.einsum("ij,ij->i", p - a, step) / np.einsum("ij,ij->i", step, step), 0.0, 1.0)
    return float(np.linalg.norm(p - (a + t[:, None] * step), axis=1).min())


def _without_collinear(points: list, groups: list) -> tuple[list, list]:
    """The outline without the vertices where it goes on straight (a vertex of the section between two
    segments on one line): the edge that takes their place lies on both segments."""

    changed = True
    while changed and len(points) > 3:
        changed = False
        n = len(points)
        for k in range(1, n):  # never the apex
            before, here, after = (np.array(points[(k - 1) % n]), np.array(points[k]), np.array(points[(k + 1) % n]))
            u, v = here - before, after - here
            if abs(_cross(u, v)) <= 1e-12 * np.linalg.norm(u) * np.linalg.norm(v) and u @ v > 0.0:
                # the edges k − 1 and k become one
                merged = tuple(sorted(set(groups[k - 1]) | set(groups[k])))
                points = points[:k] + points[k + 1:]
                groups = groups[:k - 1] + [merged] + groups[k + 1:]
                changed = True
                break
    return points, groups


def triangulate(points: Sequence[Sequence[float]]) -> list[tuple[int, int, int]]:
    """The triangles of a simple polygon given anticlockwise, by ear clipping (Meisters 1975): an ear is a
    convex vertex whose triangle holds no other vertex, inside or on the diagonal. Indices of ``points``."""

    p = [np.asarray(point, dtype=float) for point in points]
    size = max(float(np.ptp(np.array(p), axis=0).max()), 1e-300)
    eps = 1e-12 * size * size
    left = list(range(len(p)))
    triangles = []
    while len(left) > 3:
        n = len(left)
        for k in range(n):
            i0, i1, i2 = left[k - 1], left[k], left[(k + 1) % n]
            a, b, c = p[i0], p[i1], p[i2]
            if _cross(b - a, c - b) <= eps:
                continue
            if any(_inside_or_on(p[j], a, b, c, eps) for j in left if j not in (i0, i1, i2)):
                continue
            triangles.append((i0, i1, i2))
            left.pop(k)
            break
        else:  # no ear: only possible with a polygon that is not simple
            raise ValueError("the region of the wedge is not a simple polygon")
    triangles.append(tuple(left))
    return triangles


def _inside_or_on(q, a, b, c, eps) -> bool:
    return _cross(b - a, q - a) >= -eps and _cross(c - b, q - b) >= -eps and _cross(a - c, q - c) >= -eps


# ------------------------------------------------------------ the region of a scaled wedge (spec 010, RF-7)


def _first_hit(vertices: np.ndarray, origin: np.ndarray, direction: np.ndarray,
               eps: float) -> tuple[int, float, np.ndarray] | None:
    """The first point where the ray ``origin`` + t ``direction`` (t > 0) meets the contour of the section: the
    index of the side it meets (from vertex i to i + 1), where on it (0 to 1) and the point."""

    # spec 012, decision 48 (R01-13): every side at once, with the same arithmetic as one by one (the same products and
    # differences of each side, and the first side of least t)
    step = np.roll(vertices, -1, axis=0) - vertices
    denom = direction[0] * step[:, 1] - direction[1] * step[:, 0]
    lengths = np.array([float(np.linalg.norm(side)) for side in step])
    offset = vertices - origin
    across = ~(np.abs(denom) <= 1e-15 * lengths)  # not parallel to the side
    with np.errstate(divide="ignore", invalid="ignore"):
        t = (offset[:, 0] * step[:, 1] - offset[:, 1] * step[:, 0]) / denom
        u = (offset[:, 0] * direction[1] - offset[:, 1] * direction[0]) / denom
    hits = np.flatnonzero(across & (t > eps) & (u >= -1e-12) & (u <= 1.0 + 1e-12))
    if not len(hits):
        return None
    i = int(hits[np.argmin(t[hits])])
    return i, min(max(float(u[i]), 0.0), 1.0), origin + float(t[i]) * direction


def _chain(vertices: np.ndarray, hit_a, hit_b, forwards: bool) -> tuple[list, list]:
    """The points from A′ to B′ along the section, forwards (vertex i + 1, i + 2, …) or backwards, and the segment of
    each side between them (side i, from vertex i to i + 1, is segment i + 1)."""

    n = len(vertices)
    (side_a, at_a, point_a), (side_b, at_b, point_b) = hit_a, hit_b
    points, groups = [point_a], []
    if side_a == side_b and (at_a <= at_b if forwards else at_a >= at_b):
        return points + [point_b], [(side_a + 1,)]
    groups.append((side_a + 1,))
    k = (side_a + 1) % n if forwards else side_a
    last = side_b if forwards else (side_b + 1) % n
    for _ in range(n + 1):
        points.append(vertices[k])
        if k == last:
            break
        groups.append(((k % n) + 1,) if forwards else (((k - 1) % n) + 1,))
        k = (k + 1) % n if forwards else (k - 1) % n
    groups.append((side_b + 1,))
    return points + [point_b], groups


def region_from_apex(section: Sequence[Sequence[float]], cone: PlaneCone, apex: Sequence[float]) -> Region | None:
    """Spec 010, RF-7 (decision 7): the region of the wedge of the cone ``cone`` with its apex at ``apex`` (local x,
    y), an apex inside the region of the largest wedge: its two sides go from the apex to the first points A′ and B′
    where they meet the section, and the chain of the section between them that faces the apex closes it, as
    :func:`region` closes the largest one. A wedge so scaled is the rock between its apex and the excavation; the rock
    of a recess beyond the opening, seen from the apex, is not of it. None when it has no area."""

    vertices = np.asarray(section, dtype=float)
    q = np.asarray(apex, dtype=float)
    size = float(np.ptp(vertices, axis=0).max())
    eps = CONTACT_TOL * size
    hit_a = _first_hit(vertices, q, cone.side_a, eps)
    hit_b = _first_hit(vertices, q, cone.side_b, eps)
    if hit_a is None or hit_b is None:
        return None
    options = []
    for forwards in (True, False):
        chain, groups = _chain(vertices, hit_a, hit_b, forwards)
        points = [q] + chain
        options.append((abs(_area(points)), points, [()] + groups + [()]))
    _, points, groups = min(options, key=lambda item: item[0])
    points = [tuple(map(float, point)) for point in points]
    if abs(_area(points)) <= AREA_TOL * size * size:
        return None
    if _area(points) < 0.0:  # anticlockwise, keeping the apex first
        points = [points[0]] + points[:0:-1]
        groups = [()] + [groups[k] for k in range(len(groups) - 2, 0, -1)] + [()]
    points, groups = _without_repeated(points, groups, eps)
    points, groups = _without_collinear(points, groups)
    if len(points) < 3:
        return None
    try:
        triangles = triangulate(points)
    except ValueError:
        return None
    return Region(points[0], tuple(points), tuple(groups), tuple(triangles))


def _without_repeated(points: list, groups: list, eps: float) -> tuple[list, list]:
    """Without a vertex that repeats the next (a side of no length, where a side of the cone meets the section at a
    vertex): the side before it goes on to the next vertex. Never the apex."""

    k = 1
    while k < len(points) and len(points) > 3:
        after = (k + 1) % len(points)
        if after != 0 and float(np.linalg.norm(np.subtract(points[after], points[k]))) <= eps:
            points = points[:k] + points[k + 1:]
            groups = groups[:k] + groups[k + 1:]
            continue
        k += 1
    return points, groups
