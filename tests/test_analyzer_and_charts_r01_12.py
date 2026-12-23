# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""R01-12 of the review: what the combination analyzer (spec 005, decisions 22 and 23) and the charts and the view of the
probabilistic analysis (spec 012, decisions 51 to 54) say.

External reference (rule 1): the list of the combination analyzer of the reference program for its tutorial of joint
combinations with joint 5 at 30/035, without support pressure, perimeter wedges by required pressure and then by
volume, read from its window: ten rows, one per combination."""

from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
from _gui import program, qapp
from _wedge_projects import COMBINATIONS_JOINTS, combinations_tutorial, project_with
from PySide6.QtCore import QPoint, QPointF, Qt
from PySide6.QtGui import QContextMenuEvent, QMouseEvent
from test_combination_analyzer import five_joints
from test_probabilistic_window import _tutorial

from ogr_infrablock.api.ops import call
from ogr_infrablock.api.ops.wedges import COLUMNS, table
from ogr_infrablock.core.project.fingerprint import combinations_fingerprint, model_fingerprint
from ogr_infrablock.core.wedges.combinations import analyze, filter_rows, most_critical, sort_rows

KEYS = [key for key, _, _ in COLUMNS]
#: combination, required pressure (MPa, three decimals) and volume (m³, three decimals) of the reference
REFERENCE = [((2, 3, 4), 0.047, 174.587), ((2, 4, 5), 0.023, 8.353), ((3, 4, 5), 0.018, 17.360),
             ((1, 3, 4), 0.010, 57.535), ((1, 2, 3), 0.010, 3.635), ((1, 2, 4), 0.006, 4.092),
             ((1, 3, 5), 0.005, 0.943), ((1, 2, 5), 0.005, 0.344), ((1, 4, 5), 0.002, 0.277),
             ((2, 3, 5), 0.000, 7123.259)]


def _choose(box, data) -> None:
    box.setCurrentIndex(box.findData(data))


# ------------------------------------------------------------ the analyzer (spec 005, decisions 22 and 23)


def test_decision23_one_row_per_combination_gives_the_list_of_the_reference():
    joints = [*COMBINATIONS_JOINTS[:4], (30, 35, "p1")]
    project = project_with(combinations_tutorial().section("section").vertices, joints, trend=60.0)
    rows = filter_rows(analyze(project), "perimeter")
    assert len(rows) > len(REFERENCE)
    found = sort_rows(most_critical(rows, "required_pressure", "volume"), "required_pressure", True, "volume", True)
    assert [r.combination for r in found] == [c for c, _, _ in REFERENCE]
    for row, (combination, pressure, volume) in zip(found, REFERENCE):
        assert abs(row.required_pressure / 1000.0 - pressure) <= 5e-4 + 1e-12, combination
        assert abs(row.volume - volume) <= 1.5e-3, combination
    # the most critical one does not depend on the order the list is shown in
    assert most_critical(list(reversed(rows)), "required_pressure", "volume")[0].combination == (2, 3, 4)
    # a wedge that is not valid stands for its combination only when it has no valid one
    one = found[0]
    better = replace(one, valid=False, required_pressure=one.required_pressure * 2)
    assert most_critical([better, one]) == [one] and most_critical([better]) == [better]


def test_decision22_the_fingerprint_of_the_list_has_every_joint_and_not_the_combination():
    project = combinations_tutorial()
    joints = project.section("joints")
    other = project.with_section("joints", replace(joints, combination=(2, 3, 4)))
    assert combinations_fingerprint(other) == combinations_fingerprint(project)
    assert model_fingerprint(other) != model_fingerprint(project)
    # each joint counts, also those out of the combination, which do not change the fingerprint of the model
    for n in range(joints.count):
        turned = tuple(replace(j, dip=j.dip + 1.0) if k == n else j for k, j in enumerate(joints.joints))
        changed = project.with_section("joints", replace(joints, joints=turned))
        assert combinations_fingerprint(changed) != combinations_fingerprint(project), n + 1
    fewer = project.with_section("joints", replace(joints, joints=joints.joints[:4]))
    assert combinations_fingerprint(fewer) != combinations_fingerprint(project)


def test_decision22_the_list_stays_current_when_one_of_its_combinations_is_used():
    with program() as app:
        window = five_joints(app)
        window.do_combination_analyzer()
        analyzer = window.analyzer
        analyzer.compute()
        row = next(r for r in range(analyzer.table.rowCount()) if analyzer.table.item(r, 0).text() != "1-2-3")
        analyzer.table.selectRow(row)
        analyzer.use_selected()
        qapp().processEvents()
        assert window.document.project.section("joints").combination != (1, 2, 3)
        assert analyzer.state.text() == "" and not analyzer.state.isVisibleTo(analyzer)
        # a joint out of the combination does leave it out of date
        used = window.document.project.section("joints").combination
        left_out = next(n for n in range(1, 6) if n not in used)
        joints = [{"dip": d + (1.0 if n == left_out else 0.0), "dip_direction": a}
                  for n, (d, a, _) in enumerate(COMBINATIONS_JOINTS, start=1)]
        window.run("joints_set", joints=joints)
        window.changed()
        assert "Out of date" in analyzer.state.text()


def test_decision22_the_two_criteria_are_in_view_whichever_they_are():
    from ogr_ui.testing.columns import interface_fonts

    with interface_fonts(), program() as app:
        window = five_joints(app)
        window.do_combination_analyzer()
        analyzer = window.analyzer

        def seen() -> list[str]:
            for _ in range(5):
                qapp().processEvents()
            grid, header = analyzer.table, analyzer.table.horizontalHeader()
            return [KEYS[header.logicalIndex(place)] for place in range(header.count())
                    if header.sectionViewportPosition(header.logicalIndex(place))
                    + header.sectionSize(header.logicalIndex(place)) <= grid.viewport().width()]

        assert seen()[:4] == ["combination", "wedge", "required_pressure", "fs"]
        analyzer.compute()
        for by, then_by in (("required_pressure", "fs"), ("volume", "apex_height"), ("fs", "weight"),
                            ("required_pressure", "volume"), ("weight", "weight")):
            _choose(analyzer.sort_by, by)
            _choose(analyzer.then_by, then_by)
            first = ["combination", "wedge", by] + ([then_by] if then_by != by else [])
            assert seen()[:len(first)] == first
        # the copy keeps its columns
        assert table(analyzer.rows(), "metric_kpa").splitlines()[0].split("\t")[2] == "Factor of Safety"
        analyzer.close()


def test_rf31_the_summary_is_that_of_the_list_shown():
    with program() as app:
        window = five_joints(app)
        window.do_combination_analyzer()
        analyzer = window.analyzer
        analyzer.compute()
        _choose(analyzer.which, "perimeter")
        assert "End [" not in analyzer.worst_label.text() and "Largest required" in analyzer.worst_label.text()
        _choose(analyzer.which, "end")
        named = [line for line in analyzer.worst_label.text().splitlines() if " of joints " in line]
        assert named and all("End [" in line for line in named)
        # a list of stable wedges only, the floor ones of the tutorial: it says so, and not that there is no valid wedge
        vertices = [list(v) for v in combinations_tutorial().section("section").vertices]
        window.run("section_set", vertices=vertices)
        window.run("excavation_set", trend=60.0, plunge=0.0)
        window.run("joints_set", joints=[{"dip": d, "dip_direction": a} for d, a in (
            *((d, a) for d, a, _ in COMBINATIONS_JOINTS[:4]), (30, 35))])
        window.changed()
        analyzer.compute()
        _choose(analyzer.which, "Floor")
        assert all(math.isinf(r["fs"]) for r in analyzer.rows() if r["valid"])
        assert analyzer.worst_label.text().startswith("Every valid wedge of the list is stable")
        # and the combinations without a wedge in the list are named
        there = {tuple(r["combination"]) for r in analyzer.rows()}
        assert 0 < len(there) < 10 and "without a wedge in the list" in analyzer.worst_label.text()


def test_decision23_the_box_leaves_one_row_per_combination_also_in_the_copy_and_the_api():
    with program() as app:
        window = five_joints(app)
        window.do_combination_analyzer()
        analyzer = window.analyzer
        analyzer.compute()
        everything = analyzer.table.rowCount()
        assert not analyzer.single.isChecked() and everything > 10
        analyzer.single.setChecked(True)
        assert analyzer.table.rowCount() == 10 == len({tuple(r["combination"]) for r in analyzer.rows()})
        found = call(app.workspace, "combinations_compute", project_id=window.project_id, one_per_combination=True)
        assert found["rows"] == analyzer.rows()
        # least critical first: the same wedges, the other way round
        before = {(tuple(r["combination"]), r["number"]) for r in analyzer.rows()}
        _choose(analyzer.sort_order, False)
        assert {(tuple(r["combination"]), r["number"]) for r in analyzer.rows()} == before


def test_two_parallel_joints_give_combinations_without_a_wedge_and_the_list_names_them():
    with program() as app:
        window = five_joints(app)
        joints = [{"dip": d, "dip_direction": a} for d, a in ((45, 180), (45, 60), (45, 300), (45, 180))]
        window.run("joints_set", joints=joints)
        window.changed()
        window.do_combination_analyzer()
        analyzer = window.analyzer
        analyzer.compute()
        there = {tuple(r["combination"]) for r in analyzer.rows()}
        assert there == {(1, 2, 3), (2, 3, 4)}
        assert "Combinations without a wedge in the list: 1-2-4, 1-3-4" in analyzer.worst_label.text()


# ------------------------------------------------------------ the charts (spec 012, decisions 51 and 52)


def test_decision51_the_ends_of_every_segment_read_different_in_the_unit_of_the_project():
    from ogr_infrablock.gui.charts import segment_texts, segments_text

    # whole metres where they are enough, as the reference
    assert segment_texts([(0.0, 0.0), (10.0, 0.0), (10.0, 8.0)], "metric_kpa")[0] == "Segment 1: (0, 0) to (10, 0)"
    short = [(51.0, 56.0), (51.3, 56.2), (51.32, 56.2), (60.0, 70.0)]
    texts = segment_texts(short, "metric_kpa")
    assert texts[0] == "Segment 1: (51.00, 56.00) to (51.30, 56.20)"  # two decimals: the second one needs them
    for text in texts:
        start, end = text.split(": ")[1].split(" to ")
        assert start != end, text
    # in feet: 10 m = 32.8084 ft (the international foot, 0.3048 m)
    assert segment_texts([(0.0, 0.0), (10.0, 0.0), (10.0, 8.0)], "imperial_psf")[0].endswith("(0, 0) to (33, 0)")
    assert segments_text([5, 6, 7, 8, 20]) == "5–8, 20" and segments_text([2, 1]) == "1, 2"
    assert segment_texts([], "metric_kpa") == []


def test_decision52_the_axis_says_what_the_bars_are_and_the_proportions_add_up_to_1():
    with program() as app:
        window = _tutorial(app)
        chart = window.open_chart("histogram", {"place": "single", "segments": [9], "bins": 5, "datum": "pressure",
                                                "column": None, "fit": True, "input": False, "markers": False,
                                                "failed": True})
        assert not chart.boxes["relative"].isChecked()

        def bars() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
            heights = np.array([p.get_height() for p in chart.axes.patches])
            return heights[:5], heights[5:], np.array(chart.axes.lines[0].get_ydata())

        assert chart.axes.get_ylabel() == "Frequency"
        counts, failed, curve = bars()
        assert counts.sum() == 8 and failed.sum() == 8  # the eight samples, whose roof wedge always falls
        chart.boxes["relative"].setChecked(True)
        assert chart.axes.get_ylabel() == "Relative Frequency"
        shares, failed_shares, shares_curve = bars()
        assert math.isclose(shares.sum(), 1.0, rel_tol=1e-12)
        assert np.allclose(shares * 8, counts) and np.allclose(failed_shares * 8, failed)
        assert np.allclose(shares_curve * 8, curve)
        chart.close()
        # and the box of the parameters gives it
        window.actions_by_key["plot_histogram"].trigger()
        dialog = window.chart_parameters
        assert dialog.parameters()["relative"] is False
        dialog.relative.setChecked(True)
        assert dialog.parameters()["relative"] is True
        dialog.reject()


# ------------------------------------------------------------ the probability view (decisions 53 and 54)


def _mouse(canvas, kind, segment: int, button, buttons, modifiers=Qt.KeyboardModifier.NoModifier) -> None:
    from ogr_infrablock.gui.probability_view import segment_geometry

    a, b, _ = segment_geometry(canvas.section)[segment - 1]
    at = canvas.to_screen((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, canvas._frame())
    at = QPointF(at.toPoint())
    qapp().sendEvent(canvas, QMouseEvent(kind, at, QPointF(canvas.mapToGlobal(at.toPoint())), button, buttons, modifiers))


def _drag(canvas, *segments, modifiers=Qt.KeyboardModifier.NoModifier) -> None:
    left, none = Qt.MouseButton.LeftButton, Qt.MouseButton.NoButton
    _mouse(canvas, QMouseEvent.Type.MouseButtonPress, segments[0], left, left, modifiers)
    for segment in segments[1:]:
        _mouse(canvas, QMouseEvent.Type.MouseMove, segment, none, left, modifiers)
    _mouse(canvas, QMouseEvent.Type.MouseButtonRelease, segments[-1], left, none, modifiers)


def test_decision53_a_drag_marks_segments_and_the_right_button_draws_their_chart():
    with program() as app:
        window = _tutorial(app)
        window.resize(1366, 768)
        window.show()
        window.set_view("probability")
        qapp().processEvents()
        canvas = window.current_page().canvas
        canvas.grab()
        control = Qt.KeyboardModifier.ControlModifier
        _drag(canvas, 9)  # a click
        assert window.probability_state.segments == [9]
        _drag(canvas, 7, 8, 11)  # a quick movement skips 9 and 10
        assert window.probability_state.segments == [7, 8, 9, 10, 11]
        # the sample shown is that of the worst of them
        view = window.probability_data()
        top = max(view["segments"][n - 1]["value"] for n in range(7, 12))
        assert view["segments"][window.picked["segment"] - 1]["value"] == top
        _drag(canvas, 7, 10, 8)  # going back takes them away
        assert window.probability_state.segments == [7, 8]
        _drag(canvas, 1, 17, modifiers=control)  # round the end, added to those chosen
        assert window.probability_state.segments == [1, 7, 8, 17]
        _drag(canvas, 8, modifiers=control)  # one that is chosen goes out
        assert window.probability_state.segments == [1, 7, 17]
        assert "Segment 7" in window.view_panel.probability_summary.text()
        # the menu of the right button on a segment marked keeps them, and the chart opens with them
        _drag(canvas, 7, 11)
        summary = window.view_panel.probability_summary.text()
        assert "Segments 7–11; the worst, segment" in summary and summary.count("Valid:") == 3
        window.probability_menu(9, QPoint(10, 10))
        menu = window.context_menu
        plots = [a for a in menu.actions() if a is window.actions_by_key["plot_histogram"]]
        assert len(plots) == 1 and plots[0].isEnabled()
        plots[0].trigger()
        menu.hide()
        dialog = window.chart_parameters
        qapp().processEvents()
        first = dialog.segments.visualItemRect(dialog.segments.selectedItems()[0])
        assert dialog.segments.viewport().rect().contains(first.center())  # those marked, in sight
        hint = dialog.segments_hint
        assert dialog.segments.geometry().bottom() < hint.y()  # and the list does not lie on the hint
        assert hint.height() >= hint.heightForWidth(hint.width())
        assert dialog.place() == "multiple" and dialog.parameters()["segments"] == [7, 8, 9, 10, 11]
        dialog.accept()
        chart = window.chart_windows[-1]
        assert chart.parameters["segments"] == [7, 8, 9, 10, 11] and "Segments 7–11" in chart.windowTitle()
        assert chart.segment.currentIndex() == -1 and chart.segment.placeholderText() == "Segments 7–11"
        chart.close()
        # on another segment, that one
        event = QContextMenuEvent(QContextMenuEvent.Reason.Mouse, _place(canvas, 1), canvas.mapToGlobal(_place(canvas, 1)))
        qapp().sendEvent(canvas, event)
        window.context_menu.hide()
        assert window.probability_state.segments == [1]


def _place(canvas, segment: int) -> QPoint:
    from ogr_infrablock.gui.probability_view import segment_geometry

    a, b, _ = segment_geometry(canvas.section)[segment - 1]
    return canvas.to_screen((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, canvas._frame()).toPoint()


def test_decision54_one_label_for_the_segments_in_a_row_with_the_same_value():
    from ogr_infrablock.gui.probability_view import ProbabilityCanvas, label_groups, middle_of, way_round

    assert label_groups(["a", "b", "b", "a", "a"]) == [[1, 2], [3, 4, 0]]  # round the end
    assert label_groups(["a", "a", "a"]) == [[0, 1, 2]] and label_groups([]) == []
    square = [(0.0, 0.0), (10.0, 0.0), (10.0, 8.0), (0.0, 8.0)]
    assert middle_of([0, 1, 2], square) == 1
    assert way_round(0, 3, square) == -1 and way_round(3, 0, square) == 1 and way_round(2, 2, square) == 0
    with program() as app:
        window = app.new_project()
        canvas = ProbabilityCanvas()
        canvas.resize(500, 400)
        canvas.section, canvas.values = square, [3.0, 5.0, 5.0, 3.0]
        canvas.options = window.document.project.section("views").probability
        canvas.grab()
        assert len(canvas.label_boxes) == 2
        canvas.values = [math.nan, math.nan, math.nan, 3.0]  # one dash for the three without a wedge
        canvas.grab()
        assert len(canvas.label_boxes) == 2
        canvas.values = [1.0, 2.0, 2.0, 5.0]
        canvas.options = replace(canvas.options, values="min_max")
        canvas.grab()
        assert len(canvas.label_boxes) == 2
        canvas.options = replace(canvas.options, values="none")
        canvas.grab()
        assert canvas.label_boxes == []
