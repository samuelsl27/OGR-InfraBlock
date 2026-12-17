# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001, change of 2026-12-17 (OGR-CoreBlock v0.1.13 and v0.1.14, ``ogr_ui.columns`` of OGR-GUI 0.2.3): the
tables of the program read whole. Each one is opened with its data, in English and in Spanish, with the interface
font of the platform (``interface_fonts``: off screen on Windows Qt has none), and ``cuts`` of ``ogr_ui.testing``
finds no header, cell or box that does not show its text whole: a column has the width of its content and of its
header, a long header goes on two lines, and when room is short the table scrolls."""

from __future__ import annotations

from _gui import program, qapp
from ogr_ui.columns import fitter_of
from ogr_ui.i18n import set_language
from ogr_ui.testing.columns import cuts, interface_fonts
from test_combination_analyzer import five_joints
from test_orientation_window import _window as orientation_window
from test_probabilistic_window import _tutorial
from test_wedges_panel import quick_start_window

from ogr_infrablock.gui.coordinate_table import CoordinateTableDialog
from ogr_infrablock.gui.wedge_fields import FIELD_KEYS

START = (-1.0, 5.0)
END = (11.0, 5.0)


def _whole(table) -> None:
    # the fitter measures when control returns to the event loop, and again when a scroll bar comes or goes
    for _ in range(5):
        qapp().processEvents()
    assert fitter_of(table) is not None, table.objectName()
    assert table.rowCount() > 0 and table.columnCount() > 0
    found = cuts(table)
    assert found == [], found


def _each_language(check) -> None:
    with interface_fonts():
        for language in ("en", "es"):
            with program() as app:  # it puts the language back
                set_language(language)
                check(app)


def test_the_table_of_the_wedges_reads_whole():
    def check(app):
        window = quick_start_window(app)
        app.set_wedge_fields(list(FIELD_KEYS))
        window.actions_by_key["wedge_info"].trigger()
        _whole(window.wedge_info_window.table)

    _each_language(check)


def test_the_table_of_the_bolts_reads_whole():
    def check(app):
        window = quick_start_window(app)
        window.run("support_add", kind="patterns", item={"length": 5.0, "start": list(START), "end": list(END)})
        window.recompute()
        window.actions_by_key["bolt_info"].trigger()
        _whole(window.bolt_info_window.table)

    _each_language(check)


def test_the_table_of_the_combinations_reads_whole():
    def check(app):
        window = five_joints(app)
        window.actions_by_key["combination_analyzer"].trigger()
        window.analyzer.compute()
        _whole(window.analyzer.table)

    _each_language(check)


def test_the_tables_of_the_orientation_of_the_tunnel_read_whole():
    def check(app):
        window = orientation_window(app)
        window.actions_by_key["tunnel_orientation_analyzer"].trigger()
        analyzer = window.orientation_analyzer
        analyzer.datum.setCurrentIndex(analyzer.datum.findData("min_fs"))
        assert analyzer.compute()
        _whole(analyzer.table)
        analyzer.close()
        window.actions_by_key["axis_plot_settings"].trigger()
        dialog = window.axis_plot_settings_dialog
        dialog.add_trace_point(123.25, 45.5, "Alignment of the access gallery")
        _whole(dialog.trace)
        dialog.close()

    _each_language(check)


def test_the_table_of_the_random_variables_reads_whole():
    def check(app):
        window = _tutorial(app, compute=False)
        window.actions_by_key["statistics_bolts"].trigger()
        dialog = window.statistics_dialog
        for _ in range(3):
            dialog.add_variable()
        _whole(dialog.table)
        dialog.close()

    _each_language(check)


def test_the_table_of_coordinates_reads_whole():
    def check(app):
        window = app.new_project()
        dialog = CoordinateTableDialog(window, [(-123456.75, 8.0), (8.0, -8.0), (8.0, 8.0)], window.units())
        dialog.show()
        _whole(dialog.table)
        dialog.close()

    _each_language(check)
