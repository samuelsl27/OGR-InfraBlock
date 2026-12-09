# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The stresses around the section by boundary elements in complete plane strain (spec 008, RF-8, RF-9, RF-11;
plan, «El cálculo de la sección» and «Cachés»).

An infinitely long excavation of the section in an infinite, elastic, homogeneous and isotropic medium under an
initial field σ⁰ (Brady and Bray 1978: «complete plane strain»): the strain along the axis is zero, the field may
be oblique to the axis and the stresses are three-dimensional. The problem splits in two that the boundary solves
apart, each with the traction-free boundary (the tractions of the field are cancelled at the boundary):

- **plane strain** (σxx, σyy, σxy): the fictitious stress method of Crouch and Starfield (1983, ch. 4) with
  constant elements. The stresses of a constant fictitious traction F = Fx + iFy on a segment |x| ≤ a, y = 0 of
  an infinite plane are written closed from the complex potentials of Kelvin's point force (Muskhelishvili 1953,
  §56): with w = x + iy, Φ₁ = ln(w + a) − ln(w − a), Φ₂ = 1/(w − a) − 1/(w + a), κ = 3 − 4ν and
  C = 1/(2π(1 + κ)),

      σxx + σyy = −4C·Re(F·Φ₁),     σyy − σxx + 2iσxy = 2C·[F·Φ₁ + κ·F̄·Φ₁ − 2iy·F·Φ₂];

  on the segment itself, on the side of the rock (y → 0⁻ for a section run anticlockwise), Φ₁ = ln((a + x)/(a − x))
  + iπ. A segment at an angle β takes F e^(−iβ) in its own axes and gives σyy − σxx + 2iσxy times e^(−2iβ).
- **anti-plane strain** (σxz, σyz): a source q of constant density on each segment, σxz − iσyz =
  −(q/2π)·e^(−iβ)·Φ₁ (the harmonic displacement along the axis of a line force).

Along the axis, σzz = σzz⁰ + ν·(Δσxx + Δσyy) (plane strain of the induced stresses). The stresses do not depend on
Young's modulus (decision 4 of the spec).

Inside this module tension is positive, as the formulas are written; its public functions take and give
**compression positive**, as the rest of the program. Lengths in m, stresses in kPa; x, y in the section, z along
the axis (``excavation.frame``).
"""

from __future__ import annotations

import math
from collections import OrderedDict
from dataclasses import dataclass
from functools import lru_cache
from typing import Callable, Hashable

import numpy as np
from scipy.linalg import lu_factor, lu_solve

#: how many (point, element) pairs are evaluated at once (memory of the influence arrays)
_PAIRS = 250_000
#: how many solved fields are kept (RF-11)
_SOLUTIONS = 16


@dataclass(frozen=True)
class Elements:
    """The boundary elements of a section, run anticlockwise: ``centres`` (N, 2), ``half`` lengths (N,),
    ``angle`` β of each (N,, radians), ``normal`` (N, 2) out of the rock (into the excavation), the ``polygon``
    anticlockwise and the number of its ``segments``."""

    centres: np.ndarray
    half: np.ndarray
    angle: np.ndarray
    normal: np.ndarray
    polygon: np.ndarray
    segments: int

    @property
    def count(self) -> int:
        return len(self.half)


def anticlockwise(vertices) -> np.ndarray:
    """The vertices of a polygon (m, 2), run anticlockwise (positive area)."""

    points = np.asarray(vertices, dtype=float)
    x, y = points[:, 0], points[:, 1]
    area = 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))
    return points[::-1].copy() if area < 0.0 else points.copy()


def _shares(ideal: np.ndarray) -> np.ndarray:
    """Whole numbers of elements, at least one each, that add up to round(Σ ideal) when the segments allow it:
    the largest remainders take the elements left (Hamilton's method), and the segments with more than one and the
    smallest remainders give back those the minimum of one adds."""

    total = int(round(float(ideal.sum())))
    pieces = np.maximum(1, np.floor(ideal)).astype(int)
    left = total - int(pieces.sum())
    remainder = ideal - pieces
    if left > 0:
        pieces[np.argsort(-remainder, kind="stable")[:left]] += 1
    while left < 0:
        spare = np.flatnonzero(pieces > 1)
        if not len(spare):
            break
        pieces[spare[np.argmin(remainder[spare])]] -= 1
        remainder = ideal - pieces
        left += 1
    return pieces


def discretize(vertices, count: int) -> Elements:
    """RF-9: ``count`` elements on the boundary of the section shared by length (each segment cut into equal
    elements, about count·L/P of them, L its length and P the perimeter), at least one per segment: more than
    ``count`` only when the section has more segments."""

    polygon = anticlockwise(vertices)
    start, end = polygon, np.roll(polygon, -1, axis=0)
    length = np.hypot(*(end - start).T)
    keep = length > 0.0
    start, end, length = start[keep], end[keep], length[keep]
    pieces = _shares(count * length / length.sum())
    firsts, lasts = [], []
    for a, b, k in zip(start, end, pieces):
        t = np.linspace(0.0, 1.0, k + 1)[:, None]
        cuts = a + t * (b - a)
        firsts.append(cuts[:-1])
        lasts.append(cuts[1:])
    first, last = np.vstack(firsts), np.vstack(lasts)
    step = last - first
    angle = np.arctan2(step[:, 1], step[:, 0])
    return Elements(0.5 * (first + last), 0.5 * np.hypot(*step.T), angle,
                    np.column_stack([-np.sin(angle), np.cos(angle)]), polygon, int(keep.sum()))


def inside(polygon: np.ndarray, points: np.ndarray) -> np.ndarray:
    """Which ``points`` (P, 2) are strictly inside the excavation (ray casting)."""

    x, y = points[:, 0][:, None], points[:, 1][:, None]
    a, b = polygon[None, :, :], np.roll(polygon, -1, axis=0)[None, :, :]
    crosses = (a[..., 1] > y) != (b[..., 1] > y)
    with np.errstate(divide="ignore", invalid="ignore"):
        at = a[..., 0] + (y - a[..., 1]) * (b[..., 0] - a[..., 0]) / (b[..., 1] - a[..., 1])
    return (crosses & (x < at)).sum(axis=1) % 2 == 1


def _local(points: np.ndarray, elements: Elements, rows: slice) -> tuple[np.ndarray, np.ndarray]:
    """w = (z − c)·e^(−iβ) of the points (P,) towards the elements ``rows``, and e^(−iβ) of those elements."""

    z = points[:, 0] + 1j * points[:, 1]
    centres = elements.centres[rows]
    rot = np.exp(-1j * elements.angle[rows])
    return (z[:, None] - (centres[:, 0] + 1j * centres[:, 1])[None, :]) * rot[None, :], rot


def _phi(w: np.ndarray, a: np.ndarray, own: np.ndarray | None) -> tuple[np.ndarray, np.ndarray]:
    """Φ₁ and Φ₂ of the module; ``own`` (P,) the element each point is the centre of (−1: none), where the side
    of the rock is taken (Φ₁ = iπ at the centre, x = 0)."""

    phi1 = np.log(w + a) - np.log(w - a)
    if own is not None:
        rows = np.flatnonzero(own >= 0)
        phi1[rows, own[rows]] = 1j * math.pi
        w = w.copy()
        w[rows, own[rows]] = 0.0
    phi2 = 1.0 / (w - a) - 1.0 / (w + a)
    return phi1, phi2


def _plane(phi1, phi2, y, force, rot, poisson: float):
    """σxx + σyy and σyy − σxx + 2iσxy (global axes) of the fictitious tractions ``force`` (global, complex)."""

    kappa = 3.0 - 4.0 * poisson
    c = 1.0 / (2.0 * math.pi * (1.0 + kappa))
    local = force * rot
    first = -4.0 * c * np.real(local * phi1)
    second = 2.0 * c * (local * phi1 + kappa * np.conj(local) * phi1 - 2j * y * local * phi2) * rot ** 2
    return first, second


def _components(first, second):
    return 0.5 * (first - second.real), 0.5 * (first + second.real), 0.5 * second.imag


@dataclass(frozen=True)
class Boundary:
    """The elements of a section and the factorised matrices of its two problems (RF-11: one per section, ν and
    number of elements)."""

    elements: Elements
    poisson: float
    plane: tuple
    antiplane: tuple


def _assemble(elements: Elements, poisson: float) -> tuple[np.ndarray, np.ndarray]:
    """The tractions at the centre of each element (rows: x, y of each) of a unit fictitious traction of each
    element (columns: x, y of each), and those along the axis of a unit source."""

    n = elements.count
    w, rot = _local(elements.centres, elements, slice(None))
    a = elements.half[None, :]
    phi1, phi2 = _phi(w, a, np.arange(n))
    nx, ny = elements.normal[:, 0][:, None], elements.normal[:, 1][:, None]
    plane = np.empty((2 * n, 2 * n))
    for k, unit in enumerate((1.0 + 0.0j, 1.0j)):
        sxx, syy, sxy = _components(*_plane(phi1, phi2, w.imag, unit, rot[None, :], poisson))
        plane[0::2, k::2] = sxx * nx + sxy * ny
        plane[1::2, k::2] = sxy * nx + syy * ny
    shear = -(1.0 / (2.0 * math.pi)) * rot[None, :] * phi1
    antiplane = np.real(shear * (nx + 1j * ny))
    return plane, antiplane


@lru_cache(maxsize=8)
def _boundary(vertices: tuple, count: int, poisson: float) -> Boundary:
    elements = discretize(vertices, count)
    plane, antiplane = _assemble(elements, poisson)
    _COUNTS["factorised"] += 1
    return Boundary(elements, poisson, lu_factor(plane), lu_factor(antiplane))


def boundary(vertices, count: int, poisson: float) -> Boundary:
    """RF-9, RF-11: the boundary of a section with about ``count`` elements and Poisson's ratio ``poisson``,
    factorised once and kept."""

    key = tuple((float(x), float(y)) for x, y in np.asarray(vertices, dtype=float))
    return _boundary(key, int(count), float(poisson))


#: what the caches have made, for the tests of RF-11
_COUNTS = {"factorised": 0, "solved": 0}


def counts() -> dict[str, int]:
    return dict(_COUNTS)


# ------------------------------------------------------------ the solution (RF-8)


FarField = Callable[[np.ndarray], np.ndarray]


@dataclass(frozen=True)
class Solution:
    """The stresses around the section for one initial field: ``at(points)``."""

    boundary: Boundary
    far: FarField
    traction: np.ndarray  # (N,) complex fictitious tractions, global
    source: np.ndarray  # (N,) sources along the axis

    @property
    def elements(self) -> Elements:
        return self.boundary.elements

    def induced(self, points: np.ndarray, own: np.ndarray | None = None) -> np.ndarray:
        """The induced stresses (P, 3, 3) at ``points`` (P, 2), tension positive."""

        elements = self.elements
        n = elements.count
        out = np.zeros((len(points), 3, 3))
        chunk = max(1, _PAIRS // n)
        nu = self.boundary.poisson
        for start in range(0, len(points), chunk):
            rows = slice(start, start + chunk)
            w, rot = _local(points[rows], elements, slice(None))
            mine = None if own is None else own[rows]
            phi1, phi2 = _phi(w, elements.half[None, :], mine)
            first, second = _plane(phi1, phi2, w.imag, self.traction[None, :], rot[None, :], nu)
            sxx, syy, sxy = (v.sum(axis=1) for v in _components(first, second))
            shear = (-(1.0 / (2.0 * math.pi)) * rot[None, :] * phi1 * self.source[None, :]).sum(axis=1)
            block = out[rows]
            block[:, 0, 0], block[:, 1, 1] = sxx, syy
            block[:, 0, 1] = block[:, 1, 0] = sxy
            block[:, 0, 2] = block[:, 2, 0] = shear.real
            block[:, 1, 2] = block[:, 2, 1] = -shear.imag
            block[:, 2, 2] = nu * (sxx + syy)
        return out

    def at(self, points) -> np.ndarray:
        """RF-8: the stresses (P, 3, 3) at ``points`` (P, 2) of the section, compression positive: those of the
        initial field there plus the induced ones; NaN inside the excavation."""

        points = np.asarray(points, dtype=float).reshape(-1, 2)
        out = np.full((len(points), 3, 3), np.nan)
        rock = ~inside(self.elements.polygon, points) & np.isfinite(points).all(axis=1)
        if rock.any():
            out[rock] = np.asarray(self.far(points[rock]), dtype=float) - self.induced(points[rock])
        return out

    def on_boundary(self) -> np.ndarray:
        """The stresses (N, 3, 3) at the centre of each element, on the side of the rock, compression positive."""

        centres = self.elements.centres
        return np.asarray(self.far(centres), dtype=float) - self.induced(centres, np.arange(self.elements.count))


_SOLVED: OrderedDict = OrderedDict()


def solve(boundary_: Boundary, far: FarField, key: Hashable | None = None,
          pressure: np.ndarray | None = None) -> Solution:
    """RF-8: the solution for the initial field ``far`` (a function of points (P, 2) giving its stresses (P, 3, 3),
    compression positive, in the axes of the section): the fictitious tractions and sources whose tractions at the
    centre of each element cancel those of the field (a traction-free boundary). With ``key`` (hashable, what
    the field is), the solution is kept for the same boundary and key (RF-11).

    Spec 009, RF-29: ``pressure`` (N,), kPa, the support pressure on each element: the boundary is no longer free
    but pushed into the rock, σ·n̂ = −p·n̂ (n̂ out of the rock, tension positive); the key must say it."""

    if pressure is not None and not np.any(pressure):
        pressure = None
    if key is not None and pressure is not None:
        key = (key, tuple(np.round(np.asarray(pressure, dtype=float), 12)))
    if key is not None:
        known = _SOLVED.get((id(boundary_), key))
        if known is not None and known.boundary is boundary_:
            _SOLVED.move_to_end((id(boundary_), key))
            return known
    elements = boundary_.elements
    field = -np.asarray(far(elements.centres), dtype=float)  # tension positive
    nx, ny = elements.normal[:, 0], elements.normal[:, 1]
    rhs = np.empty(2 * elements.count)
    rhs[0::2] = -(field[:, 0, 0] * nx + field[:, 0, 1] * ny)
    rhs[1::2] = -(field[:, 1, 0] * nx + field[:, 1, 1] * ny)
    if pressure is not None:
        p = np.asarray(pressure, dtype=float)
        rhs[0::2] -= p * nx
        rhs[1::2] -= p * ny
    traction = lu_solve(boundary_.plane, rhs)
    source = lu_solve(boundary_.antiplane, -(field[:, 2, 0] * nx + field[:, 2, 1] * ny))
    _COUNTS["solved"] += 1
    solution = Solution(boundary_, far, traction[0::2] + 1j * traction[1::2], source)
    if key is not None:
        _SOLVED[(id(boundary_), key)] = solution
        while len(_SOLVED) > _SOLUTIONS:
            _SOLVED.popitem(last=False)
    return solution


def constant_field(tensor) -> FarField:
    """An initial field the same everywhere: ``tensor`` (3, 3) in the axes of the section, compression positive."""

    tensor = np.asarray(tensor, dtype=float)
    return lambda points: np.broadcast_to(tensor, (len(points), 3, 3))
