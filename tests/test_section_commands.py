# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 002: the drawing commands of the section, off screen (RF-3 to RF-9, RF-11 to RF-14).

The commands take points from the view (a click, already snapped) and from the X,Y entry of OGR-GUI,
letters from the menu «Geometry» (their shortcuts) and from the X,Y entry, Enter and Escape. The tests
hand them points as the view and the entry do, without a mouse."""

from __future__ import annotations

from _gui import program, qapp
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest

from ogr_infrablock.gui.section_commands import DrawSection

BOX = [(0.0, 0.0), (6.0, 0.0), (6.0, 4.0), (3.0, 6.0), (0.0, 4.0)]


def _window(app):
    window = app.new_project()
    window.resize(1100, 700)
    qapp().processEvents()
    return window


def _click(window, x, y):
    window.view.picked.emit(float(x), float(y))


def _type(window, text):
    entry = window.statusBar().coord_input
    entry.setText(text)
    QTest.keyClick(entry, Qt.Key.Key_Return)


def _steps(window):
    return window.document.history.steps()


# ------------------------------------------------------------ T18: drawing a section (RF-3 to RF-5, RF-11)


def test_add_section_takes_clicks_and_closes_with_the_letter_c():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        assert isinstance(window.command, DrawSection)
        assert window.status_slot("command").text().startswith("Enter a vertex")
        for x, y in BOX:
            _click(window, x, y)
        assert window.view.preview == BOX and window.view.rubber
        window.actions_by_key["draw_close"].trigger()
        assert window.command is None and window.document.project.section("section").vertices == tuple(BOX)
        assert _steps(window) == ["Add section"]
        assert "replaced" in window.statusBar().currentMessage()  # RF-11: said, not asked


def test_points_typed_in_the_xy_entry_absolute_relative_and_polar_are_vertices():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        for text in ("0,0", "@6,0", "@4<90", "3, 6", "@-3,-2"):
            _type(window, text)
        points = window.command.points
        assert points[:4] == [(0.0, 0.0), (6.0, 0.0), (6.0, 4.0), (3.0, 6.0)]
        assert points[4] == (0.0, 4.0)
        _type(window, "c")
        assert window.document.project.section("section").vertices == tuple(BOX)


def test_typed_points_are_in_the_length_unit_of_the_project():
    with program() as app:
        window = _window(app)
        window.apply_settings({"units": "imperial_psf"})
        window.actions_by_key["add_section"].trigger()
        _type(window, "10,0")
        x, y = window.command.points[0]
        assert abs(x - 3.048) < 1e-12 and y == 0.0


def test_u_takes_back_the_last_vertex_from_the_menu_and_from_the_entry():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        for x, y in BOX:
            _click(window, x, y)
        window.actions_by_key["draw_undo"].trigger()
        assert window.command.points == BOX[:4]
        _type(window, "u")
        assert window.command.points == BOX[:3] and window.statusBar().coord_input.text() == ""


def test_a_click_on_the_first_vertex_closes_the_section():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        for x, y in BOX:
            _click(window, x, y)
        near = 2.0 / window.view.scale  # two pixels off
        _click(window, near, -near)
        assert window.command is None and len(window.document.project.section("section").vertices) == 5


def test_escape_cancels_only_the_command_and_changes_nothing():
    with program() as app:
        window = _window(app)
        before = window.document.project
        window.actions_by_key["add_section"].trigger()
        for x, y in BOX[:3]:
            _click(window, x, y)
        assert window.actions_by_key["cancel_command"].shortcut().toString() == "Esc"
        window.actions_by_key["cancel_command"].trigger()
        assert window.command is None and window.view.preview == [] and not window.status_slot("command").isVisible()
        assert window.document.project is before and _steps(window) == []


def test_the_letters_are_shortcuts_only_while_drawing_and_say_why_otherwise():
    with program() as app:
        window = _window(app)
        actions = window.actions_by_key
        assert [actions[k].shortcut().toString() for k in ("draw_undo", "draw_close")] == ["U", "C"]
        for key in ("draw_undo", "draw_close", "cancel_command"):
            assert not actions[key].isEnabled() and actions[key].statusTip()
            assert actions[key] in window.menus["geometry"].actions()
        actions["add_section"].trigger()
        assert actions["cancel_command"].isEnabled()
        assert not actions["draw_close"].isEnabled()  # three vertices are needed to close
        for x, y in BOX[:3]:
            _click(window, x, y)
        assert actions["draw_close"].isEnabled() and actions["draw_undo"].isEnabled()


def test_a_letter_typed_into_the_entry_is_text_not_a_shortcut():
    with program() as app:
        window = _window(app)
        window.activateWindow()
        QTest.qWaitForWindowActive(window)
        window.actions_by_key["add_section"].trigger()
        for x, y in BOX:
            _click(window, x, y)
        entry = window.statusBar().coord_input
        entry.setFocus()
        QTest.keyClick(entry, Qt.Key.Key_U)
        assert entry.text() == "u" and len(window.command.points) == 5


# ------------------------------------------------------------ T19: the table of coordinates (RF-6, RF-7)

from _gui import answers, folder  # noqa: E402
from _reference import QUICK_START_SECTION  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402


def _table(window):
    window.actions_by_key["draw_table"].trigger()
    return window.table_dialog


def test_the_table_opens_with_the_vertices_drawn_in_the_unit_of_the_project():
    with program() as app:
        window = _window(app)
        window.apply_settings({"units": "imperial_psf"})
        window.actions_by_key["add_section"].trigger()
        _click(window, 3.048, 0.0)
        _click(window, 6.096, 3.048)
        dialog = _table(window)
        assert dialog.isVisible() and dialog.table.rowCount() == 2
        assert dialog.table.horizontalHeaderItem(0).text() == "X (ft)"
        assert [dialog.table.item(0, c).text() for c in (0, 1)] == ["10", "0"]
        assert dialog.points() == [(3.048, 0.0), (6.096, 3.048)]


def test_the_buttons_of_the_table_are_in_the_language_of_the_program():
    # a fault the owner asked to mend on 2026-12-08 (spec 007): in Spanish they said «OK» and «Cancel»
    from ogr_ui.i18n import set_language

    with program() as app:
        set_language("es")
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        dialog = _table(window)
        buttons = dialog.buttons
        assert buttons.button(buttons.StandardButton.Ok).text() == "Aceptar"
        assert buttons.button(buttons.StandardButton.Cancel).text() == "Cancelar"


def test_a_closed_table_puts_the_section_and_ends_the_command():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        dialog = _table(window)
        rows = list(QUICK_START_SECTION) + [QUICK_START_SECTION[0]]
        dialog.paste_text("\n".join(f"{x}\t{y}" for x, y in rows))
        assert dialog.table.rowCount() == 18
        dialog.accept()
        assert window.command is None
        assert window.document.project.section("section").vertices == QUICK_START_SECTION
        assert _steps(window) == ["Add section"]


def test_an_open_table_goes_on_drawing_with_its_vertices():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        dialog = _table(window)
        dialog.paste_text("0;0\n6;0\n6;4\n")
        dialog.accept()
        assert window.command.points == [(0.0, 0.0), (6.0, 0.0), (6.0, 4.0)]
        _type(window, "c")
        assert len(window.document.project.section("section").vertices) == 3


def test_paste_from_a_spreadsheet_with_a_decimal_comma_and_a_header():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        dialog = _table(window)
        dialog.paste_text("X\tY\n264,5\t303\n273\t303,25\n")
        assert dialog.points() == [(264.5, 303.0), (273.0, 303.25)]


def test_rows_are_inserted_deleted_appended_cut_copied_and_pasted():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        dialog = _table(window)
        dialog.paste_text("0,0\n1,0\n1,1")
        table = dialog.table
        table.setCurrentCell(1, 0)
        dialog.actions["insert_row"].trigger()
        assert table.rowCount() == 4 and dialog.points() == [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0)]  # empty rows skipped
        dialog.actions["append_row"].trigger()
        assert table.rowCount() == 5
        table.clearSelection()
        table.selectRow(0)
        dialog.actions["copy"].trigger()
        assert QApplication.clipboard().text() == "0\t0"
        table.selectRow(2)
        dialog.actions["cut"].trigger()
        assert QApplication.clipboard().text() == "1\t0" and dialog.points() == [(0.0, 0.0), (1.0, 1.0)]
        table.setCurrentCell(0, 0)
        table.selectRow(0)
        dialog.actions["delete_rows"].trigger()
        assert dialog.points() == [(1.0, 1.0)]
        table.setCurrentCell(0, 0)
        dialog.actions["paste"].trigger()  # the clipboard holds «1, 0»
        assert dialog.points()[0] == (1.0, 0.0)


def test_a_cell_that_is_not_a_number_greys_ok_with_its_reason():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        dialog = _table(window)
        dialog.paste_text("0,0\n1,0\n1,1")
        dialog.table.item(1, 1).setText("abc")
        ok = dialog.buttons.button(dialog.buttons.StandardButton.Ok)
        assert not ok.isEnabled() and dialog.problem() == "Row 2: write a number with a decimal point"


def test_the_table_is_imported_from_a_text_file_and_exported_to_one():
    with program() as app, folder() as where:
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        source = where / "puntos.txt"
        source.write_text("x y\n264.5 303\n273 303\n273 306\n", encoding="utf-8")
        dialog = _table(window)
        with answers(open_text_path=lambda w: str(source)):
            dialog.actions["import"].trigger()
        assert dialog.points() == [(264.5, 303.0), (273.0, 303.0), (273.0, 306.0)]
        target = where / "salida.csv"
        with answers(save_text_path=lambda w: str(target)):
            dialog.actions["export"].trigger()
        assert target.read_text(encoding="utf-8").splitlines()[:2] == ["X (m),Y (m)", "264.5,303.0"]
        bad = where / "malo.txt"
        bad.write_text("1,2\nfoo\n", encoding="utf-8")
        with answers(open_text_path=lambda w: str(bad)):
            dialog.actions["import"].trigger()
        assert dialog.message.text() == "Line 2: write two numbers, x and y, separated by a comma, a semicolon, a tab or spaces"
        assert dialog.points() == [(264.5, 303.0), (273.0, 303.0), (273.0, 306.0)]  # unchanged


# ------------------------------------------------------------ T20: circles (RF-8)

import math  # noqa: E402


def _circle_dialog(window, method, segments=None, length=None, radius=None):
    window.actions_by_key["draw_circle"].trigger()
    dialog = window.circle_dialog
    dialog.method.setCurrentIndex(dialog.method.findData(method))
    if radius is not None:
        dialog.radius.set_internal(radius)
    if segments is not None:
        dialog.by_length.setChecked(False)
        dialog.segments.setValue(segments)
    if length is not None:
        dialog.by_length.setChecked(True)
        dialog.length.set_internal(length)
    dialog.accept()


def _on_circle(points, centre, radius):
    return all(abs(math.hypot(x - centre[0], y - centre[1]) - radius) < 1e-12 for x, y in points)


def test_a_circle_by_centre_and_radius_is_the_whole_section():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        _circle_dialog(window, "centre_radius", segments=40, radius=3.0)
        assert window.status_slot("command").text().startswith("Enter the centre of the circle")
        _click(window, 2.0, 1.0)
        vertices = window.document.project.section("section").vertices
        assert window.command is None and len(vertices) == 40 and _on_circle(vertices, (2.0, 1.0), 3.0)


def test_a_circle_by_centre_and_point_with_segments_of_a_length():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        _circle_dialog(window, "centre_point", length=0.5)
        _type(window, "0,0")
        assert window.status_slot("command").text().startswith("Enter a point on the circle")
        _type(window, "@2<30")  # from the centre: radius 2
        vertices = window.document.project.section("section").vertices
        assert len(vertices) == math.ceil(2 * math.pi * 2 / 0.5) and _on_circle(vertices, (0.0, 0.0), 2.0)


def test_a_circle_of_too_few_segments_is_made_with_eight_and_says_so():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        _circle_dialog(window, "centre_radius", segments=3, radius=1.0)
        _click(window, 0.0, 0.0)
        assert len(window.document.project.section("section").vertices) == 8
        assert "8 segments, the fewest allowed" in window.statusBar().currentMessage()


def test_the_circle_dialog_starts_with_40_segments_or_0_1_m_and_only_before_the_first_vertex():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        assert window.actions_by_key["draw_circle"].shortcut().toString() == "I"
        window.actions_by_key["draw_circle"].trigger()
        dialog = window.circle_dialog
        assert dialog.segments.value() == 40 and abs(dialog.length.internal_value() - 0.1) < 1e-12
        assert not dialog.by_length.isChecked() and not dialog.radius.isEnabled()  # centre and point first
        dialog.reject()
        _click(window, 0.0, 0.0)
        action = window.actions_by_key["draw_circle"]
        assert not action.isEnabled() and action.statusTip() == "Not at this step of the command"


# ------------------------------------------------------------ T21: arcs (RF-9)

from ogr_infrablock.core.section.templates import template  # noqa: E402


def _arc_dialog(window, method, segments=None, length=None, angle=None, radius=None):
    window.actions_by_key["draw_arc"].trigger()
    dialog = window.arc_dialog
    dialog.method.setCurrentIndex(dialog.method.findData(method))
    if segments is not None:
        dialog.by_length.setChecked(False)
        dialog.segments.setValue(segments)
    if length is not None:
        dialog.by_length.setChecked(True)
        dialog.length.set_internal(length)
    if angle is not None:
        dialog.angle.set_internal(angle)
    if radius is not None:
        dialog.radius.set_internal(radius)
    dialog.accept()


def _same(a, b, tol=1e-12):
    return len(a) == len(b) and all(abs(p - q) <= tol for u, v in zip(a, b) for p, q in zip(u, v))


def test_a_d_shape_drawn_with_an_arc_by_three_points_is_the_template():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        for x, y in ((-5, -4), (5, -4), (5, 0)):
            _click(window, x, y)
        _arc_dialog(window, "three_points", segments=20)
        assert window.status_slot("command").text().startswith("Enter a point the arc goes through")
        _click(window, 0.0, 5.0)
        assert window.status_slot("command").text().startswith("Enter the end of the arc")
        _click(window, -5.0, 0.0)
        assert len(window.command.points) == 3 + 20
        window.actions_by_key["draw_close"].trigger()
        drawn = window.document.project.section("section").vertices
        assert _same(drawn, template("d_shaped", width=10.0, wall=4.0, segments=40).vertices)


def test_an_arc_by_centre_and_angle_and_one_by_end_and_radius():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        _type(window, "2,0")
        _arc_dialog(window, "centre_angle", segments=4, angle=90.0)
        assert window.status_slot("command").text().startswith("Enter the centre of the arc")
        _type(window, "0,0")
        x, y = window.command.points[-1]
        assert len(window.command.points) == 5 and abs(x) < 1e-12 and abs(y - 2.0) < 1e-12
        _arc_dialog(window, "end_radius", segments=4, radius=-1.0)  # clockwise
        _type(window, "@-1,-1")
        x, y = window.command.points[-1]
        assert len(window.command.points) == 9 and abs(x + 1.0) < 1e-12 and abs(y - 1.0) < 1e-12


def test_an_arc_that_cannot_be_made_says_why_and_the_drawing_goes_on():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        _type(window, "0,0")
        _arc_dialog(window, "end_radius", segments=4, radius=1.0)
        _type(window, "10,0")  # a radius of 1 cannot join points 10 apart
        assert window.command.points == [(0.0, 0.0)] and window.command.stage is None
        assert "half the distance" in window.statusBar().currentMessage()


def test_the_arc_needs_a_vertex_to_start_from_and_starts_with_10_segments():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        action = window.actions_by_key["draw_arc"]
        assert action.shortcut().toString() == "A" and not action.isEnabled()
        _click(window, 0.0, 0.0)
        action.trigger()
        dialog = window.arc_dialog
        assert dialog.segments.value() == 10 and dialog.angle.suffix() == "°"
        assert not dialog.angle.isEnabled() and not dialog.radius.isEnabled()  # three points first
        dialog.reject()


# ------------------------------------------------------------ T22: what a refused section says (RF-18, RF-19, RF-21, RF-34)


def test_closing_a_section_that_crosses_itself_keeps_drawing_marks_the_crossing_and_says_why():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        for x, y in ((0, 0), (2, 2), (2, 0), (0, 2)):
            _click(window, x, y)
        window.actions_by_key["draw_close"].trigger()
        assert window.command is not None and len(window.command.points) == 4
        assert window.view.markers == [(1.0, 1.0)]
        assert window.statusBar().currentMessage() == "The section crosses itself: segments 1 and 3 meet"
        assert _steps(window) == []
        window.actions_by_key["draw_undo"].trigger()  # the next change takes the mark away
        assert window.view.markers == []


def test_the_crossing_is_painted_in_the_colour_of_errors():
    from ogr_ui.themes import theme_color
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        for x, y in ((0, 0), (2, 2), (2, 0), (0, 2)):
            _click(window, x, y)
        window.actions_by_key["draw_close"].trigger()
        image = window.view.grab().toImage()
        at = window.view.to_screen(1.0, 1.0)
        from PySide6.QtGui import QColor
        wanted = QColor(theme_color("error"))
        near = [image.pixelColor(int(at.x()) + dx, int(at.y()) + dy) for dx in range(-8, 9) for dy in range(-8, 9)]
        assert any(abs(c.red() - wanted.red()) < 30 and abs(c.green() - wanted.green()) < 30 for c in near)


def test_too_few_vertices_in_a_table_say_why():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        dialog = _table(window)
        dialog.paste_text("0,0\n1,0\n0,0\n")
        dialog.accept()
        assert window.command is not None
        assert window.statusBar().currentMessage().startswith("The section needs at least three vertices")


def test_notes_of_an_accepted_section_are_said():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        dialog = _table(window)
        dialog.paste_text("0,1000000\n10,1000000\n10,1000010\n10,1000010\n0,1000010\n0,1000000\n")
        dialog.accept()
        message = window.statusBar().currentMessage()
        assert window.command is None
        assert "1 repeated vertices were removed" in message and "four orders of magnitude" in message


# ------------------------------------------------------------ T24: adding vertices (RF-12)

SQUARE = [[0, 0], [10, 0], [10, 10], [0, 10]]


def _square(app):
    window = _window(app)
    window.run("section_set", vertices=SQUARE)
    window.changed()
    return window


def test_each_point_given_adds_a_vertex_on_the_nearest_segment_until_enter():
    with program() as app:
        window = _square(app)
        window.actions_by_key["add_vertices"].trigger()
        assert window.status_slot("command").text().startswith("Enter a point near the section")
        _click(window, 4.0, -0.5)
        _type(window, "10.3,7")
        vertices = window.document.project.section("section").vertices
        assert vertices == ((0.0, 0.0), (4.0, 0.0), (10.0, 0.0), (10.0, 7.0), (10.0, 10.0), (0.0, 10.0))
        assert _steps(window)[-2:] == ["Add vertex", "Add vertex"]
        assert window.actions_by_key["finish_command"].isEnabled()
        _type(window, "")  # Enter on the empty entry finishes
        assert window.command is None


def test_enter_in_the_view_and_the_menu_finish_too():
    with program() as app:
        window = _square(app)
        window.actions_by_key["add_vertices"].trigger()
        window.view.finished.emit()
        assert window.command is None
        window.actions_by_key["add_vertices"].trigger()
        window.actions_by_key["finish_command"].trigger()
        assert window.command is None
        assert not window.actions_by_key["finish_command"].isEnabled()


# ------------------------------------------------------------ T25: choosing and moving vertices (RF-13)


def _vertices(window):
    return window.document.project.section("section").vertices


def test_vertices_are_chosen_by_click_toggled_and_by_window():
    with program() as app:
        window = _square(app)
        window.actions_by_key["move_vertices"].trigger()
        assert window.view.windows_enabled
        _click(window, 10.0, 10.0)
        assert window.command.selected == {2} and window.view.selected == {2}
        _click(window, 10.0, 10.0)
        assert window.command.selected == set()
        window.view.window_picked.emit(-1.0, 9.0, 11.0, 11.0)
        assert window.command.selected == {2, 3}
        window.command.finish()
        assert window.status_slot("command").text().startswith("Enter the base point")


def test_a_move_by_two_points():
    with program() as app:
        window = _square(app)
        window.actions_by_key["move_vertices"].trigger()
        _click(window, 10.0, 10.0)
        window.command.finish()
        _click(window, 10.0, 10.0)
        assert window.status_slot("command").text().startswith("Enter the second point")
        _click(window, 12.0, 11.0)
        assert window.command is None and (12.0, 11.0) in _vertices(window)
        assert _steps(window)[-1] == "Move vertices"


def test_a_relative_move_of_two_vertices_chosen_by_window():
    with program() as app:
        window = _square(app)
        window.actions_by_key["move_vertices"].trigger()
        window.view.window_picked.emit(-1.0, 9.0, 11.0, 11.0)
        _type(window, "")
        _type(window, "0,0")
        _type(window, "@1,2")
        assert _vertices(window) == ((0.0, 0.0), (10.0, 0.0), (11.0, 12.0), (1.0, 12.0))
        assert _steps(window).count("Move vertices") == 1


def test_a_move_by_distance_and_angle():
    with program() as app:
        window = _square(app)
        window.actions_by_key["move_vertices"].trigger()
        _click(window, 10.0, 0.0)
        _type(window, "")
        _type(window, "10,0")
        _type(window, "@2<90")
        assert (10.0, 2.0) in _vertices(window)


def test_one_vertex_is_moved_to_a_point_from_itself():
    with program() as app:
        window = _square(app)
        window.actions_by_key["move_vertices"].trigger()
        _click(window, 10.0, 10.0)
        _type(window, "")
        assert "Enter=the vertex" in window.status_slot("command").text()
        _type(window, "")  # the base is the vertex itself
        _type(window, "15,15")
        assert (15.0, 15.0) in _vertices(window) and (10.0, 10.0) not in _vertices(window)


def test_a_move_that_makes_the_section_cross_itself_is_refused_and_marked():
    with program() as app:
        window = _square(app)
        window.actions_by_key["move_vertices"].trigger()
        _click(window, 10.0, 0.0)
        _type(window, "")
        _type(window, "10,0")
        _type(window, "@-20,5")
        assert _vertices(window) == ((0.0, 0.0), (10.0, 0.0), (10.0, 10.0), (0.0, 10.0))
        assert window.view.markers and "crosses itself" in window.statusBar().currentMessage()


def test_finishing_without_choosing_a_vertex_says_so():
    with program() as app:
        window = _square(app)
        window.actions_by_key["move_vertices"].trigger()
        _type(window, "")
        assert window.statusBar().currentMessage() == "Choose at least one vertex"


# ------------------------------------------------------------ T26: deleting vertices (RF-14)


def test_vertices_chosen_by_window_are_deleted_in_one_step():
    with program() as app:
        window = _window(app)
        window.run("section_set", vertices=[[0, 0], [5, 0], [10, 0], [10, 10], [5, 10], [0, 10]])
        window.changed()
        window.actions_by_key["delete_vertices"].trigger()
        window.view.window_picked.emit(4.0, -1.0, 6.0, 11.0)
        _type(window, "")
        assert window.command is None and _vertices(window) == ((0.0, 0.0), (10.0, 0.0), (10.0, 10.0), (0.0, 10.0))
        assert _steps(window)[-1] == "Delete vertices"


def test_deleting_down_to_fewer_than_three_is_refused_and_the_choice_stays():
    with program() as app:
        window = _square(app)
        window.actions_by_key["delete_vertices"].trigger()
        window.view.window_picked.emit(-1.0, -1.0, 11.0, 1.0)
        _click(window, 10.0, 10.0)
        _type(window, "")
        assert window.command is not None and len(_vertices(window)) == 4
        assert window.statusBar().currentMessage().startswith("The section needs at least three vertices")
