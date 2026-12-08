# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 004, RF-6, RF-13, RF-33, RF-34: the menu «Joints» and the status bar, off screen.

Each entry of the menu is reachable from the command search; «Joint Orientations...» and «Joint
Properties...» open «Input Data» on their tab; the previous and the next combination are one step each and,
with three joints, are grey with their reason; the status bar says the three joints of the combination with
their colour, number and orientation."""

from __future__ import annotations

from _gui import program, qapp
from ogr_ui.testing import menus

from ogr_infrablock.gui.joint_values import joint_colour

FIVE = [{"dip": 45.0, "dip_direction": 180.0}, {"dip": 45.0, "dip_direction": 60.0},
        {"dip": 45.0, "dip_direction": 300.0}, {"dip": 50.0, "dip_direction": 180.0},
        {"dip": 55.0, "dip_direction": 5.0}]


def _window(app):
    window = app.new_project()
    window.resize(1100, 700)
    qapp().processEvents()
    return window


def test_the_menu_joints_has_its_entries_in_order_and_each_is_reachable():
    with program() as app:
        window = _window(app)
        texts = [a.text() for a in window.menus["joints"].actions() if not a.isSeparator()]
        assert texts == ["Joint Orientations...", "Joint Properties...", "Import Joints...",
                         "Previous Joint Combination", "Next Joint Combination",
                         "Combination Analyzer..."]  # spec 005, RF-26
        assert menus.unreachable(window, window.actions_by_key) == []
        assert menus.silent_disabled(window, window.actions_by_key) == []


def test_the_orientations_and_the_properties_open_input_data_on_their_tab():
    with program() as app:
        window = _window(app)
        window.actions_by_key["joint_orientations"].trigger()
        qapp().processEvents()
        dialog = window.input_dialog
        assert dialog.tabs.currentWidget() is dialog.joints_tab
        dialog.reject()
        window.actions_by_key["joint_properties"].trigger()
        qapp().processEvents()
        dialog = window.input_dialog
        assert dialog.tabs.currentWidget() is dialog.properties_editor
        dialog.reject()
        window.actions_by_key["input_data"].trigger()
        qapp().processEvents()
        assert window.input_dialog.tabs.currentIndex() == 0
        window.input_dialog.reject()


def test_with_three_joints_the_combination_commands_are_grey_with_their_reason():
    with program() as app:
        window = _window(app)
        for key in ("previous_combination", "next_combination"):
            action = window.actions_by_key[key]
            assert not action.isEnabled()
            assert action.statusTip() == "There are only three joints: there is no other combination"


def test_the_next_and_the_previous_combination_are_one_step_each():
    with program() as app:
        window = _window(app)
        window.run("joints_set", joints=FIVE)
        window.changed()
        assert window.actions_by_key["next_combination"].isEnabled()
        window.actions_by_key["next_combination"].trigger()
        assert window.document.project.section("joints").combination == (1, 2, 4)
        window.actions_by_key["previous_combination"].trigger()
        window.actions_by_key["previous_combination"].trigger()
        assert window.document.project.section("joints").combination == (3, 4, 5)
        assert window.document.history.steps() == ["Joints"] + ["Joint combination"] * 3
        assert window.actions_by_key["undo"].text() == "Undo: Joint combination"


def test_the_status_bar_says_the_three_joints_of_the_combination_in_their_colour():
    with program() as app:
        window = _window(app)
        label = window.status_slot("joints")
        text = label.text()
        assert "J1: 45/180" in text and "J2: 45/060" in text and "J3: 45/300" in text
        assert joint_colour(1) in text and joint_colour(3) in text
        window.run("joints_set", joints=FIVE, combination=[5, 4, 1])
        window.changed()
        text = label.text()
        assert text.index("J5: 55/005") < text.index("J4: 50/180") < text.index("J1: 45/180")
        assert "J2" not in text and joint_colour(5) in text


def test_in_spanish_the_menu_and_the_tabs_read_in_spanish():
    with program() as app:
        window = _window(app)
        app.change_language("es")
        qapp().processEvents()
        (window,) = app.windows()
        texts = [a.text() for a in window.menus["joints"].actions() if not a.isSeparator()]
        assert texts == ["Orientaciones de juntas...", "Propiedades de junta...", "Importar juntas...",
                         "Combinación de juntas anterior", "Combinación de juntas siguiente",
                         "Analizador de combinaciones..."]
        window.actions_by_key["joint_orientations"].trigger()
        qapp().processEvents()
        dialog = window.input_dialog
        assert [dialog.tabs.tabText(i) for i in range(3)] == ["General", "Orientaciones de juntas",
                                                              "Propiedades de junta"]
        assert dialog.joints_tab.count_label.text() == "Tres juntas: una sola combinación"
        dialog.reject()
