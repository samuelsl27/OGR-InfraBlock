# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 010, RF-2, RF-6 to RF-8, RF-16: the scaling of the wedges, against the homothety (a closed solution), the
current values of the quick-start tutorial of the reference program (capture 084) and its tutorial of the scaling of
wedges (its example file, its pictures and the current values of its dialog; decisions 4 to 8 and 25)."""

from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
from _reference import (
    MANUAL_SUPPORT_JOINTS,
    MANUAL_SUPPORT_SECTION,
    QUICK_START_CURRENT,
    SCALING_TUTORIAL_FLOOR,
    SCALING_TUTORIAL_GOVERNS,
    SCALING_TUTORIAL_STEPS,
)
from _wedge_projects import MEGA, joint_property, project_with, quick_start, scaling_tutorial, with_boundaries

from ogr_infrablock.core.excavation.frame import axes
from ogr_infrablock.core.excavation.model import MinimumSize, axis_of
from ogr_infrablock.core.joints.calculation import wedge_joints
from ogr_infrablock.core.joints.model import Continuity
from ogr_infrablock.core.section.boundaries import Surface
from ogr_infrablock.core.support.model import Pattern, Support
from ogr_infrablock.core.wedges import perimeter, scaling
from ogr_infrablock.core.wedges.compute import _perimeter_shapes, _sizes, compute_wedges, scale_context
from ogr_infrablock.core.wedges.options import Limit, ScaleLimits, Scaling
from ogr_infrablock.core.wedges.solid import measures, perimeter_solid

#: the roof wedge of the square tunnel of the theory manual, on its flat roof
ROOF = 4


def _manual(**changes):
    project = project_with(MANUAL_SUPPORT_SECTION, [(d, dd, "p1") for d, dd in MANUAL_SUPPORT_JOINTS])
    return project.with_section("scaling", Scaling(ScaleLimits(**changes))) if changes else project


def _scaled(project, **everyone):
    return project.with_section("scaling", Scaling(ScaleLimits(**everyone)))


def _wedges(project) -> dict:
    return {w.number: w for w in compute_wedges(project).wedges}


# ------------------------------------------------------------ T2: the limits of a wedge (RF-2, RF-6)


def test_rf6_a_wedge_takes_the_smallest_of_all_its_limits_in_the_order_of_the_ties():
    project = quick_start()
    joints = project.section("joints")
    rough = replace(joints.properties[0], continuity=Continuity("trace_length", 6.0))
    smooth = replace(joints.properties[1], continuity=Continuity("persistence", 9.0))
    project = project.with_section("joints", replace(joints, properties=(rough, smooth)))
    everyone = ScaleLimits(trace=(Limit(True, 8.0), Limit(False, 1.0), Limit()), volume=Limit(True, 20.0),
                           z_length=Limit(True, 12.0))
    own = {8: ScaleLimits(trace=(Limit(True, 5.0), Limit(), Limit()), volume=Limit(True, 30.0))}
    project = project.with_section("scaling", Scaling(everyone, own))
    project = project.with_section("excavation", replace(project.section("excavation"), length_on=True, length=11.0))
    context = scale_context(project)
    found = [(c.parameter, c.joint, c.limit) for c in context.candidates(8, "perimeter")]
    # J1 rough: min(8, own 5, continuity 6); J2 and J3 smooth: persistence 9; the volume, min(20, 30); a length and
    # the tunnel's, last
    assert found == [("trace_length", 0, 5.0), ("persistence", 1, 9.0), ("persistence", 2, 9.0), ("volume", None, 20.0),
                     ("z_length", None, 12.0), ("tunnel_length", None, 11.0)]
    other = [(c.parameter, c.joint, c.limit) for c in context.candidates(3, "perimeter")]
    assert other[0] == ("trace_length", 0, 6.0) and ("volume", None, 20.0) in other
    # an end wedge has no length along the axis: neither the limit of z nor the tunnel act on it
    end = [c.parameter for c in context.candidates(9, "end")]
    assert "z_length" not in end and "tunnel_length" not in end


def test_rf6_a_wedge_within_its_limits_and_a_project_without_limits_are_not_scaled():
    whole = _wedges(_manual())
    loose = _wedges(_manual(volume=Limit(True, 1e6), trace=(Limit(True, 1e3), Limit(), Limit())))
    for number, wedge in whole.items():
        assert loose[number].scale_factor == 1.0 and loose[number].scaled_by is None
        assert loose[number].volume == wedge.volume
    assert all(w.scale_factor == 1.0 and w.scaled_by is None for w in whole.values())


# ------------------------------------------------------------ T2: a homothetic wedge (RF-7, RF-8; closed solution)


def test_rf8_a_wedge_on_a_flat_face_halved_by_a_trace_is_the_homothety_of_ratio_one_half():
    whole = _wedges(_manual())[ROOF]
    assert len(whole.outline) == 3  # on the flat roof only
    half = _wedges(_manual(trace=(Limit(True, whole.joints[0].trace / 2.0), Limit(), Limit())))[ROOF]
    assert abs(half.scale_factor - 0.5) < 1e-12
    assert half.scaled_by == {"parameter": "trace_length", "joint": 1}
    for k in range(3):
        assert math.isclose(half.joints[k].trace, whole.joints[k].trace / 2.0, rel_tol=1e-12)
        assert math.isclose(half.joints[k].persistence, whole.joints[k].persistence / 2.0, rel_tol=1e-12)
        assert math.isclose(half.joints[k].area, whole.joints[k].area / 4.0, rel_tol=1e-12)
    assert math.isclose(half.apex_height, whole.apex_height / 2.0, rel_tol=1e-12)
    assert math.isclose(half.exposed_area, whole.exposed_area / 4.0, rel_tol=1e-12)
    assert math.isclose(half.volume, whole.volume / 8.0, rel_tol=1e-12)
    assert math.isclose(half.weight, whole.weight / 8.0, rel_tol=1e-12)
    assert math.isclose(half.z_length, whole.z_length / 2.0, rel_tol=1e-12)


def test_rf7_a_wedge_on_a_flat_face_is_centred_on_it():
    whole = _wedges(_manual())[ROOF]
    half = _wedges(_manual(volume=Limit(True, whole.volume / 8.0)))[ROOF]
    assert abs(half.scale_factor - 0.5) < 1e-12 and half.scaled_by == {"parameter": "volume", "joint": None}
    # the middle of its face stays where it was: the face is halved about its middle
    a, b = np.array(whole.outline[1]), np.array(whole.outline[2])
    a2, b2 = np.array(half.outline[1]), np.array(half.outline[2])
    assert np.allclose(0.5 * (a + b), 0.5 * (a2 + b2), atol=1e-12)
    assert math.isclose(float(np.linalg.norm(b2 - a2)), 0.5 * float(np.linalg.norm(b - a)), rel_tol=1e-12)


def test_rf8_each_measure_governs_when_it_is_the_tightest_in_a_homothety():
    whole = _wedges(_manual())[ROOF]
    cases = {"persistence": ScaleLimits(persistence=(Limit(), Limit(True, whole.joints[1].persistence / 2), Limit())),
             "weight": ScaleLimits(weight=Limit(True, whole.weight / 8.0)),
             "exposed_area": ScaleLimits(exposed_area=Limit(True, whole.exposed_area / 4.0)),
             "apex_height": ScaleLimits(apex_height=Limit(True, whole.apex_height / 2.0)),
             "z_length": ScaleLimits(z_length=Limit(True, whole.z_length / 2.0))}
    for parameter, limits in cases.items():
        wedge = _wedges(_manual().with_section("scaling", Scaling(limits)))[ROOF]
        assert abs(wedge.scale_factor - 0.5) < 1e-9, parameter
        assert wedge.scaled_by["parameter"] == parameter, (parameter, wedge.scaled_by)
    joint = _wedges(_manual().with_section("scaling", Scaling(cases["persistence"])))[ROOF].scaled_by["joint"]
    assert joint == 2
    # the length of the tunnel, ticked, scales a long wedge with its own name
    project = _manual().with_section("excavation", replace(_manual().section("excavation"), length_on=True,
                                                           length=whole.z_length / 2.0))
    wedge = _wedges(project)[ROOF]
    assert abs(wedge.scale_factor - 0.5) < 1e-9 and wedge.scaled_by == {"parameter": "tunnel_length", "joint": None}


def test_rf8_an_end_wedge_is_scaled_about_the_middle_of_its_face():
    whole = _wedges(_manual())
    ends = [n for n, w in whole.items() if w.kind == "end"]
    assert ends
    for number in ends:
        before = whole[number]
        limits = {number: ScaleLimits(trace=(Limit(True, before.joints[0].trace / 2.0), Limit(), Limit()))}
        after = _wedges(_manual().with_section("scaling", Scaling(wedges=limits)))[number]
        assert abs(after.scale_factor - 0.5) < 1e-12 and after.scaled_by == {"parameter": "trace_length", "joint": 1}
        assert math.isclose(after.volume, before.volume / 8.0, rel_tol=1e-12)
        assert math.isclose(after.apex_height, before.apex_height / 2.0, rel_tol=1e-12)
        assert math.isclose(after.exposed_area, before.exposed_area / 4.0, rel_tol=1e-12)
        middle = np.mean(np.array(before.outline), axis=0)
        assert np.allclose(np.mean(np.array(after.outline), axis=0), middle, atol=1e-12)


def test_rf6_the_continuity_of_a_joint_scales_every_wedge_and_the_tunnel_length_only_the_long_ones():
    project = _manual()
    whole = _wedges(project)
    joints = project.section("joints")
    prop = replace(joints.properties[0], continuity=Continuity("persistence", 1.0))
    limited = _wedges(project.with_section("joints", replace(joints, properties=(prop,))))
    for number, wedge in limited.items():
        if max(j.persistence for j in whole[number].joints) > 1.0:
            assert wedge.scale_factor < 1.0 and wedge.scaled_by["parameter"] == "persistence"
            assert max(j.persistence for j in wedge.joints) <= 1.0 + 1e-9
    # the quick-start tutorial: z-lengths 9.65, 12.27, 15.73 and 10.10 m; a tunnel of 11 m scales the two longest
    project = quick_start()
    whole = _wedges(project)
    excavation = replace(project.section("excavation"), length_on=True, length=11.0)
    by_length = _wedges(project.with_section("excavation", excavation))
    for number, wedge in by_length.items():
        assert (wedge.scale_factor < 1.0) == (whole[number].z_length > 11.0), number
        assert wedge.z_length <= 11.0 + 1e-8, number
    assert {n for n, w in by_length.items() if w.scaled_by} == {3, 6}
    # unticked, the length does nothing (spec 003, RF-12)
    off = _wedges(project.with_section("excavation", replace(excavation, length_on=False)))
    assert all(w.scale_factor == 1.0 for w in off.values())


def test_rf7_the_fs_of_a_frictional_wedge_does_not_change_and_with_cohesion_it_rises():
    whole = _wedges(_manual())[ROOF]
    half = _wedges(_manual(volume=Limit(True, whole.volume / 8.0)))[ROOF]
    assert math.isclose(half.fs, whole.fs, rel_tol=1e-9)  # φ 35°, no cohesion
    cohesive = project_with(MANUAL_SUPPORT_SECTION, [(d, dd, "c") for d, dd in MANUAL_SUPPORT_JOINTS],
                            properties=(joint_property("c", 20.0, 35.0),))
    big = _wedges(cohesive)[ROOF]
    small = _wedges(_scaled(cohesive, volume=Limit(True, big.volume / 8.0)))[ROOF]
    assert small.fs > big.fs * 1.2, (small.fs, big.fs)


def test_rf16_the_minimum_size_is_applied_after_the_scaling():
    project = _manual()
    whole = _wedges(project)[ROOF]
    minimum = MinimumSize(True, whole.weight / 4.0, 0.0)
    project = project.with_section("excavation", replace(project.section("excavation"), minimum_size=minimum))
    assert _wedges(project)[ROOF].valid
    small = _wedges(_scaled(project, volume=Limit(True, whole.volume / 8.0)))[ROOF]
    assert not small.valid and small.reason.code == "wedge.too_light"


# ------------------------------------------------------------ T3: a wedge on a curved face (RF-6, RF-7)


def _curved_roof(limits: ScaleLimits):
    """The roof wedge [8] of the tutorial of scaling (an arched roof of 11 segments) and its search."""

    project = scaling_tutorial().with_section("scaling", Scaling(limits))
    frame = axes(*axis_of(project))
    joints = wedge_joints(project)
    section = np.asarray(project.section("section").vertices, dtype=float)
    shape = perimeter.pyramid(joints.normals, 7)
    cone = perimeter.plane_cone(shape, frame)
    where = perimeter.region(section, cone)
    solid = perimeter_solid(where, shape, frame, joints.numbers)
    size = measures(solid, frame)
    context = scale_context(project)
    candidates = context.candidates(8, "perimeter")
    sizes = _sizes(size, perimeter.apex_height(section, where.apex), context.unit_weight, size.z_length)
    found = scaling.scale_perimeter(where, shape, cone, solid, frame, section, candidates, sizes, context.unit_weight)
    return found, where, size, frame, shape, joints, section


def test_rf6_a_curved_wedge_fits_its_limit_and_is_inside_the_largest():
    found, where, size, frame, shape, joints, section = _curved_roof(ScaleLimits(trace=(Limit(), Limit(),
                                                                                        Limit(True, 3.0))))
    assert len(where.outline) > 3 and found is not None and 0.0 < found.factor < 1.0
    assert found.parameter == "trace_length" and found.joint == 2
    scaled = measures(perimeter_solid(found.region, shape, frame, joints.numbers), frame)
    assert abs(scaled.trace[2] - 3.0) < 1e-8  # on its limit
    assert scaled.volume < size.volume
    # its region is inside that of the largest wedge
    from matplotlib.path import Path as Polygon

    largest = Polygon(np.array(where.outline))
    assert all(largest.contains_point(p, radius=1e-7) or largest.contains_point(p, radius=-1e-7)
               for p in found.region.outline)


def test_rf7_a_curved_wedge_takes_the_place_of_largest_volume():
    found, where, *_ = _curved_roof(ScaleLimits(trace=(Limit(), Limit(), Limit(True, 3.0))))
    project = scaling_tutorial().with_section("scaling", Scaling(ScaleLimits(trace=(Limit(), Limit(),
                                                                                    Limit(True, 3.0)))))
    frame = axes(*axis_of(project))
    joints = wedge_joints(project)
    shape = perimeter.pyramid(joints.normals, 7)
    chosen = measures(perimeter_solid(found.region, shape, frame, joints.numbers), frame).volume
    # every other place along the face gives a smaller wedge for the same limit
    section = np.asarray(project.section("section").vertices, dtype=float)
    solid = perimeter_solid(where, shape, frame, joints.numbers)
    context = scale_context(project)
    search = scaling._Curved(where, shape, solid, frame, section, context.candidates(8, "perimeter"),
                             context.unit_weight)
    u = np.linspace(0.0, 1.0, 41)
    low, volume, *_ = search.solve(u, np.full(len(u), -1.0), np.zeros(len(u)), np.full(len(u), 1.0),
                                   np.full(len(u), 1e9), 1e-9, prune=False)
    assert chosen >= volume.max() * (1.0 - 2e-3), (chosen, volume.max())


def test_rf7_with_a_volume_limit_every_place_ties_and_the_wedge_is_centred_on_its_face():
    found, where, *_ = _curved_roof(ScaleLimits(volume=Limit(True, 5.0)))
    assert found.parameter == "volume"
    # its apex is on the line from the apex of the largest wedge to the middle of its face
    face = scaling._Face(where.outline)
    middle = face.at(np.array([0.5]))[0]
    p, q = np.array(where.apex), np.array(found.region.apex)
    along = (q - middle) @ (p - middle) / ((p - middle) @ (p - middle))
    assert np.allclose(middle + along * (p - middle), q, atol=1e-9)
    assert abs(along - found.factor) < 1e-9


def test_decision_7_the_region_of_a_scaled_wedge_rebuilds_the_wedge_the_search_measured():
    for number in (1, 4, 5, 8):
        project = scaling_tutorial(2)
        frame = axes(*axis_of(project))
        joints = wedge_joints(project)
        section = np.asarray(project.section("section").vertices, dtype=float)
        shapes, _, _ = _perimeter_shapes(section, frame, joints.normals, joints.numbers, (), scale_context(project))
        shape = next(s for s in shapes if s.number == number)
        assert shape.scale_factor < 1.0
        assert abs(shape.size.trace[2] - 3.0) < 1e-8 or shape.scaled_by["parameter"] != "trace_length", number


# ------------------------------------------------------------ T4: the references (RF-5, RF-8; RNF)


def test_rnf_the_current_values_of_the_quick_start_tutorial_are_those_of_its_dialog():
    wedges = compute_wedges(quick_start()).wedges
    for k in range(3):
        assert math.isclose(max(w.joints[k].trace for w in wedges), QUICK_START_CURRENT["trace"][k], rel_tol=1e-5)
        # the largest persistence of J1 is that of an end wedge, whose triangle the reference finds up to 1e-3
        # smaller (spec 005, decision 6): 14.2465 here
        tolerance = 1e-4 if k == 0 else 1e-5
        assert math.isclose(max(w.joints[k].persistence for w in wedges), QUICK_START_CURRENT["persistence"][k],
                            rel_tol=tolerance)
    for key in ("volume", "exposed_area", "apex_height", "z_length"):
        assert math.isclose(max(getattr(w, key) for w in wedges), QUICK_START_CURRENT[key], rel_tol=1e-5), key
    assert math.isclose(max(w.weight for w in wedges) / MEGA, QUICK_START_CURRENT["weight"], rel_tol=1e-5)


def _governs(wedge) -> tuple | None:
    return None if wedge.scaled_by is None else (wedge.scaled_by["parameter"], wedge.scaled_by["joint"])


def test_rnf_the_tutorial_of_scaling_step_by_step_scaled_by_weights_and_factors_of_safety():
    for step, expected in SCALING_TUTORIAL_STEPS.items():
        wedges = _wedges(scaling_tutorial(step))
        for number, (weight, fs, governs) in expected.items():
            wedge = wedges[number]
            # the reference stops at 1 % of the volume above the limit (decision 6) and gives three decimals
            assert abs(wedge.weight / MEGA - weight) <= 0.0101 * weight + 0.0005, (step, number, wedge.weight)
            if math.isinf(fs):
                assert math.isinf(wedge.fs), (step, number)
            else:
                assert abs(wedge.fs - fs) <= max(0.01 * fs, 0.0005), (step, number, wedge.fs)
            if number <= 8:
                assert _governs(wedge) == governs, (step, number, wedge.scaled_by)
    # decision 25: the end wedges of step 2 change (persistences 0.10 and 3.04 m in its picture) and say so here
    near = _wedges(scaling_tutorial(2))[9]
    assert near.scaled_by is not None and abs(near.joints[1].persistence - 3.04) < 0.005
    assert abs(near.joints[0].persistence - 0.10) < 0.005
    for step, expected in SCALING_TUTORIAL_GOVERNS.items():
        wedges = _wedges(scaling_tutorial(step))
        for number, governs in expected.items():
            assert _governs(wedges[number]) == governs, (step, number, wedges[number].scaled_by)
    # its fourth step: the roof wedge on its own limit of 2 m
    assert abs(_wedges(scaling_tutorial(4))[8].joints[1].trace - 2.0) < 1e-8


def test_rnf_the_floor_wedge_of_the_tutorial_of_scaling_is_that_of_the_dialog_at_the_trace_it_reached():
    project = scaling_tutorial(2)
    joints = project.section("joints")
    props = list(joints.properties)
    props[2] = replace(props[2], continuity=Continuity("trace_length", SCALING_TUTORIAL_FLOOR["trace"]))
    floor = _wedges(project.with_section("joints", replace(joints, properties=tuple(props))))[1]
    assert _governs(floor) == ("trace_length", 3)
    assert math.isclose(floor.volume, SCALING_TUTORIAL_FLOOR["volume"], rel_tol=1e-4), floor.volume
    assert math.isclose(floor.weight / MEGA, SCALING_TUTORIAL_FLOOR["weight"], rel_tol=1e-4)
    assert math.isclose(floor.apex_height, SCALING_TUTORIAL_FLOOR["apex_height"], rel_tol=1e-4)


# ------------------------------------------------------------ T4: with the other specs (decisions 20, 21, 26)


def test_decision_26_a_scaled_wedge_is_cut_after_the_scaling():
    project = scaling_tutorial()
    roof = _wedges(project)[8]
    top = max(p[1] for p in roof.outline)
    low = min(p[1] for p in roof.outline)
    line = Surface(((40.0, 0.5 * (top + low)), (56.0, 0.5 * (top + low))))
    cut = _wedges(with_boundaries(project, ground=line))[8]
    assert cut.truncated_by == ("ground_surface",)
    limits = ScaleLimits(trace=(Limit(), Limit(), Limit(True, 0.5 * roof.joints[2].trace)))
    both = _wedges(with_boundaries(_scaled(project, **limits.__dict__), ground=line))[8]
    alone = _wedges(_scaled(project, **limits.__dict__))[8]
    assert both.scale_factor == alone.scale_factor  # the factor of the whole wedge
    assert both.volume <= alone.volume + 1e-12


def test_decision_21_the_support_acts_on_the_scaled_wedge():
    project = quick_start()
    roof = _wedges(project)[8]
    pattern = Pattern(length=5.0, in_plane_spacing=0.5, out_of_plane_spacing=0.5, start=(277.5, 306.0),
                      end=(264.5, 303.0))
    supported = project.with_section("support", Support(patterns=(pattern,)))
    small = _scaled(supported, volume=Limit(True, roof.volume / 8.0))
    wedge = compute_wedges(small).wedge(8)
    assert wedge.scale_factor < 1.0 and wedge.supported
    bolts = [b for b in compute_wedges(small).bolts if b["wedge"] == 8]
    every = [b for b in compute_wedges(supported).bolts if b["wedge"] == 8]
    assert 0 < len(bolts) < len(every)  # fewer bolts cross the smaller wedge


def test_rule_7_every_limit_moves_a_number():
    project = quick_start()
    base = {n: w.volume for n, w in _wedges(project).items()}
    small = {"volume": 5.0, "weight": 100.0, "exposed_area": 10.0, "apex_height": 1.0, "z_length": 3.0}
    for key, value in small.items():
        for target in ("all", 8):
            limits = ScaleLimits(**{key: Limit(True, value)})
            scaled = Scaling(limits) if target == "all" else Scaling(wedges={8: limits})
            volumes = {n: w.volume for n, w in _wedges(project.with_section("scaling", scaled)).items()}
            assert volumes[8] < base[8], (key, target)
            if target == 8:
                assert all(volumes[n] == base[n] for n in base if n != 8), key
    for key in ("trace", "persistence"):
        for role in range(3):
            limit = [Limit(), Limit(), Limit()]
            limit[role] = Limit(True, 2.0)
            scaled = Scaling(ScaleLimits(**{key: tuple(limit)}))
            assert _wedges(project.with_section("scaling", scaled))[8].volume < base[8], (key, role)
    # a limit not ticked does nothing
    off = Scaling(ScaleLimits(volume=Limit(False, 1.0)))
    assert {n: w.volume for n, w in _wedges(project.with_section("scaling", off)).items()} == base


def test_decision_21_the_water_acts_on_the_joint_faces_of_the_scaled_wedge():
    from ogr_infrablock.core.water.model import WaterPressure

    project = _manual()
    joints = project.section("joints")
    wet = replace(joints.properties[0], water=WaterPressure("constant", 10.0))
    project = project.with_section("joints", replace(joints, properties=(wet,)))
    whole = _wedges(project)[ROOF]
    half = _wedges(_scaled(project, volume=Limit(True, whole.volume / 8.0)))[ROOF]
    assert abs(half.scale_factor - 0.5) < 1e-12
    for k in range(3):  # a constant pressure on a quarter of the area
        assert math.isclose(half.joints[k].water_force, whole.joints[k].water_force / 4.0, rel_tol=1e-9)


def test_rf6_every_scaled_wedge_of_a_section_with_recesses_is_on_its_limit():
    # the stepped floor of the quick-start tutorial: the wedge of its apex leaves out the rock of a recess the search
    # measures (plan, «Riesgos»): its factor is found again on the wedge given
    project = quick_start()
    joints = project.section("joints")
    rough = replace(joints.properties[0], continuity=Continuity("trace_length", 6.0))
    wedges = _wedges(project.with_section("joints", replace(joints, properties=(rough, joints.properties[1]))))
    for number, wedge in wedges.items():
        assert wedge.scaled_by == {"parameter": "trace_length", "joint": 1}, number
        assert abs(wedge.joints[0].trace - 6.0) < 1e-8, (number, wedge.joints[0].trace)


def test_rf6_a_limit_at_a_jump_of_its_measure_leaves_the_wedge_below_it():
    # the floor wedge of the quick-start tutorial with a trace of 9 m of J3: as a side of its cone passes the corner
    # of the step, the wedge takes the rock of the recess and its trace jumps from 8.8 to more than 9 m; the wedge
    # given is the one below the jump, whole (never one OGR-CoreBlock cannot make)
    project = _scaled(quick_start(), trace=(Limit(), Limit(), Limit(True, 9.0)))
    wedges = compute_wedges(project)
    floor = wedges.wedge(1)
    assert floor.valid and floor.scaled_by == {"parameter": "trace_length", "joint": 3}
    assert 8.7 < floor.joints[2].trace <= 9.0 and floor.volume > 0.0
    assert not any(note.code == "wedge.scale_failed" for note in wedges.notes)
