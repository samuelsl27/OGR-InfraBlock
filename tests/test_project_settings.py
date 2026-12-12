# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001, RF-23 to RF-27: «Analysis > Project Settings...», off screen.

The pages come from a registry; a page with no field is not shown; accepting makes one step of the
history; «Defaults...» stores or forgets the user's settings for new projects (rule 7: each is shown
to move what a new project gets)."""

from __future__ import annotations

from _fakes import END, PERIMETER, analyses
from _gui import program, qapp
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest

from ogr_ui.i18n import current_language, set_language

#: the screen of the guide (1366×768) less the task bar
SCREEN = (1366, 728)


def _open(window):
    window.actions_by_key["project_settings"].trigger()
    qapp().processEvents()
    return window.settings_dialog


def test_the_dialog_is_ctrl_j_and_has_no_analysis_page_without_analyses():
    with analyses(), program() as app:
        window = app.new_project()
        action = window.actions_by_key["project_settings"]
        assert action.shortcut().toString() == "Ctrl+J"
        dialog = _open(window)
        titles = [dialog.tree.topLevelItem(i).text(0) for i in range(dialog.tree.topLevelItemCount())]
        # spec 003 brings «Excavation» and «Design» (RF-7, RF-14, RF-16, RF-23); spec 012 «Sampling» and «Random
        # Numbers»; spec 014 «Project Summary»
        assert titles == ["Units", "Excavation", "Design", "Sampling", "Random Numbers", "Project Summary"]
        assert dialog.page("Analysis") is None
        dialog.reject()


def test_all_analyses_unticked_are_not_accepted_and_the_page_says_why():
    with analyses(PERIMETER, END), program() as app:
        window = app.new_project()
        dialog = _open(window)
        page = dialog.page("Analysis")
        assert sorted(page.boxes) == ["end", "perimeter"] and dialog.ok.isEnabled()
        for box in page.boxes.values():
            box.setChecked(False)
        assert not dialog.ok.isEnabled()
        assert page.warning.text() == "Analyses: at least one analysis must be active"
        assert dialog.ok.toolTip() == page.warning.text()
        dialog.accept()  # refused while not valid
        assert dialog.isVisible()
        page.boxes["end"].setChecked(True)
        assert dialog.ok.isEnabled() and page.warning.text() == ""
        dialog.accept()
        assert dict(window.document.project.section("settings").analyses) == {"perimeter": False, "end": True}


def test_imperial_changes_the_units_listed_and_accepting_is_one_step():
    with analyses(PERIMETER), program() as app:
        window = app.new_project()
        dialog = _open(window)
        units = dialog.page("Units")
        assert "Length: m" in units.units.text() and "Stress: kPa" in units.units.text()
        units.system.setCurrentIndex(units.system.findData("imperial_psf"))
        assert "Length: ft" in units.units.text() and "Stress: psf" in units.units.text()
        dialog.accept()
        qapp().processEvents()
        assert window.document.project.units == "imperial_psf"
        assert window.document.history.steps() == ["Project settings"]
        assert window.actions_by_key["undo"].text() == "Undo: Project settings"


def test_escape_closes_only_the_open_editor():
    with program() as app:
        window = app.new_project()
        dialog = _open(window)
        combo = dialog.page("Units").system
        combo.showPopup()
        qapp().processEvents()
        popup = combo.view()
        assert popup.isVisible()
        QTest.keyClick(popup, Qt.Key.Key_Escape)
        qapp().processEvents()
        assert not popup.isVisible() and dialog.isVisible()
        dialog.reject()


def test_the_dialog_fits_the_screen_in_both_languages():
    language = current_language()
    try:
        for code in ("en", "es"):
            set_language(code)
            with analyses(PERIMETER, END), program() as app:
                window = app.new_project()
                dialog = _open(window)
                # what the content asks for (the off-screen platform's own screen is only 800 wide,
                # so the size it opens at says nothing about 1366×768)
                hint = dialog.sizeHint().expandedTo(dialog.minimumSizeHint())
                assert hint.width() <= SCREEN[0] and hint.height() <= SCREEN[1], (code, hint)
                dialog.reject()
    finally:
        set_language(language)


# ------------------------------------------------------------ T22: «Defaults...» (RF-5, RF-26)


def test_the_users_defaults_reach_new_projects_and_can_be_forgotten():
    with analyses(PERIMETER, END), program() as app:
        window = app.new_project()
        dialog = _open(window)
        dialog.page("Units").system.setCurrentIndex(dialog.page("Units").system.findData("imperial_psf"))
        dialog.page("Analysis").boxes["end"].setChecked(False)
        dialog.make_default.trigger()
        dialog.reject()  # the defaults are stored even when this project keeps its own settings
        assert window.document.project.units == "metric_kpa"
        second = app.new_project()
        assert second.document.project.units == "imperial_psf"
        assert dict(second.document.project.section("settings").analyses) == {"perimeter": True, "end": False}
        dialog = _open(second)
        dialog.restore.trigger()
        assert dialog.page("Units").system.currentData() == "metric_kpa"
        assert all(box.isChecked() for box in dialog.page("Analysis").boxes.values())
        dialog.reject()
        assert app.user_defaults() is None
        assert app.new_project().document.project.units == "metric_kpa"


# ------------------------------------------------------------ spec 003, T11: «Excavation» and «Design»


def test_the_mode_the_end_wedges_the_design_fs_and_the_standard_are_one_step():
    with program() as app:
        window = app.new_project()
        dialog = _open(window)
        excavation, design = dialog.page("Excavation"), dialog.page("Design")
        assert [excavation.mode.itemText(i) for i in range(2)] == ["Tunnel", "Vertical Shaft"]
        assert excavation.end_wedges.isChecked() and excavation.end_wedges.text() == "Compute end wedges"
        excavation.mode.setCurrentIndex(excavation.mode.findData("shaft"))
        excavation.end_wedges.setChecked(False)
        design.design_fs.set_internal(1.5)
        names = [design.editor.list.item(i).text() for i in range(design.editor.list.count())]
        design.editor.list.setCurrentRow(names.index("Eurocode 7, Design Approach 2"))
        assert not design.editor.over_design_note.isHidden()  # the FS is an over-design factor (RF-24)
        dialog.accept()
        options = window.document.project.section("analysis")
        assert (options.mode, options.end_wedges, options.design_fs) == ("shaft", False, 1.5)
        assert options.standard.name == "eurocode_7_da2"
        assert window.document.history.steps() == ["Project settings"]
        assert not window.axis_panel.plunge.isEnabled()  # the mode reaches the panel (RF-8)


def test_a_standard_of_the_user_is_kept_in_the_project_and_a_bad_fs_greys_ok():
    with program() as app:
        window = app.new_project()
        dialog = _open(window)
        design = dialog.page("Design")
        added = design.editor.add()
        dialog.accept()
        options = window.document.project.section("analysis")
        assert options.standard == added and options.standards == (added,)
        dialog = _open(window)
        design = dialog.page("Design")
        assert design.editor.current().name == added.name
        design.design_fs.lineEdit().setText("0")
        assert not dialog.ok.isEnabled() and design.warning.text() == "Must be greater than 0"
        dialog.reject()


def test_the_defaults_of_the_user_keep_the_analysis_and_the_factory_ones_put_it_back():
    with program() as app:
        window = app.new_project()
        dialog = _open(window)
        dialog.page("Excavation").mode.setCurrentIndex(dialog.page("Excavation").mode.findData("shaft"))
        dialog.page("Design").design_fs.set_internal(1.3)
        dialog.make_default.trigger()
        dialog.reject()
        second = app.new_project().document.project.section("analysis")
        assert (second.mode, second.design_fs) == ("shaft", 1.3)
        dialog = _open(window)
        dialog.page("Excavation").mode.setCurrentIndex(1)
        dialog.restore.trigger()
        assert dialog.page("Excavation").mode.currentData() == "tunnel"
        assert dialog.page("Design").design_fs.internal_value() == 1.0
        assert dialog.page("Design").editor.current().name == "none"
        dialog.reject()
