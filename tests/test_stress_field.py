# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 008, T3: the field stress of a project at the points of the rock (``core.stress.field``), without Qt —
RF-4, RF-6, RF-7, RF-11, RF-22."""

from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
from _reference import STRESS_TUTORIAL_SECTION
from _wedge_projects import project_with, stress_tutorial, with_boundaries, with_stress

from ogr_infrablock.core.section.boundaries import Surface
from ogr_infrablock.core.stress import bem
from ogr_infrablock.core.stress.field import far_field, stress_context, to_global
from ogr_infrablock.core.stress.model import GRAVITATIONAL

SQUARE = ((-3.0, 0.0), (3.0, 0.0), (3.0, 6.0), (-3.0, 6.0))


def _messages(context) -> list[str]:
    return [note.code for note in context.notes]


# ------------------------------------------------------------ the constant field (RF-4)


def test_rf4_the_constant_field_of_the_tutorial_in_the_axes_of_its_tunnel():
    # trend 120: X = (−1/2, −√3/2, 0), Y up, Z = (−√3/2, 1/2, 0); σ1 1 MPa vertical, σ2 0.85 North, σ3 0.75 East
    context = stress_context(stress_tutorial())
    assert context.acts and context.reason is None
    far, _ = far_field(stress_tutorial(), context.frame)
    local = far(np.zeros((1, 2)))[0]
    s, c = math.sin(math.radians(120.0)), math.cos(math.radians(120.0))
    xx = 750.0 * c * c + 850.0 * s * s
    zz = 750.0 * s * s + 850.0 * c * c
    xz = (850.0 - 750.0) * c * s
    assert np.allclose(local, [[xx, 0.0, xz], [0.0, 1000.0, 0.0], [xz, 0.0, zz]], atol=1e-9)
    # far from the excavation the stresses are those of the field, in the global axes too
    point = context.frame[0] * 3000.0 + context.frame[2] * 25.0
    assert np.allclose(context.at_global_points(point)[0], np.diag([750.0, 850.0, 1000.0]), atol=0.01)


def test_the_stresses_are_the_same_along_the_axis():
    context = stress_context(stress_tutorial())
    point = context.frame[0] * 49.5 + context.frame[1] * 58.5
    one = context.at_global_points(point)
    two = context.at_global_points(point + 40.0 * context.frame[2])
    assert np.allclose(one, two) and np.isfinite(one).all()
    inside = context.frame[0] * 47.5 + context.frame[1] * 54.0
    assert np.isnan(context.at_global_points(inside)).all()


# ------------------------------------------------------------ the gravitational field (RF-6)


def test_rf6_the_gravitational_field_grows_with_the_depth_below_the_elevation_of_the_ground():
    project = with_stress(project_with(SQUARE, [(60, 0, "p1"), (60, 120, "p1"), (60, 240, "p1")], trend=30.0,
                                       unit_weight=26.0),
                          type=GRAVITATIONAL, gravitational={"ground_elevation": 100.0, "major_trend": 30.0,
                                                             "major_ratio": 2.0, "minor_ratio": 0.5})
    context = stress_context(project)
    far, _ = far_field(project, context.frame)
    points = np.array([[10.0, -20.0], [0.0, 120.0]])
    tensors = to_global(context.frame, far(points))
    # the axis trends 30, along the major horizontal stress: at 120 m deep, σv = 26·120
    sigma_v = 26.0 * 120.0
    major = np.array([math.sin(math.radians(30.0)), math.cos(math.radians(30.0)), 0.0])
    assert abs(tensors[0, 2, 2] - sigma_v) < 1e-9 and abs(major @ tensors[0] @ major - 2.0 * sigma_v) < 1e-9
    assert abs(np.trace(tensors[0]) - 3.5 * sigma_v) < 1e-9
    # above the ground the field is nil
    assert np.allclose(tensors[1], 0.0)


def test_rf6_a_ground_surface_that_fits_the_section_is_the_ground():
    surface = Surface(((-20.0, 30.0), (0.0, 40.0), (20.0, 30.0)))
    project = with_stress(project_with(SQUARE, [(60, 0, "p1"), (60, 120, "p1"), (60, 240, "p1")]),
                          type=GRAVITATIONAL, gravitational={"ground_elevation": 500.0})
    with_surface = with_boundaries(project, ground=surface)
    context = stress_context(with_surface)
    far, _ = far_field(with_surface, context.frame)
    assert abs(far(np.array([[10.0, 5.0]]))[0, 1, 1] - 27.0 * (35.0 - 5.0)) < 1e-9
    # beyond its ends, horizontal
    assert abs(far(np.array([[30.0, 5.0]]))[0, 1, 1] - 27.0 * (30.0 - 5.0)) < 1e-9
    # without it, the elevation
    far, _ = far_field(project, context.frame)
    assert abs(far(np.array([[10.0, 5.0]]))[0, 1, 1] - 27.0 * (500.0 - 5.0)) < 1e-9


def test_rf22_a_gravitational_field_does_not_act_in_a_vertical_shaft_and_says_so():
    project = with_stress(project_with(SQUARE, [(60, 0, "p1"), (60, 120, "p1"), (60, 240, "p1")], mode="shaft"),
                          type=GRAVITATIONAL)
    context = stress_context(project)
    assert not context.acts and context.solution is None and context.reason.code == "stress.shaft"
    assert _messages(context) == ["stress.shaft"]
    # a constant field does
    assert stress_context(replace_type(project, "constant")).acts


def replace_type(project, kind):
    return project.with_section("stress", replace(project.section("stress"), type=kind))


def test_rf2_a_field_that_is_not_used_does_not_act():
    project = stress_tutorial(use=False)
    context = stress_context(project)
    assert not context.acts and context.solution is None and context.notes == ()


# ------------------------------------------------------------ the notes (RF-7; decision 20)


def test_rf7_the_plunge_is_said_above_5_degrees_with_the_gravitational_field():
    joints = [(60, 0, "p1"), (60, 120, "p1"), (60, 240, "p1")]
    gravity = {"ground_elevation": 1000.0}
    steep = with_stress(project_with(SQUARE, joints, plunge=6.0), type=GRAVITATIONAL, gravitational=gravity)
    assert "stress.plunge" in _messages(stress_context(steep))
    assert stress_context(steep).notes[0].fields["plunge"] == "6"
    gentle = with_stress(project_with(SQUARE, joints, plunge=5.0), type=GRAVITATIONAL, gravitational=gravity)
    assert _messages(stress_context(gentle)) == []
    constant = with_stress(project_with(SQUARE, joints, plunge=6.0))
    assert _messages(stress_context(constant)) == []


def test_a_ground_nearer_than_the_size_of_the_section_is_said():
    joints = [(60, 0, "p1"), (60, 120, "p1"), (60, 240, "p1")]
    near = with_stress(project_with(SQUARE, joints), type=GRAVITATIONAL, gravitational={"ground_elevation": 11.0})
    assert _messages(stress_context(near)) == ["stress.cover"]
    far = with_stress(project_with(SQUARE, joints), type=GRAVITATIONAL, gravitational={"ground_elevation": 12.5})
    assert _messages(stress_context(far)) == []


def test_a_short_excavation_and_more_segments_than_elements_are_said():
    project = stress_tutorial()
    excavation = project.section("excavation")
    short = project.with_section("excavation", replace(excavation, length_on=True, length=20.0))
    assert _messages(stress_context(short)) == ["stress.short"]
    long = project.with_section("excavation", replace(excavation, length_on=True, length=21.0))
    assert _messages(stress_context(long)) == []
    # 15 segments and 20 elements: nothing to say
    assert _messages(stress_context(with_stress(project, elements=20))) == []
    many = with_stress(project_with([(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 41)[:-1]],
                                    [(60, 0, "p1"), (60, 120, "p1"), (60, 240, "p1")]), elements=20)
    context = stress_context(many)
    assert _messages(context) == ["stress.segments"] and context.notes[0].fields == {"segments": 40, "elements": 20}
    assert context.elements == 40


# ------------------------------------------------------------ what is kept (RF-11)


def test_rf11_a_change_of_the_joints_keeps_the_stress_analysis_of_the_section():
    project = stress_tutorial()
    first = stress_context(project)
    joints = project.section("joints")
    changed = project.with_section("joints", replace(joints, joints=(replace(joints.joints[0], dip=65.0),
                                                                    *joints.joints[1:])))
    before = bem.counts()
    again = stress_context(changed)
    assert again.solution is first.solution and bem.counts() == before
    # the axis, the field or ν: computed again
    excavation = project.section("excavation")
    turned = stress_context(project.with_section("excavation", replace(excavation, trend=121.0)))
    assert turned.solution is not first.solution and bem.counts()["solved"] == before["solved"] + 1
    stronger = stress_context(with_stress(project, constant={"sigma1": 1.5}))
    assert stronger.solution is not first.solution
    softer = stress_context(with_stress(project, poisson=0.3))
    assert softer.solution.boundary is not first.solution.boundary


def test_the_section_of_the_tutorial_is_its_own():
    assert len(STRESS_TUTORIAL_SECTION) == 15
