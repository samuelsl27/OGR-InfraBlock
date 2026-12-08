# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 005, non-functional requirement: the ten combinations of the tutorial of joint combinations of the
reference program (85 vertices of a DXF, five joints, trend 60), against its batch results.

Its perimeter wedges carry a support pressure of 0.047 MPa on the whole perimeter (spec 009), so of them only
the geometry is compared: apex height to 1e-9 and volume to 1e-9, but for nine wedges to which the reference
adds a thin sliver along an edge tangent to the section (decision 6: a little more volume, up to 5e-4, and much
longer z-lengths, traces and persistences); its apex angle is not always the smallest either. Its end
wedges have no support: mode and factor of safety, and a volume at least as large and within 2e-3 (its
triangle is not the exact largest)."""

from __future__ import annotations

import math

from _reference import COMBINATIONS_WEDGES
from _wedge_projects import combinations_tutorial

from ogr_infrablock.core.wedges.compute import compute_wedges

#: decision 6 (b): two wedges the reference does not form (6.5e-5 and 4.6e-6 m³)
TINY = {((2, 4, 5), 7), ((1, 2, 5), 8)}
#: decision 6 (c): the wedges with a sliver in the reference
SLIVER = {((1, 2, 4), 3), ((1, 2, 5), 2), ((1, 2, 5), 7), ((1, 3, 4), 1), ((1, 3, 5), 4), ((1, 4, 5), 2),
          ((2, 4, 5), 5), ((2, 4, 5), 6), ((3, 4, 5), 2)}
MODES = {"Stable": "stable", "Falling": "falling", "Sliding on J1": "sliding_one", "Sliding on J2": "sliding_one",
         "Sliding on J3": "sliding_one", "Sliding on J1&J2": "sliding_two", "Sliding on J1&J3": "sliding_two",
         "Sliding on J2&J3": "sliding_two"}


def test_the_ten_combinations_of_the_tutorial_of_joint_combinations():
    for combination, reference in COMBINATIONS_WEDGES.items():
        wedges = compute_wedges(combinations_tutorial(combination))
        formed = {w.number for w in wedges.wedges}
        tiny = {n for c, n in TINY if c == combination}
        assert formed - tiny == set(reference), (combination, formed, set(reference))
        for wedge in wedges.wedges:
            if wedge.number in tiny:
                assert wedge.volume < 1e-4
                continue
            ref = reference[wedge.number]
            what = (combination, wedge.number)
            if wedge.kind == "perimeter":
                assert math.isclose(wedge.apex_height, ref["apex_height"], rel_tol=1e-9), what
                if what in SLIVER:
                    assert wedge.volume <= ref["volume"] and math.isclose(wedge.volume, ref["volume"], rel_tol=5e-4), what
                else:
                    assert math.isclose(wedge.volume, ref["volume"], rel_tol=1e-9), what
                continue
            assert ref["volume"] <= wedge.volume * (1 + 1e-12), what
            assert math.isclose(wedge.volume, ref["volume"], rel_tol=2e-3), what
            assert wedge.data()["mode"] == MODES[ref["mode"]], what
            if math.isinf(ref["fs"]):
                assert math.isinf(wedge.fs), what
            else:
                assert math.isclose(wedge.fs, ref["fs"], rel_tol=1e-9), what
