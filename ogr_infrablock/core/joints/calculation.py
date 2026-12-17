# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What the calculation takes of the three joints of the combination (spec 004, RF-14, RF-15, RF-30; plan,
«``wedge_joints``»). Spec 005 builds its wedges with them; the joints out of the combination do not take
part (RF-14).

Units: angles in degrees; the parameters of the strength models as OGR-CoreBlock 005 takes them (kPa and
degrees; the a of the power curve in kPa^(1−b)); the normals without unit, in the global axes x East,
y North, z up.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from ogr_coreblock.orientation import plane_normal

from ogr_infrablock.core.excavation.calculation import design_joints

#: The largest angle of Barton-Bandis, JRC·log₁₀(JCS/σn) + φr (the waviness is added apart), in degrees: at low normal
#: stresses the angle grows without bound, and Barton and Choubey (1977) and Hoek (2007, «Practical rock engineering»,
#: ch. 4) recommend not to go beyond 70° (spec 005, change of 2026-12-17, decision 12). OGR-CoreBlock 005 takes it as
#: ``max_angle``.
BARTON_BANDIS_MAX_ANGLE = 70.0


@dataclass(frozen=True)
class WedgeJoints:
    """The three joints of the combination in the order of their roles «joint 1», «joint 2», «joint 3»
    (RF-15): their ``numbers`` (from 1, RF-5), ``dip`` and ``dip_direction`` (3,), their upward unit
    ``normals`` (3, 3) (``plane_normal`` of OGR-CoreBlock 002), and their strength as
    ``block_equilibrium`` of OGR-CoreBlock 006 takes it: ``model`` (3,), ``params`` (3, 4) and
    ``waviness`` (3,)."""

    numbers: tuple[int, int, int]
    dip: np.ndarray
    dip_direction: np.ndarray
    normals: np.ndarray
    model: np.ndarray
    params: np.ndarray
    waviness: np.ndarray


@dataclass(frozen=True)
class DesignStrength:
    """The design strength of the three joints (OGR-CoreBlock 009, ``design_joint``): ``params`` (3, 4),
    ``waviness`` (3,) and ``strength_factor`` (3,), the factor their whole strength is divided by."""

    params: np.ndarray
    waviness: np.ndarray
    strength_factor: np.ndarray


def wedge_joints(project) -> WedgeJoints:
    """RF-30: the three joints of the combination of ``project`` with their strength."""

    joints = project.section("joints")
    chosen = joints.chosen()
    properties = [joints.property_of(joint) for joint in chosen]
    dip = np.array([joint.dip for joint in chosen], dtype=float)
    direction = np.array([joint.dip_direction for joint in chosen], dtype=float)
    return WedgeJoints(numbers=tuple(joints.combination), dip=dip, dip_direction=direction,
                       normals=plane_normal(dip, direction).vector,
                       model=np.array([int(p.strength_model) for p in properties]),
                       params=np.array([p.values() for p in properties]),
                       waviness=np.array([p.waviness for p in properties], dtype=float))


def design_wedge_joints(project) -> DesignStrength:
    """RF-30: the strength of the three joints with the design standard of the project (spec 003, RF-24:
    ``design_joints``): with «No standard» their own, with every factor 1."""

    joints = wedge_joints(project)
    result = design_joints(project.section("analysis"), joints.model, joints.params, joints.waviness)
    return DesignStrength(np.asarray(result.params), np.asarray(result.waviness), np.asarray(result.strength_factor))
