# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 005, RF-10, RF-11, RF-22: «Wedge Information» and «Filter Wedge Info...», off screen."""

from __future__ import annotations

from _gui import program, qapp
from test_wedges_panel import quick_start_window
from PySide6.QtGui import QGuiApplication

from ogr_infrablock.gui.wedge_fields import FIELD_KEYS


def test_the_table_has_a_column_per_wedge_and_the_units_of_the_project():
    with program() as app:
        window = quick_start_window(app)
        app.set_wedge_fields(list(FIELD_KEYS))
        window.actions_by_key["wedge_info"].trigger()
        info = window.wedge_info_window
        assert info.isVisible() and not info.isModal()
        table = info.table
        headers = [table.horizontalHeaderItem(c).text() for c in range(table.columnCount())]
        assert headers == ["Floor [1]", "Lower Right [3]", "Lower Left [6]", "Roof [8]", "Near End [9]", "Far End [10]"]
        rows = [table.verticalHeaderItem(r).text() for r in range(table.rowCount())]
        assert "Joint Area — J1" in rows and "Joint Shear Strength — J3" in rows
        weight = rows.index("Wedge Weight")
        assert table.item(weight, 3).text() == "1057 kN" or table.item(weight, 3).text().endswith(" kN")
        assert table.item(rows.index("Factor of Safety"), 0).text() == "Stable"
        assert table.item(rows.index("Joint Code"), 1).text() == "010"
        assert table.item(rows.index("Sliding Direction (Trend, Plunge)"), 2).text() == "150.00/60.00"
        assert table.item(rows.index("Failure Mode"), 1).text() == "Sliding on the intersection of joints J1 and J3"
        # in MPa the same wedge weighs in MN
        window.apply_settings({"units": "metric_mpa"})
        assert table.item(weight, 3).text().endswith(" MN")
        # Copy: the table as text with tabs
        info.copy()
        copied = QGuiApplication.clipboard().text()
        assert copied.splitlines()[0].split("\t")[1:] == headers
        assert copied.splitlines()[1].split("\t")[0] == "Factor of Safety"


def test_the_filter_is_shared_by_the_panel_and_the_table():
    with program() as app:
        window = quick_start_window(app)
        window.do_wedge_info()
        window.actions_by_key["filter_wedge_info"].trigger()
        dialog = window.filter_dialog
        assert dialog.boxes["fs"].isChecked() and not dialog.boxes["volume"].isChecked()
        dialog.set_keys(["volume"])
        dialog.accept()
        qapp().processEvents()
        info = window.wedge_info_window
        # and «Position», outside the filter (spec 005, decision 20, R01-06: the end wedges of the tutorial slide)
        assert [info.table.verticalHeaderItem(r).text() for r in range(info.table.rowCount())] == ["Wedge Volume",
                                                                                                  "Position"]
        # spec 005, decision 18: the panel has a column «Volume» and none of the factor of safety
        assert window.wedges_panel.headers()[1:] == ["Volume\n(m³)"]
        assert "Volume" in window.wedges_panel.row_text(0) and "FS" not in window.wedges_panel.headers()
