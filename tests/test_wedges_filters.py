# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 010, RF-12 to RF-15: the filters of modes and of joint codes. The quick-start tutorial forms a wedge of
almost every mode (stable [1], sliding on J1 and J3 [3], on J2 [6], falling [8], on J1 [9], on J2 and J3 [10]); the
tutorial of joint combinations the others (on J1 and J2 [2], on J3 [7]); and water lifts the floor wedge."""

from __future__ import annotations

import math
from dataclasses import replace

from _wedge_projects import combinations_tutorial, quick_start

from ogr_infrablock.core.water.model import WaterPressure
from ogr_infrablock.core.wedges import combinations
from ogr_infrablock.core.wedges.compute import compute_wedges
from ogr_infrablock.core.wedges.filters import mode_of
from ogr_infrablock.core.wedges.options import MODES, WedgeFilter

#: the wedges of each mode in each project
QUICK_START_MODES = {1: "stable", 3: "sliding_13", 6: "sliding_2", 8: "falling", 9: "sliding_1", 10: "sliding_23"}
COMBINATIONS_MODES = {2: "sliding_12", 7: "sliding_3"}


def _lifting():
    project = quick_start()
    joints = project.section("joints")
    wet = tuple(replace(p, water=WaterPressure("constant", 500.0)) for p in joints.properties)
    return project.with_section("joints", replace(joints, properties=wet))


def _filtered(project, modes=None, codes=None):
    allowed = {mode: True for mode in MODES}
    allowed.update({mode: False for mode in modes or ()})
    allow = [True] * 8
    for code in codes or ():
        allow[code] = False
    return project.with_section("filter", WedgeFilter(modes is not None, allowed, codes is not None, tuple(allow)))


def _valid(project) -> dict[int, bool]:
    return {w.number: w.valid for w in compute_wedges(project).wedges}


def test_rf12_each_wedge_has_the_mode_of_the_filter_with_the_joints_by_their_role():
    wedges = compute_wedges(quick_start()).wedges
    assert {w.number: mode_of(w, (1, 2, 3)) for w in wedges} == QUICK_START_MODES
    wedges = compute_wedges(combinations_tutorial()).wedges
    assert {n: mode_of(w, (1, 2, 3)) for w in wedges for n in [w.number] if n in COMBINATIONS_MODES} == \
        COMBINATIONS_MODES
    assert mode_of(compute_wedges(_lifting()).wedge(1), (1, 2, 3)) == "lifting"
    # with the combination 3-1-2 the joint 3 plays the role 1
    sliding = compute_wedges(quick_start()).wedge(3)
    assert mode_of(sliding, (3, 1, 2)) == "sliding_12"


def test_rf12_rf14_a_mode_excluded_makes_its_wedges_not_valid_with_their_data_and_the_reason():
    for project, modes in ((quick_start(), QUICK_START_MODES), (combinations_tutorial(), COMBINATIONS_MODES),
                           (_lifting(), {1: "lifting"})):
        whole = {w.number: w for w in compute_wedges(project).wedges}
        for number, mode in modes.items():
            filtered = {w.number: w for w in compute_wedges(_filtered(project, modes=[mode])).wedges}
            for other, wedge in filtered.items():
                excluded = mode_of(whole[other], (1, 2, 3)) == mode
                assert wedge.valid == (whole[other].valid and not excluded), (mode, other)
            wedge = filtered[number]
            assert wedge.reason.code == "wedge.filtered_mode_" + mode and wedge.reason.fields["mode"] == mode
            # its data stay (decision 19)
            assert wedge.fs == whole[number].fs or (math.isinf(wedge.fs) and math.isinf(whole[number].fs))
            assert wedge.weight == whole[number].weight and wedge.mode == whole[number].mode


def test_rf13_a_code_excluded_makes_its_perimeter_wedge_not_valid_and_not_the_end_wedges():
    project = quick_start()
    whole = compute_wedges(project)
    near = whole.wedge(9)
    filtered = compute_wedges(_filtered(project, codes=[7, near.code]))
    assert not filtered.wedge(8).valid and filtered.wedge(8).reason.code == "wedge.filtered_code"
    assert filtered.wedge(8).reason.fields["joint_code"] == "111"
    assert filtered.wedge(9).valid and filtered.wedge(10).valid  # decision 17
    assert all(filtered.wedge(n).valid for n in (1, 3, 6))


def test_rf14_a_filter_not_applied_excludes_nothing():
    project = quick_start()
    unticked = project.with_section("filter", WedgeFilter(False, {mode: False for mode in MODES}, False,
                                                          (False,) * 8))
    assert all(_valid(unticked).values())


def test_rf15_the_critical_wedges_and_the_segments_leave_the_excluded_ones_out():
    project = quick_start()
    whole = compute_wedges(project)
    assert whole.critical["min_fs"] == 8  # falling, FS 0
    filtered = compute_wedges(_filtered(project, modes=["falling"]))
    assert filtered.critical["min_fs"] == 6 and filtered.critical["max_pressure"] != 8
    for row in filtered.segments:
        assert 8 not in row["wedges"]
    # everything excluded: no critical wedge
    none = compute_wedges(_filtered(project, modes=list(MODES)))
    assert not any(w.valid for w in none.wedges)
    assert none.critical == {"min_fs": None, "max_pressure": None}


def test_rf15_the_combination_analyzer_takes_the_filters():
    project = _filtered(combinations_tutorial(), modes=["falling"])
    rows = combinations.analyze(project)
    falling = [r for r in rows if r.mode == "falling"]
    assert falling and not any(r.valid for r in falling)
    worst = combinations.worst(rows)
    assert worst["min_fs"] is None or worst["min_fs"].mode != "falling"


def test_rule_7_every_box_of_the_filters_moves_the_validity_of_some_wedge():
    sources = {**{mode: quick_start() for mode in QUICK_START_MODES.values()},
               **{mode: combinations_tutorial() for mode in COMBINATIONS_MODES.values()}, "lifting": _lifting()}
    for mode in MODES:
        project = sources[mode]
        assert _valid(_filtered(project, modes=[mode])) != _valid(project), mode
    for code in (0, 2, 5, 7):  # the codes of the perimeter wedges of the quick-start tutorial
        project = quick_start()
        assert _valid(_filtered(project, codes=[code])) != _valid(project), code
