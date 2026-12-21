# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The interpolation of the grid of water pressures at any points of the section (spec 007, RF-12, RF-13; plan,
«La interpolación es un objeto que se construye una vez»).

:func:`interpolator` builds, once for the values of a grid, what gives the value at points X, Y of the section
and which of them needed the secondary methods. The methods (decisions 3, 11 and 12 of the spec):

- **thin plate spline** (Duchon 1976): f(p) = a₀ + a₁x + a₂y + Σ wᵢ φ(|p − pᵢ|), φ(r) = r² ln r, through every
  point, with Σ wᵢ = Σ wᵢxᵢ = Σ wᵢyᵢ = 0 — the zero tension limit of the splines of Franke (1985) that the
  reference program cites (it gives no tension); SciPy's ``RBFInterpolator`` with that kernel and degree 1;
- **local thin plate spline** (Franke 1982): the same through the 10 points nearest to each point; with fewer
  than 11 points, the global one (the help of the reference program);
- **Chugh** (Chugh 1981): the nearest point of the grid in each quadrant around the point, a plane through each
  three of the four and the mean of the four values; **modified Chugh**: only the planes whose triangle holds the
  point. The quadrants are half open, so that every point of the grid falls in one: I x > 0, y ≥ 0; II x ≤ 0,
  y > 0; III x < 0, y ≤ 0; IV x ≥ 0, y < 0 (relative to the point). Three points on a line give no plane;
- **Delaunay**: the triangle of the Delaunay triangulation that holds the point, linear in it;
- **inverse distance** (Shepard 1968): Σ (Fᵢ / dᵢ²) / Σ (1 / dᵢ²), the value of a point of the grid on it;
- **linear by elevation**: linear in y between the nearest point of the grid above and below, the value of the
  highest or of the lowest beyond them; several points at one elevation take the mean of their values.

Where the method chosen gives no value (out of the convex hull, a quadrant without points, no triangle that holds
the point, a spline that cannot be formed), the local thin plate spline, and if it cannot either, the inverse
distance (RF-13; the help of the reference program, «Secondary Interpolation Methods»). Lengths in m; the values
in the unit of the grid.

When the excavation drains (RF-23, decision 24 of the spec), the interpolation of the perimeter wedges takes, besides
the points of the grid, the boundary of the section with zero pressure: points evenly spaced along it, at most
:data:`BOUNDARY_SPACING` apart (:func:`boundary_points`); one at the same place as a point of the grid is left out
(the measured value stays). Without it a grid of a few piezometers around a draining tunnel
gives three to four times the force of the seepage on the joints, as the pressure falls to zero only at the
excavation (R01-20 of the first review: a finite-difference seepage solution of the quick-start tutorial).
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import numpy as np

#: Franke (1982): the points of the local thin plate spline
NEIGHBOURS = 10
#: points evaluated at once by the methods that compare every point with every point of the grid
CHUNK = 2000
#: a value of a barycentric coordinate this far below 0 (relative) still holds the point: on an edge
INSIDE_TOL = 1e-9
#: three points whose doubled area is below this part of the square of their size are on a line
LINE_TOL = 1e-12
#: RF-23, decision 24: the boundary of a draining excavation goes into the grid with a point every metre at most
BOUNDARY_SPACING = 1.0


@dataclass(frozen=True)
class Values:
    """What an interpolator gives at Q points: ``values`` (Q,) and ``secondary`` (Q,), whether the method chosen
    gave none there and the secondary ones did."""

    values: np.ndarray
    secondary: np.ndarray


# ------------------------------------------------------------ each method: values, NaN where it gives none


def _spline(points: np.ndarray, values: np.ndarray, neighbours: int | None):
    """The thin plate spline through ``points`` (global, or local with ``neighbours``), or None when it cannot be
    formed (fewer than three points, or all of them on a line)."""

    from scipy.interpolate import RBFInterpolator

    if len(points) < 3 or _collinear(points):
        return None
    local = neighbours if neighbours is not None and len(points) > neighbours else None
    try:
        return RBFInterpolator(points, values, neighbors=local, kernel="thin_plate_spline", degree=1)
    except (np.linalg.LinAlgError, ValueError):
        return None


def _collinear(points: np.ndarray) -> bool:
    spread = points - points.mean(axis=0)
    singular = np.linalg.svd(spread, compute_uv=False)
    return not (len(singular) > 1 and singular[1] > LINE_TOL ** 0.5 * max(singular[0], 1e-300))


def _evaluate_spline(spline, at: np.ndarray) -> np.ndarray:
    if spline is None:
        return np.full(len(at), np.nan)
    try:
        return np.asarray(spline(at), dtype=float)
    except (np.linalg.LinAlgError, ValueError):  # a neighbourhood of the local spline on a line
        out = np.full(len(at), np.nan)
        for start in range(0, len(at), 64):  # the part that can be, by small blocks
            try:
                out[start:start + 64] = spline(at[start:start + 64])
            except (np.linalg.LinAlgError, ValueError):
                pass
        return out


def _inverse_distance(points: np.ndarray, values: np.ndarray, at: np.ndarray) -> np.ndarray:
    out = np.empty(len(at))
    for start in range(0, len(at), CHUNK):
        block = at[start:start + CHUNK]
        d2 = ((block[:, None, :] - points[None, :, :]) ** 2).sum(axis=-1)
        on = d2 == 0.0
        with np.errstate(divide="ignore"):
            weight = np.where(on, 0.0, 1.0 / np.where(on, 1.0, d2))
        with np.errstate(invalid="ignore", divide="ignore"):
            result = (weight * values).sum(axis=1) / weight.sum(axis=1)
        hit = on.any(axis=1)
        result[hit] = values[on[hit].argmax(axis=1)]
        out[start:start + CHUNK] = result
    return out


def _by_elevation(points: np.ndarray, values: np.ndarray, at: np.ndarray) -> np.ndarray:
    levels, inverse = np.unique(points[:, 1], return_inverse=True)
    means = np.bincount(inverse, weights=values) / np.bincount(inverse)
    return np.interp(at[:, 1], levels, means)


def _quadrant_points(points: np.ndarray, block: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The index of the nearest point of each quadrant (B, 4), −1 where a quadrant has none, and the points of
    the grid on the point (B,), −1 where there is none."""

    dx = points[None, :, 0] - block[:, None, 0]
    dy = points[None, :, 1] - block[:, None, 1]
    d2 = dx * dx + dy * dy
    quadrants = ((dx > 0) & (dy >= 0), (dx <= 0) & (dy > 0), (dx < 0) & (dy <= 0), (dx >= 0) & (dy < 0))
    nearest = np.empty((len(block), 4), dtype=int)
    for k, inside in enumerate(quadrants):
        masked = np.where(inside, d2, np.inf)
        index = masked.argmin(axis=1)
        nearest[:, k] = np.where(np.isfinite(masked[np.arange(len(block)), index]), index, -1)
    on = d2 == 0.0
    return nearest, np.where(on.any(axis=1), on.argmax(axis=1), -1)


#: the three quadrants of each of the four planes of Chugh's method
_TRIPLES = ((0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3))


def _chugh(points: np.ndarray, values: np.ndarray, at: np.ndarray, modified: bool) -> np.ndarray:
    out = np.full(len(at), np.nan)
    for start in range(0, len(at), CHUNK):
        block = at[start:start + CHUNK]
        nearest, on = _quadrant_points(points, block)
        complete = (nearest >= 0).all(axis=1)
        total = np.zeros(len(block))
        count = np.zeros(len(block))
        safe = np.where(nearest >= 0, nearest, 0)
        for triple in _TRIPLES:
            a, b, c = (points[safe[:, k]] for k in triple)
            va, vb, vc = (values[safe[:, k]] for k in triple)
            ab, ac = b - a, c - a
            det = ab[:, 0] * ac[:, 1] - ab[:, 1] * ac[:, 0]
            size = np.maximum((ab ** 2).sum(axis=1), (ac ** 2).sum(axis=1))
            plane = np.abs(det) > LINE_TOL * size
            with np.errstate(invalid="ignore", divide="ignore"):
                ap = block - a
                s = (ap[:, 0] * ac[:, 1] - ap[:, 1] * ac[:, 0]) / det  # the barycentric coordinates of b and c
                t = (ab[:, 0] * ap[:, 1] - ab[:, 1] * ap[:, 0]) / det
                value = va + s * (vb - va) + t * (vc - va)
            use = complete & plane
            if modified:
                with np.errstate(invalid="ignore"):
                    use &= (s >= -INSIDE_TOL) & (t >= -INSIDE_TOL) & (s + t <= 1.0 + INSIDE_TOL)
            total += np.where(use, value, 0.0)
            count += use
        with np.errstate(invalid="ignore", divide="ignore"):
            result = np.where(count > 0, total / np.where(count > 0, count, 1.0), np.nan)
        result = np.where(on >= 0, values[np.where(on >= 0, on, 0)], result)
        out[start:start + CHUNK] = result
    return out


def _delaunay(points: np.ndarray, values: np.ndarray, at: np.ndarray) -> np.ndarray:
    from scipy.spatial import Delaunay, QhullError

    if len(points) < 3 or _collinear(points):
        return np.full(len(at), np.nan)
    try:
        triangulation = Delaunay(points)
    except QhullError:
        return np.full(len(at), np.nan)
    simplex = triangulation.find_simplex(at)
    inside = simplex >= 0
    out = np.full(len(at), np.nan)
    if inside.any():
        transform = triangulation.transform[simplex[inside]]
        b = np.einsum("nij,nj->ni", transform[:, :2], at[inside] - transform[:, 2])
        weights = np.column_stack([b, 1.0 - b.sum(axis=1)])
        out[inside] = (weights * values[triangulation.simplices[simplex[inside]]]).sum(axis=1)
    return out


# ------------------------------------------------------------ the interpolator


class Interpolator:
    """The interpolation of one grid: ``points`` (N, 2) in m, ``values`` (N,), ``method`` of
    :data:`~ogr_infrablock.core.water.model.METHODS`. ``at(xy)`` gives :class:`Values`."""

    def __init__(self, points, values, method: str) -> None:
        self.points = np.asarray(points, dtype=float).reshape(-1, 2)
        self.values = np.asarray(values, dtype=float).reshape(-1)
        self.method = method
        self._global = None
        self._local = None
        self._built: set[str] = set()

    def _spline_of(self, local: bool):
        name = "local" if local else "global"
        if name not in self._built:
            spline = _spline(self.points, self.values, NEIGHBOURS if local else None)
            setattr(self, "_" + name, spline)
            self._built.add(name)
        return self._local if local else self._global

    def _primary(self, at: np.ndarray) -> np.ndarray:
        method, points, values = self.method, self.points, self.values
        if method == "thin_plate_spline":
            return _evaluate_spline(self._spline_of(False), at)
        if method == "local_thin_plate_spline":
            return _evaluate_spline(self._spline_of(True), at)
        if method in ("chugh", "modified_chugh"):
            return _chugh(points, values, at, modified=method == "modified_chugh")
        if method == "delaunay":
            return _delaunay(points, values, at)
        if method == "inverse_distance":
            return _inverse_distance(points, values, at)
        if method == "linear_by_elevation":
            return _by_elevation(points, values, at)
        raise ValueError(f"no interpolation method «{method}»")

    def at(self, xy) -> Values:
        """The values at the points ``xy`` (Q, 2), in m; a point all NaN gets NaN and is not counted."""

        xy = np.asarray(xy, dtype=float).reshape(-1, 2)
        out = np.full(len(xy), np.nan)
        secondary = np.zeros(len(xy), dtype=bool)
        asked = np.isfinite(xy).all(axis=1)
        if not asked.any() or len(self.points) == 0:
            return Values(out, secondary)
        where = xy[asked]
        values = self._primary(where)
        missing = ~np.isfinite(values)
        if missing.any():
            fallback = _evaluate_spline(self._spline_of(True), where[missing])
            still = ~np.isfinite(fallback)
            if still.any():
                fallback[still] = _inverse_distance(self.points, self.values, where[missing][still])
            values[missing] = fallback
        out[asked] = values
        secondary[np.flatnonzero(asked)[missing]] = True
        return Values(out, secondary)


def boundary_points(outline, spacing: float = BOUNDARY_SPACING) -> np.ndarray:
    """RF-23: points (M, 2) along the closed polyline ``outline`` (the section, m), evenly spaced along it from its
    first vertex, as few as keep them at most ``spacing`` apart: as many for a circle of 36 sides as for one of 360,
    which the interpolation would otherwise take as a different boundary (and the more points, the longer it takes)."""

    a = np.asarray(outline, dtype=float).reshape(-1, 2)
    if len(a) < 2:
        return a.copy()
    closed = np.vstack([a, a[:1]])
    lengths = np.hypot(*np.diff(closed, axis=0).T)
    along = np.concatenate([[0.0], np.cumsum(lengths)])
    perimeter = float(along[-1])
    if perimeter <= 0.0:
        return a[:1].copy()
    count = max(3, int(np.ceil(perimeter / spacing - 1e-9)))
    at = np.arange(count) * (perimeter / count)
    return np.column_stack([np.interp(at, along, closed[:, 0]), np.interp(at, along, closed[:, 1])])


def _away_from(ring: np.ndarray, points: np.ndarray) -> np.ndarray:
    """The points of ``ring`` that are not at the same place as one of ``points`` (``SAME_PLACE`` of the model,
    relative to the size of both)."""

    from scipy.spatial import cKDTree

    from ogr_infrablock.core.water.model import SAME_PLACE

    if not len(points) or not len(ring):
        return ring
    every = np.vstack([ring, points])
    size = float(np.hypot(*(every.max(axis=0) - every.min(axis=0))))
    distance, _ = cKDTree(points).query(ring)
    return ring[distance > SAME_PLACE * max(size, 1.0)]


@lru_cache(maxsize=8)
def _cached(points: tuple, method: str, kind: str = "", ring: tuple = ()) -> Interpolator:
    from ogr_infrablock.core.water.model import zero_values

    array = np.array(points, dtype=float).reshape(-1, 3)
    xy, values = array[:, :2], array[:, 2]
    if ring:
        around = _away_from(np.array(ring, dtype=float).reshape(-1, 2), xy)
        xy = np.vstack([xy, around])
        values = np.concatenate([values, zero_values(kind, around[:, 1])])
    return Interpolator(xy, values, method)


def interpolator(grid, outline=None) -> Interpolator:
    """The interpolator of a :class:`~ogr_infrablock.core.water.model.PressureGrid`, built once for its points
    and method (decision 22 of the spec): the calculations that follow an edit of something else reuse it. With
    ``outline`` (the section) and a grid whose excavation drains, its boundary with zero pressure is in it too
    (RF-23)."""

    if outline is None or not grid.drained or not grid.points:
        return _cached(tuple(grid.points), grid.method)
    ring = tuple(map(tuple, boundary_points(outline).tolist()))
    return _cached(tuple(grid.points), grid.method, grid.kind, ring)
