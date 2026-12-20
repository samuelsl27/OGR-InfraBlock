# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001, RF-25, decision 54 (Revisión 01, R01-05): the decimals of each unit, the same in every place that writes
a number of the window — status bar, panel of the wedges, «Wedge Information», combination analyzer, probability view,
statistics, the dialogs and the report — off screen.

External reference (rule 1): the required pressures of the quick-start tutorial of the reference program, from its
sheet of results (``_reference.QUICK_START_WEDGES``): roof [8] 0.031820274 MPa, [9] 0.004978158 MPa, [10] 0.005474
MPa. In MPa they read with three significant figures at least; in kPa, as before."""

from __future__ import annotations

from _gui import program, qapp
from _reference import QUICK_START_WEDGES
from _wedge_projects import COMBINATIONS_JOINTS
from test_probabilistic_window import _tutorial
from test_wedges_panel import quick_start_window, texts

from ogr_coreblock.units import Quantity

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.api.ops import call
from ogr_infrablock.gui.wedge_fields import FIELD_KEYS

#: the required pressures of the reference, in MPa, written with five decimals
ROOF, NEAR, FAR = ("0.03182 MPa", "0.00498 MPa", "0.00547 MPa")


def _rows(table) -> list[str]:
    return [table.verticalHeaderItem(r).text() for r in range(table.rowCount())]


def test_decision54_the_quick_start_tutorial_in_mpa_reads_the_same_pressure_everywhere():
    assert [round(QUICK_START_WEDGES[n]["pressure"], 5) for n in (8, 9, 10)] == [0.03182, 0.00498, 0.00547]
    with program() as app:
        window = quick_start_window(app)
        window.apply_settings({"units": "metric_mpa"})
        qapp().processEvents()
        # the status bar
        status = window.status_slot("wedges").text()
        assert f"Most pressure: Roof [8] {ROOF}" in status, status
        # the panel of the wedges (its default fields carry the pressure and the weight; spec 005, decision 18: the
        # number in its cell, the unit in the header of its column)
        panel = window.wedges_panel
        assert panel.headers()[2:] == ["Weight\n(MN)", "Pressure\n(MPa)"], panel.headers()
        cells = [panel.cell(i, "required_pressure") + " MPa" for i in (3, 4, 5)]
        assert cells == [ROOF, NEAR, FAR], texts(window)
        assert panel.cell(3, "weight") + " MN" == "1.05699 MN"
        # «Wedge Information»
        app.set_wedge_fields(list(FIELD_KEYS))
        window.actions_by_key["wedge_info"].trigger()
        table = window.wedge_info_window.table
        pressure = _rows(table).index("Required Support Pressure") if "Required Support Pressure" in _rows(table) \
            else next(i for i, r in enumerate(_rows(table)) if "Pressure" in r and "Water" not in r)
        assert [table.item(pressure, c).text() for c in (3, 4, 5)] == [ROOF, NEAR, FAR]
        # the window's units, which the dialogs and the editors of the core use
        assert window.units().text(31.820274082909744, Quantity.STRESS) == ROOF
        assert window.units().decimals == unit_systems.decimals_of("metric_mpa")
        # the report
        text = call(app.workspace, "report_generate", project_id=window.project_id, format="text")["text"]
        assert "0.03182" in text and "0.00498" in text and "0.02700 MN/m³" in text
        # back in kPa, as before
        window.apply_settings({"units": "metric_kpa"})
        qapp().processEvents()
        assert "Most pressure: Roof [8] 31.82 kPa" in window.status_slot("wedges").text()
        assert [table.item(pressure, c).text() for c in (3, 4, 5)] == ["31.82 kPa", "4.98 kPa", "5.47 kPa"]
        assert window.units().text(31.820274082909744, Quantity.STRESS) == "31.82 kPa"


def test_decision54_the_combination_analyzer_writes_with_the_decimals_of_the_unit():
    with program() as app:
        window = app.new_project()
        window.resize(1366, 768)
        window.show()
        window.run("joints_set", joints=[{"dip": d, "dip_direction": a} for d, a, _ in COMBINATIONS_JOINTS])
        window.apply_settings({"units": "metric_mpa"})
        window.changed()
        qapp().processEvents()
        window.actions_by_key["combination_analyzer"].trigger()
        analyzer = window.analyzer
        analyzer.compute()
        headers = [analyzer.table.horizontalHeaderItem(c).text() for c in range(analyzer.table.columnCount())]
        column = next(c for c, h in enumerate(headers) if "Pressure" in h)
        rows = [r for r in analyzer.rows() if r["valid"]]
        shown = [analyzer.table.item(r, column).text() for r in range(len(rows))]
        loaded = [t for t in shown if t.endswith(" MPa")]
        assert loaded and all(len(t.split(" ")[0].split(".")[1]) >= 5 for t in loaded), shown
        written = {unit_systems.write(r["required_pressure"], "stress", "metric_mpa") for r in rows
                   if r["required_pressure"] == r["required_pressure"]}
        assert set(loaded) <= written


def test_decision54_the_probability_view_and_the_statistics_write_with_the_decimals_of_the_unit():
    from ogr_infrablock.gui.probability_view import value_text

    assert value_text(31.82, "pressure", "metric_mpa") == "0.03182 MPa"
    assert value_text(1056.99, "weight", "metric_mpa") == "1.05699 MN"
    assert value_text(31.82, "pressure", "metric_kpa") == "31.82 kPa"
    with program() as app:
        window = _tutorial(app, compute=False)
        window.apply_settings({"units": "metric_mpa"})
        call(app.workspace, "stress_set", project_id=window.project_id, use=True)
        window.changed()
        window.actions_by_key["statistics_field_stress"].trigger()
        dialog = window.statistics_dialog
        assert dialog.add_variable() == "sigma1"
        mean = dialog.mean_of("", "sigma1")
        cell = dialog.table.item(0, 2).text()
        assert cell == unit_systems.write(mean, "stress", "metric_mpa") and cell.endswith(" MPa")
        assert len(cell.split(" ")[0].split(".")[1]) == 5, cell
        dialog.close()
