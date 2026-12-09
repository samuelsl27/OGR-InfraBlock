# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 008, T4 and T5: the triangles of the joint faces (``core.stress.sampling``), the factor of safety with the
field stress (``core.wedges.stress``) and the field stress in the wedges of a project (``compute_wedges``), without
Qt — RF-12 to RF-17, RF-23.

Validated against the example of the theory manual of the reference program (§9: a stress tensor imposed on the
faces of the roof wedge of a square tunnel) and against its tutorial of field stress (rule 1; ``_reference.py``).
"""

from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
from ogr_coreblock.mechanics import FailureMode, FsDefinition
from _reference import MANUAL_STRESS, MANUAL_STRESS_JOINTS, MANUAL_STRESS_SECTION
from _wedge_projects import joint_property, project_with

from ogr_infrablock.core.excavation.calculation import equilibrium_arguments
from ogr_infrablock.core.excavation.frame import axes
from ogr_infrablock.core.joints.calculation import design_wedge_joints, wedge_joints
from ogr_infrablock.core.stress.sampling import joint_samples
from ogr_infrablock.core.wedges.compute import _perimeter_shapes
from ogr_infrablock.core.wedges.stress import stressed_equilibrium

#: the tensor of the manual in the global axes x East, y North, z up (its x East, y up, z South), kPa: its t/m²
#: times 10, with γ 27 kN/m³ for its 2.7 t/m³
MANUAL_TENSOR = np.diag([2000.0, 2000.0, 1000.0])


def _manual(friction=25.0, tensile=0.0):
    prop = joint_property("p1", 0.0, friction)
    if tensile:
        parameters = dict(prop.parameters)
        parameters["mohr_coulomb"] = (0.0, friction, tensile)
        prop = replace(prop, parameters=parameters)
    return project_with(MANUAL_STRESS_SECTION, [(dip, direction, "p1") for dip, direction in MANUAL_STRESS_JOINTS],
                        properties=(prop,), trend=0.0)


def _shapes(project):
    frame = axes(*_axis(project))
    joints = wedge_joints(project)
    section = np.asarray(project.section("section").vertices, dtype=float)
    shapes, _, _ = _perimeter_shapes(section, frame, joints.normals, joints.numbers)
    return shapes


def _axis(project):
    excavation = project.section("excavation")
    return excavation.trend, excavation.plunge


def _roof(project):
    return max(_shapes(project), key=lambda s: s.size.volume if s.pyramid.code == 7 else -1.0)


def _imposed(project, shape, tensor, points=50):
    """The equilibrium of ``shape`` with ``tensor`` (global, kPa) on all its joint faces."""

    samples = joint_samples(shape.size.joint_polygons, shape.size.polygon_joint, points)
    design = design_wedge_joints(project)
    joints = wedge_joints(project)
    options, excavation = project.section("analysis"), project.section("excavation")
    load = equilibrium_arguments(options, excavation, axes(*_axis(project)), shape.size.volume)
    return samples, stressed_equilibrium(
        shape.pyramid.normals[None], shape.size.joint_area[None], [samples],
        [np.broadcast_to(tensor, (samples.count, 3, 3))], joints.model, design.params, design.waviness,
        design.strength_factor, np.array([load["weight"]]), np.zeros((1, 3)))


# ------------------------------------------------------------ the triangles of the faces (RF-12)


def test_rf12_about_n_triangles_cover_the_face_of_each_joint():
    shape = _roof(_manual())
    for count in (10, 100, 200):
        samples = joint_samples(shape.size.joint_polygons, shape.size.polygon_joint, count)
        for joint in range(3):
            mine = samples.joint == joint
            assert abs(samples.areas[mine].sum() - shape.size.joint_area[joint]) < 1e-9
            assert 0.5 * count <= mine.sum() <= 2.0 * count, (count, mine.sum())
            # every centroid on the plane of its joint
            normal = shape.pyramid.normals[joint] / np.linalg.norm(shape.pyramid.normals[joint])
            on = (samples.centroids[mine] - samples.vertices[mine][:, 0]) @ normal
            assert np.abs(on).max() < 1e-9


# ------------------------------------------------------------ the example of the manual (RF-13)


def test_rf13_the_example_of_the_theory_manual_of_the_reference_program():
    project = _manual()
    shape = _roof(project)
    assert abs(shape.size.volume - MANUAL_STRESS["volume"]) < 0.0005
    assert np.allclose(shape.size.joint_area, MANUAL_STRESS["area"], atol=0.0005)
    samples, result = _imposed(project, shape, MANUAL_TENSOR)
    # σn = 150 t/m² on the three faces, the resultant (0, −1623.75, 0) t: vertical and downwards
    per_joint = result.normal_force[0] / shape.size.joint_area
    assert np.allclose(per_joint, 10.0 * MANUAL_STRESS["normal_stress"], rtol=1e-9)
    assert np.allclose(result.resultant[0], [0.0, 0.0, -10.0 * MANUAL_STRESS["resultant"]], atol=0.5)
    # it falls, held by the shear strength of its three faces: FS 0.46
    assert abs(result.fs[0] - MANUAL_STRESS["fs"]) < 0.005
    assert result.mode[0] == FailureMode.FALLS and result.governing[0] == FsDefinition.UNSUPPORTED
    # the active force A = W + Nσ = (0, −1637.8, 0) t, its driving force
    assert abs(result.driving_force[0] - 10.0 * 1637.8) < 5.0


def test_the_friction_angle_of_the_joints_moves_the_factor_of_safety_with_stress():
    _, low = _imposed(_manual(20.0), _roof(_manual(20.0)), MANUAL_TENSOR)
    _, high = _imposed(_manual(30.0), _roof(_manual(30.0)), MANUAL_TENSOR)
    tangent = np.tan(np.radians([20.0, 30.0]))
    assert abs(low.fs[0] / high.fs[0] - tangent[0] / tangent[1]) < 1e-9


# ------------------------------------------------------------ tension (RF-14)


def test_rf14_a_triangle_in_tension_beyond_the_tensile_strength_of_its_joint_opens():
    tension = -0.1 * MANUAL_TENSOR  # σn = −150 kPa on every face
    project = _manual()
    shape = _roof(project)
    _, opened = _imposed(project, shape, tension)
    assert np.allclose(opened.normal_force, 0.0) and np.allclose(opened.resultant, 0.0)
    # a tensile strength of 200 kPa holds it: its force pulls the wedge, and it gives no shear strength
    held_project = _manual(tensile=200.0)
    _, held = _imposed(held_project, _roof(held_project), tension)
    assert np.allclose(held.normal_force[0], -150.0 * shape.size.joint_area, rtol=1e-9)
    assert np.allclose(held.resultant[0], [0.0, 0.0, 10.0 * MANUAL_STRESS["resultant"] / 10.0], atol=0.05)
    # 100 kPa does not
    weak_project = _manual(tensile=100.0)
    _, weak = _imposed(weak_project, _roof(weak_project), tension)
    assert np.allclose(weak.normal_force, 0.0)


# ------------------------------------------------------------ the wedges of a project (T5: RF-13, RF-15 to RF-17, RF-23)


def _tutorial(elements=None, points=None, **changes):
    from _wedge_projects import stress_tutorial

    from ogr_infrablock.core.wedges.compute import compute_wedges

    return compute_wedges(stress_tutorial(elements, points, **changes))


def _close(value, expected, tolerance=0.005) -> bool:
    if math.isinf(expected):
        return math.isinf(value)
    return abs(value - expected) <= tolerance


def test_rf15_the_tutorial_of_field_stress_with_the_discretisation_of_its_file_and_converged():
    from _reference import STRESS_TUTORIAL

    for elements, points in ((None, None), (400, 400)):
        result = _tutorial(elements, points)
        only = _tutorial(elements, points, stressed_only=True)
        for number, expected in STRESS_TUTORIAL.items():
            wedge, alone = result.wedge(number), only.wedge(number)
            assert _close(wedge.fs_without_stress, expected["without"]), (number, wedge.fs_without_stress)
            assert _close(wedge.fs, expected["with"]), (elements, number, wedge.fs)
            assert _close(alone.fs, expected["stressed_only"]), (elements, number, alone.fs)
            assert _close(wedge.fs_with_stress, expected["stressed_only"]), (number, wedge.fs_with_stress)
        # the lower left wedge: the stresses would push it out; its factor of safety is the one without them
        assert not result.wedge(5).stress_governs and result.wedge(4).stress_governs
        assert result.wedge(8).stress_governs and not result.wedge(1).stress_governs
        assert only.wedge(1).stress_governs and only.wedge(5).stress_governs


def test_rf15_the_data_of_a_wedge_are_those_of_the_calculation_that_governs():
    from ogr_infrablock.core.wedges.compute import compute_wedges

    plain = compute_wedges(_tutorial_project(use=False))
    stressed = _tutorial()
    roof, roof_plain = stressed.wedge(8), plain.wedge(8)
    # without stress the roof falls freely: no joint resists; with them the three joints hold it in shear
    assert roof_plain.fs == 0.0 and all(j.shear_strength == 0.0 for j in roof_plain.joints)
    assert all(j.normal_force > 0.0 and j.shear_strength > 0.0 for j in roof.joints)
    assert abs(roof.fs - roof.resisting_force / roof.driving_force) < 1e-9
    # the lower left wedge keeps its data without stress
    assert stressed.wedge(5).mode == plain.wedge(5).mode and stressed.wedge(5).fs == plain.wedge(5).fs
    # RF-23: the required pressure is that without stress, and it is said
    for number in (1, 4, 5, 8):
        assert stressed.wedge(number).required_pressure == plain.wedge(number).required_pressure
    codes = [note.code for note in stressed.notes]
    assert "stress.pressure" in codes and "stress.pressure" not in [n.code for n in plain.notes]
    from _reference import STRESS_TUTORIAL_SECTION

    from ogr_infrablock.core.stress.bem import discretize

    count = discretize(STRESS_TUTORIAL_SECTION, 100).count
    assert stressed.stress == {"acts": True, "elements": count} and count == 100 and plain.stress is None


def _tutorial_project(**changes):
    from _wedge_projects import stress_tutorial

    return stress_tutorial(**changes)


def test_rf17_no_field_stress_on_the_end_wedges_and_it_is_said():
    result = _tutorial()
    ends = [w for w in result.wedges if w.kind == "end"]
    assert ends and all(w.fs_with_stress is None and not w.stress_governs for w in ends)
    assert all(w.fs == w.fs_without_stress for w in ends)
    assert "stress.ends" in [note.code for note in result.notes]
    # without end wedges, nothing to say of them
    from dataclasses import replace as change

    from ogr_infrablock.core.wedges.compute import compute_wedges

    project = _tutorial_project()
    project = project.with_section("analysis", change(project.section("analysis"), end_wedges=False))
    assert "stress.ends" not in [note.code for note in compute_wedges(project).notes]


def test_rf17_the_faces_of_a_cut_have_no_stress():
    from _reference import STRESS_TUTORIAL_SECTION
    from _wedge_projects import with_boundaries

    from ogr_infrablock.core.section.boundaries import Surface
    from ogr_infrablock.core.wedges.compute import compute_wedges

    surface = Surface(((40.0, 59.0), (55.0, 59.0)))
    project = with_boundaries(_tutorial_project(), truncation=surface)
    cut = compute_wedges(project).wedge(8)
    assert cut.truncated_by == ("truncation_surface",) and cut.fs_with_stress is not None
    # the triangles cover the joint faces of the cut wedge, not the face of the cut
    shapes = [s for s in _shapes_cut(project) if s.number == 8]
    samples = joint_samples(shapes[0].size.joint_polygons, shapes[0].size.polygon_joint, 100)
    assert abs(samples.areas.sum() - sum(j.area for j in cut.joints)) < 1e-9
    assert max(v[1] for v in STRESS_TUTORIAL_SECTION) < 59.0


def _shapes_cut(project):
    from ogr_infrablock.core.wedges import truncation

    frame = axes(*_axis(project))
    joints = wedge_joints(project)
    section = np.asarray(project.section("section").vertices, dtype=float)
    cuts, _ = truncation.active_cuts(project)
    shapes, _, _ = _perimeter_shapes(section, frame, joints.normals, joints.numbers, cuts)
    return shapes


def test_rf2_without_the_box_ticked_the_wedges_are_those_without_stress():
    from ogr_infrablock.core.wedges.compute import compute_wedges

    off = compute_wedges(_tutorial_project(use=False))
    assert off.stress is None and all(w.fs_with_stress is None and w.fs_without_stress is None for w in off.wedges)
    assert not [n for n in off.notes if n.code.startswith("stress.")]
    assert abs(off.wedge(4).fs - 0.210) <= 0.0005


def test_rf16_rf7_every_setting_moves_a_factor_of_safety():
    base = _tutorial()

    def changed(result) -> bool:
        return any(abs(a.fs_with_stress - b.fs_with_stress) > 1e-6
                   for a, b in zip(base.wedges, result.wedges) if a.fs_with_stress is not None
                   and math.isfinite(a.fs_with_stress))

    assert changed(_tutorial(poisson=0.4))
    assert changed(_tutorial(elements=60))
    assert changed(_tutorial(points=30))
    assert changed(_tutorial(constant={"sigma1": 2.0}))
    assert changed(_tutorial(constant={"sigma3_trend": 0.0, "sigma2": 0.8}))
    only = _tutorial(stressed_only=True)
    assert only.wedge(5).fs != base.wedge(5).fs
    # the tensile strength of the joints, with a field in tension across them
    tension = {"sigma1": 0.5, "sigma2": -0.2, "sigma3": -0.3}
    from _wedge_projects import joint_property, stress_tutorial

    from ogr_infrablock.core.wedges.compute import compute_wedges

    weak = compute_wedges(stress_tutorial(constant=tension))
    prop = joint_property("p1", 0.0, 30.0)
    strong_prop = replace(prop, parameters={**prop.parameters, "mohr_coulomb": (0.0, 30.0, 500.0)})
    project = stress_tutorial(constant=tension)
    project = project.with_section("joints", replace(project.section("joints"), properties=(strong_prop,)))
    strong = compute_wedges(project)
    assert any(abs(a.fs_with_stress - b.fs_with_stress) > 1e-6 for a, b in zip(weak.wedges, strong.wedges)
               if a.fs_with_stress is not None and math.isfinite(a.fs_with_stress))


def test_the_gravitational_field_moves_with_its_data_and_not_in_a_shaft():
    from _wedge_projects import stress_tutorial

    from ogr_infrablock.core.stress.model import GRAVITATIONAL
    from ogr_infrablock.core.wedges.compute import compute_wedges

    deep = compute_wedges(stress_tutorial(type=GRAVITATIONAL, gravitational={"ground_elevation": 1000.0}))
    deeper = compute_wedges(stress_tutorial(type=GRAVITATIONAL, gravitational={"ground_elevation": 2000.0}))
    turned = compute_wedges(stress_tutorial(type=GRAVITATIONAL, gravitational={
        "ground_elevation": 1000.0, "major_trend": 90.0, "major_ratio": 2.0, "minor_ratio": 0.5}))
    assert deep.wedge(8).fs_with_stress != deeper.wedge(8).fs_with_stress
    assert deep.wedge(4).fs_with_stress != turned.wedge(4).fs_with_stress
    project = stress_tutorial(type=GRAVITATIONAL)
    shaft = compute_wedges(project.with_section("analysis", replace(project.section("analysis"), mode="shaft")))
    assert shaft.stress == {"acts": False, "elements": None}
    assert "stress.shaft" in [n.code for n in shaft.notes]
    assert all(w.fs_with_stress is None for w in shaft.wedges)


def test_with_water_the_factor_of_safety_given_is_compared_wet_and_dry():
    from _wedge_projects import stress_tutorial

    from ogr_infrablock.core.water.model import WaterPressure
    from ogr_infrablock.core.wedges.compute import compute_wedges

    project = stress_tutorial()
    joints = project.section("joints")
    wet_prop = replace(joints.properties[0], water=WaterPressure("constant", 50.0))
    wet_project = project.with_section("joints", replace(joints, properties=(wet_prop,)))
    wet, dry = compute_wedges(wet_project), compute_wedges(project)
    for w, d in zip(wet.wedges, dry.wedges):
        if w.valid and d.valid and w.kind == "perimeter":
            higher = (math.isinf(w.fs) and not math.isinf(d.fs)) or (
                math.isfinite(w.fs) and math.isfinite(d.fs) and w.fs > d.fs + 1e-9 * max(1.0, d.fs))
            assert w.water_raises_fs == higher, (w.number, w.fs, d.fs)
