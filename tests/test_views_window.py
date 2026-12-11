# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 011: the views in the window, off screen (RF-1, RF-4, RF-5, RF-11, RF-18, RF-19, RF-22, RF-23): the selector,
the stereonet, the display options, the data tips, the export and the windows of views."""

from __future__ import annotations

from _gui import program, qapp
from test_view3d_pages import _window

from ogr_infrablock.gui.views_window import VIEWS


# ------------------------------------------------------------ T5: the selector (RF-1, RF-11)


def test_rf1_every_view_is_an_action_of_view_with_its_shortcut_and_an_entry_of_the_selector():
    with program() as app:
        window = app.new_project()
        shortcuts = {"opening_section_view": "Ctrl+1", "stereonet_view": "Ctrl+2", "wedge_view_3d": "Ctrl+3",
                     "multi_perspective": "Ctrl+4", "end_wedges_view": "Ctrl+5", "front_perspective": "Ctrl+6",
                     "perimeter_designer": "Ctrl+7", "end_designer": "Ctrl+8"}
        view_menu = window.menus["view"].actions()
        for key, shortcut in shortcuts.items():
            action = window.actions_by_key[key]
            assert action.shortcut().toString() == shortcut and action in view_menu and action.isCheckable()
        selector = window.view_selector
        assert [selector.itemData(i) for i in range(selector.count())] == [key for key, _t, _a in VIEWS]
        assert selector.itemText(2) == "3D Wedge View"
        # decision 3: no 3D view is made until one is chosen
        assert window.pages == {} and window.current_view == "section"


def test_rf1_choosing_a_view_shows_it_checks_its_action_and_the_selector_follows():
    with program() as app:
        window = _window(app)
        window.actions_by_key["wedge_view_3d"].trigger()
        assert window.stack.currentWidget() is window.pages["wedges3d"]
        assert window.actions_by_key["wedge_view_3d"].isChecked()
        assert not window.actions_by_key["opening_section_view"].isChecked()
        assert window.view_selector.currentData() == "wedges3d"
        # a designer (spec 009) takes the window back to the view of the section, in its mode
        window.actions_by_key["perimeter_designer"].trigger()
        assert window.stack.currentWidget() is window.view and window.view_mode == "perimeter"
        assert window.actions_by_key["perimeter_designer"].isChecked()
        assert not window.actions_by_key["wedge_view_3d"].isChecked()
        assert window.view_selector.currentData() == "perimeter"
        # the selector chooses as the actions do
        index = window.view_selector.findData("wedges3d")
        window.view_selector.activated.emit(index)
        assert window.current_view == "wedges3d"
        # a drawing command draws on the section: it comes to the front
        window.do_add_section()
        assert window.stack.currentWidget() is window.view
        window.do_cancel_command()


def test_rf11_end_wedges_is_grey_with_its_reason_without_end_wedges():
    with program() as app:
        window = _window(app, end_wedges=False)
        action = window.actions_by_key["end_wedges_view"]
        assert not action.isEnabled() and "Compute end wedges" in action.statusTip()
        assert not window.set_view("ends") and window.current_view == "section"
        item = window.view_selector.model().item(window.view_selector.findData("ends"))
        assert not item.isEnabled() and "Compute end wedges" in item.toolTip()
        # «Front, Perspective» does not need them (decision 17)
        assert window.actions_by_key["front_perspective"].isEnabled()
        # with end wedges again, it can be shown; taking them away shows the section
        window.run("settings_set", end_wedges=True)
        window.recompute()
        assert window.set_view("ends")
        window.run("settings_set", end_wedges=False)
        window.recompute()
        assert window.current_view == "section" and window.stack.currentWidget() is window.view


# ------------------------------------------------------------ T9: the stereonet (RF-4, RF-5)


def test_rf4_the_stereonet_draws_the_joints_and_the_axis_and_the_unused_joints_as_the_option_says():
    from ogr_infrablock.gui.joint_values import joint_colour

    with program() as app:
        window = _window(app)
        window.run("joints_set", joints=[{"dip": 60.0, "dip_direction": 30.0, "property": "rough"},
                                         {"dip": 60.0, "dip_direction": 150.0, "property": "smooth"},
                                         {"dip": 60.0, "dip_direction": 270.0, "property": "smooth"},
                                         {"dip": 30.0, "dip_direction": 100.0, "property": "smooth"}])
        window.set_view("stereonet")
        net = window.pages["stereonet"].stereonet
        planes = {p.key: p for p in net.data().planes}
        assert sorted(planes) == ["j1", "j2", "j3", "j4"]
        assert [planes[f"j{n}"].colour for n in (1, 2, 3)] == [joint_colour(n) for n in (1, 2, 3)]
        assert planes["j4"].style == "dash" and not planes["j4"].editable and planes["j1"].editable
        assert planes["j1"].name == "J1" and planes["j1"].dip_direction == 30.0
        axis = net.data().lines[0]
        assert (axis.trend, axis.plunge, axis.trace, axis.symbol) == (45.0, 0.0, "radius", "cross")
        assert net.fields_visible() and net.fields.keys() == ("j1", "j2", "j3")
        window.run("display_set", unused_joints=False, projection="equal_area")
        window.refresh()
        assert sorted(p.key for p in net.data().planes) == ["j1", "j2", "j3"]
        assert net.options().method == "equal_area"


def test_rf5_a_joint_moved_on_the_stereonet_is_one_step_that_recomputes():
    with program() as app:
        window = _window(app)
        window.set_view("stereonet")
        net = window.pages["stereonet"].stereonet
        before = {w["number"]: w["fs"] for w in window.wedges_result()[0]["wedges"]}
        dip, direction = net.fields.boxes("j2")
        direction.setValue(160.0)
        joints = window.document.project.section("joints").joints
        assert joints[1].dip_direction == 160.0 and joints[1].dip == 60.0
        assert window.document.history.undo_name() == "Joint orientation"
        data, current = window.wedges_result()
        assert current and {w["number"]: w["fs"] for w in data["wedges"]} != before
        net.plane_edited.emit("j1", 55.0, 35.0)
        assert window.document.project.section("joints").joints[0].dip == 55.0
        window.do_undo()
        assert window.document.project.section("joints").joints[0].dip == 60.0
        assert net.data().plane("j1").dip == 60.0


# ------------------------------------------------------------ T10: the display options (RF-9, RF-19)


def test_rf19_the_display_options_are_one_step_and_each_moves_what_is_drawn():
    from ogr_infrablock.core.views.model import Display
    from ogr_infrablock.gui.view3d_pages import grey
    from ogr_infrablock.gui.wedge_colours import wedge_colour

    with program() as app:
        window = _window(app)
        window.actions_by_key["display_options"].trigger()
        dialog = window.display_dialog
        dialog.set_colour("#336699")
        dialog.opacity.setValue(60)
        dialog.bolt_size.setValue(150)
        dialog.accept()
        qapp().processEvents()
        display = window.display()
        assert (display.excavation_colour, display.excavation_opacity, display.end_bolt_size) == ("#336699", 0.6, 150)
        assert window.document.history.undo_name() == "Display options" and not window.document.out_of_date()
        window.set_view("wedges3d")
        widget = window.pages["wedges3d"].views[0]
        surface = widget.data().surfaces[0]
        assert (surface.colour, surface.opacity, widget.options().opacity) == ("#336699", 0.6, 0.6)
        # the size of the bolts of the end support designer
        window.set_view("end")
        assert window.view.scene.point_size == 1.5
        # grayscale: every view in grays, back when it goes
        window.actions_by_key["grayscale"].trigger()
        assert window.display().grayscale and window.view.grayscale
        assert window.view.shown_colour("#ff0000").name() == grey("#ff0000")
        assert all(c == grey(c) for _n, c, _p, _l in window.view.scene.wedges)
        window.set_view("wedges3d")
        block = next(b for b in widget.data().blocks if b.key == "w3")
        assert block.colour == grey(wedge_colour(3)) and block.colour != wedge_colour(3)
        window.actions_by_key["grayscale"].trigger()
        block = next(b for b in widget.data().blocks if b.key == "w3")
        assert block.colour == wedge_colour(3)
        for _ in range(3):  # the grayscale off, on, and the dialog: three steps
            window.do_undo()
        assert window.display() == Display()


def test_rf19_defaults_make_the_options_those_of_the_new_projects_or_give_back_the_programs():
    from ogr_infrablock.core.views.model import Display

    with program() as app:
        window = _window(app)
        window.actions_by_key["display_options"].trigger()
        dialog = window.display_dialog
        dialog.grayscale.setChecked(True)
        dialog.make_default.trigger()
        dialog.reject()
        assert app.new_project().display().grayscale
        window.actions_by_key["display_options"].trigger()
        window.display_dialog.restore.trigger()
        assert window.display_dialog.display() == Display()
        window.display_dialog.reject()
        assert app.new_project().display() == Display()


# ------------------------------------------------------------ T16: exporting and copying (RF-22)


def test_rf22_the_section_is_exported_as_png_at_a_scale_or_as_svg_and_copied():
    from pathlib import Path

    from PySide6.QtGui import QGuiApplication, QImage

    from _gui import answers, folder
    from ogr_infrablock.gui.export import save_view, view_image

    with program() as app, folder() as where:
        window = _window(app)
        window.run("annotation_add", kind="text", points=[[270.0, 318.0]], text="Roof wedge")
        window.refresh()
        size = window.view.size()
        assert view_image(window, 2).size() == size * 2
        window.actions_by_key["export_image"].trigger()
        dialog = window.export_dialog
        assert [dialog.format.itemData(i) for i in range(dialog.format.count())] == ["png", "svg"]
        dialog.scale.setValue(3)
        assert dialog.pixels.text() == f"{size.width() * 3} × {size.height() * 3} px"
        target = where / "section.png"
        with answers(save_image_path=lambda parent, name, svg: str(target)):
            dialog.accept()
        assert QImage(str(target)).size() == size * 3
        svg = where / "section.svg"
        save_view(window, str(svg))
        text = svg.read_text(encoding="utf-8")
        assert text.lstrip().startswith("<?xml") and "<svg" in text
        window.actions_by_key["copy_view"].trigger()
        assert QGuiApplication.clipboard().image().size() == size
        # the stereonet, PNG and SVG
        window.set_view("stereonet")
        save_view(window, str(where / "net.svg"))
        assert "<svg" in Path(where / "net.svg").read_text(encoding="utf-8")
        save_view(window, str(where / "net.png"), 2)
        assert not QImage(str(where / "net.png")).isNull()


def test_rf22_a_3d_view_is_exported_as_png_only():
    from PySide6.QtGui import QImage

    from _gui import folder
    from ogr_coreblock.ui.view3d.scene import rendering_available
    from ogr_infrablock.gui.export import save_view, svg_possible

    with program() as app, folder() as where:
        window = _window(app)
        window.set_view("multi")
        assert not svg_possible(window)
        window.actions_by_key["export_image"].trigger()
        dialog = window.export_dialog
        assert dialog.format.count() == 1
        dialog.reject()
        try:
            save_view(window, str(where / "multi.svg"))
            raise AssertionError("an SVG of a 3D view")
        except ValueError:
            pass
        if rendering_available():
            page = window.pages["multi"]
            page.resize(900, 600)
            save_view(window, str(where / "multi.png"), 2)
            image = QImage(str(where / "multi.png"))
            assert image.size() == page.size() * 2


# ------------------------------------------------------------ T17: windows of views and the spot bolts (RF-13, RF-23)


def test_rf23_a_window_of_views_shows_the_same_project_follows_it_and_closes_with_it():
    with program() as app:
        window = _window(app)
        window.set_view("perimeter")
        window.actions_by_key["new_view_window"].trigger()
        (views,) = window.view_windows
        assert views.isVisible() and views.current_view == "wedges3d" and views.document is window.document
        widget = views.pages["wedges3d"].views[0]
        assert widget.controls.isVisibleTo(widget)  # the controls of OGR-CoreBlock under the view (decision 4)
        assert len(widget.data().blocks) == 6
        # the main window keeps its own view
        assert window.current_view == "perimeter" and window.stack.currentWidget() is window.view
        # it follows the model
        window.run("settings_set", end_wedges=False)
        window.recompute()
        assert len(widget.data().blocks) == 4
        # its controls move its own wedges, and a refresh keeps them
        widget.controls.slider.setValue(50)
        window.refresh()
        assert widget.options().separation == 0.5 and window.view_state.separation == 0.0
        # its own views; «End Wedges» grey without end wedges
        index = views.selector.findData("ends")
        assert not views.selector.model().item(index).isEnabled()
        views.selector.activated.emit(views.selector.findData("stereonet"))
        assert views.current_view == "stereonet"
        # «Window» lists it under its project
        window._fill_window_menu()
        texts = [a.text() for a in window.menus["window"].actions()]
        assert texts[0] == "New View Window" and any(t.strip() == views.title() for t in texts)
        import shiboken6

        window.closing_quietly = True
        window.close()
        qapp().processEvents()
        assert not shiboken6.isValid(views) and window.view_windows == []  # closed and gone with its project


def test_rf13_edit_spot_bolts_lists_them_and_opens_their_dialog():
    with program() as app:
        window = _window(app)
        for key in ("edit_spot_bolts", "move_spot_bolts"):
            assert not window.actions_by_key[key].isEnabled()
            assert "no spot bolts" in window.actions_by_key[key].statusTip()
        window.run("support_add", kind="spot_bolts", item={"point": [277.5, 310.0], "length": 4.0})
        window.run("support_add", kind="end_spot_bolts", item={"point": [271.0, 312.0], "end": "far"})
        window.recompute()
        # change of 2026-12-11: the handles are for a 3D view; the list, anywhere (decision 42)
        assert not window.actions_by_key["move_spot_bolts"].isEnabled()
        assert window.actions_by_key["move_spot_bolts"].statusTip() == "Only in a 3D view"
        window.actions_by_key["edit_spot_bolts"].trigger()
        dialog = window.spot_bolts_dialog
        texts = [dialog.list.item(i).text() for i in range(dialog.list.count())]
        assert texts[0].startswith("Spot bolt 1: (277.50 m, 310.00 m)") and "offset 0.00 m" in texts[0]
        assert texts[1].startswith("End spot bolt 1 (far end)")
        dialog.list.setCurrentRow(0)
        dialog.edit()
        editor = window.support_dialog
        editor.offset.setValue(2.5)
        editor.accept()
        qapp().processEvents()
        assert window.document.project.section("support").spot_bolts[0].offset == 2.5
        assert "offset 2.50 m" in dialog.list.item(0).text()
        # in 3D, the bolt moved with it
        window.app.set_bolt_visibility("all")
        window.set_view("wedges3d")
        scene = window.scene()
        spot = next(b for b in scene.bolts if b.key[0] == "spot")
        assert abs(float(spot.start @ scene.frame[2]) - 2.5) < 1e-9


def test_change_rule3_the_snap_of_the_measure_is_a_submenu_of_view_and_in_the_menu_of_a_3d_view_while_measuring():
    """Change of 2026-12-11, decision 44: «Measure Snap» in «View», after «Length & Angles»; in the menu of a 3D view
    while measuring; grey out of a 3D view."""

    from PySide6.QtCore import QPoint

    with program() as app:
        window = _window(app)
        menu = window.snap_menu
        keys = ("snap_wedges", "snap_excavation", "snap_bolts")
        assert menu.menuAction() in window.menus["view"].actions() and menu.title() == "Measure Snap"
        assert [a for a in menu.actions()] == [window.actions_by_key[k] for k in keys]
        view = window.menus["view"].actions()
        assert view.index(window.actions_by_key["length_angles"]) < view.index(menu.menuAction()) < \
            view.index(window.actions_by_key["move_spot_bolts"])
        window.set_view("section")
        assert not any(window.actions_by_key[k].isEnabled() for k in keys)
        assert window.actions_by_key["snap_bolts"].statusTip() == "Only in a 3D view"
        window.set_view("wedges3d")
        qapp().processEvents()
        assert all(window.actions_by_key[k].isEnabled() and window.actions_by_key[k].isChecked() for k in keys)
        widget = window.pages["wedges3d"].views[0]
        view_input = next(v for v in window.view_inputs if v.widget is widget)
        view_input.context_menu(QPoint(5, 5))
        assert window.actions_by_key["snap_wedges"] not in view_input.menu.actions()
        window.actions_by_key["length_angles"].trigger()
        view_input.context_menu(QPoint(5, 5))
        assert all(window.actions_by_key[k] in view_input.menu.actions() for k in keys)
        window.end_measure()


# ------------------------------------------------------------ change of 2026-12-11 (2): the order of the rulers (T29)


def test_change2_rule3_rule7_the_rulers_are_an_order_of_view_grey_with_its_reason():
    from ogr_infrablock.gui.view3d_pages import ViewState

    assert ViewState().rulers  # on when a window opens (decision 51)
    with program() as app:
        window = app.new_project()
        action = window.actions_by_key["rulers_3d"]
        assert not action.isEnabled() and action.statusTip() == "Only in a 3D view"
        window.set_view("wedges3d")
        page = window.current_page()
        assert action.isEnabled() and action.isChecked() and page.views[0].options().show_rulers
        action.trigger()  # rule 7: off, the rulers leave the drawing
        assert not window.view_state.rulers and not page.views[0].options().show_rulers
        action.trigger()
        assert page.views[0].options().show_rulers
        window.run("excavation_set", plunge=30.0)
        window.recompute()
        assert not action.isEnabled() and action.statusTip() == (
            "The axis plunges 30°: a ruler would not give the coordinate; the status bar does")
        assert not page.views[0].options().show_rulers
