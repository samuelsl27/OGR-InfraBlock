# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 011, decisions 66, 67 and 69 (Revision 01, R01-10): the contours of the joint faces in the colours of the legend,
without light and with nothing translucent before them, and the legend on the central range of the data."""

from __future__ import annotations

import numpy as np
from _gui import menu_tree, program, qapp
from ogr_coreblock.ui.view3d.scene import rendering_available
from PySide6.QtGui import QImage
from test_view3d_pages import _widget, _window

from ogr_infrablock.gui.contours import central_range, contour_data, every_value


def _stressed(app, contour: str = "normal_stress"):
    window = _window(app)
    window.run("stress_set", use=True)
    window.recompute()
    widget = _widget(window)
    window.set_contour(contour)
    qapp().processEvents()
    return window, widget


def _pixels(widget) -> np.ndarray:
    canvas = widget.canvas
    image = widget.render_image(canvas.width(), canvas.height()).convertToFormat(QImage.Format.Format_RGB888)
    rows = np.frombuffer(image.constBits(), np.uint8).reshape(image.height(), image.bytesPerLine())
    return rows[:, :3 * image.width()].reshape(image.height(), image.width(), 3).astype(int)


def _rgb(colour: str) -> list[int]:
    return [int(colour[i:i + 2], 16) for i in (1, 3, 5)]


def test_decision66_a_face_with_contours_is_painted_with_the_exact_colour_of_its_value_in_the_legend():
    from dataclasses import replace

    from ogr_coreblock.ui.view3d.camera import ray
    from ogr_coreblock.ui.view3d.mesh import hit

    if not rendering_available():
        return
    with program() as app:
        window, widget = _stressed(app)
        canvas, data = widget.canvas, widget.data()
        assert [s.key for s in data.surfaces] == ["excavation"]  # the surroundings are there, in lines
        widget.set_options(replace(widget.options(), show_segments=False, show_labels=False))
        picture = _pixels(widget)
        fields = {f.target: f for f in data.fields}
        mesh, checked, exact = canvas.mesh, 0, 0
        every = np.arange(len(mesh.triangles))
        first = {b: int(mesh.triangle_face[mesh.triangle_block == b].min()) for b in range(mesh.count)}
        for key, _view, rect in canvas.panels():
            camera = canvas.camera(key)
            for x in range(45, int(rect.width()) - 100, 9):
                for y in range(100, int(rect.height()) - 45, 9):
                    # what the line of sight of the middle of the pixel meets: a triangle with a value?
                    left, top = int(rect.left()) + x, int(rect.top()) + y
                    origin, direction = ray(camera, left + 0.5 - rect.left(), top + 0.5 - rect.top(), rect.width(),
                                            rect.height())
                    found = hit(origin, direction, mesh.points, mesh.triangles, every)
                    b = None if found is None else int(mesh.triangle_block[found[0]])
                    if b is None or mesh.keys[b] not in fields:
                        continue
                    field = fields[mesh.keys[b]]
                    value = field.values[int(mesh.triangle_face[found[0]]) - first[b]]
                    checked += 1
                    exact += int(np.abs(picture[top, left] - _rgb(field.settings.colour_for(value))).max() <= 1)
        assert checked >= 40, checked
        assert exact >= 0.85 * checked, (exact, checked)  # the rest are under a line of the surroundings or an edge


def test_decision66_with_contours_nothing_has_light_the_surroundings_are_lines_and_without_them_all_comes_back():
    if not rendering_available():
        return
    with program() as app:
        window, widget = _stressed(app)

        def looks():
            widget.render_image(300, 200)
            return [a.GetProperty() for a, _t in widget.canvas._scene._actors]

        found = looks()
        assert not any(p.GetLighting() for p in found)
        assert found[-1].GetRepresentationAsString() == "Wireframe" and found[-1].GetOpacity() == 1.0
        # the opacity 0 of the display options still hides the excavation
        window.set_display(excavation_opacity=0.0)
        assert not any(p.GetRepresentationAsString() == "Wireframe" for p in looks())
        window.set_display(excavation_opacity=0.25)
        window.set_contour("none")
        found = looks()
        assert found[0].GetLighting() and found[-1].GetOpacity() == 0.25
        assert found[-1].GetRepresentationAsString() == "Surface"


def test_decision66_every_wedge_has_its_edges_while_there_are_contours_also_those_of_the_ends():
    with program() as app:
        window, widget = _stressed(app)
        layers = {s.key: s.block for s in widget.data().segments if s.key.startswith("edges")}
        assert layers == {"edges1": "c1", "edges3": "c3", "edges6": "c6", "edges8": "c8", "edges9": "w9",
                          "edges10": "w10"}


def test_decision69_the_faces_without_values_are_grey_while_there_are_contours_and_get_their_colours_back():
    from ogr_infrablock.gui.view3d_pages import CLIP_GREY

    with program() as app:
        window, widget = _stressed(app, "none")

        def colours():
            return {b.key: b.face_colours for b in widget.data().blocks if b.key.startswith("w")}

        before = colours()
        assert all(set(found) != {CLIP_GREY} for found in before.values())
        for mesh in (False, True):  # with the triangles shown or not
            window.set_contour("normal_stress")
            window.set_contour_mesh(mesh)
            found = colours()
            assert {"w9", "w10"} <= set(found) and len(found) > 2  # wedges without contours and free faces of the others
            assert all(set(c) == {CLIP_GREY} for c in found.values()), found
        window.set_contour("none")
        assert colours() == before
        # joint colours are no value either
        window.set_display(joint_colours=True)
        window.set_contour("normal_stress")
        assert all(set(c) == {CLIP_GREY} for c in colours().values())


# ------------------------------------------------------------ the central range (decision 67)


def test_decision67_the_central_range_leaves_out_2_per_cent_of_the_area_at_each_end():
    # 100 faces of area 1 with the values 1 to 100: without the 2 least and the 2 greatest, 3 to 98
    values = np.arange(1.0, 101.0)
    assert central_range(values[::-1], np.ones(100)) == (3.0, 98.0)
    # by area: the peak divided into a thousand slivers of the same total area does not move it
    fine = np.concatenate([values[:99], np.full(1000, 100.0)])
    assert central_range(fine, np.concatenate([np.ones(99), np.full(1000, 1e-3)])) == (3.0, 98.0)
    # one value only in the centre: the whole range
    assert central_range([0.0] * 99 + [25.0], np.ones(100)) == (0.0, 25.0)
    assert central_range([7.0], [1.0]) == (7.0, 7.0)


def test_decision67_the_box_of_the_panel_and_the_command_fit_the_legend_and_say_what_it_leaves_out():
    with program() as app:
        window, widget = _stressed(app)
        action, box = window.actions_by_key["contour_central"], window.view_panel.central
        assert action in menu_tree(window.menus["view"]) and action.isEnabled() and not action.isChecked()
        whole = widget.data().fields[0].settings
        values, areas = every_value(contour_data(window, window.scene())["faces"])
        assert np.isclose(whole.vmax, values.max()) and "leaves out" not in window.contour_note
        box.click()
        assert window.view_state.central and action.isChecked()
        settings = {(f.settings.vmin, f.settings.vmax) for f in widget.data().fields}
        assert len(settings) == 1  # one legend for every wedge
        low, high = settings.pop()
        assert np.allclose((low, high), central_range(values, areas)) and high < whole.vmax
        assert areas[(values < low) | (values > high)].sum() <= 0.04 * areas.sum() + 1e-9
        assert "The legend leaves out the ends of the data" in window.contour_note
        assert "end wedge" in window.contour_note  # and what was said before
        # what is beyond keeps the colour of the end of the legend
        assert widget.data().fields[0].settings.colour_for(values.max()) == \
            widget.data().fields[0].settings.band_colours()[-1]
        window.do_contour_options()  # the dialog says the range drawn
        dialog = window.contour_dialog
        assert np.isclose(dialog.sp_max.value(), high, atol=1e-3) and dialog.chk_auto.isChecked()
        dialog.reject()
        action.trigger()
        assert not box.isChecked() and np.isclose(widget.data().fields[0].settings.vmax, whole.vmax)


def test_decision67_with_a_range_fixed_or_without_contours_it_is_grey_with_its_reason():
    from ogr_ui.contours import ContourSettings

    with program() as app:
        window, _w = _stressed(app)
        action, box = window.actions_by_key["contour_central"], window.view_panel.central
        fixed = ContourSettings.automatic("normal_stress")
        fixed.auto_range, fixed.vmin, fixed.vmax = False, 0.0, 5000.0
        window.view_state.settings["normal_stress"] = fixed
        window.refresh()
        assert not action.isEnabled() and not box.isEnabled() and "fixed" in box.toolTip()
        window.view_state.settings.clear()
        window.set_contour("none")
        assert not action.isEnabled() and not box.isVisibleTo(window.view_panel)
        window.set_view("section")
        assert not action.isEnabled()
