# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 013, RF-1, RF-2, RF-4, RF-6, RF-7, RF-15, RF-17: the data of the sweep counted by hand, the selection, the
points without a wedge or without a pressure, the combinations, the critical list, the symmetry of 180° and the safe
evaluator of the data of the user (decisions 4 to 8, 11, 12, 15, 33)."""

from __future__ import annotations

import math
from dataclasses import replace

import numpy as np

from ogr_infrablock.core.messages import FieldError
from ogr_infrablock.core.orientation.data import (
    DATA_KEYS,
    FALLING,
    LIFTING,
    NO_WEDGE,
    SLIDING_ONE,
    SLIDING_TWO,
    STABLE,
    VALUES,
    base_values,
    combine,
    critical_rows,
    datum_values,
)
from ogr_infrablock.core.orientation.expression import compile_expression, evaluate
from ogr_infrablock.core.orientation.model import UserDatum

INF = math.inf
NAN = math.nan


def _result(points) -> dict:
    """A result of one trend (0°), plunges 0° and 10°, two combinations: ``points[(plunge index, combination)]`` lists
    (number, mode, fs, pressure, volume, weight, area, apex height) of its valid wedges."""

    shape = (1, 2, 2, 10)
    modes = np.full(shape, NO_WEDGE, dtype=int)
    values = {key: np.full(shape, NAN) for key in VALUES}
    for (j, c), wedges in points.items():
        for number, mode, *numbers in wedges:
            modes[0, j, c, number - 1] = mode
            for key, value in zip(VALUES, numbers):
                values[key][0, j, c, number - 1] = value
    out = {"axis": "trend_plunge", "trends": [0.0], "plunges": [0.0, 10.0], "combinations": [[1, 2, 3], [1, 2, 4]],
           "design_fs": 1.5, "mode": modes.tolist(), "failed": np.zeros((1, 2, 2), dtype=bool).tolist(),
           "notes": []}
    out.update({key: value.tolist() for key, value in values.items()})
    return out


#: plunge 0, combination 0: a falling roof [8], a lower right [3] sliding on J1 and J3, a floor [1] stable, a near end
#: [9] sliding on J2; plunge 10, combination 0: nothing valid; plunge 0, combination 1: [8] lifting with a pressure no
#: support reaches; plunge 10, combination 1: [3] sliding on J1
POINTS = {
    (0, 0): [(8, FALLING, 0.0, 30.0, 39.1, 1057.0, 34.9, 3.8), (3, SLIDING_TWO[(1, 3)], 1.06, 12.0, 37.0, 998.0, 42.8, 2.6),
             (1, STABLE, INF, 0.0, 89.0, 2404.0, 66.0, 5.0), (9, SLIDING_ONE[2], 0.75, 5.0, 44.0, 1187.0, 48.0, 2.7)],
    (0, 1): [(8, LIFTING, 1.2, NAN, 10.0, 270.0, 9.0, 1.0)],
    (1, 1): [(3, SLIDING_ONE[1], 2.5, 0.0, 7.0, 189.0, 8.0, 1.5)],
}


def test_rf1_rf2_the_data_counted_by_hand():
    result = _result(POINTS)
    every = {key: base_values(result, key, "all") for key in DATA_KEYS}
    assert every["falling"][0, 0, 0] == 1 and every["sliding_13"][0, 0, 0] == 1 and every["sliding_2"][0, 0, 0] == 1
    assert every["lifting"][0, 0, 1] == 1 and every["sliding_1"][0, 1, 1] == 1
    # below the design FS of 1.5: the roof (0), the lower right (1.06) and the near end (0.75); not the stable floor
    assert every["below_design"][0, 0, 0] == 3 and every["below_design"][0, 0, 1] == 1
    assert every["min_fs"][0, 0, 0] == 0.0 and every["max_pressure"][0, 0, 0] == 30.0
    assert every["volume"][0, 0, 0] == 89.0 and every["weight"][0, 0, 0] == 2404.0
    assert every["exposed_area"][0, 0, 0] == 66.0 and every["apex_height"][0, 0, 0] == 5.0
    # decision 8: no valid wedge: counts 0, the rest without value; a pressure no support reaches: no maximum pressure
    assert every["falling"][0, 1, 0] == 0 and math.isnan(every["min_fs"][0, 1, 0])
    assert math.isnan(every["volume"][0, 1, 0]) and math.isnan(every["max_pressure"][0, 1, 0])
    assert math.isnan(every["max_pressure"][0, 0, 1]) and every["volume"][0, 0, 1] == 10.0
    # decision 7: the selection
    assert base_values(result, "max_pressure", "perimeter")[0, 0, 0] == 30.0
    assert base_values(result, "max_pressure", "end")[0, 0, 0] == 5.0
    assert base_values(result, "falling", "end")[0, 0, 0] == 0
    assert base_values(result, "min_fs", 1)[0, 0, 0] == INF  # the stable floor alone: «Stable»
    assert math.isnan(base_values(result, "min_fs", 10)[0, 0, 0])  # the far end never forms


def test_rf4_the_worst_the_best_or_the_mean_of_the_combinations():
    """Decision 11: the worst is the least for the factor of safety and the largest for the rest; the combination that
    gives it is kept (−1 for the mean); an orientation without value in any combination stays without one."""

    result = _result(POINTS)
    volume = base_values(result, "volume", "all")
    worst, which = combine(volume, "worst", False)
    assert worst[0, 0] == 89.0 and which[0, 0] == 0 and worst[0, 1] == 7.0 and which[0, 1] == 1
    best, which = combine(volume, "best", False)
    assert best[0, 0] == 10.0 and which[0, 0] == 1
    mean, which = combine(volume, "mean", False)
    assert mean[0, 0] == (89.0 + 10.0) / 2 and mean[0, 1] == 7.0 and (which == -1).all()
    fs = base_values(result, "min_fs", "all")
    worst, which = combine(fs, "worst", True)
    assert worst[0, 0] == 0.0 and which[0, 0] == 0 and worst[0, 1] == 2.5
    nothing = np.full((1, 1, 2), np.nan)
    for how in ("worst", "best", "mean"):
        value, which = combine(nothing, how, False)
        assert math.isnan(value[0, 0]) and which[0, 0] == -1


def test_rf6_rf7_the_critical_rows_ties_first_in_the_order_of_the_reference_then_the_following():
    """Decision 12: every combination and orientation with the critical value, by combination, trend and plunge; then
    the next ones by value; a point without value never enters."""

    values = np.array([[[0.0, 3.0], [2.0, 0.0]], [[1.0, 0.0], [np.nan, 5.0]]])  # T 2 × P 2 × C 2
    rows, critical = critical_rows(values, "minimum", following=2)
    assert critical == 0.0
    assert [(r[0], r[1], r[2]) for r in rows if r[4]] == [(0, 0, 0), (0, 1, 1), (1, 0, 1)]
    assert [(r[0], r[1], r[2], r[3]) for r in rows if not r[4]] == [(1, 0, 0, 1.0), (0, 1, 0, 2.0)]
    rows, critical = critical_rows(values, "maximum", following=0)
    assert critical == 5.0 and [(r[0], r[1], r[2]) for r in rows] == [(1, 1, 1)]
    assert critical_rows(np.full((1, 1, 1), np.nan), "minimum") == ([], None)
    infinite = np.array([[[INF, 2.0]]])
    rows, critical = critical_rows(infinite, "maximum", following=5)
    assert critical == INF and rows[0][3] == INF and rows[1][3] == 2.0


def test_rnf_with_a_symmetric_section_the_data_repeat_every_180_degrees():
    """Decision 33: a section symmetric about a vertical line, plunge 0: the trend and the same plus 180° give the same
    wedges mirrored (the ends swapped), so the least FS and the largest pressure of every wedge are equal."""

    from _wedge_projects import sliding_square

    from ogr_infrablock.core.orientation.engine import run
    from ogr_infrablock.core.orientation.model import Range

    project = sliding_square(end_wedges=True)
    project = project.with_section("orientation", replace(project.section("orientation"), axis="trend",
                                                          trend=Range(0.0, 330.0, 11)))
    result = run(project, workers=1)
    for datum in ("min_fs", "max_pressure"):
        values = base_values(result, datum, "all")[:, 0, 0]
        for k in range(6):
            a, b = values[k], values[k + 6]
            assert (math.isnan(a) and math.isnan(b)) or a == b or abs(a - b) <= 1e-9 * max(1.0, abs(a)), (datum, k)


# ------------------------------------------------------------ the data of the user (RF-17, decision 15)


def test_rf17_an_expression_of_the_data_is_evaluated_with_numpy():
    variables = {"max_pressure": np.array([10.0, 20.0]), "exposed_area": np.array([2.0, 3.0]),
                 "trend": np.array([30.0, 45.0]), "min_fs": np.array([1.0, 4.0])}
    value, bad = evaluate(compile_expression("max_pressure * exposed_area + 2^3"), variables)
    assert value.tolist() == [28.0, 68.0] and bad == 0
    assert evaluate(compile_expression("2 + 3^2"), variables)[0].tolist() == 11.0  # the power before the sum
    assert np.allclose(evaluate(compile_expression("sin(trend)"), variables)[0], [0.5, math.sqrt(0.5)])
    assert np.allclose(evaluate(compile_expression("atan(min_fs)"), variables)[0], [45.0, math.degrees(math.atan(4))])
    assert evaluate(compile_expression("max(min_fs, 2) + min(1, pow(2, 3)) - abs(-1)"), variables)[0].tolist() == \
        [2.0, 4.0]
    assert compile_expression("  max_pressure ").names == ("max_pressure",)


def test_rf17_a_division_by_zero_leaves_the_point_empty_and_is_counted():
    """Casos límite: a point with real data that gives no real value is empty and counted; one whose data have no value
    stays empty without being counted; an infinite FS (stable) stays infinite."""

    variables = {"volume": np.array([1.0, 2.0, np.nan]), "weight": np.array([0.0, 4.0, 1.0]),
                 "min_fs": np.array([INF, 1.0, 1.0])}
    value, bad = evaluate(compile_expression("volume / weight"), variables)
    assert math.isnan(value[0]) and value[1] == 0.5 and math.isnan(value[2]) and bad == 1
    value, bad = evaluate(compile_expression("min_fs * 2"), variables)
    assert value[0] == INF and bad == 0


def _refused(text: str, code: str, position: int | None = None) -> None:
    try:
        compile_expression(text, "user_data[0].expression")
    except FieldError as error:
        assert error.said.code == code, (text, error.said.code)
        assert error.path == "user_data[0].expression"
        if position is not None:
            assert error.said.fields["position"] == str(position), (text, error.said.fields)
    else:
        raise AssertionError(f"«{text}» was accepted")


def test_rf17_what_is_not_a_number_a_datum_an_operator_or_a_function_of_the_list_is_refused():
    """Decision 15: no code is ever run; the message says what and where (the character of what was written)."""

    _refused("", "expression.empty")
    _refused("1 + foo", "expression.name", 5)
    _refused("2^2 + foo", "expression.name", 7)
    _refused("__import__('os')", "expression.function", 1)
    _refused("volume.real", "expression.not_allowed", 1)
    _refused("volume[0]", "expression.not_allowed")
    _refused("volume > 2", "expression.not_allowed")
    _refused("'a' + volume", "expression.not_allowed")
    _refused("True + volume", "expression.not_allowed")
    _refused("(lambda: 1)()", "expression.function")
    _refused("sqrt(1, 2)", "expression.arguments")
    _refused("volume +", "expression.syntax")
    _refused("volume % 2", "expression.not_allowed")
    _refused("open('x')", "expression.function")


def test_rf17_a_datum_of_the_user_over_the_sweep():
    """Decision 15: evaluated in every orientation and combination with the data of the selection and the angles."""

    result = _result(POINTS)
    user = (UserDatum("Pressure per volume", "max_pressure / volume + plunge"),)
    values, bad = datum_values(result, "Pressure per volume", "all", user)
    assert values.shape == (1, 2, 2) and bad == 0
    assert values[0, 0, 0] == 30.0 / 89.0 and math.isnan(values[0, 1, 0]) and values[0, 1, 1] == 0.0 / 7.0 + 10.0
    zero, bad = datum_values(result, "Z", "all", (UserDatum("Z", "volume / (apex_height - apex_height)"),))
    assert bad == 3 and np.isnan(zero).all()
