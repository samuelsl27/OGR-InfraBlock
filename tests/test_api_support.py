# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 009, T7: the operations of the API on the support (RF-19, RF-28, RF-31, RF-33), without a window.

Every edit is one named step of the history and recomputes; a refused one leaves the project as it was."""

from __future__ import annotations

from _reference import QUICK_START_SECTION, SUPPORT_TUTORIAL, SUPPORT_TUTORIAL_POINTS

from ogr_infrablock.api.ops import OPERATIONS, call
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.core.messages import ProjectError

START, END = (list(p) for p in SUPPORT_TUTORIAL_POINTS)


def _quick_start():
    """The quick-start tutorial through the API."""

    workspace = Workspace()
    pid = call(workspace, "project_new")["project_id"]
    call(workspace, "section_set", project_id=pid, vertices=[list(v) for v in QUICK_START_SECTION])
    call(workspace, "excavation_set", project_id=pid, trend=45.0, plunge=0.0)
    call(workspace, "joints_set", project_id=pid,
         joints=[{"dip": 60.0, "dip_direction": 30.0, "property": "rough"},
                 {"dip": 60.0, "dip_direction": 150.0, "property": "smooth"},
                 {"dip": 60.0, "dip_direction": 270.0, "property": "smooth"}],
         properties=[{"key": "rough", "name": "Rough", "model": "mohr_coulomb",
                      "parameters": {"mohr_coulomb": [10.0, 35.0, 0.0]}},
                     {"key": "smooth", "name": "Smooth", "model": "mohr_coulomb",
                      "parameters": {"mohr_coulomb": [0.0, 20.0, 0.0]}}])
    return workspace, pid


def _refused(workspace, name, **arguments) -> ProjectError:
    before = call(workspace, "support_get", project_id=arguments["project_id"])["support"]
    try:
        call(workspace, name, **arguments)
    except ProjectError as error:
        assert call(workspace, "support_get", project_id=arguments["project_id"])["support"] == before
        return error
    raise AssertionError(f"{name} accepted {arguments}")


def _fs(workspace, pid) -> dict[int, float]:
    return {w["number"]: w["fs"] for w in call(workspace, "wedges_get", project_id=pid)["wedges"]["wedges"]}


def test_rf33_the_operations_exist():
    assert {"support_get", "support_properties_set", "support_add", "support_edit", "support_delete",
            "end_support_set", "support_bolts"} <= set(OPERATIONS)


def test_rf33_a_pattern_is_added_edited_and_deleted_each_in_one_step_that_undoes():
    workspace, pid = _quick_start()
    got = call(workspace, "support_get", project_id=pid)
    assert got["support"]["patterns"] == [] and len(got["support"]["bolt_properties"]) == 1
    # RF-9: the largest apex height of the perimeter wedges (the floor wedge of the tutorial, 5.00 m; capture 059)
    assert abs(got["max_apex_height"]["perimeter"] - 4.9972443650966625) < 1e-9
    done = call(workspace, "support_add", project_id=pid, kind="patterns", item={"length": 5.0, "start": START,
                                                                                   "end": END})
    assert done["number"] == 1 and done["support"]["patterns"][0]["in_plane_spacing"] == 1.5
    assert done["undo"] == "Add bolt pattern"
    fs = _fs(workspace, pid)
    for number, expected in SUPPORT_TUTORIAL["mechanical 1.5 x 2.5"].items():
        assert abs(fs[number] - expected) < 5e-4
    done = call(workspace, "support_edit", project_id=pid, kind="patterns", number=1,
                item={"in_plane_spacing": 2.0, "out_of_plane_spacing": 2.0})
    assert done["undo"] == "Edit bolt pattern" and done["support"]["patterns"][0]["length"] == 5.0
    fs = _fs(workspace, pid)
    for number, expected in SUPPORT_TUTORIAL["mechanical 2 x 2"].items():
        assert abs(fs[number] - expected) < 5e-4
    bolts = call(workspace, "support_bolts", project_id=pid, number=8)["bolts"]
    assert bolts and all(b["wedge"] == 8 and b["source"] == "pattern" for b in bolts)
    call(workspace, "support_delete", project_id=pid, items=[["patterns", 1]])
    assert call(workspace, "support_get", project_id=pid)["support"]["patterns"] == []
    assert call(workspace, "support_bolts", project_id=pid)["bolts"] == []
    call(workspace, "undo", project_id=pid)
    assert len(call(workspace, "support_get", project_id=pid)["support"]["patterns"]) == 1


def test_rf19_an_overlapping_pressure_is_refused_saying_with_which_and_where():
    workspace, pid = _quick_start()
    call(workspace, "support_add", project_id=pid, kind="pressures",
         item={"magnitude": 50.0, "start": [277.5, 306.0], "end": [277.5, 317.0]})
    error = _refused(workspace, "support_add", project_id=pid, kind="pressures", item={"whole": True})
    assert error.said.code == "support.overlap" and error.said.fields["number"] == 1
    assert error.stretch[0] == (277.5, 306.0) and error.stretch[-1] == (277.5, 317.0)
    # one that only touches its end is no overlap
    call(workspace, "support_add", project_id=pid, kind="pressures",
         item={"magnitude": 20.0, "start": [277.5, 317.0], "end": [264.5, 317.0]})
    # an edit that makes it overlap is refused too
    _refused(workspace, "support_edit", project_id=pid, kind="pressures", number=2, item={"start": [277.5, 310.0]})


def test_rf31_a_property_in_use_cannot_be_deleted_and_names_and_new_ones_can_be_set():
    workspace, pid = _quick_start()
    call(workspace, "support_add", project_id=pid, kind="spot_bolts", item={"point": [271.0, 320.0]})
    support = call(workspace, "support_get", project_id=pid)["support"]
    cable = {**support["bolt_properties"][0], "key": "cable", "name": "Cable", "type": "cable_bolt"}
    error = _refused(workspace, "support_properties_set", project_id=pid, bolt_properties=[cable])
    assert error.said.code == "support.in_use" and error.said.fields["name"] == "Bolt Property 1"
    done = call(workspace, "support_properties_set", project_id=pid,
                bolt_properties=[support["bolt_properties"][0], cable])
    assert [p["key"] for p in done["support"]["bolt_properties"]] == ["bolt1", "cable"]
    assert done["undo"] == "Support properties"
    # an item with a property that does not exist is refused by its path
    error = _refused(workspace, "support_add", project_id=pid, kind="spot_bolts",
                     item={"property": "nothing", "point": [271.0, 320.0]})
    assert error.said.code == "support.unknown_property"
    # a wrong kind, number or datum is refused by its path
    assert _refused(workspace, "support_add", project_id=pid, kind="bolts", item={}).said.code == "support.kind"
    assert _refused(workspace, "support_edit", project_id=pid, kind="spot_bolts", number=3,
                    item={}).said.code == "support.no_item"
    assert _refused(workspace, "support_add", project_id=pid, kind="patterns",
                    item={"length": -1.0}).path == "item.length"


def test_rf16_the_end_shotcrete_and_pressure_are_set_in_one_step():
    workspace, pid = _quick_start()
    before = _fs(workspace, pid)
    done = call(workspace, "end_support_set", project_id=pid, shotcrete=["shotcrete1"],
                pressure={"applied": True, "magnitude": 50.0})
    assert done["support"]["end_shotcrete"] == ["shotcrete1"] and done["support"]["end_pressure"]["applied"]
    assert done["undo"] == "End support"
    after = _fs(workspace, pid)
    assert after[9] > before[9] and after[10] > before[10] and after[8] == before[8]
    assert _refused(workspace, "end_support_set", project_id=pid, shotcrete=["nothing"]).said.code == \
        "support.unknown_property"


def test_rf28_deleting_the_section_deletes_the_support_installed_and_keeps_the_properties():
    workspace, pid = _quick_start()
    call(workspace, "support_add", project_id=pid, kind="patterns", item={"start": START, "end": END})
    call(workspace, "end_support_set", project_id=pid, pressure={"applied": True})
    call(workspace, "section_delete", project_id=pid)
    support = call(workspace, "support_get", project_id=pid)["support"]
    assert support["patterns"] == [] and not support["end_pressure"]["applied"]
    assert len(support["bolt_properties"]) == 1
    # without a section nothing can be installed
    assert _refused(workspace, "support_add", project_id=pid, kind="patterns", item={}).said.code == \
        "support.no_section"
    # one step brings both back
    call(workspace, "undo", project_id=pid)
    support = call(workspace, "support_get", project_id=pid)["support"]
    assert len(support["patterns"]) == 1 and support["end_pressure"]["applied"]


def test_rf28_the_support_follows_the_vertices_moved_by_projection():
    workspace, pid = _quick_start()
    call(workspace, "support_add", project_id=pid, kind="patterns", item={"length": 5.0, "start": START, "end": END})
    before = _fs(workspace, pid)
    # the floor step moved: the pattern keeps its points, projected on the new contour, and still computes
    call(workspace, "section_move_vertices", project_id=pid, vertices=[2, 3], dx=-0.5, dy=0.0)
    after = _fs(workspace, pid)
    assert set(after) == set(before) and len(call(workspace, "support_get", project_id=pid)["support"]["patterns"]) == 1
