# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 013, non-functional requirements: the tutorial of the orientations of the tunnel of the reference program
(``_reference.py``, rule 1: never published) swept with every combination, against its captures (decision 2), and the
time of the default sweep with one combination (decision 35). Timing tests: they run at the end, on their own."""

from __future__ import annotations

import time
from functools import lru_cache

import numpy as np
from _reference import (
    ORIENTATION_TUTORIAL_MIN_FS_ROWS,
    ORIENTATION_TUTORIAL_PEAKS,
    ORIENTATION_TUTORIAL_PRESSURE_ROWS,
    ORIENTATION_TUTORIAL_PRESSURES,
    ORIENTATION_TUTORIAL_TINY_ROWS,
)
from _wedge_projects import MEGA, orientation_tutorial

from ogr_infrablock.core.orientation import engine
from ogr_infrablock.core.orientation.data import arrays, base_values, combine, critical_rows
from ogr_infrablock.core.wedges.compute import compute_wedges

TIMED = ("test_the_tutorial_of_the_reference_with_every_combination_against_its_captures",
         "test_the_default_sweep_of_one_combination_takes_less_than_10_s")


@lru_cache(maxsize=1)
def _swept() -> dict:
    return engine.run(orientation_tutorial())


def _rows(result, datum: str, count: int) -> list[tuple]:
    rows, _value = critical_rows(base_values(result, datum, "all"), "minimum", following=0)
    return [(c + 1, result["trends"][i], result["plunges"][j]) for i, j, c, _v, _t in rows[:count]]


def test_the_tutorial_of_the_reference_with_every_combination_against_its_captures():
    result = _swept()
    assert len(result["combinations"]) == 10 and len(result["trends"]) == 37 and len(result["plunges"]) == 10
    # (a) its combination analyzer at the axis of the file (45/0, not a node of the grid): the point of each combination
    for combination, reference in ORIENTATION_TUTORIAL_PRESSURES.items():
        project = engine.point_project(orientation_tutorial(), 45.0, 0.0, combination)
        pressures = [w.required_pressure for w in compute_wedges(project).wedges if w.valid]
        assert abs(max(pressures) / MEGA - reference) <= 0.0005, (combination, max(pressures) / MEGA)
    # (b) the least FS: the rows of its tutorial are the first ones here, in its order
    assert _rows(result, "min_fs", 14) == list(ORIENTATION_TUTORIAL_MIN_FS_ROWS)
    # (c) the least of the largest pressure: the fourteen rows of its capture, in its order. Six of the last eight had
    # here a falling wedge of less than 2 N that needed a pressure, until the negligible wedges were left out as the
    # reference does (decision 39, R01-04; decision 2 (c) took it for an anomaly of the reference)
    assert _rows(result, "max_pressure", 14) == list(ORIENTATION_TUTORIAL_PRESSURE_ROWS + ORIENTATION_TUTORIAL_TINY_ROWS)
    data = arrays(result)
    for combination, trend, plunge in ORIENTATION_TUTORIAL_TINY_ROWS:
        i, j = result["trends"].index(trend), result["plunges"].index(plunge)
        assert not (np.nan_to_num(data["pressure"][i, j, combination - 1]) > 0.0).any(), (trend, plunge)
    # (d) the plot with the worst combination: its local maxima above 0.18 MPa (no larger neighbour along the trend or
    # the plunge: the closed contours of its capture along a ridge) are the six peaks of its contours
    worst, _which = combine(base_values(result, "max_pressure", "all"), "worst", False)
    peaks = []
    rows, columns = worst.shape
    for i in range(rows):
        for j in range(columns):
            around = [worst[a, b] for a, b in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1))
                      if 0 <= a < rows and 0 <= b < columns]
            if worst[i, j] > 0.18 * MEGA and all(worst[i, j] >= value for value in around):
                peaks.append((result["trends"][i], result["plunges"][j]))
    assert sorted(peaks) == sorted(ORIENTATION_TUTORIAL_PEAKS), peaks


def test_the_default_sweep_of_one_combination_takes_less_than_10_s():
    """Decision 35: 370 orientations (360 calculations) of the tutorial with its combination, the group of processes
    as the engine decides."""

    project = orientation_tutorial(all_combinations=False)
    start = time.perf_counter()
    result = engine.run(project)
    seconds = time.perf_counter() - start
    assert len(result["trends"]) * len(result["plunges"]) == 370
    assert seconds < 10.0, f"the sweep took {seconds:.1f} s"
