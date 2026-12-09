# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 008, T6: the operations of the API on the field stress (RF-24), without a window.

Every edit is one named step of the history and recomputes; a refused one leaves the project as it was. Stresses in
kPa, compression positive."""

from __future__ import annotations

import math

import numpy as np
from _reference import STRESS_TUTORIAL_JOINTS, STRESS_TUTORIAL_SECTION

from ogr_infrablock.api.ops import OPERATIONS, call
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.core.messages import FieldError, ProjectError


def _new():
    workspace = Workspace()
    pid = call(workspace, "project_new")["project_id"]
    return workspace, pid


def _tutorial():
    """The tutorial of field stress through the API, its field used."""

    workspace, pid = _new()
    call(workspace, "section_set", project_id=pid, vertices=[list(v) for v in STRESS_TUTORIAL_SECTION])
    call(workspace, "excavation_set", project_id=pid, trend=120.0, plunge=0.0)
    call(workspace, "joints_set", project_id=pid,
         joints=[{"dip": dip, "dip_direction": direction, "property": "p1"} for dip, direction in STRESS_TUTORIAL_JOINTS],
         properties=[{"key": "p1", "name": "P1", "model": "mohr_coulomb",
                      "parameters": {"mohr_coulomb": [0.0, 30.0, 0.0]}}])
    call(workspace, "stress_set", project_id=pid, use=True, elements=100, sample_points=100,
         constant={"sigma1": 1000.0, "sigma2": 850.0, "sigma3": 750.0})
    return workspace, pid


def _refused(workspace, name, **arguments) -> ProjectError:
    try:
        call(workspace, name, **arguments)
    except ProjectError as error:
        return error
    raise AssertionError(f"{name} accepted {arguments}")


def test_rf24_the_operations_exist():
    assert {"stress_get", "stress_set", "stress_at", "wedge_stress_get"} <= set(OPERATIONS)


def test_rf24_the_field_is_read_and_set_in_one_step_that_undoes():
    workspace, pid = _new()
    got = call(workspace, "stress_get", project_id=pid)["stress"]
    assert got["use"] is False and got["type"] == "constant" and got["constant"]["sigma1"] == 1000.0
    done = call(workspace, "stress_set", project_id=pid, use=True, constant={"sigma1": 3000.0, "sigma2": 2000.0},
                poisson=0.3)
    assert done["stress"]["use"] and done["stress"]["constant"]["sigma1"] == 3000.0
    assert done["stress"]["constant"]["sigma3"] == 1000.0 and done["stress"]["poisson"] == 0.3
    steps = call(workspace, "history", project_id=pid)["steps"]
    assert steps[-1] == "Field stress"
    call(workspace, "undo", project_id=pid)
    assert call(workspace, "stress_get", project_id=pid)["stress"]["use"] is False


def test_rf5_a_field_that_is_not_one_is_refused_by_its_path_and_changes_nothing():
    workspace, pid = _new()
    before = call(workspace, "stress_get", project_id=pid)
    error = _refused(workspace, "stress_set", project_id=pid, constant={"sigma2": 2000.0})
    assert isinstance(error, FieldError) and error.path == "stress.constant.sigma2"
    error = _refused(workspace, "stress_set", project_id=pid, elements=10)
    assert isinstance(error, FieldError) and error.path == "stress.elements"
    assert call(workspace, "stress_get", project_id=pid) == before
    assert call(workspace, "history", project_id=pid)["steps"] == []


def test_rf24_the_wedges_carry_their_factors_of_safety_with_and_without_stress():
    workspace, pid = _tutorial()
    data = call(workspace, "wedges_get", project_id=pid)["wedges"]
    roof = next(w for w in data["wedges"] if w["number"] == 8)
    assert abs(roof["fs_with_stress"] - 1.165) < 0.005 and roof["fs_without_stress"] == 0.0
    assert roof["stress_governs"] and abs(roof["fs"] - roof["fs_with_stress"]) < 1e-12
    assert data["stress"]["acts"] and data["stress"]["elements"] == 100
    near = next(w for w in data["wedges"] if w["number"] == 9)
    assert near["fs_with_stress"] is None and not near["stress_governs"]
    codes = [n["code"] for n in data["notes"]]
    assert "stress.ends" in codes and "stress.pressure" in codes


def test_rf24_the_stresses_at_points_of_the_section():
    workspace, pid = _tutorial()
    answer = call(workspace, "stress_at", project_id=pid, points=[[47.5, 54.0], [47.5, 2000.0], [47.5, 58.5]])
    inside, far, roof = answer["stresses"]
    assert inside is None
    # far from the excavation: the field, σ1 vertical, σ3 East
    assert np.allclose(far["global"], np.diag([750.0, 850.0, 1000.0]), atol=0.2)
    principal = far["principal"]
    assert [round(p["value"]) for p in principal] == [1000, 850, 750]
    assert abs(principal[0]["plunge"] - 90.0) < 0.5 and abs(principal[2]["plunge"]) < 0.5
    assert abs(principal[2]["trend"] % 180.0 - 90.0) < 0.5
    # above the roof the horizontal stress concentrates: σx above the field's
    assert roof["local"][0][0] > far["local"][0][0]
    local, world = np.array(roof["local"]), np.array(roof["global"])
    assert abs(np.trace(local) - np.trace(world)) < 1e-9


def test_rf24_the_stresses_on_the_faces_of_a_perimeter_wedge():
    workspace, pid = _tutorial()
    faces = call(workspace, "wedge_stress_get", project_id=pid, number=8)["joints"]
    assert [f["joint"] for f in faces] == [1, 2, 3]
    wedges = call(workspace, "wedges_get", project_id=pid)["wedges"]["wedges"]
    roof = next(w for w in wedges if w["number"] == 8)
    for face, joint in zip(faces, roof["joints"]):
        assert abs(sum(face["areas"]) - joint["area"]) < 1e-9
        assert len(face["vertices"]) == len(face["normal_stress"]) == len(face["sigma1"])
        # the normal force of each joint is the sum of its normal stresses by their areas (with no tension here)
        force = sum(s * a for s, a in zip(face["normal_stress"], face["areas"]))
        assert abs(force - joint["normal_force"]) < 1e-6 * abs(force)
        for s1, s3, sn in zip(face["sigma1"], face["sigma3"], face["normal_stress"]):
            assert s3 - 1e-9 <= sn <= s1 + 1e-9
    error = _refused(workspace, "wedge_stress_get", project_id=pid, number=9)
    assert error.said.code == "stress.not_perimeter"


def test_without_the_field_stress_the_stresses_are_refused_saying_why():
    workspace, pid = _new()
    error = _refused(workspace, "stress_at", project_id=pid, points=[[0.0, 10.0]])
    assert error.said.code == "stress.not_used"
    call(workspace, "stress_set", project_id=pid, use=True, type="gravitational")
    call(workspace, "settings_set", project_id=pid, mode="shaft")
    error = _refused(workspace, "stress_at", project_id=pid, points=[[0.0, 10.0]])
    assert error.said.code == "stress.shaft"
    assert math.isfinite(1.0)
