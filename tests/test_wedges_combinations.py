# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 005, RF-27 to RF-32: the combination analyzer in the core, with the five joints of the tutorial of
joint combinations of the reference program."""

from __future__ import annotations

import math
from dataclasses import replace

from _wedge_projects import combinations_tutorial, quick_start

from ogr_infrablock.core.project.compute import CalculationCancelled
from ogr_infrablock.core.wedges.combinations import Row, analyze, filter_rows, sort_rows, worst
from ogr_infrablock.core.wedges.compute import compute_wedges


_ROWS: list = []
_STEPS: list = []


def tutorial_rows() -> list:
    """The rows of the tutorial of joint combinations, computed once for the tests of this file."""

    if not _ROWS:
        _ROWS.extend(analyze(combinations_tutorial(), progress=lambda done, total: _STEPS.append((done, total))))
    return _ROWS


def test_each_row_is_exactly_its_combination_computed_alone():
    rows = tutorial_rows()
    assert _STEPS[-1] == (10, 10) and len(_STEPS) == 10
    assert sorted({r.combination for r in rows}) == [(1, 2, 3), (1, 2, 4), (1, 2, 5), (1, 3, 4), (1, 3, 5),
                                                      (1, 4, 5), (2, 3, 4), (2, 3, 5), (2, 4, 5), (3, 4, 5)]
    for combination in ((1, 2, 3), (2, 4, 5)):
        alone = compute_wedges(combinations_tutorial(combination))
        mine = [r for r in rows if r.combination == combination]
        assert [r.number for r in mine] == [w.number for w in alone.wedges]
        for row, wedge in zip(mine, alone.wedges):
            assert (row.fs == wedge.fs or (math.isnan(row.fs) and math.isnan(wedge.fs)))
            assert row.volume == wedge.volume and row.weight == wedge.weight and row.name == wedge.name


def test_with_three_joints_there_is_one_combination():
    rows = analyze(quick_start())
    assert {r.combination for r in rows} == {(1, 2, 3)} and [r.number for r in rows] == [1, 3, 6, 8, 9, 10]


def _row(number, fs, pressure, weight=1.0, kind="perimeter", name="Roof", valid=True, combination=(1, 2, 3)):
    return Row(combination, number, name, kind, fs, pressure, weight, weight / 27.0, 1.0, "falling", (), valid)


def test_the_list_sorts_by_two_keys_and_filters_by_wedges():
    rows = [_row(1, math.inf, 0.0, 5.0, name="Floor"), _row(8, 0.5, 30.0, 2.0), _row(9, 0.8, 30.0, 3.0, "end", "Near End"),
            _row(10, 1.2, math.nan, 1.0, "end", "Far End"), _row(3, 0.1, 50.0, 9.0, valid=False)]
    ordered = sort_rows(rows, "required_pressure", True, "fs", False)
    # unreachable first, then 30 kPa by FS ascending, then none; the invalid one at the end
    assert [r.number for r in ordered] == [10, 8, 9, 1, 3]
    assert [r.number for r in sort_rows(rows, "fs", False, None)] == [8, 9, 10, 1, 3]
    assert [r.number for r in sort_rows(rows, "weight", True, None)] == [1, 9, 8, 10, 3]
    assert [r.number for r in filter_rows(rows, "end")] == [9, 10]
    assert [r.number for r in filter_rows(rows, "perimeter")] == [1, 8, 3]
    assert [r.number for r in filter_rows(rows, "Near End")] == [9]
    assert len(filter_rows(rows, "all")) == 5
    found = worst(rows)
    assert found["max_pressure"].number == 10 and found["min_fs"].number == 8


def test_the_worst_of_the_tutorial_of_joint_combinations():
    rows = tutorial_rows()
    found = worst(rows)
    valid = [r for r in rows if r.valid]
    assert found["min_fs"].fs == min(r.fs for r in valid)
    assert found["max_pressure"].required_pressure == max(r.required_pressure for r in valid)


def test_cancelling_stops_the_analyzer():
    calls = []

    def cancelled():
        calls.append(1)
        return len(calls) > 2

    try:
        analyze(combinations_tutorial(), cancelled=cancelled)
    except CalculationCancelled:
        assert len(calls) == 3
    else:
        raise AssertionError("not cancelled")
