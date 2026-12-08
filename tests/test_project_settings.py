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
        assert titles == ["Units"] and dialog.page("Analysis") is None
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
