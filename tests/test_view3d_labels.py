# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 011, decisions 65 and 68, and spec 005, decision 21 (Revision 01, R01-10): the number of each wedge by its apex
in the four views, whole wedges in «Multi Perspective» and wedges that never have the colour of a joint. The apex is
checked against its definition, the point where the planes of the three joints meet; the colour difference, against the
data of Sharma, Wu and Dalal (2005). Since OGR-CoreBlock ``v0.1.26`` (decision 75) the numbers are placed and drawn by its
3D view, by the point this program gives; these tests measure the same as with the local copy."""

from __future__ import annotations

import itertools

import numpy as np
from _gui import program, qapp
from ogr_coreblock.ui.view3d.camera import orbit, project
from ogr_coreblock.ui.view3d.mesh import LABEL_REACH as REACH
from ogr_coreblock.ui.view3d.mesh import place_by_points
from PySide6.QtCore import QRectF
from PySide6.QtGui import QFontMetricsF
from test_view3d_pages import _widget, _window

from ogr_infrablock.gui.view3d_pages import set_camera

PANELS = ("plan", "perspective", "front", "side")


def panel_labels(widget, panel: str) -> list:
    return widget.canvas.point_labels(panel)


def _covered(box: QRectF, others) -> float:
    """How much of ``box`` the ``others`` cover, px²."""

    parts = [box.intersected(other) for other in others]
    return sum(p.width() * p.height() for p in parts if not p.isEmpty())


def place(anchors, sizes, area: QRectF, furniture=()) -> list[QRectF]:
    return [QRectF(*box) for box in place_by_points(anchors, sizes, area.getRect(), [f.getRect() for f in furniture])]


def _meeting_point(wedge) -> np.ndarray:
    """The point where the three planes of the joint faces of ``wedge`` meet."""

    normals, offsets = [], []
    for number in sorted({j for j in wedge.face_joints if j}):
        face = next(f for f, j, k in zip(wedge.faces, wedge.face_joints, wedge.face_kinds) if k == "joint" and j == number)
        p = wedge.vertices[list(face)]
        area = np.cross(p, np.roll(p, -1, axis=0)).sum(axis=0)
        normals.append(area / np.linalg.norm(area))
        offsets.append(normals[-1] @ p[0])
    return np.linalg.solve(np.array(normals), np.array(offsets))


def _pixel(widget, panel: str, point) -> np.ndarray:
    canvas = widget.canvas
    rect = next(r for k, _v, r in canvas.panels() if k == panel)
    return project(canvas.camera(panel), np.asarray(point)[None], rect.width(), rect.height())[0][0]


def test_decision65_the_apex_of_each_wedge_is_where_its_three_joints_meet_and_a_cut_one_takes_the_nearest_corner():
    with program() as app:
        window = _window(app)
        scene = window.scene()
        assert len(scene.wedges) >= 6
        for wedge in scene.wedges:
            if wedge.drawable:
                assert np.allclose(wedge.apex, _meeting_point(wedge), atol=1e-6), wedge.number
        window.run("surface_set", kind="truncation", vertices=[[260.0, 322.0], [282.0, 322.0]], closed=False)
        window.recompute()
        roof = window.scene().wedge(8)
        height = window.scene().frame[1]
        assert "clip" in roof.face_kinds and abs(roof.apex @ height - 322.0) < 1e-6  # on the cut
        gone = _meeting_point(roof)
        assert np.isclose(np.linalg.norm(roof.apex - gone), np.linalg.norm(roof.vertices - gone, axis=1).min())


def test_decision65_each_number_is_within_20_px_of_the_apex_of_its_wedge_in_the_four_views_and_covers_no_other():
    with program() as app:
        window = _window(app)
        widget = _widget(window)
        scene = window.scene()
        numbers = {str(w.number) for w in scene.wedges if w.drawable}
        for size in ((1366, 768), (1920, 1009)):
            window.resize(*size)
            qapp().processEvents()
            for panel in PANELS:
                drawn = panel_labels(widget, panel)
                assert {text for _k, text, _b, _h in drawn} == numbers, panel  # none left out
                for _key, text, box, _behind in drawn:
                    x, y = _pixel(widget, panel, scene.wedge(int(text)).apex)
                    assert np.hypot(box.center().x() - x, box.center().y() - y) < REACH, (panel, text)
                for (_a, _b, one, _c), (_d, _e, two, _f) in itertools.combinations(drawn, 2):
                    assert _covered(one, [two]) == 0.0, panel


def test_decision65_in_the_front_the_numbers_are_outside_the_opening_as_the_reference_program_puts_them():
    # its captures of this tutorial: the roof [8] at the top, the floor [1] at the bottom, [6] and [3] at the sides
    with program() as app:
        window = _window(app, end_wedges=False)
        widget = _widget(window)
        boxes = {text: box.center() for _k, text, box, _b in panel_labels(widget, "front")}
        assert boxes["8"].y() < min(boxes[n].y() for n in "136") and boxes["1"].y() > max(boxes[n].y() for n in "368")
        assert boxes["6"].x() < min(boxes[n].x() for n in "138") and boxes["3"].x() > max(boxes[n].x() for n in "168")


def test_decision65_the_number_goes_with_its_wedge_when_separated_scaled_hidden_or_zoomed_out_of_the_panel():
    from ogr_coreblock.ui.view3d.camera import zoom

    with program() as app:
        window = _window(app)
        widget = _widget(window)
        window.set_separation(0.4)
        canvas = widget.canvas
        moved = window.scene().wedge(8).apex + canvas.offsets()[canvas.mesh.index("w8")]
        box = next(b for _k, text, b, _h in panel_labels(widget, "front") if text == "8")
        x, y = _pixel(widget, "front", moved)
        assert np.hypot(box.center().x() - x, box.center().y() - y) < REACH
        window.set_separation(0.0)
        window.set_wedge_visibility("end")
        assert {text for _k, text, _b, _h in panel_labels(widget, "side")} == {"9", "10"}
        window.set_wedge_visibility("all")
        set_camera(canvas, "front", zoom(canvas.camera("front"), 40.0))
        assert len(panel_labels(widget, "front")) < 6  # an apex out of the panel has no number in it


def test_decision65_a_number_whose_apex_is_behind_another_wedge_says_so():
    with program() as app:
        window = _window(app, end_wedges=False)
        widget = _widget(window)
        side = {text: behind for _k, text, _b, behind in panel_labels(widget, "side")}
        # looking across the tunnel one of the two side walls is behind the other, or in full view: check with the ray
        scene, canvas = window.scene(), widget.canvas
        towards = canvas.camera("side").direction
        near, far = sorted((3, 6), key=lambda n: scene.wedge(n).apex @ towards)
        assert side[str(near)] is False
        window.view_state.wedges, window.view_state.chosen = "chosen", {far}
        window.refresh()
        assert [behind for _k, _t, _b, behind in panel_labels(widget, "side")] == [False]


def test_decision65_ten_numbers_at_one_point_are_all_placed_and_the_cube_is_left_free():
    area = QRectF(0.0, 0.0, 400.0, 300.0)
    size, up = (14.0, 14.0), np.array([0.0, -1.0])
    several = place([(np.array([200.0, 150.0]), up)] * 3, [size] * 3, area)
    assert all(_covered(a, [b]) == 0.0 for a, b in itertools.combinations(several, 2))
    ten = place([(np.array([200.0, 150.0]), up)] * 10, [size] * 10, area)
    assert len(ten) == 10 and all(area.contains(box) for box in ten)
    cube = QRectF(190.0, 100.0, 40.0, 48.0)  # just over the anchor
    (box,) = place([(np.array([200.0, 150.0]), up)], [size], area, [cube])
    assert _covered(box, [cube]) == 0.0
    (box,) = place([(np.array([200.0, 299.0]), -up)], [size], area)  # at the edge: inside the panel
    assert area.contains(box)


def test_decision65_the_number_is_painted_where_it_is_placed_with_a_halo():
    from ogr_coreblock.ui.view3d.scene import rendering_available

    if not rendering_available():
        return
    from ogr_ui.themes import theme_color
    from PySide6.QtGui import QColor

    with program() as app:
        window = _window(app, end_wedges=False)
        widget = _widget(window)
        canvas = widget.canvas
        with_numbers = canvas.render_image(canvas.width(), canvas.height())
        names, canvas._names = canvas._names, ("",) * len(canvas._names)
        without = canvas.render_image(canvas.width(), canvas.height())
        canvas._names = names
        rect = next(r for k, _v, r in canvas.panels() if k == "perspective")
        ink = QColor(theme_color("ink"))
        for _key, text, box, _behind in panel_labels(widget, "perspective"):
            box = box.translated(rect.topLeft()).toRect()
            spots = [(x, y) for x in range(box.left(), box.right() + 1) for y in range(box.top(), box.bottom() + 1)]
            changed = [with_numbers.pixelColor(x, y) for x, y in spots
                       if with_numbers.pixel(x, y) != without.pixel(x, y)]
            assert changed and min(abs(c.lightness() - ink.lightness()) for c in changed) < 60, text


def test_decision75_with_contours_the_faces_of_a_wedge_do_not_hide_its_own_apex_and_no_number_is_lost():
    with program() as app:
        window = _window(app)
        window.run("stress_set", use=True)
        window.recompute()
        widget = _widget(window)
        before = {panel: {(text, behind) for _k, text, _b, behind in panel_labels(widget, panel)} for panel in PANELS}
        window.set_contour("normal_stress")
        qapp().processEvents()
        points = {b.key: b.label_point for b in widget.data().blocks}
        assert {"w8", "c8"} <= set(points) and all(np.array_equal(points["w" + k[1:]], points[k]) for k in points)
        for panel in PANELS:  # the wedge is drawn in two pieces, and its apex is seen or hidden as when it was one
            assert {(text, behind) for _k, text, _b, behind in panel_labels(widget, panel)} == before[panel], panel


def test_decision65_the_metrics_of_a_scaled_number_keep_it_near():
    with program() as app:
        window = _window(app)
        window.run("scaling_set", target=3, limits={"volume": {"on": True, "value": 10.0}})
        window.recompute()
        widget = _widget(window)
        texts = [text for _k, text, _b, _h in panel_labels(widget, "plan")]
        assert "3s" in texts and QFontMetricsF(widget.canvas.font()).horizontalAdvance("3s") > 0.0


# ------------------------------------------------------------ «Multi Perspective» (decision 68, RF-5)


def test_decision68_each_wedge_is_whole_in_its_view_of_multi_perspective_also_turned_and_at_another_size():
    with program() as app:
        window = _window(app)
        for size in ((1920, 1009), (1366, 768)):
            window.resize(*size)
            window.set_view("multi")
            for _ in range(3):
                qapp().processEvents()
            page, scene = window.pages["multi"], window.scene()
            assert len(page.views) == 6
            for dx, dy in ((0.0, 0.0), (150.0, 0.0), (225.0, 60.0), (450.0, -60.0)):
                set_camera(page.views[0].canvas, "single", orbit(page.views[0].canvas.camera("single"), dx, dy))
                for number, view in zip(page.numbers, page.views):
                    canvas = view.canvas
                    (_k, _v, rect), = canvas.panels()
                    xy, _z = project(canvas.camera("single"), scene.wedge(number).vertices, rect.width(), rect.height())
                    assert (xy >= 0.0).all() and (xy <= [rect.width(), rect.height()]).all(), (size, dx, number)


# ------------------------------------------------------------ the colours (spec 005, decision 21)


def _lab(colour: str) -> np.ndarray:
    rgb = np.array([int(colour[i:i + 2], 16) / 255.0 for i in (1, 3, 5)])
    linear = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    xyz = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750],
                    [0.0193339, 0.1191920, 0.9503041]]) @ linear / [0.95047, 1.0, 1.08883]
    f = np.where(xyz > 216 / 24389, np.cbrt(xyz), (24389 / 27 * xyz + 16) / 116)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


def _ciede2000(one, two) -> float:
    """Sharma, Wu and Dalal (2005), «The CIEDE2000 color-difference formula», Color Res. Appl. 30(1), eqs. 2 to 22."""

    (l1, a1, b1), (l2, a2, b2) = one, two
    mean = (np.hypot(a1, b1) + np.hypot(a2, b2)) / 2
    g = 0.5 * (1 - np.sqrt(mean**7 / (mean**7 + 25.0**7)))
    a1, a2 = (1 + g) * a1, (1 + g) * a2
    c1, c2 = np.hypot(a1, b1), np.hypot(a2, b2)
    h1, h2 = np.degrees(np.arctan2(b1, a1)) % 360, np.degrees(np.arctan2(b2, a2)) % 360
    dh = (h2 - h1 + 180) % 360 - 180 if c1 * c2 else 0.0
    dl, dc, dhh = l2 - l1, c2 - c1, 2 * np.sqrt(c1 * c2) * np.sin(np.radians(dh) / 2)
    lm, cm = (l1 + l2) / 2, (c1 + c2) / 2
    total = h1 + h2
    hm = total if not c1 * c2 else total / 2 if abs(h1 - h2) <= 180 else \
        (total + 360) / 2 if total < 360 else (total - 360) / 2
    t = (1 - 0.17 * np.cos(np.radians(hm - 30)) + 0.24 * np.cos(np.radians(2 * hm))
         + 0.32 * np.cos(np.radians(3 * hm + 6)) - 0.20 * np.cos(np.radians(4 * hm - 63)))
    sl = 1 + 0.015 * (lm - 50) ** 2 / np.sqrt(20 + (lm - 50) ** 2)
    sc, sh = 1 + 0.045 * cm, 1 + 0.015 * cm * t
    rt = -2 * np.sqrt(cm**7 / (cm**7 + 25.0**7)) * np.sin(np.radians(60 * np.exp(-(((hm - 275) / 25) ** 2))))
    return float(np.sqrt((dl / sl) ** 2 + (dc / sc) ** 2 + (dhh / sh) ** 2 + rt * dc / sc * dhh / sh))


def test_the_colour_difference_of_these_tests_gives_the_published_values():
    # pairs 1, 7, 17 and 25 of the table 1 of Sharma, Wu and Dalal (2005)
    for one, two, expected in (((50.0, 2.6772, -79.7751), (50.0, 0.0, -82.7485), 2.0425),
                               ((50.0, 0.0, 0.0), (50.0, -1.0, 2.0), 2.3669),
                               ((50.0, 2.5, 0.0), (73.0, 25.0, -18.0), 27.1492),
                               ((60.2574, -34.0099, 36.2677), (60.4626, -34.1751, 39.4387), 1.2644)):
        assert abs(_ciede2000(one, two) - expected) < 1e-4


def test_decision21_no_wedge_has_a_colour_like_that_of_a_joint_or_of_another_wedge():
    from ogr_infrablock.gui.joint_values import joint_colour
    from ogr_infrablock.gui.view3d_pages import CLIP_GREY
    from ogr_infrablock.gui.wedge_colours import WEDGE_COLOURS

    wedges = [_lab(c) for c in WEDGE_COLOURS]
    joints = [_lab(joint_colour(n)) for n in range(1, 9)]  # the ninth joint has the colour of the first
    assert len(wedges) == 10 and joint_colour(9) == joint_colour(1)
    assert min(_ciede2000(w, j) for w in wedges for j in joints) >= 13.0
    assert min(_ciede2000(a, b) for a, b in itertools.combinations(wedges, 2)) >= 13.0
    assert min(_ciede2000(w, _lab(CLIP_GREY)) for w in wedges) >= 13.0  # nor of a cut face
    pairs = [(n, 9 - n) for n in range(1, 5)] + [(9, 10)] + [(n, n + 1) for n in range(1, 10)]
    assert min(_ciede2000(wedges[a - 1], wedges[b - 1]) for a, b in pairs) >= 30.0


def test_decision21_the_outline_of_a_wedge_in_a_designer_has_3_to_1_against_the_canvas_of_each_theme():
    from ogr_ui.themes import theme_color

    from ogr_infrablock.gui.wedge_colours import WEDGE_COLOURS, contrast, shown_colour

    with program() as app:
        for theme in ("light", "dark"):
            app.change_theme(theme)
            window = _window(app)
            window.set_view("perimeter")
            qapp().processEvents()
            image = window.view.grab().toImage()
            painted = {image.pixelColor(x, y).name() for x in range(image.width()) for y in range(image.height())}
            for number in (1, 3, 6, 8):
                colour = shown_colour(WEDGE_COLOURS[number - 1])
                assert contrast(colour, theme_color("canvas_bg")) >= 2.99 and colour in painted, (theme, number)
