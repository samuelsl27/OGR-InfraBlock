# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 002, non-functional requirement: moving a vertex of a section of 400 vertices puts the change
in the project and redraws the view in less than 400 ms (B2). The wedges are measured by spec 005
(``test_wedges_timing.py``): here Auto Compute is off, so the move is the section's alone.

A timing test of the runner of OGR-CoreBlock: it runs at the end and on its own. One move first warms
up what is loaded once (NumPy, the fonts); the move measured is the next one, through the window as a
user makes it (the API, the recalculation of the window, the redrawing of the view)."""

from __future__ import annotations

import math
import time

from _gui import program, qapp

TIMED = ("test_moving_a_vertex_of_a_section_of_400_vertices_takes_less_than_400_ms",)
LIMIT_S = 0.4


def test_moving_a_vertex_of_a_section_of_400_vertices_takes_less_than_400_ms():
    n = 400
    vertices = [[5.0 * math.cos(2 * math.pi * k / n), 5.0 * math.sin(2 * math.pi * k / n)] for k in range(n)]
    with program() as app:
        app.set_auto_compute(False)
        window = app.new_project()
        window.resize(1366, 768)
        qapp().processEvents()
        assert window.run("section_set", vertices=vertices) is not None
        window.changed()

        def move(dx: float) -> float:
            began = time.perf_counter()
            assert window.run("section_move_vertices", vertices=[200], dx=dx, dy=0.0, compute=False) is not None
            window.changed()
            window.view.repaint()  # painted now, not when the event loop gets to it
            return time.perf_counter() - began

        move(-0.05)
        seconds = move(0.05)
        assert window.document.project.section("section").count == n
        assert seconds < LIMIT_S, f"moving a vertex took {seconds * 1000:.0f} ms"
