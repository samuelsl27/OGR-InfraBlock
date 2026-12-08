# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 002: the operations of the API on the section (RF-11 to RF-17, RF-31, RF-36), without a window.

Every edit is one named step of the history, recomputes what is out of date as the operations of spec
001 do, and a refused one leaves the project as it was."""

from __future__ import annotations

import math

from _fakes import CALLS, PERIMETER, analyses

from ogr_infrablock.api.ops import OPERATIONS, call
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.core.messages import ProjectError
from ogr_infrablock.core.section.model import SectionError
from ogr_infrablock.core.section.templates import default_section

SQUARE = [[0, 0], [10, 0], [10, 10], [0, 10]]
TUTORIAL_01 = [[264.5, 303], [273, 303], [273, 306], [277.5, 306], [277.5, 317], [271, 320], [264.5, 317]]


def _new(**kwargs):
    workspace = Workspace(**kwargs)
    return workspace, call(workspace, "project_new")["project_id"]


def _refused(workspace, name, **arguments) -> ProjectError:
    try:
        call(workspace, name, **arguments)
    except ProjectError as error:
        return error
    raise AssertionError(f"{name} accepted {arguments}")


# ------------------------------------------------------------ T9: get, set, template, delete, check


def test_a_new_project_has_the_default_section_and_get_describes_it():
    workspace, pid = _new()
    got = call(workspace, "section_get", project_id=pid)["section"]
    assert got["count"] == 40 and len(got["vertices"]) == 40
    assert got["vertices"][0] == list(default_section().vertices[0])
    assert abs(got["area"] - 0.5 * 40 * 25 * math.sin(2 * math.pi / 40)) < 1e-9
    assert abs(got["perimeter"] - 2 * 40 * 5 * math.sin(math.pi / 40)) < 1e-9


def test_setting_a_section_replaces_the_old_one_in_one_step_that_undo_takes_back():
    workspace, pid = _new()
    done = call(workspace, "section_set", project_id=pid, vertices=SQUARE[::-1])
    assert done["section"]["vertices"] == [[0.0, 0.0], [10.0, 0.0], [10.0, 10.0], [0.0, 10.0]]
    assert done["replaced"] is True and done["modified"] is True
    assert call(workspace, "history", project_id=pid)["steps"] == ["Add section"]
    call(workspace, "undo", project_id=pid)
    assert call(workspace, "section_get", project_id=pid)["section"]["count"] == 40


def test_a_refused_section_raises_with_its_crossings_and_changes_nothing():
    workspace, pid = _new()
    error = _refused(workspace, "section_set", project_id=pid, vertices=[[0, 0], [2, 2], [2, 0], [0, 2]])
    assert isinstance(error, SectionError) and error.crossings == ((1.0, 1.0),)
    assert call(workspace, "history", project_id=pid)["steps"] == []
    assert not workspace.get(pid).modified


def test_notes_come_back_with_the_section():
    workspace, pid = _new()
    done = call(workspace, "section_set", project_id=pid, vertices=SQUARE + [[0, 0]])
    assert [n["code"] for n in done["notes"]] == ["section.repeated"]


def test_check_says_whether_vertices_make_a_section_without_a_project():
    workspace = Workspace()
    good = call(workspace, "section_check", vertices=TUTORIAL_01)
    assert good["valid"] is True and good["vertices"][0] == [264.5, 303.0] and good["notes"] == []
    bad = call(workspace, "section_check", vertices=[[0, 0], [2, 2], [2, 0], [0, 2]])
    assert bad["valid"] is False and bad["crossings"] == [[1.0, 1.0]]
    assert bad["message"]["code"] == "section.crosses"


def test_a_template_is_put_in_one_step():
    workspace, pid = _new()
    done = call(workspace, "section_template", project_id=pid, kind="d_shaped", width=6.0, wall=3.0, segments=40)
    assert done["section"]["count"] == 23
    assert call(workspace, "history", project_id=pid)["steps"] == ["Section template"]
    error = _refused(workspace, "section_template", project_id=pid, kind="horseshoe", radius=2.0, depth=3.0)
    assert error.path == "depth"


def test_deleting_the_section_leaves_a_project_without_one_and_undo_brings_it_back():
    workspace, pid = _new()
    call(workspace, "section_delete", project_id=pid)
    assert call(workspace, "section_get", project_id=pid)["section"] is None
    assert call(workspace, "history", project_id=pid)["steps"] == ["Delete section"]
    assert _refused(workspace, "section_delete", project_id=pid).said.code == "section.none"
    call(workspace, "undo", project_id=pid)
    assert call(workspace, "section_get", project_id=pid)["section"]["count"] == 40


def test_a_change_of_the_section_leaves_the_results_out_of_date_and_they_are_computed_again():
    with analyses(PERIMETER):
        workspace, pid = _new(auto_compute=False)
        call(workspace, "compute", project_id=pid)
        CALLS.clear()
        done = call(workspace, "section_set", project_id=pid, vertices=SQUARE)
        assert done["out_of_date"] == ["perimeter"] and CALLS == []
        done = call(workspace, "section_set", project_id=pid, vertices=TUTORIAL_01, compute=True)
        assert done["out_of_date"] == [] and CALLS == ["perimeter"]


def test_the_operations_of_the_section_are_in_the_table():
    for name in ("section_get", "section_set", "section_template", "section_delete", "section_check"):
        assert name in OPERATIONS


# ------------------------------------------------------------ T10: vertices, simplify, clean up


def _square(workspace=None):
    workspace, pid = _new() if workspace is None else (workspace, call(workspace, "project_new")["project_id"])
    call(workspace, "section_set", project_id=pid, vertices=SQUARE)
    return workspace, pid


def _steps(workspace, pid):
    return call(workspace, "history", project_id=pid)["steps"]


def test_an_added_vertex_is_projected_on_the_nearest_segment_in_one_step():
    workspace, pid = _square()
    done = call(workspace, "section_add_vertex", project_id=pid, x=4.0, y=-1.5)
    assert done["section"]["vertices"] == [[0.0, 0.0], [4.0, 0.0], [10.0, 0.0], [10.0, 10.0], [0.0, 10.0]]
    assert done["vertex"] == 2
    assert _steps(workspace, pid) == ["Add section", "Add vertex"]


def test_moved_vertices_go_by_the_same_displacement_in_one_step():
    workspace, pid = _square()
    done = call(workspace, "section_move_vertices", project_id=pid, vertices=[3, 4], dx=1.0, dy=2.0)
    assert done["section"]["vertices"] == [[0.0, 0.0], [10.0, 0.0], [11.0, 12.0], [1.0, 12.0]]
    assert _steps(workspace, pid)[-1] == "Move vertices"


def test_a_move_that_makes_the_section_cross_itself_is_refused_without_a_step():
    workspace, pid = _square()
    error = _refused(workspace, "section_move_vertices", project_id=pid, vertices=[2], dx=-20.0, dy=0.0)
    assert isinstance(error, SectionError) and error.crossings
    assert _steps(workspace, pid) == ["Add section"]


def test_deleted_vertices_go_in_one_step_and_fewer_than_three_is_refused():
    workspace, pid = _new()
    call(workspace, "section_set", project_id=pid, vertices=SQUARE + [[0, 5]])
    done = call(workspace, "section_delete_vertices", project_id=pid, vertices=[5])
    assert done["section"]["count"] == 4 and _steps(workspace, pid)[-1] == "Delete vertices"
    assert _refused(workspace, "section_delete_vertices", project_id=pid, vertices=[1, 2]).said.code == \
        "section.too_few"
    assert _refused(workspace, "section_delete_vertices", project_id=pid, vertices=[9]).path == "vertices"


def test_simplify_and_clean_up_say_how_many_vertices_changed():
    workspace, pid = _new()
    call(workspace, "section_set", project_id=pid,
         vertices=[[0, 0], [5, 0], [10, 0], [10.0004, 0.0004], [10, 5.0001], [10, 10], [0, 10]])
    simplified = call(workspace, "section_simplify", project_id=pid, tolerance=0.001)
    assert simplified["removed"] == 3 and simplified["message"]["code"] == "section.simplified"
    call(workspace, "undo", project_id=pid)
    cleaned = call(workspace, "section_cleanup", project_id=pid)  # the default tolerance
    assert (cleaned["joined"], cleaned["removed"]) == (1, 2) and cleaned["section"]["count"] == 4
    assert cleaned["message"]["message"] == "1 vertices were joined and 2 collinear vertices removed"
    assert _steps(workspace, pid)[-1] == "Geometry cleanup"
    # nothing to do: no step
    again = call(workspace, "section_cleanup", project_id=pid)
    assert (again["joined"], again["removed"]) == (0, 0) and _steps(workspace, pid)[-1] == "Geometry cleanup"
    assert _steps(workspace, pid) == ["Add section", "Geometry cleanup"]  # the undone simplify is gone


def test_editing_vertices_without_a_section_says_why():
    workspace, pid = _new()
    call(workspace, "section_delete", project_id=pid)
    for name, arguments in (("section_add_vertex", {"x": 0, "y": 0}), ("section_simplify", {}),
                            ("section_cleanup", {}), ("section_move_vertices", {"vertices": [1], "dx": 1, "dy": 0}),
                            ("section_delete_vertices", {"vertices": [1]})):
        assert _refused(workspace, name, project_id=pid, **arguments).said.code == "section.none"


# ------------------------------------------------------------ T13: DXF (RF-26 to RF-30)

import tempfile  # noqa: E402
from pathlib import Path  # noqa: E402

from _reference import QUICK_START_SECTION  # noqa: E402

from ogr_infrablock.core.section import dxf  # noqa: E402


def _drawing(layers) -> Path:
    path = Path(tempfile.mkdtemp(prefix="ogr-infrablock-api-dxf-")) / "plano.dxf"
    dxf.save_dxf(path, layers)
    return path


def test_reading_a_dxf_lists_its_contours_and_what_it_proposes():
    path = _drawing({"SECTION": QUICK_START_SECTION, "OTHER": ((300, 300), (310, 300), (310, 310))})
    read = call(Workspace(), "dxf_read", path=str(path))
    assert read["units_proposed"] == "m" and len(read["contours"]) == 2
    assert read["contours"][0]["valid"] and read["contours"][0]["count"] == 17
    assert read["message"]["code"] == "dxf.choose" and read["gap"] is None


def test_importing_the_contour_chosen_is_one_step_and_two_without_a_choice_ask_for_one():
    path = _drawing({"A": ((0, 0), (1, 0), (1, 1)), "SECTION": QUICK_START_SECTION})
    workspace, pid = _new()
    assert _refused(workspace, "dxf_import", project_id=pid, path=str(path)).said.code == "dxf.choose"
    assert _refused(workspace, "dxf_import", project_id=pid, path=str(path), contour=3).path == "contour"
    done = call(workspace, "dxf_import", project_id=pid, path=str(path), contour=2)
    assert done["section"]["count"] == 17 and done["section"]["vertices"][0] == [264.5, 303.0]
    assert _steps(workspace, pid) == ["Import DXF"]


def test_a_drawing_in_centimetres_is_taken_to_metres():
    path = _drawing({"SECTION": tuple((x * 100, y * 100) for x, y in QUICK_START_SECTION)})
    workspace, pid = _new()
    done = call(workspace, "dxf_import", project_id=pid, path=str(path), unit="cm")
    assert done["section"]["vertices"][0] == [264.5, 303.0]


def test_a_drawing_that_does_not_close_says_where_its_gap_is():
    path = Path(tempfile.mkdtemp(prefix="ogr-infrablock-api-dxf-")) / "abierto.dxf"
    path.write_text("0\nSECTION\n2\nENTITIES\n0\nLINE\n8\n0\n10\n0\n20\n0\n11\n10\n21\n0\n"
                    "0\nLINE\n8\n0\n10\n10\n20\n0\n11\n10\n21\n10\n0\nENDSEC\n0\nEOF\n", encoding="ascii")
    read = call(Workspace(), "dxf_read", path=str(path))
    assert read["contours"] == [] and read["message"]["code"] == "dxf.no_closed"
    assert abs(read["gap"]["distance"] - math.hypot(10, 10)) < 1e-12
    workspace, pid = _new()
    assert _refused(workspace, "dxf_import", project_id=pid, path=str(path)).said.code == "dxf.no_closed"


def test_exporting_and_importing_again_leaves_the_same_section():
    workspace, pid = _new()
    call(workspace, "section_set", project_id=pid, vertices=[list(p) for p in QUICK_START_SECTION])
    path = Path(tempfile.mkdtemp(prefix="ogr-infrablock-api-dxf-")) / "out.dxf"
    assert call(workspace, "dxf_export", project_id=pid, path=str(path))["layers"] == ["SECTION"]
    before = call(workspace, "section_get", project_id=pid)["section"]["vertices"]
    call(workspace, "dxf_import", project_id=pid, path=str(path))
    after = call(workspace, "section_get", project_id=pid)["section"]["vertices"]
    assert all(abs(a - b) < 1e-9 for p, q in zip(before, after) for a, b in zip(p, q))
    call(workspace, "section_delete", project_id=pid)
    assert _refused(workspace, "dxf_export", project_id=pid, path=str(path)).said.code == "section.none"
