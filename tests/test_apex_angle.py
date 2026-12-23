# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The apex angle of each wedge and the minimum that compares it (spec 005, RF-12, decision 25; spec 003, RF-18,
decision 23).

Two sets of three joints in the tunnel of the quick-start tutorial of the reference program, trend 88, with a minimum
weight of 0 and several minimum apex angles, computed with that program on 2026-12-23: the wedges it keeps and the
angle, with two decimals, it gives to each. The angle to the plane of the third joint is 19.43° (A) and 44.71° (B) for
every wedge: a filter on it would leave none with 20° in A nor with 44.9° in B."""

from __future__ import annotations

import math
from dataclasses import replace

import numpy as np

from _gui import program, qapp
from _reference import QUICK_START_SECTION
from _wedge_projects import joint_property, project_with
from test_wedges_panel import quick_start_window

from ogr_infrablock.core.excavation.frame import axes
from ogr_infrablock.core.excavation.model import MinimumSize
from ogr_infrablock.core.wedges.compute import compute_wedges
from ogr_infrablock.core.wedges.fields import FIELDS, field
from ogr_infrablock.core.wedges.perimeter import apex_angle, pyramid
from ogr_infrablock.i18n import es_excavation, es_wedges

A = [(45.0, 180.0, "j"), (65.0, 0.0, "j"), (30.0, 135.0, "j")]
B = [(45.0, 60.0, "j"), (45.0, 300.0, "j"), (30.0, 135.0, "j")]
#: (joints, minimum apex angle or None): the wedges the reference keeps, with the angle it gives
REFERENCE = [
    (A, None, {2: 19.43, 3: 20.70, 6: 20.70, 7: 19.43, 8: 41.01, 9: 19.43, 10: 19.43}),
    (A, 20.0, {3: 20.70, 6: 20.70, 8: 41.01}),
    (A, 30.0, {8: 41.01}),
    (B, None, {1: 106.47, 2: 44.71, 4: 44.71, 7: 44.71, 8: 106.47, 9: 45.04, 10: 45.04}),
    (B, 44.9, {1: 106.47, 8: 106.47, 9: 45.04, 10: 45.04}),
    (B, 45.1, {1: 106.47, 8: 106.47}),
]


def _wedges(joints, minimum: float | None):
    project = project_with(QUICK_START_SECTION, joints, properties=[joint_property("j", 0.0, 20.0)], trend=88.0)
    if minimum is not None:
        project = project.with_section("excavation", replace(
            project.section("excavation"), minimum_size=MinimumSize(on=True, weight=0.0, apex_angle=minimum)))
    return compute_wedges(project).wedges


def test_decision25_decision23_the_angles_and_the_filter_are_those_of_the_reference():
    for joints, minimum, expected in REFERENCE:
        wedges = _wedges(joints, minimum)
        assert {w.number: round(w.apex_angle, 2) for w in wedges if w.valid} == expected, minimum
        if minimum is not None:
            out = [w for w in wedges if not w.valid and w.number in dict(REFERENCE[0 if joints is A else 3][2])]
            assert out and all(w.reason.code == "wedge.too_sharp" for w in out), minimum


def test_decision25_opposite_codes_have_the_same_angle_and_an_end_wedge_its_own_order():
    normals = np.array([[math.sin(math.radians(d)) * math.sin(math.radians(t)),
                         math.sin(math.radians(d)) * math.cos(math.radians(t)), math.cos(math.radians(d))]
                        for d, t, _ in B])
    frame = axes(88.0, 0.0)
    for end in (False, True):
        for code in range(8):
            assert math.isclose(apex_angle(pyramid(normals, code), frame, end),
                                apex_angle(pyramid(normals, 7 - code), frame, end), rel_tol=1e-9), (code, end)
    # the code of the near end wedge: 45.04° as an end wedge, 44.71° as if it were of the perimeter
    assert round(apex_angle(pyramid(normals, 0b011), frame, True), 2) == 45.04
    assert round(apex_angle(pyramid(normals, 0b011), frame), 2) == 44.71


def test_decision25_a_joint_parallel_to_the_axis_takes_the_least_of_the_two_orders():
    # a vertical joint along a vertical shaft: two edges are seen on one line. The orders of the joints cannot matter
    joints = [(90.0, 0.0), (60.0, 100.0), (50.0, 220.0)]
    normals = [np.array([math.sin(math.radians(d)) * math.sin(math.radians(t)),
                         math.sin(math.radians(d)) * math.cos(math.radians(t)), math.cos(math.radians(d))])
               for d, t in joints]
    for code in range(8):
        text = format(code, "03b")
        first = apex_angle(pyramid(np.array(normals), code), axes(0.0, 90.0))
        turned = apex_angle(pyramid(np.array([normals[1], normals[2], normals[0]]), int(text[1:] + text[0], 2)),
                            axes(0.0, 90.0))
        assert math.isfinite(first) and math.isclose(first, turned, rel_tol=1e-9), text


def test_decision25_a_result_kept_before_the_change_is_out_of_date():
    from ogr_infrablock.core.section.model import SECTION, WEDGE_APEX_ANGLE

    project = project_with(QUICK_START_SECTION, A, properties=[joint_property("j", 0.0, 20.0)])
    assert SECTION.fingerprint_data(project.section("section"))["wedge_apex_angle"] == WEDGE_APEX_ANGLE == 1


def test_decision24_the_tips_say_what_the_angle_is():
    tip = field("apex_angle").tip
    assert [f.key for f in FIELDS if f.tip] == ["apex_angle"] and "Dos cuñas" in es_wedges.ES[tip]
    with program() as app:
        window = quick_start_window(app)
        app.set_wedge_fields(["apex_height", "apex_angle"])
        qapp().processEvents()
        header = window.wedges_panel.list.headerItem()
        assert header.toolTip(1) == "Apex Height (m)"
        assert header.toolTip(2) == "Apex Angle (°)\n" + tip
        window.do_wedge_info()
        table = window.wedge_info_window.table
        rows = {table.verticalHeaderItem(r).text(): table.verticalHeaderItem(r).toolTip()
                for r in range(table.rowCount())}
        assert tip in rows["Apex Angle"] and rows["Apex Height"] == ""
        window.actions_by_key["filter_wedge_info"].trigger()
        assert tip in window.filter_dialog.boxes["apex_angle"].toolTip()
        window.filter_dialog.reject()


def test_decision23_the_minimum_says_that_it_takes_large_and_unstable_wedges_too():
    with program() as app:
        window = app.new_project()
        window.actions_by_key["input_data"].trigger()
        qapp().processEvents()
        said = window.input_dialog.size_angle.toolTip()
        assert said.startswith("A wedge with a smaller «Apex Angle» is not valid")
        window.input_dialog.reject()
        assert "no es válida" in es_excavation.ES[said]
