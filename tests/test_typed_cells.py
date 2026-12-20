# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001, decision 52 (Revision 01, R01-27, RF-1): what is typed on a cell chosen with one click is all in the
cell, from the first key, in every table of the window that is edited.

With real events, key by key and 20 ms between keys as a person (calling ``createEditor`` by hand does not go
through the path that failed): a click on the cell, the text, and Enter. The criterion is what was typed. The cell of
a number box of OGR-CoreBlock lost its first key until the core's ``v0.1.10`` (``EntrySelection``): «65» left «5».
"""

from __future__ import annotations

import sys

from _gui import program, qapp
from _reference import QUICK_START_SECTION
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

TEXTS = ("65", "0.5", "-30")


def _focus():
    return QApplication.focusWidget()


def _line():
    """The line being written: that of the number box of the core or the line edit of Qt."""

    widget = _focus()
    return widget.lineEdit() if hasattr(widget, "lineEdit") else widget


def _click(view, index) -> None:
    from PySide6.QtTest import QTest

    QTest.mouseClick(view.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier,
                     view.visualRect(index).center())
    QTest.qWait(20)


def _typed(view, index, text: str) -> tuple[str, str]:
    """(what the editor says after typing ``text`` on the cell chosen with one click, what the cell says after
    Enter)."""

    from PySide6.QtTest import QTest

    _click(view, index)
    for char in text:
        QTest.keyClick(_focus(), char)
        QTest.qWait(20)
    written = _line().text()
    QTest.keyClick(_focus(), Qt.Key.Key_Return)
    QTest.qWait(20)
    return written, str(view.model().data(index))


def _shown(widget) -> None:
    from PySide6.QtTest import QTest

    widget.show()
    widget.activateWindow()
    QTest.qWaitForWindowExposed(widget)
    QTest.qWait(50)


def _window(app, probabilistic: bool = False):
    window = app.new_project()
    window.resize(1366, 768)
    window.run("section_set", vertices=[list(v) for v in QUICK_START_SECTION], compute=False)
    if probabilistic:
        window.run("joints_set", compute=False,
                   joints=[{"dip": 45.0, "dip_direction": d, "property": "p1", "dispersion": 7.0}
                           for d in (180.0, 60.0, 300.0)],
                   properties=[{"key": "p1", "name": "Joint Property 1",
                                "parameters": {"mohr_coulomb": [100.0, 35.0, 0.0]}}],
                   statistics={"method": "fisher", "fisher_option": "std"})
        window.run("probabilistic_set", type="probabilistic", compute=False)
    window.changed()
    _shown(window)
    return window


def _joint_table(window):
    from ogr_infrablock.gui.joints_tab import JointsTab

    window.do_input_data("joints")
    dialog = window.input_dialog
    _shown(dialog)
    return dialog, dialog.findChildren(JointsTab)[0].table


def _column(table, kind: str) -> int:
    model = table.model
    return next(i for i in range(model.columnCount()) if model.column(i).kind == kind)


def test_decision52_the_joint_table_keeps_the_first_key_of_a_cell_chosen_with_a_click():
    with program() as app:
        window = _window(app)
        dialog, table = _joint_table(window)
        try:
            dip, direction = _column(table, "dip"), _column(table, "azimuth")
            index = table.model.index(1, dip)
            assert _typed(table.view, index, "65") == ("65°", "65")  # it was «5»
            assert _typed(table.view, index, "0.5") == ("0.5°", "0.5")  # it was «.5»
            # a dip of −30° is out of 0–90°: written whole, refused, and the cell keeps its value (spec 016, RF-37)
            assert _typed(table.view, index, "-30") == ("-30°", "0.5")
            index = table.model.index(1, direction)
            assert _typed(table.view, index, "65") == ("65°", "65")
            assert _typed(table.view, index, "0.5") == ("0.5°", "0.5")
            assert _typed(table.view, index, "-30") == ("-30°", "330")  # a direction is kept in 0–360° (spec 004)
            assert [row.dip for row in table.rows()][1] == 0.5 and table.rows()[1].dip_direction % 360.0 == 330.0
        finally:
            dialog.reject()


def test_decision52_the_dispersion_of_a_probabilistic_analysis_keeps_the_first_key():
    with program() as app:
        window = _window(app, probabilistic=True)
        dialog, table = _joint_table(window)
        try:
            index = table.model.index(0, _column(table, "dispersion"))
            for text in ("65", "0.5"):
                written, cell = _typed(table.view, index, text)
                assert written.startswith(text) and float(cell) == float(text), (text, written, cell)
        finally:
            dialog.reject()


def test_decision52_double_click_and_the_edit_key_still_select_the_whole_value():
    """B8 as it was: opened otherwise than by a key, the cell selects its value and the first key replaces it."""

    from PySide6.QtTest import QTest

    with program() as app:
        window = _window(app)
        dialog, table = _joint_table(window)
        try:
            index = table.model.index(0, _column(table, "azimuth"))
            centre = table.view.visualRect(index).center()
            shown = str(table.model.data(index))
            for how in ("double", "edit key"):
                _click(table.view, index)
                if how == "double":
                    QTest.mouseDClick(table.view.viewport(), Qt.MouseButton.LeftButton,
                                      Qt.KeyboardModifier.NoModifier, centre)
                else:  # Qt opens a cell with F2, and with Return on macOS
                    QTest.keyClick(_focus(), Qt.Key.Key_Return if sys.platform == "darwin" else Qt.Key.Key_F2)
                QTest.qWait(30)
                assert _line().selectedText() == shown, how
                for char in "65":
                    QTest.keyClick(_focus(), char)
                    QTest.qWait(20)
                assert _line().text() == "65°", how
                QTest.keyClick(_focus(), Qt.Key.Key_Escape)
                QTest.qWait(20)
        finally:
            dialog.reject()


def test_decision52_the_tables_of_text_keep_every_key():
    """The coordinate table (spec 002), the water grid (spec 007) and the alignment of the axis plot (spec 013): the
    line edit of Qt, which never lost a key; checked so that it stays so."""

    from ogr_infrablock.gui.coordinate_table import CoordinateTableDialog
    from ogr_infrablock.gui.orientation_dialogs import AxisPlotSettingsDialog
    from ogr_infrablock.gui.water_grid_dialog import WaterGridDialog

    with program() as app:
        window = _window(app)
        grid = {"kind": "pressure_head", "points": [[0.0, 0.0, 1.0], [1.0, 1.0, 2.0]], "method": "inverse_distance"}
        for make in (lambda: CoordinateTableDialog(window, [(0.0, 0.0), (1.0, 2.0)], window.units()),
                     lambda: WaterGridDialog(window, grid, window.units())):
            dialog = make()
            _shown(dialog)
            try:
                view = dialog.table
                for column in range(view.columnCount()):
                    for text in TEXTS:
                        assert _typed(view, view.model().index(1, column), text) == (text, text), \
                            (type(dialog).__name__, column, text)
            finally:
                dialog.reject()
        dialog = AxisPlotSettingsDialog(window)
        _shown(dialog)
        try:
            dialog.add_trace_point(0.0, 0.0, "")
            dialog.add_trace_point(0.0, 0.0, "")
            for column in range(2):
                for text in TEXTS:
                    assert _typed(dialog.trace, dialog.trace.model().index(1, column), text) == (text, text), \
                        (column, text)
        finally:
            dialog.close()
        qapp().processEvents()
