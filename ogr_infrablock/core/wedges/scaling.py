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
  nearest to the middle of its face on a tie. Decision 31 (R01-36 of the review): the volume along the face has
  several peaks, kinks where a side of the wedge passes a vertex or the measure that governs changes; the search
  takes 13 centres, the wedges set at the vertices of the face, refines around the three best peaks and then the
  best, and measures its largest candidates again as they are given (``_Exact``), taking the largest of those.

Spec 012, decision 46 (the change of 2026-12-18): for the probabilistic analysis with «location dependent scaling»,
:func:`place` gives, for each segment the largest wedge rests on, the largest wedge scaled to the limits that rests on
that segment. Spec 012, decision 48 (R01-13 of the review): the wedges given that :func:`place` measures go to the core
in batches, one call per layout (:func:`_exact_all`), and ``_Exact`` keeps what it has made and measured at each factor.

Decision 32 (R01-06 of the review): on a curved face, a wedge chosen with its footprint on a straight stretch of the face
is the same wedge anywhere along it, so it goes to the middle of the stretch (:func:`_centred`); a volume or weight limit,
which gives the same volume with another shape along the face, keeps decision 4 and says the range of the centres that
tie with it (``Scaled.run``, :func:`_run`).

Units: lengths in m, areas in m², volumes in m³, weights in kN, unit weights in kN/m³.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from typing import Sequence

import numpy as np
from ogr_coreblock.geometry import (BlockLayout, ScaleParameter, block, block_measures, scale_block, scaled_half_spaces,
                                    trace_lengths)
from ogr_coreblock.orientation import Code

from ogr_infrablock.core.joints.model import Continuity
from ogr_infrablock.core.wedges import perimeter, position as ranges
from ogr_infrablock.core.wedges.ends import Triangle
from ogr_infrablock.core.wedges.options import BLOCK_MEASURES, Scaling
from ogr_infrablock.core.wedges.solid import Solid, measures, measures_many, perimeter_solid, to_global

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
#: decisions 4 and 31 (R01-36 of the review): the centres of the search on a curved face — the first grid, and the new
#: ones of each refinement between the rays on each side of each of the best ``PEAKS`` peaks (the volume along the face
#: is a saw, its peaks are kinks), ``REFINEMENTS`` times, then ``BEST_REFINEMENTS`` more around the best alone; with
#: ``CORNERS``, also the wedges set at the vertices of the section inside the face (:class:`_Corners`)
GRID = 13
REFINE = 5
REFINEMENTS = 3
PEAKS = 3
BEST_REFINEMENTS = 3
CORNERS = True
#: the guess of a line of :class:`_Corners` whose farthest wedge does not fit, in x = log(t / t_max), and the bracket
#: about the guess of a homothety (a fraction of it)
CORNER_GUESS = -0.7
CORNER_BRACKET = 0.02
#: the bracket of a new centre of a refinement about the factor of the rays on each side, in log s
REFINE_GUESS = 0.02
#: decision 31: the tolerance, in log s, of the wedges at the vertices and of the refinements (their volume to 0.3 %:
#: the top of the bracket counts where they are compared); those chosen are found to :data:`FINAL_TOL` as given
PEAK_TOL = 1e-3
#: decision 31: the most wedges of the search measured again as given, from the largest, and how much larger than the
#: best one given the next must be able to be (the top of its bracket) to be measured too (a fraction of its volume)
VERIFY = 4
VERIFY_TOL = 1e-3
#: the tolerance of the factor, in log s, while searching and for the factor given
SEARCH_TOL = 1e-5
FINAL_TOL = 1e-10
#: the most steps of the search of one factor (the bisection halves the bracket at least every other step)
MAX_STEPS = 80
#: two volumes within this fraction are the same: the centre nearest the middle of the face is taken
TIE = 1e-6
#: spec 010, decision 32 (R01-06): the fewest rays of the search that tie in volume with the wedge chosen for its place
#: not to be unique (a volume or weight limit)
RUN_LEAST = 3
#: how near the ends of the face of the largest wedge a centre may be (a fraction of its length)
EDGE = 1e-6
#: a wedge scaled below this factor is gone (its volume is 1e-9 of the largest)
SMALLEST = 1e-3
#: the codes of a wedge that is gone (it fits every limit): OGR-CoreBlock 004
_GONE = (int(Code.EMPTY_BLOCK), int(Code.FLAT_BLOCK))
#: a factor this close to 1 is no scaling
UNSCALED = 1.0 - 1e-12
#: spec 012, decision 48 (R01-13): the search leaves out the convex parts of the largest wedge that no wedge of a call
#: reaches (``_Curved.layout``); False keeps them all, as before (what the tests compare with)
PRUNE_PARTS = True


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
    or a persistence); ``region`` (a perimeter wedge) or ``triangle`` (an end wedge), where it is now. ``position``: for
    a perimeter wedge, the fraction of the length of the face of the largest wedge where its centre is (spec 012,
    decision 46). ``run`` (spec 010, decision 32; R01-06): on a curved face, when the centres of the search on each side
    of it give the same volume with another shape (a volume or weight limit), the range they span (``position.Range``,
    «face»); None otherwise."""

    factor: float
    parameter: str
    joint: int | None
    region: perimeter.Region | None = None
    triangle: Triangle | None = None
    position: float | None = None
    run: ranges.Range | None = None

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
    # spec 005, decision 17: with the tolerance the wedge was measured with
    core = block_measures(solid.normals, solid.ds, unit_weight, axis, layout=solid.layout, trace="total",
                          rel_tol=solid.tol)
    limits = _core_limits(candidates, sizes, core, len(solid.ds))
    result = scale_block(solid.normals, solid.ds, centre, unit_weight=unit_weight, direction=axis,
                         layout=solid.layout, trace="total", rel_tol=solid.tol, **limits)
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
        # spec 012, decision 48 (R01-13): the triangle of the region of each convex part of the solid, and the sides of
        # the cone, to leave out the parts a scaled wedge cannot reach (:meth:`layout`); none when the parts of the
        # solid are not those of the region (a thin part left out: spec 005, decision 17)
        self.part_points = None
        if len(region.triangles) == len(solid.layout.parts) and len(region.outline) >= 3:
            outline = np.asarray(region.outline, dtype=float)
            sides = np.column_stack([outline[1] - self.apex2, outline[-1] - self.apex2])
            sides /= np.linalg.norm(sides, axis=0)
            if abs(float(np.linalg.det(sides))) > 1e-9:
                self.part_points = np.array([outline[list(t)] for t in region.triangles])
                self.to_cone = np.linalg.inv(sides)

    def centres(self, u: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        local = self.face.at(u)
        return local, np.array([lift(c, self.apex3, self.pyramid.normals, self.frame) for c in local])

    def measures(self, local: np.ndarray, centres: np.ndarray, s: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """The measure of each candidate (N, K) and the volume (N,) of the wedges scaled by ``s`` about each
        centre."""

        solid = self.solid
        moved = scaled_half_spaces(solid.normals, solid.ds, centres, s, layout=solid.layout)
        # spec 005, decision 17: the parts and the tolerance of the largest wedge as it was measured; spec 012, decision
        # 48: without the parts none of the wedges of the call reaches
        result = block(solid.normals, np.asarray(moved.ds), self.layout(local, s), rel_tol=solid.tol)
        free = self.free
        n = len(s)
        volume = np.nan_to_num(np.asarray(result.volume, dtype=float))
        traces = trace_lengths(np.nan_to_num(result.edge_length), over=free).total[:, :3]
        persistence = np.nan_to_num(np.asarray(result.persistence, dtype=float))[:, :3]
        exposed = np.where(free[None, :], np.nan_to_num(result.face_area), 0.0).sum(axis=1)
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

    def layout(self, local: np.ndarray, s: np.ndarray) -> BlockLayout:
        """Spec 012, decision 48 (R01-13): the layout of the largest wedge without the convex parts that none of the
        wedges scaled by ``s`` about the centres ``local`` reaches. The scaled wedge is the homothety of the largest one
        about the centre, so its region is the cone of apex q = c + s (p − c) with the same sides; a part whose triangle
        is outside that cone (beyond a side, by more than the rounding) is empty, and the core gives the same block
        without it (an empty part adds nothing). Kept: every part some wedge may reach."""

        layout = self.solid.layout
        if self.part_points is None or not PRUNE_PARTS or not len(s):
            return layout
        q = np.asarray(local, dtype=float) + np.asarray(s, dtype=float)[:, None] * (self.apex2 - local)
        cone = (self.part_points[None, :, :, :] - q[:, None, None, :]) @ self.to_cone.T  # (N, P, 3, 2): α, β
        reach = -1e-9 * max(self.size, 1.0)
        outside = (cone[..., 0].max(axis=2) < reach) | (cone[..., 1].max(axis=2) < reach)
        used = ~outside.all(axis=0)
        if used.all() or not used.any():
            return layout
        return BlockLayout(layout.kinds, layout.sources, tuple(row for row, on in zip(layout.parts, used) if on))

    def excess(self, values: np.ndarray) -> np.ndarray:
        """F = maxᵢ log(mᵢ / Lᵢ): ≤ 0 where every measure fits; −∞ where every measure is 0."""

        with np.errstate(divide="ignore", invalid="ignore"):
            ratio = np.where(values > 0.0, np.log(values / self.limits[None, :]), -np.inf)
        return ratio.max(axis=1, initial=-np.inf)

    def solve(self, u: np.ndarray, low: np.ndarray, high: np.ndarray, f_high: np.ndarray, top_volume: np.ndarray,
              tol: float, prune: bool = True, points=None, floor: float = 0.0):
        """For each centre (fractions ``u`` of the face), the largest s that fits, in log s, between ``low`` (a guess)
        and ``high`` (where it does not fit: F = ``f_high`` > 0, volume ``top_volume``): Illinois, with a bisection
        when the bracket does not halve in two steps, so that a measure with a jump still closes it. A wedge smaller
        than :data:`SMALLEST` of the largest is taken as gone. With ``prune``, a centre whose volume above the
        bracket is already below the best volume found (of this batch, or ``floor``, the best of those before it)
        cannot be the one of largest volume: it is left (its volume is that of the bottom of its bracket). Returns
        log s, its volume and measures, and the bracket above (log s, F and volume). ``points(rows, x)``, when given,
        makes the wedges of another family of one parameter x, growing with it (``local``, ``centres`` and ``s`` as
        :meth:`measures` takes them): ``u`` only counts its rows."""

        n = len(u)
        if points is None:
            local, centres = self.centres(u)

            def points(rows, x):
                return local[rows], centres[rows], np.exp(x)

        every = np.arange(n)
        low, high, f_high = (np.array(low, dtype=float), np.array(high, dtype=float), np.array(f_high, dtype=float))
        v_high = np.array(top_volume, dtype=float)
        values, volume = self.measures(*points(every, low))
        f_low = self.excess(values)
        step = 0.25
        floor = math.log(SMALLEST)
        while ((f_low > 0.0) & (low > floor)).any():  # the guess does not fit: go down until it does
            bad = np.flatnonzero((f_low > 0.0) & (low > floor))
            high[bad], f_high[bad], v_high[bad] = low[bad], f_low[bad], volume[bad]
            low[bad] = np.maximum(low[bad] - step, floor)
            step *= 2.0
            v, vol = self.measures(*points(bad, low[bad]))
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
            if prune and (n > 1 or floor > 0.0):
                out &= v_high >= max(float(volume.max()), floor) * (1.0 - TIE)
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
            v, vol = self.measures(*points(idx, middle))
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


class _Corners:
    """The wedges whose footprint ends at a vertex of the section inside the face of the largest wedge, a little into
    the segment beyond (:data:`OVERLAP`), one with each end there: where the segments start and stop being touched, and
    where the volume along the face has its peaks (kinks) — spec 010, decision 31 (R01-36 of the review) and spec 012,
    decision 46. For an end at a point v of the face, its apex is on the line v − t d (d the side of the cone of that
    end), and the wedges of the line are nested: the largest that fits is the largest t, a family of one parameter
    x = log(t / t_max) for :meth:`_Curved.solve` (:meth:`points`); t is at most t_max, where the line leaves the cone of
    the largest wedge."""

    def __init__(self, search: _Curved, cone, apex) -> None:
        self.search = search
        self.p = np.asarray(apex, dtype=float)
        face = search.face
        # the side of the cone through the first point of the face (fraction 0), and the other one
        first = face.points[0] - self.p
        on_a = abs(float(cone.side_a[0] * first[1] - cone.side_a[1] * first[0])) <= 1e-9 * np.linalg.norm(first)
        side_low, side_high = (cone.side_a, cone.side_b) if on_a else (cone.side_b, cone.side_a)
        length = float(face.reach[-1])
        ends, sides = [], []
        for vertex in search.section:
            at = _fraction_on(face, vertex)
            if at is None or not 1e-9 < at < 1.0 - 1e-9:
                continue
            for offset, side in ((OVERLAP, side_high), (-OVERLAP, side_low)):
                ends.append(face.at(np.array([at + offset]))[0])
                sides.append(np.asarray(side, dtype=float))
        self.ends, self.sides, self.t_max = np.zeros((0, 2)), np.zeros((0, 2)), np.zeros(0)
        if not ends or length <= 0.0:
            return
        ends, sides = np.array(ends), np.array(sides)
        basis = np.column_stack([cone.side_a, cone.side_b])
        reach = np.array([np.linalg.solve(basis, v - self.p) for v in ends])  # v − p = α a + β b
        use_a = np.all(np.isclose(sides, np.asarray(cone.side_a)[None, :]), axis=1)
        t_max = np.where(use_a, reach[:, 0], reach[:, 1])
        keep = t_max > 0.0
        self.ends, self.sides, self.t_max = ends[keep], sides[keep], t_max[keep]

    def __len__(self) -> int:
        return len(self.t_max)

    def points(self, rows, x):
        """The wedges of the lines ``rows`` at ``x``, as :meth:`_Curved.measures` takes them."""

        search = self.search
        q = self.ends[rows] - (self.t_max[rows] * np.exp(x))[:, None] * self.sides[rows]
        local = 2.0 * q - self.p  # the centre of a ray through q: q = c + ½ (p − c)
        centres = np.array([lift(c, search.apex3, search.pyramid.normals, search.frame) for c in local])
        return local, centres, np.full(len(rows), 0.5)

    def apex(self, k: int, x: float) -> np.ndarray:
        return self.ends[k] - self.t_max[k] * math.exp(x) * self.sides[k]

    def ray(self, k: int, x: float) -> tuple[np.ndarray, float, float] | None:
        """The wedge of line ``k`` at ``x`` as one of a ray: the centre c on the face where the ray from the apex p of
        the largest wedge through its apex q meets the section, its factor s (q = c + s (p − c)) and the fraction of
        the face of c; None when it is not one of a ray of the face."""

        search = self.search
        q = self.apex(k, x)
        hit = perimeter._first_hit(search.section, self.p, q - self.p, perimeter.CONTACT_TOL * search.size)
        if hit is None:
            return None
        centre = np.asarray(hit[2], dtype=float)
        s = float(np.linalg.norm(q - centre) / np.linalg.norm(self.p - centre))
        at = _fraction_on(search.face, centre)
        if not 0.0 < s < 1.0 or at is None:
            return None
        return centre, s, at


def _best(u: np.ndarray, volume: np.ndarray) -> int:
    """The centre of largest volume; on a tie (within :data:`TIE`), the nearest to the middle of the face."""

    top = float(volume.max())
    near = np.flatnonzero(volume >= top - TIE * max(abs(top), 1e-300))
    return int(near[np.argmin(np.abs(u[near] - 0.5))])


def _peaks(u: np.ndarray, volume: np.ndarray, count: int, settled: np.ndarray | None = None,
           ray: np.ndarray | None = None) -> list[tuple[int, float, float]]:
    """The ``count`` largest local peaks of the volume along the face: (index into ``u``, and the fractions of the face of
    the rays on each side, between which it is refined). The profile is that of the rays (``ray``; all when None): each
    the largest wedge of its ray. A peak is no smaller than the rays on each side and larger than one of them (both within
    :data:`TIE`: in the middle of a flat stretch, where every place gives the same wedge, there is nothing to refine);
    a wedge set at a vertex is a peak against the rays on each side, but it bounds no interval (it is the largest with
    an end at that vertex, not the largest of its ray). With ``settled``, only a wedge whose factor was found is a peak
    (one the search left, smaller than the best, has the volume of the bottom of its bracket). The largest first, on a
    tie the nearest to the middle of the face."""

    n = len(u)
    ray = np.ones(n, dtype=bool) if ray is None else np.asarray(ray, dtype=bool)
    rays = np.flatnonzero(ray)
    rays = rays[np.argsort(u[rays], kind="stable")]
    ru = u[rays]
    found = []
    for k in range(n):
        if (settled is not None and not settled[k]) or not volume[k] > 0.0:
            continue
        if ray[k]:
            r = int(np.flatnonzero(rays == k)[0])
            sides = [j for j in (r - 1, r + 1) if 0 <= j < len(rays)]
            left, right = ru[max(r - 1, 0)], ru[min(r + 1, len(rays) - 1)]
        else:
            r = int(np.searchsorted(ru, u[k], side="right"))
            sides = [j for j in (r - 1, r) if 0 <= j < len(rays)]
            left, right = ru[max(r - 1, 0)], ru[min(r, len(rays) - 1)]
        near = [volume[rays[j]] for j in sides]
        if all(volume[k] >= x * (1.0 - TIE) for x in near) and any(volume[k] > x * (1.0 + TIE) for x in near):
            found.append((k, float(left), float(right)))
    found.sort(key=lambda f: (-volume[f[0]], abs(u[f[0]] - 0.5)))
    return found[:count]


class _Known:
    """The wedges found by the search of :func:`scale_perimeter`: per wedge its fraction ``u`` of the face, its
    parameter (log s for a ray, x for a line of :class:`_Corners`: ``line`` its row, −1 for a ray), log s, volume,
    measures, bracket above and whether its factor was found (``settled``: not left by the search for being small)."""

    KEYS = ("x", "volume", "values", "high", "f_high", "v_high")

    def __init__(self) -> None:
        self.u = np.zeros(0)
        self.line = np.zeros(0, dtype=int)
        self.log_s = np.zeros(0)
        self.settled = np.zeros(0, dtype=bool)
        self.x = self.volume = self.high = self.f_high = self.v_high = np.zeros(0)
        self.values = None

    def add(self, u, line, log_s, found, settled) -> None:
        self.u = np.concatenate([self.u, np.asarray(u, dtype=float)])
        self.settled = np.concatenate([self.settled, np.asarray(settled, dtype=bool)])
        self.line = np.concatenate([self.line, np.asarray(line, dtype=int)])
        self.log_s = np.concatenate([self.log_s, np.asarray(log_s, dtype=float)])
        for key, value in zip(self.KEYS, found):
            old = getattr(self, key)
            setattr(self, key, value if old is None else np.concatenate([old, value]))

    def best_volume(self) -> float:
        return float(self.volume.max()) if len(self.volume) else 0.0


def _settled(search: _Curved, found, tol: float) -> np.ndarray:
    """The rows of a :meth:`_Curved.solve` whose factor was found (to ``tol``, or exactly on the limit, or none):
    not those it left for being smaller than the best."""

    low, _, values, high, *_ = found
    with np.errstate(invalid="ignore"):
        exact = np.abs(search.excess(values)) <= 1e-12
    return ~np.isfinite(low) | (high - low <= tol * (1.0 + 1e-9)) | exact


def scale_perimeter(region: perimeter.Region, pyramid, cone, solid: Solid, frame, section,
                    candidates: list[Candidate], sizes: Sizes, unit_weight: float,
                    joint_numbers=(1, 2, 3)) -> Scaled | None:
    """RF-6 to RF-8: a perimeter wedge scaled to its limits where its volume is largest (decisions 4 and 31); None
    when nothing limits it or it complies."""

    if not candidates or not _exceeded(candidates, sizes):
        return None
    flat = len(region.outline) == 3  # its apex and the two ends of one flat face (aligned segments are one)
    position = 0.5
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
        start = min(exceed)
        largest = float(sizes.volume)
        known = _Known()
        u = np.linspace(0.0, 1.0, GRID)
        found = search.solve(u, np.full(GRID, start), np.zeros(GRID), np.full(GRID, top), np.full(GRID, largest),
                             SEARCH_TOL)
        known.add(u, np.full(GRID, -1), found[0], found, _settled(search, found, SEARCH_TOL))
        corners = _Corners(search, cone, region.apex) if CORNERS else None
        if corners is not None and len(corners):  # decision 31: the wedges set at the vertices, where the kinks are
            n = len(corners)
            values, volume = search.measures(*corners.points(np.arange(n), np.zeros(n)))
            f_top = search.excess(values)
            # the bracket as in a homothety about the vertex (the wedges of a line are one near a flat face: the
            # measure that governs grows as t to its power), measured a little above it in one batch, so that it starts
            # narrow and a line whose wedges cannot pass the best is left at once
            with np.errstate(divide="ignore", invalid="ignore"):
                power = np.array([candidates[int(np.argmax(r))].power for r in values / search.limits[None, :]])
                guess = np.where(np.isfinite(f_top), -f_top / power, CORNER_GUESS)
            guess = np.clip(guess, math.log(SMALLEST), -SEARCH_TOL)
            wide = f_top > 0.0
            above = guess * (1.0 - CORNER_BRACKET)
            f_above, v_above = f_top.copy(), volume.copy()
            if wide.any():
                rows = np.flatnonzero(wide)
                v, v_above[rows] = search.measures(*corners.points(rows, above[rows]))
                f_above[rows] = search.excess(v)
            narrow = wide & (f_above > 0.0)
            low = np.where(narrow, guess * (1.0 + CORNER_BRACKET), np.where(wide, above, 0.0))
            high = np.where(narrow, above, 0.0)
            found = search.solve(np.zeros(n), low, high, np.where(narrow, f_above, f_top),
                                 np.where(narrow, v_above, volume), PEAK_TOL, points=corners.points,
                                 floor=known.best_volume())
            rows, at, log_s = [], [], []
            for k in range(n):
                # one left by the floor is smaller than the best and its bracket is open: its volume (the bottom of the
                # bracket) and its place on the face would mislead the peaks
                if not math.isfinite(found[0][k]) or found[3][k] - found[0][k] > PEAK_TOL:
                    continue
                ray = corners.ray(k, float(found[0][k]))
                if ray is not None:
                    rows.append(k)
                    at.append(ray[2])
                    log_s.append(math.log(ray[1]))
            if rows:
                rows = np.array(rows)
                known.add(at, rows, log_s, tuple(value[rows] for value in found), np.ones(len(rows), dtype=bool))
        for stage in range(REFINEMENTS + BEST_REFINEMENTS):
            # new centres around each of the best peaks (decision 31: not only the first), then around the best alone;
            # a wedge the search left counts with the top of its bracket (all that is known: it is below the best)
            reach = np.where(known.settled, known.volume, np.maximum(known.volume, known.v_high))
            new_u = []
            for b, left, right in _peaks(known.u, reach, PEAKS if stage < REFINEMENTS else 1, ray=known.line < 0):
                for x in np.linspace(left, right, REFINE + 2)[1:-1]:
                    if np.abs(known.u - x).min() > 1e-12 and all(abs(x - y) > 1e-12 for y in new_u):  # not twice
                        new_u.append(float(x))
            count = len(new_u)
            if not count:
                break
            new_u = np.array(new_u)
            # the guess, log s of the rays found on each side (linear in u), and the bracket a little above it,
            # measured in one batch and raised step by step while it fits: it starts narrow, and a centre that cannot
            # pass the best is left at once
            rays = (known.line < 0) & known.settled & np.isfinite(known.x)
            if rays.any():
                order = np.argsort(known.u[rays])
                guess = np.interp(new_u, known.u[rays][order], known.x[rays][order])
            else:
                guess = np.full(count, start)
            local, centres = search.centres(new_u)
            low = guess - REFINE_GUESS
            high = np.minimum(guess + REFINE_GUESS, 0.0)
            values, v_high = search.measures(local, centres, np.exp(high))
            f_high = search.excess(values)
            step = 2.0 * REFINE_GUESS
            raise_ = (f_high <= 0.0) & (high < 0.0)
            while raise_.any():
                rows = np.flatnonzero(raise_)
                low[rows] = high[rows]
                high[rows] = np.minimum(high[rows] + step, 0.0)
                values, v_high[rows] = search.measures(local[rows], centres[rows], np.exp(high[rows]))
                f_high[rows] = search.excess(values)
                step *= 2.0
                raise_ = (f_high <= 0.0) & (high < 0.0)
            found = search.solve(new_u, low, high, f_high, v_high, PEAK_TOL, floor=known.best_volume())
            known.add(new_u, np.full(count, -1), found[0], found, _settled(search, found, PEAK_TOL))
        # decision 31: the largest of the search, measured again on the wedge given (``_Exact``), whose measures
        # may differ near a vertex or in a recess; the next ones while they may still be larger there (where the
        # search measures too much, next to a vertex, so it does in the rest of that stretch of the first grid)
        volume = known.volume.copy()
        volume[~np.isfinite(known.x)] = 0.0
        stretch = np.minimum((known.u * (GRID - 1)).astype(int), GRID - 2)
        upper = np.maximum(volume, np.where(np.isfinite(known.v_high), known.v_high, volume))
        chosen = None
        checked = 0
        for _ in range(4 * VERIFY):
            if checked >= VERIFY or not (volume > 0.0).any():
                break
            b = _best(known.u, volume)
            if chosen is not None and np.where(volume > 0.0, upper, 0.0).max() <= chosen[0] * (1.0 + VERIFY_TOL):
                break  # none can pass the best given, even at the top of its bracket
            searched = volume[b]
            volume[b] = 0.0
            found = _final(b, known, search, corners, region, pyramid, cone, frame, section, candidates,
                           unit_weight, joint_numbers)
            if found is None or not found[0] > 0.0:
                # no wedge given there (in a recess, the search measures rock beyond it): neither where the search
                # measures that same wedge
                volume[np.abs(volume - searched) <= TIE * searched] = 0.0
                continue
            checked += 1
            if found[0] < searched * (1.0 - VERIFY_TOL):
                volume[stretch == stretch[b]] = 0.0  # the search measures too much here: so it does next to it
            if chosen is None or found[0] > chosen[0] * (1.0 + TIE):
                chosen, chosen_b = found, b
        if chosen is None:
            return None  # no wedge is left anywhere
        volume_given, scaled = chosen
        # spec 010, decision 32 (R01-06): the same volume with another shape on each side (a volume or weight limit)
        # keeps decision 4 and says its range; otherwise a straight footprint goes to the middle of its stretch
        run = _run(known, chosen_b, search, region, cone, section) if scaled.parameter in ("volume", "weight") else None
        if run is not None:
            return replace(scaled, run=run)
        return _centred(scaled, volume_given, region, pyramid, cone, frame, section, search, joint_numbers)
    scaled = perimeter.region_from_apex(section, cone, apex)
    if scaled is None:
        return None
    return Scaled(s, parameter, joint, region=scaled, position=position)


def _run(known: _Known, b: int, search: _Curved, region: perimeter.Region, cone, section) -> ranges.Range | None:
    """Spec 010, decision 32 (R01-06, RF-2): the rays of the search on each side of the wedge ``b`` chosen whose volume
    ties with it to :data:`PLACE_TIE` (a volume or weight limit gives the same volume with another shape all along the
    face), contiguous and at least :data:`RUN_LEAST`: the middles of the footprints of the first and the last, and the
    length of the face their centres span. Known to the resolution of the search. None when there is no such run."""

    rays = np.flatnonzero((known.line < 0) & known.settled & np.isfinite(known.x) & (known.volume > 0.0))
    if len(rays) < RUN_LEAST:
        return None
    order = rays[np.argsort(known.u[rays], kind="stable")]
    reference = float(known.volume[b])
    tied = known.volume[order] >= reference * (1.0 - PLACE_TIE)
    k = int(np.argmin(np.abs(known.u[order] - known.u[b])))
    if not tied[k]:
        return None
    low = high = k
    while low > 0 and tied[low - 1]:
        low -= 1
    while high < len(order) - 1 and tied[high + 1]:
        high += 1
    if high - low + 1 < RUN_LEAST:
        return None
    ends_ = []
    apex = np.asarray(region.apex, dtype=float)
    for row in (order[low], order[high]):
        local, _ = search.centres(known.u[row:row + 1])
        s = math.exp(float(known.x[row]))
        where = perimeter.region_from_apex(section, cone, local[0] + s * (apex - local[0]))
        if where is None:
            return None
        middle = _middle(where)
        ends_.append((float(middle[0]), float(middle[1])))
    length = float(known.u[order[high]] - known.u[order[low]]) * float(search.face.reach[-1])
    return ranges.Range("face", tuple(ends_), length)


def _centred(scaled: Scaled, volume: float, region: perimeter.Region, pyramid, cone, frame, section, search: _Curved,
             joint_numbers) -> Scaled:
    """Spec 010, decision 32 (R01-06, RF-1): a wedge whose footprint lies on a straight stretch of the face of the largest
    wedge is the same wedge anywhere along it (a translation): the one in the middle of that stretch, with the same volume
    (``volume``, m³) and apex height; its ``position``, the fraction of the face of the centre of its ray when that is on
    the face. ``scaled`` as it is when it cannot move or is already in the middle."""

    polygon = np.asarray(section, dtype=float)
    size = float(np.ptp(polygon, axis=0).max())
    found = ranges.straight_slide(region.outline[1:], scaled.region.outline, size)
    if found is None:
        return scaled
    slide, _ = found
    shift = slide.middle
    if abs(shift) <= ranges.POSITION_TOL * size:
        return scaled
    apex = np.asarray(scaled.region.apex, dtype=float) + shift * np.asarray(slide.direction)
    where = perimeter.region_from_apex(polygon, cone, apex)
    if where is None or len(where.outline) != 3:
        return scaled
    size_there = measures(perimeter_solid(where, pyramid, frame, joint_numbers), frame)
    same = (math.isclose(float(size_there.volume), volume, rel_tol=1e-9)
            and math.isclose(perimeter.apex_height(polygon, where.apex),
                             perimeter.apex_height(polygon, scaled.region.apex), rel_tol=1e-9, abs_tol=1e-12 * size))
    if not same:
        return scaled
    s = float(scaled.factor)
    centre = (apex - s * np.asarray(region.apex, dtype=float)) / (1.0 - s)
    at = _fraction_on(search.face, centre)
    return replace(scaled, region=where, position=scaled.position if at is None else at)


def _final(b: int, known: _Known, search: _Curved, corners, region, pyramid, cone, frame, section, candidates,
           unit_weight, joint_numbers) -> tuple[float, Scaled] | None:
    """The wedge ``b`` of the search of :func:`scale_perimeter` as it is given, with its volume (m³): from the bottom
    of its bracket (it fits as the search measures it), its factor is found to :data:`FINAL_TOL` on the wedge of its
    apex (``_Exact``; decision 31: once, not first in the search and then again there); None when there is none."""

    position = float(known.u[b])
    line = int(known.line[b])
    values = known.values[b:b + 1]
    if line < 0:
        s = float(math.exp(known.x[b]))
        local, _ = search.centres(known.u[b:b + 1])
        centre = local[0]
    else:  # a wedge set at a vertex: the ray it is on
        ray = corners.ray(line, float(known.x[b]))
        if ray is None:
            return None
        centre, s, position = ray
    if not s < UNSCALED:
        return None
    ratio = values[0] / search.limits
    which = int(np.argmax(ratio))  # the first of the largest: the order of the ties
    parameter, joint = candidates[which].parameter, candidates[which].joint
    exact = _Exact(region, pyramid, cone, frame, section, candidates, unit_weight, centre, joint_numbers)
    found = exact.refine(s)
    if found is not None:  # a section with recesses: the wedge of its apex is smaller than the one searched
        s, parameter, joint = found
    where = exact.region(s)  # decision 48 of spec 012: the region already made for that factor, if any
    if where is None:
        return None
    built = exact.built.get(s)
    size = built[1] if built is not None else measures(perimeter_solid(where, pyramid, frame, joint_numbers), frame)
    return float(np.nan_to_num(size.volume)), Scaled(s, parameter, joint, region=where, position=position)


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
        #: the wedge given at each factor measured: its solid and measures (spec 012, decision 46)
        self.built: dict[float, tuple] = {}
        #: spec 012, decision 48 (R01-13): the region and what :meth:`excess` gives at each factor, kept: both depend on
        #: the factor only, and a factor asked again (the check of :func:`_exact`, the wedge chosen) is not built again
        self.regions: dict[float, perimeter.Region | None] = {}
        self.known: dict[float, tuple[float, list[float]]] = {}

    def region(self, s: float) -> perimeter.Region | None:
        """The region of the wedge given with the factor ``s`` (None: there is none)."""

        if s not in self.regions:
            apex = self.centre + s * (self.apex2 - self.centre)
            self.regions[s] = perimeter.region_from_apex(self.section, self.cone, apex)
        return self.regions[s]

    def solid(self, s: float) -> Solid | None:
        """The solid of the wedge given with the factor ``s``, to be measured (None: there is none)."""

        where = self.region(s)
        return None if where is None else perimeter_solid(where, self.pyramid, self.frame, self.numbers)

    def prime(self, s: float, size) -> None:
        """Decision 48: what :meth:`excess` gives at ``s`` from the measures ``size`` of :meth:`solid` taken elsewhere
        (with others, in one call to the core)."""

        if s not in self.known:
            self.known[s] = self._read(s, size)

    def excess(self, s: float) -> tuple[float, list[float]]:
        """F of the wedge given with the factor ``s``, and the ratio of each measure to its limit."""

        if s not in self.known:
            if self.region(s) is None:
                self.known[s] = (-math.inf, [0.0] * len(self.candidates))
            else:
                self.known[s] = self._read(s, measures(self.solid(s), self.frame))
        return self.known[s]

    def _read(self, s: float, size) -> tuple[float, list[float]]:
        apex = self.centre + s * (self.apex2 - self.centre)
        solid = size.solid  # spec 005, decision 17: as it was measured
        if size.code in _GONE and not size.failed:
            return -math.inf, [0.0] * len(self.candidates)
        if size.code != int(Code.OK) or size.failed:  # a block that cannot be made (a side of the cone through a
            return math.inf, [math.inf] * len(self.candidates)  # vertex, a thick part that fails): no
        sizes = Sizes(np.nan_to_num(size.trace), np.nan_to_num(size.persistence), float(size.volume),
                      float(size.volume) * self.unit_weight, float(size.exposed_area),
                      perimeter.apex_height(self.section, apex), float(size.z_length))
        self.built[s] = (solid, size)
        ratios = [sizes.of(c) / c.limit for c in self.candidates]
        top = max(ratios)
        return (math.log(top) if top > 0.0 else -math.inf), ratios

    def refine(self, s: float, tol: float = FINAL_TOL) -> tuple[float, str, int | None] | None:
        """The largest factor near ``s`` that fits the wedge given (up from ``s`` when it is smaller than its limit,
        down when a measure with a jump passes it there), to ``tol`` in log s, and what governs it; None when the
        wedge given at ``s`` is already on its limit."""

        f_low, ratios = self.excess(s)
        if -1e-9 < f_low <= 0.0:
            return None
        low, high = math.log(s), 0.0
        f_high = math.nan
        if math.isfinite(f_low):
            # first a step to the limit as in a homothety, a little past it (spec 010, decision 31): the measures of
            # the wedge given differ from those searched by little, so the bracket is narrow from the start
            power = self.candidates[int(np.argmax(ratios))].power
            trial = min(low - 1.02 * f_low / power, 0.0)
            if trial < 0.0 and trial > math.log(SMALLEST):
                f, r = self.excess(math.exp(trial))
                if f_low > 0.0 and f <= 0.0:
                    high, f_high, low, f_low, ratios = low, f_low, trial, f, r
                elif f_low < 0.0 and f > 0.0:
                    high, f_high = trial, f
                elif f_low < 0.0 and f <= 0.0:
                    low, f_low, ratios = trial, f, r
                    if f > -1e-12:  # on its limit
                        which = int(np.argmax(ratios))
                        return math.exp(low), self.candidates[which].parameter, self.candidates[which].joint
        if math.isnan(f_high):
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
            if high - low <= tol:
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


# ------------------------------------------------------------ the wedge of each segment (spec 012, decision 46)

#: R01-02 of the review: the centres at equal distances along the face (k/29, k = 0 to 29) where the wedge of each
#: segment is sought first (RF-2: never less than the largest of them); the rounds of refinement around the best centre
#: of each segment, with their new centres; the guess of the bracket above a centre, in log s
POSITIONS = 30
PLACE_REFINEMENTS = 1
PLACE_REFINE = 3
PLACE_GUESS = 0.02
#: the tolerance of those centres, in log s: the ones that may be the largest of a segment are then solved to
#: FINAL_TOL
PLACE_TOL = 1e-3
#: two placed wedges whose volumes (measured on the wedges given) are within this fraction are the same size: the one
#: whose footprint is centred nearest the middle of the segment is kept
PLACE_TIE = 1e-4
#: a wedge given within this of its limit (in log of the measure) is on it
PLACE_FIT = 1e-6
#: how far past a vertex of the face the end of a wedge set there reaches (a fraction of the length of the face): into
#: the segment beyond, so that it rests on it
OVERLAP = 1e-7
#: the steps of :func:`_exact` by the power of the measure that governs a wedge given that is not on its limit, a little
#: short of it, in their order
PLACE_MARGINS = (1.02, 1.2, 2.0)
#: spec 012, decision 48 (R01-13): the wedges given of :func:`place` measured in batches (``_exact_all``); False measures
#: them one by one, as before (what the tests compare with)
BATCH_EXACT = True


@dataclass(frozen=True)
class Placed:
    """Decision 46: a scaled wedge, ``scaled``, the largest that fits its limits where it is, and the ``segments`` it
    rests on; ``volume`` (m³), that of the wedge given (NaN on a flat face: that of the wedge of the deterministic
    analysis), and its ``solid`` and ``size`` (measures) when they were built (None: to build)."""

    segments: tuple[int, ...]
    scaled: Scaled
    volume: float
    solid: Solid | None = None
    size: object = None  # its ``solid.Measures``


@dataclass
class _Spot:
    """A wedge of the search: the ``centre`` of its ray on the face (local x, y) and its fraction ``u`` of the face, log
    s (``low``), its volume and region (None: no wedge), the bracket above (while it is not ``final``, solved to
    :data:`FINAL_TOL`) and, final, its measures (``values``)."""

    u: float
    centre: np.ndarray
    low: float
    volume: float
    region: perimeter.Region | None
    high: float = math.nan
    f_high: float = math.nan
    v_high: float = math.nan
    final: bool = False
    values: np.ndarray | None = None

    @property
    def segments(self) -> tuple[int, ...]:
        return () if self.region is None else self.region.segments

    @property
    def middle(self) -> np.ndarray:
        return _middle(self.region)



class _Placing:
    """The search of the wedge of each segment on the curved face of ``region``: the wedges of the rays from its apex
    p to the centres of its face (``_Curved``) and those set at its vertices (a family of one parameter each: the
    apex on the line through the vertex along a side of the cone). Each stage goes to OGR-CoreBlock in one batch."""

    def __init__(self, region, pyramid, cone, solid, frame, section, candidates, sizes, unit_weight):
        self.search = _Curved(region, pyramid, solid, frame, section, candidates, unit_weight)
        self.cone, self.section, self.pyramid, self.frame = cone, section, pyramid, np.asarray(frame, dtype=float)
        exceed = [math.log(c.limit / sizes.of(c)) / c.power for c in candidates if sizes.of(c) > c.limit]
        self.start = min(exceed)
        self.top = max(math.log(sizes.of(c) / c.limit) for c in candidates if sizes.of(c) > 0.0)
        self.largest = float(sizes.volume)
        self.rays: dict[float, _Spot] = {}
        self.p = np.asarray(region.apex, dtype=float)

    def _region(self, centre: np.ndarray, low: float) -> perimeter.Region | None:
        if not math.isfinite(low):
            return None
        return perimeter.region_from_apex(self.section, self.cone, centre + math.exp(low) * (self.p - centre))

    def ray_spots(self, u, guess) -> list[_Spot]:
        """The wedges of the rays to the fractions ``u`` of the face, those not known yet solved (to
        :data:`PLACE_TOL`) from ``guess`` (log s; NaN: from the largest wedge)."""

        u = np.asarray(u, dtype=float)
        guess = np.where(np.isfinite(guess), guess, self.start)
        new = [i for i, x in enumerate(u) if float(x) not in self.rays]
        if new:
            search = self.search
            uu, gg = u[new], np.minimum(guess[new], 0.0)
            # the bracket above, measured a little above the guess so that Illinois starts narrow
            above = np.minimum(gg + PLACE_GUESS, 0.0)
            local, centres = search.centres(uu)
            values, volume = search.measures(local, centres, np.exp(above))
            f_above = search.excess(values)
            fits = f_above <= 0.0
            high = np.where(fits, 0.0, above)
            f_high = np.where(fits, self.top, f_above)
            v_high = np.where(fits, self.largest, volume)
            low = np.where(fits, above, gg - PLACE_GUESS)
            low, volume, _, high, f_high, v_high = search.solve(uu, low, high, f_high, v_high, PLACE_TOL,
                                                                prune=False)
            for k, x in enumerate(uu):
                region = self._region(local[k], low[k])
                self.rays[float(x)] = _Spot(float(x), local[k], float(low[k]),
                                            float(volume[k]) if region is not None else 0.0, region, float(high[k]),
                                            float(f_high[k]), float(v_high[k]))
        return [self.rays[float(x)] for x in u]

    def ordered(self) -> list[_Spot]:
        return [self.rays[x] for x in sorted(self.rays)]

    def vertex_spots(self) -> list[_Spot]:
        """The largest wedges whose footprint ends at each vertex of the section inside the face (:class:`_Corners`),
        solved to :data:`FINAL_TOL`. None is left for being small: a smaller one may be the least favourable
        (decision 46, 14)."""

        search = self.search
        corners = _Corners(search, self.cone, self.p)
        n = len(corners)
        if not n:
            return []
        values, volume = search.measures(*corners.points(np.arange(n), np.zeros(n)))
        f_top = search.excess(values)
        fits = f_top <= 0.0
        x, volume, values, *_ = search.solve(np.zeros(n), np.where(fits, 0.0, CORNER_GUESS), np.zeros(n), f_top,
                                             volume, FINAL_TOL, prune=False, points=corners.points)
        out = []
        for k in range(n):
            if not math.isfinite(x[k]):
                continue
            found = corners.ray(k, float(x[k]))
            if found is None:
                continue
            centre, s, at = found
            q = corners.apex(k, float(x[k]))
            region = perimeter.region_from_apex(self.section, self.cone, q)
            if region is not None:
                out.append(_Spot(at, centre, math.log(s), float(volume[k]), region, final=True,
                                 values=np.asarray(values[k], dtype=float)))
        return out

    def finish(self, spots: list[_Spot]) -> None:
        """The ray wedges of ``spots`` that are not final, solved to :data:`FINAL_TOL` from their brackets."""

        rest = [s for s in spots if not s.final]
        if not rest:
            return
        u = np.array([s.u for s in rest])
        low, volume, values, *_ = self.search.solve(u, np.array([s.low for s in rest]), np.array([s.high for s in rest]),
                                                    np.array([s.f_high for s in rest]),
                                                    np.array([s.v_high for s in rest]), FINAL_TOL, prune=False)
        for k, spot in enumerate(rest):
            spot.low, spot.volume, spot.values, spot.final = float(low[k]), float(volume[k]), values[k], True
            spot.region = self._region(spot.centre, spot.low)


def _fraction_on(face: _Face, point) -> float | None:
    """The fraction of the length of ``face`` where ``point`` lies on it, None when it is not on it."""

    point = np.asarray(point, dtype=float)
    size = max(float(face.reach[-1]), 1e-300)
    for i in range(len(face.steps)):
        a, b = face.points[i], face.points[i + 1]
        step = b - a
        length = float(face.steps[i])
        if length <= 0.0:
            continue
        t = float((point - a) @ step) / (length * length)
        if -1e-12 <= t <= 1.0 + 1e-12 and float(np.linalg.norm(a + t * step - point)) <= 1e-9 * size:
            return float((face.reach[i] + min(max(t, 0.0), 1.0) * length) / size)
    return None


def _segment_middles(section: np.ndarray) -> dict[int, np.ndarray]:
    """The middle of each segment (segment k joins the vertices k − 1 and k, from 1: spec 002, RF-22)."""

    n = len(section)
    return {k: 0.5 * (section[k - 1] + section[k % n]) for k in range(1, n + 1)}


def _choose(spots, segment: int, middle: np.ndarray):
    """The largest of ``spots`` that rests on ``segment``; within :data:`PLACE_TIE`, the one whose footprint is centred
    nearest the ``middle`` of the segment. None when none rests on it."""

    on = [s for s in spots if s.region is not None and s.volume > 0.0 and segment in s.segments]
    if not on:
        return None
    top = max(s.volume for s in on)
    near = [s for s in on if s.volume >= top * (1.0 - PLACE_TIE)]
    return min(near, key=lambda s: float(np.linalg.norm(s.middle - middle)))


def place(region: perimeter.Region, pyramid, cone, solid: Solid, frame, section, candidates: list[Candidate],
          sizes: Sizes, unit_weight: float, joint_numbers, scaled: Scaled, continuous: bool = True,
          varies: bool = True) -> tuple[Placed, ...]:
    """Spec 012, decision 46 (R01-02, RF-1, RF-2; point 14, the change of the owner of 2026-12-18): the wedges of the
    positions sought along the face of the largest wedge ``region``, each the largest wedge scaled to its limits there,
    with the segments it rests on (each segment takes the least favourable datum of those that rest on it);
    ``scaled``, that of the deterministic analysis (the largest of all, :func:`scale_perimeter`), is among them. Every
    apex inside the largest wedge is on one ray from its apex p to a centre c of its face, and the wedges of one ray are
    nested (the cone at q = c + s (p − c) is inside the one at a larger s), so the largest that fits and rests on a
    segment is the largest of its ray for some centre (block theory: the wedge as a translate of the joint pyramid,
    Goodman and Shi 1985, ch. 8). Sought: the 30 centres at equal distances along the face (k/29), the wedges set at
    each vertex of the face (:meth:`_Placing.vertex_spots`), a refinement around the largest of each segment and
    ``scaled``; each measured again on the wedge given (``_Exact``). ``continuous`` False: the 30 alone (the rule of the
    reference program, found by comparison). On a flat face every centre gives the same wedge (a homothety about a
    point of a straight face): one centred on each segment and, when what acts on it ``varies`` with the place (support,
    water, field stress), the 30 centres too."""

    section = np.asarray(section, dtype=float)
    middles = _segment_middles(section)
    if len(region.outline) == 3:
        return _place_flat(region, cone, section, scaled, middles, varies)
    placing = _Placing(region, pyramid, cone, solid, frame, section, candidates, sizes, unit_weight)
    placing.ray_spots(np.linspace(0.0, 1.0, POSITIONS), np.full(POSITIONS, np.nan))
    others: list[_Spot] = []
    best = None
    if continuous:
        others += placing.vertex_spots()
        for _ in range(PLACE_REFINEMENTS):
            _refine(placing, others, region.segments, middles)
        if scaled.position is not None and scaled.region is not None:
            centre = placing.search.face.at(np.array([scaled.position]))
            best = _Spot(float(scaled.position), centre[0], math.log(scaled.factor), math.inf, scaled.region,
                         final=True)
            others.append(best)
    pool = [s for s in placing.ordered() + others if s.region is not None and s.volume > 0.0]
    placing.finish(pool)
    largest = set(region.segments)
    out, seen = [], set()
    exact = _exact_all(pool, best, scaled, placing, region, pyramid, cone, frame, section, candidates, unit_weight,
                       joint_numbers) if BATCH_EXACT else \
        [_exact(spot, scaled if spot is best else None, placing, region, pyramid, cone, frame, section, candidates,
                unit_weight, joint_numbers) for spot in pool]
    for spot, found in zip(pool, exact):
        if found is None:
            continue
        given, volume, built = found
        key = tuple(np.round(np.asarray(given.region.apex, dtype=float), 9))
        on = tuple(s for s in given.region.segments if s in largest)
        if on and key not in seen:
            seen.add(key)
            out.append(Placed(on, given, volume, *built))
    return tuple(sorted(out, key=lambda p: (p.segments, p.scaled.position or 0.0)))


def _middle(region: perimeter.Region) -> np.ndarray:
    """The middle of the footprint of ``region`` on the excavation (of the chord from A′ to B′)."""

    return 0.5 * (np.asarray(region.outline[1]) + np.asarray(region.outline[-1]))


def _start(spot: _Spot) -> float:
    """The factor :func:`_exact` starts from for ``spot`` (0: none)."""

    return float(math.exp(spot.low)) if math.isfinite(spot.low) else 0.0


def _margins(s: float, f: float, power: int) -> list[float]:
    """The factors of the steps of :func:`_exact` by the power of the measure that governs, a little short of the limit,
    in their order."""

    return [s * math.exp(-margin * f / power) if f > 0.0 else s * math.exp(-f / (margin * power))
            for margin in PLACE_MARGINS]


def _exact_all(pool, best, scaled: Scaled, placing: _Placing, region, pyramid, cone, frame, section, candidates,
               unit_weight, joint_numbers) -> list:
    """Spec 012, decision 48 (R01-13): :func:`_exact` of every spot of ``pool`` (``best``, the wedge of the deterministic
    analysis, ``scaled``), with what it measures asked for beforehand, in batches (``measures_many``: one call to the
    core per layout): first the wedges given at the factors of the search, then, for those not on their limit, the three
    steps of margin. Then :func:`_exact` of each, which finds them measured and decides as before, in the same order;
    ``refine`` measures one by one, as before (few need it)."""

    checks: list[_Exact | None] = []
    asked: list[tuple[_Exact | None, float, Solid]] = []
    for spot in pool:
        if spot is best:
            checks.append(None)
            asked.append((None, 0.0, perimeter_solid(scaled.region, pyramid, frame, joint_numbers)))
            continue
        s = _start(spot)
        check = _Exact(region, pyramid, cone, frame, section, candidates, unit_weight, spot.centre, joint_numbers)
        checks.append(check)
        if 0.0 < s < UNSCALED:
            built = check.solid(s)
            if built is not None:
                asked.append((check, s, built))
    sizes = measures_many([built for _, _, built in asked], frame)
    best_size = None
    for (check, s, _), size in zip(asked, sizes):
        if check is None:
            best_size = size
        else:
            check.prime(s, size)
    # the steps of margin of those not on their limit, all at once (the one taken is the first that fits, as before)
    asked = []
    for spot, check in zip(pool, checks):
        s = _start(spot)
        if check is None or not 0.0 < s < UNSCALED:
            continue
        f, ratios = check.excess(s)
        if -PLACE_FIT < f <= 0.0 or not math.isfinite(f):
            continue
        for trial in _margins(s, f, candidates[int(np.argmax(ratios))].power):
            built = check.solid(trial) if trial not in check.known else None
            if built is not None:
                asked.append((check, trial, built))
    for (check, trial, _), size in zip(asked, measures_many([built for _, _, built in asked], frame)):
        check.prime(trial, size)
    return [_exact(spot, scaled if spot is best else None, placing, region, pyramid, cone, frame, section, candidates,
                   unit_weight, joint_numbers, check=check, size=best_size if spot is best else None)
            for spot, check in zip(pool, checks)]


def _exact(spot: _Spot, scaled: Scaled | None, placing: _Placing, region, pyramid, cone, frame, section, candidates,
           unit_weight, joint_numbers, check: _Exact | None = None, size=None) -> tuple[Scaled, float, tuple] | None:
    """The wedge of ``spot`` as it is given (``_Exact``: its factor found again on the wedge of its apex when it is not
    on its limit, as :func:`scale_perimeter` does), its volume (m³) and its (solid, measures); ``scaled``, that of the
    deterministic analysis, is already. Decision 48: ``check``, its ``_Exact`` with what was measured beforehand, and
    ``size``, the measures of ``scaled`` (None: measured here)."""

    if scaled is None:
        s = _start(spot)
        if not 0.0 < s < UNSCALED:
            return None
        which = int(np.argmax(spot.values / placing.search.limits))
        parameter, joint = candidates[which].parameter, candidates[which].joint
        if check is None:
            check = _Exact(region, pyramid, cone, frame, section, candidates, unit_weight, spot.centre, joint_numbers)
        f, ratios = check.excess(s)
        if not -PLACE_FIT < f <= 0.0:  # not on its limit as the wedge given measures it
            # first a step by the power of the measure that governs (as in a homothety), a little short of it; if
            # that does not fit, found again (``refine``)
            power = candidates[int(np.argmax(ratios))].power
            for trial in _margins(s, f, power):
                g, moved = check.excess(trial)
                if g <= 0.0:
                    s, f, ratios = trial, g, moved
                    break
            if f > 0.0:
                found = check.refine(s, PLACE_FIT)
                if found is None:
                    return None
                s = found[0]
            which = int(np.argmax(check.excess(s)[1]))
            parameter, joint = candidates[which].parameter, candidates[which].joint
        where = check.region(s)  # decision 48: the region of that factor, made once
        if where is None:
            return None
        scaled = Scaled(s, parameter, joint, region=where, position=spot.u)
        if s in check.built:
            solid, size = check.built[s]
            return scaled, float(size.volume), (solid, size)
    elif size is not None:  # decision 48: measured beforehand with the others
        if size.code != int(Code.OK) or size.failed:
            return None
        return scaled, float(size.volume), (size.solid, size)
    size = measures(perimeter_solid(scaled.region, pyramid, frame, joint_numbers), frame)
    if size.code != int(Code.OK) or size.failed:
        return None
    return scaled, float(size.volume), (size.solid, size)


def _refine(placing: _Placing, others: list[_Spot], segments, middles) -> None:
    """Decision 46: new centres between the neighbouring centres of the best ray of each segment (a smooth peak of the
    volume between two centres); a segment whose best is a wedge set at a vertex needs none."""

    ordered = placing.ordered()
    index = {id(s): i for i, s in enumerate(ordered)}
    new_u, guess = [], []
    for segment in segments:
        best = _choose(ordered + others, segment, middles[segment])
        if best is None or id(best) not in index:
            continue
        i = index[id(best)]
        left, right = ordered[max(i - 1, 0)].u, ordered[min(i + 1, len(ordered) - 1)].u
        for x in np.linspace(left, right, PLACE_REFINE + 2)[1:-1]:
            if float(x) not in placing.rays and float(x) not in new_u:
                new_u.append(float(x))
                guess.append(best.low)
    if new_u:
        placing.ray_spots(np.array(new_u), np.array(guess))


def _place_flat(region: perimeter.Region, cone, section: np.ndarray, scaled: Scaled, middles,
                varies: bool = True) -> tuple[Placed, ...]:
    """Decision 46, a flat face: the wedge of ``scaled`` (its factor s) with its footprint centred on each segment of
    the face, within the face, and, when what acts on it ``varies`` with the place, at the 30 centres at equal distances
    too (point 14). A centre c (a fraction of the face) gives the footprint [c (1 − s), c (1 − s) + s]."""

    group = region.edge_segments[1]
    if scaled.region is None:
        return ()
    a, b = np.asarray(region.outline[1]), np.asarray(region.outline[2])
    apex = np.asarray(region.apex)
    step = b - a
    s = float(scaled.factor)
    n = len(section)
    centres = {0.5}
    for segment in group:
        ends = [float((section[k] - a) @ step / (step @ step)) for k in (segment - 1, segment % n)]
        t0, t1 = np.clip(min(ends), 0.0, 1.0), np.clip(max(ends), 0.0, 1.0)
        centres.add(round(float(np.clip((0.5 * (t0 + t1) - 0.5 * s) / (1.0 - s), 0.0, 1.0)), 12))
    if varies:
        centres |= {round(float(c), 12) for c in np.linspace(0.0, 1.0, POSITIONS)}
    out = []
    for c in sorted(centres):
        if abs(c - 0.5) <= 1e-12:  # the wedge of the deterministic analysis
            given = scaled
        else:
            point = a + c * step
            where = perimeter.region_from_apex(section, cone, point + s * (apex - point))
            if where is None:
                continue
            given = replace(scaled, region=where, position=c)
        on = tuple(k for k in given.region.segments if k in group)
        if on:
            out.append(Placed(on, given, math.nan))
    return tuple(sorted(out, key=lambda p: (p.segments, p.scaled.position or 0.0)))
