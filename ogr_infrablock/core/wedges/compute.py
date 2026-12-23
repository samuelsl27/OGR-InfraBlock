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
(RF-23); both are said in the notes, with those of the field (RF-7, RF-22; decision 20). Change of 2026-12-21
(decision 28; R01-22 of the Revision 01): when the user asks for the factor of safety with the stresses only, the
required pressure is the larger of that without them and that which brings the stressed factor of safety to the design
one, and the notes say which wedges take the second.

Spec 009: with support installed, the wedges are computed first without it (their factor of safety without support,
RF-26) and then with it (``core.wedges.support``): the weight of the shotcrete and the active pressures in the active
forces, the bolts, the shotcrete and the passive pressures in the passive ones; the bolts for the direction each wedge
moves with the active forces (``sliding_direction``), in every case of the batch (with water, dry too) and with the
field stress (RF-30). The data of a wedge are those with support, and the bolts that act are a datum of the result
(RF-25).

Spec 005, decision 17 (R01-03 of the review): a wedge is measured as ``solid.measures`` settles it (its thin parts with a
finer tolerance, or left out and said: ``wedge.thin_part``), and every later step takes the wedge as it was measured
(``size.solid``); a wedge that cannot be measured is not formed with its true reason (``wedge.unmeasurable``).

Spec 010: the largest wedge is scaled to the limits of the project (``core.wedges.scaling``: the limits of «Scale
Wedges», the continuity of the joints and the length of the tunnel) before it is cut (decision 26 of the spec); its
factor and what governs it are data of the wedge (RF-8). After the equilibrium, the filters of modes and codes mark
the wedges they exclude as not valid, with their data (``core.wedges.filters``; RF-14, decision 19).

Spec 005, decision 20, and spec 010, decision 32 (R01-06 of the review): a wedge that fits as large in several places is
given in the middle of them (an end face that slides between two walls, a scaled wedge on a straight stretch of its
face: ``core.wedges.position``), and says where else it may be (``Wedge.position_range``) and whether a spot bolt reaches
it somewhere there, its factor of safety depending on where it is (``Wedge.position_bolts``).

Spec 005, decision 26 (R01-15): a joint that a passive support parts from the wedge has no normal force (0, never
negative), and a wedge whose factor of safety is the falling one falls (or lifts), with the direction of its active
force and no sliding joint (``_failure_of``): its data were already those of that factor of safety.

Spec 005, decision 27 (R01-24): with a design standard the weight of a wedge and the water force on its joints are given
as characteristic values, and the forces of its equilibrium come from the design ones; the notes say so
(``_design_notes``).

Units: forces and weights in kN, pressures and stresses in kPa, lengths in m, areas in m², volumes in m³,
angles in degrees; directions in the global axes x East, y North, z up.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field, replace
from typing import Any

import numpy as np
from ogr_coreblock.mechanics import FailureMode, FsDefinition, block_equilibrium, sliding_direction
from ogr_coreblock.orientation import Code, line_from_vector
from ogr_coreblock.strength import StrengthModel, shear_strength

from ogr_infrablock.core.excavation.calculation import (design_water_force, equilibrium_arguments, rock_weight,
                                                       shown_factors, size_problem)
from ogr_infrablock.core.excavation.frame import axes
from ogr_infrablock.core.excavation.model import axis_of
from ogr_infrablock.core.excavation.naming import end_name, perimeter_name
from ogr_infrablock.core.joints.calculation import BARTON_BANDIS_MAX_ANGLE, design_wedge_joints, wedge_joints
from ogr_infrablock.core.joints.combinations import parallel_pairs
from ogr_infrablock.core.messages import Said, say
from ogr_infrablock.core.section import geometry
from ogr_infrablock.core.stress.field import StressContext, stress_context
from ogr_infrablock.core.stress.sampling import joint_samples
from ogr_infrablock.core.water.pressure import PressureField, water_context, water_notes
from ogr_infrablock.core.wedges import ends, perimeter, scaling, truncation
from ogr_infrablock.core.wedges import position as ranges
from ogr_infrablock.core.wedges.filters import apply_filters
from ogr_infrablock.core.wedges.solid import cut_solid, face_data, measures, perimeter_solid
from ogr_infrablock.core.wedges.stress import stressed_equilibrium
from ogr_infrablock.core.wedges.support import bolt_data, spot_rows, support_context, wedge_loads
from ogr_infrablock.core.wedges.water import DRY, wedge_water

#: RF-17: a wedge of less volume than this (m³) is too small to be measured; above it, one of less volume than the
#: negligible one of the model (1e-4 m³ by default: decision 19, R01-04) is not valid either
MIN_VOLUME = 1e-9
#: spec 006: a face of a cut with less area than this (m²) is no face: the cut does not touch the wedge
MIN_CUT_AREA = 1e-12
#: spec 008, RF-26 (decision 31): the % of the joints that opens, as written, above which a wedge warns: up to it, passing
#: on the tension released lowers the factor of safety by 7 % at most (a plane contact model)
OPEN_JOINT_WARNING = 25
#: the keys of the failure modes in the data of a wedge (RF-15)
MODE_KEYS = {FailureMode.STABLE: "stable", FailureMode.FALLS: "falling", FailureMode.LIFTS: "lifting",
             FailureMode.SLIDING_ONE: "sliding_one", FailureMode.SLIDING_TWO: "sliding_two"}
SLIDING = (FailureMode.SLIDING_ONE, FailureMode.SLIDING_TWO)
#: decision 26: two factors of safety closer than this (relative) are the same one: a tie the rounding would break
TIE_TOL = 1e-9


@dataclass(frozen=True)
class JointFace:
    """A joint of a wedge (RF-11): its number and orientation; the ``area`` (m²), ``persistence`` and
    ``trace`` (m) of its face; the ``normal_force``, ``water_force`` (0 until spec 007) and
    ``shear_strength`` (the resisting force of its shear strength, J = S·A·cos θ) in kN. The
    normal force is 0 on a joint that is not in contact, never negative (decision 26); with the field stress it is that
    of the stresses, tension too if the joint resists it (spec 008, RF-13)."""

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
    the one with stresses is the one given (and its data those of the wedge).

    Spec 009, RF-26: ``fs_unsupported``, its factor of safety without support (None when no support acts on it), and
    ``supported``, some support acts on it.

    Spec 010, RF-8: ``scale_factor``, the linear ratio of its size to that of the largest wedge (1 unscaled), and
    ``scaled_by``, what governs it (``{"parameter", "joint"}``, None unscaled).

    Spec 011, RF-24: ``faces``, its faces as the views draw them (``solid.face_data``).

    Spec 012, RF-12 (decision 20): ``extent_segments``, the segments of the wedge before it was scaled (those of a wedge
    that is not scaled are its ``segments``).

    Spec 005, change of 2026-12-17 (decision 12): ``angle_limited``, the numbers of its joints of Barton-Bandis whose
    angle the limit of :data:`BARTON_BANDIS_MAX_ANGLE` cut in the calculation that gives its data.

    Spec 012, change of 2026-12-18 (decision 46): ``placed_on``, the segments where it is the largest scaled wedge of
    its code that rests on them (only among the ``positions`` of a ``WedgeSet`` computed with them; not in
    :meth:`data`).

    Spec 008, change of 2026-12-21 (decision 28): ``pressure_with_stress``, its ``required_pressure`` is the one with
    the field stress, larger than without it (only with «only stressed»; said in the notes, not in :meth:`data`).

    Spec 005, decision 20, and spec 010, decision 32 (R01-06): ``position_range``, where else it is as large
    (``position.Range.data()``: its kind, the centre of its face at the limits and a length), None when that is the only
    place; ``position_bolts``, a spot bolt reaches it somewhere in that range (its factor of safety depends on where it
    is).

    Spec 008, change (2) of 2026-12-23 (RF-25, decision 31): ``open_joint_area``, the part of the area of its three
    joints that opens in tension with the field stress, % (None for an end wedge and without the stresses)."""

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
    fs_unsupported: float | None = None
    supported: bool = False
    scale_factor: float = 1.0
    scaled_by: dict | None = None
    faces: tuple = ()
    extent_segments: tuple[int, ...] = ()
    angle_limited: tuple[int, ...] = ()
    placed_on: tuple[int, ...] = ()
    pressure_with_stress: bool = False
    position_range: dict | None = None
    position_bolts: bool = False
    open_joint_area: float | None = None

    @property
    def open_joint_warning(self) -> bool:
        """Spec 008, RF-26 (decision 31): its factor of safety is the one with the field stress and may be too high,
        because more than :data:`OPEN_JOINT_WARNING` % of its joints, as written (without decimals), opens in
        tension."""

        return (self.valid and self.stress_governs and self.open_joint_area is not None
                and round(self.open_joint_area) > OPEN_JOINT_WARNING)

    @property
    def lower_without_stress(self) -> bool:
        """Spec 008, RF-26: its factor of safety without the field stress is lower than the one given."""

        return self.fs_without_stress is not None and _higher(self.fs, self.fs_without_stress)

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
                "stress_governs": self.stress_governs, "fs_unsupported": self.fs_unsupported,
                "supported": self.supported, "scale_factor": self.scale_factor,
                "scaled_by": None if self.scaled_by is None else dict(self.scaled_by),
                "faces": [dict(face) for face in self.faces], "angle_limited": list(self.angle_limited),
                "position_range": None if self.position_range is None else dict(self.position_range),
                "position_bolts": self.position_bolts, "open_joint_area": self.open_joint_area,
                "open_joint_warning": self.open_joint_warning,
                "lower_without_stress": self.lower_without_stress}


@dataclass(frozen=True)
class WedgeSet:
    """Every wedge of a combination (RF-1 to RF-20): the formed ``wedges`` (perimeter by number, then the
    ends), the codes that form none with their reason (``not_formed``), a ``note`` when none can be formed
    (no section, parallel joints), the ``seismic`` force applied (RF-19: its design coefficient and its
    direction, None for the direction of sliding), the support of each segment (RF-20) and the critical
    wedges (RF-23). Spec 008: ``stress``, None without field stress, or whether it acts and with how many boundary
    elements (RF-18). Spec 012, decision 46: ``positions``, computed only when asked (``compute_wedges(positions=True)``),
    the wedges of each scaled perimeter wedge placed on the segments where each is the largest (``placed_on``); not in
    :meth:`data`."""

    combination: tuple[int, int, int]
    wedges: tuple[Wedge, ...] = ()
    not_formed: tuple[tuple[str, Said], ...] = ()
    notes: tuple[Said, ...] = ()
    seismic: tuple[float, tuple[float, float, float] | None] | None = None
    segments: tuple[dict, ...] = ()
    critical: dict = field(default_factory=lambda: {"min_fs": None, "max_pressure": None})
    stress: dict | None = None
    bolts: tuple[dict, ...] = ()
    positions: tuple[Wedge, ...] = ()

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
                "stress": None if self.stress is None else dict(self.stress),
                "bolts": [dict(b) for b in self.bolts]}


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
    solid: Any = None  # its half-spaces (``solid.Solid``): where spec 009 crosses it with the bolts
    scale_factor: float = 1.0  # spec 010, RF-8
    scaled_by: dict | None = None
    extent_segments: tuple[int, ...] = ()  # spec 012, RF-12: the segments of the largest wedge
    placed_on: tuple[int, ...] = ()  # spec 012, decision 46: the segments where it is the largest scaled wedge
    extra: bool = False  # spec 012, decision 46: a wedge placed on segments, besides those of the deterministic analysis
    dropped: float = 0.0  # spec 005, decision 17: the share of its area in the section left out (thin parts)
    # spec 005, decision 20 (R01-06): where else it is as large (``position.Range``), and the centre of its face given
    position_range: Any = None
    position_origin: tuple[float, float] | None = None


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
        solid = cut_solid(pieces, shape, where.apex, frame, numbers)
        size = measures(solid, frame)
    except ValueError:  # a piece the triangulation cannot cut into triangles (plan, «Riesgos»)
        return say("wedge.cut_failed", number=code + 1)
    if size.failed:  # decision 17: a part of the cut wedge that is not thin cannot be measured
        return say("wedge.cut_failed", number=code + 1)
    solid = size.solid
    by = _cut_by(size)
    if not by:
        return None
    height = max(perimeter.apex_height(section, point) for piece in pieces for point in piece.points)
    segments = tuple(sorted({s for piece in pieces for side in piece.sides if side.kind == truncation.EXCAVATION
                             for s in side.segments}))
    return size, height, segments, tuple(pieces), by, solid


def _sizes(size, apex_height: float, unit_weight: float, z_length: float) -> scaling.Sizes:
    """Spec 010: the measures of a wedge the limits act on."""

    return scaling.Sizes(np.nan_to_num(size.trace), np.nan_to_num(size.persistence), float(size.volume),
                         float(size.volume) * unit_weight, float(size.exposed_area), float(apex_height), float(z_length))


def _perimeter_shapes(section, frame, normals, numbers, cuts=(), context=None, placed=None,
                      varies: bool = True) -> tuple[list[_Shape], list[tuple[str, Said]], list[Said]]:
    """The perimeter wedges, scaled to the limits of ``context`` (spec 010, a ``scaling.ScaleContext``) and then cut
    by ``cuts`` (spec 006). Spec 012, decision 46: with a list ``placed``, the scaled wedges of each code at the positions
    sought along its face (``scaling.place``; on a flat face, the 30 centres too when what acts on it ``varies`` with
    the place) are added to it, cut as the wedge of the deterministic analysis, with the segments they still rest on
    (``placed_on``); that one has them too."""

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
        solid = perimeter_solid(where, shape, frame, numbers)
        size = measures(solid, frame)
        if size.failed or (size.code != int(Code.OK)
                           and size.code not in (int(Code.FLAT_BLOCK), int(Code.EMPTY_BLOCK))):
            # decision 17: not «no room» (the region has area): its parts cannot be measured
            not_formed.append((perimeter.code_text(code), say("wedge.unmeasurable")))
            continue
        solid = size.solid  # decision 17: as it was measured
        factor, by = 1.0, None
        extent = tuple(where.segments)  # spec 012, RF-12: before it is scaled
        candidates = context.candidates(code + 1, "perimeter") if context is not None else []
        places, room = (), None
        places_of = where  # the largest wedge: where a scaled one may be (decision 32 of spec 010)
        if candidates and size.code == int(Code.OK):
            sizes = _sizes(size, perimeter.apex_height(section, where.apex), context.unit_weight, size.z_length)
            scaled = scaling.scale_perimeter(where, shape, cone, solid, frame, section, candidates, sizes,
                                             context.unit_weight, numbers)
            if scaled is not None:  # spec 010: the wedge of the apex the scaling moved it to (decision 2)
                scaled_size = measures(perimeter_solid(scaled.region, shape, frame, numbers), frame)
                scaled_solid = scaled_size.solid
                if scaled_size.code == int(Code.OK) and not scaled_size.failed:
                    if placed is not None:  # spec 012, decision 46
                        places = scaling.place(where, shape, cone, solid, frame, section, candidates, sizes,
                                               context.unit_weight, numbers, scaled, varies=varies)
                    where, factor, by = scaled.region, scaled.factor, scaled.scaled_by(numbers)
                    solid, size = scaled_solid, scaled_size
                    room = _perimeter_range(section, places_of, scaled)
                else:  # the block of the scaled wedge cannot be made: the largest one, and it is said
                    notes.append(say("wedge.scale_failed", number=code + 1))
                    scaled = None
        main = _placed_shape(section, frame, numbers, code, shape, where, solid, size, cuts, notes, factor, by, extent)
        if room is not None:
            main = replace(main, position_range=room[0], position_origin=room[1])
        if main.dropped > 0.0:  # decision 17: a thin part left out, said
            notes.append(say("wedge.thin_part", number=code + 1))
        for place in places:
            if place.scaled is scaled:
                main = replace(main, placed_on=tuple(s for s in place.segments if s in main.segments))
                continue
            other_solid, other_size = place.solid, place.size
            if other_solid is None:
                other_size = measures(perimeter_solid(place.scaled.region, shape, frame, numbers), frame)
                other_solid = other_size.solid
            if other_size.code != int(Code.OK) or other_size.failed:
                continue
            other = _placed_shape(section, frame, numbers, code, shape, place.scaled.region, other_solid, other_size,
                                  cuts, [], place.scaled.factor, place.scaled.scaled_by(numbers), extent)
            on = tuple(s for s in place.segments if s in other.segments)
            if on:
                placed.append(replace(other, placed_on=on, extra=True))
        shapes.append(main)
    return shapes, not_formed, notes


def _perimeter_range(section, largest: perimeter.Region, scaled: scaling.Scaled):
    """Spec 010, decision 32 (R01-06, RF-2): where else the scaled perimeter wedge ``scaled`` is as large, inside the
    largest wedge ``largest``: along the straight stretch of its face (the same wedge, «line») or, a volume or weight
    limit on a curved face, the centres that tie with it (the same volume, another shape: «face», when longer); with the
    middle of its footprint. None when it is the only place."""

    polygon = np.asarray(section, dtype=float)
    size = float(np.ptp(polygon, axis=0).max())
    middle = scaling._middle(scaled.region)
    origin = (float(middle[0]), float(middle[1]))
    found = ranges.straight_slide(largest.outline[1:], scaled.region.outline, size)
    line = None if found is None else ranges.line_range(found[1], found[0])
    if scaled.run is not None and (line is None or scaled.run.length > 1.01 * line.length):
        return scaled.run, origin
    return (line, origin) if line is not None else None


def _placed_shape(section, frame, numbers, code, shape, where, solid, size, cuts, notes, factor, by, extent) -> _Shape:
    """A perimeter wedge of ``code`` in ``where`` (its solid and measures given), cut by ``cuts`` (spec 006; what
    cannot be cut is said in ``notes``)."""

    centre = (float(size.centroid @ frame[0]), float(size.centroid @ frame[1])) if size.code == 0 else where.apex
    height, segments, pieces, cut_by = perimeter.apex_height(section, where.apex), where.segments, (), ()
    cut = _perimeter_cut(section, frame, numbers, code, shape, where, cuts)
    if isinstance(cut, Said):
        notes.append(cut)
    elif cut is not None:
        size, height, segments, pieces, cut_by, solid = cut
    return _Shape(code + 1, "perimeter", None, shape, size, height, (where.apex[0], where.apex[1], 0.0), where.outline,
                  segments, centre, cut_by, pieces, solid=solid, scale_factor=factor, scaled_by=by,
                  extent_segments=extent if factor != 1.0 else tuple(segments), dropped=float(size.dropped))


def _end_shapes(section, frame, normals, numbers, planes=None, context=None) -> tuple[list[_Shape], list[Said]]:
    """The end wedges; ``planes[end]``, the plane that cuts it (distance, origin), or None (spec 006, RF-15,
    RF-18); scaled to the limits of ``context`` before the cut (spec 010)."""

    planes = planes or {}
    shapes, notes = [], []
    for end in ("near", "far"):
        number = 9 if end == "near" else 10
        shape = ends.end_pyramid(normals, frame, end)
        if shape is None:
            notes.append(say("wedge.no_end", number=number))
            continue
        search = ends.search_face(section, ends.unit_triangle(shape, frame, end), ends.MAX_PROGRAMMES)
        face = search.triangle
        if face is None:
            notes.append(say("wedge.no_end", number=number) if search.proved else
                         say("wedge.end_search_none", number=number, programmes=search.programmes))
            continue
        if not search.proved:  # R01-01, RF-2: how much larger it might be; the volume goes with h³
            percent = 100.0 * ((search.bound / face.h) ** 3 - 1.0)
            notes.append(say("wedge.end_search_stopped", number=number, programmes=search.programmes,
                             percent=f"{percent:.3g}"))
        # spec 005, decision 20 (R01-06, RF-1): a face that can slide keeping its size goes to the middle of its slide
        slide = ranges.end_slide(section, face)
        room = None
        if slide is not None:
            face = ranges.moved(face, slide, slide.middle)
            room = ranges.end_line(face, slide)
        factor, scaled_by = 1.0, None
        candidates = context.candidates(number, "end") if context is not None else []
        if candidates:
            whole = ends.end_solid(shape, frame, end, face, numbers)
            size = measures(whole, frame)
            scaled = scaling.scale_end(whole, face, frame, candidates, _sizes(size, face.h, context.unit_weight, 0.0),
                                       context.unit_weight)
            if scaled is not None:
                room = ranges.end_area(face, scaled.triangle, scaled.factor, slide)  # spec 010, decision 32
                face, factor, scaled_by = scaled.triangle, scaled.factor, scaled.scaled_by(numbers)
        plane = planes.get(end)
        cut = plane if plane is not None and plane[0] < face.h else None  # beyond the apex it cuts nothing
        solid = ends.end_solid(shape, frame, end, face, numbers, cut=cut)
        size = measures(solid, frame)
        height, by, reason = face.h, (), None
        if cut is not None:
            height, by = cut[0], (cut[1],)
            if size.volume < MIN_VOLUME:
                reason = say("wedge.truncated_away")
        centroid = np.asarray(face.vertices, dtype=float).mean(axis=0)
        shapes.append(_Shape(number, "end", end, shape, size, height,
                             (face.apex[0], face.apex[1], ends.ENDS[end] * face.h), face.vertices, (), face.apex,
                             by, (), None if cut is None else float(cut[0]), reason, solid, factor, scaled_by,
                             position_range=room, position_origin=(float(centroid[0]), float(centroid[1]))))
    return shapes, notes


# ------------------------------------------------------------ the wedges of a project


def compute_wedges(project, positions: bool = False, faces: bool = True) -> WedgeSet:
    """RF-1 to RF-20, RF-23: the wedges of the combination of ``project``. Spec 012, decision 46: with ``positions``,
    also the largest scaled wedge of each code on each segment (``WedgeSet.positions``), in the same batch as the others
    (water, field stress, support, filters). Spec 012, decision 48 (R01-13): ``faces`` False leaves out the faces the
    views draw (``Wedge.faces`` empty), which the probabilistic analysis does not keep."""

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
    context = scale_context(project)
    placed: list[_Shape] | None = [] if positions else None
    shapes, not_formed, cut_notes = _perimeter_shapes(section, frame, joints.normals, joints.numbers, cuts, context,
                                                      placed, positions and _varies(project))
    notes += cut_notes
    if options.end_wedges:
        end_shapes, end_notes = _end_shapes(section, frame, joints.normals, joints.numbers,
                                            truncation.end_cuts(project), context)
        shapes += end_shapes
        notes += end_notes
    centre = geometry.centroid(section_value.vertices)
    load = equilibrium_arguments(options, excavation, frame, 1.0)
    seismic = None
    if load["seismic"] > 0.0:
        direction = load["seismic_direction"]
        seismic = (float(load["seismic"]), None if direction is None else tuple(float(v) for v in direction))
    stress = stress_context(project)
    count = len(shapes)
    shapes = shapes + (placed or [])  # spec 012, decision 46: the placed ones in the same batch, after the others
    wedges, said, bolts = _equilibrium(project, shapes, joints, frame, trend, plunge, centre, stress, views=faces)
    support = support_context(project)
    if support is not None:
        loads = [wedge_loads(support, s, frame) if s.reason is None else None for s in shapes]
        if any(load is not None for load in loads):
            unsupported = wedges
            wedges, said, bolts = _equilibrium(project, shapes, joints, frame, trend, plunge, centre, stress, loads,
                                               views=faces)
            wedges = [replace(w, fs_unsupported=(u.fs if load is not None else None), supported=load is not None)
                      for w, u, load in zip(wedges, unsupported, loads)]
        wedges = [replace(w, position_bolts=_spot_bolts_reach(support, s, load, frame, section))
                  if s.position_range is not None and not s.extra and w.valid else w
                  for w, s, load in zip(wedges, shapes, loads)]
    notes += said
    wedges = apply_filters(wedges, project.section("filter"), combination)  # spec 010, RF-14 (decision 26: last)
    wedges, extra = wedges[:count], wedges[count:]
    notes += _stress_notes(stress, wedges) + _design_notes(options, wedges)
    used = None if not stress.value.use else {"acts": stress.acts, "elements": stress.elements}
    placed_wedges = tuple(w for w in wedges if w.placed_on) + tuple(extra)
    return WedgeSet(combination, tuple(wedges), tuple(not_formed), tuple(notes), seismic,
                    _segments(wedges, len(section_value.vertices)), _critical(wedges), used, tuple(bolts),
                    tuple(sorted(placed_wedges, key=lambda w: (w.number, w.placed_on))))


def _spot_bolts_reach(support, shape: _Shape, load, frame, section) -> bool:
    """Spec 005, decision 20 (R01-06, RF-3): a spot bolt of the surface of ``shape`` (the perimeter, or its end) crosses
    it somewhere in its range: exactly for one convex wedge along a segment or over an area (``position.reaches``); for
    the same volume with another shape along the face, a bolt that acts on it where it is given or whose head is near the
    line of the centres of its range (within half its footprint)."""

    rows = spot_rows(support, shape.end if shape.kind == "end" else None)
    if not rows:
        return False
    if load is not None and load.bolts is not None and any(source[0] in ("spot", "end_spot")
                                                           for source in load.bolts.sources):
        return True  # it already crosses it where it is given
    frame = np.asarray(frame, dtype=float)
    polygon = np.asarray(section, dtype=float)
    size = float(np.ptp(polygon, axis=0).max())
    room, origin = shape.position_range, np.asarray(shape.position_origin, dtype=float)
    heads = np.array([row[0] for row in rows], dtype=float)
    ends_ = heads + np.array([row[2] for row in rows], dtype=float)[:, None] * np.array([row[1] for row in rows],
                                                                                         dtype=float)
    convex = ranges.convex_half_spaces(shape.solid) if shape.solid is not None else None
    if room.kind != "face" and convex is not None:
        offsets = np.asarray(room.points, dtype=float) - origin
        offsets = offsets[:, :1] * frame[0] + offsets[:, 1:2] * frame[1]
        return bool(ranges.reaches(*convex, heads @ frame, ends_ @ frame, offsets, size).any())
    outline = np.asarray(shape.outline, dtype=float)
    half = 0.5 * float(np.linalg.norm(outline[1] - outline[-1])) if shape.kind == "perimeter" else 0.0
    line = np.vstack([room.points[0], origin, room.points[-1]])
    return bool((_polyline_distance(line, heads[:, :2]) <= half + ends.INSIDE_TOL * size).any())


def _polyline_distance(line: np.ndarray, points: np.ndarray) -> np.ndarray:
    """The shortest distance of each point to the polyline ``line``."""

    a, b = line[:-1], line[1:]
    step = b - a
    length2 = np.maximum(np.einsum("ij,ij->i", step, step), 1e-300)
    d = points[:, None, :] - a[None]
    t = np.clip(np.einsum("nij,ij->ni", d, step) / length2, 0.0, 1.0)
    return np.linalg.norm(d - t[..., None] * step[None], axis=2).min(axis=1)


#: spec 012, decision 46 (14): how the wedge placed on a segment that gives a datum of the probability view is chosen:
#: the largest of the datum, or the least factor of safety (the probability of failure too)
LEAST_FAVOURABLE = {"pressure": ("required_pressure", 1.0), "depth": ("apex_height", 1.0), "weight": ("weight", 1.0),
                    "fs": ("fs", -1.0), "probability": ("fs", -1.0)}


def _varies(project) -> bool:
    """Spec 012, decision 46 (14): something acts on a perimeter wedge that changes with where it is along a flat face:
    support, water or the field stress."""

    if support_context(project) is not None or project.section("stress").use:
        return True
    fields, _, _ = _water_fields(project)
    return any(f is not None for f in fields)


def wedges_on_segment(wedge_set: WedgeSet, segment: int, datum: str = "pressure") -> WedgeSet:
    """Spec 012, decision 46 (RF-4 of the change): the wedges of ``wedge_set`` with each perimeter wedge that has some
    placed on ``segment`` (its ``positions``) shown by the one that gives the least favourable ``datum`` there (a key of
    :data:`LEAST_FAVOURABLE`); its data per segment and its critical wedges again."""

    key, sign = LEAST_FAVOURABLE[datum]

    def worse(wedge) -> float:
        value = float(getattr(wedge, key))
        return sign * value if math.isfinite(value) else (-math.inf if sign > 0 or value > 0 else math.inf)

    on: dict[int, Wedge] = {}
    for w in wedge_set.positions:
        if segment in w.placed_on and w.valid and (w.number not in on or worse(w) > worse(on[w.number])):
            on[w.number] = w
    if not on:
        return wedge_set
    wedges = [on.get(w.number, w) if w.kind == "perimeter" else w for w in wedge_set.wedges]
    return replace(wedge_set, wedges=tuple(wedges), segments=_segments(wedges, len(wedge_set.segments)),
                   critical=_critical(wedges))


def scale_context(project) -> scaling.ScaleContext:
    """Spec 010: what scales the wedges of ``project``: its limits, the continuity of the three joints of the
    combination, the length of the tunnel when it is limited (spec 003, RF-12, RF-13) and the unit weight of the
    rock."""

    joints = project.section("joints")
    excavation = project.section("excavation")
    continuity = tuple(joints.property_of(joint).continuity for joint in joints.chosen())
    length = float(excavation.length) if excavation.length_on else None
    return scaling.ScaleContext(project.section("scaling"), continuity, length, float(excavation.rock_unit_weight))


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
                                     joints.numbers, cuts, scale_context(project))
    return shapes


def all_shapes(project) -> list[_Shape]:
    """The perimeter and end wedges of the combination of ``project`` before their equilibrium, scaled and cut as
    :func:`compute_wedges` makes them: what spec 011 samples the water pressure on (``water.wedge_face_pressures``)."""

    section_value = project.section("section")
    if section_value is None or parallel_pairs(project.section("joints")):
        return []
    frame = axes(*axis_of(project))
    joints = wedge_joints(project)
    section = np.asarray(section_value.vertices, dtype=float)
    cuts, _ = truncation.active_cuts(project)
    context = scale_context(project)
    shapes, _, _ = _perimeter_shapes(section, frame, joints.normals, joints.numbers, cuts, context)
    if project.section("analysis").end_wedges:
        ends_shapes, _ = _end_shapes(section, frame, joints.normals, joints.numbers, truncation.end_cuts(project),
                                     context)
        shapes += ends_shapes
    return shapes


def _stress_notes(stress: StressContext, wedges: list[Wedge]) -> list[Said]:
    """Spec 008, decision 20: what the field says (RF-7, RF-22, the cover, a short excavation, the elements) and,
    when it acts, that the end wedges have none (RF-17) and that the required pressure is without it (RF-23); with
    «only stressed», the larger of that and the one with it, and the wedges that take the second (change of 2026-12-21,
    decision 28). RF-26 (decision 31): the wedges whose joints open so much that their factor of safety may be too
    high, and those of them that should be designed with the one without the field stress."""

    notes = list(stress.notes)
    if stress.acts:
        if any(w.kind == "end" for w in wedges):
            notes.append(say("stress.ends"))
        if not stress.value.stressed_only:
            notes.append(say("stress.pressure"))
        else:
            notes.append(say("stress.pressure_only"))
            numbers = sorted(w.number for w in wedges if w.valid and w.pressure_with_stress)
            if numbers:
                notes.append(say("stress.pressure_stressed", wedges=", ".join(str(n) for n in numbers)))
        warned = sorted((w for w in wedges if w.open_joint_warning), key=lambda w: w.number)
        if warned:
            notes.append(say("stress.opened", percent=OPEN_JOINT_WARNING,
                             wedges=", ".join(str(w.number) for w in warned)))
        lower = [w for w in warned if w.lower_without_stress]
        if lower:
            notes.append(say("stress.opened_design", wedges=", ".join(str(w.number) for w in lower)))
    return notes


def _design_notes(options, wedges: list[Wedge]) -> list[Said]:
    """R01-24 (decision 27): with a design standard, which of the values of the wedges are characteristic, by how much the
    calculation multiplies them, and which come from the design values; the normal forces where the field stress governs
    are neither (spec 008, decision 22). None without a valid wedge: there is no value to speak of."""

    valid = [w for w in wedges if w.valid]
    if not options.standard.over_design or not valid:
        return []
    factors = shown_factors(options)
    notes = [say("design.values", weight=f"{factors['weight']:g}", water=f"{factors['water']:g}")]
    if any(w.stress_governs for w in valid):
        notes.append(say("design.stress"))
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
        # spec 007, RF-25: an end wedge takes the field of the end wedges of a grid whose excavation drains
        of_wedge = [f.of_wedge(shape.kind) if isinstance(f, PressureField) else f for f in fields]
        waters.append(wedge_water(shape.size.joint_polygons, shape.size.polygon_joint, of_wedge, frame,
                                  context.depth_of_section(shape.kind, shape.end), shape.kind, section))
    every = [g for f in fields if isinstance(f, PressureField) for g in (f, f.end) if g is not None]
    grids = {id(f): f for f in every if f.evaluated}
    secondary = sum(f.secondary for f in grids.values())
    if secondary:
        notes.append(say("water.secondary", count=secondary, total=sum(f.evaluated for f in grids.values())))
    return waters, notes


def angle_limited(model, design, normal_stress) -> np.ndarray:
    """Change of 2026-12-17 (decision 12): (N, 3), the joints of Barton-Bandis of each wedge whose angle
    JRC·log₁₀(JCS/σn) + φr, with the design strength and the normal stress ``normal_stress`` (N, 3) of the
    equilibrium (kPa), is above :data:`BARTON_BANDIS_MAX_ANGLE` (``beyond_angle_limit`` of OGR-CoreBlock 005): those
    the limit cut. A joint out of contact (σn ≤ 0) resists nothing and is never marked."""

    sigma = np.nan_to_num(np.asarray(normal_stress, dtype=float))
    n = len(sigma)
    if n == 0:
        return np.zeros((0, 3), dtype=bool)
    model = np.broadcast_to(np.asarray(model), (n, 3))
    params = np.broadcast_to(np.asarray(design.params, dtype=float), (n, 3, 4))
    waviness = np.broadcast_to(np.asarray(design.waviness, dtype=float), (n, 3))
    result = shear_strength(model.reshape(-1), params.reshape(-1, 4), waviness.reshape(-1),
                            np.clip(sigma, 0.0, None).reshape(-1), max_angle=BARTON_BANDIS_MAX_ANGLE)
    beyond = np.asarray(result.beyond_angle_limit, dtype=bool).reshape(n, 3)
    return beyond & (model == int(StrengthModel.BARTON_BANDIS)) & (sigma > 0.0)


def _rows(result, rows: slice):
    """The cases ``rows`` of a result of OGR-CoreBlock (a named tuple of arrays, the case first)."""

    return type(result)(*(np.asarray(value)[rows] for value in result))


def _equilibrium(project, shapes: list[_Shape], joints, frame, trend, plunge, centre,
                 stress: StressContext | None = None, loads=None,
                 views: bool = True) -> tuple[list[Wedge], list[Said], list[dict]]:
    """RF-13 to RF-17: the equilibrium of every wedge in one batch, and its data; spec 007: with the water of its
    joints, and dry in the same batch when there is water (RF-18); spec 008: the perimeter wedges again with the
    field stress when it acts (RF-13 to RF-16); spec 009: with the support ``loads`` of each wedge (None: none),
    and the data of the bolts that act (RF-25, RF-30); ``views`` False, without the faces of the views (spec 012,
    decision 48)."""

    if not shapes:
        return [], [], []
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
    # change of 2026-12-17 (decision 13; R01-31): the water of each wedge times the factor of the water pressure of the
    # standard, before the equilibrium, the field stress and the required pressure (1 without a standard); the forces
    # of each joint shown stay the characteristic ones
    water = design_water_force(options, np.array([w.total for w in waters]).reshape(n, 3))
    wet = bool(np.any(water != 0.0))
    copies = 2 if wet else 1  # spec 007, RF-18: the same wedges dry, after them
    normals = np.array([s.pyramid.normals for s in shapes])
    exposed = np.array([s.size.exposed for s in shapes])
    loads = [load if measurable[i] else None for i, load in enumerate(loads)] if loads else [None] * n
    extra = np.array([load.active if load is not None else np.zeros(3) for load in loads])
    fixed = np.array([load.passive if load is not None else np.zeros(3) for load in loads])
    tiled_normals = np.tile(normals, (copies, 1, 1))
    tiled_weights = np.tile(np.where(measurable, weights, 1.0), copies)
    active = np.vstack([water + extra, extra])[:copies * n]
    passive = np.tile(fixed, (copies, 1))
    if any(load is not None and load.bolts is not None for load in loads):
        # spec 009, RF-30: the bolts for the direction each case moves with its active forces
        move = sliding_direction(tiled_normals, tiled_weights, active, seismic=load["seismic"],
                                 seismic_direction=load["seismic_direction"])
        direction = np.asarray(move.direction, dtype=float)
        for i, support in enumerate(loads):
            if support is not None and support.bolts is not None:
                cases = [c * n + i for c in range(copies)]
                passive[cases] += support.bolt_passive(direction[cases])
    both = block_equilibrium(
        tiled_normals, np.tile(np.where(measurable[:, None], areas, 1.0), (copies, 1)),
        joints.model, design.params, design.waviness, tiled_weights,
        active, passive, seismic=load["seismic"],
        seismic_direction=load["seismic_direction"], exposed=np.tile(exposed, (copies, 1)),
        design_fs=load["design_fs"], strength_factor=design.strength_factor,
        max_angle=BARTON_BANDIS_MAX_ANGLE)  # change of 2026-12-17, decision 12
    result = _rows(both, slice(0, n)) if wet else both
    dry = _rows(both, slice(n, 2 * n)) if wet else None
    angles = [perimeter.apex_angle(shape.pyramid, frame, shape.kind == "end") for shape in shapes]  # decision 25
    reasons = []
    for i, shape in enumerate(shapes):
        if shape.reason is not None:
            reasons.append(shape.reason)
        elif measurable[i] and volume[i] < excavation.negligible_volume:
            # decision 19 (R01-04): a sliver of the boundary, not valid whatever the minimum size and its equilibrium
            reasons.append(say("wedge.negligible"))
        elif not measurable[i] or not bool(result.valid[i]):
            reasons.append(_invalid_reason(volume[i], areas[i], shape.dropped, joints.numbers))  # decision 17
        else:
            reasons.append(size_problem(excavation, rock_weight(excavation, shape.size.volume), angles[i]))
    eq = _Governing(result, dry, angle_limited(joints.model, design, result.normal_stress))
    if stress is not None and stress.acts:
        eq.add_stress(stress, shapes, reasons, normals, areas, joints, design, weights, water, wet, load, loads,
                      exposed)
    wedges, bolts = [], []
    for i, shape in enumerate(shapes):
        weight = rock_weight(excavation, shape.size.volume)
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
            required_pressure=eq.pressure(i, result.required_pressure[i]) if reason is None else math.nan,
            resisting_force=_value(eq.resisting_force[i], reason), driving_force=driving,
            shear_force=driving if mode in SLIDING else (0.0 if reason is None else math.nan),
            apex_height=shape.apex_height, apex_angle=angles[i],
            direction=tuple(float(v) for v in eq.direction[i]) if moves else None,
            trend=float(eq.trend[i]) if moves else None, plunge=float(eq.plunge[i]) if moves else None,
            joints=faces, segments=shape.segments, apex=shape.apex, outline=shape.outline,
            truncated_by=shape.truncated_by, pieces=shape.pieces, cut_distance=shape.cut_distance,
            water_raises_fs=raises, fs_without_stress=without_stress, fs_with_stress=with_stress,
            stress_governs=bool(eq.governs[i]), scale_factor=float(shape.scale_factor),
            scaled_by=None if shape.scaled_by is None else dict(shape.scaled_by),
            faces=face_data(shape.solid, shape.size, joints.numbers) if views and shape.solid is not None else (),
            extent_segments=shape.extent_segments,
            angle_limited=tuple(joints.numbers[k] for k in range(3) if eq.angle_limited[i, k]) if reason is None
            else (), placed_on=shape.placed_on,
            pressure_with_stress=reason is None and eq.pressure_with_stress(i, result.required_pressure[i]),
            position_range=None if shape.position_range is None or shape.extra else shape.position_range.data(),
            open_joint_area=eq.open_area(i, reason)))
        if reason is None and loads[i] is not None and loads[i].bolts is not None and not shape.extra:
            moving = eq.movement[i] if moves else np.full(3, np.nan)  # the one its force was found with
            bolts += bolt_data(shape.number, loads[i].bolts, moving)
    return wedges, said, bolts


def _failure_of(result) -> dict[str, np.ndarray]:
    """Decision 26 (R01-15): how each wedge of ``result`` (of OGR-CoreBlock 006 or of ``wedges.stress``) fails with the
    factor of safety that governs: the ``mode``, ``faces``, ``direction``, ``trend`` and ``plunge`` of its active
    forces, but where a wedge that slides has the falling factor of safety as its own (the joints do not count in it), it falls
    or, with an active force upwards, lifts along that force. On one joint with no shear strength left, the falling
    factor is larger than the supported one, FS, where FS·A + P points off the joint, and the same number where it has
    no component normal to it (a pressure whose horizontal part goes along the strike): in that tie the wedge falls if
    no joint it slides on is pressed, whatever the last figures say."""

    mode, faces = np.array(result.mode, dtype=int), np.array(result.faces, dtype=int)
    direction = np.array(result.direction, dtype=float)
    trend, plunge = np.array(result.trend, dtype=float), np.array(result.plunge, dtype=float)
    out = {"mode": mode, "faces": faces, "direction": direction, "trend": trend, "plunge": plunge}
    rows = np.asarray(result.valid, dtype=bool) & np.isin(mode, [int(m) for m in SLIDING])
    falls = rows & (np.asarray(result.governing) == int(FsDefinition.FALLING))
    falling = getattr(result, "fs_falling", None)
    if falling is not None:  # with the field stress the normal forces are not those of the equilibrium: no tie
        on = np.zeros(np.shape(result.normal_force), dtype=bool)
        for column in (0, 1):
            k = np.flatnonzero(faces[:, column] >= 0)
            on[k, faces[k, column]] = True
        parted = ((np.asarray(result.normal_force) < 0.0) | ~on).all(axis=1)
        with np.errstate(invalid="ignore"):
            falls |= rows & parted & (np.asarray(falling) >= np.asarray(result.fs) * (1.0 - TIE_TOL))
    if falls.any():
        force = np.asarray(result.force, dtype=float)[falls]
        direction[falls] = force / np.linalg.norm(force, axis=1, keepdims=True)
        line = line_from_vector(direction[falls])
        trend[falls], plunge[falls] = line.trend, line.plunge
        mode[falls] = np.where(force[:, 2] > 0.0, int(FailureMode.LIFTS), int(FailureMode.FALLS))
        faces[falls] = -1
    return out


def _invalid_reason(volume: float, areas, dropped: float, numbers=(1, 2, 3)) -> Said:
    """Spec 005, decision 17 (RF-5 of R01-03): why a wedge cannot be used — a joint without a face, said as a numerical
    failure when a thin part of it was left out (``dropped``, its share), and too small otherwise (its volume, or an
    equilibrium that could not be made)."""

    areas = np.asarray(areas, dtype=float)
    if volume >= MIN_VOLUME and not (areas > 0.0).all():
        if dropped > 0.0:
            return say("wedge.unmeasurable")
        return say("wedge.joint_without_face", joint=int(numbers[int(np.argmin(areas > 0.0))]))
    return say("wedge.too_small")


class _Governing:
    """The data of each wedge from the calculation that governs (spec 008, RF-15, RF-16; decision 8 of the spec):
    those of the equilibrium of OGR-CoreBlock, replaced by those with the field stress where these govern."""

    FIELDS = ("mode", "faces", "direction", "trend", "plunge", "normal_force", "shear_resistance", "resisting_force",
              "driving_force", "fs")

    def __init__(self, result, dry, limited) -> None:
        for name in self.FIELDS:
            setattr(self, name, np.array(getattr(result, name), dtype=float if name != "faces" else int))
        #: the direction each wedge moves with its active forces: that of the force of its bolts (spec 009, RF-30)
        self.movement = self.direction.copy()
        self._settle(result)
        #: (N, 3): the joints whose angle of Barton-Bandis was limited (decision 12)
        self.angle_limited = np.array(limited, dtype=bool)
        n = len(self.fs)
        self.unstressed = self.fs.copy()
        self.stressed = np.full(n, np.nan)
        self.governs = np.zeros(n, dtype=bool)
        self.dry_fs = np.array(dry.fs, dtype=float) if dry is not None else self.fs.copy()
        #: change of 2026-12-21 (decision 28): the required pressure with the field stress, given with «only stressed»
        self.stressed_pressure = np.full(n, np.nan)
        self.asked = np.zeros(n, dtype=bool)
        self.only = False
        #: spec 008, RF-25 (decision 31): the part of the joints that opens, %
        self.opened = np.full(n, np.nan)

    def _settle(self, result) -> None:
        """Decision 26 (R01-15): the failure of the factor of safety that governs, with the forces of that one, and no
        normal force on a joint the support has parted from the wedge (its shear strength is 0 already)."""

        failure = _failure_of(result)
        tied = (failure["mode"] != np.asarray(result.mode)) & (np.asarray(result.governing) != int(FsDefinition.FALLING))
        size = np.linalg.norm(np.asarray(result.force, dtype=float), axis=1)
        self.driving_force = np.where(tied, size, self.driving_force)
        self.resisting_force = np.where(tied, self.fs * size, self.resisting_force)
        for name, value in failure.items():
            setattr(self, name, value)
        self.normal_force = np.where(self.normal_force < 0.0, 0.0, self.normal_force)

    def add_stress(self, stress: StressContext, shapes, reasons, normals, areas, joints, design, weights, water,
                   wet: bool, load, loads=None, exposed=None) -> None:
        """RF-12 to RF-16: the valid perimeter wedges with the field stress on their joints (and dry, with water);
        spec 009, RF-30: with their support; change of 2026-12-21 (decision 28): with Σ aₖ n̂ₖ of their ``exposed``
        faces, the required pressure with the stress too (of the wet case, the one given)."""

        rows = [i for i, s in enumerate(shapes) if s.kind == "perimeter" and reasons[i] is None
                and s.size.joint_polygons is not None]
        if not rows:
            return
        count = stress.value.sample_points
        samples = [joint_samples(shapes[i].size.joint_polygons, shapes[i].size.polygon_joint, count) for i in rows]
        tensors = [stress.at_global_points(s.centroids) for s in samples]
        supports = [loads[i] if loads else None for i in rows]
        extra = np.array([s.active if s is not None else np.zeros(3) for s in supports])
        fixed = np.array([s.passive if s is not None else np.zeros(3) for s in supports])

        def passive(direction):
            out = fixed.copy()
            for k, s in enumerate(supports):
                if s is not None and s.bolts is not None:
                    out[k] += s.bolt_passive(direction[k])[0]
            return out

        cases = [water[rows] + extra] + ([extra] if wet else [])
        asked = exposed is not None
        runs = [stressed_equilibrium(normals[rows], areas[rows], samples, tensors, joints.model, design.params,
                                     design.waviness, design.strength_factor, weights[rows], active,
                                     seismic=load["seismic"], seismic_direction=load["seismic_direction"],
                                     passive=passive if any(s is not None for s in supports) else None,
                                     exposed=exposed[rows] if asked and c == 0 else None,
                                     design_fs=np.full(len(rows), float(load["design_fs"])) if asked else None)
                for c, active in enumerate(cases)]
        only = stress.value.stressed_only
        self.only = bool(only)
        failure = _failure_of(runs[0])  # decision 26
        for k, i in enumerate(rows):
            stressed = float(runs[0].fs[k])
            self.stressed[i] = stressed
            self.opened[i] = float(runs[0].open_area[k])
            if asked:
                self.stressed_pressure[i] = float(runs[0].required_pressure[k])
                self.asked[i] = True
            if only or _higher(stressed, self.unstressed[i]):
                self.governs[i] = True
                for name in self.FIELDS:
                    getattr(self, name)[i] = failure.get(name, getattr(runs[0], name))[k]
                self.movement[i] = runs[0].direction[k]
                self.angle_limited[i] = runs[0].angle_limited[k]
            if wet:  # spec 007, RF-18 with the field stress: the factors of safety given, wet and dry (decision 25)
                dry_stressed = float(runs[1].fs[k])
                if only or _higher(dry_stressed, self.dry_fs[i]):
                    self.dry_fs[i] = dry_stressed
            elif self.governs[i]:
                self.dry_fs[i] = self.fs[i]

    def pressure(self, i: int, without) -> float:
        """RF-23 and the change of 2026-12-21 (decision 28): the required pressure of wedge ``i`` given its pressure
        without the field stress: that one, or with «only stressed» the larger of it and the one with the stress (NaN,
        no pressure reaches it, when either is)."""

        without = float(without)
        if not self.only or not self.asked[i]:
            return without
        with_stress = float(self.stressed_pressure[i])
        if math.isnan(without) or math.isnan(with_stress):
            return math.nan
        return max(without, with_stress)

    def pressure_with_stress(self, i: int, without) -> bool:
        """Decision 28: the required pressure given for wedge ``i`` is the one with the field stress (larger than
        ``without``, or NaN where that one is not)."""

        if not self.only or not self.asked[i]:
            return False
        with_stress, without = float(self.stressed_pressure[i]), float(without)
        if math.isnan(with_stress):
            return not math.isnan(without)
        return not math.isnan(without) and with_stress > without

    def open_area(self, i: int, reason) -> float | None:
        """RF-25 (decision 31): the part of the joints of wedge ``i`` that opens, %; None where it has no field stress."""

        return None if reason is not None or math.isnan(self.opened[i]) else float(self.opened[i])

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
