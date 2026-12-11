# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 011, non-functional requirements (decision 32): on the machine of the owner (that of the tests), a picture of
the 3D view with six wedges, the excavation and 500 bolts is painted in less than 33 ms (30 a second), and the 3D view
is redrawn after a change of the model that recomputes in less than 400 ms (B2).

The quick-start tutorial of the reference program in a window, its «3D Wedge View» in front, with a pattern of bolts all
round the perimeter, drawn whole («All Bolts»). The picture: the view turned a little each time (only the cameras
change, as when it is turned with the mouse), the best of five after a first one that builds the actors. The redraw: an
arrow of the axis of the tunnel (one degree), recomputed and drawn, the best of three after a first one."""

from __future__ import annotations

import time

from _gui import program, qapp
from ogr_coreblock.ui.view3d.scene import rendering_available

TIMED = ("test_a_picture_of_the_3d_view_with_six_wedges_and_500_bolts_takes_less_than_33_ms",
         "test_the_3d_view_is_redrawn_after_a_change_that_recomputes_in_less_than_400_ms")


def _window_with_bolts(app):
    from ogr_infrablock.core.support import layout
    from test_view3d_pages import _window

    from _reference import QUICK_START_SECTION

    window = _window(app)
    spacing = layout.Contour(QUICK_START_SECTION).total / 30
    window.run("support_add", kind="patterns", item={"length": 3.0, "in_plane_spacing": spacing,
                                                     "out_of_plane_spacing": 1.6, "start": [264.5, 303.0],
                                                     "end": [264.5, 303.0]})
    window.recompute()
    window.app.set_bolt_visibility("all")
    window.set_view("wedges3d")
    qapp().processEvents()
    return window


def test_a_picture_of_the_3d_view_with_six_wedges_and_500_bolts_takes_less_than_33_ms():
    from ogr_coreblock.ui.view3d.camera import orbit

    from ogr_infrablock.gui.view3d_pages import set_camera

    if not rendering_available():
        return
    with program() as app:
        window = _window_with_bolts(app)
        widget = window.pages["wedges3d"].views[0]
        bolts = sum(len(s.starts) for s in widget.data().segments)
        assert bolts >= 500 and len([b for b in widget.data().blocks if b.key.startswith("w")]) == 6, bolts
        widget.resize(1100, 700)
        canvas = widget.canvas
        canvas.render_image(1100, 700)  # the actors, once
        times = []
        for _ in range(5):
            set_camera(canvas, "perspective", orbit(canvas.camera("perspective"), 15.0, 0.0), remember=False)
            began = time.perf_counter()
            canvas.render_image(1100, 700)
            times.append(time.perf_counter() - began)
        assert min(times) < 0.033, times


def test_the_3d_view_is_redrawn_after_a_change_that_recomputes_in_less_than_400_ms():
    with program() as app:
        window = _window_with_bolts(app)
        widget = window.pages["wedges3d"].views[0]
        trend = window.document.project.section("excavation").trend
        window.run("excavation_set", trend=trend + 1.0, plunge=0.0, compute=False)  # what is loaded once
        window.changed()
        times = []
        for step in range(3):
            began = time.perf_counter()
            window.run("excavation_set", trend=trend + 2.0 + step, plunge=0.0, compute=False)
            window.changed()
            widget.grab()
            qapp().processEvents()
            times.append(time.perf_counter() - began)
        assert window.wedges_result()[1] and min(times) < 0.4, times
