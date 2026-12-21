# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001, RF-5, RF-12, RF-13, RF-26, RF-35: the API without a window."""

from __future__ import annotations

import json
import shutil
import tempfile
from dataclasses import replace
from pathlib import Path

from _fakes import CALLS, END, PERIMETER, analyses

from ogr_infrablock.api.ops import OPERATIONS, call
from ogr_infrablock.api.workspace import ApiError, Workspace
from ogr_infrablock.core.messages import FieldError, ProjectError


def _error(fn, **arguments) -> ProjectError:
    try:
        fn(**arguments)
    except ProjectError as error:
        return error
    raise AssertionError("no error")


def _folder() -> Path:
    return Path(tempfile.mkdtemp(prefix="ogr-infrablock-api-"))


def test_the_table_has_every_operation_of_spec_001():
    # the later specs add theirs (002: the section)
    assert set(OPERATIONS) >= {"project_new", "project_open", "project_save", "project_close", "project_validate",
                               "project_summary", "settings_get", "settings_set", "compute", "history",
                               "history_go_to", "undo", "redo"}
    assert _error(call, workspace=Workspace(), name="explode").said.code == "api.unknown_operation"


def test_a_new_project_is_the_default_one_computed():
    with analyses(PERIMETER, END):
        workspace = Workspace()
        new = call(workspace, "project_new")
        assert new["units"] == "metric_kpa" and new["analyses"] == {"perimeter": True, "end": True}
        assert {k: v["state"] for k, v in new["results"].items()} == {"perimeter": "current", "end": "current"}
        assert not new["modified"] and new["path"] is None and new["undo"] is None
        later = call(Workspace(auto_compute=False), "project_new")
        assert later["out_of_date"] == ["perimeter", "end"]


def test_the_users_defaults_are_used_but_not_the_ones_this_version_does_not_know():
    with analyses(PERIMETER, END):
        mine = {"units": "imperial_psf", "settings": {"analyses": {"perimeter": True, "end": False}}}
        new = call(Workspace(), "project_new", defaults=mine)
        assert new["units"] == "imperial_psf" and new["analyses"] == {"perimeter": True, "end": False}
        odd = call(Workspace(), "project_new", defaults={"units": "cubits"})
        assert odd["units"] == "metric_kpa"


def test_decision57_a_new_project_names_its_properties_in_the_language_of_the_translator():
    # R01-28, RF-6: «Joint Property 1», «Bolt Property 1» and «Shotcrete Property 1» were English in Spanish; the
    # common editors already name the properties added in the language of the window («Propiedad de junta 2»)
    from ogr_infrablock.api.ops.project import named_in
    from ogr_infrablock.core.project.model import default_project
    from ogr_infrablock.i18n import words

    def names(workspace, project_id):
        project = workspace.get(project_id).project
        return [project.section("joints").properties[0].name, project.section("support").bolt_properties[0].name,
                project.section("support").shotcrete_properties[0].name]

    workspace = Workspace(auto_compute=False)
    spanish = call(workspace, "project_new", tr=words("es"))
    assert names(workspace, spanish["project_id"]) == ["Propiedad de junta 1", "Propiedad de bulón 1",
                                                       "Propiedad de gunita 1"]
    assert not spanish["modified"] and spanish["undo"] is None  # born so: no step, not modified
    for given in ({}, {"tr": words("en")}):
        english = call(workspace, "project_new", **given)
        assert names(workspace, english["project_id"]) == ["Joint Property 1", "Bolt Property 1",
                                                           "Shotcrete Property 1"]
    # a name of the user is never translated
    project = default_project("metric_kpa")
    joints = project.section("joints")
    mine = project.with_section("joints", replace(joints, properties=(replace(joints.properties[0], name="Mine"),)))
    assert named_in(mine, words("es")).section("joints").properties[0].name == "Mine"


def test_settings_save_open_and_a_file_already_open():
    folder = _folder()
    try:
        with analyses(PERIMETER, END):
            workspace = Workspace()
            pid = call(workspace, "project_new")["project_id"]
            changed = call(workspace, "settings_set", project_id=pid, units="imperial_ksf", analyses={"end": False})
            assert changed["modified"] and changed["undo"] == "Project settings"
            assert call(workspace, "settings_get", project_id=pid)["unit_list"][0] == ("Length", "ft")
            path = folder / "tunel.ogrib"
            saved = call(workspace, "project_save", project_id=pid, path=str(path))
            assert not saved["modified"] and saved["path"] == str(path)
            again = call(workspace, "project_open", path=str(path))
            assert again["already_open"] and again["project_id"] == pid
            other = Workspace()
            opened = call(other, "project_open", path=str(path))
            assert not opened["already_open"] and opened["units"] == "imperial_ksf"
            assert opened["results"]["perimeter"]["state"] == "current" and CALLS.count("perimeter") == 2
            assert opened["results"]["end"]["state"] == "disabled"
            assert call(other, "project_validate", path=str(path))["valid"]
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def test_saved_results_of_another_model_are_out_of_date_and_recomputed_when_asked():
    folder = _folder()
    try:
        with analyses(PERIMETER, END):
            workspace = Workspace(auto_compute=False)
            pid = call(workspace, "project_new", compute=True)["project_id"]
            path = folder / "a.ogrib"
            call(workspace, "project_save", project_id=pid, path=str(path))
            document = json.loads(path.read_text(encoding="utf-8"))
            document["results"]["perimeter"]["model_fingerprint"] = "another model"
            path.write_text(json.dumps(document), encoding="utf-8")
            CALLS.clear()
            stale = call(Workspace(auto_compute=False), "project_open", path=str(path))
            assert stale["results"]["perimeter"]["state"] == "stale" and stale["out_of_date"] == ["perimeter"]
            assert CALLS == []
            fresh = call(Workspace(), "project_open", path=str(path))
            assert fresh["results"]["perimeter"]["state"] == "current" and CALLS == ["perimeter"]
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def test_refusals_of_the_api():
    folder = _folder()
    try:
        with analyses(PERIMETER, END):
            workspace = Workspace()
            pid = call(workspace, "project_new")["project_id"]
            assert _error(call, workspace=workspace, name="project_save", project_id=pid).said.code == "api.no_path"
            units = _error(call, workspace=workspace, name="settings_set", project_id=pid, units="cubits")
            assert isinstance(units, FieldError) and units.path == "units"
            none = _error(call, workspace=workspace, name="settings_set", project_id=pid,
                          analyses={"perimeter": False, "end": False})
            assert none.said.code == "settings.no_analysis"
            call(workspace, "settings_set", project_id=pid, units="metric_mpa")
            assert _error(call, workspace=workspace, name="project_close", project_id=pid).said.code == "api.unsaved"
            assert call(workspace, "project_close", project_id=pid, discard=True)["closed"]
            assert _error(call, workspace=workspace, name="undo", project_id=pid).said.code == "api.no_project"
            bad = folder / "bad.ogrib"
            bad.write_text("{ broken", encoding="utf-8")
            assert _error(call, workspace=workspace, name="project_open", path=str(bad)).said.code == "file.not_json"
            assert workspace.documents == {}
            report = call(workspace, "project_validate", path=str(bad))
            assert not report["valid"] and report["error"]["code"] == "file.not_json"
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def test_a_file_changed_on_disk_is_not_overwritten_unless_asked():
    folder = _folder()
    try:
        with analyses(PERIMETER):
            workspace = Workspace()
            pid = call(workspace, "project_new")["project_id"]
            path = folder / "a.ogrib"
            call(workspace, "project_save", project_id=pid, path=str(path))
            path.write_bytes(path.read_bytes().replace(b"metric_kpa", b"metric_mpa"))
            error = _error(call, workspace=workspace, name="project_save", project_id=pid)
            assert error.said.code == "file.changed_on_disk"
            call(workspace, "project_save", project_id=pid, overwrite=True)
            assert b"metric_kpa" in path.read_bytes()
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def test_undo_redo_and_the_history():
    with analyses(PERIMETER, END):
        workspace = Workspace()
        pid = call(workspace, "project_new")["project_id"]
        call(workspace, "settings_set", project_id=pid, units="metric_mpa")
        call(workspace, "settings_set", project_id=pid, analyses={"perimeter": False})
        assert call(workspace, "history", project_id=pid) == {"steps": ["Project settings"] * 2, "index": 2}
        assert call(workspace, "undo", project_id=pid)["analyses"]["perimeter"]
        assert call(workspace, "redo", project_id=pid)["redo"] is None
        back = call(workspace, "history_go_to", project_id=pid, index=0)
        assert back["units"] == "metric_kpa" and not back["modified"]
        assert _error(call, workspace=workspace, name="history_go_to", project_id=pid, index=9).said.code == "api.no_step"
        assert _error(call, workspace=workspace, name="undo", project_id=pid).said.code == "api.nothing_to_undo"


def test_compute_on_demand_without_auto_compute():
    with analyses(PERIMETER, END):
        workspace = Workspace(auto_compute=False)
        pid = call(workspace, "project_new")["project_id"]
        assert CALLS == []
        done = call(workspace, "compute", project_id=pid)
        assert done["out_of_date"] == [] and CALLS == ["perimeter", "end"]
        call(workspace, "compute", project_id=pid)
        assert CALLS == ["perimeter", "end"]  # nothing out of date: nothing computed
        call(workspace, "compute", project_id=pid, everything=True)
        assert CALLS == ["perimeter", "end"] * 2
        document = workspace.get(pid)
        document.results["perimeter"] = replace(document.results["perimeter"], model_fingerprint="old")
        assert call(workspace, "project_summary", project_id=pid)["results"]["perimeter"]["state"] == "stale"
