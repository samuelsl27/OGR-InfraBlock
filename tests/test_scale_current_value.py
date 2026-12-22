# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 010, decision 33 (Revision 01, R01-11, RF-9): «Scale Wedges» shows the current value in a limit not ticked
that has no value of its own; ticked, the limit is that value; the model does not change for it.

Before: every limit not ticked showed «0 m» (ticking it already gave the current value: decision 13)."""

from __future__ import annotations

from _gui import program, qapp
from _wedge_projects import quick_start


def _dialog(app):
    window = app.new_project()
    window.document.edit("Quick start", quick_start())
    window.changed()
    window.do_scale_wedges()
    qapp().processEvents()
    return window, window.scale_dialog


def test_decision33_a_limit_not_ticked_shows_the_current_value_and_ticked_keeps_it():
    with program() as app:
        window, dialog = _dialog(app)
        for key in (("trace", 0), ("persistence", 1), "volume", "weight", "apex_height"):
            row = dialog.rows[key]
            assert not row.box.isChecked() and row.current_value
            assert abs(row.value.internal_value() - row.current_value) < 1e-9, key  # it showed 0
            assert not row.value.isEnabled()
            row.box.setChecked(True)
            assert abs(row.value.internal_value() - row.current_value) < 1e-9, key
            row.box.setChecked(False)
        dialog.reject()


def test_decision33_each_wedge_shows_its_own_current_value():
    with program() as app:
        window, dialog = _dialog(app)
        numbers = [dialog.target.itemData(i) for i in range(1, dialog.target.count())]
        for number in numbers[:3]:
            dialog.choose(number)
            row = dialog.rows["volume"]
            assert abs(row.value.internal_value() - row.current_value) < 1e-9, number
        dialog.reject()


def test_decision33_applied_with_nothing_ticked_the_model_does_not_change():
    with program() as app:
        window, dialog = _dialog(app)
        before = window.document.project.section("scaling")
        steps = list(window.document.history.steps())
        dialog.apply()
        qapp().processEvents()
        assert window.document.project.section("scaling") == before
        assert window.document.history.steps() == steps


def test_decision33_a_limit_of_its_own_shows_its_own_value():
    with program() as app:
        window, dialog = _dialog(app)
        row = dialog.rows["volume"]
        row.box.setChecked(True)
        row.value.set_internal(5.0)
        dialog.apply()
        qapp().processEvents()
        row = dialog.rows["volume"]
        row.box.setChecked(False)  # unticked, it keeps its value (decision 13)
        assert row.value.internal_value() == 5.0
        dialog.reject()
