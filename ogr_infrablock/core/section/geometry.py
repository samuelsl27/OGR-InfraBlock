# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The plane geometry of the section of the excavation (spec 002; plan, «La geometría 2D se escribe
aquí» and «Cálculos relativos al centro»).

A section is a closed polygon given by its vertices ``[(x, y), …]`` in the local coordinates of
spec 002, RF-1 (metres): the last vertex joins the first, which is never repeated. Every function
here is pure and takes any sequence of pairs.

Every product of coordinates is made relative to the centre of the box of the points: with UTM
coordinates (10⁶ m) the absolute products would lose six significant figures, and a section of
10 m would show crossings that are not there (RF-2: the coordinates themselves are never moved).
Tolerances are relative to the diagonal of that box.
"""

from __future__ import annotations

import math
from typing import Iterable, Sequence

Point = tuple[float, float]


def _floats(points: Iterable) -> list[Point]:
    return [(float(x), float(y)) for x, y in points]


# ------------------------------------------------------------ measures (T1)


def bounds(points: Sequence) -> tuple[float, float, float, float]:
    """(x min, y min, x max, y max) of the points."""

    xs = [float(p[0]) for p in points]
    ys = [float(p[1]) for p in points]
    return min(xs), min(ys), max(xs), max(ys)


def centre(points: Sequence) -> Point:
    """The centre of the box of the points: the origin of every product made here."""

    x0, y0, x1, y1 = bounds(points)
    return 0.5 * (x0 + x1), 0.5 * (y0 + y1)


def diagonal(points: Sequence) -> float:
    """The diagonal of the box of the points: the size tolerances are relative to."""

    x0, y0, x1, y1 = bounds(points)
    return math.hypot(x1 - x0, y1 - y0)


def _relative(points: Sequence) -> tuple[list[Point], Point]:
    pts = _floats(points)
    cx, cy = centre(pts)
    return [(x - cx, y - cy) for x, y in pts], (cx, cy)


def signed_area(points: Sequence) -> float:
    """The area with sign of the closed polygon, positive when it runs anticlockwise (the shoelace
    formula, Gauss; relative to the centre)."""

    rel, _ = _relative(points)
    n = len(rel)
    return 0.5 * math.fsum(rel[i][0] * rel[(i + 1) % n][1] - rel[(i + 1) % n][0] * rel[i][1] for i in range(n))


def area(points: Sequence) -> float:
    return abs(signed_area(points))


#: a vertex that turns the other way by less than this sine is on a straight line (R01-01)
STRAIGHT_TOL = 1e-9


def is_convex(points: Sequence) -> bool:
    """Whether the closed polygon turns one way at every vertex, that of its area, within :data:`STRAIGHT_TOL`
    (R01-01 of the first review: the search of the face of an end wedge changed for the sections that are not)."""

    rel, _ = _relative(points)
    n = len(rel)
    sense = 1.0 if signed_area(points) >= 0.0 else -1.0
    for i in range(n):
        (ax, ay), (bx, by), (cx, cy) = rel[i - 1], rel[i], rel[(i + 1) % n]
        ux, uy, vx, vy = bx - ax, by - ay, cx - bx, cy - by
        if sense * (ux * vy - uy * vx) < -STRAIGHT_TOL * math.hypot(ux, uy) * math.hypot(vx, vy):
            return False
    return True


def perimeter(points: Sequence) -> float:
    """The length of the closed polygon, the last vertex back to the first."""

    pts = _floats(points)
    n = len(pts)
    return math.fsum(math.hypot(pts[(i + 1) % n][0] - pts[i][0], pts[(i + 1) % n][1] - pts[i][1]) for i in range(n))


def centroid(points: Sequence) -> Point:
    """The centroid of the area of the closed polygon (the shoelace formula weighted by the centroid
    of each triangle; relative to the centre). For a polygon with no area, the centre of its box."""

    rel, (cx, cy) = _relative(points)
    n = len(rel)
    cross = [rel[i][0] * rel[(i + 1) % n][1] - rel[(i + 1) % n][0] * rel[i][1] for i in range(n)]
    twice = math.fsum(cross)
    if twice == 0.0:
        return cx, cy
    sx = math.fsum((rel[i][0] + rel[(i + 1) % n][0]) * cross[i] for i in range(n))
    sy = math.fsum((rel[i][1] + rel[(i + 1) % n][1]) * cross[i] for i in range(n))
    return cx + sx / (3.0 * twice), cy + sy / (3.0 * twice)


# ------------------------------------------------------------ canonical form (T1: RF-20, RF-22)


def canonical(points: Sequence) -> tuple[Point, ...]:
    """The polygon anticlockwise (RF-20), starting at the vertex of least X and, among equal X, of
    least Y (RF-22): vertex n is then the n-th stored and segment n runs from vertex n to n + 1."""

    pts = _floats(points)
    if signed_area(pts) < 0.0:
        pts.reverse()
    first = min(range(len(pts)), key=lambda i: pts[i])
    return tuple(pts[first:] + pts[:first])


def segments(points: Sequence) -> tuple[tuple[Point, Point], ...]:
    """The segments of the closed polygon in order: segment k (from 0) joins vertex k to k + 1."""

    pts = _floats(points)
    n = len(pts)
    return tuple((pts[i], pts[(i + 1) % n]) for i in range(n))


# ------------------------------------------------------------ crossings and contacts (T2: RF-19)

#: two points closer than this fraction of the diagonal are the same point (a contact)
CONTACT_TOL = 1e-9


def _point_segment(px, py, ax, ay, bx, by):
    """Distance from the points P to the segments AB (arrays of the same shape) and the closest
    points on them."""

    import numpy as np

    dx, dy = bx - ax, by - ay
    length2 = dx * dx + dy * dy
    with np.errstate(invalid="ignore", divide="ignore"):
        t = np.where(length2 > 0.0, ((px - ax) * dx + (py - ay) * dy) / length2, 0.0)
    t = np.clip(t, 0.0, 1.0)
    qx, qy = ax + t * dx, ay + t * dy
    return np.hypot(px - qx, py - qy), qx, qy


def crossings(points: Sequence, rel_tol: float = CONTACT_TOL) -> list[tuple[int, int, Point]]:
    """Where the closed polygon crosses or touches itself (RF-19): ``(i, j, (x, y))`` with the
    segments i < j (from 0) and the point, ordered by (i, j); empty for a simple polygon.

    Two segments that do not share a vertex meet when they cross or when an end of one is within
    ``rel_tol`` of the diagonal of the other (a figure of eight that touches at a vertex is refused
    too: spec 002, casos límite). Two consecutive segments meet when the second turns back over the
    first (a spike); the point given is then their common vertex. One segment against all the
    others at a time, with NumPy: n steps of O(n) (plan, «Rendimiento con 2000 vértices»)."""

    import numpy as np

    rel, (cx, cy) = _relative(points)
    n = len(rel)
    if n < 3:
        return []
    eps = rel_tol * diagonal(rel)
    p = np.array(rel)
    a, b = p, np.roll(p, -1, axis=0)  # segment k: a[k] -> b[k]
    found: list[tuple[int, int, Point]] = []
    # consecutive segments k and k + 1: a spike when the turn at their common vertex is back on itself
    for k in range(n):
        j = (k + 1) % n
        ux, uy = a[k] - b[k]          # back along segment k from the common vertex
        vx, vy = b[j] - a[j]          # forward along segment k + 1
        lu, lv = math.hypot(ux, uy), math.hypot(vx, vy)
        if lu == 0.0 or lv == 0.0:
            continue
        sine = (ux * vy - uy * vx) / (lu * lv)
        cosine = (ux * vx + uy * vy) / (lu * lv)
        if abs(sine) * min(lu, lv) <= eps and cosine > 0.0:
            i0, j0 = min(k, j), max(k, j)
            found.append((i0, j0, (float(b[k][0]) + cx, float(b[k][1]) + cy)))
    # segments that share no vertex
    for i in range(n - 2):
        last = n if i > 0 else n - 1  # segment 0 and segment n - 1 share vertex 0
        js = np.arange(i + 2, last)
        if js.size == 0:
            continue
        ax, ay, bx, by = a[i][0], a[i][1], b[i][0], b[i][1]
        cx_, cy_, dx_, dy_ = a[js, 0], a[js, 1], b[js, 0], b[js, 1]
        ex, ey = bx - ax, by - ay
        fx, fy = dx_ - cx_, dy_ - cy_
        d1 = fx * (ay - cy_) - fy * (ax - cx_)   # side of A from CD
        d2 = fx * (by - cy_) - fy * (bx - cx_)   # side of B from CD
        d3 = ex * (cy_ - ay) - ey * (cx_ - ax)   # side of C from AB
        d4 = ex * (dy_ - ay) - ey * (dx_ - ax)   # side of D from AB
        proper = (((d1 > 0) & (d2 < 0)) | ((d1 < 0) & (d2 > 0))) & (((d3 > 0) & (d4 < 0)) | ((d3 < 0) & (d4 > 0)))
        # contacts: an end of one within eps of the other
        full = np.full(js.shape, 1.0)
        dist_c, qcx, qcy = _point_segment(cx_, cy_, ax * full, ay * full, bx * full, by * full)
        dist_d, qdx, qdy = _point_segment(dx_, dy_, ax * full, ay * full, bx * full, by * full)
        dist_a, qax, qay = _point_segment(ax * full, ay * full, cx_, cy_, dx_, dy_)
        dist_b, qbx, qby = _point_segment(bx * full, by * full, cx_, cy_, dx_, dy_)
        dists = np.vstack([dist_c, dist_d, dist_a, dist_b])
        touch = dists.min(axis=0) <= eps
        for m in np.nonzero(proper | touch)[0]:
            if proper[m] and not touch[m]:
                t = d1[m] / (d1[m] - d2[m])
                x, y = ax + t * ex, ay + t * ey
            else:
                which = int(np.argmin(dists[:, m]))
                x, y = ((cx_[m], cy_[m]), (dx_[m], dy_[m]), (ax, ay), (bx, by))[which]
            found.append((i, int(js[m]), (float(x) + cx, float(y) + cy)))
    found.sort(key=lambda item: item[:2])
    return found


# ------------------------------------------------------------ simplify, clean up, project (T7: RF-12, RF-16, RF-17)

#: the default tolerance of Simplify and Clean Up, as a fraction of the diagonal (the owner's
#: decision of 2026-12-08)
DEFAULT_TOL = 1e-4


def default_tolerance(points: Sequence) -> float:
    """The tolerance «Simplify Boundary» and «Geometry Cleanup» propose: 1e-4 of the diagonal."""

    return DEFAULT_TOL * diagonal(points)


def _deviations(rel: list[Point]):
    """The distance of each vertex to the line through its two neighbours (to the previous one when
    the two neighbours are the same point)."""

    import numpy as np

    p = np.array(rel)
    prev, nxt = np.roll(p, 1, axis=0), np.roll(p, -1, axis=0)
    ux, uy = nxt[:, 0] - prev[:, 0], nxt[:, 1] - prev[:, 1]
    wx, wy = p[:, 0] - prev[:, 0], p[:, 1] - prev[:, 1]
    length = np.hypot(ux, uy)
    with np.errstate(invalid="ignore", divide="ignore"):
        line = np.abs(ux * wy - uy * wx) / length
    return np.where(length > 0.0, line, np.hypot(wx, wy))


def simplify(points: Sequence, tolerance: float) -> tuple[list[Point], int]:
    """RF-16: remove, one at a time and the nearest first, the vertices closer than ``tolerance`` to
    the line of their two neighbours, never leaving fewer than three. The vertices kept and how many
    went."""

    pts = _floats(points)
    rel, (cx, cy) = _relative(pts)
    removed = 0
    while len(rel) > 3:
        d = _deviations(rel)
        k = int(d.argmin())
        if not d[k] < tolerance:
            break
        del rel[k], pts[k]
        removed += 1
    return pts, removed


def cleanup(points: Sequence, tolerance: float) -> tuple[list[Point], int, int]:
    """RF-17: join in their middle the consecutive vertices closer than ``tolerance`` (the closest
    pair first), then remove the collinear ones (:func:`simplify` with the same tolerance). The
    vertices kept, how many were joined and how many removed."""

    pts = _floats(points)
    joined = 0
    while len(pts) > 3:
        n = len(pts)
        gaps = [math.hypot(pts[(i + 1) % n][0] - pts[i][0], pts[(i + 1) % n][1] - pts[i][1]) for i in range(n)]
        k = min(range(n), key=gaps.__getitem__)
        if not gaps[k] < tolerance:
            break
        a, b = pts[k], pts[(k + 1) % n]
        middle = (0.5 * (a[0] + b[0]), 0.5 * (a[1] + b[1]))
        pts[k] = middle
        del pts[(k + 1) % n]
        joined += 1
    pts, removed = simplify(pts, tolerance)
    return pts, joined, removed


def nearest_segment(points: Sequence, point: Point) -> tuple[int, Point]:
    """RF-12: the segment (from 0) of the closed polygon nearest to ``point`` and the projection of
    the point on it."""

    import numpy as np

    rel, (cx, cy) = _relative(points)
    p = np.array(rel)
    a, b = p, np.roll(p, -1, axis=0)
    px, py = float(point[0]) - cx, float(point[1]) - cy
    dist, qx, qy = _point_segment(np.full(len(p), px), np.full(len(p), py), a[:, 0], a[:, 1], b[:, 0], b[:, 1])
    k = int(dist.argmin())
    return k, (float(qx[k]) + cx, float(qy[k]) + cy)
