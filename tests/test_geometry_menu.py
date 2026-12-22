# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 002, decision 34, and spec 006, decision 18 (Revision 01, R01-09, RF-5): the menu of the right button in the
view of the section — the options of the drawing command running, or the commands of the surface or of the section
under the cursor — and the surfaces in the menu of a designer. Every entry is the action of the menu «Geometry»
(rule 3: the menu of the right button is a shortcut)."""

from __future__ import annotations

from _gui import program, qapp
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest

GROUND = [(-10.0, 7.0), (10.0, 7.0)]
RING = [(-8.0, -8.0), (8.0, -8.0), (8.0, 8.0), (-8.0, 8.0)]


def _window(app):
    window = app.new_project()  # the circle of radius 5 round (0, 0)
    window.resize(1100, 700)
    window.show()
    QTest.qWaitForWindowExposed(window)
    window.run("surface_set", kind="ground", vertices=[list(p) for p in GROUND])
    window.changed()
    qapp().processEvents()
    return window


def _keys(menu) -> list[str]:
    actions = {id(action): key for key, action in menu.parent().actions_by_key.items()}
    return [actions.get(id(a), a.text()) for a in menu.actions() if not a.isSeparator()]


def _type(window, text):
    entry = window.statusBar().coord_input
    entry.setText(text)
    QTest.keyClick(entry, Qt.Key.Key_Return)


def test_decision34_on_the_section_its_commands():
    with program() as app:
        window = _window(app)
        for x, y in ((0.0, 0.0), (5.0, 0.0), (2.0, -3.0)):  # inside, on the contour, inside
            menu = window.geometry_menu(x, y)
            assert _keys(menu) == ["add_vertices", "move_vertices", "delete_vertices", "simplify", "cleanup",
                                   "delete_section"], (x, y)
            assert menu.actions()[0] is window.actions_by_key["add_vertices"]
        assert window.geometry_menu(20.0, -20.0) is None  # away from everything: none, as before


def test_decision18_on_a_surface_its_commands_and_move_takes_a_typed_point():
    with program() as app:
        window = _window(app)
        assert _keys(window.geometry_menu(3.0, 7.0)) == ["edit_ground_surface", "move_ground_surface",
                                                        "delete_ground_surface"]
        near = 3.0 / window.view.scale  # three pixels off the line
        assert _keys(window.geometry_menu(-6.0, 7.0 + near))[0] == "edit_ground_surface"
        window.run("surface_set", kind="truncation", vertices=[list(p) for p in RING], closed=True)
        window.changed()
        assert _keys(window.geometry_menu(8.0, 0.0)) == ["edit_truncation_surface", "move_truncation_surface",
                                                        "delete_truncation_surface"]
        assert _keys(window.geometry_menu(0.0, 0.0))[0] == "add_vertices"  # inside the ring: the section
        # «Move» from the menu, a click on the left end and the point typed (the tutorial of the ground surface)
        window.geometry_menu(3.0, 7.0).actions()[1].trigger()
        window.command.point(-10.0, 7.0)
        _type(window, "7 71")
        moved = window.document.project.section("boundaries").surface("ground").vertices
        assert moved == ((7.0, 71.0), (27.0, 71.0))
        menu = window.geometry_menu(10.0, 71.0)  # found where it is now
        menu.actions()[2].trigger()
        assert window.document.project.section("boundaries").surface("ground") is None


def test_decision34_while_drawing_the_options_of_the_command():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        menu = window.geometry_menu(3.0, 7.0)  # on the ground: the command's, not the surface's
        assert _keys(menu) == ["draw_table", "draw_circle", "finish_command", "cancel_command"]
        assert not window.actions_by_key["finish_command"].isEnabled()
        for text in ("0 0", "6 0", "6 4"):
            _type(window, text)
        menu = window.geometry_menu(0.0, 0.0)
        assert _keys(menu) == ["draw_undo", "draw_close", "draw_table", "draw_arc", "finish_command",
                               "cancel_command"]
        menu.actions()[1].trigger()  # close
        assert window.command is None and len(window.document.project.section("section").vertices) == 3


def test_decision18_the_surface_in_the_menu_of_a_designer():
    with program() as app:
        window = _window(app)
        window.actions_by_key["perimeter_designer"].trigger()
        qapp().processEvents()
        assert window.view_mode == "perimeter"
        texts = _keys(window.designer_menu(3.0, 7.0))
        assert texts[:3] == ["edit_ground_surface", "move_ground_surface", "delete_ground_surface"], texts
        away = _keys(window.designer_menu(20.0, -20.0))
        assert "edit_ground_surface" not in away
        assert window.geometry_menu(0.0, 0.0) is None  # the section has no menu of its own in a designer


def test_decision34_the_right_button_on_the_view_shows_the_menu():
    with program() as app:
        window = _window(app)
        view = window.view
        at = view.to_screen(3.0, 7.0).toPoint()
        from PySide6.QtGui import QContextMenuEvent

        event = QContextMenuEvent(QContextMenuEvent.Reason.Mouse, at, view.mapToGlobal(at))
        view.contextMenuEvent(event)
        menu = window.context_menu
        assert _keys(menu)[0] == "edit_ground_surface"
        menu.close()
