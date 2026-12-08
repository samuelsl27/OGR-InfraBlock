# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 003, RF-4, RF-6, RF-8, RF-26, RF-28: the operations of the API on the axis, the data of the
excavation and the settings of the analysis, without a window.

Every change is one named step that undo takes back and recomputes what is out of date; a refused one
names its field and leaves the project as it was."""

from __future__ import annotations

from _fakes import CALLS, PERIMETER, analyses

from ogr_infrablock.api.ops import OPERATIONS, call
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.core.messages import FieldError, ProjectError


def _new(auto_compute: bool = True, defaults=None):
    workspace = Workspace(auto_compute=auto_compute)
    return workspace, call(workspace, "project_new", defaults=defaults)["project_id"]


def _refused(workspace, name, **arguments) -> ProjectError:
    try:
        call(workspace, name, **arguments)
    except ProjectError as error:
        return error
    raise AssertionError(f"{name} accepted {arguments}")


def _steps(workspace, pid) -> list[str]:
    return call(workspace, "history", project_id=pid)["steps"]


def test_get_gives_the_data_the_axis_in_use_and_its_axes():
    workspace, pid = _new()
    got = call(workspace, "excavation_get", project_id=pid)
    assert {"excavation_get", "excavation_set"} <= set(OPERATIONS)
    assert got["trend"] == 0.0 and got["plunge"] == 0.0 and got["mode"] == "tunnel"
    assert got["axis"] == {"trend": 0.0, "plunge": 0.0}
    assert got["axes"]["x"] == [1.0, 0.0, 0.0] and got["axes"]["y"][2] == 1.0
    assert got["length"] == {"on": False, "value": 50.0} and got["unit_weight"] == {"rock": 27.0, "water": 9.81}
    assert got["seismic"]["direction"] == "sliding" and got["minimum_size"]["weight"] == 1.0


def test_the_axis_is_one_step_tunnel_axis_and_the_trend_is_normalised():
    workspace, pid = _new()
    done = call(workspace, "excavation_set", project_id=pid, trend=-10.0, plunge=15.0)
    assert done["excavation"]["trend"] == 350.0 and done["excavation"]["plunge"] == 15.0
    assert _steps(workspace, pid) == ["Tunnel axis"] and done["modified"] is True
    call(workspace, "undo", project_id=pid)
    assert call(workspace, "excavation_get", project_id=pid)["trend"] == 0.0


def test_the_other_data_are_one_step_input_data():
    workspace, pid = _new()
    call(workspace, "excavation_set", project_id=pid, length_on=True, length=30.0, rock_unit_weight=26.0,
         seismic={"on": True, "direction": "local", "local": [0.0, -0.1, 0.0]},
         minimum_size={"on": True, "apex_angle": 5.0})
    got = call(workspace, "excavation_get", project_id=pid)
    assert got["length"] == {"on": True, "value": 30.0} and got["unit_weight"]["rock"] == 26.0
    assert got["seismic"]["on"] and got["seismic"]["local"] == [0.0, -0.1, 0.0]
    assert got["minimum_size"] == {"on": True, "weight": 1.0, "apex_angle": 5.0}
    assert _steps(workspace, pid) == ["Input data"]


def test_a_bad_value_names_its_field_and_changes_nothing():
    workspace, pid = _new()
    for arguments, path in (({"plunge": 95.0}, "excavation.plunge"), ({"length": -1.0}, "excavation.length.value"),
                            ({"seismic": {"coefficient": -0.2}}, "excavation.seismic.coefficient"),
                            ({"seismic": {"strength": 1.0}}, "excavation.seismic.strength")):
        error = _refused(workspace, "excavation_set", project_id=pid, **arguments)
        assert isinstance(error, FieldError) and error.path == path, (arguments, error.path)
    assert _steps(workspace, pid) == [] and not call(workspace, "project_summary", project_id=pid)["modified"]


def test_in_a_shaft_the_plunge_is_90_and_cannot_be_changed():
    workspace, pid = _new()
    call(workspace, "excavation_set", project_id=pid, trend=40.0, plunge=20.0)
    call(workspace, "settings_set", project_id=pid, mode="shaft")
    got = call(workspace, "excavation_get", project_id=pid)
    assert got["axis"] == {"trend": 40.0, "plunge": 90.0} and got["plunge"] == 20.0
    error = _refused(workspace, "excavation_set", project_id=pid, plunge=30.0)
    assert error.said.code == "excavation.shaft_plunge" and error.path == "excavation.plunge"
    call(workspace, "excavation_set", project_id=pid, trend=50.0, plunge=20.0)  # the same plunge: accepted
    call(workspace, "settings_set", project_id=pid, mode="tunnel")
    assert call(workspace, "excavation_get", project_id=pid)["axis"] == {"trend": 50.0, "plunge": 20.0}


def test_the_settings_carry_the_mode_the_end_wedges_the_design_fs_and_the_standard_in_one_step():
    workspace, pid = _new()
    mine = {"name": "Mine", "factors": [1.2] + [1.0] * 14}
    call(workspace, "settings_set", project_id=pid, mode="shaft", end_wedges=False, design_fs=1.5,
         standards=[mine], design_standard="Mine")
    got = call(workspace, "settings_get", project_id=pid)
    assert (got["mode"], got["end_wedges"], got["design_fs"]) == ("shaft", False, 1.5)
    assert got["design_standard"]["name"] == "Mine" and got["design_standard"]["factors"][0] == 1.2
    assert got["standards"] == [mine] and "eurocode_7_da2" in got["predefined_standards"]
    assert _steps(workspace, pid) == ["Project settings"]
    call(workspace, "settings_set", project_id=pid, design_standard="eurocode_7_da2")
    assert call(workspace, "settings_get", project_id=pid)["design_standard"]["predefined"] is True
    assert _refused(workspace, "settings_set", project_id=pid, design_standard="BS 8006").said.code == "standard.none"
    assert _refused(workspace, "settings_set", project_id=pid, design_fs=0.0).path == "analysis.design_fs"
    assert _refused(workspace, "settings_set", project_id=pid, mode="cavern").path == "analysis.mode"


def test_a_change_leaves_a_result_out_of_date_and_recomputes_it():
    with analyses(PERIMETER):
        workspace, pid = _new(auto_compute=False)
        call(workspace, "compute", project_id=pid)
        assert call(workspace, "project_summary", project_id=pid)["out_of_date"] == []
        call(workspace, "excavation_set", project_id=pid, trend=10.0)
        assert call(workspace, "project_summary", project_id=pid)["out_of_date"] == ["perimeter"]
        CALLS.clear()
        call(workspace, "excavation_set", project_id=pid, plunge=5.0, compute=True)
        assert CALLS == ["perimeter"] and call(workspace, "project_summary", project_id=pid)["out_of_date"] == []
        # a datum that does not act leaves the result current (RF-27)
        call(workspace, "excavation_set", project_id=pid, length=20.0)
        assert call(workspace, "project_summary", project_id=pid)["out_of_date"] == []


def test_a_new_project_takes_the_analysis_the_user_made_the_default():
    workspace, pid = _new(defaults={"units": "metric_kpa", "analysis": {
        "mode": "shaft", "end_wedges": False, "design_fs": 1.3,
        "design_standard": {"name": "eurocode_7_da1_c1", "predefined": True,
                            "factors": [1.35, 1.0, 1.5, 0.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.1, 1.1, 1.1, 1.0, 1.0, 1.0]},
        "standards": []}})
    got = call(workspace, "settings_get", project_id=pid)
    assert (got["mode"], got["end_wedges"], got["design_fs"]) == ("shaft", False, 1.3)
    assert got["design_standard"]["name"] == "eurocode_7_da1_c1"
