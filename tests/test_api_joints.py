# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 004, RF-8, RF-13, RF-27, RF-29, RF-31: the operations of the API on the joints, the combination,
the joint properties and the import of joints, without a window.

Every change is one named step that undo takes back and recomputes what is out of date (only when the
joints of the combination change: RF-14, RF-32); a refused one names its field and leaves the project as it
was."""

from __future__ import annotations

import copy
import json

from _fakes import CALLS, PERIMETER, analyses
from _joint_files import archive, data_text, folder, pole, results, views_text, write

from ogr_infrablock.api.ops import OPERATIONS, call
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.core.messages import FieldError, ProjectError


def _new(auto_compute: bool = True):
    workspace = Workspace(auto_compute=auto_compute)
    return workspace, call(workspace, "project_new")["project_id"]


def _refused(workspace, name, **arguments) -> ProjectError:
    try:
        call(workspace, name, **arguments)
    except ProjectError as error:
        return error
    raise AssertionError(f"{name} accepted {arguments}")


def _steps(workspace, pid) -> list[str]:
    return call(workspace, "history", project_id=pid)["steps"]


FIVE = [{"dip": 45.0, "dip_direction": 180.0}, {"dip": 45.0, "dip_direction": 60.0},
        {"dip": 45.0, "dip_direction": 300.0}, {"dip": 50.0, "dip_direction": 180.0},
        {"dip": 55.0, "dip_direction": 5.0}]


# ------------------------------------------------------------ T6: get, set and the combination


def test_get_gives_the_joints_the_combination_the_properties_and_how_many_combinations():
    workspace, pid = _new()
    assert {"joints_get", "joints_set", "joints_combination", "input_data_set", "joints_import_read",
            "joints_import"} <= set(OPERATIONS)
    got = call(workspace, "joints_get", project_id=pid)["joints"]
    assert [(j["dip"], j["dip_direction"], j["property"]) for j in got["joints"]] == \
        [(45.0, 180.0, "p1"), (45.0, 60.0, "p1"), (45.0, 300.0, "p1")]
    assert got["combination"] == [1, 2, 3] and got["combinations"] == 1 and got["position"] == 1
    assert got["properties"][0]["name"] == "Joint Property 1" and got["parallel"] == []


def test_setting_the_joints_is_one_step_and_undo_takes_it_back():
    workspace, pid = _new()
    done = call(workspace, "joints_set", project_id=pid, joints=FIVE, combination=[1, 4, 5])
    got = done["joints"]
    assert got["count"] == 5 and got["combinations"] == 10 and got["combination"] == [1, 4, 5]
    assert got["position"] == 6 and all(j["property"] == "p1" for j in got["joints"]), "the first property"
    assert _steps(workspace, pid) == ["Joints"] and done["modified"] is True
    call(workspace, "undo", project_id=pid)
    assert call(workspace, "joints_get", project_id=pid)["joints"]["count"] == 3


def test_a_property_can_be_given_with_only_its_key_and_name():
    workspace, pid = _new()
    call(workspace, "joints_set", project_id=pid,
         properties=[{"key": "p1", "name": "Rough"}, {"key": "p2", "name": "Smooth", "model": "barton_bandis",
                                                       "parameters": {"barton_bandis": [5.0, 20000.0, 25.0]}}])
    got = call(workspace, "joints_get", project_id=pid)["joints"]["properties"]
    assert got[0]["parameters"]["mohr_coulomb"] == [0.0, 35.0, 0.0], "the defaults of OGR-CoreBlock 005"
    assert got[1]["parameters"]["barton_bandis"] == [5.0, 20000.0, 25.0] and got[1]["waviness"] == 0.0


def test_a_bad_value_names_its_field_and_changes_nothing():
    workspace, pid = _new()
    for arguments, path in (({"joints": FIVE[:2]}, "joints.joints"),
                            ({"joints": [{"dip": 95.0, "dip_direction": 0.0}] + FIVE[1:]}, "joints.joints[0].dip"),
                            ({"combination": [1, 2, 2]}, "joints.combination"),
                            ({"combination": [1, 2, 4]}, "joints.combination")):
        error = _refused(workspace, "joints_set", project_id=pid, **arguments)
        assert isinstance(error, FieldError) and error.path == path, (arguments, error.path)
    assert _steps(workspace, pid) == [] and not call(workspace, "project_summary", project_id=pid)["modified"]


def test_taking_away_a_property_in_use_says_which_joints_use_it():
    workspace, pid = _new()
    second = {"key": "p2", "name": "Smooth"}
    joints = copy.deepcopy(FIVE)
    joints[1]["property"] = joints[4]["property"] = "p2"
    call(workspace, "joints_set", project_id=pid, joints=joints,
         properties=[{"key": "p1", "name": "Rough"}, second])
    error = _refused(workspace, "joints_set", project_id=pid, properties=[{"key": "p1", "name": "Rough"}])
    assert error.said.code == "joints.property_unknown" and error.said.fields["joints"] == "2, 5"
    assert error.said.fields["key"] == "p2"


def test_the_combination_goes_to_the_next_and_the_previous_one_step_each():
    workspace, pid = _new()
    call(workspace, "joints_set", project_id=pid, joints=FIVE)
    seen = []
    for _ in range(10):
        seen.append(tuple(call(workspace, "joints_get", project_id=pid)["joints"]["combination"]))
        call(workspace, "joints_combination", project_id=pid, step=1)
    assert len(set(seen)) == 10 and seen[0] == (1, 2, 3) and seen[-1] == (3, 4, 5)
    assert call(workspace, "joints_get", project_id=pid)["joints"]["combination"] == [1, 2, 3]
    call(workspace, "joints_combination", project_id=pid, step=-1)
    assert call(workspace, "joints_get", project_id=pid)["joints"]["combination"] == [3, 4, 5]
    assert _steps(workspace, pid) == ["Joints"] + ["Joint combination"] * 11
    call(workspace, "joints_combination", project_id=pid, combination=[5, 1, 2])
    assert call(workspace, "joints_get", project_id=pid)["joints"]["combination"] == [5, 1, 2]


def test_with_three_joints_there_is_no_other_combination_to_go_to():
    workspace, pid = _new()
    error = _refused(workspace, "joints_combination", project_id=pid, step=1)
    assert error.said.code == "joints.no_other_combination" and _steps(workspace, pid) == []


def test_parallel_joints_of_the_combination_are_said():
    workspace, pid = _new()
    joints = copy.deepcopy(FIVE)
    joints[3]["dip"] = 45.0
    call(workspace, "joints_set", project_id=pid, joints=joints, combination=[4, 2, 1])
    (said,) = call(workspace, "joints_get", project_id=pid)["joints"]["parallel"]
    assert said["code"] == "joints.parallel" and said["message"] == "Joints 4 and 1 are parallel: they form no wedge"


def test_only_a_change_of_the_joints_of_the_combination_leaves_the_results_out_of_date():
    with analyses(PERIMETER):
        workspace, pid = _new(auto_compute=False)
        call(workspace, "joints_set", project_id=pid, joints=FIVE)
        call(workspace, "compute", project_id=pid)
        changed = copy.deepcopy(FIVE)
        changed[4]["dip"] = 70.0  # J5 is out of the combination 1-2-3
        call(workspace, "joints_set", project_id=pid, joints=changed)
        assert call(workspace, "project_summary", project_id=pid)["out_of_date"] == []
        call(workspace, "joints_combination", project_id=pid, step=1)
        assert call(workspace, "project_summary", project_id=pid)["out_of_date"] == ["perimeter"]
        CALLS.clear()
        call(workspace, "joints_combination", project_id=pid, step=1, compute=True)
        assert CALLS == ["perimeter"]


# ------------------------------------------------------------ T7: input data in one step, and the import


def test_the_dialog_of_input_data_puts_the_axis_and_the_joints_in_one_step():
    workspace, pid = _new()
    call(workspace, "input_data_set", project_id=pid, excavation={"trend": 30.0, "seismic": {"on": True}},
         joints={"joints": FIVE, "combination": [2, 3, 5]})
    assert call(workspace, "excavation_get", project_id=pid)["trend"] == 30.0
    assert call(workspace, "joints_get", project_id=pid)["joints"]["combination"] == [2, 3, 5]
    assert _steps(workspace, pid) == ["Input data"]
    error = _refused(workspace, "input_data_set", project_id=pid, excavation={"plunge": 100.0},
                     joints={"combination": [1, 2, 3]})
    assert error.path == "excavation.plunge" and _steps(workspace, pid) == ["Input data"]
    assert _refused(workspace, "input_data_set", project_id=pid, joints={"combination": [1, 1, 3]}).path == \
        "joints.combination"


def _file(where):
    rows = [["40.0", "250.0", "1"], ["42.0", "252.0", "1"], ["70.0", "10.0", "2"], ["71.0", "12.0", "2"],
            ["20.0", "100.0", ""], ["x", "1", ""]]
    return write(where, "survey.zzz", archive([
        ("a", data_text(rows, columns=("Dip", "Dip Direction", "Set"))),
        ("b", views_text(sets=((1, "Bedding"), (2, "Joint set B")), user_planes=((1, "pit slope", 315, 45),)))]))


def test_a_file_of_joints_is_read_without_a_project():
    workspace = Workspace()
    with folder() as where:
        read = call(workspace, "joints_import_read", path=str(_file(where)))
    assert [(s["name"], s["poles"]) for s in read["sets"]] == [("Bedding", 2), ("Joint set B", 2)]
    assert read["planes"] == 5 and len(read["user_planes"]) == 1
    assert [s["message"] for s in read["skipped"]] == ["Line " + s["fields"]["line"] + ": the orientation is not a number"
                                                       for s in read["skipped"]]
    assert read["not_imported"] and read["source"] == "archive"


def test_decision17_a_results_file_is_read_and_imported_and_the_answer_is_strict_json():
    """The minimum bias angle and a bad weight are NaN in OGR-CoreBlock: neither gets out to the answers or the file."""

    workspace, pid = _new()
    poles = [pole(40.0, 250.0, "A"), pole(42.0, 252.0, "A", weight=0.0), pole(70.0, 10.0, "B"), pole(72.0, 14.0, "B")]
    with folder() as where:
        path = str(write(where, "r.zzz", results(poles, sets=("A", "B"))))
        for weighted in (False, True):
            read = call(workspace, "joints_import_read", path=path, weighted=weighted)
            json.dumps(read, allow_nan=False)
            assert read["source"] == "results" and read["declination"] == 0.0 and read["planes"] == 4
            assert [s["dip"] is None for s in read["sets"]] == [weighted, False]
            assert [n["message"][:7] for n in read["notices"]] == ["Pole 2:"]
        done = call(workspace, "joints_import", project_id=pid, path=path, kinds=["sets"], weighted=True, fisher=True)
        assert done["added"] == 1
        assert [n["code"] for n in done["notes"]] == ["import.set_weight_invalid"]  # decision 18
        json.dumps(call(workspace, "joints_get", project_id=pid), allow_nan=False)


def test_importing_is_one_step_with_what_was_added_and_left_out():
    workspace, pid = _new()
    with folder() as where:
        path = str(_file(where))
        done = call(workspace, "joints_import", project_id=pid, path=path, kinds=["sets", "user_planes"],
                    replace=False)
        assert done["added"] == 3 and done["left_out"] == 0
        got = call(workspace, "joints_get", project_id=pid)["joints"]
        assert got["count"] == 6 and got["combination"] == [1, 2, 3]
        assert _steps(workspace, pid) == ["Import joints"]
        call(workspace, "joints_import", project_id=pid, path=path, kinds=["planes"], replace=True)
        got = call(workspace, "joints_get", project_id=pid)["joints"]
        assert got["count"] == 5 and got["combination"] == [1, 2, 3]
        error = _refused(workspace, "joints_import", project_id=pid, path=path, kinds=["user_planes"], replace=True)
        assert error.said.code == "import.too_few" and _steps(workspace, pid) == ["Import joints"] * 2
        bad = write(where, "notes.txt", "nothing here\n")
        assert _refused(workspace, "joints_import", project_id=pid, path=str(bad)).said.code == "import.unknown"
