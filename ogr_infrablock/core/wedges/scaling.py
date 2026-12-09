# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The scaling of the wedges (spec 010, RF-2, RF-6 to RF-8; plan, «Los límites de una cuña», «Cuña homotética»,
«Cuña de cara curva»).

A wedge is limited by the smallest of the limits of all the wedges and of its own («Scale Wedges»), the continuity
of the joints of the combination (a persistence or a trace length: RF-2) and, for a perimeter wedge, the length of
the tunnel (spec 003, RF-12, RF-13). The measures are those of the wedge as spec 005 gives them (decision 3 of the
spec): the trace of each joint along the excavation (the sum of its edges on the free faces), the persistence of
each joint face, the volume, the weight γ·V, the exposed area, the apex height in the plane of the section and the
length along the axis of the exposed face. The largest factor s ∈ (0, 1] for which no measure passes its limit is
the scaling parameter (linear, decision 1); the limit that gives it governs, the first in the order of
OGR-CoreBlock 013 (``ScaleParameter``) on a tie, and the length of the tunnel last.

Scaling about a centre c moves the joints so that the apex p goes to q = c + s (p − c) (OGR-CoreBlock 013,
``scaled_half_spaces``): the scaled wedge is the wedge of apex q (decision 2). Where the wedge is (RF-7, decision 4):

- a wedge on one flat face of the excavation, and an end wedge, are homothetic: c at the middle of the face (the
  centroid of the triangle of an end wedge) and ``scale_block`` of OGR-CoreBlock gives s; the limits of the apex
  height and of the length are given to it times the ratio of its measure to that of the tunnel, which in a
  homothety grow alike, so the factor is the same;
- a wedge on a curved face is not: the centres run along its face in the section, and for each the largest s
  that fits is found here, by the regula falsi of Illinois with bisection in log s; the scaled wedge is the one of
  largest volume (the reference's help: «the wedge with the maximum volume, for the given Scaling Value»), the
  nearest to the middle of its face on a tie.

Units: lengths in m, areas in m², volumes in m³, weights in kN, unit weights in kN/m³.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

import numpy as np
from ogr_coreblock.geometry import ScaleParameter, block, block_measures, scale_block, scaled_half_spaces, trace_lengths
from ogr_coreblock.orientation import Code

from ogr_infrablock.core.joints.model import Continuity
from ogr_infrablock.core.wedges import perimeter
from ogr_infrablock.core.wedges.ends import Triangle
from ogr_infrablock.core.wedges.options import BLOCK_MEASURES, Scaling
from ogr_infrablock.core.wedges.solid import Solid, measures, perimeter_solid, to_global

#: the parameters a wedge can be scaled by, in the order of the ties (``ScaleParameter`` of OGR-CoreBlock 013, and
#: the length of the tunnel last), with the power of s each measure grows with in a homothety
PARAMETERS = ("trace_length", "persistence", "volume", "weight", "exposed_area", "apex_height", "z_length",
              "tunnel_length")
POWERS = {"trace_length": 1, "persistence": 1, "volume": 3, "weight": 3, "exposed_area": 2, "apex_height": 1,
          "z_length": 1, "tunnel_length": 1}
#: the parameter of OGR-CoreBlock 013 of each measure a limit of the model acts on
_CORE = {ScaleParameter.TRACE_LENGTH: "trace_length", ScaleParameter.PERSISTENCE: "persistence",
         ScaleParameter.VOLUME: "volume", ScaleParameter.WEIGHT: "weight", ScaleParameter.EXPOSED_AREA: "exposed_area",
         ScaleParameter.APEX_HEIGHT: "apex_height", ScaleParameter.EXTENT: "z_length"}
#: decision 4: the centres of the search on a curved face (the first grid, and the new ones of each refinement,
#: between the two neighbours of the best: the volume along the face is a saw, its peaks are kinks)
GRID = 13
REFINE = 5
REFINEMENTS = 3
#: the tolerance of the factor, in log s, while searching and for the factor given
SEARCH_TOL = 1e-5
FINAL_TOL = 1e-10
#: the most steps of the search of one factor (the bisection halves the bracket at least every other step)
MAX_STEPS = 80
#: two volumes within this fraction are the same: the centre nearest the middle of the face is taken
TIE = 1e-6
#: how near the ends of the face of the largest wedge a centre may be (a fraction of its length)
EDGE = 1e-6
#: a wedge scaled below this factor is gone (its volume is 1e-9 of the largest)
SMALLEST = 1e-3
#: the codes of a wedge that is gone (it fits every limit): OGR-CoreBlock 004
_GONE = (int(Code.EMPTY_BLOCK), int(Code.FLAT_BLOCK))
#: a factor this close to 1 is no scaling
UNSCALED = 1.0 - 1e-12


@dataclass(frozen=True)
class Candidate:
    """A limit that acts on a wedge: its ``parameter`` (:data:`PARAMETERS`), the ``joint`` (0 to 2, the role in the
    combination) for a trace or a persistence, and the ``limit``."""

    parameter: str
    joint: int | None
    limit: float

    @property
    def power(self) -> int:
        return POWERS[self.parameter]


@dataclass(frozen=True)
class ScaleContext:
    """What the scaling of a project needs: its ``scaling`` part, the ``continuity`` of the three joints of the
    combination (by their role), the ``tunnel_length`` (None when it is infinitely long) and the unit weight of the
    rock (kN/m³)."""

    scaling: Scaling
    continuity: tuple[Continuity, Continuity, Continuity]
    tunnel_length: float | None
    unit_weight: float

    def candidates(self, number: int, kind: str) -> list[Candidate]:
        """RF-6: the limits that act on wedge ``number`` (``kind`` «perimeter» or «end»), the smallest of each
        measure, in the order of the ties."""

        mine = self.scaling.limits_of(number)
        everyone = self.scaling.all
        out: list[Candidate] = []
        for key, parameter in (("trace", "trace_length"), ("persistence", "persistence")):
            for role in range(3):
                values = [limit.acting for limit in (getattr(everyone, key)[role], getattr(mine, key)[role])]
                given = self.continuity[role].limit()
                if given is not None and given[0] == parameter:
                    values.append(given[1])
                values = [v for v in values if v is not None]
                if values:
                    out.append(Candidate(parameter, role, min(values)))
        for key in BLOCK_MEASURES:
            if key == "z_length" and kind != "perimeter":
                continue  # an end wedge has no length along the axis (RF-3, the edge cases of the spec)
            values = [v for v in (getattr(everyone, key).acting, getattr(mine, key).acting) if v is not None]
            if values:
                out.append(Candidate(key, None, min(values)))
        if kind == "perimeter" and self.tunnel_length is not None:
            out.append(Candidate("tunnel_length", None, float(self.tunnel_length)))
        return out


@dataclass(frozen=True)
class Sizes:
    """The measures of a wedge the limits act on: per joint ``trace`` and ``persistence`` (3,), and ``volume``,
    ``weight``, ``exposed_area``, ``apex_height``, ``z_length``."""

    trace: Sequence[float]
    persistence: Sequence[float]
    volume: float
    weight: float
    exposed_area: float
    apex_height: float
    z_length: float

    def of(self, candidate: Candidate) -> float:
        if candidate.parameter == "trace_length":
            return float(self.trace[candidate.joint])
        if candidate.parameter == "persistence":
            return float(self.persistence[candidate.joint])
        if candidate.parameter == "tunnel_length":
            return float(self.z_length)
        return float(getattr(self, candidate.parameter))


@dataclass(frozen=True)
class Scaled:
    """RF-8: a wedge scaled by ``factor`` (0 < s < 1), governed by ``parameter`` (of ``joint``, its role, for a trace
    or a persistence); ``region`` (a perimeter wedge) or ``triangle`` (an end wedge), where it is now."""

    factor: float
    parameter: str
    joint: int | None
    region: perimeter.Region | None = None
    triangle: Triangle | None = None

    def scaled_by(self, joint_numbers: Sequence[int]) -> dict:
        """What the result says of it: the parameter and the number of the joint (None for the others)."""

        joint = None if self.joint is None else int(joint_numbers[self.joint])
        return {"parameter": self.parameter, "joint": joint}


def _exceeded(candidates: list[Candidate], sizes: Sizes) -> bool:
    """Some measure passes its limit (beyond the last figures of the arithmetic: a wedge on its limit complies)."""

    return any(sizes.of(c) > c.limit * (1.0 + 1e-12) for c in candidates)


def lift(centre: Sequence[float], apex: np.ndarray, normals: np.ndarray, frame: np.ndarray) -> np.ndarray:
    """The local point ``centre`` (x, y) as a global point inside the joint pyramid of apex ``apex`` (global, z the
    axis): its height along the axis is the middle of those that keep it inside (OGR-CoreBlock 013 scales about a
    centre inside every half-space that moves). The height changes nothing: the excavation is a prism."""

    frame = np.asarray(frame, dtype=float)
    offset = to_global(frame, float(centre[0]), float(centre[1])) - apex
    axis = frame[2]
    low, high = -math.inf, math.inf
    for normal in normals:
        along, across = float(normal @ axis), float(normal @ offset)
        if along > 1e-12:
            high = min(high, -across / along)
        elif along < -1e-12:
            low = max(low, -across / along)
    reach = float(np.linalg.norm(offset)) + 1.0
    if not math.isfinite(low):
        low = high - reach
    if not math.isfinite(high):
        high = low + reach
    return apex + offset + 0.5 * (low + high) * axis


# ------------------------------------------------------------ a homothetic wedge (plan, «Cuña homotética»)


def _core_limits(candidates: list[Candidate], sizes: Sizes, core, m: int) -> dict:
    """The limits of ``candidates`` as ``scale_block`` takes them (per half-space for traces and persistences); the
    apex height and the length times the ratio of the measure of OGR-CoreBlock (``core``, its ``block_measures``)
    to that of the tunnel: in a homothety both grow as s, so the factor is the same (decision 3)."""

    trace, persistence = np.full(m, np.nan), np.full(m, np.nan)
    out = {"volume_limit": np.nan, "weight_limit": np.nan, "area_limit": np.nan, "apex_limit": np.nan,
           "extent_limit": np.nan}
    for c in candidates:
        if c.parameter == "trace_length":
            trace[c.joint] = c.limit
        elif c.parameter == "persistence":
            persistence[c.joint] = c.limit
        elif c.parameter == "volume":
            out["volume_limit"] = c.limit
        elif c.parameter == "weight":
            out["weight_limit"] = c.limit
        elif c.parameter == "exposed_area":
            out["area_limit"] = c.limit
        elif c.parameter == "apex_height" and sizes.apex_height > 0.0:
            out["apex_limit"] = c.limit * float(core.apex_height[0]) / sizes.apex_height
        elif c.parameter in ("z_length", "tunnel_length") and sizes.z_length > 0.0:
            scaled = c.limit * float(core.extent[0]) / sizes.z_length
            out["extent_limit"] = scaled if math.isnan(out["extent_limit"]) else min(out["extent_limit"], scaled)
    return {"trace_limit": trace, "persistence_limit": persistence, **out}


def _homothetic(solid: Solid, centre: np.ndarray, candidates: list[Candidate], sizes: Sizes, frame,
                unit_weight: float) -> tuple[float, str, int | None] | None:
    """The factor of a homothetic wedge and what governs it, by ``scale_block`` of OGR-CoreBlock; None when it
    complies."""

    axis = np.asarray(frame, dtype=float)[2]
    core = block_measures(solid.normals, solid.ds, unit_weight, axis, layout=solid.layout, trace="total")
    limits = _core_limits(candidates, sizes, core, len(solid.ds))
    result = scale_block(solid.normals, solid.ds, centre, unit_weight=unit_weight, direction=axis,
                         layout=solid.layout, trace="total", **limits)
    factor = float(result.factor[0])
    governing = int(result.governing[0])
    if not bool(result.valid[0]) or not factor < UNSCALED or governing <= 0:
        return None
    parameter = _CORE[ScaleParameter(governing)]
    joint = int(result.face[0]) if parameter in ("trace_length", "persistence") else None
    if parameter == "z_length":  # the length of the tunnel, or a limit of the length: the smaller
        lengths = {c.parameter: c.limit for c in candidates if c.parameter in ("z_length", "tunnel_length")}
        parameter = min(lengths, key=lambda p: (lengths[p], PARAMETERS.index(p)))
    return factor, parameter, joint


def scale_end(solid: Solid, triangle: Triangle, frame, candidates: list[Candidate], sizes: Sizes,
              unit_weight: float) -> Scaled | None:
    """RF-6 to RF-8: an end wedge scaled about the centroid of its face (decision 4); None when nothing limits it
    or it complies."""

    if not candidates or not _exceeded(candidates, sizes):
        return None
    vertices = np.asarray(triangle.vertices, dtype=float)
    middle = vertices.mean(axis=0)
    found = _homothetic(solid, to_global(frame, *middle)[None], candidates, sizes, frame, unit_weight)
    if found is None:
        return None
    s, parameter, joint = found
    apex = middle + s * (np.asarray(triangle.apex) - middle)
    scaled = Triangle((float(apex[0]), float(apex[1])), s * triangle.h,
                      tuple(tuple(map(float, middle + s * (v - middle))) for v in vertices))
    return Scaled(s, parameter, joint, triangle=scaled)


# ------------------------------------------------------------ a wedge on a curved face (plan, «Cuña de cara curva»)


class _Face:
    """The face of a perimeter wedge in the section, from A to B, by its length: ``at(u)`` gives the points of
    the fractions ``u`` of its length."""

    def __init__(self, outline) -> None:
        self.points = np.asarray(outline[1:], dtype=float)
        steps = np.linalg.norm(np.diff(self.points, axis=0), axis=1)
        self.steps = steps
        self.reach = np.concatenate([[0.0], np.cumsum(steps)])

    def at(self, u) -> np.ndarray:
        # never the very ends A and B: the wedge of an apex on a side of the cone of the largest one touches the
        # section at a vertex along that side, a part OGR-CoreBlock may take as unbounded
        u = np.clip(np.asarray(u, dtype=float), EDGE, 1.0 - EDGE)
        x = u * self.reach[-1]
        i = np.clip(np.searchsorted(self.reach, x, side="right") - 1, 0, len(self.steps) - 1)
        t = (x - self.reach[i]) / np.where(self.steps[i] > 0.0, self.steps[i], 1.0)
        return self.points[i] + t[:, None] * (self.points[i + 1] - self.points[i])


def _contour_distance(section: np.ndarray, points: np.ndarray) -> np.ndarray:
    """The shortest distance of each point to the contour of the section (005, RF-12), vectorised."""

    a = section
    step = np.roll(a, -1, axis=0) - a
    d = points[:, None, :] - a[None]
    t = np.clip(np.einsum("nij,ij->ni", d, step) / np.einsum("ij,ij->i", step, step), 0.0, 1.0)
    return np.linalg.norm(d - t[..., None] * step[None], axis=2).min(axis=1)


class _Curved:
    """The search of a perimeter wedge on a curved face: the measures, in a batch, of the wedges of apex
    q = c + s (p − c) for centres c on its face."""

    def __init__(self, region: perimeter.Region, pyramid, solid: Solid, frame, section, candidates, unit_weight):
        self.frame = np.asarray(frame, dtype=float)
        self.section = np.asarray(section, dtype=float)
        self.solid = solid
        self.apex2 = np.asarray(region.apex, dtype=float)
        self.apex3 = to_global(self.frame, *self.apex2)
        self.pyramid = pyramid
        self.face = _Face(region.outline)
        self.candidates = candidates
        self.limits = np.array([c.limit for c in candidates])
        self.unit_weight = unit_weight
        free = solid.free
        self.free = free
        self.free_normals = solid.normals[free]
        self.free_ds = solid.ds[free]
        self.size = float(np.ptp(self.section, axis=0).max())

    def centres(self, u: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        local = self.face.at(u)
        return local, np.array([lift(c, self.apex3, self.pyramid.normals, self.frame) for c in local])

    def measures(self, local: np.ndarray, centres: np.ndarray, s: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """The measure of each candidate (N, K) and the volume (N,) of the wedges scaled by ``s`` about each
        centre."""

        solid = self.solid
        moved = scaled_half_spaces(solid.normals, solid.ds, centres, s, layout=solid.layout)
        result = block(solid.normals, np.asarray(moved.ds), solid.layout)
        n = len(s)
        volume = np.nan_to_num(np.asarray(result.volume, dtype=float))
        traces = trace_lengths(np.nan_to_num(result.edge_length), over=self.free).total[:, :3]
        persistence = np.nan_to_num(np.asarray(result.persistence, dtype=float))[:, :3]
        exposed = np.where(self.free[None, :], np.nan_to_num(result.face_area), 0.0).sum(axis=1)
        apex = _contour_distance(self.section, local + s[:, None] * (self.apex2 - local))
        vertices = np.asarray(result.vertices, dtype=float).reshape(n, -1, 3)
        there = np.isfinite(vertices).all(axis=2)
        points = np.nan_to_num(vertices)
        gap = np.abs(np.einsum("nvk,jk->nvj", points, self.free_normals) - self.free_ds[None, None, :])
        on = there & (gap.min(axis=2, initial=np.inf) <= 1e-9 * max(self.size, 1.0))
        z = np.einsum("nvk,k->nv", points, self.frame[2])
        z_length = np.where(on.any(axis=1), np.where(on, z, -np.inf).max(axis=1) - np.where(on, z, np.inf).min(axis=1),
                            0.0)
        columns = []
        for c in self.candidates:
            if c.parameter == "trace_length":
                columns.append(traces[:, c.joint])
            elif c.parameter == "persistence":
                columns.append(persistence[:, c.joint])
            elif c.parameter == "volume":
                columns.append(volume)
            elif c.parameter == "weight":
                columns.append(volume * self.unit_weight)
            elif c.parameter == "exposed_area":
                columns.append(exposed)
            elif c.parameter == "apex_height":
                columns.append(apex)
            else:
                columns.append(z_length)
        values = np.column_stack(columns) if columns else np.zeros((n, 0))
        code = np.asarray(result.code)
        gone = np.isin(code, _GONE)
        values[gone] = 0.0  # a wedge that is gone fits every limit
        values[~gone & ~np.asarray(result.valid, dtype=bool)] = np.inf  # one that cannot be made fits none
        volume[~np.asarray(result.valid, dtype=bool)] = 0.0
        return values, volume

    def excess(self, values: np.ndarray) -> np.ndarray:
        """F = maxᵢ log(mᵢ / Lᵢ): ≤ 0 where every measure fits; −∞ where every measure is 0."""

        with np.errstate(divide="ignore", invalid="ignore"):
            ratio = np.where(values > 0.0, np.log(values / self.limits[None, :]), -np.inf)
        return ratio.max(axis=1, initial=-np.inf)

    def solve(self, u: np.ndarray, low: np.ndarray, high: np.ndarray, f_high: np.ndarray, top_volume: np.ndarray,
              tol: float, prune: bool = True):
        """For each centre (fractions ``u`` of the face), the largest s that fits, in log s, between ``low`` (a guess)
        and ``high`` (where it does not fit: F = ``f_high`` > 0, volume ``top_volume``): Illinois, with a bisection
        when the bracket does not halve in two steps, so that a measure with a jump still closes it. A wedge smaller
        than :data:`SMALLEST` of the largest is taken as gone. With ``prune``, a centre whose volume above the
        bracket is already below the best volume found cannot be the one of largest volume: it is left (its volume
        is that of the bottom of its bracket). Returns log s, its volume and measures, and the bracket above (log s,
        F and volume)."""

        local, centres = self.centres(u)
        n = len(u)
        low, high, f_high = (np.array(low, dtype=float), np.array(high, dtype=float), np.array(f_high, dtype=float))
        v_high = np.array(top_volume, dtype=float)
        values, volume = self.measures(local, centres, np.exp(low))
        f_low = self.excess(values)
        step = 0.25
        floor = math.log(SMALLEST)
        while ((f_low > 0.0) & (low > floor)).any():  # the guess does not fit: go down until it does
            bad = np.flatnonzero((f_low > 0.0) & (low > floor))
            high[bad], f_high[bad], v_high[bad] = low[bad], f_low[bad], volume[bad]
            low[bad] = np.maximum(low[bad] - step, floor)
            step *= 2.0
            v, vol = self.measures(local[bad], centres[bad], np.exp(low[bad]))
            f_low[bad] = self.excess(v)
            values[bad], volume[bad] = v, vol
        gone = f_low > 0.0  # it does not fit even at the smallest size: no wedge there
        volume[gone] = 0.0
        low[gone] = -math.inf
        kept_low = np.where(np.isfinite(f_low), f_low, -10.0)  # the values Illinois uses (it halves them)
        kept_high = f_high.copy()
        side = np.zeros(n)
        width = high - low
        def still():
            out = ~gone & (high - low > tol) & (np.abs(f_low) > 1e-12)
            if prune and n > 1:
                out &= v_high >= volume.max() * (1.0 - TIE)
            return out
        active = still()
        for count in range(MAX_STEPS):
            if not active.any():
                break
            idx = np.flatnonzero(active)
            lo, hi, flo, fhi = low[idx], high[idx], kept_low[idx], kept_high[idx]
            with np.errstate(invalid="ignore", divide="ignore"):
                secant = (lo * fhi - hi * flo) / (fhi - flo)
            slow = (hi - lo) > 0.5 * width[idx]  # it has not halved in the last two steps
            bad = ~np.isfinite(secant) | (secant <= lo) | (secant >= hi) | (slow & (count % 2 == 1))
            middle = np.where(bad, 0.5 * (lo + hi), secant)
            v, vol = self.measures(local[idx], centres[idx], np.exp(middle))
            f = self.excess(v)
            fits = f <= 0.0
            used = np.where(np.isfinite(f), f, -10.0)
            if count % 2 == 1:
                width[idx] = hi - lo
            # Illinois: the end kept a second time in a row has its value halved
            kept_high[idx] = np.where(fits, np.where(side[idx] == -1, fhi / 2.0, fhi), used)
            kept_low[idx] = np.where(fits, used, np.where(side[idx] == 1, flo / 2.0, flo))
            low[idx] = np.where(fits, middle, lo)
            f_low[idx] = np.where(fits, f, f_low[idx])
            high[idx] = np.where(fits, hi, middle)
            f_high[idx] = np.where(fits, f_high[idx], f)
            v_high[idx] = np.where(fits, v_high[idx], vol)
            side[idx] = np.where(fits, -1, 1)
            values[idx[fits]], volume[idx[fits]] = v[fits], vol[fits]
            active = still()
        return low, volume, values, high, f_high, v_high


def _best(u: np.ndarray, volume: np.ndarray) -> int:
    """The centre of largest volume; on a tie (within :data:`TIE`), the nearest to the middle of the face."""

    top = float(volume.max())
    near = np.flatnonzero(volume >= top - TIE * max(abs(top), 1e-300))
    return int(near[np.argmin(np.abs(u[near] - 0.5))])


def scale_perimeter(region: perimeter.Region, pyramid, cone, solid: Solid, frame, section,
                    candidates: list[Candidate], sizes: Sizes, unit_weight: float,
                    joint_numbers=(1, 2, 3)) -> Scaled | None:
    """RF-6 to RF-8: a perimeter wedge scaled to its limits where its volume is largest (decision 4); None when
    nothing limits it or it complies."""

    if not candidates or not _exceeded(candidates, sizes):
        return None
    flat = len(region.outline) == 3  # its apex and the two ends of one flat face (aligned segments are one)
    if flat:
        middle = 0.5 * (np.asarray(region.outline[1]) + np.asarray(region.outline[2]))
        centre = lift(middle, to_global(frame, *region.apex), pyramid.normals, frame)
        found = _homothetic(solid, centre[None], candidates, sizes, frame, unit_weight)
        if found is None:
            return None
        s, parameter, joint = found
        apex = middle + s * (np.asarray(region.apex) - middle)
    else:
        search = _Curved(region, pyramid, solid, frame, section, candidates, unit_weight)
        exceed = [math.log(c.limit / sizes.of(c)) / c.power for c in candidates if sizes.of(c) > c.limit]
        top = max(math.log(sizes.of(c) / c.limit) for c in candidates if sizes.of(c) > 0.0)  # F of the largest wedge
        u = np.linspace(0.0, 1.0, GRID)
        largest = float(sizes.volume)
        found = search.solve(u, np.full(GRID, min(exceed)), np.zeros(GRID), np.full(GRID, top), np.full(GRID, largest),
                             SEARCH_TOL)
        keys = ("low", "volume", "values", "high", "f_high", "v_high")
        known = {"u": u, **{key: value for key, value in zip(keys, found)}}
        for _ in range(REFINEMENTS):
            b = _best(known["u"], known["volume"])
            order = np.argsort(known["u"])
            ranked = int(np.flatnonzero(order == b)[0])
            left = known["u"][order[max(ranked - 1, 0)]]
            right = known["u"][order[min(ranked + 1, len(order) - 1)]]
            new_u = np.linspace(left, right, REFINE + 2)[1:-1]
            new_u = new_u[np.abs(new_u[:, None] - known["u"][None, :]).min(axis=1) > 1e-12]  # not twice
            count = len(new_u)
            if not count:
                break
            start = known["low"][b] if math.isfinite(known["low"][b]) else min(exceed)
            found = search.solve(new_u, np.full(count, start - 0.05), np.zeros(count), np.full(count, top),
                                 np.full(count, largest), SEARCH_TOL)
            known["u"] = np.concatenate([known["u"], new_u])
            for key, value in zip(keys, found):
                known[key] = np.concatenate([known[key], value])
        b = _best(known["u"], known["volume"])
        if not math.isfinite(known["low"][b]):
            return None  # no wedge is left anywhere
        best_u = known["u"][b:b + 1]
        low, _, values, _, _, _ = search.solve(best_u, known["low"][b:b + 1], known["high"][b:b + 1],
                                               known["f_high"][b:b + 1], known["v_high"][b:b + 1], FINAL_TOL,
                                               prune=False)
        s = float(math.exp(low[0]))
        if not s < UNSCALED:
            return None
        ratio = values[0] / search.limits
        which = int(np.argmax(ratio))  # the first of the largest: the order of the ties
        parameter, joint = candidates[which].parameter, candidates[which].joint
        local, _ = search.centres(best_u)
        centre = local[0]
        apex = centre + s * (search.apex2 - centre)
        exact = _Exact(region, pyramid, cone, frame, section, candidates, unit_weight, centre, joint_numbers)
        found = exact.refine(s)
        if found is not None:  # a section with recesses: the wedge of its apex is smaller than the one searched
            s, parameter, joint = found
            apex = centre + s * (search.apex2 - centre)
    scaled = perimeter.region_from_apex(section, cone, apex)
    if scaled is None:
        return None
    return Scaled(s, parameter, joint, region=scaled)


class _Exact:
    """The wedge of apex q = c + s (p − c) as it is given (``perimeter.region_from_apex``): in a section with recesses
    the search measures the wedge scaled by OGR-CoreBlock, which keeps the rock of a recess beyond the opening seen
    from q; the wedge given leaves it out and may be smaller than its limit. Then its factor is found again on the
    wedge given (one case, by Illinois with bisection: plan, «Riesgos»)."""

    def __init__(self, region, pyramid, cone, frame, section, candidates, unit_weight, centre, joint_numbers):
        self.apex2 = np.asarray(region.apex, dtype=float)
        self.pyramid, self.cone, self.frame = pyramid, cone, np.asarray(frame, dtype=float)
        self.section = np.asarray(section, dtype=float)
        self.candidates, self.unit_weight, self.centre = candidates, unit_weight, np.asarray(centre, dtype=float)
        self.numbers = joint_numbers

    def excess(self, s: float) -> tuple[float, list[float]]:
        """F of the wedge given with the factor ``s``, and the ratio of each measure to its limit."""

        apex = self.centre + s * (self.apex2 - self.centre)
        where = perimeter.region_from_apex(self.section, self.cone, apex)
        if where is None:
            return -math.inf, [0.0] * len(self.candidates)
        size = measures(perimeter_solid(where, self.pyramid, self.frame, self.numbers), self.frame)
        if size.code in _GONE:
            return -math.inf, [0.0] * len(self.candidates)
        if size.code != int(Code.OK):  # a block that cannot be made (a side of the cone through a vertex): no
            return math.inf, [math.inf] * len(self.candidates)
        sizes = Sizes(np.nan_to_num(size.trace), np.nan_to_num(size.persistence), float(size.volume),
                      float(size.volume) * self.unit_weight, float(size.exposed_area),
                      perimeter.apex_height(self.section, apex), float(size.z_length))
        ratios = [sizes.of(c) / c.limit for c in self.candidates]
        top = max(ratios)
        return (math.log(top) if top > 0.0 else -math.inf), ratios

    def refine(self, s: float) -> tuple[float, str, int | None] | None:
        """The largest factor near ``s`` that fits the wedge given (up from ``s`` when it is smaller than its limit,
        down when a measure with a jump passes it there), and what governs it; None when the wedge given at ``s`` is
        already on its limit."""

        f_low, ratios = self.excess(s)
        if -1e-9 < f_low <= 0.0:
            return None
        low, high = math.log(s), 0.0
        f_high, _ = self.excess(1.0)
        if f_low > 0.0:  # a measure with a jump right there: below it
            high, f_high = low, f_low
            step = 1e-6
            while f_low > 0.0 and low > math.log(SMALLEST):
                high, f_high = low, f_low
                low -= step
                step *= 4.0
                f_low, ratios = self.excess(math.exp(low))
            if f_low > 0.0:
                return None
        if f_high <= 0.0:
            return None
        kept_low, kept_high, side = f_low if math.isfinite(f_low) else -10.0, f_high, 0
        for count in range(MAX_STEPS):
            if high - low <= FINAL_TOL:
                break
            secant = (low * kept_high - high * kept_low) / (kept_high - kept_low)
            middle = secant if low < secant < high and count % 3 != 2 else 0.5 * (low + high)
            f, r = self.excess(math.exp(middle))
            if f <= 0.0:
                kept_high = kept_high / 2.0 if side == -1 else kept_high
                low, kept_low, ratios, side = middle, (f if math.isfinite(f) else -10.0), r, -1
                if f > -1e-12:
                    break
            else:
                kept_low = kept_low / 2.0 if side == 1 else kept_low
                high, kept_high, side = middle, f, 1
        which = int(np.argmax(ratios))
        return math.exp(low), self.candidates[which].parameter, self.candidates[which].joint
