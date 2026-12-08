# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 003, RF-13, RF-16–RF-20, RF-24: what turns the data of the excavation into the arguments of the
calculations of OGR-CoreBlock, proved on synthetic blocks (rule 7: each datum moves a number before
spec 005 applies it to its wedges).

The block that slides is one face of dip α = 30° under a weight W (Hoek and Bray 1981): without seismic
force, FS = (W·cos α·tan φ + c·A) / (W·sin α). Each case is checked against its closed form (spec 003,
«Validación numérica»)."""

from __future__ import annotations

import math

import numpy as np
from ogr_coreblock.design import STANDARDS
from ogr_coreblock.geometry import scale_block
from ogr_coreblock.mechanics import block_equilibrium
from ogr_coreblock.orientation import plane_normal
from ogr_coreblock.water import water_table_pressure

from ogr_infrablock.core.excavation.calculation import (
    design_factors,
    design_joints,
    design_water_force,
    equilibrium_arguments,
    length_limit,
    rock_weight,
    seismic_load,
    size_problem,
    water_unit_weight,
)
from ogr_infrablock.core.excavation.frame import axes
from ogr_infrablock.core.excavation.model import AnalysisOptions, Excavation, MinimumSize, Seismic

ALPHA, PHI, AREA, WEIGHT = 30.0, 30.0, 10.0, 100.0
REL = 1e-9


def _face() -> np.ndarray:
    """The outward normal of the face the block rests on: a plane of dip 30° towards the East."""

    upward = plane_normal(ALPHA, 90.0).vector[0]
    return -upward


def _fs(cohesion: float, coefficient: float = 0.0, direction=None, weight: float = WEIGHT) -> float:
    result = block_equilibrium([[_face()]], [[AREA]], 1, [[cohesion, PHI, 0.0, 0.0]], 0.0, weight,
                               seismic=coefficient, seismic_direction=direction)
    return float(result.fs[0])


def _close(a: float, b: float) -> bool:
    return math.isclose(a, b, rel_tol=REL, abs_tol=0.0)


def _excavation(**seismic) -> Excavation:
    return Excavation(seismic=Seismic(on=True, **seismic))


# ------------------------------------------------------------ T5: the seismic force and the weight (RF-17, RF-19, RF-20)


def test_the_weight_of_the_rock_is_its_unit_weight_by_the_volume():
    assert rock_weight(Excavation(rock_unit_weight=26.5), 3.375) == 26.5 * 3.375
    assert rock_weight(Excavation(), 2.0) != rock_weight(Excavation(rock_unit_weight=20.0), 2.0)


def test_a_vertical_seismic_force_given_in_each_of_the_four_ways_gives_the_analytic_fs():
    k, p = 0.2, 15.0
    frame = axes(45.0, p)
    down = {
        "local": _excavation(direction="local", local=(0.0, -k * math.cos(math.radians(p)), -k * math.sin(math.radians(p)))),
        "north_east_down": _excavation(direction="north_east_down", north_east_down=(0.0, 0.0, k)),
        "trend_plunge": _excavation(direction="trend_plunge", coefficient=k, trend=123.0, plunge=90.0),
    }
    a = math.radians(ALPHA)
    friction, driving = WEIGHT * math.cos(a) * math.tan(math.radians(PHI)), WEIGHT * math.sin(a)
    for name, excavation in down.items():
        load = seismic_load(excavation, frame)
        assert _close(load.coefficient, k), name
        assert np.allclose(load.direction, [0.0, 0.0, -1.0], rtol=0, atol=1e-12), name
        # without cohesion the seismic force is a weight (1 + k)·W: the FS does not change
        assert _close(_fs(0.0, load.coefficient, load.direction), _fs(0.0)), name
        # with cohesion: FS = (R_φ·(1 + k) + c·A) / (D·(1 + k))
        expected = (friction * (1 + k) + 10.0 * AREA) / (driving * (1 + k))
        assert _close(_fs(10.0, load.coefficient, load.direction), expected), name


def test_the_sliding_direction_leaves_the_direction_to_the_equilibrium():
    load = seismic_load(_excavation(direction="sliding", coefficient=0.2), axes(0.0, 0.0))
    assert load.coefficient == 0.2 and load.direction is None
    a = math.radians(ALPHA)
    expected = (WEIGHT * math.cos(a) * math.tan(math.radians(PHI)) + 10.0 * AREA) / (WEIGHT * math.sin(a) + 0.2 * WEIGHT)
    assert _close(_fs(10.0, load.coefficient, load.direction), expected)


def test_three_coefficients_are_added_as_vectors():
    frame = axes(0.0, 0.0)  # X East, Y up, Z South
    load = seismic_load(_excavation(direction="local", local=(0.3, 0.0, -0.4)), frame)
    assert _close(load.coefficient, 0.5) and np.allclose(load.direction, [0.6, 0.8, 0.0], atol=1e-12)
    load = seismic_load(_excavation(direction="north_east_down", north_east_down=(0.3, -0.4, 0.0)), frame)
    assert _close(load.coefficient, 0.5) and np.allclose(load.direction, [-0.8, 0.6, 0.0], atol=1e-12)


def test_a_seismic_force_off_or_null_is_none():
    frame = axes(0.0, 0.0)
    for excavation in (Excavation(seismic=Seismic(on=False, coefficient=0.3)), _excavation(coefficient=0.0),
                       _excavation(direction="local"), _excavation(direction="north_east_down")):
        load = seismic_load(excavation, frame)
        assert load.coefficient == 0.0 and load.direction is None
    assert _close(_fs(10.0, 0.0, None), _fs(10.0))


# ------------------------------------------------------------ T6: the design standard and the design FS (RF-16, RF-23, RF-24)


def _designed_fs(options: AnalysisOptions, cohesion: float) -> float:
    """The FS of the block with the design values of ``options`` (spec 009 of OGR-CoreBlock)."""

    arguments = equilibrium_arguments(options, Excavation(), axes(0.0, 0.0), WEIGHT / 27.0)
    joints = design_joints(options, [1], [[cohesion, PHI, 0.0, 0.0]], [0.0])
    result = block_equilibrium([[_face()]], [[AREA]], 1, joints.params, joints.waviness, arguments["weight"],
                               seismic=arguments["seismic"], seismic_direction=arguments["seismic_direction"],
                               strength_factor=joints.strength_factor)
    return float(result.fs[0])


def test_the_design_standard_gives_the_fs_of_en_1997_1():
    a, c = math.radians(ALPHA), 10.0
    tan_phi = math.tan(math.radians(PHI))
    plain = (WEIGHT * math.cos(a) * tan_phi + c * AREA) / (WEIGHT * math.sin(a))
    assert _close(_designed_fs(AnalysisOptions(), c), plain)
    # DA1-C2 (A2 + M2 + R1): γc′ = γφ′ = 1.25 on c′ and tan φ′, the weight ×1
    da1c2 = AnalysisOptions(standard=STANDARDS["eurocode_7_da1_c2"])
    assert _close(_designed_fs(da1c2, c), (WEIGHT * math.cos(a) * tan_phi / 1.25 + c * AREA / 1.25) / (WEIGHT * math.sin(a)))
    # DA2 (A1 + M1 + R2): the weight ×1.35 (γG) and the whole strength ÷1.1 (γRe)
    da2 = AnalysisOptions(standard=STANDARDS["eurocode_7_da2"])
    w = 1.35 * WEIGHT
    assert _close(_designed_fs(da2, c), (w * math.cos(a) * tan_phi + c * AREA) / 1.1 / (w * math.sin(a)))


def test_the_seismic_coefficient_and_the_water_take_their_factors():
    mine = STANDARDS["none"].derive("Mine", seismic_coefficient=1.5, water_pressure=1.2)
    options = AnalysisOptions(standard=mine, standards=(mine,))
    excavation = _excavation(direction="sliding", coefficient=0.2)
    arguments = equilibrium_arguments(options, excavation, axes(0.0, 0.0), 1.0)
    assert _close(arguments["seismic"], 0.3) and arguments["seismic_direction"] is None
    assert _close(equilibrium_arguments(AnalysisOptions(), excavation, axes(0.0, 0.0), 1.0)["seismic"], 0.2)
    assert np.allclose(design_water_force(options, [10.0, 0.0, -5.0]), [12.0, 0.0, -6.0], rtol=1e-12)
    assert np.allclose(design_water_force(AnalysisOptions(), [10.0, 0.0, -5.0]), [10.0, 0.0, -5.0], rtol=0)
    assert design_factors(options)[12] == 1.5


def test_the_required_pressure_brings_the_fs_to_the_design_fs():
    a, tan_phi, exposed_area = math.radians(ALPHA), math.tan(math.radians(PHI)), 4.0
    up = -_face()
    for design_fs in (1.5, 2.0):
        arguments = equilibrium_arguments(AnalysisOptions(design_fs=design_fs), Excavation(), axes(0.0, 0.0),
                                          WEIGHT / 27.0)
        assert arguments["design_fs"] == design_fs
        result = block_equilibrium([[_face()]], [[AREA]], 1, [[0.0, PHI, 0.0, 0.0]], 0.0, arguments["weight"],
                                   exposed=[exposed_area * up], design_fs=arguments["design_fs"])
        # a pressure normal to the free face adds p·A to the normal force: (W cos α + p A) tan φ = FSd W sin α
        expected = (design_fs * WEIGHT * math.sin(a) / tan_phi - WEIGHT * math.cos(a)) / exposed_area
        assert _close(float(result.required_pressure[0]), expected), design_fs


# ------------------------------------------------------------ T7: the length, the water and the minimum size (RF-12, RF-13, RF-17, RF-18)


def _corner_block():
    """The tetrahedron x, y, z ≥ 0, x + y + z ≤ 3, with its three faces through the origin: scaled
    about the origin it is a homothety (OGR-CoreBlock 013)."""

    normals = [[-1.0, 0.0, 0.0], [0.0, -1.0, 0.0], [0.0, 0.0, -1.0], [1.0, 1.0, 1.0]]
    return normals, [0.0, 0.0, 0.0, 3.0]


def test_a_finite_length_limits_the_extent_along_the_axis():
    normals, ds = _corner_block()
    frame = axes(0.0, 0.0)  # Z is South: the extent of the block along it is 3 m
    limits = length_limit(Excavation(length_on=True, length=2.0), frame)
    assert np.allclose(limits["direction"], frame[2], atol=0)
    scaled = scale_block(normals, ds, [0.0, 0.0, 0.0], extent_limit=limits["extent_limit"],
                         direction=limits["direction"])
    assert _close(float(scaled.factor[0]), 2.0 / 3.0) and _close(float(scaled.extent[0]), 2.0)
    free = length_limit(Excavation(length=2.0), frame)  # unticked: the tunnel is infinitely long
    assert math.isnan(free["extent_limit"])
    assert float(scale_block(normals, ds, [0.0, 0.0, 0.0], extent_limit=free["extent_limit"],
                             direction=free["direction"]).factor[0]) == 1.0


def test_the_unit_weight_of_the_water_gives_the_hydrostatic_pressure():
    for gamma in (9.81, 10.0):
        unit_weight = water_unit_weight(Excavation(water_unit_weight=gamma))
        pressure = water_table_pressure([[1.0, 2.0, -3.0]], 2.0, 1.0, unit_weight).pressure[0]
        assert math.isclose(float(np.ravel(pressure)[0]), gamma * 5.0, rel_tol=1e-12)


def test_the_minimum_size_says_which_limit_a_wedge_does_not_pass():
    size = Excavation(minimum_size=MinimumSize(on=True, weight=1.0, apex_angle=10.0))
    assert size_problem(size, 0.5, 45.0).code == "wedge.too_light"
    assert size_problem(size, 2.0, 5.0).code == "wedge.too_sharp"
    assert size_problem(size, 1.0, 10.0) is None  # on the limit it passes: only «less than» is refused
    assert size_problem(Excavation(minimum_size=MinimumSize(on=False, weight=1.0, apex_angle=10.0)), 0.5, 5.0) is None
    assert size_problem(Excavation(minimum_size=MinimumSize(on=True, weight=0.0, apex_angle=0.0)), 1e-9, 0.0) is None
