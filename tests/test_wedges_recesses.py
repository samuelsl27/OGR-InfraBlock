# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 005, decision 14 (R01-01 of the first review): the end wedges of sections with recesses that count, against
the batch results of the reference program (rule 1) — its example of two intersecting tunnels and the twenty end
wedges of its tutorial of the orientations of the tunnel, whose quick-start section has a stepped floor.

The face of an end wedge is the largest triangle of its shape inside the section; the reference finds it by a
numerical search and stays up to 3e-4 below the exact one (decision 6 of the spec). So the area, the volume and the
apex height are at least those of the reference and within 1e-3, and the factor of safety and the mode are its own."""

from __future__ import annotations

import math

from _reference import INTERSECTING_END_WEDGES, ORIENTATION_TUTORIAL_END_WEDGES, SHAFT_TUTORIAL_SECTION
from _wedge_projects import intersecting_tunnels, orientation_combination, project_with, quick_start

import ogr_infrablock.core.orientation.analysis  # noqa: F401  (registers the sweep)
import ogr_infrablock.core.probabilistic.analysis  # noqa: F401  (registers the probabilistic analysis)
from ogr_infrablock.core.project.compute import compute, result_fingerprint
from ogr_infrablock.core.project.document import Document, State
from ogr_infrablock.core.section import geometry
from ogr_infrablock.core.wedges.analysis import KEY
from ogr_infrablock.core.wedges.compute import compute_wedges

MODES = {"Stable": ("stable", ()), "Falling": ("falling", ())}


def _mode(text: str, combination) -> tuple[str, tuple[int, ...]]:
    """The mode and the joints (numbers of the project) of a mode of the reference («Sliding on J1&J3»: the first and
    third joints of the combination)."""

    if text in MODES:
        return MODES[text]
    joints = tuple(combination[int(j[1:]) - 1] for j in text.removeprefix("Sliding on ").split("&"))
    return ("sliding_one" if len(joints) == 1 else "sliding_two"), joints


def _check(wedges, reference, combination, what) -> None:
    ends = {w.number: w for w in wedges.wedges if w.kind == "end"}
    assert set(ends) == set(reference), (what, set(ends))
    for number, ref in reference.items():
        wedge, case = ends[number], (what, number)
        for value, expected in ((wedge.exposed_area, ref["exposed_area"]), (wedge.volume, ref["volume"]),
                                (wedge.apex_height, ref["apex_height"])):
            # at least as large as the reference (it is the exact largest) and within 1e-3
            assert expected <= value * (1 + 1e-12), (case, value, expected)
            assert math.isclose(value, expected, rel_tol=1e-3), (case, value, expected)
        if math.isinf(ref["fs"]):
            assert math.isinf(wedge.fs), (case, wedge.fs)
        else:
            assert math.isclose(wedge.fs, ref["fs"], rel_tol=1e-3, abs_tol=1e-9), (case, wedge.fs, ref["fs"])
        data = wedge.data()
        assert (data["mode"], tuple(data["sliding_joints"])) == _mode(ref["mode"], combination), (case, data["mode"])


def test_decision14_the_end_wedges_of_two_intersecting_tunnels():
    # before R01-01: 117.49 m² and 372 m³ for [9], where the reference fits 232.82 m² and 1038 m³
    _check(compute_wedges(intersecting_tunnels()), INTERSECTING_END_WEDGES, (1, 2, 3), "intersecting")


def test_decision14_the_twenty_end_wedges_of_the_tutorial_of_orientations():
    # before R01-01, [9] of 1-2-4, 2-3-4 and 2-4-5 were 21.3, 208.9 and 36.7 m³ (58.6, 423.3 and 82.0 here)
    for combination, reference in ORIENTATION_TUTORIAL_END_WEDGES.items():
        _check(compute_wedges(orientation_combination(combination)), reference, combination, combination)


def _as_before(project, key=KEY) -> str:
    """The fingerprint ``project`` had before R01-01: as if every section were convex."""

    saved = geometry.is_convex
    try:
        geometry.is_convex = lambda points: True
        return result_fingerprint(key, project)
    finally:
        geometry.is_convex = saved


def test_decision14_rf3_results_kept_before_the_change_in_a_section_with_recesses_are_out_of_date():
    project = quick_start()  # its stepped floor: not convex
    assert not geometry.is_convex(project.section("section").vertices)
    result = compute(project, (KEY,))[KEY]
    old = Document(project, results={KEY: result})
    assert old.state_of(KEY) is State.CURRENT
    # the same result as a file of before the change keeps it: another fingerprint, so out of date
    kept = Document(project, results={KEY: type(result)(_as_before(project), result.program, result.ogr_coreblock,
                                                         result.data)})
    assert kept.state_of(KEY) is State.STALE
    # the probabilistic analysis and the sweep of orientations read it too
    for key in ("probabilistic", "orientation"):
        assert result_fingerprint(key, project) != _as_before(project, key), key


def test_decision14_rf3_a_convex_section_keeps_its_fingerprint():
    project = project_with(SHAFT_TUTORIAL_SECTION, [(60, 180, "p1"), (90, 60, "p1"), (55, 300, "p1")])
    assert geometry.is_convex(project.section("section").vertices)
    for key in (KEY, "probabilistic", "orientation"):
        assert result_fingerprint(key, project) == _as_before(project, key), key
    # a vertex on the line of its neighbours, or one that turns back by less than 1e-9, is still convex
    assert geometry.is_convex([(0, 0), (1, 0), (2, 0), (2, 1), (0, 1)])
    assert geometry.is_convex([(0, 0), (1, 1e-12), (2, 0), (2, 1), (0, 1)])
    assert not geometry.is_convex([(0, 0), (1, 1e-3), (2, 0), (2, 1), (0, 1)])
