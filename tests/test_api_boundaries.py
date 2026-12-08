# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 006: the operations of the API on the surfaces and planes (RF-8, RF-14, RF-17, RF-24, RF-28, RF-30),
without a window.

Every edit is one named step of the history and recomputes; a refused one leaves the project as it was."""

from __future__ import annotations

import tempfile
from pathlib import Path

from _reference import GROUND_TUTORIAL_DXF, GROUND_TUTORIAL_LINE, GROUND_TUTORIAL_SECTION, private_examples

from ogr_infrablock.api.ops import call
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.core.messages import FieldError, ProjectError
from ogr_infrablock.core.section.boundaries import SurfaceError


def _new():
    workspace = Workspace()
    pid = call(workspace, "project_new")["project_id"]
    call(workspace, "section_set", project_id=pid, vertices=[list(p) for p in GROUND_TUTORIAL_SECTION])
    return workspace, pid


def _steps(workspace, pid) -> list[str]:
    return call(workspace, "history", project_id=pid)["steps"]


def _refused(workspace, name, **arguments) -> ProjectError:
    try:
        call(workspace, name, **arguments)
    except ProjectError as error:
        return error
    raise AssertionError(f"{name} accepted {arguments}")


def test_a_new_project_has_no_surface_and_the_planes_off():
    workspace, pid = _new()
    got = call(workspace, "boundaries_get", project_id=pid)
    assert got["ground_surface"] is None and got["truncation_surface"] is None
    assert got["near_end_plane"] == got["far_end_plane"] == got["ground_plane"] == {"on": False, "distance": 1.0}


def test_rf8_putting_a_ground_surface_is_one_step_and_a_second_replaces_it():
    workspace, pid = _new()
    done = call(workspace, "surface_set", project_id=pid, kind="ground", vertices=[list(p) for p in GROUND_TUTORIAL_LINE])
    assert done["boundaries"]["ground_surface"] == {"vertices": [[25.0, 65.0], [70.0, 65.0]]}
    assert done["replaced"] is False and done["notes"] == []
    # the default joints form a roof wedge lower than this line: nothing is cut
    wedges = call(workspace, "wedges_get", project_id=pid)["wedges"]["wedges"]
    assert all(w["truncated_by"] == [] for w in wedges)
    again = call(workspace, "surface_set", project_id=pid, kind="ground", vertices=[[25, 58.2], [70, 58.2]])
    assert again["replaced"] is True
    # the result is computed with the new one, which cuts the roof wedge [8]
    wedges = call(workspace, "wedges_get", project_id=pid)["wedges"]["wedges"]
    assert [w["number"] for w in wedges if w["truncated_by"] == ["ground_surface"]] == [8]
    assert _steps(workspace, pid)[-2:] == ["Add ground surface", "Change ground surface"]
    call(workspace, "undo", project_id=pid)
    assert call(workspace, "boundaries_get", project_id=pid)["ground_surface"]["vertices"] == [[25.0, 65.0],
                                                                                                [70.0, 65.0]]


def test_rf4_a_refused_surface_says_why_with_its_points_and_changes_nothing():
    workspace, pid = _new()
    before = _steps(workspace, pid)
    error = _refused(workspace, "surface_set", project_id=pid, kind="ground", vertices=[[40, 54], [55, 54]])
    assert isinstance(error, SurfaceError) and error.said.code == "surface.crosses_section"
    assert set(error.crossings) == {(44.0, 54.0), (51.0, 54.0)}
    assert _steps(workspace, pid) == before
    # checking without putting
    checked = call(workspace, "surface_check", project_id=pid, kind="ground", vertices=[[40, 54], [55, 54]])
    assert checked["valid"] is False and checked["message"]["code"] == "surface.crosses_section"
    assert sorted(checked["crossings"]) == [[44.0, 54.0], [51.0, 54.0]]
    short = call(workspace, "surface_check", project_id=pid, kind="ground", vertices=[[46, 60], [60, 60]])
    assert short["valid"] is True and [n["code"] for n in short["notes"]] == ["surface.short"]


def test_rf9_a_closed_truncation_surface_round_the_section():
    workspace, pid = _new()
    ring = [[40, 45], [55, 45], [55, 62], [40, 62]]
    done = call(workspace, "surface_set", project_id=pid, kind="truncation", vertices=ring, closed=True)
    assert done["boundaries"]["truncation_surface"]["closed"] is True
    assert _steps(workspace, pid)[-1] == "Add truncation surface"
    assert _refused(workspace, "surface_set", project_id=pid, kind="ground", vertices=ring,
                    closed=True).said.code == "surface.ground_closed"
    assert isinstance(_refused(workspace, "surface_set", project_id=pid, kind="rock", vertices=ring), FieldError)


def test_rf24_moving_and_deleting_a_surface_are_steps_that_undo_takes_back():
    workspace, pid = _new()
    call(workspace, "surface_set", project_id=pid, kind="ground", vertices=[list(p) for p in GROUND_TUTORIAL_LINE])
    moved = call(workspace, "surface_move", project_id=pid, kind="ground", dx=1.0, dy=2.0)
    assert moved["boundaries"]["ground_surface"]["vertices"] == [[26.0, 67.0], [71.0, 67.0]]
    # a move that puts it into the section is refused
    assert _refused(workspace, "surface_move", project_id=pid, kind="ground", dx=0.0, dy=-12.0).said.code == \
        "surface.crosses_section"
    deleted = call(workspace, "surface_delete", project_id=pid, kind="ground")
    assert deleted["boundaries"]["ground_surface"] is None
    assert _steps(workspace, pid)[-2:] == ["Move ground surface", "Delete ground surface"]
    call(workspace, "undo", project_id=pid)
    assert call(workspace, "boundaries_get", project_id=pid)["ground_surface"] is not None
    # nothing to move or delete
    error = _refused(workspace, "surface_delete", project_id=pid, kind="truncation")
    assert error.said.code == "surface.none" and "truncation" in error.said.english


def test_rf14_rf17_the_planes_are_set_in_one_step_and_a_negative_distance_is_refused():
    workspace, pid = _new()
    done = call(workspace, "end_planes_set", project_id=pid, near=True, near_distance=0.5, far=True, far_distance=0.7)
    assert done["boundaries"]["near_end_plane"] == {"on": True, "distance": 0.5}
    assert done["boundaries"]["far_end_plane"] == {"on": True, "distance": 0.7}
    partial = call(workspace, "end_planes_set", project_id=pid, far=False)
    assert partial["boundaries"]["far_end_plane"] == {"on": False, "distance": 0.7}
    error = _refused(workspace, "end_planes_set", project_id=pid, near_distance=-1.0)
    assert isinstance(error, FieldError) and error.path == "boundaries.near_end_plane.distance"
    plane = call(workspace, "ground_plane_set", project_id=pid, on=True, distance=2.0)
    assert plane["boundaries"]["ground_plane"] == {"on": True, "distance": 2.0}
    assert _steps(workspace, pid)[-3:] == ["End truncation planes", "End truncation planes", "End ground plane"]


# ------------------------------------------------------------ T7: DXF (RF-24, RF-30)


def test_rf30_an_open_polyline_of_a_dxf_is_imported_as_a_surface_and_rf24_exported_in_its_layer():
    workspace, pid = _new()
    with tempfile.TemporaryDirectory() as folder:
        drawn = Path(folder) / "ground.dxf"
        from ogr_infrablock.core.section.dxf import save_dxf

        save_dxf(drawn, {"GROUND": GROUND_TUTORIAL_DXF}, open_layers=("GROUND",))
        read = call(workspace, "dxf_read", path=str(drawn))
        assert read["contours"] == [] and len(read["open"]) == 1
        done = call(workspace, "dxf_import", project_id=pid, path=str(drawn), target="ground")
        assert done["boundaries"]["ground_surface"]["vertices"] == [list(p) for p in GROUND_TUTORIAL_DXF]
        assert _steps(workspace, pid)[-1] == "Import DXF"
        # the section of the DXF is a closed contour; there is none
        assert _refused(workspace, "dxf_import", project_id=pid, path=str(drawn)).said.code == "dxf.no_closed"
        call(workspace, "surface_set", project_id=pid, kind="truncation", closed=True,
             vertices=[[40, 45], [55, 45], [55, 62], [40, 62]])
        out = Path(folder) / "out.dxf"
        exported = call(workspace, "dxf_export", project_id=pid, path=str(out))
        assert exported["layers"] == ["SECTION", "GROUND_SURFACE", "TRUNCATION_SURFACE"]
        back = call(workspace, "dxf_read", path=str(out))
        assert len(back["contours"]) == 2 and back["open"] == [[list(p) for p in GROUND_TUTORIAL_DXF]]


def test_the_dxf_of_the_ground_tutorial_imports_as_its_ground_surface():
    found = private_examples("*Ground Surface.dxf")
    if not found:
        return  # the private references are not here (the continuous integration): nothing to read
    workspace, pid = _new()
    read = call(workspace, "dxf_read", path=str(found[0]))
    assert len(read["open"]) == 1 and len(read["open"][0]) == 9
    done = call(workspace, "dxf_import", project_id=pid, path=str(found[0]), target="ground", chain=1)
    surface = done["boundaries"]["ground_surface"]["vertices"]
    # the example file moved it so that its left end is at (7, 71): the shape is the same
    dx, dy = GROUND_TUTORIAL_DXF[-1][0] - min(surface)[0], GROUND_TUTORIAL_DXF[-1][1] - min(surface)[1]
    moved = sorted((x + dx, y + dy) for x, y in surface)
    assert all(abs(a - b) < 1e-6 for p, q in zip(moved, sorted(GROUND_TUTORIAL_DXF)) for a, b in zip(p, q))
