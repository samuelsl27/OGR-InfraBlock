# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 011: the 3D views in the window, off screen (RF-2, RF-6 to RF-14, RF-16, RF-17), with the quick-start
tutorial of the reference program put through the API."""

from __future__ import annotations

import math

import numpy as np
from _gui import menu_tree, program, qapp
from _reference import QUICK_START_SECTION
from ogr_coreblock.ui.view3d.scene import rendering_available

from ogr_infrablock.gui.view3d_pages import block_key


def _window(app, end_wedges: bool = True):
    window = app.new_project()
    window.resize(1366, 768)
    window.run("section_set", vertices=[list(v) for v in QUICK_START_SECTION])
    window.run("excavation_set", trend=45.0, plunge=0.0)
    window.run("joints_set", joints=[{"dip": 60.0, "dip_direction": 30.0, "property": "rough"},
                                     {"dip": 60.0, "dip_direction": 150.0, "property": "smooth"},
                                     {"dip": 60.0, "dip_direction": 270.0, "property": "smooth"}],
               properties=[{"key": "rough", "name": "Rough", "model": "mohr_coulomb",
                            "parameters": {"mohr_coulomb": [10.0, 35.0, 0.0]}},
                           {"key": "smooth", "name": "Smooth", "model": "mohr_coulomb",
                            "parameters": {"mohr_coulomb": [0.0, 20.0, 0.0]}}])
    if not end_wedges:
        window.run("settings_set", end_wedges=False)
    window.recompute()
    qapp().processEvents()
    return window


def _widget(window, key="wedges3d", index=0):
    window.set_view(key)
    qapp().processEvents()
    return window.pages[key].views[index]


def _blocks(widget) -> dict:
    return {b.key: b for b in widget.data().blocks}


# ------------------------------------------------------------ T5: «3D Wedge View» (RF-2, RF-6, RF-9)


def test_rf6_the_3d_view_draws_the_excavation_and_each_wedge_in_its_colour_with_its_number():
    from ogr_infrablock.gui.wedge_colours import wedge_colour

    with program() as app:
        window = _window(app)
        widget = _widget(window)
        data = widget.data()
        assert widget.options().layout == "quad"
        assert [s.key for s in data.surfaces] == ["excavation"] and data.surfaces[0].opacity == 0.25
        blocks = _blocks(widget)
        assert sorted(blocks) == sorted(block_key(n) for n in (1, 3, 6, 8, 9, 10))
        for key, block in blocks.items():
            number = int(key[1:])
            assert block.name == str(number) and block.colour == wedge_colour(number)
            assert set(block.face_colours) == {wedge_colour(number)}  # RF-9: joint colours off by default
            assert block.draggable and block.direction is not None
        assert np.allclose(blocks["w8"].direction, [0.0, 0.0, -1.0])
        assert data.title == "" and math.isclose(data.front_trend, 45.0)


def test_rf9_the_joint_faces_take_the_colours_of_their_joints_and_the_cut_faces_are_grey():
    from ogr_infrablock.gui.joint_values import joint_colour
    from ogr_infrablock.gui.view3d_pages import CLIP_GREY

    with program() as app:
        window = _window(app)
        window.run("display_set", joint_colours=True)
        window.run("surface_set", kind="truncation", vertices=[[260.0, 322.0], [282.0, 322.0]], closed=False)
        window.recompute()
        widget = _widget(window)
        scene = window.scene()
        roof = scene.wedge(8)
        block = _blocks(widget)["w8"]
        for colour, kind, joint in zip(block.face_colours, roof.face_kinds, roof.face_joints):
            expected = {"joint": joint_colour(joint) if joint else None, "clip": CLIP_GREY}.get(kind)
            assert colour == (expected or block.colour), (kind, joint)
        assert "clip" in roof.face_kinds


def test_rf6_a_wedge_a_filter_excludes_is_grey_and_a_scaled_one_says_s():
    from ogr_ui.themes import theme_color

    with program() as app:
        window = _window(app)
        window.run("filter_set", modes_on=True, modes={"falling": False})
        window.run("scaling_set", target=3, limits={"volume": {"on": True, "value": 10.0}})
        window.recompute()
        blocks = _blocks(_widget(window))
        assert blocks["w8"].colour == theme_color("separator")
        assert blocks["w3"].name == "3s"


def test_the_3d_view_without_a_section_or_a_result_says_why_and_a_shaft_says_its_plan_is_the_section():
    with program() as app:
        window = _window(app)
        app.set_auto_compute(False)
        window.run("excavation_set", trend=50.0, plunge=0.0)
        window.refresh()
        widget = _widget(window)
        assert widget.data().blocks == () and "not computed" in widget.data().title
        window.recompute()
        window.run("settings_set", mode="shaft")
        window.recompute()
        window.refresh()
        # decision 64 (R01-28, RF-7): its plan says it, not a text over the north arrow
        assert widget.data().title == "" and widget.data().panel_names["plan"] == "Plan: section of the shaft"
        window.run("section_delete")
        window.refresh()
        assert widget.data().surfaces == () and widget.data().title == "Draw the opening section"


def test_rf6_redrawing_after_a_change_of_colour_keeps_the_cameras_and_a_new_geometry_frames_again():
    from ogr_infrablock.gui.view3d_pages import set_camera

    with program() as app:
        window = _window(app)
        widget = _widget(window)
        canvas = widget.canvas
        camera = canvas.camera("perspective").copy()
        camera.distance *= 3.0
        set_camera(canvas, "perspective", camera)
        window.run("display_set", excavation_colour="#336699")
        window.refresh()
        assert math.isclose(canvas.camera("perspective").distance, camera.distance)
        window.run("excavation_set", trend=60.0, plunge=0.0)
        window.recompute()
        assert not math.isclose(canvas.camera("perspective").distance, camera.distance)


def test_change_rf13_editing_a_bolt_keeps_the_cameras_and_the_cameras_are_set_through_the_view():
    """Change of 2026-12-11, decision 41: the view frames again only when what it frames changes; a camera is set with
    the public ``set_camera`` of OGR-CoreBlock (remembered for «Previous View»)."""

    from _reference import SUPPORT_TUTORIAL_POINTS

    from ogr_infrablock.gui.view3d_pages import set_camera

    start, _ = SUPPORT_TUTORIAL_POINTS
    with program() as app:
        window = _window(app)
        widget = _widget(window)
        canvas = widget.canvas
        before = canvas.camera("perspective").copy()
        camera = before.copy()
        camera.distance *= 3.0
        set_camera(canvas, "perspective", camera)
        assert math.isclose(canvas.camera("perspective").distance, camera.distance)
        assert canvas.camera("perspective") is not camera  # the view keeps its own copy
        window.run("support_add", kind="spot_bolts", item={"point": list(start), "length": 4.0})
        window.recompute()
        assert any(b.key[0] == "spot" for b in window.scene().bolts)
        assert math.isclose(canvas.camera("perspective").distance, camera.distance)
        remembered = canvas.history("perspective").pop()  # the camera before the one set is kept for «Previous View»
        assert remembered is not None and math.isclose(remembered.distance, before.distance)


def test_rf2_the_panels_are_named_plan_perspective_front_and_side_in_both_languages():
    from ogr_coreblock.ui.view3d.overlay import panel_name
    from ogr_ui.i18n import set_language

    with program() as app:
        _window(app)
        assert [panel_name(v) for v in ("plan", "perspective", "front", "side")] == \
            ["Plan", "Perspective", "Front", "Side"]
        set_language("es")
        assert [panel_name(v) for v in ("plan", "perspective", "front", "side")] == \
            ["Planta", "Perspectiva", "Alzado", "Perfil"]


def test_the_3d_view_paints_where_there_is_opengl():
    if not rendering_available():
        return
    with program() as app:
        window = _window(app)
        widget = _widget(window)
        widget.resize(800, 600)
        image = widget.canvas.render_image(400, 300)
        assert not image.isNull() and image.width() == 400


# ------------------------------------------------------------ T6: the panel of the view (RF-7, RF-12 to RF-14)


def test_rf12_the_wedges_shown_follow_the_panel():
    with program() as app:
        window = _window(app)
        widget = _widget(window)
        panel = window.view_panel
        assert panel.pages.currentWidget() is panel.options

        def hidden():
            return {k for k in widget.options().hidden if k.startswith("w")}

        assert hidden() == set()
        for mode, expected in (("perimeter", {"w9", "w10"}), ("end", {"w1", "w3", "w6", "w8"}),
                               ("below_design", {"w1", "w3"}),  # FS 1.059 and stable: not below a design FS of 1.1
                               ("none", {"w1", "w3", "w6", "w8", "w9", "w10"})):
            if mode == "below_design":
                window.run("settings_set", design_fs=1.0)
                window.recompute()
            panel.wedges.setCurrentIndex(panel.wedges.findData(mode))
            panel.wedges.activated.emit(panel.wedges.currentIndex())
            if mode != "below_design":
                assert hidden() == expected, mode
            else:
                assert hidden() == {"w1", "w3"}, hidden()
        assert window.actions_by_key["show_all_wedges"].isEnabled()
        window.actions_by_key["show_all_wedges"].trigger()
        assert hidden() == set() and not window.actions_by_key["show_all_wedges"].isEnabled()
        # a wedge hidden from its menu: «chosen», the others still shown, and its box in the panel unticked
        window.hide_wedge(8)
        assert window.view_state.wedges == "chosen" and hidden() == {"w8"}
        window.choose_wedge(8, True)
        assert hidden() == set()


def test_rf13_the_bolts_drawn_follow_their_visibility_and_those_that_act_go_with_their_wedge():
    from _reference import SUPPORT_TUTORIAL_POINTS

    start, end = SUPPORT_TUTORIAL_POINTS
    with program() as app:
        window = _window(app)
        window.run("support_add", kind="patterns", item={"start": list(start), "end": list(end), "length": 5.0,
                                                         "in_plane_spacing": 1.5, "out_of_plane_spacing": 2.5})
        window.recompute()
        widget = _widget(window)

        def layers():
            return {s.key: s for s in widget.data().segments}

        tied = {k: s for k, s in layers().items() if k != "bolts"}
        assert tied and all(s.block == "w" + k[5:] for k, s in tied.items()) and "bolts" not in layers()
        window.app.set_bolt_visibility("all")
        assert "bolts" in layers() and len(layers()["bolts"].starts) > 0
        window.app.set_bolt_visibility("none")
        assert layers() == {}
        window.app.set_bolt_visibility("crossing")
        failures = {b.failure for b in window.scene().bolts if b.wedge is not None}
        failure = sorted(failures)[0]
        window.set_bolt_failure(failure)
        shown = sum(len(s.starts) for s in layers().values())
        assert shown == sum(1 for b in window.scene().bolts if b.wedge is not None and b.failure == failure)
        window.set_bolt_failure("compression" if failure != "compression" else "shear")
        assert layers() == {}


def test_change_rf18_a_bolt_in_3d_has_its_data_tip_as_the_mode_says_and_can_be_chosen():
    """Change of 2026-12-11, decision 45: the tip of a bolt in 3D is that of the designers and, on «Max», the wedge it
    acts on and its mode of failure; with «None», no tips. Decision 43: the bolts can be chosen."""

    from _reference import SUPPORT_TUTORIAL_POINTS
    from ogr_ui.data_tip_mode import DataTipMode

    from ogr_infrablock.gui.bolt_info import FAILURE_TEXTS
    from ogr_infrablock.gui.wedge_fields import wedge_title

    start, end = SUPPORT_TUTORIAL_POINTS
    with program() as app:
        window = _window(app)
        window.run("support_add", kind="patterns", item={"start": list(start), "end": list(end), "length": 5.0,
                                                         "in_plane_spacing": 1.5, "out_of_plane_spacing": 2.5})
        window.recompute()
        widget = _widget(window)

        def tied():
            key, layer = next((s.key, s) for s in widget.data().segments if s.key.startswith("bolts"))
            return layer, widget.bolt_layers[key]

        layer, bolts = tied()
        assert layer.pickable and len(layer.tips) == len(bolts) == len(layer.starts)
        bolt = bolts[0]
        lines = layer.tips[0].splitlines()
        assert lines[0] == "Bolt: Bolt Property 1" and lines[1] == "Length: 5.000 m" and lines[2].startswith("Spacing: ")
        wedge = wedge_title(window.scene().wedge(bolt.wedge).data)
        assert lines[3] == f"Acting on {wedge} · failure: {FAILURE_TEXTS[bolt.failure]}"
        app.set_data_tip_mode(DataTipMode.MINIMUM)
        assert tied()[0].tips[0] == "Bolt: Bolt Property 1"
        app.set_data_tip_mode(DataTipMode.NONE)
        assert tied()[0].tips is None
        app.set_data_tip_mode(DataTipMode.MAXIMUM)


def test_rf14_the_slider_separates_the_wedges_and_the_roof_wedge_falls_straight_down():
    from PySide6.QtCore import QPoint, QPointF, Qt
    from PySide6.QtGui import QWheelEvent

    with program() as app:
        window = _window(app)
        widget = _widget(window)
        panel = window.view_panel
        panel.slider.setValue(100)
        assert widget.options().separation == 1.0
        canvas = widget.canvas
        offsets = canvas.offsets()
        roof = canvas.mesh.keys.index("w8")
        # the requirement of validation: the roof wedge [8] of the quick-start tutorial, separated to the most, moves
        # the diagonal of the wedges along its direction of sliding 0/90, straight down
        assert np.allclose(offsets[roof], canvas.mesh.diagonal() * np.array([0.0, 0.0, -1.0]), atol=1e-9)
        window.actions_by_key["reset_translation"].trigger()
        assert widget.options().separation == 0.0 and panel.slider.value() == 0
        # Shift and the wheel back: 10 % out; Ctrl and the wheel forward: 1 % in
        for modifier, delta, expected in ((Qt.KeyboardModifier.ShiftModifier, -120, 0.10),
                                          (Qt.KeyboardModifier.ControlModifier, 120, 0.09)):
            event = QWheelEvent(QPointF(50, 50), QPointF(50, 50), QPoint(0, 0), QPoint(0, delta),
                                Qt.MouseButton.NoButton, modifier, Qt.ScrollPhase.NoScrollPhase, False)
            qapp().sendEvent(canvas, event)
            assert math.isclose(widget.options().separation, expected), modifier
        assert panel.slider.value() == 9


def test_rf7_the_commands_of_the_3d_view_are_in_view_and_grey_elsewhere():
    from ogr_coreblock.ui.view3d.camera import view_direction

    with program() as app:
        window = _window(app)
        assert not window.actions_by_key["north_up"].isEnabled()
        assert "3D view" in window.actions_by_key["north_up"].statusTip()
        widget = _widget(window)
        assert window.actions_by_key["four_views"].isChecked()
        window.actions_by_key["north_up"].trigger()
        camera = widget.canvas.camera("perspective")
        direction, _up = view_direction("perspective", -30.0)
        assert np.allclose(camera.direction, direction) and camera.direction[1] > 0.8  # it looks North
        window.actions_by_key["reset_rotation"].trigger()
        direction, _up = view_direction("perspective", 45.0)
        assert np.allclose(widget.canvas.camera("perspective").direction, direction)
        # one panel alone: «Previous View» goes back on it (in the four, on the panel last used: OGR-CoreBlock)
        window.actions_by_key["view_perspective"].trigger()
        window.actions_by_key["north_up"].trigger()
        window.actions_by_key["reset_rotation"].trigger()
        window.actions_by_key["previous_view"].trigger()
        assert np.allclose(widget.canvas.camera("single").direction, view_direction("perspective", -30.0)[0])
        window.actions_by_key["view_plan"].trigger()
        assert widget.options().layout == "single" and widget.options().view == "plan"
        assert not window.actions_by_key["four_views"].isChecked()
        window.actions_by_key["four_views"].trigger()
        assert widget.options().layout == "quad"


def test_rf12_the_menu_of_a_wedge_scales_it_and_hides_it():
    from PySide6.QtWidgets import QMenu

    with program() as app:
        window = _window(app)
        _widget(window)
        menu = QMenu()
        window.fill_view_menu(menu, 8)
        texts = [a.text() for a in menu.actions()]
        assert "Scale Wedge Roof [8]..." in texts and "Hide Wedge Roof [8]" in texts and "Show All Wedges" in texts
        next(a for a in menu.actions() if a.text() == "Scale Wedge Roof [8]...").trigger()
        assert window.scale_dialog.target.currentData() == 8
        window.scale_dialog.close()


# ------------------------------------------------------------ T7: the coordinates of the cursor (RF-8)


def test_rf8_the_cursor_gives_its_local_coordinates_in_the_plan_the_front_and_the_side():
    from PySide6.QtCore import QPointF

    from ogr_infrablock.gui.view3d_input import coordinates_text

    with program() as app:
        window = _window(app)
        widget = _widget(window)
        canvas = widget.canvas
        canvas.resize(800, 600)
        frame = window.scene().frame
        for view, axes in (("plan", "XZ"), ("front", "XY"), ("side", "ZY")):
            widget.show_view(view)
            camera = canvas.camera("single")
            centre = QPointF(canvas.width() / 2.0, canvas.height() / 2.0)
            text = coordinates_text(window, canvas, centre)
            local = frame @ camera.focal
            expected = [local["XYZ".index(a)] for a in axes]
            assert text.startswith(f"{axes[0]}: ") and f"   {axes[1]}: " in text and text.endswith(" m"), text
            values = [float(part.split(": ")[1].split()[0]) for part in text.split("   ")]
            assert np.allclose(values, expected, atol=1e-3), (view, values, expected)
            # one pixel to the right: one pixel of the scale more along the first axis (or less, as it looks)
            moved = coordinates_text(window, canvas, centre + QPointF(1.0, 0.0))
            step = abs(float(moved.split("   ")[0].split(": ")[1]) - values[0])
            assert abs(step - camera.scale / (canvas.height() / 2.0)) <= 1.5e-3, view  # three decimals written
        widget.show_view("perspective")
        assert coordinates_text(window, canvas, QPointF(400, 300)) == ""  # as the reference: none in perspective


# ------------------------------------------------------------ T7: the data tips (RF-18)


def test_rf18_the_data_tip_of_a_wedge_says_as_much_as_the_mode():
    from ogr_ui.data_tip_mode import DataTipMode

    with program() as app:
        window = _window(app)
        widget = _widget(window)
        tip = _blocks(widget)["w8"].tip
        assert tip.startswith("Roof [8]  ·  FS 0.000") and "Wedge Weight:" in tip
        window.actions_by_key["data_tips_min"].trigger()
        assert app.data_tip_mode() is DataTipMode.MINIMUM and window.actions_by_key["data_tips_min"].isChecked()
        assert _blocks(widget)["w8"].tip == "Roof [8]  ·  FS 0.000"
        window.actions_by_key["data_tips_none"].trigger()
        assert _blocks(widget)["w8"].tip == ""


def test_rf18_the_data_tips_of_the_section_and_of_a_designer():
    from ogr_infrablock.gui.data_tips import section_tip

    with program() as app:
        window = _window(app)
        window.view.resize(800, 600)
        window.view.fit()
        x, y = window.view.section[2]
        assert section_tip(window, x, y) == "Vertex 3: X +273.000, Y +306.000 m"
        assert section_tip(window, x + 1.0, y + 1.0) == ""
        window.set_view("perimeter")
        roof = next(w for w in window.wedges_result()[0]["wedges"] if w["number"] == 8)
        apex = roof["apex"]
        assert section_tip(window, apex[0], apex[1] - 0.5).startswith("Roof [8]")


# ------------------------------------------------------------ T8: «Multi Perspective», «End Wedges», «Front, Perspective»


def test_rf10_multi_perspective_gives_each_wedge_its_perspective_its_title_and_its_data():
    with program() as app:
        window = _window(app)
        window.set_view("multi")
        page = window.pages["multi"]
        assert page.numbers == [1, 3, 6, 8, 9, 10] and len(page.views) == 6
        for number, widget, label, heading in zip(page.numbers, page.views, page.labels, page.headings):
            data = widget.data()
            assert [b.key for b in data.blocks] == [block_key(number)]
            assert widget.options().layout == "single" and widget.options().view == "perspective"
            assert "FS" in heading.text() and f"[{number}]" in heading.text()
            assert "Wedge Weight:" in label.text()
        assert page.headings[page.numbers.index(8)].text() == "Roof [8] — FS 0.000"
        # the panel says what it can here: the visibility of the wedges is not for this view
        assert not window.view_panel.wedges_group.isEnabled() and window.view_panel.linked.isVisible()


def test_rf10_with_the_cameras_linked_turning_one_wedge_turns_the_others():
    from ogr_coreblock.ui.view3d.camera import orbit

    from ogr_infrablock.gui.view3d_pages import set_camera

    with program() as app:
        window = _window(app)
        window.set_view("multi")
        page = window.pages["multi"]
        first, second = page.views[0], page.views[1]
        focal = second.canvas.camera("single").focal.copy()
        set_camera(first.canvas, "single", orbit(first.canvas.camera("single"), 40.0, 10.0))
        assert np.allclose(second.canvas.camera("single").direction, first.canvas.camera("single").direction)
        assert np.allclose(second.canvas.camera("single").focal, focal)  # its own framing stays
        window.view_panel.linked.setChecked(False)
        set_camera(first.canvas, "single", orbit(first.canvas.camera("single"), -60.0, 0.0))
        assert not np.allclose(second.canvas.camera("single").direction, first.canvas.camera("single").direction)


def test_rf11_end_wedges_and_front_perspective():
    with program() as app:
        window = _window(app)
        window.set_view("ends")
        page = window.pages["ends"]
        assert page.numbers == [9, 10] and [s.key for s in page.views[0].data().surfaces] == ["excavation"]
        assert page.headings[0].text().startswith("Near End [9]")
        window.set_view("front_perspective")
        front, perspective = window.pages["front_perspective"].views
        assert (front.options().view, perspective.options().view) == ("front", "perspective")
        assert len(front.data().blocks) == len(perspective.data().blocks) == 6
        # the visibility of the panel acts here (decision 17)
        window.set_wedge_visibility("perimeter")
        assert {"w9", "w10"} <= set(front.options().hidden) and {"w9", "w10"} <= set(perspective.options().hidden)


# ------------------------------------------------------------ T11: the contours (RF-17)


def test_rf17_the_water_pressure_is_drawn_on_the_joint_faces_and_moves_with_its_wedge():
    with program() as app:
        window = _window(app)
        window.run("joints_set", properties=[
            {"key": "rough", "name": "Rough", "model": "mohr_coulomb", "parameters": {"mohr_coulomb": [10.0, 35.0, 0.0]}},
            {"key": "smooth", "name": "Smooth", "model": "mohr_coulomb",
             "parameters": {"mohr_coulomb": [0.0, 20.0, 0.0]}, "water": {"type": "constant", "pressure": 25.0}}])
        window.recompute()
        widget = _widget(window)
        window.set_contour("water")
        data = widget.data()
        blocks = _blocks(widget)
        contours = {k: b for k, b in blocks.items() if k.startswith("c")}
        assert sorted(contours) == sorted(f"c{n}" for n in (1, 3, 6, 8, 9, 10))
        scene = window.scene()
        for key, block in contours.items():
            number = int(key[1:])
            assert block.name == "" and np.allclose(block.direction, scene.wedge(number).direction)
            # the wedge is drawn without its joint faces: the contours are
            joints = sum(1 for kind in scene.wedge(number).face_kinds if kind == "joint")
            assert len(blocks[f"w{number}"].faces) == len(scene.wedge(number).faces) - joints
        fields = {f.target: f for f in data.fields}
        roof = fields["c8"]
        assert set(np.round(roof.values, 9)) <= {0.0, 25.0} and roof.title == "Water Pressure (kPa)"
        assert widget.legend.isVisibleTo(widget)
        # the triangles are the edges of the view
        assert not widget.options().show_edges
        window.view_panel.mesh.setChecked(True)
        assert widget.options().show_edges
        # with the wedges separated the contours go with them
        window.set_separation(0.5)
        offsets = dict(zip(widget.canvas.mesh.keys, widget.canvas.offsets()))
        assert np.allclose(offsets["c8"], offsets["w8"])
        window.set_contour("none")
        assert not any(k.startswith("c") for k in _blocks(widget)) and widget.data().fields == ()


def test_decision63_a_wedge_with_contours_keeps_its_edges_without_the_triangles():
    # R01-28, RF-5: with contours and without «Show triangles» the view had no edge at all, and a wedge lost its shape
    # where the low colours of the scale meet the background
    from ogr_ui.themes import theme_color

    from ogr_infrablock.gui.view3d_pages import wedge_edges

    with program() as app:
        window = _window(app)
        window.run("joints_set", properties=[
            {"key": "rough", "name": "Rough", "model": "mohr_coulomb", "parameters": {"mohr_coulomb": [10.0, 35.0, 0.0]}},
            {"key": "smooth", "name": "Smooth", "model": "mohr_coulomb",
             "parameters": {"mohr_coulomb": [0.0, 20.0, 0.0]}, "water": {"type": "constant", "pressure": 25.0}}])
        window.recompute()
        widget = _widget(window)
        assert not any(s.key.startswith("edges") for s in widget.data().segments)
        window.set_contour("water")
        scene = window.scene()
        edges = {s.key: s for s in widget.data().segments if s.key.startswith("edges")}
        assert sorted(edges) == sorted(f"edges{n}" for n in (1, 3, 6, 8, 9, 10))
        for key, layer in edges.items():
            wedge = scene.wedge(int(key[5:]))
            assert layer.block == f"c{key[5:]}" and set(layer.colours) == {theme_color("ink")}
            assert len(layer.starts) == len(wedge_edges(wedge.vertices, wedge.faces)[0]) >= 6
            corners = {tuple(np.round(v, 9)) for v in wedge.vertices}
            assert all(tuple(np.round(p, 9)) in corners for p in np.vstack([layer.starts, layer.ends]))
        # with the triangles, the edges of the view are those: no edges of their own
        window.view_panel.mesh.setChecked(True)
        assert widget.options().show_edges and not any(s.key.startswith("edges") for s in widget.data().segments)


def test_decision63_the_edges_of_a_solid_leave_out_those_between_coplanar_pieces_of_a_face():
    from ogr_infrablock.gui.view3d_pages import wedge_edges

    cube = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]
    faces = [(0, 3, 2), (0, 2, 1),  # the bottom, cut into two triangles: their diagonal is no edge
             (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    starts, ends = wedge_edges(cube, faces)
    assert len(starts) == 12
    assert not any({tuple(a), tuple(b)} == {(0.0, 0.0, 0.0), (1.0, 1.0, 0.0)} for a, b in zip(starts, ends))


def test_rf17_the_stresses_need_the_field_stress_and_act_on_the_perimeter_wedges_only():
    with program() as app:
        window = _window(app)
        _widget(window)
        window.set_contour("normal_stress")
        assert window.contour_note.startswith("The stress contours need the field stress")
        window.run("stress_set", use=True)
        window.recompute()
        widget = window.pages["wedges3d"].views[0]
        window.set_contour("sigma1")
        contours = {k for k in _blocks(widget) if k.startswith("c")}
        assert contours == {"c1", "c3", "c6", "c8"} and "end wedge" in window.contour_note
        values = np.concatenate([f.values for f in widget.data().fields])
        stresses = window.run("wedge_stress_get", number=8)["joints"]
        assert math.isclose(values.max(), max(max(f["sigma1"]) for f in stresses), rel_tol=1e-9) or \
            values.max() >= max(max(f["sigma1"]) for f in stresses) - 1e-9
        # «Contour Options...»: a fixed range for every wedge
        window.do_contour_options()
        dialog = window.contour_dialog
        dialog.chk_auto.setChecked(False)
        dialog.settings.auto_range = False
        settings = dialog.settings
        settings.vmin, settings.vmax = 0.0, 5000.0
        window.view_state.settings["sigma1"] = settings
        dialog.reject()
        window.refresh()
        field = widget.data().fields[0]
        assert (field.settings.vmin, field.settings.vmax) == (0.0, 5000.0)


def test_rule3_what_the_panel_chooses_is_in_view_too():
    with program() as app:
        window = _window(app)
        submenus = {name: menu for name, (menu, _entries) in window.view_submenus.items()}
        assert all(menu.menuAction() in menu_tree(window.menus["view"]) for menu in submenus.values())
        assert submenus["contour"] is window.view_menus["contours"]  # spec 001, decision 64: the group is the list
        _menu, entries = window.view_submenus["contour"]
        assert not entries["water"].isEnabled()  # only in a 3D view
        _widget(window)
        entries["water"].trigger()
        assert window.view_state.contour == "water" and entries["water"].isChecked()
        _menu, wedges = window.view_submenus["wedges"]
        wedges["end"].trigger()
        assert window.view_state.wedges == "end" and window.view_panel.wedges.currentData() == "end"
        _menu, failures = window.view_submenus["failure"]
        failures["tensile"].trigger()
        assert window.view_state.bolt_failure == "tensile"


# ------------------------------------------------------------ T12: the measure (RF-16)


def test_rf16_a_measure_snaps_to_the_vertices_and_gives_length_trend_plunge_coordinates_and_angle():
    from PySide6.QtCore import QPointF, Qt
    from PySide6.QtTest import QTest
    from ogr_coreblock.ui.view3d.camera import project

    from ogr_infrablock.core.views.scene import measure

    with program() as app:
        window = _window(app)
        widget = _widget(window)
        widget.show_view("plan")
        canvas = widget.canvas
        canvas.resize(800, 600)
        window.actions_by_key["length_angles"].trigger()
        assert window.measuring() and window.actions_by_key["length_angles"].isChecked()
        roof = window.scene().wedge(8)
        picked = []
        for k in (0, 1, 2):
            vertex = roof.vertices[k]
            camera = canvas.camera("single")
            (x, y), = project(camera, [vertex], canvas.width(), canvas.height())[0]
            # a click three pixels off the vertex snaps to it (decision 23: 10 px)
            QTest.mouseClick(canvas, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier,
                             QPointF(x + 3.0, y - 2.0).toPoint())
            picked.append(vertex)
        assert np.allclose(window.view_state.measure, picked, atol=1e-9)
        expected = measure(picked, window.scene().frame)
        text = window.measure_text()
        assert f"{expected['length']:.3f} m" in text and f"{expected['angle']:.2f}°" in text
        assert window.view_panel.measure.text() == text
        segments = {s.key: s for s in widget.data().segments}
        assert len(segments["measure"].starts) == 2
        # Escape ends it, and the measure goes
        QTest.keyClick(canvas, Qt.Key.Key_Escape)
        assert not window.measuring() and window.view_state.measure == []
        assert "measure" not in {s.key for s in widget.data().segments}
        assert not window.actions_by_key["length_angles"].isChecked()


# ------------------------------------------------------------ T13: the animation (RF-15)


def test_rf15_the_animation_moves_the_wedges_out_and_back_turns_the_perspective_and_leaves_them_as_they_were():
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest

    from ogr_infrablock.gui import animation_dialog

    with program() as app:
        window = _window(app)
        widget = _widget(window)
        window.set_separation(0.2)
        window.actions_by_key["animation"].trigger()
        dialog = window.animation_dialog
        assert not dialog.isModal()
        dialog.move.setChecked(True)
        assert dialog.timer.isActive()
        dialog.move_speed.setValue(10)
        separations = []
        for _ in range(animation_dialog.TICKS_PER_CYCLE // 10):
            dialog.tick()
            separations.append(widget.options().separation)
        assert max(separations) > 0.99 and separations[-1] < 0.01  # out to the most and back
        dialog.move.setChecked(False)
        dialog.rotate.setChecked(True)
        before = widget.canvas.camera("perspective").direction.copy()
        dialog.tick()
        assert not np.allclose(widget.canvas.camera("perspective").direction, before)
        assert np.allclose(widget.canvas.camera("plan").direction, [0.0, 0.0, -1.0])  # the plan stays
        timer = dialog.timer
        QTest.keyClick(dialog, Qt.Key.Key_Escape)
        assert not dialog.isVisible() and math.isclose(widget.options().separation, 0.2)
        qapp().processEvents()
        assert window.animation_dialog is None  # closed and gone: its timer with it
        del timer


# ------------------------------------------------------------ change of 2026-12-11: handles (RF-13, RF-16)


def _with_spot_bolts(app):
    window = _window(app)
    window.run("support_add", kind="spot_bolts", item={"point": [277.5, 310.0], "length": 4.0})
    centre = np.mean(np.asarray(QUICK_START_SECTION, dtype=float), axis=0)
    window.run("support_add", kind="end_spot_bolts", item={"point": [float(centre[0]), float(centre[1])],
                                                           "end": "far"})
    window.recompute()
    return window


def test_change_rf13_move_spot_bolts_puts_a_red_head_and_a_blue_end_on_each_spot_bolt():
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest

    from ogr_infrablock.gui.view3d_pages import HANDLE_END, HANDLE_START

    with program() as app:
        window = _with_spot_bolts(app)
        widget = _widget(window)

        def layers():
            return {s.key: s for s in widget.data().segments}

        assert "spots" not in layers() and widget.data().handles == ()
        action = window.actions_by_key["move_spot_bolts"]
        assert action.isEnabled() and action.isCheckable()
        action.trigger()
        assert window.moving_spots() and action.isChecked()
        spots = layers()["spots"]
        assert len(spots.starts) == 2 and spots.block is None and spots.pickable
        assert not any(b.key[0] in ("spot", "end_spot") for key in layers() if key != "spots"
                       for b in widget.bolt_layers.get(key, []))
        handles = {h.key: h for h in widget.data().handles}
        assert sorted(handles) == ["spotend0", "spotend1", "spothead0", "spothead1"]
        head, end = handles["spothead0"], handles["spotend0"]
        assert head.constraint == "surface" and head.surface == "excavation" and head.colour == HANDLE_START
        assert head.ends == (("spots", 0, "start"), ("spots", 0, "end"))
        assert end.constraint == "free" and end.ends == (("spots", 0, "end"),) and end.colour == HANDLE_END
        face = handles["spothead1"]  # the end bolt slides on the plane of its face
        assert face.constraint == "plane" and np.allclose(np.abs(face.plane_normal), np.abs(window.scene().frame[2]))
        # Escape ends the mode, and the handles go
        QTest.keyClick(widget.canvas, Qt.Key.Key_Escape)
        assert not window.moving_spots() and not action.isChecked() and widget.data().handles == ()


def test_change_rf13_letting_a_handle_go_moves_the_spot_bolt_in_one_step_and_dragging_gives_no_data():
    with program() as app:
        window = _with_spot_bolts(app)
        widget = _widget(window)
        window.actions_by_key["move_spot_bolts"].trigger()
        frame = window.scene().frame
        bolt = widget.bolt_layers["spots"][0]
        data = widget.data()
        # while it is dragged the status bar reads it, and the view keeps its data (new data would let it go)
        end = bolt.start + 3.0 * (bolt.stop - bolt.start) / np.linalg.norm(bolt.stop - bolt.start)
        widget.handle_moved.emit("spotend0", end)
        assert window.dragging() and widget.data() is data
        assert window.statusBar().currentMessage().startswith("Spot bolt 1: head (")
        assert "length 3.000 m" in window.statusBar().currentMessage()
        widget.handle_released.emit("spotend0", end)
        assert not window.dragging()
        spot = window.document.project.section("support").spot_bolts[0]
        assert math.isclose(spot.length, 3.0) and spot.orientation.kind == "trend_plunge"
        assert window.document.history.undo_name() == "Edit spot bolt"
        # the head slides the bolt along the tunnel
        bolt = widget.bolt_layers["spots"][0]
        widget.handle_released.emit("spothead0", bolt.start + 2.0 * frame[2])
        spot = window.document.project.section("support").spot_bolts[0]
        assert math.isclose(spot.offset, 2.0) and math.isclose(spot.length, 3.0)
        window.do_undo()
        assert math.isclose(window.document.project.section("support").spot_bolts[0].offset, 0.0, abs_tol=1e-9)
        # the head of an end bolt out of the section: why, and the bolt back where it was
        before = window.document.project.section("support").end_spot_bolts[0]
        bolt = widget.bolt_layers["spots"][1]
        widget.handle_released.emit("spothead1", bolt.start + 100.0 * frame[0])
        assert window.document.project.section("support").end_spot_bolts[0] == before
        assert "must stay inside the section" in window.statusBar().currentMessage()
        assert np.allclose(widget.data().segments[-1].starts[1], bolt.start)


def test_change_rf13_the_menu_of_a_spot_bolt_moves_edits_and_deletes_it():
    from PySide6.QtCore import QPoint
    from ogr_coreblock.ui.view3d.camera import project

    with program() as app:
        window = _with_spot_bolts(app)
        widget = _widget(window)
        widget.show_view("side")
        canvas = widget.canvas
        canvas.resize(800, 600)
        window.app.set_bolt_visibility("all")
        window.view_state.wedges = "none"  # no wedge in front of the bolt
        window.refresh()
        view_input = next(v for v in window.view_inputs if v.widget is widget)

        def menu_at(points) -> list[str]:
            (x, y), = project(canvas.camera("single"), [np.mean(points, axis=0)], canvas.width(), canvas.height())[0]
            view_input.context_menu(QPoint(round(x), round(y)))
            return [a.text() for a in view_input.menu.actions() if a.text()]

        layer = next(k for k, bolts in widget.bolt_layers.items() if any(b.key[0] == "end_spot" for b in bolts))
        bolt = next(b for b in widget.bolt_layers[layer] if b.key[0] == "end_spot")
        texts = menu_at([bolt.start, bolt.stop])
        assert texts[:3] == ["Move Spot Bolts", "Edit End Spot Bolt 1...", "Delete End Spot Bolt 1"], texts
        assert widget.segment_selection() is not None
        view_input.menu.actions()[2].trigger()
        assert window.document.project.section("support").end_spot_bolts == ()
        assert window.document.history.undo_name() == "Delete support"
        window.do_undo()
        assert len(window.document.project.section("support").end_spot_bolts) == 1
        # away from the bolts, the menu of the view as before
        texts = menu_at([np.zeros(3) + 1e4 * window.scene().frame[0]])
        assert not any("Spot Bolt 1" in t for t in texts) and "Move Spot Bolts" in texts  # decision 42: in it too


def test_change_rf16_the_points_of_a_measure_have_handles_that_move_them_and_the_readout_follows():
    from PySide6.QtCore import QPointF, Qt
    from PySide6.QtTest import QTest
    from ogr_coreblock.ui.view3d.camera import project

    from ogr_infrablock.core.views.scene import measure
    from ogr_infrablock.gui.view3d_pages import HANDLE_END, HANDLE_MIDDLE, HANDLE_START

    with program() as app:
        window = _window(app)
        widget = _widget(window)
        widget.show_view("plan")
        canvas = widget.canvas
        canvas.resize(800, 600)
        window.actions_by_key["length_angles"].trigger()
        roof = window.scene().wedge(8)
        a, b, c = (np.asarray(roof.vertices[k], dtype=float) for k in (0, 1, 2))
        window.measure_click(a)
        assert widget.data().handles == ()  # one point: nothing to drag yet
        window.measure_click(b)
        handles = {h.key: h for h in widget.data().handles}
        assert sorted(handles) == ["measureA", "measureB"]
        assert handles["measureA"].colour == HANDLE_START and handles["measureB"].colour == HANDLE_END
        assert handles["measureA"].snap == ("blocks", "surfaces", "segments")
        window.measure_click(c)
        handles = {h.key: h for h in widget.data().handles}
        assert handles["measureB"].ends == (("measure", 0, "end"), ("measure", 1, "start"))
        assert handles["measureB"].colour == HANDLE_MIDDLE and handles["measureC"].colour == HANDLE_END
        # dragging B: the readout follows and the view keeps its data; let go, the measure has moved
        camera = canvas.camera("single").copy()
        data, before = widget.data(), window.measure_text()
        moved = b + np.array([1.0, 0.5, -0.5])
        widget.handle_moved.emit("measureB", moved)
        expected = measure([a, moved, c], window.scene().frame)
        assert widget.data() is data and window.measure_text() != before
        assert f"{expected['length']:.3f} m" in window.view_panel.measure.text()
        assert "Components A→B: ΔX " in window.measure_text()
        widget.handle_cancelled.emit("measureB")
        assert window.measure_text() == before
        widget.handle_moved.emit("measureB", moved)
        widget.handle_released.emit("measureB", moved)
        assert np.allclose(window.view_state.measure[1], moved)
        assert np.allclose(widget.data().segments[-1].starts[1], moved)
        assert math.isclose(canvas.camera("single").scale, camera.scale)  # not framed again
        # a click on a handle drags it and takes no point
        (x, y), = project(canvas.camera("single"), [a], canvas.width(), canvas.height())[0]
        QTest.mouseClick(canvas, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, QPointF(x, y).toPoint())
        assert len(window.view_state.measure) == 3
        window.end_measure()


def test_change_rf16_rule7_turning_off_the_snap_to_the_wedges_moves_the_point_a_click_takes():
    from PySide6.QtCore import QPointF
    from ogr_coreblock.ui.view3d.camera import project

    from ogr_infrablock.gui.view3d_input import measure_point

    with program() as app:
        window = _window(app)
        widget = _widget(window)
        widget.show_view("plan")
        canvas = widget.canvas
        canvas.resize(800, 600)
        window.actions_by_key["length_angles"].trigger()
        vertex = window.scene().wedge(8).vertices[0]
        (x, y), = project(canvas.camera("single"), [vertex], canvas.width(), canvas.height())[0]
        near = QPointF(x + 3.0, y - 2.0)
        assert np.allclose(measure_point(window, canvas, near), vertex)
        action = window.actions_by_key["snap_wedges"]
        assert action.isChecked() and action.isEnabled()
        action.trigger()
        assert "wedges" not in window.view_state.snap
        assert not np.allclose(measure_point(window, canvas, near), vertex)
        window.measure_click(vertex)
        window.measure_click(vertex + 1.0)
        assert all("blocks" not in h.snap for h in widget.data().handles)
        action.trigger()
        assert "wedges" in window.view_state.snap
        window.end_measure()


def test_change_rf2_from_70_degrees_of_plunge_the_front_is_a_side_view_and_the_plan_keeps_its_name():
    # decision 64 (R01-28, RF-7): the two side views say where they look (the front towards the trend, the side
    # towards the trend − 90°), and the plan of a shaft says it is its section
    from ogr_ui.i18n import set_language

    with program() as app:
        window = _window(app)
        widget = _widget(window)
        canvas = widget.canvas
        assert widget.data().panel_names == {} and canvas.panel_title("front") == "Front"
        window.run("excavation_set", trend=45.0, plunge=75.0)
        window.recompute()
        assert widget.data().panel_names == {"front": "Side, looking 45°", "side": "Side, looking 315°"}
        assert canvas.panel_title("front") == "Side, looking 45°" and canvas.panel_title("plan") == "Plan"
        camera = canvas.camera("perspective").copy()
        camera.distance *= 2.0
        canvas.set_camera("perspective", camera)
        set_language("es")
        window.refresh()
        assert canvas.panel_title("front") == "Perfil hacia 45°" and canvas.panel_title("side") == "Perfil hacia 315°"
        assert canvas.panel_title("plan") == "Planta"
        assert math.isclose(canvas.camera("perspective").distance, camera.distance)  # the language does not frame
        set_language("en")
        window.run("excavation_set", trend=45.0, plunge=69.0)
        window.recompute()
        assert widget.data().panel_names == {}
        window.run("settings_set", mode="shaft")  # a shaft is vertical whatever the plunge says
        window.recompute()
        assert widget.data().panel_names == {"front": "Side, looking 45°", "side": "Side, looking 315°",
                                             "plan": "Plan: section of the shaft"}
        assert widget.data().title == ""  # nothing at the top, over the north arrow of the perspective
        window.run("excavation_set", trend=0.0, plunge=69.0)
        window.recompute()
        assert widget.data().panel_names["front"] == "Side, looking 0°"
        assert widget.data().panel_names["side"] == "Side, looking 270°"


# ------------------------------------------------------------ change of 2026-12-11 (2): the rulers (T28)


def test_change2_rf6_the_rulers_take_the_local_axes_the_unit_of_the_project_and_only_a_level_or_vertical_axis():
    """Decisions 49, 50: the rulers number the local axes of spec 003 (those of the status bar), in the length unit of the
    project, and are drawn with the axis within 5° of horizontal or vertical."""

    with program() as app:
        window = _window(app)
        widget = _widget(window)
        data = widget.data()
        frame = np.asarray(window.scene().frame, dtype=float)
        assert [name for name, _ in data.ruler_axes] == ["X", "Y", "Z"]
        assert np.allclose([vector for _, vector in data.ruler_axes], frame)
        assert np.allclose(data.ruler_origin, 0.0) and data.ruler_unit == (1.0, "m")
        assert widget.options().show_rulers  # the quick-start tutorial: trend 45, plunge 0
        window.apply_settings({"units": "imperial_psf"})
        assert math.isclose(widget.data().ruler_unit[0], 1 / 0.3048) and widget.data().ruler_unit[1] == "ft"
        window.run("excavation_set", plunge=30.0)
        window.recompute()
        assert not widget.options().show_rulers
        window.run("excavation_set", plunge=4.0)
        window.recompute()
        assert widget.options().show_rulers
        window.run("settings_set", mode="shaft")  # a shaft is vertical whatever the plunge says
        window.recompute()
        assert widget.options().show_rulers


def test_change2_the_front_looks_along_the_axis_and_turns_with_it_so_every_orthogonal_panel_has_its_rulers():
    """Decision 53 (anomaly found with the rulers): the cameras of OGR-CoreBlock are made on its first, empty data,
    looking North; the front must look along the tunnel (decision 9), and turn when the trend does."""

    from ogr_coreblock.ui.view3d.camera import view_direction

    with program() as app:
        window = _window(app)
        canvas = _widget(window).canvas
        for key in ("plan", "front", "side"):
            camera = canvas.camera(key)
            assert np.allclose(camera.direction, view_direction(key, 45.0)[0], atol=1e-9), key
            assert canvas.has_rulers(camera), key
        window.run("excavation_set", trend=120.0)
        window.recompute()
        front = canvas.camera("front")
        assert np.allclose(front.direction, view_direction("front", 120.0)[0], atol=1e-9)
        assert all(canvas.has_rulers(canvas.camera(k)) for k in ("plan", "front", "side"))


# ------------------------------------------------------------ turning with the mouse (spec 001, decision 75)


def _drag(canvas, start, dy: float) -> None:
    from PySide6.QtCore import QEvent, QPointF, Qt
    from PySide6.QtGui import QMouseEvent

    left, none = Qt.MouseButton.LeftButton, Qt.MouseButton.NoButton
    end = QPointF(start.x(), start.y() + dy)
    for kind, pos, button, held in ((QEvent.Type.MouseButtonPress, start, left, left),
                                    (QEvent.Type.MouseMove, (start + end) / 2.0, none, left),
                                    (QEvent.Type.MouseMove, end, none, left),
                                    (QEvent.Type.MouseButtonRelease, end, left, none)):
        qapp().sendEvent(canvas, QMouseEvent(kind, pos, QPointF(canvas.mapToGlobal(pos.toPoint())), button, held,
                                             Qt.KeyboardModifier.NoModifier))
    qapp().processEvents()


def test_decision75_dragging_down_shows_the_model_from_above_and_up_from_below():
    """The scene follows the cursor: dragging down, the near side of the model goes down on the screen and the eye
    rises (it looks more downwards); dragging up, the opposite."""

    from PySide6.QtCore import QPointF
    from ogr_coreblock.ui.view3d.camera import project

    with program() as app:
        window = _window(app)
        canvas = _widget(window).canvas
        (key, rect), = [(k, r) for k, _view, r in canvas.panels() if k == "perspective"]
        before = canvas.camera(key).copy()
        near = before.focal - before.direction * (before.distance / 4.0)  # a point on the near side
        for dy in (60.0, -60.0):
            canvas.set_camera(key, before)
            # an empty corner of the panel: no wedge to pick, no cube
            start = QPointF(rect.left() + 12.0, rect.center().y())
            assert canvas.key_at(start) is None
            _drag(canvas, start, dy)
            after = canvas.camera(key)
            size = (rect.width(), rect.height())
            moved = project(after, near[None], *size)[0][0][1] - project(before, near[None], *size)[0][0][1]
            assert np.sign(moved) == np.sign(dy), (dy, moved)
            assert np.sign(before.direction[2] - after.direction[2]) == np.sign(dy), (dy, after.direction)
