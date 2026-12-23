# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What turns the data of the excavation into the arguments of the calculations of OGR-CoreBlock (spec
003, RF-13, RF-16–RF-20, RF-24; plan, «Funciones de cálculo»). Spec 005 calls them for its wedges.

Units: forces and weights in kN, volumes in m³, unit weights in kN/m³, lengths in m, angles in degrees;
the seismic coefficient and the directions without unit (directions in the global axes x East, y North,
z up).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from ogr_coreblock.design import design_joint, design_seismic, design_water, design_weight
from ogr_coreblock.orientation import line_vector

from ogr_infrablock.core.excavation.model import AnalysisOptions, Excavation
from ogr_infrablock.core.messages import Said, say


@dataclass(frozen=True)
class SeismicLoad:
    """The seismic force as ``block_equilibrium`` of OGR-CoreBlock (spec 006) takes it: k·W along
    ``direction`` (a unit vector in the global axes), or, when ``direction`` is None, along the direction
    of movement of each wedge (RF-20, «Sliding direction»)."""

    coefficient: float
    direction: np.ndarray | None


NO_SEISMIC = SeismicLoad(0.0, None)


def rock_weight(excavation: Excavation, volume: float) -> float:
    """RF-17: the weight of a wedge, W = γ·V (kN, for a volume in m³)."""

    return excavation.rock_unit_weight * volume


def seismic_load(excavation: Excavation, frame: np.ndarray) -> SeismicLoad:
    """RF-19, RF-20: the seismic coefficient and its direction. ``frame``: the local axes X, Y, Z as rows
    (``frame.project_axes``). Three signed coefficients, in the local axes or North, East and Down, are
    added as vectors (theory manual of the reference program, §2.1.5): k = |k⃗| along k⃗ / |k⃗|. A force
    that is off or null is none."""

    seismic = excavation.seismic
    if not seismic.acts:
        return NO_SEISMIC
    if seismic.direction == "sliding":
        return SeismicLoad(seismic.coefficient, None)
    if seismic.direction == "trend_plunge":
        return SeismicLoad(seismic.coefficient, line_vector(seismic.trend, seismic.plunge).vector[0])
    if seismic.direction == "local":
        vector = np.asarray(seismic.local, dtype=float) @ np.asarray(frame, dtype=float)
    else:
        north, east, down = seismic.north_east_down
        vector = np.array([east, north, -down], dtype=float)
    size = float(np.linalg.norm(vector))
    return SeismicLoad(size, vector / size)


# ------------------------------------------------------------ the design standard (RF-16, RF-23, RF-24)


def design_factors(options: AnalysisOptions) -> np.ndarray:
    """The fifteen partial factors of the standard chosen (OGR-CoreBlock 009, in the order of
    ``Factor``); all 1 without a standard."""

    return options.standard.values


def shown_factors(options: AnalysisOptions) -> dict[str, float]:
    """R01-24 (spec 005, decision 27): what the calculation multiplies the two characteristic data of a wedge by, its
    ``weight`` (γG,unfavourable / γγ) and the ``water`` force on its joints (OGR-CoreBlock 009, ``design_weight`` and
    ``design_water``, those of the calculation)."""

    factors = design_factors(options)
    return {"weight": float(design_weight(1.0, factors).value[0]),
            "water": float(design_water(np.array([[1.0, 0.0, 0.0]]), factors).value[0, 0])}


def equilibrium_arguments(options: AnalysisOptions, excavation: Excavation, frame: np.ndarray,
                          volume: float) -> dict:
    """The arguments of ``block_equilibrium`` (OGR-CoreBlock 006) that come from the excavation, for a
    wedge of ``volume`` m³: its design ``weight`` (γ·V by γG,unfavourable / γγ), the design ``seismic``
    coefficient (k by its factor) and its ``seismic_direction`` (None: the direction of movement), and
    ``design_fs``, for the support pressure that brings the wedge to it (RF-16, RF-17, RF-19, RF-24;
    OGR-CoreBlock 009, ``design_weight`` and ``design_seismic``: EN 1997-1:2004, annex A)."""

    factors = design_factors(options)
    load = seismic_load(excavation, frame)
    return {"weight": float(design_weight(rock_weight(excavation, volume), factors).value[0]),
            "seismic": float(design_seismic(load.coefficient, factors).value[0]),
            "seismic_direction": load.direction, "design_fs": options.design_fs}


def design_joints(options: AnalysisOptions, model, params, waviness):
    """The design properties of the joints (OGR-CoreBlock 009, ``design_joint``: c / γc′, tan φ / γφ′ in
    Mohr-Coulomb, and the whole strength divided by γRe, and by the factor of the other models): its
    ``params``, ``waviness`` and ``strength_factor``, per joint, to pass to ``block_equilibrium``
    (RF-24). ``model`` (N,), ``params`` (N, 4) and ``waviness`` (N,) as OGR-CoreBlock 005 takes them."""

    return design_joint(model, params, waviness, design_factors(options))


def design_water_force(options: AnalysisOptions, force) -> np.ndarray:
    """The design force of the water (OGR-CoreBlock 009, ``design_water``: the force times the factor of the water
    pressure), kN (RF-24), of one force (3,) or of N (N, 3), in the shape given. Spec 005 applies it to the water of
    every wedge before its equilibrium (change of 2026-12-17, decision 13)."""

    force = np.asarray(force, dtype=float)
    value = np.asarray(design_water(force.reshape(-1, 3), design_factors(options)).value, dtype=float)
    return value.reshape(force.shape)


# ------------------------------------------------------------ the length, the water and the minimum size (RF-12, RF-13, RF-17, RF-18)


def length_limit(excavation: Excavation, frame: np.ndarray) -> dict:
    """RF-13: the limit of the extent of a wedge along the axis, as ``scale_block`` of OGR-CoreBlock 013
    takes it: ``extent_limit``, the length of the tunnel (NaN, no limit, when it is infinitely long, RF-12)
    and ``direction``, the Z axis. Metres."""

    return {"extent_limit": excavation.length if excavation.length_on else math.nan,
            "direction": np.asarray(frame, dtype=float)[2]}


def water_unit_weight(excavation: Excavation) -> float:
    """RF-17: the unit weight of the water, for the water by elevation or by surface of spec 007
    (``water_table_pressure`` of OGR-CoreBlock 007), kN/m³."""

    return excavation.water_unit_weight


def size_problem(excavation: Excavation, weight: float, apex_angle: float) -> Said | None:
    """RF-18: why a wedge of ``weight`` (kN) and ``apex_angle`` (degrees) is not valid with the minimum
    wedge size, or None: lighter than the minimum weight, or with an apex angle smaller than the
    minimum. On the limit it is valid; with the minimum size off every wedge is."""

    minimum = excavation.minimum_size
    if not minimum.on:
        return None
    if weight < minimum.weight:
        return say("wedge.too_light")
    if apex_angle < minimum.apex_angle:
        return say("wedge.too_sharp")
    return None
