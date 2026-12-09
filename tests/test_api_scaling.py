# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 010, T6: the operations of the API on the scaling and the filters (RF-3 to RF-5, RF-9, RF-12, RF-13, RF-17),
without a window, on the quick-start tutorial. Every edit is one named step of the history that undoes and
recomputes; a refused one leaves the project as it was."""

from __future__ import annotations

import math

from _reference import QUICK_START_CURRENT, QUICK_START_SECTION

from ogr_infrablock.api.ops import OPERATIONS, call
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.core.messages import FieldError


def _quick_start():
    workspace = Workspace()
    pid = call(workspace, "project_new")["project_id"]
    call(workspace, "section_set", project_id=pid, vertices=[list(v) for v in QUICK_START_SECTION])
    call(workspace, "excavation_set", project_id=pid, trend=45.0, plunge=0.0)
    call(workspace, "joints_set", project_id=pid,
         joints=[{"dip": 60.0, "dip_direction": 30.0, "property": "rough"},
                 {"dip": 60.0, "dip_direction": 150.0, "property": "smooth"},
                 {"dip": 60.0, "dip_direction": 270.0, "property": "smooth"}],
         properties=[{"key": "rough", "name": "Rough", "parameters": {"mohr_coulomb": [10.0, 35.0, 0.0]}},
                     {"key": "smooth", "name": "Smooth", "parameters": {"mohr_coulomb": [0.0, 20.0, 0.0]}}])
    return workspace, pid


def _wedges(workspace, pid) -> dict:
    return {w["number"]: w for w in call(workspace, "wedges_get", project_id=pid)["wedges"]["wedges"]}


def test_the_operations_are_in_the_table():
    for name in ("scaling_get", "scaling_set", "scaling_maximize", "filter_get", "filter_set"):
        assert name in OPERATIONS, name


def test_rf5_the_current_values_are_the_largest_of_the_wedges_and_which_has_each():
    workspace, pid = _quick_start()
    got = call(workspace, "scaling_get", project_id=pid)
    everyone = got["current"]["all"]
    for k in range(3):
        assert math.isclose(everyone["trace"][k]["value"], QUICK_START_CURRENT["trace"][k], rel_tol=1e-5)
    assert everyone["trace"][0]["wedge"] == 1 and everyone["volume"]["wedge"] == 1
    assert math.isclose(everyone["exposed_area"]["value"], QUICK_START_CURRENT["exposed_area"], rel_tol=1e-5)
    assert everyone["exposed_area"]["wedge"] == 6 and everyone["z_length"]["wedge"] == 6
    # one wedge: its own values; an end wedge has no length along the axis
    eight = got["current"]["wedges"]["8"]
    assert math.isclose(eight["volume"], 39.14782639214835, rel_tol=1e-9)
    assert got["current"]["wedges"]["9"]["z_length"] is None
    assert got["scaling"]["all"]["volume"] == {"on": False, "value": None}
    assert all(w["scale_factor"] == 1.0 and w["scaled_by"] is None for w in got["wedges"])


def test_rf4_rf6_limits_for_all_and_for_one_wedge_are_steps_that_undo():
    workspace, pid = _quick_start()
    before = _wedges(workspace, pid)
    done = call(workspace, "scaling_set", project_id=pid, target="all", limits={"volume": {"on": True, "value": 38.0}})
    assert done["scaling"]["all"]["volume"] == {"on": True, "value": 38.0}
    after = _wedges(workspace, pid)
    assert after[1]["scale_factor"] < 1.0 and after[1]["scaled_by"] == {"parameter": "volume", "joint": None}
    assert math.isclose(after[1]["volume"], 38.0, rel_tol=1e-9)
    assert after[3]["scale_factor"] == 1.0  # 36.97 m³: within the limit
    call(workspace, "scaling_set", project_id=pid, target=8,
         limits={"trace": [None, {"on": True, "value": 4.0}, None]})
    own = _wedges(workspace, pid)[8]
    assert own["scaled_by"] == {"parameter": "trace_length", "joint": 2}
    assert abs(own["joints"][1]["trace"] - 4.0) < 1e-8
    history = call(workspace, "history", project_id=pid)
    assert history["steps"][-2:] == ["Scale wedges", "Scale wedges"]
    call(workspace, "undo", project_id=pid)
    call(workspace, "undo", project_id=pid)
    assert _wedges(workspace, pid)[1]["volume"] == before[1]["volume"]


def test_rf4_a_bad_limit_is_refused_by_its_path_and_changes_nothing():
    workspace, pid = _quick_start()
    for target, limits, path in (("all", {"volume": {"on": True, "value": -2.0}}, "scaling.all.volume.value"),
                                 (8, {"weight": {"on": True, "value": None}}, "scaling.wedges.8.weight.value"),
                                 (11, {"volume": {"on": True, "value": 2.0}}, "scaling.wedges.11"),
                                 ("all", {"mass": {"on": True, "value": 2.0}}, "scaling.all.mass")):
        try:
            call(workspace, "scaling_set", project_id=pid, target=target, limits=limits)
        except FieldError as error:
            assert error.path.startswith(path), error.path
        else:
            raise AssertionError(f"{limits} was accepted")
    assert call(workspace, "scaling_get", project_id=pid)["scaling"]["wedges"] == {}


def test_rf9_maximize_unticks_every_limit_in_one_step_and_keeps_the_continuity():
    workspace, pid = _quick_start()
    call(workspace, "joints_set", project_id=pid,
         properties=[{"key": "rough", "name": "Rough", "parameters": {"mohr_coulomb": [10.0, 35.0, 0.0]},
                      "continuity": {"type": "trace_length", "value": 9.0}},
                     {"key": "smooth", "name": "Smooth", "parameters": {"mohr_coulomb": [0.0, 20.0, 0.0]}}])
    call(workspace, "scaling_set", project_id=pid, target="all", limits={"volume": {"on": True, "value": 5.0}})
    call(workspace, "scaling_set", project_id=pid, target=3, limits={"apex_height": {"on": True, "value": 1.0}})
    done = call(workspace, "scaling_maximize", project_id=pid)
    assert done["scaling"]["all"]["volume"] == {"on": False, "value": 5.0}
    assert done["scaling"]["wedges"]["3"]["apex_height"] == {"on": False, "value": 1.0}
    wedges = _wedges(workspace, pid)
    # the continuity of J1 (a trace of 9 m) still scales
    assert wedges[1]["scaled_by"] == {"parameter": "trace_length", "joint": 1}
    assert call(workspace, "history", project_id=pid)["steps"][-1] == "Maximize wedges"
    call(workspace, "undo", project_id=pid)
    assert call(workspace, "scaling_get", project_id=pid)["scaling"]["all"]["volume"]["on"]


def test_rf1_the_continuity_goes_with_the_joint_properties():
    workspace, pid = _quick_start()
    properties = call(workspace, "joints_get", project_id=pid)["joints"]["properties"]
    assert properties[0]["continuity"] == {"type": "infinite", "value": 5.0}
    call(workspace, "joints_set", project_id=pid,
         properties=[{**properties[0], "continuity": {"type": "persistence"}}, properties[1]])
    got = call(workspace, "joints_get", project_id=pid)["joints"]["properties"][0]
    assert got["continuity"] == {"type": "persistence", "value": 5.0}  # the value it had, kept
    assert all(max(j["persistence"] for j in w["joints"][:1]) <= 5.0 + 1e-8 for w in _wedges(workspace, pid).values())


def test_rf12_rf13_the_filters_are_read_and_set_in_one_step():
    workspace, pid = _quick_start()
    got = call(workspace, "filter_get", project_id=pid)["filter"]
    assert got["modes"]["apply"] is False and got["codes"]["allow"] == [True] * 8
    done = call(workspace, "filter_set", project_id=pid, modes_on=True, modes={"falling": False})
    assert done["filter"]["modes"]["falling"] is False and done["filter"]["modes"]["stable"] is True
    wedges = _wedges(workspace, pid)
    assert not wedges[8]["valid"] and wedges[8]["reason"]["code"] == "wedge.filtered_mode_falling"
    call(workspace, "filter_set", project_id=pid, codes_on=True, codes=[True] * 5 + [False, True, True])
    assert not _wedges(workspace, pid)[6]["valid"]
    assert call(workspace, "history", project_id=pid)["steps"][-1] == "Failure mode filter"
    try:
        call(workspace, "filter_set", project_id=pid, codes=[True] * 7)
    except FieldError as error:
        assert error.path == "filter.codes.allow"
    else:
        raise AssertionError("seven codes were accepted")
    call(workspace, "undo", project_id=pid)
    assert _wedges(workspace, pid)[6]["valid"]


def test_rf11_the_limits_of_several_targets_go_in_one_step():
    workspace, pid = _quick_start()
    steps = len(call(workspace, "history", project_id=pid)["steps"])
    call(workspace, "scaling_set", project_id=pid,
         targets={"all": {"volume": {"on": True, "value": 40.0}}, "8": {"apex_height": {"on": True, "value": 1.0}}})
    got = call(workspace, "scaling_get", project_id=pid)
    assert got["scaling"]["all"]["volume"]["on"] and got["scaling"]["wedges"]["8"]["apex_height"]["on"]
    assert len(call(workspace, "history", project_id=pid)["steps"]) == steps + 1
