# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 002: the view of the section in the window, off screen (RF-19, RF-23 to RF-25, RF-35)."""

from __future__ import annotations

import math

from _gui import menu_tree, program, qapp
from PySide6.QtCore import QPoint, QPointF, Qt
from PySide6.QtGui import QWheelEvent
from PySide6.QtTest import QTest

from ogr_ui.widgets.status_bar import OgrStatusBar

from ogr_infrablock.gui.section_view import SectionView


def _window(app):
    window = app.new_project()
    window.resize(1100, 700)
    qapp().processEvents()
    return window


def _close(a, b, tol=1e-9):
    return all(abs(p - q) <= tol for p, q in zip(a, b))


# ------------------------------------------------------------ T14: the view, its frame, zoom and pan (RF-35)


def test_the_window_shows_the_section_in_its_view_with_the_drawing_status_bar():
    with program() as app:
        window = _window(app)
        # spec 011, RF-1: the view of the section is the first of the stack of views of the central area
        assert isinstance(window.view, SectionView) and window.stack.currentWidget() is window.view
        assert window.centralWidget() is window.stack
        assert isinstance(window.statusBar(), OgrStatusBar)
        assert window.view.section == window.document.project.section("section").vertices


def test_screen_and_world_coordinates_go_and_come_back_with_y_up():
    with program() as app:
        view = _window(app).view
        x, y = view.to_world(QPointF(100.0, 50.0))
        assert _close(view.to_world(view.to_screen(x, y)), (x, y))
        low, high = view.to_screen(0.0, 0.0), view.to_screen(0.0, 1.0)
        assert high.y() < low.y()  # y up


def test_the_view_frames_the_section_when_it_opens_and_with_zoom_all():
    with program() as app:
        window = _window(app)
        view = window.view
        x0, y0, x1, y1 = view.visible_rect()
        assert x0 < -5 and x1 > 5 and y0 < -5 and y1 > 5 and (x1 - x0) < 30  # the circle of radius 5, framed
        view.zoom_at(QPointF(10.0, 10.0), 8.0)
        window.actions_by_key["zoom_all"].trigger()
        assert _close(view.visible_rect(), (x0, y0, x1, y1), 1e-9)
        assert window.actions_by_key["zoom_all"] in menu_tree(window.menus["view"])


def test_the_wheel_zooms_about_the_cursor():
    with program() as app:
        view = _window(app).view
        at = QPointF(300.0, 200.0)
        before = view.to_world(at)
        scale = view.scale
        view.wheelEvent(QWheelEvent(at, view.mapToGlobal(at), QPoint(0, 0), QPoint(0, 120), Qt.NoButton,
                                    Qt.NoModifier, Qt.NoScrollPhase, False))
        assert view.scale > scale and _close(view.to_world(at), before)


def test_the_middle_button_drags_the_drawing():
    with program() as app:
        view = _window(app).view
        before = view.to_world(QPointF(200.0, 200.0))
        QTest.mousePress(view, Qt.MiddleButton, Qt.NoModifier, QPoint(200, 200))
        QTest.mouseMove(view, QPoint(260, 230))
        QTest.mouseRelease(view, Qt.MiddleButton, Qt.NoModifier, QPoint(260, 230))
        assert _close(view.to_world(QPointF(260.0, 230.0)), before)


def test_the_cursor_coordinates_are_in_the_length_unit_of_the_project():
    with program() as app:
        window = _window(app)
        view = window.view
        at = view.to_screen(3.048, -1.524)
        # from somewhere else first: a cursor already at the point (left there by another test of the same process)
        # moves nowhere and the view hears of no move
        QTest.mouseMove(view, (at + QPointF(7, 5)).toPoint())
        QTest.mouseMove(view, at.toPoint())
        label = window.statusBar().coord_label.text()
        assert label.endswith(" m") and "X:" in label
        window.apply_settings({"units": "imperial_psf"})
        QTest.mouseMove(view, (at + QPointF(1, 0)).toPoint())
        QTest.mouseMove(view, at.toPoint())
        x, y = view.to_world(at.toPoint())
        label = window.statusBar().coord_label.text()
        assert label.endswith(" ft"), label
        assert f"{x / 0.3048:+.3f}" in label and f"{y / 0.3048:+.3f}" in label


def test_a_change_of_the_section_redraws_the_view():
    with program() as app:
        window = _window(app)
        window.run("section_set", vertices=[[0, 0], [10, 0], [10, 10], [0, 10]])
        window.changed()
        assert window.view.section == ((0.0, 0.0), (10.0, 0.0), (10.0, 10.0), (0.0, 10.0))
        window.do_undo()
        assert len(window.view.section) == 40


# ------------------------------------------------------------ T15: the grid (RF-23)

from PySide6.QtGui import QColor, QImage  # noqa: E402

from ogr_infrablock.gui.section_view import HIDDEN_GRID_PX  # noqa: E402


def _image(view) -> QImage:
    return view.grab().toImage()


def _has_colour(image: QImage, colour: str) -> bool:
    """Whether some pixel has the hue of ``colour``, a pure red, green or blue: the grid is drawn with antialiasing, so
    a line between two pixels gives none of the exact colour (seen on 2026-12-20, R01-07: with the window at the
    700 px asked for, no longer forced taller by the panel of the view, every line of the grid fell between pixels)."""

    wanted = QColor(colour)
    channels = (wanted.red(), wanted.green(), wanted.blue())
    main = channels.index(255)

    def tinted(pixel: QColor) -> bool:
        values = (pixel.red(), pixel.green(), pixel.blue())
        return all(values[main] > values[k] + 60 for k in range(3) if k != main)

    return any(tinted(image.pixelColor(x, y)) for x in range(0, image.width(), 2) for y in range(0, image.height(), 2))


def test_the_automatic_grid_is_one_two_or_five_times_a_power_of_ten_and_a_given_one_is_kept():
    with program() as app:
        view = _window(app).view
        step = view.grid_step()
        mantissa = step / 10 ** math.floor(math.log10(step))
        assert round(mantissa, 9) in (1.0, 2.0, 5.0) and step * view.scale >= 40
        view.grid_spacing = 0.25
        assert view.grid_step() == 0.25


def test_a_grid_whose_lines_would_be_too_close_is_not_drawn():
    with program() as app:
        view = _window(app).view
        view.grid_spacing = (HIDDEN_GRID_PX - 1) / view.scale
        assert not view.grid_shown()
        view.grid_spacing = (HIDDEN_GRID_PX + 1) / view.scale
        assert view.grid_shown()


def test_style_and_colour_change_what_is_painted():
    with program() as app:
        window = _window(app)
        window.app.set_grid({"colour": "#ff0000", "style": "lines", "spacing": 1.0})
        lines = _image(window.view)
        assert _has_colour(lines, "#ff0000")
        window.app.set_grid({"style": "dots"})
        assert _image(window.view) != lines and window.view.grid_style == "dots"
        window.app.set_grid({"colour": None})
        assert not _has_colour(_image(window.view), "#ff0000")


def test_the_grid_indicator_the_menu_and_the_next_session_agree():
    with program() as app:
        window = _window(app)
        bar = window.statusBar()
        assert bar.grid.isChecked() and window.actions_by_key["grid"].isChecked() and window.view.grid_shown()
        bar.grid.setChecked(False)
        assert not window.actions_by_key["grid"].isChecked() and not window.view.grid_shown()
        window.actions_by_key["grid"].trigger()
        assert bar.grid.isChecked() and window.view.grid_visible
        window.app.set_grid({"visible": False, "spacing": 2.5, "style": "dots"})
        other = app.new_project()
        assert not other.statusBar().grid.isChecked() and other.view.grid_spacing == 2.5
        assert other.view.grid_style == "dots"


def test_the_grid_options_dialog_sets_the_grid_in_the_unit_of_the_project():
    with program() as app:
        window = _window(app)
        window.apply_settings({"units": "imperial_psf"})
        window.actions_by_key["grid_options"].trigger()
        dialog = window.grid_dialog
        assert dialog.isVisible() and dialog.spacing.suffix() == " ft"
        dialog.automatic.setChecked(False)
        dialog.spacing.setValue(10.0)  # feet
        dialog.style.setCurrentIndex(dialog.style.findData("dots"))
        dialog.accept()
        assert abs(window.view.grid_spacing - 3.048) < 1e-12 and window.view.grid_style == "dots"
        assert abs(app.grid()["spacing"] - 3.048) < 1e-12


# ------------------------------------------------------------ T16: snapping (RF-24)

from ogr_ui.canvas import SnapKind  # noqa: E402


def _square_window(app):
    window = _window(app)
    window.run("section_set", vertices=[[0, 0], [10, 0], [10, 10], [0, 10]])
    window.changed()
    window.view.fit()
    window.app.set_grid({"spacing": 1.0, "visible": True})
    return window


def test_the_point_snaps_to_a_vertex_a_segment_and_the_grid_while_snap_is_on():
    with program() as app:
        window = _square_window(app)
        view = window.view
        near = 3.0 / view.scale  # three pixels
        p = view.snapped((10.0 + near, 10.0 - near))
        assert (p.x, p.y) == (10.0, 10.0) and view.snap_kind == SnapKind.VERTEX
        p = view.snapped((5.3, near))
        assert abs(p.y) < 1e-12 and view.snap_kind == SnapKind.LINE
        p = view.snapped((3.0 + near, 4.0 - near))
        assert (p.x, p.y) == (3.0, 4.0) and view.snap_kind == SnapKind.GRID
        window.statusBar().snap.setChecked(False)
        p = view.snapped((3.0 + near, 4.0 - near))
        assert (p.x, p.y) == (3.0 + near, 4.0 - near) and view.snap_kind == SnapKind.NONE


def test_the_grid_is_not_snapped_to_while_it_is_hidden():
    with program() as app:
        window = _square_window(app)
        view = window.view
        near = 3.0 / view.scale
        window.statusBar().grid.setChecked(False)
        p = view.snapped((3.0 + near, 4.0 - near))
        assert view.snap_kind == SnapKind.NONE and (p.x, p.y) != (3.0, 4.0)


def test_ortho_locks_to_the_horizontal_or_the_vertical_of_the_last_point():
    with program() as app:
        window = _square_window(app)
        view = window.view
        window.statusBar().ortho.setChecked(True)
        view.set_reference((20.0, 20.0))
        p = view.snapped((27.3, 20.9))
        assert (p.x, p.y) == (27.3, 20.0)


def test_the_keys_and_the_menu_move_the_indicators_and_f9_still_computes():
    with program() as app:
        window = _window(app)
        bar = window.statusBar()
        actions = window.actions_by_key
        assert [actions[k].shortcut().toString() for k in ("snap", "ortho", "osnap", "compute")] == \
            ["Shift+F9", "F8", "F3", "F9"]
        assert all(actions[k] in menu_tree(window.menus["view"]) for k in ("snap", "ortho", "osnap", "grid"))
        assert bar.snap.isChecked() and not bar.ortho.isChecked() and not bar.osnap.isChecked()
        actions["snap"].trigger()
        actions["ortho"].trigger()
        actions["osnap"].trigger()
        assert not bar.snap.isChecked() and bar.ortho.isChecked() and bar.osnap.isChecked()
        settings = window.view.engine.settings
        assert (settings.snap, settings.ortho, settings.osnap) == (False, True, True)
        bar.ortho.setChecked(False)
        assert not actions["ortho"].isChecked() and not settings.ortho


# ------------------------------------------------------------ T17: view limits (RF-25)


def test_view_limits_frame_the_rectangle_given_in_both_directions_of_the_window():
    with program() as app:
        window = _window(app)
        for rect in ((260.0, 300.0, 280.0, 322.0), (0.0, 0.0, 100.0, 5.0), (0.0, 0.0, 2.0, 80.0)):
            window.actions_by_key["view_limits"].trigger()
            dialog = window.limits_dialog
            for box, value in zip(dialog.boxes, rect):
                box.set_internal(value)
            dialog.accept()
            x0, y0, x1, y1 = window.view.visible_rect()
            assert x0 <= rect[0] + 1e-9 and y0 <= rect[1] + 1e-9 and x1 >= rect[2] - 1e-9 and y1 >= rect[3] - 1e-9
            # it fits one of the two directions exactly: the view is not larger than it needs
            assert min(abs((x1 - x0) - (rect[2] - rect[0])), abs((y1 - y0) - (rect[3] - rect[1]))) < 1e-6


def test_view_limits_start_at_what_is_shown_and_refuse_a_minimum_above_its_maximum():
    with program() as app:
        window = _window(app)
        window.apply_settings({"units": "imperial_psf"})
        window.actions_by_key["view_limits"].trigger()
        dialog = window.limits_dialog
        shown = window.view.visible_rect()
        assert all(abs(b.internal_value() - v) < 1e-6 for b, v in zip(dialog.boxes, shown))
        assert dialog.boxes[0].suffix() == " ft"
        dialog.boxes[0].set_internal(shown[2] + 1.0)
        dialog.gate()
        assert not dialog.buttons.button(dialog.buttons.StandardButton.Ok).isEnabled()
        assert dialog.problem() == "X min must be less than X max"
        dialog.reject()


def test_the_function_keys_reach_the_indicators_with_the_focus_in_the_view():
    with program() as app:
        window = _window(app)
        window.activateWindow()
        assert QTest.qWaitForWindowActive(window)
        window.view.setFocus()
        bar = window.statusBar()
        QTest.keyClick(window.view, Qt.Key.Key_F8)
        QTest.keyClick(window.view, Qt.Key.Key_F3)
        QTest.keyClick(window.view, Qt.Key.Key_F9, Qt.KeyboardModifier.ShiftModifier)
        assert bar.ortho.isChecked() and bar.osnap.isChecked() and not bar.snap.isChecked()
