# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 013, RF-1 to RF-21: the orientation of the tunnel through the API, without a window (decision 29). Every edit is
one named step that undoes; a refused one leaves the project as it was; the sweep is computed only when asked."""

from __future__ import annotations

import csv
import math
from functools import lru_cache

import numpy as np
from _wedge_projects import COMBINATIONS_JOINTS

from ogr_infrablock.api.ops import OPERATIONS, call
from ogr_infrablock.api.workspace import ApiError, Workspace
from ogr_infrablock.core.messages import FieldError

NAMES = ("orientation_get", "orientation_set", "orientation_compute", "user_data_check", "orientation_plot",
         "orientation_critical", "orientation_use", "orientation_export")
SQUARE = [[0.0, 0.0], [10.0, 0.0], [10.0, 8.0], [0.0, 8.0]]


def _project(joints=((60.0, 30.0), (60.0, 150.0), (60.0, 270.0)), units: str = "metric_kpa"):
    workspace = Workspace()
    pid = call(workspace, "project_new")["project_id"]
    call(workspace, "settings_set", project_id=pid, units=units)
    call(workspace, "section_set", project_id=pid, vertices=SQUARE)
    call(workspace, "joints_set", project_id=pid,
         joints=[{"dip": d, "dip_direction": dd, "property": "p1"} for d, dd in joints],
         properties=[{"key": "p1", "name": "Joint Property 1", "parameters": {"mohr_coulomb": [0.0, 35.0, 0.0]}}])
    call(workspace, "excavation_set", project_id=pid, trend=45.0)
    call(workspace, "orientation_set", project_id=pid, trend={"maximum": 90.0, "intervals": 3},
         plunge={"maximum": 20.0, "intervals": 2})
    return workspace, pid


@lru_cache(maxsize=1)
def _computed():
    workspace, pid = _project()
    call(workspace, "compute", project_id=pid)
    call(workspace, "orientation_compute", project_id=pid, workers=1)
    return workspace, pid


@lru_cache(maxsize=1)
def _every():
    workspace, pid = _project(joints=tuple((float(d), float(dd)) for d, dd, _ in COMBINATIONS_JOINTS))
    call(workspace, "orientation_set", project_id=pid, all_combinations=True,
         trend={"minimum": 30.0, "maximum": 60.0, "intervals": 1}, plunge={"maximum": 10.0, "intervals": 1})
    call(workspace, "orientation_compute", project_id=pid, workers=1)
    return workspace, pid


def _refused(call_, code: str, path: str | None = None):
    try:
        call_()
    except (FieldError, ApiError) as error:
        assert error.said.code == code, error.said.code
        if path is not None:
            assert error.path == path, error.path
        return error
    raise AssertionError(f"not refused: {code}")


def test_the_operations_are_in_the_table():
    for name in NAMES:
        assert name in OPERATIONS, name


def test_rf1_rf3_rf21_the_settings_the_data_and_the_size_of_the_sweep():
    workspace = Workspace()
    pid = call(workspace, "project_new")["project_id"]
    got = call(workspace, "orientation_get", project_id=pid)
    assert got["axis"] == "trend_plunge" and (got["trends"], got["plunges"], got["combinations"]) == (37, 10, 1)
    assert got["calculations"] == 360 and got["state"] == "missing" and "estimate" not in got
    assert [d["key"] for d in got["data"]][:2] == ["falling", "sliding_1"] and len(got["data"]) == 15
    assert got["data"][-1] == {"key": "max_pressure", "text": "Max. Pressure for FS={fs}", "fs": "1.000",
                               "quantity": "stress", "integer": False, "user": False}
    assert got["combinations_reason"]["code"] == "orientation.one_combination"
    estimate = call(workspace, "orientation_get", project_id=pid, estimate=True)["estimate"]
    assert estimate["calculations"] == 360 and estimate["seconds"] > 0.0


def test_rf3_rf4_a_change_is_one_step_and_a_bad_one_changes_nothing():
    workspace, pid = _project()
    done = call(workspace, "orientation_set", project_id=pid, axis="trend", wedges=3, combine="mean",
                trace=[{"trend": 40.0, "plunge": 0.0, "label": "A"}])
    assert done["undo"] == "Tunnel orientation settings" and done["orientation"]["axis"] == "trend"
    part = done["orientation"]["orientation"]
    assert part["wedges"] == 3 and part["combine"] == "mean" and part["trend"]["maximum"] == 90.0
    before = call(workspace, "orientation_get", project_id=pid)["orientation"]
    _refused(lambda: call(workspace, "orientation_set", project_id=pid, trend={"intervals": 0}), "orientation.whole",
             "orientation.trend.intervals")
    _refused(lambda: call(workspace, "orientation_set", project_id=pid, plunge=5), "field.type", "orientation.plunge")
    assert call(workspace, "orientation_get", project_id=pid)["orientation"] == before
    call(workspace, "undo", project_id=pid)
    assert call(workspace, "orientation_get", project_id=pid)["orientation"]["axis"] == "trend_plunge"


def test_rf19_the_sweep_is_computed_only_when_asked_and_the_settings_leave_the_wedges_current():
    workspace, pid = _project()
    summary = call(workspace, "compute", project_id=pid)
    assert summary["results"]["orientation"]["state"] == "missing" and "orientation" not in summary["out_of_date"]
    _refused(lambda: call(workspace, "orientation_plot", project_id=pid), "orientation.no_result")
    done = call(workspace, "orientation_compute", project_id=pid, workers=1)
    assert done["orientation"] == {"state": "current"}
    assert done["results"]["orientation"]["summary"] == {"axis": "trend_plunge", "trends": 4, "plunges": 3,
                                                         "combinations": 1}
    assert done["results"]["wedges"]["state"] == "current"
    after = call(workspace, "orientation_set", project_id=pid, wedges="perimeter")
    assert after["results"]["wedges"]["state"] == "current" and after["results"]["orientation"]["state"] == "current"
    after = call(workspace, "orientation_set", project_id=pid, trend={"intervals": 6})
    assert after["results"]["orientation"]["state"] == "stale"


def test_rf17_the_check_of_an_expression_and_of_its_name():
    workspace, pid = _project()
    good = call(workspace, "user_data_check", project_id=pid, expression="max_pressure * exposed_area ^ 2")
    assert good == {"valid": True, "error": None, "path": None, "names": ["max_pressure", "exposed_area"]}
    bad = call(workspace, "user_data_check", project_id=pid, expression="volume +")
    assert not bad["valid"] and bad["error"]["code"] == "expression.syntax" and bad["path"] == "expression"
    taken = call(workspace, "user_data_check", project_id=pid, expression="volume", datum="weight")
    assert taken["error"]["code"] == "orientation.name_taken"
    call(workspace, "orientation_set", project_id=pid, user_data=[{"name": "Index", "expression": "volume"}])
    assert call(workspace, "user_data_check", project_id=pid, expression="volume", datum="index")["error"]["code"] == \
        "orientation.name_taken"
    assert call(workspace, "user_data_check", project_id=pid, expression="weight", datum="Index",
                previous="Index")["valid"]


def test_rf11_rf13_rf16_the_plot_of_a_datum_with_the_axis_and_its_extremes():
    workspace, pid = _computed()
    plot = call(workspace, "orientation_plot", project_id=pid)
    assert plot["datum"] == "max_pressure" and plot["text"] == "Max. Pressure for FS=1.000"
    assert plot["quantity"] == "stress" and not plot["integer"] and plot["state"] == "current"
    assert plot["trends"] == [0.0, 30.0, 60.0, 90.0] and plot["plunges"] == [0.0, 10.0, 20.0]
    values = np.array(plot["values"], dtype=float)
    assert values.shape == (4, 3) and plot["current"] == {"trend": 45.0, "plunge": 0.0}
    finite = values[np.isfinite(values)]
    assert plot["maximum"]["value"] == finite.max() and plot["minimum"]["value"] == finite.min()
    i = plot["trends"].index(plot["maximum"]["trend"])
    j = plot["plunges"].index(plot["maximum"]["plunge"])
    assert values[i, j] == finite.max() and plot["maximum"]["combination"] == 0
    counts = call(workspace, "orientation_plot", project_id=pid, datum="falling")
    assert counts["integer"] and all(float(v).is_integer() for row in counts["values"] for v in row)
    fs = call(workspace, "orientation_plot", project_id=pid, datum="min_fs")
    assert fs["worst_is_least"] and fs["text"] == "Min. Factor of Safety"
    _refused(lambda: call(workspace, "orientation_plot", project_id=pid, datum="nothing"), "orientation.no_datum",
             "datum")


def test_rf17_a_datum_of_the_user_in_the_plot():
    workspace, pid = _computed()
    call(workspace, "orientation_set", project_id=pid,
         user_data=[{"name": "Twice", "expression": "2 * max_pressure"}, {"name": "Zero", "expression": "1/0"}])
    try:
        twice = np.array(call(workspace, "orientation_plot", project_id=pid, datum="Twice")["values"], dtype=float)
        single = np.array(call(workspace, "orientation_plot", project_id=pid)["values"], dtype=float)
        assert np.array_equal(np.isnan(twice), np.isnan(single))
        assert np.allclose(twice[~np.isnan(twice)], 2 * single[~np.isnan(single)])
        zero = call(workspace, "orientation_plot", project_id=pid, datum="Zero")
        assert zero["invalid"] == 12 and all(math.isnan(v) for row in zero["values"] for v in row)
        assert zero["notes"][-1]["code"] == "orientation.invalid_points"
        names = [d["key"] for d in call(workspace, "orientation_get", project_id=pid)["data"]]
        assert names[-2:] == ["Twice", "Zero"]
    finally:
        call(workspace, "undo", project_id=pid)


def test_rf4_rf6_rf20_every_combination_in_the_list_and_the_note_of_a_search_advised_against():
    workspace, pid = _every()
    found = call(workspace, "orientation_critical", project_id=pid, datum="max_pressure", critical="maximum",
                 following=3)
    rows = found["rows"]
    ties = [r for r in rows if r["critical"]]
    assert ties and rows[0]["value"] == found["critical_value"] and len(rows) == len(ties) + 3
    assert all(r["value"] <= found["critical_value"] for r in rows) and found["note"] is None
    assert {tuple(r["joints"]) for r in rows} <= {tuple(c) for c in call(workspace, "orientation_plot",
                                                                          project_id=pid)["combinations"]}
    advised = call(workspace, "orientation_critical", project_id=pid, datum="max_pressure", critical="minimum")
    assert advised["note"]["code"] == "orientation.not_advised"
    plot = call(workspace, "orientation_plot", project_id=pid)
    worst = max(r["value"] for r in rows)
    assert plot["maximum"]["value"] == worst and plot["combine"] == "worst"
    mean = call(workspace, "orientation_plot", project_id=pid, combine="mean")
    assert mean["maximum"]["value"] < worst and mean["maximum"]["combination"] is None
    _refused(lambda: call(workspace, "orientation_critical", project_id=pid, critical="median"), "field.choice",
             "critical")


def test_rf8_using_an_orientation_is_one_step_and_the_sweep_stays_current():
    workspace, pid = _computed()
    done = call(workspace, "orientation_use", project_id=pid, trend=60.0, plunge=10.0)
    try:
        assert done["undo"] == "Use orientation"
        assert (done["excavation"]["trend"], done["excavation"]["plunge"]) == (60.0, 10.0)
        assert done["results"]["orientation"]["state"] == "current"
        plot = call(workspace, "orientation_plot", project_id=pid)
        assert plot["current"] == {"trend": 60.0, "plunge": 10.0}
    finally:
        call(workspace, "undo", project_id=pid)
    workspace, pid = _every()
    done = call(workspace, "orientation_use", project_id=pid, trend=30.0, plunge=0.0, combination=[1, 3, 5])
    try:
        assert done["combination"] == [1, 3, 5] and done["results"]["orientation"]["state"] == "current"
    finally:
        call(workspace, "undo", project_id=pid)


def test_rf7_the_list_and_the_grid_to_csv_in_the_units_of_the_project():
    from tempfile import TemporaryDirectory

    workspace, pid = _computed()
    call(workspace, "settings_set", project_id=pid, units="metric_mpa")
    try:
        plot = call(workspace, "orientation_plot", project_id=pid)
        with TemporaryDirectory() as folder:
            path = f"{folder}/grid.csv"
            done = call(workspace, "orientation_export", project_id=pid, path=path, what="grid")
            rows = list(csv.reader(open(path, encoding="utf-8")))
            assert done["lines"] == 1 + 12 and rows[0] == ["Tunnel Trend", "Tunnel Plunge",
                                                           "Max. Pressure for FS=1.000 (MPa)", "Joints"]
            value = plot["values"][1][0]
            assert rows[1 + 3][:2] == ["30.00", "0.00"]
            assert (rows[1 + 3][2] == "" and math.isnan(value)) or abs(float(rows[1 + 3][2]) - value / 1000) < 1e-6
            path = f"{folder}/list.csv"
            call(workspace, "orientation_export", project_id=pid, path=path, what="list", datum="min_fs")
            rows = list(csv.reader(open(path, encoding="utf-8")))
            assert rows[0] == ["Combination", "Joints", "Tunnel Trend", "Tunnel Plunge", "Min. Factor of Safety"]
            assert rows[1][:2] == ["1", "1, 2, 3"]
        _refused(lambda: call(workspace, "orientation_export", project_id=pid, path="x.csv", what="table"),
                 "field.choice", "what")
    finally:
        call(workspace, "undo", project_id=pid)


def test_spec014_rf16_the_list_and_the_grid_to_a_spreadsheet_with_the_rows_of_the_csv():
    from tempfile import TemporaryDirectory

    from _xlsx_reader import read

    workspace, pid = _computed()
    with TemporaryDirectory() as folder:
        for what, sheet_name in (("grid", "Tunnel Axis Plot"), ("list", "Critical Orientations")):
            call(workspace, "orientation_export", project_id=pid, path=f"{folder}/{what}.csv", what=what)
            call(workspace, "orientation_export", project_id=pid, path=f"{folder}/{what}.xlsx", what=what)
            rows = list(csv.reader(open(f"{folder}/{what}.csv", encoding="utf-8")))
            book = read(f"{folder}/{what}.xlsx")
            assert list(book) == [sheet_name] and book[sheet_name]["rows"][0] == rows[0]
            assert len(book[sheet_name]["rows"]) == len(rows)
            first = book[sheet_name]["rows"][1]
            assert first[0] == float(rows[1][0])
