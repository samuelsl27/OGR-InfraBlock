# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001, RF-28, RF-29 and RF-34: the command search of OGR-GUI in the window (task T31).

The search is OGR-GUI's (``ogr_ui.command_search``, 0.2.1, through OGR-CoreBlock 0.1.1); these tests
check that this window puts it where the spec says and that it finds this window's own commands. They
drive it with the keyboard through ``ogr_ui.testing.commands``, without a screen."""

from __future__ import annotations

from _gui import answers, folder, menu_tree, program, qapp
from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QPushButton

from ogr_ui import command_search
from ogr_ui.testing import commands


def test_find_command_is_in_view_with_ctrl_k_and_on_the_toolbar():
    with program() as app:
        window = app.new_project()
        action = window.actions_by_key["find_command"]
        assert action is command_search.install(window).action
        assert action in menu_tree(window.menus["view"]) and action in window.toolbar.actions()
        assert action.text() == "Find Command..." and action.shortcut() == QKeySequence("Ctrl+K")
        assert action.shortcutContext() == Qt.ShortcutContext.WindowShortcut and action in window.actions()
        # Qt runs neither of two actions that share a shortcut
        others = [a.text() for a in window.findChildren(type(action))
                  if a is not action and a.shortcut() == QKeySequence("Ctrl+K")]
        assert others == []


def test_calculo_finds_compute_in_spanish_and_compute_in_english():
    with program() as app:
        window = app.new_project()
        assert "Compute" in commands.names(commands.find(window, "compute"))
        app.change_language("es")
        qapp().processEvents()
        (window,) = app.windows()
        assert window.actions_by_key["find_command"].text() == "Buscar orden..."
        assert "Calcular" in commands.names(commands.find(window, "calculo"))
        assert "Calcular" in commands.names(commands.find(window, "compute"))  # English, in Spanish
        assert "Ajustes del proyecto..." in commands.names(commands.find(window, "AJUSTES"))


def test_a_recent_file_is_found_and_opened_from_the_search():
    with program() as app, folder() as where:
        window = app.new_project()
        path = where / "cavern.ogrib"
        with answers(save_path=lambda w, name: str(path)):
            window.do_save_as()
        window.do_close()
        window = app.new_project()
        found = commands.find(window, "cavern")
        assert commands.names(found) == ["cavern.ogrib"], commands.names(found)
        commands.type_in(window, "cavern")
        assert commands.choose(window, "cavern.ogrib") is True
        assert any(w.document.path == path.resolve() for w in app.windows())


def test_a_disabled_command_shows_its_reason_does_not_run_and_escape_closes_only_the_search():
    with program() as app:
        window = app.new_project()
        shown = commands.type_in(window, "redo")
        (entry,) = [e for e in shown if e.name == "Redo"]
        assert not entry.enabled and entry.reason == "There is nothing to redo"
        assert commands.choose(window, "Redo") is False
        assert commands.shown(window), "the search closed on a disabled command"
        commands.escape(window)
        assert commands.shown(window) == [] and window.isVisible() and app.windows() == [window]
        # an enabled one runs, and the search closes to run it
        commands.type_in(window, "toolbar")
        assert commands.choose(window, "Toolbar") is True
        assert not window.actions_by_key["show_toolbar"].isChecked() and commands.shown(window) == []


def test_ctrl_k_answers_with_the_focus_anywhere_and_after_a_dialog():
    with program() as app:
        window = app.new_project()
        window.activateWindow()
        assert QTest.qWaitForWindowActive(window)
        editor = QPushButton("child", window)
        window.setCentralWidget(editor)
        editor.setFocus()
        window.do_project_settings()
        window.settings_dialog.reject()
        # what the system does when a dialog closes; the off-screen platform does not (OGR-GUI's note)
        window.windowHandle().requestActivate()
        QApplication.processEvents()
        commands.press_ctrl_k(QApplication.focusWidget() or window)
        assert commands.search_of(window).isVisible(), "Ctrl+K did not reach the window after a dialog"
        commands.escape(window)
        assert not commands.search_of(window).isVisible()
