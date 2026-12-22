# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 003, decision 21 (Revision 01, R01-11, RF-3 and RF-4): «Input Data» is not modal, has «Apply», follows the
model while it is open and shows the design factor of safety.

Before: the dialog was modal for the window (``open()``), with OK and Cancel only, and the design factor of safety
was only in «Project Settings». The tutorial of the vertical shaft of the reference changes the offset of the phreatic
surface ten times and applies it each time, looking at the wedges."""

from __future__ import annotations

from dataclasses import replace

from _gui import program, qapp
from _reference import SHAFT_TUTORIAL, SHAFT_TUTORIAL_FINISHED_FS, SHAFT_TUTORIAL_JOINTS, SHAFT_TUTORIAL_SECTION
from _wedge_projects import joint_property, project_with
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialogButtonBox

from ogr_infrablock.api.ops import call


def _window(app):
    window = app.new_project()
    window.resize(1100, 700)
    qapp().processEvents()
    return window


def _open(window, tab: str = "general"):
    window.do_input_data(tab)
    qapp().processEvents()
    return window.input_dialog


def _apply(dialog):
    dialog.buttons.button(QDialogButtonBox.StandardButton.Apply).click()
    qapp().processEvents()


# ------------------------------------------------------------ RF-3: not modal, «Apply»


def test_decision21_input_data_is_not_modal_and_has_apply_between_ok_and_cancel():
    with program() as app:
        window = _window(app)
        dialog = _open(window)
        assert dialog.isVisible() and not dialog.isModal()
        assert dialog.windowModality() == Qt.WindowModality.NonModal
        texts = [b.text() for b in dialog.buttons.buttons()]
        assert sorted(texts) == ["Apply", "Cancel", "OK"]
        # the views stay usable: another view is shown with the dialog open
        assert window.set_view("stereonet") and dialog.isVisible()
        dialog.reject()


def test_decision21_apply_puts_the_data_in_one_step_and_computes_with_the_dialog_open():
    with program() as app:
        window = _window(app)
        dialog = _open(window)
        before = window.wedges_result()[0]
        dialog.trend.set_internal(40.0)
        _apply(dialog)
        assert dialog.isVisible() and window.input_dialog is dialog
        assert window.document.project.section("excavation").trend == 40.0
        assert window.document.history.steps() == ["Input data"]
        data, current = window.wedges_result()
        assert current and data != before
        # applied again with nothing changed: no new step; OK with nothing left closes without one either
        _apply(dialog)
        dialog.accept()
        qapp().processEvents()
        assert window.document.history.steps() == ["Input data"] and window._open_input_data() is None


def test_decision21_asked_again_it_comes_to_the_front_on_the_tab_asked():
    with program() as app:
        window = _window(app)
        dialog = _open(window)
        again = _open(window, "properties")
        assert again is dialog and dialog.tabs.currentWidget() is dialog.properties_editor
        dialog.reject()


def test_decision21_a_change_of_the_model_made_elsewhere_shows_the_model_again():
    with program() as app:
        window = _window(app)
        dialog = _open(window, "joints")
        dialog.rock.set_internal(25.0)  # typed, not applied
        said = []  # what the status bar is told (the pointer over a grey button may say something else after)
        show = window.statusBar().showMessage
        window.statusBar().showMessage = lambda text, ms=0: (said.append(text), show(text, ms))
        window.apply_axis(trend=75.0)  # the panel of the axis, with the dialog open
        qapp().processEvents()
        shown = window.input_dialog
        assert shown is not dialog and shown.isVisible()
        assert shown.trend.internal_value() == 75.0 and shown.rock.internal_value() == 27.0
        assert shown.tabs.currentWidget() is shown.joints_tab  # the same tab
        assert any("Input Data" in text for text in said)
        # undone, it follows too; its own «Apply» does not make it again
        window.do_undo()
        qapp().processEvents()
        shown = window.input_dialog
        assert shown.trend.internal_value() == 0.0
        shown.rock.set_internal(25.0)
        _apply(shown)
        assert window.input_dialog is shown and shown.rock.internal_value() == 25.0
        shown.reject()


# ------------------------------------------------------------ RF-4: the design factor of safety


def test_decision21_the_design_factor_of_safety_is_in_general_and_in_project_settings():
    with program() as app:
        window = _window(app)
        dialog = _open(window)
        assert dialog.design_fs.internal_value() == 1.0 and dialog.design_fs.isVisibleTo(dialog)
        dialog.design_fs.set_internal(1.5)
        _apply(dialog)
        analysis = window.document.project.section("analysis")
        assert analysis.design_fs == 1.5 and window.document.history.steps() == ["Input data"]
        window.do_project_settings()
        settings = window.settings_dialog
        assert settings.page("Design").design_fs.internal_value() == 1.5
        settings.page("Design").design_fs.set_internal(1.2)
        settings.accept()
        qapp().processEvents()
        assert window.input_dialog.design_fs.internal_value() == 1.2  # shown again with the model
        window.input_dialog.reject()


def test_decision21_with_a_design_standard_the_note_says_it_is_an_over_design_factor():
    with program() as app:
        window = _window(app)
        dialog = _open(window)
        assert dialog.design_note.text() == ""  # one row: the note beside the field
        dialog.reject()
        standards = call(app.workspace, "settings_get", project_id=window.project_id)["predefined_standards"]
        window.apply_settings({"design_standard": standards[1]})
        dialog = _open(window)
        assert "over-design" in dialog.design_note.text()
        dialog.reject()


def test_decision21_a_bad_design_factor_greys_ok_and_apply_with_its_reason():
    with program() as app:
        window = _window(app)
        dialog = _open(window)
        dialog.show()
        dialog.design_fs.lineEdit().setText("0")
        apply = dialog.buttons.button(QDialogButtonBox.StandardButton.Apply)
        assert not dialog.ok_button().isEnabled() and not apply.isEnabled()
        assert dialog.reason_label.text() == apply.toolTip() != ""
        dialog.reject()


def test_decision21_the_api_takes_the_design_factor_of_safety_in_the_step_of_input_data():
    with program() as app:
        window = _window(app)
        call(app.workspace, "input_data_set", project_id=window.project_id, design_fs=1.3, compute=False)
        assert window.document.project.section("analysis").design_fs == 1.3
        assert window.document.history.steps() == ["Input data"]
        from ogr_infrablock.api.workspace import ApiError
        from ogr_infrablock.core.messages import ProjectError

        try:
            call(app.workspace, "input_data_set", project_id=window.project_id, design_fs=0.0, compute=False)
        except (ApiError, ProjectError):
            pass
        else:
            raise AssertionError("a design factor of safety of 0 was accepted")
        assert window.document.project.section("analysis").design_fs == 1.3


# ------------------------------------------------------------ the tutorial of the vertical shaft (rule 1)


def test_decision21_the_vertical_shaft_of_the_reference_with_apply_ten_times_without_closing_the_dialog():
    # its initial model: J1 60/180, J2 90/060, J3 55/300 of one property (φ 35°), a shaft 100 m long, dry
    project = project_with(SHAFT_TUTORIAL_SECTION, [(d, dd, "p1") for d, dd in SHAFT_TUTORIAL_JOINTS],
                           properties=(joint_property("p1", 0.0, 35.0),), mode="shaft", end_wedges=False)
    project = project.with_section("excavation", replace(project.section("excavation"), length_on=True, length=100.0))
    with program() as app:
        window = _window(app)
        window.document.edit("The tutorial", project)
        window.changed()
        dialog = _open(window, "general")
        dialog.length.set_internal(10.0)  # «limit the Length to 10 m»
        _apply(dialog)
        dialog.open_tab("properties")
        page = dialog.water_page
        dialog.properties_editor.tabs.setCurrentWidget(page)
        page.type_combo.setCurrentIndex(page.type_combo.findData("distance"))
        seen = {}
        for depth in range(0, 100, 10):  # the offset of the phreatic surface, 0 to 90 m, «Apply» each time
            page.distance.set_internal(float(depth))
            _apply(dialog)
            assert window.input_dialog is dialog and dialog.isVisible()
            data, current = window.wedges_result()
            assert current
            seen[depth] = {w["number"]: w["fs"] for w in data["wedges"] if w["valid"]}
        assert window.document.history.steps()[1:] == ["Input data"] * 11  # the length and the ten offsets
        # its captures at 0 and 10 m (three decimals) and its finished file at 90 m (four)
        for depth, published, half in ((0, SHAFT_TUTORIAL[(10.0, 0.0)], 5e-4), (10, SHAFT_TUTORIAL[(10.0, 10.0)], 5e-4),
                                       (90, {n: {"fs": fs} for n, fs in SHAFT_TUTORIAL_FINISHED_FS.items()}, 5e-5)):
            for number, expected in published.items():
                assert abs(seen[depth][number] - expected["fs"]) <= half, (depth, number, seen[depth][number])
        dialog.reject()
