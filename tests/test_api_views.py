# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 011, T4: the operations of the API on the display options, the annotations and the water on the faces of a
wedge (RF-17, RF-19, RF-21, RF-24), without a window. Every edit is one named step that undoes; a refused one leaves
the project as it was; nothing of them leaves the results out of date."""

from __future__ import annotations

import math
from pathlib import Path

from _gui import folder
from _reference import QUICK_START_SECTION

from ogr_infrablock.api.ops import OPERATIONS, call
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.core.messages import ProjectError


def _quick_start(water=None):
    workspace = Workspace()
    pid = call(workspace, "project_new")["project_id"]
    call(workspace, "section_set", project_id=pid, vertices=[list(v) for v in QUICK_START_SECTION])
    call(workspace, "excavation_set", project_id=pid, trend=45.0, plunge=0.0)
    smooth = {"key": "smooth", "name": "Smooth", "parameters": {"mohr_coulomb": [0.0, 20.0, 0.0]}}
    if water is not None:
        smooth["water"] = water
    call(workspace, "joints_set", project_id=pid,
         joints=[{"dip": 60.0, "dip_direction": 30.0, "property": "rough"},
                 {"dip": 60.0, "dip_direction": 150.0, "property": "smooth"},
                 {"dip": 60.0, "dip_direction": 270.0, "property": "smooth"}],
         properties=[{"key": "rough", "name": "Rough", "parameters": {"mohr_coulomb": [10.0, 35.0, 0.0]}}, smooth])
    return workspace, pid


def _refused(workspace, name, **arguments) -> ProjectError:
    try:
        call(workspace, name, **arguments)
    except ProjectError as error:
        return error
    raise AssertionError("not refused")


def _steps(workspace, pid) -> list[str]:
    return call(workspace, "history", project_id=pid)["steps"]


def test_the_operations_are_in_the_table():
    for name in ("views_get", "display_set", "annotation_add", "annotation_edit", "annotation_delete",
                 "annotations_shown", "wedge_water_get"):
        assert name in OPERATIONS, name


def test_rf19_the_display_options_are_set_in_one_step_that_undoes_and_leaves_the_results():
    workspace, pid = _quick_start()
    assert call(workspace, "views_get", project_id=pid)["views"]["display"]["grayscale"] is False
    call(workspace, "compute", project_id=pid)
    done = call(workspace, "display_set", project_id=pid, grayscale=True, projection="equal_area", end_bolt_size=150)
    display = done["views"]["display"]
    assert (display["grayscale"], display["projection"], display["end_bolt_size"]) == (True, "equal_area", 150)
    assert _steps(workspace, pid)[-1] == "Display options"
    assert not workspace.get(pid).out_of_date()  # decision 31: no result goes out of date
    call(workspace, "undo", project_id=pid)
    assert call(workspace, "views_get", project_id=pid)["views"]["display"]["grayscale"] is False
    error = _refused(workspace, "display_set", project_id=pid, background="#000000")
    assert error.said.code == "views.unknown_option" and error.said.fields["path"] == "display.background"
    error = _refused(workspace, "display_set", project_id=pid, excavation_opacity=2.0)
    assert error.said.fields["path"] == "display.excavation_opacity"
    assert call(workspace, "views_get", project_id=pid)["views"]["display"]["excavation_opacity"] == 0.25


def test_rf21_annotations_are_added_edited_hidden_and_deleted_each_in_one_step():
    workspace, pid = _quick_start()
    done = call(workspace, "annotation_add", project_id=pid, kind="dimension_length", points=[[0, 0], [3, 4]],
                style={"colour": "#ff0000"})
    assert done["number"] == 1 and _steps(workspace, pid)[-1] == "Add annotation"
    item = done["views"]["annotations"][0]
    assert item["style"]["colour"] == "#ff0000" and item["style"]["width"] == 1.5 and item["view"] == "section"
    call(workspace, "annotation_add", project_id=pid, kind="text", points=[[1, 1]], text="Roof wedge",
         view="perimeter")
    done = call(workspace, "annotation_edit", project_id=pid, number=1, points=[[0, 0], [6, 8]], decimals=1,
                style={"width": 3.0})
    item = done["views"]["annotations"][0]
    assert item["points"] == [[0.0, 0.0], [6.0, 8.0]] and item["decimals"] == 1
    assert item["style"] == {**item["style"], "colour": "#ff0000", "width": 3.0}
    assert _steps(workspace, pid)[-1] == "Edit annotation"
    done = call(workspace, "annotations_shown", project_id=pid, shown=False, view="perimeter")
    assert [a["hidden"] for a in done["views"]["annotations"]] == [False, True]
    assert _steps(workspace, pid)[-1] == "Hide annotations"
    done = call(workspace, "annotation_delete", project_id=pid, numbers=[1])
    assert [a["kind"] for a in done["views"]["annotations"]] == ["text"]
    assert _steps(workspace, pid)[-1] == "Delete annotations"
    call(workspace, "undo", project_id=pid)
    assert len(call(workspace, "views_get", project_id=pid)["views"]["annotations"]) == 2
    # refused: a point too few, a number that is not there, nothing to change, a kind changed
    assert _refused(workspace, "annotation_add", project_id=pid, kind="line", points=[[0, 0]]).said.code == \
        "annotation.points"
    assert _refused(workspace, "annotation_edit", project_id=pid, number=5, text="x").said.code == "annotation.no_item"
    assert _refused(workspace, "annotation_edit", project_id=pid, number=1).said.code == "annotation.none"
    assert _refused(workspace, "annotation_edit", project_id=pid, number=1, kind="text").said.fields["path"] == \
        "annotation.kind"
    assert len(call(workspace, "views_get", project_id=pid)["views"]["annotations"]) == 2


def test_rf21_an_image_keeps_its_path_and_its_path_relative_to_the_project():
    with folder() as where:
        workspace, pid = _quick_start()
        call(workspace, "project_save", project_id=pid, path=str(where / "tunnel.ogrib"))
        image = where / "figures" / "logo.png"
        done = call(workspace, "annotation_add", project_id=pid, kind="image", points=[[0, 0], [2, 1]],
                    image=str(image))
        kept = done["views"]["annotations"][0]["image"]
        assert kept["path"] == str(image) and Path(kept["relative"]) == Path("figures") / "logo.png"


def test_rf17_the_water_pressure_on_the_faces_of_a_wedge():
    workspace, pid = _quick_start(water={"type": "constant", "pressure": 25.0})
    faces = call(workspace, "wedge_water_get", project_id=pid, number=8)["joints"]
    assert [f["joint"] for f in faces] == [1, 2, 3] and [f["wet"] for f in faces] == [False, True, True]
    wedges = {w["number"]: w for w in call(workspace, "wedges_get", project_id=pid)["wedges"]["wedges"]}
    for face, joint in zip(faces, wedges[8]["joints"]):
        assert math.isclose(sum(face["areas"]), joint["area"], rel_tol=1e-9)
        expected = 25.0 if face["wet"] else 0.0
        assert all(math.isclose(p, expected) for p in face["pressure"])
        # the force of the water on the joint is the sum of the pressures by their areas (constant: exact)
        assert math.isclose(sum(p * a for p, a in zip(face["pressure"], face["areas"])), joint["water_force"],
                            rel_tol=1e-9, abs_tol=1e-9)
    # by elevation: u = γw (h − y) at each centroid, zero above the water level
    workspace, pid = _quick_start(water={"type": "elevation", "elevation": 318.0})
    faces = call(workspace, "wedge_water_get", project_id=pid, number=9)["joints"]
    from ogr_infrablock.core.excavation.frame import axes

    frame = axes(45.0, 0.0)
    for face in faces:
        for centroid, p in zip(face["centroids"], face["pressure"]):
            y = float(frame[1] @ centroid)
            assert math.isclose(p, max(0.0, 9.81 * (318.0 - y)), rel_tol=1e-6, abs_tol=1e-9) or not face["wet"]
    assert _refused(workspace, "wedge_water_get", project_id=pid, number=2).said.code == "wedge.unknown"
