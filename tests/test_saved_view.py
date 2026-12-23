# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001, decision 63 (Revision 01, R01-11, RF-2): the view a project was saved in, in its file (format 17) and in
the window that opens it.

Before: a project saved in the 3D view opened in the section; the file had no place for the view."""

from __future__ import annotations

import json
from pathlib import Path

from _gui import answers, folder, program, qapp
from _shared import ROOT

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.api.ops import call
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.core.messages import ProjectError
from ogr_infrablock.core.project import fileformat
from ogr_infrablock.core.views.model import VIEW_KEYS

DATA = ROOT / "tests" / "data"
UNIT_KEYS = unit_systems.UNIT_KEYS


# ------------------------------------------------------------ the file


def test_decision63_a_file_of_version_16_opens_in_the_section_and_the_sample_of_18_goes_and_comes_back():
    assert fileformat.CURRENT_VERSION == 18
    loaded = fileformat.from_bytes((DATA / "format_v16.ogrib").read_bytes(), UNIT_KEYS)
    assert loaded.converted_from == 16 and dict(loaded.window) == {"view": "section"}
    again = fileformat.to_bytes(loaded.project, loaded.results, "0.0.0", "0.0.0", loaded.window)
    assert again == (DATA / "format_v18.ogrib").read_bytes()
    current = fileformat.from_bytes(again, UNIT_KEYS)
    assert current.converted_from is None and dict(current.window) == {"view": "section"}


def test_decision63_the_view_is_written_after_the_results_and_read_back():
    sample = json.loads((DATA / "format_v18.ogrib").read_bytes())
    assert list(sample) == ["format", "format_version", "written_by", "units", "model", "results", "window"]
    for view in VIEW_KEYS:
        sample["window"] = {"view": view}
        loaded = fileformat.from_bytes(json.dumps(sample).encode("utf-8"), UNIT_KEYS)
        assert loaded.window["view"] == view
        assert json.loads(fileformat.to_bytes(loaded.project, loaded.results, "0", "0", loaded.window))["window"] == {
            "view": view}


def test_decision63_a_view_this_version_does_not_know_is_refused_by_its_path():
    sample = json.loads((DATA / "format_v18.ogrib").read_bytes())
    for window, path in (({"view": "nowhere"}, "window.view"), ({"view": 3}, "window.view"),
                         ({"view": "section", "zoom": 2}, "window.zoom"), ({}, "window.view"), ("3d", "window")):
        sample["window"] = window
        try:
            fileformat.from_bytes(json.dumps(sample).encode("utf-8"), UNIT_KEYS)
        except ProjectError as error:
            assert getattr(error, "path", None) == path, (window, getattr(error, "path", None))
        else:
            raise AssertionError(f"accepted {window!r}")


def test_decision63_the_keys_are_those_of_the_selector_of_the_window():
    from ogr_infrablock.gui.views_window import VIEWS

    assert VIEW_KEYS == tuple(key for key, _text, _action in VIEWS)


def test_decision63_the_api_keeps_the_view_of_the_file_it_opens_and_saves():
    with folder() as place:
        source = Path(place) / "a.ogrib"
        sample = json.loads((DATA / "format_v18.ogrib").read_bytes())
        sample["window"] = {"view": "stereonet"}
        source.write_text(json.dumps(sample), encoding="utf-8")
        workspace = Workspace(auto_compute=False)
        opened = call(workspace, "project_open", path=str(source), compute=False)
        assert workspace.get(opened["project_id"]).window == {"view": "stereonet"}
        call(workspace, "project_save", project_id=opened["project_id"], path=str(Path(place) / "b.ogrib"))
        assert json.loads((Path(place) / "b.ogrib").read_text(encoding="utf-8"))["window"] == {"view": "stereonet"}
        fresh = call(workspace, "project_new", compute=False)
        assert workspace.get(fresh["project_id"]).window == {"view": "section"}


def test_decision63_the_view_is_no_part_of_the_model():
    from ogr_infrablock.core.project.document import Document
    from ogr_infrablock.core.project.model import default_project

    document = Document(default_project("metric_kpa"))
    document.window["view"] = "wedges3d"
    assert not document.modified and not document.history.can_undo()


# ------------------------------------------------------------ the window


def test_decision63_a_project_saved_in_the_3d_view_opens_in_the_3d_view():
    with program() as app, folder() as place:
        window = app.new_project()
        assert window.set_view("wedges3d")
        target = Path(place) / "tunnel.ogrib"
        with answers(save_path=lambda w, name: str(target)):
            assert window.save(as_new=True)
        window.closing_quietly = True
        window.close()
        qapp().processEvents()
        again = app.open_paths([str(target)])[0]
        assert again.current_view == "wedges3d" and again.stack.currentWidget() is again.pages["wedges3d"]


def test_decision63_changing_the_view_does_not_make_the_project_modified():
    with program() as app:
        window = app.new_project()
        window.set_view("stereonet")
        assert not window.document.modified and not window.isWindowModified()


def test_decision63_a_view_that_cannot_be_shown_opens_the_section_and_says_why():
    with program() as app, folder() as place:
        target = Path(place) / "p.ogrib"
        sample = json.loads((DATA / "format_v18.ogrib").read_bytes())
        sample["window"] = {"view": "probability"}  # a deterministic project: no probability view
        target.write_text(json.dumps(sample), encoding="utf-8")
        window = app.open_paths([str(target)])[0]
        reason = window.view_reasons()["probability"]
        assert reason and window.current_view == "section"
        assert reason in window.statusBar().currentMessage()
