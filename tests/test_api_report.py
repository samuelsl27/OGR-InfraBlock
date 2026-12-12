# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 014: the operations of the API of the report and of the summary of the project (RF-1 to RF-4, RF-9, RF-15;
decisions 4, 6 to 9, 15, 24, 31), without a window."""

from __future__ import annotations

import tempfile
from pathlib import Path

from _wedge_projects import quick_start

from _rule9_files import problems

from ogr_infrablock.api.ops import OPERATIONS, call
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.core.messages import FieldError
from ogr_infrablock.core.project.document import Document, State
from ogr_infrablock.core.report.model import HEADINGS, IMAGE_VIEWS


def _open(project=None):
    workspace = Workspace()
    return workspace, workspace.add(Document(project if project is not None else quick_start()))


def _steps(workspace, pid) -> list[str]:
    return call(workspace, "history", project_id=pid)["steps"]


def test_the_operations_are_in_the_table():
    assert {"report_get", "report_set", "report_generate"} <= set(OPERATIONS)


def test_rf15_the_summary_goes_with_the_project_settings_in_one_step():
    workspace, pid = _open()
    assert call(workspace, "settings_get", project_id=pid)["summary"] == {
        "title": "", "author": "", "company": "", "date": "", "comments": ""}
    call(workspace, "settings_set", project_id=pid, summary={"title": "Cavern 3", "author": "S. S."})
    got = call(workspace, "settings_get", project_id=pid)["summary"]
    assert got["title"] == "Cavern 3" and got["author"] == "S. S." and got["company"] == ""
    assert _steps(workspace, pid)[-1] == "Project settings"
    # the results stay current: no wedge depends on the summary
    call(workspace, "wedges_get", project_id=pid)
    call(workspace, "settings_set", project_id=pid, summary={"comments": "Line one\nLine two"})
    assert workspace.get(pid).state_of("wedges") is State.CURRENT
    try:
        call(workspace, "settings_set", project_id=pid, summary={"client": "x"})
    except FieldError as error:
        assert error.path == "summary.client"
    else:
        raise AssertionError("an unknown field of the summary was accepted")
    call(workspace, "undo", project_id=pid)
    assert call(workspace, "settings_get", project_id=pid)["summary"]["comments"] == ""


def test_rf4_rf7_what_the_report_shows_is_one_step_and_keeps_the_results():
    workspace, pid = _open()
    got = call(workspace, "report_get", project_id=pid)
    assert got["headings"] == list(HEADINGS) and got["images"] == list(IMAGE_VIEWS)
    assert got["report"] == {"headings": list(HEADINGS), "fields": ["fs", "weight", "required_pressure", "mode"],
                             "images": []}
    assert got["default_fields"] == ["fs", "weight", "required_pressure", "mode"] and len(got["fields"]) == 24
    assert got["unused"] == ["seismic", "water", "stress", "scaling", "bolts", "shotcrete", "support",
                             "probabilistic", "images"]
    call(workspace, "wedges_get", project_id=pid)
    done = call(workspace, "report_set", project_id=pid, headings=["summary", "wedges"], fields=["volume", "fs"],
                images=["wedges3d"])
    assert done["report"] == {"headings": ["summary", "wedges"], "fields": ["fs", "volume"], "images": ["wedges3d"]}
    assert "images" not in done["unused"]
    assert _steps(workspace, pid)[-1] == "Report settings"
    assert workspace.get(pid).state_of("wedges") is State.CURRENT
    before = call(workspace, "report_get", project_id=pid)["report"]
    try:
        call(workspace, "report_set", project_id=pid, fields=["fs", "colour"])
    except FieldError as error:
        assert error.path == "report.fields[1]"
    else:
        raise AssertionError("an unknown field was accepted")
    assert call(workspace, "report_get", project_id=pid)["report"] == before
    call(workspace, "undo", project_id=pid)
    assert call(workspace, "report_get", project_id=pid)["report"]["headings"] == list(HEADINGS)


def test_rf1_rf9_the_report_in_html_and_in_text_written_where_asked():
    workspace, pid = _open()
    call(workspace, "report_set", project_id=pid, headings=["summary", "joints", "wedges"])
    html = call(workspace, "report_generate", project_id=pid)
    assert html["format"] == "html" and html["headings"] == ["summary", "joints", "wedges"]
    assert html["text"].startswith("<!DOCTYPE html>") and "Roof [8]" in html["text"]
    text = call(workspace, "report_generate", project_id=pid, format="text")["text"]
    assert text.startswith("Analysis Information\n") and "Wedge Information" in text
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "informe.html"
        done = call(workspace, "report_generate", project_id=pid, path=str(path))
        assert done["path"] == str(path) and "text" not in done
        assert path.read_text(encoding="utf-8") == html["text"]
    try:
        call(workspace, "report_generate", project_id=pid, format="pdf")
    except FieldError as error:
        assert error.path == "format"
    else:
        raise AssertionError("a PDF was accepted by the API")


def test_rf1_a_result_out_of_date_is_computed_first_and_the_images_are_the_windows():
    workspace, pid = _open()
    call(workspace, "wedges_get", project_id=pid)
    call(workspace, "excavation_set", project_id=pid, trend=50.0, compute=False)
    assert workspace.get(pid).state_of("wedges") is State.STALE
    done = call(workspace, "report_generate", project_id=pid, format="text")
    assert workspace.get(pid).state_of("wedges") is State.CURRENT and "Roof [8]" in done["text"]
    call(workspace, "report_set", project_id=pid, images=["section"])
    done = call(workspace, "report_generate", project_id=pid)
    assert done["notes"] == ["The images of the views are added by the window when the report is saved"]


def test_rule9_the_report_names_no_program_of_the_reference():
    # decision 31: the sample of names of OGR-CoreBlock, as the test of rule 9 over the files of the repository
    workspace, pid = _open()
    with tempfile.TemporaryDirectory() as folder:
        for format, name in (("html", "report.html"), ("text", "report.txt")):
            call(workspace, "report_generate", project_id=pid, format=format, path=str(Path(folder) / name))
        assert problems(Path(folder)) == []
