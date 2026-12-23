# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 005, non-functional requirement: the ten combinations of the tutorial of joint combinations of the
reference program (85 vertices of a DXF, five joints, trend 60), against its batch results.

Its perimeter wedges carry a support pressure of 0.047 MPa on the whole perimeter (spec 009), so of them only
the geometry is compared: apex height to 1e-9, volume to 1e-9 and z-length to 1e-6, all of them. Decision 17
(R01-03 of the review) corrects decision 6 (c): the thin tails of nine wedges along an edge of their pyramid almost
parallel to the axis are not a sliver the reference adds — this program lost them to the tolerance of the core. Its
apex angle is that of decision 25 to 1e-9, but for two far end wedges (OTHER_VERSION). Its end wedges have no support: mode and factor of safety, and a volume at
least as large and within 2e-3 (its triangle is not the exact largest)."""

from __future__ import annotations

import math

from _reference import COMBINATIONS_WEDGES
from _wedge_projects import combinations_tutorial

from ogr_infrablock.core.wedges.compute import compute_wedges

#: decision 6 (b): two wedges the reference does not form (6.5e-5 and 4.6e-6 m³)
TINY = {((2, 4, 5), 7), ((1, 2, 5), 8)}
#: decision 25: these results come with the tutorial, from another version of the program; the current one, with the same
#: model, gives these far end wedges the angle of the near one
OTHER_VERSION = {((2, 3, 4), 10), ((2, 3, 5), 10)}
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
            angle = (reference[9] if what in OTHER_VERSION else ref)["apex_angle"]
            assert math.isclose(wedge.apex_angle, angle, rel_tol=1e-9), (what, wedge.apex_angle)
            if wedge.kind == "perimeter":
                assert math.isclose(wedge.apex_height, ref["apex_height"], rel_tol=1e-9), what
                assert math.isclose(wedge.volume, ref["volume"], rel_tol=1e-9), (what, wedge.volume, ref["volume"])
                assert math.isclose(wedge.z_length, ref["z_length"], rel_tol=1e-6), (what, wedge.z_length,
                                                                                      ref["z_length"])
                continue
            assert ref["volume"] <= wedge.volume * (1 + 1e-12), what
            assert math.isclose(wedge.volume, ref["volume"], rel_tol=2e-3), what
            assert wedge.data()["mode"] == MODES[ref["mode"]], what
            if math.isinf(ref["fs"]):
                assert math.isinf(wedge.fs), what
            else:
                assert math.isclose(wedge.fs, ref["fs"], rel_tol=1e-9), what
