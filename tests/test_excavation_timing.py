# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 003, non-functional requirement: one step of the arrow of the panel of the axis puts the change in
the project, recomputes and redraws in less than 400 ms without field stresses (B2; the wedges, which
spec 005 brings, are measured there).

A timing test of the runner of OGR-CoreBlock: it runs at the end and on its own. One step first warms up
what is loaded once; the step measured is the next one, as the user makes it (the arrow key of the box,
the API, the recalculation of the window, the redrawing of the view and of the panel)."""

from __future__ import annotations

import time

from _gui import program, qapp
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest

TIMED = ("test_one_step_of_the_arrow_of_the_axis_takes_less_than_400_ms",)
LIMIT_S = 0.4


def test_one_step_of_the_arrow_of_the_axis_takes_less_than_400_ms():
    with program() as app:
        window = app.new_project()
        window.resize(1366, 768)
        window.show()
        qapp().processEvents()
        box = window.axis_panel.trend
        box.setFocus()

        def step() -> float:
            began = time.perf_counter()
            QTest.keyClick(box, Qt.Key.Key_Up)
            window.view.repaint()  # painted now, not when the event loop gets to it
            window.axis_panel.repaint()
            return time.perf_counter() - began

        step()
        seconds = step()
        assert window.document.project.section("excavation").trend == 2.0
        assert seconds < LIMIT_S, f"one step of the axis took {seconds * 1000:.0f} ms"
