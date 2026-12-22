# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 003, RF-4–RF-6, RF-8: the panel of the axis, off screen.

Each arrow is one step of the history and recomputes; Shift makes it 10°; the trend goes round
(−1 → 359); a plunge out of 0–90 is said in line and not applied; in a vertical shaft the plunge is
grey with the reason next to it. «View → Axis Panel» shows and hides it."""

from __future__ import annotations

from _fakes import CALLS, PERIMETER, analyses
from _gui import menu_tree, program, qapp
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest


def _window(app):
    window = app.new_project()
    window.resize(1100, 700)
    window.show()
    qapp().processEvents()
    return window


def _axis(window):
    excavation = window.document.project.section("excavation")
    return excavation.trend, excavation.plunge


def test_each_arrow_is_one_step_and_shift_makes_it_ten_degrees():
    with program() as app:
        window = _window(app)
        panel = window.axis_panel
        assert panel.isVisible() and window.actions_by_key["show_axis_panel"].isChecked()
        assert panel.trend.suffix() == "°" and panel.plunge.suffix() == "°"
        panel.trend.setFocus()
        QTest.keyClick(panel.trend, Qt.Key.Key_Up)
        assert _axis(window) == (1.0, 0.0)
        QTest.keyClick(panel.trend, Qt.Key.Key_Up, Qt.KeyboardModifier.ShiftModifier)
        assert _axis(window) == (11.0, 0.0)
        panel.plunge.stepBy(5)
        assert _axis(window) == (11.0, 5.0)
        assert window.document.history.steps() == ["Tunnel axis"] * 3


def test_the_trend_goes_round_and_a_written_value_is_applied_when_the_box_is_left():
    with program() as app:
        window = _window(app)
        panel = window.axis_panel
        panel.trend.stepBy(-1)
        assert _axis(window)[0] == 359.0 and panel.trend.internal_value() == 359.0
        panel.trend.lineEdit().setText("725")
        panel.trend.editingFinished.emit()
        assert _axis(window)[0] == 5.0 and panel.trend.internal_value() == 5.0


def test_a_plunge_out_of_0_to_90_is_said_in_line_and_not_applied():
    with program() as app:
        window = _window(app)
        panel = window.axis_panel
        panel.plunge.lineEdit().setText("95")
        panel.plunge.editingFinished.emit()
        assert _axis(window) == (0.0, 0.0) and window.document.history.steps() == []
        assert panel.note.text() == "Must be 90° or less" and panel.note.isVisible()


def test_a_change_of_the_axis_recomputes_what_is_out_of_date():
    with analyses(PERIMETER), program() as app:
        window = _window(app)
        CALLS.clear()
        window.axis_panel.trend.stepBy(1)
        assert CALLS == ["perimeter"] and window.document.out_of_date() == ()


def test_in_a_shaft_the_plunge_is_grey_with_its_reason_and_the_tunnel_plunge_comes_back():
    with program() as app:
        window = _window(app)
        panel = window.axis_panel
        panel.plunge.stepBy(20)
        window.apply_settings({"mode": "shaft"})
        assert not panel.plunge.isEnabled() and panel.plunge.internal_value() == 90.0
        assert panel.note.text() == "Vertical shaft: the plunge is 90°; the trend orients the Y axis of the section"
        panel.trend.stepBy(1)
        assert _axis(window) == (1.0, 20.0)
        window.apply_settings({"mode": "tunnel"})
        assert panel.plunge.isEnabled() and panel.plunge.internal_value() == 20.0 and not panel.note.isVisible()


def test_view_axis_panel_hides_and_shows_it():
    with program() as app:
        window = _window(app)
        action = window.actions_by_key["show_axis_panel"]
        assert action.isCheckable() and menu_tree(window.menus["view"]).count(action) == 1
        action.trigger()
        assert not window.axis_panel.isVisible() and not action.isChecked()
        action.trigger()
        assert window.axis_panel.isVisible()
