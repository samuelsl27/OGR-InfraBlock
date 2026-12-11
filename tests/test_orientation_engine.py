# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 013, RF-3 to RF-5, RF-19, RF-21: the sweep of orientations — its grid, each point the deterministic calculation
bit for bit, the plunge of 90°, a trend and the same plus 360°, the shaft, every combination, a point that fails, the
processes, Cancel and progress, the estimate and the fingerprint of its result (decisions 3, 10, 16 to 19)."""

from __future__ import annotations

from dataclasses import replace

import numpy as np
from _wedge_projects import combinations_tutorial, quick_start, sliding_square

from ogr_infrablock.core.orientation import engine
from ogr_infrablock.core.orientation.analysis import KEY, fingerprint
from ogr_infrablock.core.orientation.data import VALUES
from ogr_infrablock.core.orientation.model import Orientation, Range
from ogr_infrablock.core.project.compute import CalculationCancelled, compute
from ogr_infrablock.core.project.document import Document, State
from ogr_infrablock.core.wedges.compute import compute_wedges


def _with(project, **settings):
    return project.with_section(KEY, replace(project.section(KEY), **settings))


def _small(project, **settings):
    """A sweep of 4 trends (0–90°) and 3 plunges (0–20°)."""

    settings.setdefault("trend", Range(0.0, 90.0, 3))
    settings.setdefault("plunge", Range(0.0, 20.0, 2))
    return _with(project, **settings)


def _same(a, b) -> bool:
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    return a.shape == b.shape and bool(np.all((a == b) | (np.isnan(a) & np.isnan(b))))


def _point(result, i, j, c):
    modes = np.asarray(result["mode"])[i, j, c]
    values = np.array([np.asarray(result[key], dtype=float)[i, j, c] for key in VALUES])
    return modes, values


def test_rf3_the_grid_of_each_kind_of_sweep():
    """RF-3, decision 10: trend and plunge; only the trend with the plunge of the axis; only the plunge with its trend;
    in a shaft only the trend, with 90°, and a note when the settings asked for the plunge."""

    project = quick_start()  # axis 45/0
    axis, trends, plunges, notes = engine.grid(project)
    assert axis == "trend_plunge" and len(trends) == 37 and len(plunges) == 10 and notes == []
    tilted = project.with_section("excavation", replace(project.section("excavation"), plunge=12.0))
    axis, trends, plunges, _ = engine.grid(_with(tilted, axis="trend"))
    assert axis == "trend" and len(trends) == 37 and plunges == (12.0,)
    axis, trends, plunges, _ = engine.grid(_with(tilted, axis="plunge"))
    assert axis == "plunge" and trends == (45.0,) and len(plunges) == 10
    shaft = tilted.with_section("analysis", replace(tilted.section("analysis"), mode="shaft"))
    axis, trends, plunges, notes = engine.grid(shaft)
    assert axis == "trend" and plunges == (90.0,) and [n.code for n in notes] == ["orientation.shaft_trend"]


def test_rf5_each_point_is_the_deterministic_calculation_bit_for_bit():
    """RF-5 (decision 32): every number kept of a point is that of compute_wedges with that axis."""

    project = _small(sliding_square())
    result = engine.run(project, workers=1)
    assert result["trends"] == [0.0, 30.0, 60.0, 90.0] and result["plunges"] == [0.0, 10.0, 20.0]
    assert result["combinations"] == [[1, 2, 3]] and result["axis"] == "trend_plunge"
    for i, trend in enumerate(result["trends"]):
        for j, plunge in enumerate(result["plunges"]):
            wedges = compute_wedges(engine.point_project(project, trend, plunge, (1, 2, 3)))
            modes, values = engine.extract(wedges, (1, 2, 3))
            got_modes, got_values = _point(result, i, j, 0)
            assert np.array_equal(modes, got_modes) and _same(values, got_values), (trend, plunge)
    # the wedges of the axis of the model (45/0 is not in the grid; 30/0 is): a sliding wedge counted with its role
    wedges = compute_wedges(engine.point_project(project, 30.0, 0.0, (1, 2, 3)))
    assert any(w.valid for w in wedges.wedges)


def test_decision3_at_a_plunge_of_90_each_trend_is_computed_and_360_is_0():
    """Decision 3: at 90° of plunge the trend orients the section (the reference gives different values at 0/90 and
    10/90): each is computed; a trend and the same plus 360° are one calculation, copied."""

    project = _with(quick_start(), trend=Range(0.0, 360.0, 4), plunge=Range(80.0, 90.0, 1))
    result = engine.run(project, workers=1)
    assert result["trends"] == [0.0, 90.0, 180.0, 270.0, 360.0]
    pressure = np.asarray(result["pressure"], dtype=float)
    assert not _same(pressure[0, 1, 0], pressure[1, 1, 0])  # 0/90 and 90/90 differ
    assert _same(pressure[0, :, 0], pressure[4, :, 0]) and np.array_equal(np.asarray(result["mode"])[0],
                                                                          np.asarray(result["mode"])[4])
    assert engine.calculations(project) == 4 * 2  # not 5 × 2


def test_rf4_every_combination_is_computed_when_asked():
    """RF-4: with five joints and the box, the ten combinations, each point that of its combination; without the box
    (or with three joints, decision 31) the combination of the model."""

    project = _small(combinations_tutorial((1, 2, 3)), trend=Range(0.0, 60.0, 1), plunge=Range(0.0, 10.0, 1))
    assert engine.combinations_of(project) == ((1, 2, 3),)
    every = _with(project, all_combinations=True)
    result = engine.run(every, workers=1)
    assert len(result["combinations"]) == 10 and result["combinations"][4] == [1, 3, 5]
    wedges = compute_wedges(engine.point_project(every, 60.0, 10.0, (1, 3, 5)))
    modes, values = engine.extract(wedges, (1, 3, 5))
    got_modes, got_values = _point(result, 1, 1, 4)
    assert np.array_equal(modes, got_modes) and _same(values, got_values)
    assert engine.combinations_of(_with(sliding_square(), all_combinations=True)) == ((1, 2, 3),)


def test_rf4_a_wedge_sliding_on_two_joints_keeps_their_roles():
    """Decision 6: the code of a wedge that slides says which joints of its combination by their roles."""

    from ogr_infrablock.core.orientation.data import SLIDING_ONE, SLIDING_TWO

    project = quick_start()
    wedges = compute_wedges(project)
    modes, _values = engine.extract(wedges, (1, 2, 3))
    assert modes[2] == SLIDING_TWO[(1, 3)]  # the lower right wedge [3] slides on J1 and J3 (_reference.py)
    assert modes[5] == SLIDING_ONE[2]  # the upper left wedge [6] slides on J2
    # the same joints in another combination keep their numbers but not their roles
    assert engine.extract(wedges, (3, 1, 2))[0][2] == SLIDING_TWO[(1, 2)]


def test_a_point_that_fails_is_without_wedges_and_said():
    import ogr_infrablock.core.wedges.compute as wedges_module

    original = wedges_module.compute_wedges

    def failing(project):
        if project.section("excavation").trend == 30.0:
            raise RuntimeError("a geometry that cannot be cut")
        return original(project)

    wedges_module.compute_wedges = failing
    try:
        result = engine.run(_small(sliding_square()), workers=1)
    finally:
        wedges_module.compute_wedges = original
    failed = np.asarray(result["failed"])
    assert failed[1].all() and not failed[0].any()
    assert (np.asarray(result["mode"])[1] == -1).all()
    assert [n["code"] for n in result["notes"]] == ["orientation.failed_points"]
    assert result["notes"][0]["fields"]["count"] == "3"


def test_rf19_the_result_is_stamped_with_a_fingerprint_without_the_axis():
    """Decision 16: moving the axis leaves the result current; the combination counts unless every one is computed;
    the grid counts; the selection and what is read from the result do not."""

    project = _small(sliding_square())
    base = fingerprint(project)
    excavation = project.section("excavation")
    assert fingerprint(project.with_section("excavation", replace(excavation, trend=120.0, plunge=30.0))) == base
    assert fingerprint(_with(project, wedges="perimeter", combine="mean")) == base
    assert fingerprint(_with(project, trend=Range(0.0, 90.0, 9))) != base
    assert fingerprint(project.with_section("excavation", replace(excavation, rock_unit_weight=26.0))) != base
    five = combinations_tutorial((1, 2, 3))
    other = five.with_section("joints", replace(five.section("joints"), combination=(1, 2, 4)))
    assert fingerprint(other) != fingerprint(five)
    assert fingerprint(_with(other, all_combinations=True)) == fingerprint(_with(five, all_combinations=True))
    # trend only: the plunge of the axis is the fixed angle, so it counts
    only = _with(project, axis="trend")
    assert fingerprint(only.with_section("excavation", replace(excavation, plunge=30.0))) != fingerprint(only)
    assert fingerprint(only.with_section("excavation", replace(excavation, trend=120.0))) == fingerprint(only)


def test_rf19_the_analysis_on_demand_is_computed_when_named_and_stays_current_when_the_axis_moves():
    project = _small(sliding_square())
    document = Document(project)
    document.store(compute(project))
    assert document.state_of(KEY) is State.MISSING and document.out_of_date() == ()
    document.store(compute(project, keys=(KEY,)))
    assert document.state_of(KEY) is State.CURRENT
    excavation = project.section("excavation")
    document.edit("Tunnel axis", project.with_section("excavation", replace(excavation, trend=100.0)))
    assert document.state_of(KEY) is State.CURRENT and document.state_of("wedges") is State.STALE
    document.edit("Input data", document.project.with_section("excavation", replace(excavation, trend=100.0,
                                                                                     rock_unit_weight=20.0)))
    assert document.state_of(KEY) is State.STALE
    assert Orientation() == project.section(KEY).__class__()


def test_rf19_several_processes_give_the_same_result_bit_for_bit_and_cancel_stops_them():
    """Decision 18 (as spec 012, decision 16): the points come back to their place, so the result does not depend on
    how many processes compute it; Cancel stops the group at once."""

    project = _small(quick_start(), trend=Range(0.0, 90.0, 5), plunge=Range(0.0, 30.0, 3))
    one = engine.run(project, workers=1)
    seen = []
    several = engine.run(project, workers=3, progress=lambda done, total: seen.append((done, total)))
    for key in ("mode", "failed") + VALUES:
        assert _same(one[key], several[key]), key
    assert seen[0] == (1, 24) and seen[-1] == (24, 24)
    calls = []

    def cancelled():
        calls.append(1)
        return len(calls) > 1

    try:
        engine.run(project, workers=3, cancelled=cancelled)
    except CalculationCancelled:
        pass
    else:
        raise AssertionError("not cancelled")


def test_rf19_in_one_process_progress_is_told_and_cancel_stops_between_points():
    project = _small(sliding_square())
    seen = []
    engine.run(project, workers=1, progress=lambda done, total: seen.append((done, total)))
    assert seen == [(k, 12) for k in range(1, 13)]
    try:
        engine.run(project, workers=1, progress=lambda done, total: None, cancelled=lambda: True)
    except CalculationCancelled:
        pass
    else:
        raise AssertionError("not cancelled")


def test_rf21_the_estimate_says_how_many_calculations_and_how_long():
    """Decision 19: the calculations (a trend and the same plus 360° once) and the seconds: one calculation timed with
    the axis of the model, times the calculations, among the processes."""

    project = quick_start()
    estimate = engine.estimate(project, workers=1)
    assert estimate["calculations"] == 36 * 10 and estimate["workers"] == 1
    assert estimate["seconds"] == estimate["one"] * 360 and estimate["one"] > 0.0
    every = _with(combinations_tutorial(), all_combinations=True)
    assert engine.estimate(every, workers=4)["calculations"] == 3600
    parallel = engine.estimate(every, workers=4)
    assert abs(parallel["seconds"] - (engine.POOL_START_SECONDS + parallel["one"] * 3600 / 4)) < 1e-9
