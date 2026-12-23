# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001, RF-38 to RF-41 (decisions 68 to 71; R01-34): «File → Import Properties...», off screen."""

from __future__ import annotations

from _gui import answers, folder, program, qapp

from ogr_infrablock.api.ops import call
from ogr_infrablock.api.ops.properties import STEP

ROUGH = {"key": "rough", "name": "Rough", "model": "mohr_coulomb", "parameters": {"mohr_coulomb": [1000.0, 35.0, 0.0]},
         "distributions": {"friction_angle": {"kind": "normal", "std": 2.0, "relative_minimum": 5.0,
                                              "relative_maximum": 5.0}}}
OTHER = {"key": "mine", "name": "Rough", "model": "mohr_coulomb", "parameters": {"mohr_coulomb": [5.0, 20.0, 0.0]}}
CLAY = {"key": "clay", "name": "Clay", "model": "mohr_coulomb", "parameters": {"mohr_coulomb": [0.0, 15.0, 0.0]}}


def _joints(key):
    return [{"dip": 60.0, "dip_direction": d, "property": key} for d in (30.0, 150.0, 270.0)]


def _source(app, where, *properties):
    pid = call(app.workspace, "project_new")["project_id"]
    call(app.workspace, "joints_set", project_id=pid, joints=_joints(properties[0]["key"]),
         properties=list(properties))
    path = str(where / "source.ogrib")
    call(app.workspace, "project_save", project_id=pid, path=path)
    call(app.workspace, "project_close", project_id=pid)
    return path


def _open(window, path):
    with answers(open_properties_path=lambda parent: path):
        window.actions_by_key["import_properties"].trigger()
        qapp().processEvents()
    return window.properties_dialog


def _with_mine(app):
    window = app.new_project()
    window.run("joints_set", joints=_joints("mine"), properties=[OTHER])
    window.changed()
    return window


def test_rf38_the_dialog_lists_the_properties_with_their_data_in_the_units_of_the_project():
    with program() as app, folder() as where:
        window = _with_mine(app)
        window.run("settings_set", units="metric_mpa")
        dialog = _open(window, _source(app, where, ROUGH, CLAY))
        table = dialog.table
        assert not dialog.isModal() and [i["name"] for i in dialog.items][:2] == ["Rough", "Clay"]
        assert "Mohr-Coulomb" in table.item(0, 3).text() and "1" in table.item(0, 3).text()
        assert "MPa" in table.item(0, 3).text() and "kPa" not in table.item(0, 3).text()
        assert "Distributions 1" in table.item(0, 3).text()
        assert "Waviness" not in table.item(0, 3).text() and "Waviness" in table.item(0, 3).toolTip()
        # nothing is ticked, and «Import» says why it is grey; the ones already there cannot be ticked
        assert dialog.choices() == [] and dialog.ok_button().toolTip() == "Tick the properties to import"
        assert table.item(2, 2).text() == "Already there, the same"
        dialog.all_button.click()
        assert [(c.kind, c.key) for c in dialog.choices()] == [("joints", "rough"), ("joints", "clay")]
        dialog.none_button.click()
        assert dialog.choices() == []
        dialog.reject()


def test_rf39_a_name_taken_is_asked_in_its_row_and_starts_by_adding():
    with program() as app, folder() as where:
        window = _with_mine(app)
        path = _source(app, where, ROUGH, CLAY)
        dialog = _open(window, path)
        assert not dialog.answer(0).isEnabled() and dialog.answer(1) is None
        dialog.tick(0)
        assert dialog.answer(0).isEnabled() and dialog.answer(0).currentText() == "Add as «Rough (2)»"
        assert dialog.notes.toPlainText() == "" and dialog.ok_button().isEnabled()
        dialog.answer(0).setCurrentIndex(1)
        assert "J1, J2, J3" in dialog.notes.toPlainText()  # said before importing
        dialog.accept()
        joints = window.document.project.section("joints")
        assert [p.key for p in joints.properties] == ["mine"]
        assert joints.properties[0].parameters["mohr_coulomb"] == (1000.0, 35.0, 0.0)
        assert call(app.workspace, "history", project_id=window.project_id)["steps"][-1] == STEP
        assert "source.ogrib" in window.statusBar().currentMessage()
        window.actions_by_key["undo"].trigger()
        assert window.document.project.section("joints").properties[0].parameters["mohr_coulomb"][0] == 5.0


def test_rf38_the_rows_follow_a_project_that_changes_with_the_dialog_open():
    with program() as app, folder() as where:
        window = _with_mine(app)
        dialog = _open(window, _source(app, where, CLAY))
        dialog.tick(0)
        assert dialog.answer(0) is None
        window.run("joints_set", joints=_joints("mine"), properties=[{**OTHER, "name": "Clay"}])
        window.changed()
        dialog.accept()  # what would be done is not what was read: it is shown again and not imported
        assert dialog.answer(0) is not None and dialog.choices()[0].if_same_name == "add"
        assert len(window.document.project.section("joints").properties) == 1
        dialog.accept()
        assert [p.name for p in window.document.project.section("joints").properties] == ["Clay", "Clay (2)"]


def test_rf38_a_file_that_cannot_be_read_or_with_nothing_new_says_so():
    from ogr_ui.i18n import set_language

    with program() as app, folder() as where:
        window = _with_mine(app)
        dialog = _open(window, "")
        assert dialog.reason_label.text() == "Choose a project file" and not dialog.all_button.isEnabled()
        bad = where / "bad.ogrib"
        bad.write_text("nothing", encoding="utf-8")
        dialog.load(str(bad))
        assert dialog.table.rowCount() == 0 and dialog.reason_label.text() and not dialog.ok_button().isEnabled()
        dialog.load(_source(app, where, OTHER))
        assert dialog.reason_label.text() == "The project already has every property of the file"
        dialog.reject()
        set_language("es")
        dialog = _open(app.windows()[0], str(where / "source.ogrib"))
        assert dialog.windowTitle() == "Importar propiedades" and dialog.table.item(0, 2).text() == "Ya está, igual"
        dialog.reject()
