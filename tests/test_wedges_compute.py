# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 005, RF-7, RF-10 to RF-20, RF-23: the wedges of a project and their equilibrium, against the batch
results of the quick-start tutorial of the reference program (all their figures) and symmetries."""

from __future__ import annotations

import math
from dataclasses import replace

from _reference import QUICK_START_SHEAR_STRENGTH, QUICK_START_WEDGES
from _wedge_projects import MEGA, project_with, quick_start

from ogr_infrablock.core.excavation.model import MinimumSize, Seismic
from ogr_infrablock.core.wedges.compute import compute_wedges

#: the failure modes of the reference, as this program writes them (mode, joints it slides on)
MODES = {"Stable": ("stable", ()), "Falling": ("falling", ()), "Sliding on J1": ("sliding_one", (1,)),
         "Sliding on J2": ("sliding_one", (2,)), "Sliding on J1&J3": ("sliding_two", (1, 3)),
         "Sliding on J2&J3": ("sliding_two", (2, 3))}
NAMES = {1: "Floor", 3: "Lower Right", 6: "Lower Left", 8: "Roof", 9: "Near End", 10: "Far End"}


def close(value, expected, rel, absolute=1e-9) -> bool:
    if math.isinf(expected):
        return math.isinf(value)
    return math.isclose(value, expected, rel_tol=rel, abs_tol=absolute)


def test_the_wedges_of_the_quick_start_tutorial_field_by_field():
    wedges = compute_wedges(quick_start())
    assert [w.number for w in wedges.wedges] == [1, 3, 6, 8, 9, 10]
    assert [code for code, _ in wedges.not_formed] == ["001", "011", "100", "110"]
    # RF-4: the apex of every perimeter wedge on the plane z = 0 of the section; the ends on either side of it
    assert {w.apex[2] for w in wedges.wedges if w.kind == "perimeter"} == {0.0}
    assert wedges.wedge(9).apex[2] > 0.0 > wedges.wedge(10).apex[2]
    for wedge in wedges.wedges:
        ref = QUICK_START_WEDGES[wedge.number]
        rel = 1e-9 if wedge.kind == "perimeter" else 1e-4  # the reference's end wedges: decision 6
        data = wedge.data()
        assert wedge.name == NAMES[wedge.number] and data["code"] == ref["code"], wedge.number
        assert (data["mode"], wedge.sliding_joints) == MODES[ref["mode"]], wedge.number
        assert close(wedge.fs, ref["fs"], rel, 1e-4 if wedge.kind == "end" else 1e-9), wedge.number
        for name, key, scale in (("volume", "volume", 1.0), ("weight", "weight", MEGA), ("z_length", "z_length", 1.0),
                                 ("exposed_area", "exposed_area", 1.0), ("required_pressure", "pressure", MEGA),
                                 ("resisting_force", "resisting", MEGA), ("driving_force", "driving", MEGA),
                                 ("shear_force", "shear", MEGA), ("apex_height", "apex_height", 1.0),
                                 ("apex_angle", "apex_angle", 1.0)):
            assert close(getattr(wedge, name), ref[key] * scale, rel, 1e-6), (wedge.number, name)
        for k, face in enumerate(wedge.joints):
            assert face.number == k + 1
            expected = ref["normal"][k]
            assert close(face.normal_force, 0.0 if expected is None else expected * MEGA, rel, 1e-6), (wedge.number, k)
            # the batch output writes 0 for every shear strength: those of the viewer, three decimals
            strength = QUICK_START_SHEAR_STRENGTH[wedge.number][k] * MEGA
            assert abs(face.shear_strength - strength) <= 0.5, (wedge.number, k)
        if ref["trend_plunge"] != "N/A":
            trend, plunge = (float(v) for v in ref["trend_plunge"].split("/"))
            assert abs(wedge.trend - trend) < 0.006 and abs(wedge.plunge - plunge) < 0.006, wedge.number
        else:
            assert wedge.direction is None and wedge.trend is None


def test_with_a_design_factor_of_safety_of_1_5_the_pressure_is_passive():
    # captures 120 and 121 of the analysis of the reference: 0.042 MPa for wedge 6 and 0.048 for the roof
    wedges = compute_wedges(quick_start(design_fs=1.5))
    assert abs(wedges.wedge(6).required_pressure - 42.0) <= 1.0
    assert abs(wedges.wedge(8).required_pressure - 48.0) <= 1.0


def test_the_critical_wedges_and_the_support_of_each_segment():
    wedges = compute_wedges(quick_start())
    # RF-23: the roof falls (FS 0) and needs the most pressure; the stable floor never counts
    assert wedges.critical == {"min_fs": 8, "max_pressure": 8}
    rows = {row["segment"]: row for row in wedges.segments}
    assert len(rows) == 17
    # RF-20: the lower floor (segment 1) holds only the floor wedge; the arch (segments 5 to 16) the roof
    assert rows[1]["wedges"] == [1] and rows[1]["required_pressure"] == 0.0
    assert 8 in rows[10]["wedges"]
    assert math.isclose(rows[10]["apex_height"], max(wedges.wedge(n).apex_height for n in rows[10]["wedges"]))


def test_a_circular_section_with_the_default_joints_gives_six_wedges_symmetric_in_pairs():
    circle = [(5 * math.cos(2 * math.pi * k / 40), 5 * math.sin(2 * math.pi * k / 40)) for k in range(40)]
    wedges = compute_wedges(project_with(circle, [(45, 180, "p1"), (45, 60, "p1"), (45, 300, "p1")],
                                         end_wedges=False))
    assert len(wedges.wedges) == 6
    by_code = {w.code: w for w in wedges.wedges}
    for code, wedge in by_code.items():
        mirror = (code & 0b100) | ((code & 0b010) >> 1) | ((code & 0b001) << 1)  # joints 2 and 3 swap
        assert math.isclose(wedge.volume, by_code[mirror].volume, rel_tol=1e-9)
        assert close(wedge.fs, by_code[mirror].fs, 1e-9)


def test_turning_the_trend_by_180_swaps_left_and_right_and_the_faces():
    circle = [(5 * math.cos(2 * math.pi * k / 40), 5 * math.sin(2 * math.pi * k / 40)) for k in range(40)]
    joints = [(60, 30, "p1"), (60, 150, "p1"), (60, 270, "p1")]
    ahead, back = (compute_wedges(project_with(circle, joints, trend=trend)) for trend in (45.0, 225.0))
    swap = {"Lower Right": "Lower Left", "Lower Left": "Lower Right", "Upper Right": "Upper Left",
            "Upper Left": "Upper Right", "Near End": "Far End", "Far End": "Near End"}
    seen = {(round(w.volume, 9), round(w.fs, 9) if math.isfinite(w.fs) else w.fs): w.name for w in ahead.wedges}
    for wedge in back.wedges:
        key = (round(wedge.volume, 9), round(wedge.fs, 9) if math.isfinite(wedge.fs) else wedge.fs)
        assert key in seen
        assert wedge.name == swap.get(seen[key], seen[key])


def test_a_vertical_shaft_names_its_wedges_by_the_compass_and_its_faces_roof_and_bottom():
    circle = [(3 * math.cos(2 * math.pi * k / 40), 3 * math.sin(2 * math.pi * k / 40)) for k in range(40)]
    wedges = compute_wedges(project_with(circle, [(60, 30, "p1"), (60, 150, "p1"), (60, 270, "p1")],
                                         mode="shaft"))
    names = {w.name for w in wedges.wedges if w.kind == "perimeter"}
    assert names <= {"North", "North East", "East", "South East", "South", "South West", "West", "North West"}
    assert [w.name for w in wedges.wedges if w.kind == "end"] == ["Roof", "Bottom"]
    # the roof face is the near one, +Z, up
    assert wedges.wedge(9).apex[2] > 0 and wedges.wedge(9).end == "near"


def test_a_wedge_below_the_minimum_size_is_listed_grey_with_its_reason():
    project = quick_start()
    excavation = replace(project.section("excavation"), minimum_size=MinimumSize(True, 1000.0, 0.0))
    wedges = compute_wedges(project.with_section("excavation", excavation))
    light = wedges.wedge(3)  # 998 kN
    assert not light.valid and light.reason.code == "wedge.too_light" and math.isnan(light.fs)
    assert wedges.wedge(1).valid
    # an invalid wedge never is the critical one
    assert wedges.critical["min_fs"] != 3


def test_without_a_section_or_with_parallel_joints_there_are_no_wedges_and_it_says_why():
    none = compute_wedges(project_with(None, [(45, 180, "p1"), (45, 60, "p1"), (45, 300, "p1")]))
    assert none.wedges == () and [n.code for n in none.notes] == ["section.none"]
    square = [(-2, 0), (2, 0), (2, 4), (-2, 4)]
    parallel = compute_wedges(project_with(square, [(45, 180, "p1"), (45, 180, "p1"), (45, 300, "p1")]))
    assert parallel.wedges == () and [n.code for n in parallel.notes] == ["joints.parallel"]


def test_the_seismic_force_applied_is_written_with_the_result():
    project = quick_start()
    seismic = Seismic(on=True, direction="trend_plunge", coefficient=0.1, trend=90.0, plunge=0.0)
    wedges = compute_wedges(project.with_section("excavation", replace(project.section("excavation"),
                                                                       seismic=seismic)))
    coefficient, direction = wedges.seismic
    assert coefficient == 0.1 and math.isclose(direction[0], 1.0) and abs(direction[2]) < 1e-12
    # the seismic force pushes the wedges: the FS of wedge 3 moves
    assert not math.isclose(wedges.wedge(3).fs, QUICK_START_WEDGES[3]["fs"], rel_tol=1e-6)
    sliding = Seismic(on=True, direction="sliding", coefficient=0.1)
    wedges = compute_wedges(project.with_section("excavation", replace(project.section("excavation"),
                                                                       seismic=sliding)))
    assert wedges.seismic == (0.1, None) and wedges.data()["seismic"]["direction"] == "sliding"
    assert compute_wedges(project).seismic is None


def test_without_end_wedges_only_the_perimeter_is_computed():
    wedges = compute_wedges(quick_start(end_wedges=False))
    assert [w.number for w in wedges.wedges] == [1, 3, 6, 8]
