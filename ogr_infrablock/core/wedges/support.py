# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The support on each wedge (spec 009, RF-16, RF-20 to RF-24, RF-30; plan, «Las cargas del sostenimiento de cada
cuña»).

Where each bolt, layer and pressure is comes from ``core.support.layout``; how a bolt crosses a wedge, the force it
applies, the shotcrete and the pressure are OGR-CoreBlock's (spec 008: ``bolt_crossing``, ``bolt_forces``,
``shotcrete_force``, ``pressure_force``), with the design values of the standard (spec 009 of OGR-CoreBlock:
``design_bolts``, ``design_shotcrete``, ``design_load``). Here only the geometry is put together:

- the bolts of the side of each wedge (the perimeter support on the perimeter wedges, the end support on the wedge
  of its end: decision 21), with the rows of the patterns over the extent of the wedge along the axis, cut by the
  ground surface (and, at the roof of a shaft, by the ground plane); a «clip» face of a truncation surface or plane
  is a face a bolt can leave by, and then it does not use its shear capacity (decision 13);
- the part of each polygon of the exposed face that a layer or a pressure covers: the polygon (on the plane of its
  segment, in the coordinates arc length and z) clipped by the two planes through the ends of the stretch; its area
  and the length of its edges on joints (decision 14). At an end, the whole face.

The theory manual of the reference program (§2): the weight of the shotcrete and the active pressures are active
forces; the bolts, the shotcrete and the passive pressures, passive ones. The bolts depend on the direction the
wedge moves (their efficiency and their mode, Windsor 1996): :meth:`WedgeLoads.bolt_passive` gives their force for
a direction.

Forces in kN, lengths in m, pressures in kPa; vectors in the global axes x East, y North, z up.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
from ogr_coreblock.design import LoadAction, LoadEffect, design_bolts, design_load, design_shotcrete
from ogr_coreblock.geometry import BlockLayout, FaceKind, block
from ogr_coreblock.support import BoltFailure, bolt_crossing, bolt_forces, pressure_force, shotcrete_force
from ogr_coreblock.water import face_polygons

from ogr_infrablock.core.excavation.calculation import design_factors
from ogr_infrablock.core.support import layout
from ogr_infrablock.core.support.layout import Contour
from ogr_infrablock.core.support.model import Support
from ogr_infrablock.core.wedges.truncation import FAR_END_PLANE, GROUND_SURFACE, NEAR_END_PLANE, TRUNCATION_SURFACE

#: the origins of the cuts that bolts go through (the help: truncation surfaces and planes) and that end them
PASSABLE = (TRUNCATION_SURFACE, NEAR_END_PLANE, FAR_END_PLANE)
#: the failure modes by their key in the result (RF-25)
FAILURE_KEYS = {BoltFailure.NONE: "none", BoltFailure.PULLOUT: "pullout", BoltFailure.TENSILE: "tensile",
                BoltFailure.STRIPPING: "stripping", BoltFailure.SHEAR: "shear", BoltFailure.COMPRESSION: "compression",
                BoltFailure.USER_DEFINED: "user_defined", BoltFailure.SIMPLE_FORCE: "simple_force"}
#: a point within this fraction of the size of a face of a plane is on it
ON_PLANE = 1e-7


@dataclass(frozen=True)
class SupportContext:
    """The support of a project for one calculation: ``value``, the ``contour`` of its section, the local axes
    ``frame``, the partial ``factors`` of its standard, the ``ground`` surface that ends the perimeter bolts, the
    distance of the ``roof_plane`` that ends the bolts of the roof of a shaft, and the design bolt properties."""

    value: Support
    contour: Contour
    section: tuple
    frame: np.ndarray
    factors: np.ndarray
    ground: tuple | None
    roof_plane: float | None
    bolts: dict = field(default_factory=dict)


def support_context(project) -> SupportContext | None:
    """The support of ``project``, or None when nothing is installed or there is no section."""

    from ogr_infrablock.core.excavation.frame import axes
    from ogr_infrablock.core.excavation.model import axis_of
    from ogr_infrablock.core.wedges.truncation import active_cuts

    value = project.section("support")
    section = project.section("section")
    if section is None or not value.installed():
        return None
    frame = axes(*axis_of(project))
    factors = design_factors(project.section("analysis"))
    cuts, _ = active_cuts(project)
    ground = next((tuple(map(tuple, c[0])) for c in cuts if c[2] == GROUND_SURFACE), None)
    boundaries = project.section("boundaries")
    roof = None
    if project.section("analysis").shaft and boundaries.ground_plane.on:
        roof = float(boundaries.ground_plane.distance)
    rows = max([len(p.table) for p in value.bolt_properties] + [2])
    designed = {}
    for prop in value.bolt_properties:
        table = prop.table_array(rows)
        result = design_bolts(np.array([int(prop.kind)]), prop.values()[None], table[None], factors)
        designed[prop.key] = (int(prop.kind), np.asarray(result.params[0, 0]), np.asarray(result.table[0, 0]),
                              int(prop.efficiency_method), bool(prop.use_shear))
    vertices = tuple(tuple(map(float, v)) for v in section.vertices)
    return SupportContext(value, Contour(vertices), vertices, frame, factors, ground, roof, designed)


# ------------------------------------------------------------ the bolts of a wedge (RF-21 to RF-23)


@dataclass
class BoltSet:
    """The bolts that act on a wedge: per bolt (M), its design property (``kind``, ``params``, ``table``,
    ``method``, ``shear``), its length in the rock, Lw and La, its global direction and the outward normal of the
    face it leaves by, where it is (``heads`` and ``ends`` local) and where it comes from (``sources``: its kind,
    item, position and row; ``properties``: the key of its property); and the ``axis`` of the excavation (global,
    unit: the local Z, the axis of a tunnel, the vertical in a shaft), the ẑ of the «Linear» efficiency."""

    kind: np.ndarray
    params: np.ndarray
    table: np.ndarray
    method: np.ndarray
    shear: np.ndarray
    lengths: np.ndarray
    inside: np.ndarray
    anchored: np.ndarray
    directions: np.ndarray
    normals: np.ndarray
    heads: np.ndarray
    ends: np.ndarray
    sources: list
    properties: list
    axis: np.ndarray

    @property
    def count(self) -> int:
        return len(self.kind)

    def forces(self, movement: np.ndarray):
        """OGR-CoreBlock 008, ``bolt_forces``, for C directions of movement (C, 3) (NaN: it does not move).

        The «Linear» efficiency is f / (f + g) with f = −b̂ · ŝ and g = |(b̂ × ẑ) · ŝ|, ẑ the axis of the excavation:
        the help of the reference program writes ẑ = (0, 0, 1) in the axes of the excavation, whose z is the axis of
        the tunnel (spec 009, decision 32; OGR-CoreBlock 008, RF-12, ``axis``, v0.1.15). A bolt that gets shorter
        (−b̂ · ŝ < 0) whose efficiency is used gives nothing and fails by compression with the three methods; without
        the efficiency it gives its whole tension when it leaves by a joint that opens (modes A and C) and nothing,
        failing by compression, when it leaves by the joint the wedge slides on (mode F) (decision 33, changed on
        2026-12-21; OGR-CoreBlock 008, RF-11, RF-15 and RF-23, v0.1.24)."""

        movement = np.asarray(movement, dtype=float).reshape(-1, 3)
        return bolt_forces(self.kind, self.params, self.inside, self.anchored, self.lengths, self.directions,
                           self.normals, movement, self.table, efficiency=self.method, shear=self.shear,
                           axis=self.axis)


@dataclass
class WedgeLoads:
    """The support on a wedge: the extra ``active`` force (the weight of the shotcrete, the active pressures) and the
    fixed ``passive`` one (the shotcrete, the passive pressures), and its ``bolts`` (None if none acts)."""

    active: np.ndarray
    passive: np.ndarray
    bolts: BoltSet | None = None
    acts: bool = False

    def bolt_passive(self, movement: np.ndarray) -> np.ndarray:
        """The passive force (C, 3) of the bolts for C directions of movement; the support of a bolt is always
        passive (decision 17)."""

        movement = np.asarray(movement, dtype=float).reshape(-1, 3)
        if self.bolts is None:
            return np.zeros((len(movement), 3))
        return np.nan_to_num(np.asarray(self.bolts.forces(movement).passive, dtype=float))


def _bolt_rows(context: SupportContext, low: float, high: float):
    """The perimeter bolts whose rows reach the extent [low, high] (local z) of a wedge: (head, direction, length,
    property, source) local."""

    contour = context.contour
    value = context.value
    out = []
    for item, pattern in enumerate(value.patterns):
        positions = layout.pattern_positions(contour, pattern)
        reach = pattern.length
        for k in layout.rows(pattern.offset, pattern.out_of_plane_spacing, low - reach, high + reach):
            z = pattern.offset + k * pattern.out_of_plane_spacing
            for p in positions:
                out.append(((p.xy[0], p.xy[1], z), p.direction, pattern.length, pattern.property,
                            ("pattern", item, p.index, int(k))))
    for item, bolt in enumerate(value.spot_bolts):
        p = layout.spot_position(contour, bolt)
        out.append(((p.xy[0], p.xy[1], bolt.offset), p.direction, bolt.length, bolt.property, ("spot", item, 0, 0)))
    return out


def _end_bolts(context: SupportContext, end: str):
    """The bolts of ``end``: those of the end patterns that apply to it and its spot bolts (RF-13, RF-15)."""

    value = context.value
    out = []
    for item, pattern in enumerate(value.end_patterns):
        if end not in layout.pattern_ends(pattern):
            continue
        direction = layout.end_direction(pattern.orientation, end)
        for number, (i, j, xy) in enumerate(layout.end_grid(context.section, pattern)):
            out.append(((xy[0], xy[1], 0.0), direction, pattern.length, pattern.property,
                        ("end_pattern", item, number, 0)))
    for item, bolt in enumerate(value.end_spot_bolts):
        if bolt.end == end:
            out.append(((bolt.point[0], bolt.point[1], 0.0), layout.end_direction(bolt.orientation, end), bolt.length,
                        bolt.property, ("end_spot", item, 0, 0)))
    return out


def spot_rows(context: SupportContext, end: str | None = None):
    """Spec 005, decision 20 (R01-06, RF-3): the spot bolts of the perimeter (``end`` None) or of ``end``, as the rows of
    :func:`_bolt_rows` and :func:`_end_bolts` give them: (head, direction, length, property, source) local. Only those
    of a surface whose support is installed."""

    value = context.value
    if end is None:
        if not value.perimeter_installed():
            return []
        out = []
        for item, bolt in enumerate(value.spot_bolts):
            p = layout.spot_position(context.contour, bolt)
            out.append(((p.xy[0], p.xy[1], bolt.offset), p.direction, bolt.length, bolt.property, ("spot", item, 0, 0)))
        return out
    if not value.end_installed():
        return []
    return [row for row in _end_bolts(context, end) if row[4][0] == "end_spot"]


def _crossing_layout(solid) -> tuple[BlockLayout, np.ndarray, np.ndarray]:
    """The layout of ``solid`` for the bolts: a cut by a truncation surface or plane is a face a bolt leaves by
    (decision 13), as a joint; and which half-spaces are such cuts."""

    kinds = np.array(solid.layout.kinds)
    passable = np.array([source in PASSABLE for source in (solid.clips or (None,) * len(kinds))], dtype=bool)
    if len(passable) < len(kinds):
        passable = np.concatenate([passable, np.zeros(len(kinds) - len(passable), dtype=bool)])
    crossing = np.where(passable, int(FaceKind.JOINT), kinds)
    return BlockLayout(tuple(int(k) for k in crossing), solid.layout.sources, solid.layout.parts), crossing, passable


def _bolt_set(context: SupportContext, solid, frame, candidates, end: str | None) -> BoltSet | None:
    """The bolts of ``candidates`` that act on the wedge ``solid`` (RF-21 to RF-23)."""

    if not candidates:
        return None
    heads = np.array([c[0] for c in candidates], dtype=float)
    directions = np.array([c[1] for c in candidates], dtype=float)
    lengths = np.array([c[2] for c in candidates], dtype=float)
    if end is None and context.ground is not None:
        lengths = np.array([layout.ground_cut(h, d, L, context.ground) for h, d, L in zip(heads, directions, lengths)])
    if end == "near" and context.roof_plane is not None:
        into = directions[:, 2] * layout.END_SIGN[end]
        with np.errstate(divide="ignore"):
            reach = np.where(into > 1e-12, context.roof_plane / np.where(into > 1e-12, into, 1.0), np.inf)
        lengths = np.minimum(lengths, reach)
    usable = lengths > 1e-9
    frame = np.asarray(frame, dtype=float)
    world_heads = heads @ frame
    world_directions = directions @ frame
    crossing_layout, kinds, passable = _crossing_layout(solid)
    result = bolt_crossing(solid.normals, solid.ds, kinds, world_heads[usable], world_directions[usable],
                           lengths[usable], layout=crossing_layout)
    if not result.valid[0]:
        return None
    acts = np.asarray(result.anchored[0]) > 0.0
    if not acts.any():
        return None
    index = np.flatnonzero(usable)[acts]
    face = np.asarray(result.face[0])[acts]
    through_cut = passable[np.maximum(face, 0)] & (face >= 0)
    rows = [context.bolts[candidates[i][3]] for i in index]
    k = max(r[2].shape[0] for r in rows)
    table = np.full((len(rows), k, 2), np.nan)
    for r, row in enumerate(rows):
        table[r, :row[2].shape[0]] = row[2]
    return BoltSet(np.array([r[0] for r in rows]), np.array([r[1] for r in rows]), table,
                   np.array([r[3] for r in rows]), np.array([r[4] for r in rows]) & ~through_cut,
                   lengths[index], np.asarray(result.inside[0])[acts], np.asarray(result.anchored[0])[acts],
                   world_directions[index], np.asarray(result.normal[0])[acts], heads[index],
                   heads[index] + lengths[index, None] * directions[index],
                   [candidates[i][4] for i in index], [candidates[i][3] for i in index],
                   # spec 009, decision 32: the axis of the excavation, the same for the perimeter and the end wedges
                   frame[2] / np.linalg.norm(frame[2]))


# ------------------------------------------------------------ the covered part of a face (RF-20, RF-24)


def _clip(points: np.ndarray, joint: np.ndarray, low: float, high: float) -> tuple[np.ndarray, np.ndarray]:
    """A polygon (K, 2) in (u, z), with a flag per edge (edge k from point k to k + 1: on a joint), clipped to
    low ≤ u ≤ high (Sutherland and Hodgman 1974); the edges along the cuts are not on a joint."""

    for side, limit in ((1.0, low), (-1.0, high)):
        n = len(points)
        if n == 0:
            break
        out, ending = [], []  # each point given, and the flag of the edge that ends at it
        for k in range(n):
            a, b = points[k], points[(k + 1) % n]
            inside_a = side * (a[0] - limit) >= 0.0
            inside_b = side * (b[0] - limit) >= 0.0
            if inside_a and inside_b:
                out.append(b)
                ending.append(bool(joint[k]))
            elif inside_a:
                out.append(a + (limit - a[0]) / (b[0] - a[0]) * (b - a))
                ending.append(bool(joint[k]))
            elif inside_b:
                out.append(a + (limit - a[0]) / (b[0] - a[0]) * (b - a))
                ending.append(False)
                out.append(b)
                ending.append(bool(joint[k]))
        m = len(out)
        points = np.array(out, dtype=float).reshape(-1, 2)
        joint = np.array([ending[(i + 1) % m] for i in range(m)], dtype=bool)
    return points, joint


def _area(points: np.ndarray) -> float:
    if len(points) < 3:
        return 0.0
    x, y = points[:, 0], points[:, 1]
    return 0.5 * abs(float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))))


def _joint_length(points: np.ndarray, joint: np.ndarray) -> float:
    if len(points) < 2:
        return 0.0
    steps = np.roll(points, -1, axis=0) - points
    return float(np.linalg.norm(steps[joint], axis=1).sum())


@dataclass
class FreeFace:
    """A polygon of the exposed face of a wedge: its outward ``normal`` (global), its points in (u, z) with u the
    arc length unwrapped round its centre, and which of its edges are on a joint."""

    normal: np.ndarray
    points: np.ndarray
    joint: np.ndarray
    centre: float


def free_faces(context: SupportContext, solid, frame, result) -> list[FreeFace]:
    """The polygons of the faces of ``solid`` on the excavation, in arc length and z (decision 14)."""

    frame = np.asarray(frame, dtype=float)
    polygons = face_polygons(result.vertices, result.faces)
    kinds = np.array(solid.layout.kinds)
    size = float(np.nanmax(np.abs(result.vertices[0]))) if np.isfinite(result.vertices[0]).any() else 1.0
    tol = ON_PLANE * max(size, 1.0)
    contour = context.contour
    total = contour.total
    out = []
    for polygon, half in zip(polygons.polygons[0], polygons.half_space[0]):
        if kinds[half] != FaceKind.FREE:
            continue
        points = polygon[~np.isnan(polygon).any(axis=1)]
        if len(points) < 3:
            continue
        local = points @ frame.T
        on_joint = np.abs(points @ solid.normals[:3].T - solid.ds[:3]) <= tol  # (K, 3)
        joint = np.array([(on_joint[k] & on_joint[(k + 1) % len(points)]).any() for k in range(len(points))])
        arcs = np.array([contour.project(p[:2]) for p in local])
        centre = contour.project(local[:, :2].mean(axis=0))
        u = centre + (arcs - centre + total / 2.0) % total - total / 2.0
        normal = np.cross(points[1] - points[0], points[2] - points[0])
        k = 2
        while np.linalg.norm(normal) < 1e-12 and k + 1 < len(points):
            k += 1
            normal = np.cross(points[1] - points[0], points[k] - points[0])
        normal = normal / np.linalg.norm(normal)
        out.append(FreeFace(normal, np.column_stack([u, local[:, 2]]), joint, centre))
    return out


def covered(context: SupportContext, faces: list[FreeFace], stretch) -> tuple[np.ndarray, np.ndarray]:
    """The area and the length of joint edges of each face ``faces`` that the ``stretch`` (s₀, length) covers."""

    contour = context.contour
    total = contour.total
    areas = np.zeros(len(faces))
    lengths = np.zeros(len(faces))
    for i, face in enumerate(faces):
        for a, b in contour.intervals(*stretch):
            for shift in (-total, 0.0, total):
                lo, hi = a + shift, b + shift
                if hi < face.points[:, 0].min() or lo > face.points[:, 0].max():
                    continue
                points, joint = _clip(face.points, face.joint, lo, hi)
                areas[i] += _area(points)
                lengths[i] += _joint_length(points, joint)
    return areas, lengths


def _surface_loads(context: SupportContext, faces_normal, layers, pressures):
    """The shotcrete and pressures on faces: ``layers`` [(property, areas, lengths)], ``pressures`` [(pressure,
    areas)] over the faces of normals ``faces_normal`` (m, 3). (active, passive)."""

    active = np.zeros(3)
    passive = np.zeros(3)
    m = len(faces_normal)
    for prop, areas, lengths in layers:
        if not (areas > 0.0).any():
            continue
        normals = np.vstack([faces_normal, [[0.0, 0.0, 1.0]]])
        edges = np.zeros((m + 1, m + 1))
        edges[:m, m] = lengths
        face_kinds = [int(FaceKind.FREE)] * m + [int(FaceKind.JOINT)]
        strength = float(design_shotcrete(np.array([prop.strength]), context.factors).value[0, 0])
        mask = np.append(areas > 0.0, False)
        result = shotcrete_force(normals, np.append(areas, 0.0), edges, face_kinds, mask, thickness=prop.thickness,
                                 strength=strength, unit_weight=prop.unit_weight)
        passive += np.asarray(result.force[0])
        weight = design_load(np.asarray(result.weight), int(LoadAction.PERMANENT), int(LoadEffect.UNFAVOURABLE),
                             context.factors)
        active += np.asarray(weight.value[0])
    for pressure, areas in pressures:
        if not (areas > 0.0).any():
            continue
        result = pressure_force(faces_normal, areas, np.where(areas > 0.0, pressure.magnitude, 0.0),
                                active=pressure.active)
        active += np.asarray(result.active[0])
        passive += np.asarray(result.passive[0])
    return active, passive


def wedge_loads(context: SupportContext, shape, frame) -> WedgeLoads | None:
    """RF-16, RF-20 to RF-24: the support on the wedge ``shape`` (a ``compute._Shape`` with its ``solid``), None when
    none acts on it."""

    solid = shape.solid
    if solid is None:
        return None
    size = getattr(shape, "size", None)
    if size is not None and getattr(size, "core", None) is not None and size.solid is solid:
        result = size.core  # spec 012, decision 48 (R01-13): the block it was measured with, not computed again
    else:
        result = block(solid.normals[None], solid.ds[None], solid.layout, rel_tol=solid.tol)  # spec 005, decision 17
    if not result.valid[0]:
        return None
    frame = np.asarray(frame, dtype=float)
    value = context.value
    active = np.zeros(3)
    passive = np.zeros(3)
    if shape.kind == "perimeter":
        if not value.perimeter_installed():
            return None
        z = result.vertices[0][~np.isnan(result.vertices[0]).any(axis=-1)] @ frame[2]
        bolts = _bolt_set(context, solid, frame, _bolt_rows(context, float(z.min()), float(z.max())), None)
        faces = free_faces(context, solid, frame, result)
        if faces and (value.shotcrete_layers or value.pressures):
            normals = np.array([f.normal for f in faces])
            layers = []
            for layer in value.shotcrete_layers:
                areas, lengths = covered(context, faces, layout.stretch_of(context.contour, layer))
                layers.append((value.shotcrete(layer.property), areas, lengths))
            pressures = [(p, covered(context, faces, layout.stretch_of(context.contour, p))[0]) for p in value.pressures]
            active, passive = _surface_loads(context, normals, layers, pressures)
    else:
        if not value.end_installed():
            return None
        bolts = _bolt_set(context, solid, frame, _end_bolts(context, shape.end), shape.end)
        kinds = np.array(solid.layout.kinds)
        free = np.flatnonzero(kinds == FaceKind.FREE)
        normals = np.nan_to_num(result.face_normal[0][free])
        areas = np.nan_to_num(result.face_area[0][free])
        joints = kinds == FaceKind.JOINT
        lengths = np.nan_to_num(result.edge_length[0])[free][:, joints].sum(axis=1)
        layers = [(value.shotcrete(key), areas, lengths) for key in value.end_shotcrete]
        pressures = [(value.end_pressure, areas)] if value.end_pressure.applied else []
        active, passive = _surface_loads(context, normals, layers, pressures)
    acts = bolts is not None or bool(np.any(active != 0.0) or np.any(passive != 0.0))
    if not acts:
        return None
    return WedgeLoads(active, passive, bolts, True)


def bolt_data(number: int, bolts: BoltSet, movement) -> list[dict]:
    """RF-25: the data of each bolt that acts on wedge ``number``, with the direction it moves (NaN: it does not)."""

    forces = bolts.forces(np.asarray(movement, dtype=float).reshape(1, 3))
    out = []
    for m in range(bolts.count):
        source, item, position, row = bolts.sources[m]
        length = float(bolts.lengths[m])
        failure = BoltFailure(int(forces.failure[0, m]))
        efficiency = float(forces.efficiency[0, m])
        out.append({"wedge": number, "source": source, "item": int(item), "position": int(position), "row": int(row),
                    "property": bolts.properties[m], "head": [float(v) for v in bolts.heads[m]],
                    "end": [float(v) for v in bolts.ends[m]], "length": length, "inside": float(bolts.inside[m]),
                    "anchored": float(bolts.anchored[m]), "failure": FAILURE_KEYS[failure],
                    "efficiency": efficiency if math.isfinite(efficiency) else None,
                    "force": float(forces.magnitude[0, m])})
    return out
