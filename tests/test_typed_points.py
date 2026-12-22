# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 002, decisions 30 to 33 (Revision 01, R01-09): drawing by coordinates.

A point typed with a space or a comma between x and y (decision 30), the text refused left chosen whole (decision 31),
the view that follows what is drawn (decision 32) and the message of the status bar cut again when its room changes
(decision 33). The section of the reference program's quick-start tutorial typed as its tutorial gives it is the
section of its example (rule 1).

Since OGR-GUI 0.2.7 (with OGR-CoreBlock ``v0.1.25``; spec 001, decision 61) the entry and the bar are OGR-GUI's, which
does what the local copies of decisions 30, 31 and 33 did: these tests stay, now on the window as it is."""

from __future__ import annotations

import math

from _gui import program, qapp
from _reference import QUICK_START_SECTION
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QStatusBar

from ogr_ui import point_entry as shared
from ogr_ui.point_entry import PointEntryError, read_point

#: the refusal of the X,Y entry (decision 30): OGR-GUI's, with its Spanish
REFUSAL = "Write a point as x, y or x y with a decimal point (1.5, 2.5 or 1.5 2.5), @dx, dy or @distance<angle."


def _window(app, shown: bool = True, width: int = 1100):
    window = app.new_project()
    window.resize(width, 700)
    if shown:
        window.show()
        window.activateWindow()
        QTest.qWaitForWindowExposed(window)
    qapp().processEvents()
    return window


def _type(window, text):
    entry = window.statusBar().coord_input
    entry.setText(text)
    QTest.keyClick(entry, Qt.Key.Key_Return)


# ------------------------------------------------------------ decision 30 (RF-1): a space or a comma


def test_decision30_a_space_or_a_comma_separates_x_and_y_and_the_decimal_is_the_point():
    for text, point in (("264.5 303", (264.5, 303.0)), ("264.5, 303", (264.5, 303.0)), ("264.5,303", (264.5, 303.0)),
                        ("  264.5    303 ", (264.5, 303.0)), ("264.5\t303", (264.5, 303.0)), ("-1.5e1 .5", (-15.0, 0.5)),
                        ("1,5", (1.0, 5.0))):
        assert read_point(text) == point, text
    assert read_point("@13 0", (264.5, 303.0)) == (277.5, 303.0)
    assert read_point("@13, 0", (264.5, 303.0)) == (277.5, 303.0)
    assert read_point("@5<90", (0.0, 0.0)) == (0.0, 5.0)


def test_decision30_a_semicolon_a_decimal_comma_and_three_numbers_are_refused():
    for text in ("264,5 303", "264,5, 303", "264,5; 303", "1.5;2.5", "1.5; 2.5", "1 2 3", "264.5", "264.5 x", "a",
                 "1.5 ,2.5 3"):
        try:
            read_point(text)
        except PointEntryError as error:
            assert str(error) == shared.WRITE_A_POINT, text
        else:
            raise AssertionError(f"{text!r} was read")


def test_decision61_the_entry_and_the_bar_are_ogr_guis_without_the_local_copies():
    # spec 001, decision 61: OGR-GUI 0.2.7 reads a space (its spec 014, the owner's decision of 2026-12-21) and says
    # both forms; the copies of decisions 30, 31 and 33 (gui/point_entry.py, gui/status_bar.py) went with it
    import importlib.util

    import ogr_ui
    from ogr_ui.widgets.status_bar import OgrStatusBar

    assert tuple(int(p) for p in ogr_ui.__version__.split(".")[:3]) >= (0, 2, 7)
    assert shared.WRITE_A_POINT == REFUSAL
    for gone in ("ogr_infrablock.gui.point_entry", "ogr_infrablock.gui.status_bar"):
        assert importlib.util.find_spec(gone) is None, gone
    with program() as app:
        assert type(_window(app, shown=False).statusBar()) is OgrStatusBar


def test_decision30_the_entry_of_the_window_takes_a_space_and_says_both_forms_when_it_refuses():
    with program() as app:
        window = _window(app, shown=False)
        window.actions_by_key["add_section"].trigger()
        _type(window, "264.5 303")
        _type(window, "273, 303")
        _type(window, "@0 3")
        assert window.command.points == [(264.5, 303.0), (273.0, 303.0), (273.0, 306.0)]
        _type(window, "264,5 303")
        assert window.command.points[-1] == (273.0, 306.0)
        assert window.statusBar().currentMessage() == REFUSAL
        entry = window.statusBar().coord_input
        assert "x y" in entry.toolTip()


def test_decision30_the_refusal_in_spanish():
    from ogr_ui.i18n import set_language

    with program() as app:
        set_language("es")
        window = _window(app, shown=False)
        window.actions_by_key["add_section"].trigger()
        _type(window, "1.5;2.5")
        said = window.statusBar().currentMessage()
        assert said.startswith("Escribe un punto como x, y o x y") and "1.5 2.5" in said


# ------------------------------------------------------------ decision 31 (RF-2): the text refused, chosen


def test_decision31_the_text_refused_is_chosen_whole_and_what_is_typed_next_replaces_it():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        entry = window.statusBar().coord_input
        entry.setFocus()
        for char in "264,5 303":
            QTest.keyClick(entry, char)
        QTest.keyClick(entry, Qt.Key.Key_Return)
        qapp().processEvents()
        assert entry.text() == "264,5 303" and entry.selectedText() == "264,5 303"
        assert QApplication.focusWidget() is entry
        for char in "264.5 303":
            QTest.keyClick(QApplication.focusWidget(), char)
        assert entry.text() == "264.5 303"  # before: «264,5 303264.5 303»
        QTest.keyClick(entry, Qt.Key.Key_Return)
        assert window.command.points == [(264.5, 303.0)] and entry.text() == ""


# ------------------------------------------------------------ decision 32 (RF-3): the view follows


def _visible(view, point, slack=1e-9):
    x0, y0, x1, y1 = view.visible_rect()
    return x0 - slack <= point[0] <= x1 + slack and y0 - slack <= point[1] <= y1 + slack


def test_decision32_a_vertex_typed_out_of_the_view_brings_the_view_to_it_at_the_same_scale():
    with program() as app:
        window = _window(app)
        view = window.view
        scale = view.scale
        assert not _visible(view, (264.5, 303.0))  # the circle of a new project, round (0, 0)
        window.actions_by_key["add_section"].trigger()
        _type(window, "264.5 303")
        assert _visible(view, (264.5, 303.0)) and view.scale == scale
        before = (view.centre, view.scale)
        _type(window, "@0.5 0.5")  # in the view: nothing moves
        assert (view.centre, view.scale) == before


def test_decision32_the_view_goes_out_to_show_all_that_is_drawn_and_never_closer():
    with program() as app:
        window = _window(app)
        view = window.view
        view.show_rect(-2.0, -2.0, 2.0, 2.0)  # close in by hand
        scale = view.scale
        window.actions_by_key["add_section"].trigger()
        for text in ("264.5 303", "273 303", "273 306", "277.5 306", "277.5 317"):
            _type(window, text)
            assert all(_visible(view, p) for p in window.command.points), text
        assert view.scale < scale
        drawn = window.command.points
        # a point already shown keeps the view; going back to the first does not close in again
        before = (view.centre, view.scale)
        _type(window, "270 310")
        assert (view.centre, view.scale) == before and all(_visible(view, p) for p in drawn)


def test_decision32_an_arc_that_leaves_the_view_moves_it():
    with program() as app:
        window = _window(app)
        view = window.view
        window.actions_by_key["add_section"].trigger()
        _type(window, "0 0")
        _type(window, "1 0")
        view.show_rect(-0.5, -0.5, 1.5, 1.5)
        window.actions_by_key["draw_arc"].trigger()
        dialog = window.arc_dialog
        dialog.method.setCurrentIndex(dialog.method.findData("centre_angle"))
        dialog.angle.set_internal(180.0)
        dialog.accept()
        _type(window, "11 0")  # the centre: the arc goes up to y = 10
        assert len(window.command.points) > 2
        assert all(_visible(view, p) for p in window.command.points)


def test_decision32_closing_frames_the_new_section_when_the_view_was_not_touched_by_hand():
    with program() as app:
        window = _window(app)
        view = window.view
        window.actions_by_key["add_section"].trigger()
        for text in ("264.5 303", "273 303", "273 306", "277.5 306", "277.5 317", "264.5 317"):
            _type(window, text)
        _type(window, "c")
        assert window.command is None
        x0, y0, x1, y1 = view.visible_rect()
        assert x1 - x0 < 60.0 and all(_visible(view, p) for p in window.document.project.section("section").vertices)


# ------------------------------------------------------------ decision 33 (RF-4): no text under another

#: a window wide enough for the bar to keep room for a message with a command running (the captures of the review were
#: 1920 px wide; the font without a screen is wider)
WIDE = 2600
#: a message longer than any room
LONG = "A long message of the window, " * 20


def test_decision33_the_room_of_the_message_counts_the_labels_with_a_name():
    with program() as app:
        window = _window(app, width=WIDE)
        bar = window.statusBar()
        window.actions_by_key["add_section"].trigger()
        qapp().processEvents()
        slot = window.status_slot("command")
        # before OGR-GUI 0.2.7 the bar looked for its widgets in a way that misses those with a name (PySide6 finds
        # only the children without one), and this slot has a name
        assert slot.objectName() and slot.isVisible()
        assert 0 < bar.message_room() <= slot.x() - bar.GAP_PX


def _fits(bar) -> bool:
    shown = QStatusBar.currentMessage(bar)
    return shown.endswith("…") and bar.fontMetrics().horizontalAdvance(shown) <= bar.message_room()


def test_decision33_the_message_is_cut_again_when_the_prompt_grows():
    with program() as app:
        window = _window(app, width=WIDE)
        bar = window.statusBar()
        window.actions_by_key["add_section"].trigger()
        qapp().processEvents()
        bar.showMessage(LONG, 10000)
        room = bar.message_room()
        assert room > 0 and _fits(bar)
        _type(window, "264.5 303")  # the prompt now takes «u» and «a» too: it grows (the captures of the review)
        qapp().processEvents()
        assert bar.message_room() < room
        assert _fits(bar)  # before: cut for the room it had, and run on under the prompt
        assert bar.currentMessage() == LONG  # the whole message, as before


def test_decision33_the_message_takes_its_room_back_when_the_prompt_goes():
    with program() as app:
        window = _window(app, width=WIDE)
        bar = window.statusBar()
        window.actions_by_key["add_section"].trigger()
        qapp().processEvents()
        bar.showMessage(LONG)
        cut = QStatusBar.currentMessage(bar)
        assert _fits(bar)
        window.do_cancel_command()  # the prompt is hidden: its room goes back to the message
        qapp().processEvents()
        assert len(QStatusBar.currentMessage(bar)) > len(cut) and _fits(bar)


# ------------------------------------------------------------ the quick-start tutorial (rule 1)


def test_the_quick_start_section_typed_as_its_tutorial_gives_it():
    with program() as app:
        window = _window(app)
        window.actions_by_key["add_section"].trigger()
        for text in ("264.5 303", "273 303", "273 306", "277.5 306", "277.5 317"):
            _type(window, text)
        _type(window, "a")
        dialog = window.arc_dialog
        dialog.method.setCurrentIndex(dialog.method.findData("three_points"))
        dialog.by_length.setChecked(False)
        dialog.segments.setValue(12)
        dialog.accept()
        _type(window, "271, 320")
        _type(window, "264.5, 317")
        _type(window, "c")
        assert window.command is None
        drawn = window.document.project.section("section").vertices
        assert len(drawn) == len(QUICK_START_SECTION) == 17
        assert all(math.hypot(x - u, y - v) < 1e-9 for (x, y), (u, v) in zip(drawn, QUICK_START_SECTION))
