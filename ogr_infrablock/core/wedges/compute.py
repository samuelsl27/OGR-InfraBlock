# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""From a project to its wedges (spec 005, RF-1 to RF-20, RF-23; plan, «Equilibrio en lote» and «Validez»).

For the three joints of the combination: the largest perimeter wedge of each code (``perimeter``) and, when
the end wedges are computed (spec 003, RF-14), the wedge of each face (``ends``), as blocks of OGR-CoreBlock
(``solid``); then the equilibrium of all of them in one call to ``mechanics.block_equilibrium`` of
OGR-CoreBlock 006, with the design strength of the joints (spec 004, ``design_wedge_joints``), the design
weight, the seismic force and the design factor of safety of the excavation (spec 003,
``equilibrium_arguments``) and, for the support pressure, Σ aₖ n̂ₖ of the exposed face (the theory manual of
the reference program, §2.2.1: a passive pressure normal to each polygon of the face).

The surfaces and planes of spec 006 cut the largest wedge before its equilibrium (its RF-23): a perimeter wedge
cut by the ground or the truncation surface (``truncation``), an end wedge by the truncation plane of its end or,
at the roof of a shaft, by the ground plane. The faces of a cut are no joints: the equilibrium takes only the
three joint faces (its RF-12). A cut wedge keeps its number and the name of the wedge before the cut.

Spec 007: the water of the joint property of each joint (``core.water.pressure``) acts on the joint faces of every
wedge (``core.wedges.water``); its sum enters the active forces of the equilibrium and the force on each joint is
a datum of the wedge (RF-6, RF-9). With water, the same wedges are computed dry in the same batch, and a wedge whose
factor of safety rises with the water says so (RF-18, B11). What the water cannot do is said in the notes (RF-7,
RF-13, RF-17).

Spec 008: with the field stress used, the perimeter wedges are computed again with the stresses on their joints
(``core.wedges.stress``); a wedge gives the larger factor of safety, with or without stresses (or the one with
them, if the user asks), with the data of the calculation that governs, and both are data of the wedge (RF-15,
RF-16, RF-18). The end wedges have no field stress (RF-17) and the required support pressure is that without it
(RF-23); both are said in the notes, with those of the field (RF-7, RF-22; decision 20).

Units: forces and weights in kN, pressures and stresses in kPa, lengths in m, areas in m², volumes in m³,
angles in degrees; directions in the global axes x East, y North, z up.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

import numpy as np
from ogr_coreblock.mechanics import FailureMode, block_equilibrium
from ogr_coreblock.orientation import Code

from ogr_infrablock.core.excavation.calculation import equilibrium_arguments, rock_weight, size_problem
from ogr_infrablock.core.excavation.frame import axes
from ogr_infrablock.core.excavation.model import axis_of
from ogr_infrablock.core.excavation.naming import end_name, perimeter_name
from ogr_infrablock.core.joints.calculation import design_wedge_joints, wedge_joints
from ogr_infrablock.core.joints.combinations import parallel_pairs
from ogr_infrablock.core.messages import Said, say
from ogr_infrablock.core.section import geometry
from ogr_infrablock.core.stress.field import StressContext, stress_context
from ogr_infrablock.core.stress.sampling import joint_samples
from ogr_infrablock.core.water.pressure import PressureField, water_context, water_notes
from ogr_infrablock.core.wedges import ends, perimeter, truncation
from ogr_infrablock.core.wedges.solid import cut_solid, measures, perimeter_solid
from ogr_infrablock.core.wedges.stress import stressed_equilibrium
from ogr_infrablock.core.wedges.water import DRY, wedge_water

#: RF-17: a wedge of less volume than this (m³) is too small to be a wedge
MIN_VOLUME = 1e-9
#: spec 006: a face of a cut with less area than this (m²) is no face: the cut does not touch the wedge
MIN_CUT_AREA = 1e-12
#: the keys of the failure modes in the data of a wedge (RF-15)
MODE_KEYS = {FailureMode.STABLE: "stable", FailureMode.FALLS: "falling", FailureMode.LIFTS: "lifting",
             FailureMode.SLIDING_ONE: "sliding_one", FailureMode.SLIDING_TWO: "sliding_two"}
SLIDING = (FailureMode.SLIDING_ONE, FailureMode.SLIDING_TWO)


@dataclass(frozen=True)
class JointFace:
    """A joint of a wedge (RF-11): its number and orientation; the ``area`` (m²), ``persistence`` and
    ``trace`` (m) of its face; the ``normal_force``, ``water_force`` (0 until spec 007) and
    ``shear_strength`` (the resisting force of its shear strength, J = S·A·cos θ) in kN."""

    number: int
    dip: float
    dip_direction: float
    area: float
    persistence: float
    trace: float
    normal_force: float
    water_force: float
    shear_strength: float


@dataclass(frozen=True)
class Wedge:
    """A wedge and its data (RF-10 to RF-17). ``kind`` is ``"perimeter"`` or ``"end"`` (with ``end``
    ``"near"`` or ``"far"``); ``fs`` is ``math.inf`` when it is stable without conditions (RF-16);
    ``required_pressure`` is NaN when no pressure brings it to the design factor of safety (RF-14);
    ``sliding_joints`` are the numbers of the joints it slides on; ``direction`` (E, N, Up) and ``trend``,
    ``plunge`` are None when it does not move. ``apex`` (local x, y, z) and ``outline`` (local x, y: its
    region in the section, or its face) are enough to build it again (plan, «Modelo de datos»).

    Spec 006: ``truncated_by``, the origins of the cuts that bound it (``truncation.SOURCES``); ``pieces``, its
    region once cut (``truncation.Piece``, each side with its kind), empty when no surface cuts it; and
    ``cut_distance``, the distance from the face of the plane that cuts an end wedge.

    Spec 007, RF-18: ``water_raises_fs``, its factor of safety is higher with the water than dry.

    Spec 008, RF-15, RF-18: ``fs_without_stress`` and ``fs_with_stress``, its factors of safety without and with the
    field stress (None when the stresses are not used, and the one with them for an end wedge); ``stress_governs``,
    the one with stresses is the one given (and its data those of the wedge)."""

    number: int
    kind: str
    name: str
    code: int
    valid: bool
    reason: Said | None
    fs: float
    mode: int
    sliding_joints: tuple[int, ...]
    volume: float
    weight: float
    z_length: float
    exposed_area: float
    required_pressure: float
    resisting_force: float
    driving_force: float
    shear_force: float
    apex_height: float
    apex_angle: float
    direction: tuple[float, float, float] | None
    trend: float | None
    plunge: float | None
    joints: tuple[JointFace, ...]
    segments: tuple[int, ...]
    apex: tuple[float, float, float]
    outline: tuple[tuple[float, float], ...]
    end: str | None = None
    truncated_by: tuple[str, ...] = ()
    pieces: tuple = ()
    cut_distance: float | None = None
    water_raises_fs: bool = False
    fs_without_stress: float | None = None
    fs_with_stress: float | None = None
    stress_governs: bool = False

    @property
    def code_text(self) -> str:
        return perimeter.code_text(self.code)

    def data(self) -> dict[str, Any]:
        """The wedge as the result of the analysis keeps it (JSON, internal units)."""

        return {"number": self.number, "kind": self.kind, "end": self.end, "name": self.name,
                "code": self.code_text, "valid": self.valid,
                "reason": None if self.reason is None else self.reason.as_dict(),
                "fs": self.fs, "mode": MODE_KEYS.get(FailureMode(self.mode), "none"),
                "sliding_joints": list(self.sliding_joints), "volume": self.volume, "weight": self.weight,
                "z_length": self.z_length, "exposed_area": self.exposed_area,
                "required_pressure": self.required_pressure, "resisting_force": self.resisting_force,
                "driving_force": self.driving_force, "shear_force": self.shear_force,
                "apex_height": self.apex_height, "apex_angle": self.apex_angle,
                "direction": None if self.direction is None else list(self.direction),
                "trend": self.trend, "plunge": self.plunge,
                "joints": [{"number": j.number, "dip": j.dip, "dip_direction": j.dip_direction, "area": j.area,
                            "persistence": j.persistence, "trace": j.trace, "normal_force": j.normal_force,
                            "water_force": j.water_force, "shear_strength": j.shear_strength} for j in self.joints],
                "segments": list(self.segments), "apex": list(self.apex),
                "outline": [list(point) for point in self.outline],
                "truncated_by": list(self.truncated_by), "pieces": [piece.data() for piece in self.pieces],
                "cut_distance": self.cut_distance, "water_raises_fs": self.water_raises_fs,
                "fs_without_stress": self.fs_without_stress, "fs_with_stress": self.fs_with_stress,
                "stress_governs": self.stress_governs}


@dataclass(frozen=True)
class WedgeSet:
    """Every wedge of a combination (RF-1 to RF-20): the formed ``wedges`` (perimeter by number, then the
    ends), the codes that form none with their reason (``not_formed``), a ``note`` when none can be formed
    (no section, parallel joints), the ``seismic`` force applied (RF-19: its design coefficient and its
    direction, None for the direction of sliding), the support of each segment (RF-20) and the critical
    wedges (RF-23). Spec 008: ``stress``, None without field stress, or whether it acts and with how many boundary
    elements (RF-18)."""

    combination: tuple[int, int, int]
    wedges: tuple[Wedge, ...] = ()
    not_formed: tuple[tuple[str, Said], ...] = ()
    notes: tuple[Said, ...] = ()
    seismic: tuple[float, tuple[float, float, float] | None] | None = None
    segments: tuple[dict, ...] = ()
    critical: dict = field(default_factory=lambda: {"min_fs": None, "max_pressure": None})
    stress: dict | None = None

    def wedge(self, number: int) -> Wedge | None:
        return next((w for w in self.wedges if w.number == number), None)

    def data(self) -> dict[str, Any]:
        seismic = None
        if self.seismic is not None:
            coefficient, direction = self.seismic
            seismic = {"coefficient": coefficient, "direction": "sliding" if direction is None else list(direction)}
        return {"combination": list(self.combination), "notes": [n.as_dict() for n in self.notes],
                "seismic": seismic, "wedges": [w.data() for w in self.wedges],
                "not_formed": [{"code": code, "reason": reason.as_dict()} for code, reason in self.not_formed],
                "segments": [dict(s) for s in self.segments], "critical": dict(self.critical),
                "stress": None if self.stress is None else dict(self.stress)}


# ------------------------------------------------------------ the shapes


@dataclass(frozen=True)
class _Shape:
    """A wedge before its equilibrium."""

    number: int
    kind: str
    end: str | None
    pyramid: perimeter.Pyramid
    size: Any  # solid.Measures
    apex_height: float
    apex: tuple[float, float, float]
    outline: tuple[tuple[float, float], ...]
    segments: tuple[int, ...]
    centre: tuple[float, float]  # the local x, y of its centroid
    truncated_by: tuple[str, ...] = ()
    pieces: tuple = ()
    cut_distance: float | None = None
    reason: Said | None = None  # why it is not valid, known before its equilibrium


def _cut_by(size) -> tuple[str, ...]:
    """The origins of the cuts with a face on the wedge, in the order of ``truncation.SOURCES``."""

    area = size.clip_area or {}
    return tuple(source for source in truncation.SOURCES if area.get(source, 0.0) > MIN_CUT_AREA)


def _perimeter_cut(section, frame, numbers, code, shape, where, cuts):
    """Spec 006, RF-3, RF-10, RF-20: the measures, apex height, segments, pieces and origins of the perimeter
    wedge of ``where`` cut by the polylines ``cuts``, None when they do not cut it, or what to say when the
    cut cannot be computed."""

    if not cuts:
        return None
    pieces = truncation.cut_region(where.outline, truncation.region_sides(where.edge_segments), cuts)
    if not pieces:
        return None
    try:
        size = measures(cut_solid(pieces, shape, where.apex, frame, numbers), frame)
    except ValueError:  # a piece the triangulation cannot cut into triangles (plan, «Riesgos»)
        return say("wedge.cut_failed", number=code + 1)
    by = _cut_by(size)
    if not by:
        return None
    height = max(perimeter.apex_height(section, point) for piece in pieces for point in piece.points)
    segments = tuple(sorted({s for piece in pieces for side in piece.sides if side.kind == truncation.EXCAVATION
                             for s in side.segments}))
    return size, height, segments, tuple(pieces), by


def _perimeter_shapes(section, frame, normals, numbers, cuts=()) -> tuple[list[_Shape], list[tuple[str, Said]],
                                                                          list[Said]]:
    shapes, not_formed, notes = [], [], []
    for code in range(8):
        shape = perimeter.pyramid(normals, code)
        cone = perimeter.plane_cone(shape, frame)
        if cone is None:
            not_formed.append((perimeter.code_text(code), say("wedge.prismatic")))
            continue
        where = perimeter.region(section, cone)
        if where is None:
            not_formed.append((perimeter.code_text(code), say("wedge.no_room")))
            continue
        size = measures(perimeter_solid(where, shape, frame, numbers), frame)
        if size.code != int(Code.OK) and size.code not in (int(Code.FLAT_BLOCK), int(Code.EMPTY_BLOCK)):
            not_formed.append((perimeter.code_text(code), say("wedge.no_room")))
            continue
        centre = (float(size.centroid @ frame[0]), float(size.centroid @ frame[1])) if size.code == 0 else where.apex
        height, segments, pieces, by = perimeter.apex_height(section, where.apex), where.segments, (), ()
        cut = _perimeter_cut(section, frame, numbers, code, shape, where, cuts)
        if isinstance(cut, Said):
            notes.append(cut)
        elif cut is not None:
            size, height, segments, pieces, by = cut
        shapes.append(_Shape(code + 1, "perimeter", None, shape, size, height, (where.apex[0], where.apex[1], 0.0),
                             where.outline, segments, centre, by, pieces))
    return shapes, not_formed, notes


def _end_shapes(section, frame, normals, numbers, planes=None) -> tuple[list[_Shape], list[Said]]:
    """The end wedges; ``planes[end]``, the plane that cuts it (distance, origin), or None (spec 006, RF-15,
    RF-18)."""

    planes = planes or {}
    shapes, notes = [], []
    for end in ("near", "far"):
        shape = ends.end_pyramid(normals, frame, end)
        face = None if shape is None else ends.largest_triangle(section, ends.unit_triangle(shape, frame, end))
        if face is None:
            notes.append(say("wedge.no_end", number=9 if end == "near" else 10))
            continue
        number = 9 if end == "near" else 10
        plane = planes.get(end)
        cut = plane if plane is not None and plane[0] < face.h else None  # beyond the apex it cuts nothing
        size = measures(ends.end_solid(shape, frame, end, face, numbers, cut=cut), frame)
        height, by, reason = face.h, (), None
        if cut is not None:
            height, by = cut[0], (cut[1],)
            if size.volume < MIN_VOLUME:
                reason = say("wedge.truncated_away")
        shapes.append(_Shape(number, "end", end, shape, size, height,
                             (face.apex[0], face.apex[1], ends.ENDS[end] * face.h), face.vertices, (), face.apex,
                             by, (), None if cut is None else float(cut[0]), reason))
    return shapes, notes


# ------------------------------------------------------------ the wedges of a project


def compute_wedges(project) -> WedgeSet:
    """RF-1 to RF-20, RF-23: the wedges of the combination of ``project``."""

    joints_part = project.section("joints")
    combination = tuple(joints_part.combination)
    section_value = project.section("section")
    if section_value is None:
        return WedgeSet(combination, notes=(say("section.none"),))
    parallel = parallel_pairs(joints_part)
    if parallel:
        return WedgeSet(combination, notes=tuple(parallel))
    options = project.section("analysis")
    excavation = project.section("excavation")
    trend, plunge = axis_of(project)
    frame = axes(trend, plunge)
    joints = wedge_joints(project)
    section = np.asarray(section_value.vertices, dtype=float)
    cuts, notes = truncation.active_cuts(project)
    shapes, not_formed, cut_notes = _perimeter_shapes(section, frame, joints.normals, joints.numbers, cuts)
    notes += cut_notes
    if options.end_wedges:
        end_shapes, end_notes = _end_shapes(section, frame, joints.normals, joints.numbers,
                                            truncation.end_cuts(project))
        shapes += end_shapes
        notes += end_notes
    centre = geometry.centroid(section_value.vertices)
    load = equilibrium_arguments(options, excavation, frame, 1.0)
    seismic = None
    if load["seismic"] > 0.0:
        direction = load["seismic_direction"]
        seismic = (float(load["seismic"]), None if direction is None else tuple(float(v) for v in direction))
    stress = stress_context(project)
    wedges, said = _equilibrium(project, shapes, joints, frame, trend, plunge, centre, stress)
    notes += said
    notes += _stress_notes(stress, wedges)
    used = None if not stress.value.use else {"acts": stress.acts, "elements": stress.elements}
    return WedgeSet(combination, tuple(wedges), tuple(not_formed), tuple(notes), seismic,
                    _segments(wedges, len(section_value.vertices)), _critical(wedges), used)


def perimeter_shapes(project) -> list[_Shape]:
    """The perimeter wedges of the combination of ``project`` before their equilibrium, cut by its surfaces as
    :func:`compute_wedges` cuts them: what spec 008 samples the field stress on (``wedge_face_stresses``)."""

    section_value = project.section("section")
    if section_value is None or parallel_pairs(project.section("joints")):
        return []
    frame = axes(*axis_of(project))
    joints = wedge_joints(project)
    cuts, _ = truncation.active_cuts(project)
    shapes, _, _ = _perimeter_shapes(np.asarray(section_value.vertices, dtype=float), frame, joints.normals,
                                     joints.numbers, cuts)
    return shapes


def _stress_notes(stress: StressContext, wedges: list[Wedge]) -> list[Said]:
    """Spec 008, decision 20: what the field says (RF-7, RF-22, the cover, a short excavation, the elements) and,
    when it acts, that the end wedges have none (RF-17) and that the required pressure is without it (RF-23)."""

    notes = list(stress.notes)
    if stress.acts:
        if any(w.kind == "end" for w in wedges):
            notes.append(say("stress.ends"))
        notes.append(say("stress.pressure"))
    return notes


def _water_fields(project) -> tuple[list, list[Said], object]:
    """Spec 007: the pressure field of the property of each of the three joints of the combination (None: no
    water), one per property, and what is said of those that cannot be applied (RF-17) and of the plunge
    (RF-7)."""

    context = water_context(project)
    joints_part = project.section("joints")
    properties = [joints_part.property_of(joint) for joint in joints_part.chosen()]
    by_key: dict[str, object] = {}
    notes: list[Said] = []
    for prop in properties:
        if prop.key not in by_key:
            field = context.field(prop)
            if isinstance(field, Said):
                notes.append(field)
                field = None
            by_key[prop.key] = field
    notes += water_notes(project, context, properties)
    return [by_key[prop.key] for prop in properties], notes, context


def _waters(project, shapes: list[_Shape], frame, measurable) -> tuple[list, list[Said]]:
    """RF-6: the water of each wedge, and the notes of the water (RF-7, RF-13, RF-17)."""

    fields, notes, context = _water_fields(project)
    if not any(f is not None for f in fields):
        return [DRY] * len(shapes), notes
    section = project.section("section").vertices
    waters = []
    for i, shape in enumerate(shapes):
        if not measurable[i] or shape.size.joint_polygons is None:
            waters.append(DRY)
            continue
        waters.append(wedge_water(shape.size.joint_polygons, shape.size.polygon_joint, fields, frame,
                                  context.depth_of_section(shape.kind, shape.end), shape.kind, section))
    grids = {id(f): f for f in fields if isinstance(f, PressureField) and f.evaluated}
    secondary = sum(f.secondary for f in grids.values())
    if secondary:
        notes.append(say("water.secondary", count=secondary, total=sum(f.evaluated for f in grids.values())))
    return waters, notes


def _rows(result, rows: slice):
    """The cases ``rows`` of a result of OGR-CoreBlock (a named tuple of arrays, the case first)."""

    return type(result)(*(np.asarray(value)[rows] for value in result))


def _equilibrium(project, shapes: list[_Shape], joints, frame, trend, plunge, centre,
                 stress: StressContext | None = None) -> tuple[list[Wedge], list[Said]]:
    """RF-13 to RF-17: the equilibrium of every wedge in one batch, and its data; spec 007: with the water of its
    joints, and dry in the same batch when there is water (RF-18); spec 008: the perimeter wedges again with the
    field stress when it acts (RF-13 to RF-16)."""

    if not shapes:
        return [], []
    options = project.section("analysis")
    excavation = project.section("excavation")
    design = design_wedge_joints(project)
    n = len(shapes)
    volume = np.array([s.size.volume for s in shapes])
    areas = np.array([np.nan_to_num(s.size.joint_area) for s in shapes])
    measurable = (volume >= MIN_VOLUME) & (areas > 0.0).all(axis=1)
    weights = np.array([equilibrium_arguments(options, excavation, frame, v)["weight"] for v in volume])
    load = equilibrium_arguments(options, excavation, frame, 1.0)
    waters, said = _waters(project, shapes, frame, measurable)
    water = np.array([w.total for w in waters])
    wet = bool(np.any(water != 0.0))
    copies = 2 if wet else 1  # spec 007, RF-18: the same wedges dry, after them
    normals = np.array([s.pyramid.normals for s in shapes])
    exposed = np.array([s.size.exposed for s in shapes])
    both = block_equilibrium(
        np.tile(normals, (copies, 1, 1)), np.tile(np.where(measurable[:, None], areas, 1.0), (copies, 1)),
        joints.model, design.params, design.waviness, np.tile(np.where(measurable, weights, 1.0), copies),
        np.vstack([water, np.zeros_like(water)])[:copies * n], seismic=load["seismic"],
        seismic_direction=load["seismic_direction"], exposed=np.tile(exposed, (copies, 1)),
        design_fs=load["design_fs"], strength_factor=design.strength_factor)
    result = _rows(both, slice(0, n)) if wet else both
    dry = _rows(both, slice(n, 2 * n)) if wet else None
    reasons = []
    for i, shape in enumerate(shapes):
        if shape.reason is not None:
            reasons.append(shape.reason)
        elif not measurable[i] or not bool(result.valid[i]):
            reasons.append(say("wedge.too_small"))
        else:
            reasons.append(size_problem(excavation, rock_weight(excavation, shape.size.volume),
                                        perimeter.apex_angle(shape.pyramid)))
    eq = _Governing(result, dry)
    if stress is not None and stress.acts:
        eq.add_stress(stress, shapes, reasons, normals, areas, joints, design, weights, water, wet, load)
    wedges = []
    for i, shape in enumerate(shapes):
        weight = rock_weight(excavation, shape.size.volume)
        angle = perimeter.apex_angle(shape.pyramid)
        reason = reasons[i]
        mode = FailureMode(int(eq.mode[i])) if reason is None else FailureMode.NONE
        sliding = tuple(joints.numbers[int(f)] for f in eq.faces[i] if f >= 0) if mode in SLIDING else ()
        moves = mode in (FailureMode.FALLS, FailureMode.LIFTS) + SLIDING
        driving = float(eq.driving_force[i]) if reason is None else math.nan
        if shape.kind == "perimeter":
            dx, dy = shape.centre[0] - centre[0], shape.centre[1] - centre[1]
            name = perimeter_name((dx, dy), trend, plunge)
        else:
            name = end_name(shape.end, plunge)[0]
        faces = tuple(JointFace(joints.numbers[k], float(joints.dip[k]), float(joints.dip_direction[k]),
                                float(areas[i, k]), float(shape.size.persistence[k]), float(shape.size.trace[k]),
                                _value(eq.normal_force[i, k], reason), _value(waters[i].per_joint[k], reason),
                                _value(eq.shear_resistance[i, k], reason)) for k in range(3))
        raises = (reason is None and dry is not None and bool(dry.valid[i])
                  and _higher(eq.fs[i], eq.dry_fs[i]))
        with_stress, without_stress = eq.stress_values(i, reason, stress)
        wedges.append(Wedge(
            number=shape.number, kind=shape.kind, end=shape.end, name=name, code=shape.pyramid.code,
            valid=reason is None, reason=reason,
            fs=float(eq.fs[i]) if reason is None else math.nan, mode=int(mode), sliding_joints=sliding,
            volume=shape.size.volume, weight=weight, z_length=0.0 if shape.kind == "end" else shape.size.z_length,
            exposed_area=shape.size.exposed_area,
            required_pressure=float(result.required_pressure[i]) if reason is None else math.nan,
            resisting_force=_value(eq.resisting_force[i], reason), driving_force=driving,
            shear_force=driving if mode in SLIDING else (0.0 if reason is None else math.nan),
            apex_height=shape.apex_height, apex_angle=angle,
            direction=tuple(float(v) for v in eq.direction[i]) if moves else None,
            trend=float(eq.trend[i]) if moves else None, plunge=float(eq.plunge[i]) if moves else None,
            joints=faces, segments=shape.segments, apex=shape.apex, outline=shape.outline,
            truncated_by=shape.truncated_by, pieces=shape.pieces, cut_distance=shape.cut_distance,
            water_raises_fs=raises, fs_without_stress=without_stress, fs_with_stress=with_stress,
            stress_governs=bool(eq.governs[i])))
    return wedges, said


class _Governing:
    """The data of each wedge from the calculation that governs (spec 008, RF-15, RF-16; decision 8 of the spec):
    those of the equilibrium of OGR-CoreBlock, replaced by those with the field stress where these govern."""

    FIELDS = ("mode", "faces", "direction", "trend", "plunge", "normal_force", "shear_resistance", "resisting_force",
              "driving_force", "fs")

    def __init__(self, result, dry) -> None:
        for name in self.FIELDS:
            setattr(self, name, np.array(getattr(result, name), dtype=float if name != "faces" else int))
        n = len(self.fs)
        self.unstressed = self.fs.copy()
        self.stressed = np.full(n, np.nan)
        self.governs = np.zeros(n, dtype=bool)
        self.dry_fs = np.array(dry.fs, dtype=float) if dry is not None else self.fs.copy()

    def add_stress(self, stress: StressContext, shapes, reasons, normals, areas, joints, design, weights, water,
                   wet: bool, load) -> None:
        """RF-12 to RF-16: the valid perimeter wedges with the field stress on their joints (and dry, with water)."""

        rows = [i for i, s in enumerate(shapes) if s.kind == "perimeter" and reasons[i] is None
                and s.size.joint_polygons is not None]
        if not rows:
            return
        count = stress.value.sample_points
        samples = [joint_samples(shapes[i].size.joint_polygons, shapes[i].size.polygon_joint, count) for i in rows]
        tensors = [stress.at_global_points(s.centroids) for s in samples]
        cases = [water[rows]] + ([np.zeros_like(water[rows])] if wet else [])
        runs = [stressed_equilibrium(normals[rows], areas[rows], samples, tensors, joints.model, design.params,
                                     design.waviness, design.strength_factor, weights[rows], active,
                                     seismic=load["seismic"], seismic_direction=load["seismic_direction"])
                for active in cases]
        only = stress.value.stressed_only
        for k, i in enumerate(rows):
            stressed = float(runs[0].fs[k])
            self.stressed[i] = stressed
            if only or _higher(stressed, self.unstressed[i]):
                self.governs[i] = True
                for name in self.FIELDS:
                    getattr(self, name)[i] = getattr(runs[0], name)[k]
            if wet:  # spec 007, RF-18 with the field stress: the factors of safety given, wet and dry (decision 25)
                dry_stressed = float(runs[1].fs[k])
                if only or _higher(dry_stressed, self.dry_fs[i]):
                    self.dry_fs[i] = dry_stressed
            elif self.governs[i]:
                self.dry_fs[i] = self.fs[i]

    def stress_values(self, i: int, reason, stress: StressContext | None) -> tuple[float | None, float | None]:
        """RF-15, RF-18: the factors of safety with and without the field stress of wedge ``i`` (None without it;
        the one with it None for a wedge it does not act on)."""

        if stress is None or not stress.acts:
            return None, None
        without = float(self.unstressed[i]) if reason is None else math.nan
        if math.isnan(self.stressed[i]) and reason is None:
            return None, without
        return (float(self.stressed[i]) if reason is None else math.nan), without


def _higher(wet: float, dry: float) -> bool:
    """RF-18: the factor of safety with water is higher than dry (beyond the last figures of the arithmetic)."""

    wet, dry = float(wet), float(dry)
    if math.isinf(wet) or math.isinf(dry):
        return math.isinf(wet) and not math.isinf(dry)
    return wet > dry + 1e-9 * max(1.0, abs(dry))


def _value(value, reason) -> float:
    return float(value) if reason is None else math.nan


def _segments(wedges: list[Wedge], count: int) -> tuple[dict, ...]:
    """RF-20: for each segment of the section, the valid perimeter wedges that rest on it and the largest
    apex height, weight and required pressure among them."""

    rows = []
    for segment in range(1, count + 1):
        on = [w for w in wedges if w.kind == "perimeter" and w.valid and segment in w.segments]
        pressures = [w.required_pressure for w in on if math.isfinite(w.required_pressure)]
        rows.append({"segment": segment, "wedges": [w.number for w in on],
                     "apex_height": max((w.apex_height for w in on), default=None),
                     "weight": max((w.weight for w in on), default=None),
                     "required_pressure": max(pressures, default=None)})
    return tuple(rows)


def _critical(wedges: list[Wedge]) -> dict:
    """RF-23: the valid wedge of least factor of safety (an infinitely stable one never: RF-16) and that of
    the largest required pressure (none when every one needs none)."""

    valid = [w for w in wedges if w.valid]
    finite = [w for w in valid if math.isfinite(w.fs)]
    pressing = [w for w in valid if math.isfinite(w.required_pressure) and w.required_pressure > 0.0]
    return {"min_fs": min(finite, key=lambda w: (w.fs, w.number)).number if finite else None,
            "max_pressure": max(pressing, key=lambda w: (w.required_pressure, -w.number)).number if pressing else None}
