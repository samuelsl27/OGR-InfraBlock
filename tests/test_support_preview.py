# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 009, change (3) of 2026-12-21 (R01-19 of the Revision 01): the dialogs of a bolt draw where it points with the
values typed (RF-34, decision 41) and say in the data tip of each angle its positive sense (RF-35, decision 42).

What is drawn comes from ``core/support/preview.py`` with the functions of the calculation (``layout``): the tests
compare it with them. The section is the quick-start tutorial of the reference program; its pattern of the tutorial of
perimeter support from (277.5, 306) to (264.5, 303).
"""

from __future__ import annotations

import math

import numpy as np
from _gui import program, qapp
from _reference import QUICK_START_SECTION, SUPPORT_TUTORIAL_POINTS

from ogr_infrablock.core.support import layout
from ogr_infrablock.core.support.model import EndPattern, EndSpotBolt, Orientation, Pattern, SpotBolt
from ogr_infrablock.core.support.preview import MOST, centre, crown, end_preview, perimeter_preview

START, END = SUPPORT_TUTORIAL_POINTS
SECTION = [tuple(v) for v in QUICK_START_SECTION]


# ------------------------------------------------------------ the geometry, without Qt (decision 41)


def test_decision41_the_pattern_drawn_is_the_one_computed():
    contour = layout.Contour(SECTION)
    for orientation, angle in ((Orientation(), 0.0), (Orientation("trend_plunge", trend=240.0, plunge=30.0), 0.0),
                               (Orientation("angle_x", angle=150.0), 15.0),
                               (Orientation("drilling_point", point=(270.7, 311.5)), -20.0)):
        pattern = Pattern(length=5.0, in_plane_spacing=2.0, start=START, end=END, orientation=orientation,
                          out_of_plane_angle=angle)
        drawn = perimeter_preview(SECTION, pattern, placed=True)
        computed = layout.pattern_positions(contour, pattern)
        assert len(drawn.bolts) == len(computed) and not drawn.assumed and not drawn.thinned
        for bolt, position in zip(drawn.bolts, computed):
            assert bolt.head == position.xy and bolt.direction == position.direction and bolt.length == 5.0
        assert drawn.reference == (drawn.bolts[0],)
        assert np.allclose(drawn.rock, contour.normal(computed[0].segment))


def test_decision41_while_adding_the_pattern_goes_round_the_boundary_from_its_top():
    contour = layout.Contour(SECTION)
    top = crown(contour)
    assert abs(top[1] - max(y for _, y in SECTION)) < 1e-9
    drawn = perimeter_preview(SECTION, Pattern(in_plane_spacing=1.5), placed=False)
    assert drawn.assumed == "crown" and drawn.bolts[0].head == top
    assert len(drawn.bolts) == math.ceil(contour.total / 1.5 - 1e-9)
    # radial from a drilling point not picked yet: from the centre of the section
    radial = perimeter_preview(SECTION, Pattern(orientation=Orientation("drilling_point")), placed=False)
    assert radial.assumed == "crown+drilling"
    middle = np.array(centre(SECTION))
    for bolt in radial.bolts[:5]:
        away = np.array(bolt.head) - middle
        assert np.allclose(bolt.direction[:2], away / np.linalg.norm(away))
    # a spot bolt: at its point, or at the top while it is added
    spot = SpotBolt(point=START, orientation=Orientation("trend_plunge", trend=90.0))
    assert perimeter_preview(SECTION, spot, placed=True).bolts[0].head == contour.nearest(START)
    assert perimeter_preview(SECTION, spot, placed=False).bolts[0].head == top
    assert np.allclose(perimeter_preview(SECTION, spot, placed=True).bolts[0].direction, (1.0, 0.0, 0.0))


def test_decision41_a_pattern_too_dense_to_read_draws_part_of_the_same_pattern():
    contour = layout.Contour(SECTION)
    pattern = Pattern(in_plane_spacing=0.01, start=START, end=START)
    drawn = perimeter_preview(SECTION, pattern, placed=True)
    assert drawn.thinned and len(drawn.bolts) <= MOST
    every = {p.xy for p in layout.pattern_positions(contour, pattern)}
    assert all(any(math.dist(b.head, xy) < 1e-9 for xy in every) for b in drawn.bolts[:20])


def test_decision41_the_bolts_of_the_ends_drawn_are_those_computed_mirrored_at_the_far_end():
    orientation = Orientation("trend_plunge", trend=200.0, plunge=-20.0)
    point = centre(SECTION)
    pattern = EndPattern(orientation=orientation, horizontal_spacing=1.3, vertical_spacing=1.3, point=point)
    drawn = end_preview(SECTION, pattern, placed=True)
    grid = layout.end_grid(SECTION, pattern)
    assert len(drawn.bolts) == 2 * len(grid) and [b.end for b in drawn.reference] == ["near", "far"]
    for bolt in drawn.bolts:
        assert np.allclose(bolt.direction, layout.end_direction(orientation, bolt.end))
    assert all(math.dist(b.head, point) < 1e-9 for b in drawn.reference)
    near_only = end_preview(SECTION, EndPattern(ends="near", point=point), placed=True)
    assert {b.end for b in near_only.bolts} == {"near"}
    assert np.allclose(near_only.bolts[0].direction, (0.0, 0.0, 1.0))
    # while adding, the grid passes through the centre of the section
    adding = end_preview(SECTION, EndPattern(), placed=False)
    assert adding.assumed == "centre" and math.dist(adding.reference[0].head, point) < 1e-9
    spot = end_preview(SECTION, EndSpotBolt(end="far", point=(270.0, 305.0)), placed=True)
    assert len(spot.bolts) == 1 and spot.bolts[0].head == (270.0, 305.0)
    assert np.allclose(spot.bolts[0].direction, (0.0, 0.0, -1.0))


# ------------------------------------------------------------ the dialogs (RF-34, RF-35)


def _set(box, text: str) -> None:
    """Type ``text`` in a number box, as the user does."""

    box.lineEdit().setText(text)
    qapp().processEvents()


def _choose(combo, key: str) -> None:
    combo.setCurrentIndex(combo.findData(key))
    qapp().processEvents()


def _reference(dialog):
    return np.array(dialog.preview.preview.reference[0].direction)


def test_rf34_the_dialog_of_a_pattern_draws_its_bolts_with_what_is_typed():
    from test_support_window import _window

    with program() as app:
        window = _window(app)
        window.actions_by_key["add_bolt_pattern"].trigger()
        dialog = window.support_dialog
        drawn = dialog.preview.preview
        # while adding, round the whole boundary from its top, and said under the drawing
        assert drawn.kind == "perimeter" and drawn.assumed == "crown" and not dialog.stale_preview()
        assert not dialog.preview_note.isHidden() and "OK" in dialog.preview_note.text()
        contour = layout.Contour(SECTION)
        assert len(drawn.bolts) == math.ceil(contour.total / 1.5 - 1e-9)
        _choose(dialog.orientation, "trend_plunge")
        _set(dialog.trend, "90")
        assert np.allclose(_reference(dialog), (1.0, 0.0, 0.0))
        _set(dialog.plunge, "30")
        assert np.allclose(_reference(dialog), layout.local_direction(90.0, 30.0))
        _choose(dialog.orientation, "normal")
        _set(dialog.out_of_plane, "20")
        assert _reference(dialog)[2] > 0.3  # towards +Z, the near end
        _set(dialog.length, "3")
        assert dialog.preview.preview.bolts[0].length == 3.0
        # a value that is not valid: the last drawing, faint
        last = dialog.preview.preview
        _set(dialog.in_plane, "0")
        assert dialog.stale_preview() and dialog.preview.preview is last
        _set(dialog.in_plane, "2")
        assert not dialog.stale_preview() and len(dialog.preview.preview.bolts) == math.ceil(contour.total / 2 - 1e-9)
        dialog.preview.grab()
        dialog.reject()
        # editing: the bolts of the pattern between its points, as the calculation puts them
        window.run("support_add", kind="patterns", item={"start": list(START), "end": list(END), "length": 5.0,
                                                          "in_plane_spacing": 2.0})
        window.edit_support_item("patterns", 0)
        dialog = window.support_dialog
        pattern = window.document.project.section("support").patterns[0]
        computed = layout.pattern_positions(contour, pattern)
        assert dialog.preview.preview.assumed == "" and dialog.preview_note.isHidden()
        assert [b.head for b in dialog.preview.preview.bolts] == [p.xy for p in computed]
        _set(dialog.start[0], "266")  # the start typed moves the first bolt
        assert dialog.preview.preview.bolts[0].head != computed[0].xy
        dialog.reject()


def test_rf34_the_spot_bolt_and_the_ends_draw_theirs_and_a_shaft_names_its_roof_and_floor():
    from ogr_ui.i18n import tr
    from test_support_window import _window

    with program() as app:
        window = _window(app)
        window.actions_by_key["add_spot_bolt"].trigger()
        dialog = window.support_dialog
        assert len(dialog.preview.preview.bolts) == 1 and dialog.preview.preview.assumed == "crown"
        _choose(dialog.orientation, "angle_x")
        _set(dialog.angle, "180")
        assert np.allclose(_reference(dialog), (-1.0, 0.0, 0.0))
        dialog.reject()
        window.actions_by_key["add_end_bolt_pattern"].trigger()
        dialog = window.support_dialog
        drawn = dialog.preview.preview
        assert drawn.kind == "end" and drawn.assumed == "centre" and [b.end for b in drawn.reference] == ["near", "far"]
        assert dialog.preview.titles()[1] == tr("Side view")
        _choose(dialog.orientation, "trend_plunge")
        _set(dialog.trend, "200")
        _set(dialog.plunge, "-20")
        near, far = (np.array(b.direction) for b in dialog.preview.preview.reference)
        assert np.allclose(near, layout.end_direction(Orientation("trend_plunge", trend=200.0, plunge=-20.0), "near"))
        assert np.allclose(far, near * (1.0, 1.0, -1.0))
        _choose(dialog.ends, "far")
        assert [b.end for b in dialog.preview.preview.reference] == ["far"]
        dialog.preview.grab()
        dialog.reject()
        window.actions_by_key["add_end_spot_bolt"].trigger()
        dialog = window.support_dialog
        assert len(dialog.preview.preview.bolts) == 1
        dialog.reject()
        window.run("settings_set", mode="shaft")
        window.recompute()
        window.actions_by_key["add_end_bolt_pattern"].trigger()
        dialog = window.support_dialog
        assert dialog.preview.shaft and dialog.preview._end_names() == (tr("Roof"), tr("Floor"))
        dialog.preview.grab()
        dialog.reject()


def test_rf35_each_angle_says_its_positive_sense_and_the_reason_goes_first():
    from test_support_window import _window

    with program() as app:
        window = _window(app)
        window.actions_by_key["add_bolt_pattern"].trigger()
        dialog = window.support_dialog
        tips = {name: getattr(dialog, name).toolTip() for name in ("trend", "plunge", "angle", "out_of_plane")}
        assert "into the rock" in tips["trend"] and "+X (90°" in tips["trend"] and "add 180°" in tips["trend"]
        assert "positive towards −Y" in tips["plunge"]
        assert "anticlockwise from +X" in tips["angle"]
        assert "positive towards +Z" in tips["out_of_plane"] and "change its sign" in tips["out_of_plane"]
        for name, tip in tips.items():
            assert dialog.form.labelForField(getattr(dialog, name)).toolTip() == tip, name
        # a value that is not valid: its reason first, the sense after; valid again, the sense alone
        dialog.orientation.setCurrentIndex(dialog.orientation.findData("trend_plunge"))
        _set(dialog.plunge, "95")
        reason = dialog.plunge.invalid_reason()
        assert reason and dialog.plunge.toolTip() == f"{reason}\n\n{tips['plunge']}"
        _set(dialog.plunge, "45")
        assert dialog.plunge.toolTip() == tips["plunge"]
        dialog.reject()
        window.actions_by_key["add_end_spot_bolt"].trigger()
        dialog = window.support_dialog
        assert "mirror image" in dialog.trend.toolTip() and "positive towards −Y" in dialog.plunge.toolTip()
        dialog.reject()


def test_rf34_rf35_the_dialog_reads_in_spanish_and_paints_in_the_dark_theme():
    from test_support_window import _window

    with program() as app:
        _window(app)
        app.change_language("es")
        app.change_theme("dark")
        qapp().processEvents()
        try:
            (window,) = app.windows()
            window.actions_by_key["add_bolt_pattern"].trigger()
            dialog = window.support_dialog
            assert dialog.preview.titles() == ("En la sección", "En el plano del bulón y del eje")
            assert "de su boca en el contorno hacia la roca" in dialog.trend.toolTip()
            assert "después de pulsar OK" in dialog.preview_note.text()
            dialog.grab()
            dialog.reject()
        finally:
            app.change_theme("light")
