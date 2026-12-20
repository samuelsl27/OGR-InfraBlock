# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 002, decision 29 (Revision 01, R01-27, RF-2): while a drawing command runs, what is typed with the focus on
the drawing goes to the X,Y entry; starting a command gives the focus to the drawing.

With real events: a click on the view (the point is the one the view snaps to) and keys to the widget with the
focus, one by one. Before the change the keys typed after a click on the drawing were lost: the command kept waiting
and the surface did not move (Tutorial 10 of the review)."""

from __future__ import annotations

from _gui import program, qapp
from PySide6.QtCore import QPoint, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from ogr_coreblock.ui.editors import ValueBox

GROUND_LINE = [(-10.0, 7.0), (10.0, 7.0)]


def _window(app):
    window = app.new_project()
    window.resize(1100, 700)
    window.show()
    window.activateWindow()
    QTest.qWaitForWindowExposed(window)
    QTest.qWait(50)
    return window


def _click_on_view(window, dx: int = 0, dy: int = 0) -> None:
    view = window.view
    QTest.mouseClick(view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier,
                     QPoint(view.width() // 2 + dx, view.height() // 2 + dy))
    QTest.qWait(20)


def _keys(text: str) -> None:
    for char in text:
        QTest.keyClick(QApplication.focusWidget(), char)
        QTest.qWait(10)


def _enter() -> None:
    QTest.keyClick(QApplication.focusWidget(), Qt.Key.Key_Return)
    QTest.qWait(20)


def test_decision29_the_ground_surface_moves_by_a_click_and_a_point_typed_on_the_drawing():
    with program() as app:
        window = _window(app)
        window.run("surface_set", kind="ground", vertices=[list(p) for p in GROUND_LINE])
        window.changed()
        window.actions_by_key["move_ground_surface"].trigger()
        _click_on_view(window)
        base = window.command.base
        assert base is not None and QApplication.focusWidget() is window.view
        _keys("7,71")
        entry = window.statusBar().coord_input
        assert entry.text() == "7,71" and QApplication.focusWidget() is entry  # before: "" and the view
        _enter()
        assert window.command is None
        moved = window.document.project.section("boundaries").surface("ground").vertices
        dx, dy = 7.0 - base[0], 71.0 - base[1]
        assert all(abs(x - (x0 + dx)) < 1e-9 and abs(y - (y0 + dy)) < 1e-9
                   for (x, y), (x0, y0) in zip(moved, GROUND_LINE))
        assert window.document.history.steps()[-1:] == ["Move ground surface"]


def test_decision29_a_section_drawn_by_a_click_and_points_typed_on_the_drawing():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        _click_on_view(window)
        first = window.command.points[0]
        for text in ("@6,0", "@0,4", "@-6,0"):
            _keys(text)
            _enter()
        _keys("c")  # in the entry the letter is text, given with Enter (spec 002, decision 1)
        _enter()
        assert window.command is None
        x, y = first
        assert window.document.project.section("section").vertices == (
            (x, y), (x + 6.0, y), (x + 6.0, y + 4.0), (x, y + 4.0))


def test_decision29_a_letter_of_an_option_on_the_drawing_is_still_its_shortcut():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        for dx in (-60, 0, 60):
            _click_on_view(window, dx)
        assert len(window.command.points) == 3 and QApplication.focusWidget() is window.view
        QTest.keyClick(window.view, Qt.Key.Key_U)  # «Undo Vertex» (RF-4)
        assert len(window.command.points) == 2 and window.statusBar().coord_input.text() == ""
        # a letter the command does not take at this step is no shortcut: it is typed, and the entry says why it
        # cannot read it
        QTest.keyClick(window.view, Qt.Key.Key_I)  # «Circle...» only before the first vertex (RF-8)
        entry = window.statusBar().coord_input
        assert entry.text() == "i" and QApplication.focusWidget() is entry
        _enter()
        assert len(window.command.points) == 2 and window.statusBar().currentMessage()


def test_decision29_keys_with_ctrl_and_keys_without_text_stay_with_the_drawing():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        for dx in (-60, 0, 60):
            _click_on_view(window, dx)
        QTest.keyClick(window.view, Qt.Key.Key_Left)
        QTest.keyClick(window.view, Qt.Key.Key_7, Qt.KeyboardModifier.ControlModifier)
        entry = window.statusBar().coord_input
        assert entry.text() == "" and QApplication.focusWidget() is window.view
        QTest.keyClick(window.view, Qt.Key.Key_Escape)  # «Cancel Command»
        assert window.command is None


def test_decision29_a_field_of_the_side_panel_keeps_its_keys_and_without_a_command_nothing_moves():
    with program() as app:
        window = _window(app)
        window.run("surface_set", kind="ground", vertices=[list(p) for p in GROUND_LINE])
        window.changed()
        window.do_show_axis_panel(True)
        qapp().processEvents()
        box = window.axis_panel.findChildren(ValueBox)[0]
        box.setFocus()
        window.actions_by_key["move_ground_surface"].trigger()
        assert QApplication.focusWidget() is window.view  # starting a command gives the focus to the drawing
        box.setFocus()
        box.lineEdit().selectAll()
        QTest.keyClick(box.lineEdit(), "5")
        entry = window.statusBar().coord_input
        assert box.lineEdit().text().startswith("5") and entry.text() == ""
        window.actions_by_key["cancel_command"].trigger()
        window.view.setFocus()
        QTest.keyClick(window.view, "5")
        assert entry.text() == "" and QApplication.focusWidget() is window.view
