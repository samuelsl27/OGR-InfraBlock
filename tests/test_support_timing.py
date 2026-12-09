# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 009, non-functional requirement: adding or editing a pattern of 200 bolts recomputes and redraws in less than
400 ms.

The quick-start tutorial of the reference program in a window, its perimeter designer shown; a pattern round the whole
perimeter (55.8 m) at 0.279 m, 200 bolts, 5 m long, is added and then edited, each through the window as a click does
(the API, the calculation of the wedges with their bolts and the drawing of the view). As the timing tests of specs
005 to 008, after a first one that warms up what is loaded once; the best of three is taken."""

from __future__ import annotations

import time

from _gui import program, qapp
from _reference import QUICK_START_SECTION

from ogr_infrablock.core.support import layout

TIMED = ("test_adding_or_editing_a_pattern_of_200_bolts_recomputes_and_redraws_in_less_than_400_ms",)


def test_adding_or_editing_a_pattern_of_200_bolts_recomputes_and_redraws_in_less_than_400_ms():
    from test_support_window import _window

    spacing = layout.Contour(QUICK_START_SECTION).total / 200
    item = {"length": 5.0, "in_plane_spacing": spacing, "start": [264.5, 303.0], "end": [264.5, 303.0]}
    with program() as app:
        window = _window(app)
        window.actions_by_key["perimeter_designer"].trigger()
        window.run_support("support_add", kind="patterns", item=item)  # what is loaded once
        adds, edits = [], []
        for step in range(3):
            window.run("undo")
            window.refresh()
            began = time.perf_counter()
            window.run_support("support_add", kind="patterns", item=item)
            window.view.grab()
            qapp().processEvents()
            adds.append(time.perf_counter() - began)
            began = time.perf_counter()
            window.run_support("support_edit", kind="patterns", number=1,
                               item={"out_of_plane_spacing": 2.0 + 0.1 * step})
            window.view.grab()
            qapp().processEvents()
            edits.append(time.perf_counter() - began)
            window.run("undo")
        support = window.document.project.section("support")
        assert len(layout.pattern_positions(layout.Contour(QUICK_START_SECTION), support.patterns[0])) == 200
        assert min(adds) < 0.4, adds
        assert min(edits) < 0.4, edits
