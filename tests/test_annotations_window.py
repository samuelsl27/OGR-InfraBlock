# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 011: the rulers of the section and the annotations of the 2D views, off screen (RF-3, RF-20, RF-21)."""

from __future__ import annotations

import math

from _gui import answers, folder, program, qapp
from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QImage
from PySide6.QtTest import QTest

from ogr_infrablock.core.views.model import KINDS


def _window(app):
    window = app.new_project()
    window.resize(1100, 700)
    qapp().processEvents()
    window.view.fit()
    return window


def _annotations(window):
    return window.document.project.section("views").annotations


def _click(window, x, y):
    window.view.picked.emit(float(x), float(y))


# ------------------------------------------------------------ T14: the rulers (RF-3)


def test_rf3_the_rulers_tick_the_grid_and_write_it_in_the_unit_of_the_project():
    with program() as app:
        window = _window(app)
        view = window.view
        x0, y0, x1, y1 = view.visible_rect()
        ticks = view.ruler_ticks(x0, x1, view.width())
        step = view.grid_step()
        assert ticks and all(math.isclose(v / step, round(v / step)) for v, _w in ticks)
        written = [v for v, w in ticks if w]
        assert written and min(b - a for a, b in zip(written, written[1:])) * view.scale >= 60.0 - 1e-9
        assert view.length_unit[1] == "m"
        window.apply_settings({"units": "imperial_psf"})
        shown, symbol = view.length_unit
        assert symbol == "ft" and math.isclose(shown(0.3048), 1.0)
        image = view.grab().toImage()
        assert not image.isNull()


# ------------------------------------------------------------ T14: the tools (RF-20)


def test_rf20_each_tool_takes_its_points_and_puts_its_annotation_in_one_step_on_its_view():
    points = {"line": [(0, 0), (3, 4)], "arrow": [(1, 1), (2, 2)], "rectangle": [(0, 0), (2, 1)],
              "circle": [(0, 0), (1, 0)], "dimension_length": [(0, 0), (3, 4)], "dimension_x": [(0, 0), (3, 4)],
              "dimension_y": [(0, 0), (3, 4)], "dimension_angle": [(1, 0), (0, 0), (1, 1)], "axes": [(-2, -2), (2, 2)]}
    with program() as app:
        window = _window(app)
        for kind, given in points.items():
            getattr(window, f"do_tool_{kind}")()
            assert window.command is not None and window.command.kind == kind
            for x, y in given:
                _click(window, x, y)
            assert window.command is None, kind
            added = _annotations(window)[-1]
            assert (added.kind, added.points, added.view) == (kind, tuple((float(x), float(y)) for x, y in given),
                                                              "section")
            assert window.document.history.undo_name() == "Add annotation"
        # a polyline and a polygon end with Enter; Enter is grey until they have their points
        for kind, least in (("polyline", 2), ("polygon", 3)):
            getattr(window, f"do_tool_{kind}")()
            for k in range(least):
                assert not window.actions_by_key["finish_command"].isEnabled() or k >= least
                _click(window, k, k * k)
            assert window.actions_by_key["finish_command"].isEnabled()
            window.do_finish_command()
            assert _annotations(window)[-1].kind == kind and len(_annotations(window)[-1].points) == least
        # the pencil, by dragging
        window.do_tool_pencil()
        for k in range(5):
            window.view.dragged.emit(float(k), float(k % 2))
        _click(window, 4.0, 0.0)
        assert _annotations(window)[-1].kind == "pencil" and len(_annotations(window)[-1].points) == 5
        # a text box asks for its text
        window.do_tool_text()
        _click(window, 2.0, 2.0)
        dialog = window.text_dialog
        assert not dialog.ok.isEnabled()
        dialog.edit.setPlainText("Roof wedge")
        dialog.accept()
        assert _annotations(window)[-1].text == "Roof wedge"
        # in a designer, on the designer
        window.run("section_template", kind="circular", radius=5.0)
        window.recompute()
        window.set_view("perimeter")
        window.do_tool_line()
        _click(window, 0, 0)
        _click(window, 1, 1)
        assert _annotations(window)[-1].view == "perimeter"
        assert {k for k, _a in window.view.annotations} == {len(_annotations(window)) - 1}
        assert set(KINDS) - {a.kind for a in _annotations(window)} == {"image"}
        window.view.grab()  # every kind paints


def test_rf20_the_tools_are_grey_in_the_3d_views_and_an_image_is_kept_by_its_path():
    with program() as app, folder() as where:
        window = _window(app)
        image = QImage(40, 20, QImage.Format.Format_RGB32)
        image.fill(QColor("#ff0000"))
        path = where / "logo.png"
        image.save(str(path))
        with answers(open_image_path=lambda parent: str(path)):
            window.do_tool_image()
        added = _annotations(window)[-1]
        (xa, ya), (xb, yb) = added.points
        assert added.image["path"] == str(path) and math.isclose(abs(xb - xa) / abs(yb - ya), 2.0)
        window.set_view("wedges3d")
        assert not window.actions_by_key["tool_line"].isEnabled()
        assert "section" in window.actions_by_key["tool_line"].statusTip()
        window.set_view("section")
        assert window.actions_by_key["tool_line"].isEnabled()


def test_rf20_a_dimension_writes_its_value_in_the_unit_of_the_project_or_its_text():
    from ogr_infrablock.core.views.model import Annotation
    from ogr_infrablock.gui.annotations import dimension_text

    feet = (lambda v: v / 0.3048, "ft")
    assert dimension_text(Annotation("dimension_length", ((0.0, 0.0), (3.048, 0.0)), decimals=1), feet) == "10.0 ft"
    assert dimension_text(Annotation("dimension_angle", ((1.0, 0.0), (0.0, 0.0), (0.0, 1.0)), decimals=0),
                          feet) == "90°"
    assert dimension_text(Annotation("dimension_x", ((0.0, 0.0), (1.0, 5.0)), text="Bench"), feet) == "Bench"


# ------------------------------------------------------------ T15: editing (RF-21)


def _press_drag_release(view, start: QPointF, end: QPointF) -> None:
    QTest.mousePress(view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, start.toPoint())
    QTest.mouseMove(view, ((start + end) / 2.0).toPoint())
    QTest.mouseMove(view, end.toPoint())
    QTest.mouseRelease(view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, end.toPoint())


def test_rf21_a_click_chooses_an_annotation_a_drag_moves_it_and_a_point_dragged_changes_it():
    with program() as app:
        window = _window(app)
        view = window.view
        window.run("annotation_add", kind="line", points=[[0.0, 0.0], [4.0, 0.0]])
        window.refresh()
        middle = view.to_screen(2.0, 0.0)
        QTest.mouseClick(view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, middle.toPoint())
        assert window.chosen_annotation == 0 and view.chosen_annotation == 0
        assert window.actions_by_key["format_annotation"].isEnabled()
        steps = len(window.document.history.steps())
        _press_drag_release(view, middle, middle + QPointF(0.0, -20.0))
        moved = _annotations(window)[0]
        dy = 20.0 / view.scale
        assert all(math.isclose(y, dy, rel_tol=1e-6, abs_tol=1e-6) for _x, y in moved.points)
        assert len(window.document.history.steps()) == steps + 1
        assert window.document.history.undo_name() == "Edit annotation"
        # a control point dragged moves that point only
        end = view.to_screen(*moved.points[1])
        _press_drag_release(view, end, end + QPointF(30.0, 0.0))
        changed = _annotations(window)[0]
        assert changed.points[0] == moved.points[0]
        assert math.isclose(changed.points[1][0], moved.points[1][0] + 30.0 / view.scale, rel_tol=1e-6)
        # a click elsewhere chooses nothing
        QTest.mouseClick(view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier,
                         view.to_screen(20.0, 20.0).toPoint())
        assert window.chosen_annotation is None and not window.actions_by_key["format_annotation"].isEnabled()


def test_rf21_format_copy_hide_show_and_delete_each_one_step():
    with program() as app:
        window = _window(app)
        view = window.view
        window.run("annotation_add", kind="rectangle", points=[[0.0, 0.0], [2.0, 1.0]])
        window.chosen_annotation = 0
        window.refresh()
        window.do_format_annotation()
        dialog = window.format_dialog
        assert not dialog.isModal()
        dialog.width.setValue(4.0)
        dialog.fill.setChecked(True)
        dialog.ink.setChecked(False)
        dialog.colour.set_colour("#aa0000")
        dialog.applied.emit(dialog.values())
        style = _annotations(window)[0].style
        assert (style.width, style.fill, style.colour) == (4.0, True, "#aa0000")
        dialog.close()
        window.do_copy_annotation()
        first, copy = _annotations(window)
        step = 12.0 / view.scale
        assert copy.style == first.style and math.isclose(copy.points[0][0], first.points[0][0] + step)
        assert window.chosen_annotation == 1
        window.do_hide_annotation()
        assert _annotations(window)[1].hidden and window.actions_by_key["show_all_annotations"].isEnabled()
        window.do_show_all_annotations()
        assert not any(a.hidden for a in _annotations(window))
        window.do_hide_all_annotations()
        assert all(a.hidden for a in _annotations(window))
        window.do_show_all_annotations()
        # Delete takes the chosen one away; Ctrl+Z brings it back
        window.chosen_annotation = 0
        window.refresh()
        view.setFocus()
        QTest.keyClick(view, Qt.Key.Key_Delete)
        assert len(_annotations(window)) == 1 and window.document.history.undo_name() == "Delete annotations"
        window.do_undo()
        assert len(_annotations(window)) == 2


def test_rf21_the_menu_of_an_annotation_and_a_double_click_opens_its_format():
    with program() as app:
        window = _window(app)
        view = window.view
        window.run("annotation_add", kind="circle", points=[[0.0, 0.0], [2.0, 0.0]])
        window.refresh()
        rim = view.to_screen(2.0, 0.0)
        assert window.annotation_menu(view, rim, view.mapToGlobal(rim.toPoint()))
        texts = [a.text() for a in window.annotation_context.actions()]
        assert texts == ["Format Annotation...", "Copy Annotation", "Hide Annotation", "Delete Annotation",
                         "Scale Image...", "Relink Image..."]
        window.annotation_context.close()
        QTest.mouseDClick(view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, rim.toPoint())
        assert window.format_dialog is not None
        window.format_dialog.close()


def test_an_image_that_is_not_there_is_marked_and_can_be_linked_again():
    from ogr_infrablock.gui.annotations import missing_image, resolved_image

    with program() as app, folder() as where:
        window = _window(app)
        window.run("annotation_add", kind="image", points=[[0.0, 1.0], [2.0, 0.0]],
                   image=str(where / "gone" / "logo.png"))
        window.chosen_annotation = 0
        window.refresh()
        annotation = _annotations(window)[0]
        assert missing_image(annotation, None)
        window.view.grab()  # paints its frame and the name of what is missing
        image = QImage(10, 10, QImage.Format.Format_RGB32)
        image.fill(QColor("#00aa00"))
        found = where / "logo.png"
        image.save(str(found))
        assert window.actions_by_key["relink_image"].isEnabled()
        with answers(open_image_path=lambda parent: str(found)):
            window.do_relink_image()
        assert resolved_image(_annotations(window)[0], None) == found
        # the path relative to the folder of the project is looked for first (decision 28)
        window.run("project_save", path=str(where / "tunnel.ogrib"))
        window.run("annotation_edit", number=1, image=str(found))
        moved = where / "other"
        moved.mkdir()
        relative = _annotations(window)[0].image["relative"]
        assert relative == "logo.png"
        assert resolved_image(_annotations(window)[0], where) == where / "logo.png"
