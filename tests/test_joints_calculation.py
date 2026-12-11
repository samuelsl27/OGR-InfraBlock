# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 004, RF-14, RF-15, RF-30: what the calculation takes of the three joints of the combination,
proved with OGR-CoreBlock (rule 7: the combination and the joint property move a number before spec 005
applies them to its wedges).

- Geometry (Goodman and Shi 1985, block theory): the three joints through a point, on the lower side of
  the three (code 111) and cut by the horizontal plane z = −h, are a tetrahedron. With three joints of
  equal dip β, 120° apart, its base is an equilateral triangle of inradius r = h / tan β, so
  V = A·h/3 = √3·r²·h.
- Strength: Mohr-Coulomb τ = c + σn·tan φ; Barton and Choubey (1977) τ = σn·tan(JRC·log₁₀(JCS/σn) + φr).
- Design standard: DA1-C2 of EN 1997-1:2004, annex A (Frank et al. 2004): c / 1.25 and tan φ / 1.25."""

from __future__ import annotations

import copy
import math

import numpy as np
from ogr_coreblock.design import STANDARDS
from ogr_coreblock.geometry import block
from ogr_coreblock.strength import shear_strength

from ogr_infrablock.core.excavation.model import AnalysisOptions
from ogr_infrablock.core.joints.calculation import design_wedge_joints, wedge_joints
from ogr_infrablock.core.joints.model import JOINTS
from ogr_infrablock.core.project.model import default_project

REL = 1e-12


def _project(change=None):
    data = JOINTS.write(JOINTS.default())
    # spec 012: a joint carries its distributions (none here)
    data["joints"] += [copy.deepcopy(data["joints"][0]) | {"dip": 60.0, "dip_direction": 250.0, "property": "p1"},
                       copy.deepcopy(data["joints"][0]) | {"dip": 20.0, "dip_direction": 10.0, "property": "p1"}]
    smooth = copy.deepcopy(data["properties"][0])
    smooth.update(key="p2", name="Smooth", model="barton_bandis")
    data["properties"].append(smooth)
    if change:
        change(data)
    return default_project("metric_kpa").with_section("joints", JOINTS.read(data, "joints"))


def _volume(project, h: float = 2.0) -> float:
    """The block below the three joints of the combination (code 111) and above z = −h."""

    joints = wedge_joints(project)
    normals = np.vstack([joints.normals, [[0.0, 0.0, -1.0]]])
    result = block(normals[None], np.array([[0.0, 0.0, 0.0, h]]))
    assert bool(result.valid[0])
    return float(result.volume[0])


def test_the_three_joints_of_the_combination_make_the_analytic_tetrahedron():
    h, beta = 2.0, 45.0
    r = h / math.tan(math.radians(beta))
    assert math.isclose(_volume(_project(), h), math.sqrt(3.0) * r * r * h, rel_tol=REL)


def test_another_combination_moves_the_volume_and_a_joint_out_of_it_does_not():
    base = _volume(_project())
    other = _volume(_project(lambda d: d.update(combination=[1, 2, 4])))
    assert math.isfinite(other) and not math.isclose(other, base, rel_tol=1e-6)
    unused = _volume(_project(lambda d: d["joints"][4].update(dip=80.0, dip_direction=123.0)))
    assert unused == base


def test_the_joints_come_in_the_order_of_their_roles_with_their_numbers():
    joints = wedge_joints(_project(lambda d: d.update(combination=[4, 1, 3])))
    assert joints.numbers == (4, 1, 3)
    assert list(joints.dip) == [60.0, 45.0, 45.0] and list(joints.dip_direction) == [250.0, 180.0, 300.0]
    # the normals point up (spec 002, RF-4) and are unit vectors
    assert np.all(joints.normals[:, 2] > 0.0) and np.allclose(np.linalg.norm(joints.normals, axis=1), 1.0)


def test_the_strength_of_each_joint_is_that_of_its_property():
    sigma = 200.0
    joints = wedge_joints(_project(lambda d: d["joints"][1].update(property="p2")))
    assert list(joints.model) == [1, 2, 1]
    tau = shear_strength(joints.model, joints.params, joints.waviness, np.full(3, sigma)).tau
    mohr = 100.0 + sigma * math.tan(math.radians(35.0))
    barton = sigma * math.tan(math.radians(10.0 * math.log10(30000.0 / sigma) + 30.0))
    assert math.isclose(tau[0], mohr, rel_tol=REL) and math.isclose(tau[2], mohr, rel_tol=REL)
    assert math.isclose(tau[1], barton, rel_tol=REL)


def test_a_change_of_the_property_moves_the_strength():
    sigma = 150.0

    def tau(change):
        joints = wedge_joints(_project(change))
        return shear_strength(joints.model, joints.params, joints.waviness, np.full(3, sigma)).tau[0]

    base = tau(None)
    lower = tau(lambda d: d["properties"][0]["parameters"]["mohr_coulomb"].__setitem__(1, 30.0))
    wavy = tau(lambda d: d["properties"][0].update(waviness=5.0))
    assert math.isclose(lower, 100.0 + sigma * math.tan(math.radians(30.0)), rel_tol=REL)
    # Miller (1988): the waviness adds σn·tan i
    assert math.isclose(wavy, base + sigma * math.tan(math.radians(5.0)), rel_tol=REL)


def test_with_a_design_standard_the_strength_is_the_design_one():
    project = _project(lambda d: d["joints"][1].update(property="p2"))
    project = project.with_section("analysis", AnalysisOptions(standard=STANDARDS["eurocode_7_da1_c2"]))
    design = design_wedge_joints(project)
    assert math.isclose(design.params[0][0], 100.0 / 1.25, rel_tol=REL)
    assert math.isclose(math.tan(math.radians(design.params[0][1])), math.tan(math.radians(35.0)) / 1.25, rel_tol=REL)
    # Barton-Bandis keeps its parameters and its whole strength is divided by the factor of the other models
    assert list(design.params[1][:3]) == [10.0, 30000.0, 30.0] and design.strength_factor[1] == 1.25
    plain = design_wedge_joints(_project())
    assert np.array_equal(plain.params, wedge_joints(_project()).params) and np.all(plain.strength_factor == 1.0)
