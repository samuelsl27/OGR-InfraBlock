# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 008, RF-14, decisions 29 and 30 (R01-23): a triangle that opens in tension gives neither force nor strength.

«When separation occurs at a joint, normal and shear forces at the block surfaces vanish» (Brady and Brown 2004, §6.7.1).
Checked in closed form with the stresses imposed, and end to end around a circular tunnel, whose stresses are those of
Kirsch (1898; Jaeger, Cook and Zimmerman 2007, §8.5) and not those of the boundary elements (rule 1)."""

from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
from _reference import MANUAL_STRESS_JOINTS, MANUAL_STRESS_SECTION
from _wedge_projects import joint_property, project_with
from test_stress_bem import _circle, _kirsch
from test_wedges_stress import MANUAL_TENSOR, _imposed, _roof

from ogr_infrablock.core.excavation.frame import axes
from ogr_infrablock.core.stress.sampling import joint_samples
from ogr_infrablock.core.wedges.compute import compute_wedges

FRICTION = 25.0
#: σn = −150 kPa on the three faces of the wedge of the manual
TENSION = -0.1 * MANUAL_TENSOR


def _manual(cohesion: float, tensile: float = 0.0, model: str = "mohr_coulomb"):
    prop = joint_property("p1", cohesion, FRICTION)
    values = (cohesion, FRICTION, tensile) if model == "mohr_coulomb" else (0.7, 0.8, cohesion, tensile)
    prop = replace(prop, model=model, parameters={**prop.parameters, model: values})
    return project_with(MANUAL_STRESS_SECTION, [(dip, direction, "p1") for dip, direction in MANUAL_STRESS_JOINTS],
                        properties=(prop,), trend=0.0)


def test_decision29_three_open_joints_do_not_hold_a_wedge_with_their_cohesion():
    for model in ("mohr_coulomb", "power_curve"):
        project = _manual(100.0, model=model)
        _, open_ = _imposed(project, _roof(project), TENSION)
        assert np.all(open_.normal_force == 0.0) and np.all(open_.shear_resistance == 0.0), model
        assert open_.fs[0] == 0.0, (model, open_.fs)  # it was 7.7: the cohesion of three joints that touch nothing


def test_decision29_the_cohesion_acts_on_the_part_of_the_face_that_does_not_open():
    """The triangles above a height in compression, those below open: J = (c·A + tan φ·Σσn·a)·cos θ of the first."""

    for cohesion in (0.0, 100.0):
        project = _manual(cohesion)
        shape = _roof(project)
        samples = joint_samples(shape.size.joint_polygons, shape.size.polygon_joint, 50)
        held = samples.centroids[:, 2] > np.median(samples.centroids[:, 2])
        tensors = np.where(held[:, None, None], MANUAL_TENSOR, TENSION)
        _, result = _imposed(project, shape, tensors)
        s = result.direction[0]
        assert np.allclose(s, (0.0, 0.0, -1.0), atol=1e-6)
        area = np.bincount(samples.joint, samples.areas * held, minlength=3)
        assert np.all(area > 0.1 * shape.size.joint_area) and np.all(area < 0.9 * shape.size.joint_area)
        inward = -shape.pyramid.normals / np.linalg.norm(shape.pyramid.normals, axis=1, keepdims=True)
        cos = np.sqrt(1.0 - (inward @ s) ** 2)
        expected = (cohesion + 1500.0 * math.tan(math.radians(FRICTION))) * area * cos
        assert np.allclose(result.shear_resistance[0], expected, rtol=1e-9)


def test_decision30_the_tensile_strength_acts_on_the_part_of_the_face_that_does_not_open():
    """150 kPa of tension open a joint of 100 kPa: T = σt·A·sin θ, A the area that stays closed; all open, nothing."""

    project = _manual(0.0, tensile=100.0)
    shape = _roof(project)
    _, open_ = _imposed(project, shape, TENSION)
    assert np.all(open_.tensile_resistance == 0.0) and open_.fs[0] == 0.0
    samples = joint_samples(shape.size.joint_polygons, shape.size.polygon_joint, 50)
    held = samples.centroids[:, 2] > np.median(samples.centroids[:, 2])
    _, result = _imposed(project, shape, np.where(held[:, None, None], MANUAL_TENSOR, TENSION))
    s = result.direction[0]
    area = np.bincount(samples.joint, samples.areas * held, minlength=3)
    inward = -shape.pyramid.normals / np.linalg.norm(shape.pyramid.normals, axis=1, keepdims=True)
    sin = inward @ s
    assert np.all(sin > 0.1) and np.all(area < 0.9 * shape.size.joint_area)
    assert np.allclose(result.tensile_resistance[0], 100.0 * area * sin, rtol=1e-9)
    shear = 1500.0 * math.tan(math.radians(FRICTION)) * area * np.sqrt(1.0 - sin ** 2)
    assert abs(result.fs[0] - (shear + 100.0 * area * sin).sum() / float(result.force[0] @ s)) < 1e-9 * result.fs[0]


def test_decision30_with_nothing_open_the_tensile_strength_acts_on_the_whole_face():
    project = _manual(0.0, tensile=200.0)
    shape = _roof(project)
    # in compression, and in a tension of 7.5 kPa: less than the joints resist and than what would hang the wedge
    for tensor in (MANUAL_TENSOR, 0.05 * TENSION):
        _, result = _imposed(project, shape, tensor)
        inward = -shape.pyramid.normals / np.linalg.norm(shape.pyramid.normals, axis=1, keepdims=True)
        across = np.clip(inward @ result.direction[0], 0.0, None)
        assert np.array_equal(result.normal_force[0] < 0.0, [tensor is not MANUAL_TENSOR] * 3)
        assert np.allclose(result.tensile_resistance[0], 200.0 * shape.size.joint_area * across, rtol=1e-12)


def test_decision29_a_tension_the_joint_resists_does_not_open_it():
    project = _manual(100.0, tensile=200.0)
    shape = _roof(project)
    _, held = _imposed(project, shape, TENSION)
    assert np.allclose(held.normal_force[0], -150.0 * shape.size.joint_area, rtol=1e-9)


# ------------------------------------------------------------ a circular tunnel under a field that opens its roof


def _tunnel(cohesion: float, vertical: float, horizontal: float, along: float, tensile: float = 0.0):
    """A tunnel of 3 m of radius to the north, three joints of 60° and a constant field (kPa)."""

    prop = joint_property("p1", cohesion, 30.0)
    prop = replace(prop, parameters={**prop.parameters, "mohr_coulomb": (cohesion, 30.0, tensile)})
    project = project_with([tuple(p) for p in 3.0 * _circle(96)], [(60, 0, "p1"), (60, 120, "p1"), (60, 240, "p1")],
                           properties=(prop,), trend=0.0)
    stress = project.section("stress")
    # σ1 vertical, σ3 across the tunnel (east), σ2 along it
    constant = replace(stress.constant, sigma1=vertical, sigma1_trend=0.0, sigma1_plunge=90.0, sigma2=along,
                       sigma3=horizontal, sigma3_trend=90.0, sigma3_plunge=0.0)
    return project.with_section("stress", replace(stress, use=True, constant=constant, elements=400,
                                                  sample_points=2000, stressed_only=True))


def _by_kirsch(project, wedge, shape, field, cohesion, tensile=0.0):
    """The factor of safety of ``wedge`` with the stresses of Kirsch on its joints: D and R by their definitions. What
    is closed in compression rubs; what is closed, also in a tension the joint resists, keeps its tensile strength."""

    vertical, horizontal, along = field
    samples = joint_samples(shape.size.joint_polygons, shape.size.polygon_joint, 4000)
    x, y = samples.centroids[:, 0], samples.centroids[:, 2]  # the tunnel goes to the north: east and up
    r, theta = np.hypot(x, y), np.arctan2(y, x)
    rr, tt, rt = _kirsch(np.array([[horizontal, 0.0], [0.0, vertical]]), 3.0, r, theta)
    c, s = np.cos(theta), np.sin(theta)
    tensors = np.zeros((len(x), 3, 3))
    tensors[:, 0, 0] = rr * c * c + tt * s * s - 2.0 * rt * s * c
    tensors[:, 2, 2] = rr * s * s + tt * c * c + 2.0 * rt * s * c
    tensors[:, 0, 2] = tensors[:, 2, 0] = (rr - tt) * s * c + rt * (c * c - s * s)
    tensors[:, 1, 1] = along + 0.25 * (rr + tt - horizontal - vertical)  # plane strain, ν = 0.25
    inward = -shape.pyramid.normals / np.linalg.norm(shape.pyramid.normals, axis=1, keepdims=True)
    n = inward[samples.joint]
    sigma = np.einsum("qi,qij,qj->q", n, tensors, n)
    closed = sigma >= -tensile
    force = np.array([0.0, 0.0, -wedge.weight]) + ((sigma * samples.areas)[closed, None] * n[closed]).sum(axis=0)
    direction = np.asarray(wedge.direction)
    across = n @ direction
    rubs = np.where(sigma > 0.0, cohesion + sigma * math.tan(math.radians(30.0)), 0.0)
    resisting = float((((rubs * np.sqrt(1.0 - across ** 2)) + tensile * np.clip(across, 0.0, None))
                       * samples.areas)[closed].sum())
    opened = samples.areas[~closed].sum() / samples.areas.sum()
    return resisting / float(force @ direction), opened


def test_decision29_the_roof_of_a_circular_tunnel_with_the_stresses_of_kirsch():
    from test_wedges_stress import _shapes

    field = (3000.0, 200.0, 1000.0)
    for cohesion in (0.0, 300.0):
        project = _tunnel(cohesion, *field)
        roof = next(w for w in compute_wedges(project).wedges if w.valid and w.name.startswith("Roof"))
        shape = next(s for s in _shapes(project) if s.number == roof.number)
        expected, opened = _by_kirsch(project, roof, shape, field, cohesion)
        assert 0.1 < opened < 0.9
        assert abs(roof.fs - expected) < 0.02 * expected, (cohesion, roof.fs, expected, opened)


def test_decision30_the_tensile_strength_around_a_circular_tunnel_with_the_stresses_of_kirsch():
    from test_wedges_stress import _shapes

    field = (3000.0, 200.0, 1000.0)
    for tensile in (50.0, 100.0):
        project = _tunnel(0.0, *field, tensile=tensile)
        # the edge of the open part jumps from 0 to σt: 2000 points leave 4 % with 100 kPa, 5000 leave 1.3 %
        project = project.with_section("stress", replace(project.section("stress"), sample_points=5000))
        roof = next(w for w in compute_wedges(project).wedges if w.valid and w.name.startswith("Roof"))
        shape = next(s for s in _shapes(project) if s.number == roof.number)
        expected, opened = _by_kirsch(project, roof, shape, field, 0.0, tensile)
        assert 0.1 < opened < 0.9, (tensile, opened)
        assert abs(roof.fs - expected) < 0.02 * expected, (tensile, roof.fs, expected, opened)


# ------------------------------------------------------------ the results kept before (RF-21)


def test_decision29_the_results_kept_before_with_the_field_stress_are_out_of_date():
    import ogr_infrablock.core.orientation.analysis  # noqa: F401  (registers the sweep)
    import ogr_infrablock.core.probabilistic.analysis  # noqa: F401  (registers the probabilistic analysis)
    from ogr_infrablock.core.project.compute import result_fingerprint
    from ogr_infrablock.core.stress.model import StressPart
    from ogr_infrablock.core.wedges.analysis import KEY

    used = _tunnel(300.0, 3000.0, 200.0, 1000.0)
    unused = used.with_section("stress", replace(used.section("stress"), use=False))
    keys = (KEY, "probabilistic", "orientation")
    now = {(p, k): result_fingerprint(k, project) for p, project in enumerate((used, unused)) for k in keys}
    saved = StressPart.fingerprint_data
    try:
        StressPart.fingerprint_data = lambda self, value: {k: v for k, v in saved(self, value).items() if k != "opened"}
        before = {(p, k): result_fingerprint(k, project) for p, project in enumerate((used, unused)) for k in keys}
    finally:
        StressPart.fingerprint_data = saved
    for key in keys:
        assert now[0, key] != before[0, key] and now[1, key] == before[1, key], key
