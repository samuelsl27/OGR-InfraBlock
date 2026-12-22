# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001, decision 65, and spec 009, decision 44 (Revision 01, R01-11, RF-6): the icons of the tool bar and the
bars of the two support designers.

Before: eight buttons of text and no bar in the designers."""

from __future__ import annotations

from _gui import program, qapp
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage
from PySide6.QtWidgets import QToolButton

from ogr_ui import themes

from ogr_infrablock.gui.main_window import TOOLBAR_ICONS
from ogr_infrablock.gui.support_window import DESIGNER_TOOLBARS


def _pixels(icon) -> QImage:
    return icon.pixmap(16, 16).toImage()


def test_decision65_every_button_of_the_bar_has_the_icon_of_the_suite_and_its_name_in_its_tip():
    with program() as app:
        window = app.new_project()
        keys = [a.data() for a in window.toolbar.actions() if not a.isSeparator() and a.data()]
        assert keys == ["new", "open", "save", "undo", "redo", "find_command", "compute", "project_settings"]
        assert set(keys) == set(TOOLBAR_ICONS)
        for key in keys:
            action = window.actions_by_key[key]
            button = window.toolbar.widgetForAction(action)
            assert isinstance(button, QToolButton)
            assert not action.icon().isNull(), key
            assert button.toolButtonStyle() == Qt.ToolButtonStyle.ToolButtonIconOnly, key
            assert action.toolTip(), key
        assert "Ctrl+S" in window.actions_by_key["save"].toolTip()


def test_decision65_the_icons_are_made_again_with_the_colours_of_a_new_theme():
    with program() as app:
        window = app.new_project()
        before = {key: _pixels(window.actions_by_key[key].icon()) for key in TOOLBAR_ICONS}
        app.change_theme("dark")
        qapp().processEvents()
        after = {key: _pixels(window.actions_by_key[key].icon()) for key in TOOLBAR_ICONS}
        changed = [key for key in TOOLBAR_ICONS if before[key] != after[key]]
        assert "save" in changed and "new" in changed  # drawn in the colour of the text of the theme
        app.change_theme("light")
        assert themes.current_theme() == "light"


def test_decision65_the_bar_fits_in_1280_px():
    with program() as app:
        window = app.new_project()
        assert window.toolbar.sizeHint().width() <= 1280


def test_decision44_each_designer_shows_its_bar_and_only_there():
    with program() as app:
        window = app.new_project()
        bars = window.designer_toolbars
        assert set(bars) == {"perimeter", "end"}
        assert all(bar.isHidden() for bar in bars.values())
        for view in ("perimeter", "end"):
            assert window.set_view(view)
            qapp().processEvents()
            assert not bars[view].isHidden() and all(bar.isHidden() for key, bar in bars.items() if key != view)
            keys = [a.data() for a in bars[view].actions() if not a.isSeparator()]
            assert keys == list(DESIGNER_TOOLBARS[view])
            for key in keys:
                assert not window.actions_by_key[key].icon().isNull(), key
                assert window.actions_by_key[key] in window.menus["support"].actions()  # rule 3: in its menu
        window.set_view("wedges3d")
        qapp().processEvents()
        assert all(bar.isHidden() for bar in bars.values())


def test_decision44_the_bars_of_the_designers_are_the_commands_of_the_spec():
    assert DESIGNER_TOOLBARS == {
        "perimeter": ("add_bolt_pattern", "add_spot_bolt", "add_shotcrete_layer", "add_pressure", "bolt_properties",
                      "shotcrete_properties"),
        "end": ("add_end_bolt_pattern", "add_end_spot_bolt", "end_shotcrete_pressure", "bolt_properties")}
