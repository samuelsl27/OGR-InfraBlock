# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The normal forces and the failure of a wedge with a passive support (spec 005, RF-10, RF-11, RF-15, decision 26).

The tutorial of joint combinations of the reference program with its support pressure, 0.047 MPa, passive on the whole
perimeter: the factor of safety, the forces and the mode of every perimeter wedge of its ten combinations, against its
batch results; and closed forms of the falling factor of safety of its theory manual (§6.2)."""

from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
from _reference import COMBINATIONS_WEDGES
from _wedge_projects import combinations_tutorial
from ogr_coreblock.geometry import block
from ogr_coreblock.mechanics import FailureMode, FsDefinition, block_equilibrium
from test_wedges_reference04 import MODES, TINY

from ogr_infrablock.core.excavation.frame import axes
from ogr_infrablock.core.stress.sampling import FaceSamples
from ogr_infrablock.core.support.model import Orientation, Pressure, SpotBolt, Support
from ogr_infrablock.core.wedges.compute import _failure_of, compute_wedges, perimeter_shapes
from ogr_infrablock.core.wedges.options import WedgeFilter
from ogr_infrablock.core.wedges.stress import stressed_equilibrium

#: the pressure of the tutorial (kPa) and its forces, which the batch results give in MN
PRESSURE = 47.0
MEGA = 1000.0
#: decision 26: the supported and the falling factors of safety are the same number, 34.21079. The reference takes the
#: sliding here and the falling in ((2, 4, 5), 2), the same case: the rounding decides there, and here it falls in both
TIED = {((2, 3, 5), 4)}
#: the normal forces (MN) the reference gives where the supported equilibrium has a negative one
NORMALS = {((1, 3, 4), 6): (0.0, 0.33910289122294923, 0.0), ((1, 4, 5), 7): (0.0, 0.0, 7.663455758251999),
           ((2, 4, 5), 3): (0.0, 0.0, 0.028933665141459345), ((2, 4, 5), 2): (0.0, 0.0, 0.0),
           ((2, 3, 5), 4): (0.0, 0.0, 0.0)}


def _tutorial(combination, active=False, **support):
    pressure = Pressure(PRESSURE, active=active, whole=True)
    return combinations_tutorial(combination).with_section("support", Support(pressures=(pressure,), **support))


def test_decision26_the_supported_wedges_of_the_ten_combinations_are_those_of_the_reference():
    checked = 0
    for combination, reference in COMBINATIONS_WEDGES.items():
        for wedge in compute_wedges(_tutorial(combination)).wedges:
            what = (combination, wedge.number)
            if wedge.kind != "perimeter" or what in TINY:
                continue
            ref = reference[wedge.number]
            checked += 1
            assert all(j.normal_force >= 0.0 for j in wedge.joints), what
            if math.isinf(ref["fs"]):
                assert math.isinf(wedge.fs), what
                continue
            assert math.isclose(wedge.fs, ref["fs"], rel_tol=1e-6), (what, wedge.fs, ref["fs"])
            if what in TIED:
                assert wedge.mode == FailureMode.FALLS and ref["mode"] == "Sliding on J1", what
                continue
            assert wedge.data()["mode"] == MODES[ref["mode"]], what
            for value, key in ((wedge.driving_force, "driving"), (wedge.resisting_force, "resisting"),
                               (wedge.shear_force, "shear")):
                assert math.isclose(value / MEGA, ref[key], rel_tol=1e-6, abs_tol=1e-12), (what, key, value, ref[key])
    assert checked > 50


def test_decision26_a_joint_the_support_parts_has_no_normal_force():
    for (combination, number), expected in NORMALS.items():
        wedge = compute_wedges(_tutorial(combination)).wedge(number)
        for joint, normal in zip(wedge.joints, expected):
            assert math.isclose(joint.normal_force / MEGA, normal, rel_tol=1e-6, abs_tol=1e-12), (combination, number)
            assert normal > 0.0 or joint.shear_strength == 0.0


def test_decision26_a_wedge_with_the_falling_factor_of_safety_falls_along_its_active_force():
    for combination, number in (((2, 4, 5), 2), ((2, 3, 5), 4)):
        project = _tutorial(combination)
        wedge = compute_wedges(project).wedge(number)
        shape = next(s for s in perimeter_shapes(project) if s.number == number)
        assert wedge.mode == FailureMode.FALLS and wedge.sliding_joints == () and wedge.shear_force == 0.0
        assert np.allclose(wedge.direction, (0.0, 0.0, -1.0), atol=1e-12) and abs(wedge.plunge - 90.0) < 1e-9
        # §6.2 of the manual: (−P·ŝ₀) / |A|, the pressure on the exposed face against the weight
        lift = -PRESSURE * float(shape.size.exposed[2])
        assert math.isclose(wedge.driving_force, wedge.weight, rel_tol=1e-9)
        assert math.isclose(wedge.resisting_force, lift, rel_tol=1e-9)
        assert math.isclose(wedge.fs, lift / wedge.weight, rel_tol=1e-9)
        # the filter of modes (spec 010) takes it as a wedge that falls
        modes = WedgeFilter()
        off = replace(modes, modes_on=True, modes={**modes.modes, "falling": False})
        assert not compute_wedges(project.with_section("filter", off)).wedge(number).valid


def test_decision26_an_active_pressure_enters_the_movement_and_parts_no_joint():
    for combination in ((1, 3, 4), (1, 4, 5), (2, 4, 5), (2, 3, 5)):
        for wedge in compute_wedges(_tutorial(combination, active=True)).wedges:
            for joint in wedge.joints:
                assert not wedge.valid or joint.normal_force >= 0.0, (combination, wedge.number)
                if wedge.valid and joint.number in wedge.sliding_joints:
                    assert joint.normal_force > 0.0, (combination, wedge.number)


def test_decision26_the_force_of_a_bolt_is_still_that_of_the_sliding_of_the_active_forces():
    # a vertical bolt through a wedge that slides at 45° without support: its efficiency is that of that movement
    combination, number = (2, 3, 5), 4
    project = _tutorial(combination)
    shape = next(s for s in perimeter_shapes(project) if s.number == number)
    solid = block(shape.solid.normals[None], shape.solid.ds[None], shape.solid.layout)
    local = solid.vertices[0][~np.isnan(solid.vertices[0]).any(axis=-1)] @ axes(60.0, 0.0).T
    x, _, z = local.mean(axis=0)
    vertices = np.asarray(project.section("section").vertices)
    head = _above(vertices, float(x))
    bolt = SpotBolt(length=5.0, orientation=Orientation("angle_x", angle=90.0), offset=float(z), point=(float(x), head))
    result = compute_wedges(_tutorial(combination, spot_bolts=(bolt,)))
    wedge = result.wedge(number)
    found = [b for b in result.bolts if b["wedge"] == number]
    assert len(found) == 1 and wedge.mode == FailureMode.FALLS
    assert abs(found[0]["efficiency"] - math.sqrt(0.5)) < 1e-6
    held = found[0]["force"] - PRESSURE * float(shape.size.exposed[2])
    assert math.isclose(wedge.fs, held / wedge.weight, rel_tol=1e-9)


def _above(vertices, x: float) -> float:
    """The highest y of the outline at ``x``."""

    out = []
    for a, b in zip(vertices, np.roll(vertices, -1, axis=0)):
        if min(a[0], b[0]) <= x <= max(a[0], b[0]) and a[0] != b[0]:
            out.append(float(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])))
    return max(out)


def _inclined(passive, weight=100.0, active=(0.0, 0.0, 0.0), cohesion=0.0):
    """A block on a plane of 45° towards +x, the other two faces behind it, of 1 m² each and φ 30°."""

    s = math.sqrt(0.5)
    outward = [[-s, 0.0, -s], [-0.2, 1.0, 0.3], [-0.2, -1.0, 0.3]]
    return block_equilibrium([outward], 1.0, 1, [cohesion, 30.0, 0.0, 0.0], 0.0, [weight], [active], [passive])


def test_decision26_the_failure_follows_the_factor_of_safety_that_governs():
    # lifted off the plane: 150 upwards, 60 away from it. Falling: 150/100; along the plane: (150 − 60)/100
    parted = _inclined((60.0, 0.0, 150.0))
    assert parted.governing[0] == FsDefinition.FALLING and math.isclose(parted.fs[0], 1.5, rel_tol=1e-12)
    assert parted.mode[0] == FailureMode.SLIDING_ONE
    failure = _failure_of(parted)
    assert failure["mode"][0] == FailureMode.FALLS and tuple(failure["faces"][0]) == (-1, -1)
    assert np.allclose(failure["direction"][0], (0.0, 0.0, -1.0)) and math.isclose(failure["plunge"][0], 90.0)
    # pushed against the plane: (150 + 60)/100 and its friction, more than the falling one: it slides
    held = _inclined((-60.0, 0.0, 150.0))
    assert held.governing[0] == FsDefinition.SUPPORTED and _failure_of(held)["mode"][0] == FailureMode.SLIDING_ONE
    # without support and without strength every factor is 0: it slides, pressed against the plane
    s = math.sqrt(0.5)
    smooth = block_equilibrium([[[-s, 0.0, -s], [-0.2, 1.0, 0.3], [-0.2, -1.0, 0.3]]], 1.0, 1, [0.0, 0.0, 0.0, 0.0],
                               0.0, [100.0])
    assert smooth.fs[0] == 0.0 and _failure_of(smooth)["mode"][0] == FailureMode.SLIDING_ONE


def test_decision26_a_result_kept_before_the_change_is_out_of_date():
    from ogr_infrablock.core.section.model import SECTION, WEDGE_FAILURE

    project = combinations_tutorial()
    assert SECTION.fingerprint_data(project.section("section"))["wedge_failure"] == WEDGE_FAILURE == 1


def test_decision26_with_the_field_stress_the_failure_is_that_of_the_factor_given():
    # the same block with the joints of 1 m² in a field that is null: 150/100 falling, (150 − 60)/100 along the plane
    s = math.sqrt(0.5)
    outward = np.array([[[-s, 0.0, -s], [-0.2, 1.0, 0.3], [-0.2, -1.0, 0.3]]])
    samples = FaceSamples(np.zeros((3, 3, 3)), np.zeros((3, 3)), np.ones(3), np.arange(3))

    def run(passive):
        return stressed_equilibrium(outward, np.ones((1, 3)), [samples], [np.zeros((3, 3, 3))], np.ones(3, dtype=int),
                                    np.tile([0.0, 30.0, 0.0, 0.0], (3, 1)), np.zeros(3), np.ones(3), np.array([100.0]),
                                    np.zeros((1, 3)), passive=np.array([passive]))

    parted, held = run((60.0, 0.0, 150.0)), run((-60.0, 0.0, 150.0))
    assert math.isclose(parted.fs[0], 1.5, rel_tol=1e-12) and parted.mode[0] == FailureMode.SLIDING_ONE
    failure = _failure_of(parted)
    assert failure["mode"][0] == FailureMode.FALLS and np.allclose(failure["direction"][0], (0.0, 0.0, -1.0))
    assert math.isclose(held.fs[0], 2.1, rel_tol=1e-12) and _failure_of(held)["mode"][0] == FailureMode.SLIDING_ONE
