# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 005, RF-26 to RF-32: «Joints > Combination Analyzer...», off screen, with five joints."""

from __future__ import annotations

from _gui import folder, program, qapp
from _wedge_projects import COMBINATIONS_JOINTS
from PySide6.QtGui import QGuiApplication


def five_joints(app):
    window = app.new_project()
    window.resize(1366, 768)
    window.show()
    window.run("joints_set", joints=[{"dip": d, "dip_direction": a} for d, a, _ in COMBINATIONS_JOINTS])
    window.changed()
    qapp().processEvents()
    return window


def test_with_three_joints_it_is_grey_with_its_reason():
    with program() as app:
        window = app.new_project()
        action = window.actions_by_key["combination_analyzer"]
        assert not action.isEnabled() and "only three joints" in action.statusTip()


def test_it_computes_sorts_filters_and_uses_a_combination_with_undo():
    with program() as app:
        window = five_joints(app)
        action = window.actions_by_key["combination_analyzer"]
        assert action.isEnabled()
        action.trigger()
        analyzer = window.analyzer
        assert not analyzer.isModal() and "10 combinations of three" in analyzer.count_label.text()
        assert not analyzer.copy_button.isEnabled()
        analyzer.compute()
        table = analyzer.table
        assert table.rowCount() > 10
        # sorted by required pressure, largest first, by default
        pressures = [r["required_pressure"] for r in analyzer.rows() if r["valid"]]
        assert pressures == sorted(pressures, reverse=True)
        assert "Largest required pressure" in analyzer.worst_label.text()
        # only the end wedges
        analyzer.which.setCurrentIndex(analyzer.which.findData("end"))
        assert {table.item(r, 1).text().split(" [")[0] for r in range(table.rowCount())} <= {"Near End", "Far End"}
        # sort by FS, ascending
        analyzer.sort_by.setCurrentIndex(analyzer.sort_by.findData("fs"))
        analyzer.sort_order.setCurrentIndex(analyzer.sort_order.findData(False))
        fs = [r["fs"] for r in analyzer.rows() if r["valid"]]
        assert fs == sorted(fs)
        # a row of another combination: its joints highlighted, and «Use» puts it in the model with Undo
        row = next(r for r in range(table.rowCount()) if table.item(r, 0).text() != "1-2-3")
        combination = tuple(int(n) for n in table.item(row, 0).text().split("-"))
        table.selectRow(row)
        assert analyzer.use_button.isEnabled()
        analyzer.use_selected()
        assert window.document.project.section("joints").combination == combination
        assert not analyzer.use_button.isEnabled()  # that is the model's now
        window.do_undo()
        assert window.document.project.section("joints").combination == (1, 2, 3)


def test_the_list_is_copied_exported_and_marked_out_of_date_when_the_model_changes():
    with program() as app:
        window = five_joints(app)
        window.do_combination_analyzer()
        analyzer = window.analyzer
        analyzer.compute()
        analyzer.copy()
        lines = QGuiApplication.clipboard().text().splitlines()
        assert lines[0].split("\t")[:3] == ["Joints", "Wedge", "Factor of Safety"]
        assert len(lines) == analyzer.table.rowCount() + 1
        with folder() as where:
            path = where / "combinations.csv"
            assert analyzer.export(str(path))
            assert path.read_text(encoding="utf-8").splitlines()[0].startswith("Joints,Wedge,")
        assert not analyzer.state.isVisibleTo(analyzer)
        window.run("excavation_set", trend=30.0)
        window.changed()
        assert "Out of date" in analyzer.state.text()
