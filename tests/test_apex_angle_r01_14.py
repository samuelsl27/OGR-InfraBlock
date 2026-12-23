# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The apex angle is of the three joints (spec 005, RF-12, decision 24; spec 003, RF-18, decision 22).

Three joints at 45° towards 180, 060 and 300. By hand: the upward normals nᵢ have nᵢ · nⱼ = ½ cos 120° + ½ = ¼, so
|n₁ · (n₂ × n₃)| = √(1 + 2/64 − 3/16) = √54 / 8, |n₂ × n₃| = √15 / 4 and the sine of the angle is their quotient,
√54 / (2 √15) = √0.9: 71.565°, for the eight codes. The reference program writes 108.435°, 180° minus it, for two of
them."""

from __future__ import annotations

import math

from _gui import program, qapp
from _wedge_projects import joint_property, project_with
from test_wedges_panel import quick_start_window

from ogr_infrablock.core.excavation.model import MinimumSize
from ogr_infrablock.core.wedges.compute import compute_wedges
from ogr_infrablock.core.wedges.fields import FIELDS, field
from ogr_infrablock.i18n import es_excavation, es_wedges

SQUARE = [(0.0, 0.0), (4.0, 0.0), (4.0, 4.0), (0.0, 4.0)]
JOINTS = [(45.0, 180.0, "j"), (45.0, 60.0, "j"), (45.0, 300.0, "j")]
ANGLE = math.degrees(math.asin(math.sqrt(0.9)))


def _wedges(minimum: float | None = None):
    project = project_with(SQUARE, JOINTS, properties=[joint_property("j", 0.0, 30.0)])
    if minimum is not None:
        from dataclasses import replace

        excavation = replace(project.section("excavation"),
                             minimum_size=MinimumSize(on=True, weight=0.0, apex_angle=minimum))
        project = project.with_section("excavation", excavation)
    return compute_wedges(project).wedges


def test_decision24_every_wedge_of_three_joints_has_the_same_apex_angle():
    wedges = _wedges()
    assert len(wedges) >= 4 and {w.kind for w in wedges} == {"perimeter", "end"}
    for wedge in wedges:
        assert math.isclose(wedge.apex_angle, ANGLE, rel_tol=1e-12), wedge.number


def test_decision22_the_minimum_apex_angle_takes_every_wedge_of_the_three_joints_or_none():
    valid = {w.number for w in _wedges() if w.valid}
    assert valid and {w.number for w in _wedges(ANGLE - 0.01) if w.valid} == valid
    above = _wedges(ANGLE + 0.01)
    assert not any(w.valid for w in above)
    # the wedge of the roof falls and goes with them: what the tip of the datum warns of
    assert next(w for w in _wedges() if w.number == 8).fs == 0.0
    assert next(w for w in above if w.number == 8).reason.code == "wedge.too_sharp"


def test_decision24_the_tips_say_whose_the_angle_is():
    tip = field("apex_angle").tip
    assert "of the three joints" in tip and [f.key for f in FIELDS if f.tip] == ["apex_angle"]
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


def test_decision22_the_minimum_says_that_it_takes_the_wide_wedges_too():
    with program() as app:
        window = app.new_project()
        window.actions_by_key["input_data"].trigger()
        qapp().processEvents()
        dialog = window.input_dialog
        said = dialog.size_angle.toolTip()
        assert "none of their wedges is valid, the wide ones neither" in said
        dialog.reject()
        assert "tampoco las anchas" in es_excavation.ES[said]
        assert "Es de las tres juntas" in es_wedges.ES[field("apex_angle").tip]
