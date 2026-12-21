# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 007, T6: the operations of the API on the water (RF-11, RF-20, RF-21), without a window.

The water of each joint property goes with ``joints_set``; the grid has its own operations. Every edit is one
named step of the history and recomputes; a refused one leaves the project as it was."""

from __future__ import annotations

import tempfile
from pathlib import Path

from ogr_infrablock.api.ops import call
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.core.messages import FieldError, ProjectError


def _new():
    workspace = Workspace()
    pid = call(workspace, "project_new")["project_id"]
    return workspace, pid


def _steps(workspace, pid) -> list[str]:
    return call(workspace, "history", project_id=pid)["steps"]


def _refused(workspace, name, **arguments) -> ProjectError:
    try:
        call(workspace, name, **arguments)
    except ProjectError as error:
        return error
    raise AssertionError(f"{name} accepted {arguments}")


def test_rf20_a_property_has_no_water_until_it_is_given_and_a_partial_one_takes_the_defaults():
    workspace, pid = _new()
    prop = call(workspace, "joints_get", project_id=pid)["joints"]["properties"][0]
    assert prop["water"] == {"type": "none", "pressure": 0.0, "elevation": 0.0, "distance": 0.0,
                             "zero_on_boundary": False}
    done = call(workspace, "joints_set", project_id=pid,
                properties=[{"key": "p1", "name": "Joint Property 1", "water": {"type": "constant", "pressure": 25.0}}])
    assert done["joints"]["properties"][0]["water"] == {"type": "constant", "pressure": 25.0, "elevation": 0.0,
                                                       "distance": 0.0, "zero_on_boundary": False}
    # the wedges carry it: the force of each joint is the pressure by its area
    wedges = call(workspace, "wedges_get", project_id=pid)["wedges"]["wedges"]
    joint = next(w for w in wedges if w["valid"])["joints"][0]
    assert abs(joint["water_force"] - 25.0 * joint["area"]) < 1e-9 * joint["water_force"]
    # a property given without water has none
    done = call(workspace, "joints_set", project_id=pid, properties=[{"key": "p1", "name": "Joint Property 1"}])
    assert done["joints"]["properties"][0]["water"]["type"] == "none"
    error = _refused(workspace, "joints_set", project_id=pid,
                     properties=[{"key": "p1", "name": "P", "water": {"type": "rain"}}])
    assert isinstance(error, FieldError) and error.path == "joints.properties[0].water.type"


def test_rf10_rf20_the_grid_is_read_and_set_in_one_step_that_undoes():
    workspace, pid = _new()
    got = call(workspace, "water_grid_get", project_id=pid)
    assert got["grid"] == {"kind": "pore_pressure", "method": "local_thin_plate_spline", "points": [],
                           "drained": False}
    assert got["count"] == 0 and got["quantity"] == "stress"
    done = call(workspace, "water_grid_set", project_id=pid, points=[[0, 0, 10], [5, 0, 20], [0, 5, 30]],
                kind="total_head", method="delaunay")
    assert done["grid"]["points"] == [[0.0, 0.0, 10.0], [5.0, 0.0, 20.0], [0.0, 5.0, 30.0]]
    assert done["quantity"] == "length" and _steps(workspace, pid)[-1] == "Water pressure grid"
    # only the method: the points stay
    done = call(workspace, "water_grid_set", project_id=pid, method="chugh")
    assert done["grid"]["method"] == "chugh" and done["count"] == 3
    call(workspace, "undo", project_id=pid)
    assert call(workspace, "water_grid_get", project_id=pid)["grid"]["method"] == "delaunay"


def test_rf21_a_grid_with_two_points_at_one_place_and_different_values_is_refused_and_nothing_changes():
    workspace, pid = _new()
    error = _refused(workspace, "water_grid_set", project_id=pid, points=[[0, 0, 1], [2, 2, 2], [0, 0, 3]])
    assert isinstance(error, FieldError) and error.said.code == "water.same_place"
    assert "rows 1 and 3" in error.said.english
    assert call(workspace, "water_grid_get", project_id=pid)["count"] == 0
    assert _refused(workspace, "water_grid_set", project_id=pid, kind="height").path == "water.grid.kind"


def test_rf11_a_grid_is_read_from_text_and_exported_with_its_units():
    workspace, pid = _new()
    folder = Path(tempfile.mkdtemp())
    source = folder / "grid.txt"
    source.write_text("x;y;u\n0;0;10,5\n4\t0\t20\n0 4 30\n", encoding="utf-8")
    read = call(workspace, "water_grid_read", path=str(source))
    assert read["points"] == [[0.0, 0.0, 10.5], [4.0, 0.0, 20.0], [0.0, 4.0, 30.0]] and read["count"] == 3
    call(workspace, "water_grid_set", project_id=pid, points=read["points"])
    target = folder / "out.csv"
    assert call(workspace, "water_grid_export", project_id=pid, path=str(target))["count"] == 3
    text = target.read_text(encoding="utf-8")
    assert text.splitlines()[0] == "X (m),Y (m),Pore pressure (kPa)"
    assert call(workspace, "water_grid_read", path=str(target))["points"] == read["points"]
    bad = folder / "bad.txt"
    bad.write_text("0 0 1\n1 2\n", encoding="utf-8")
    assert _refused(workspace, "water_grid_read", path=str(bad)).said.english.startswith("Line 2:")
    assert _refused(workspace, "water_grid_read", path=str(folder / "none.txt")).said.code == "file.cannot_read"
