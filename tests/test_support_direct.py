# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 009, decisions 34 to 39 (R01-08 of the Revision 01): working on the support itself in the designers, off
screen — every bolt drawn (RF-7), the wedge cut as in 3D (RF-9), the data tip of a bolt (RF-6), the menus and the double
click (RF-1, RF-2), «Apply» (RF-5) and what the status bar says of a bolt that does not act (RF-8) — with the tutorials
of the reference program put through the API (the quick-start one with its support and its truncation)."""

from __future__ import annotations

import numpy as np
from _gui import program, qapp
from _reference import SUPPORT_TUTORIAL_POINTS, TRUNCATION_TUTORIAL_LINE
from test_support_window import _window

from ogr_infrablock.core.support import layout

START, END = (list(p) for p in SUPPORT_TUTORIAL_POINTS)


def _roof_point(window) -> list[float]:
    """The point of the contour nearest the centre of the region of the roof wedge [8] (in its face)."""

    data, _ = window.wedges_result()
    roof = next(w for w in data["wedges"] if w["number"] == 8)
    centre = np.mean(np.asarray(roof["outline"], dtype=float), axis=0)
    return list(layout.Contour(window.document.project.section("section").vertices).nearest(centre))


def _spot_bolts(window) -> None:
    """Six spot bolts as in the tutorial of intersecting tunnels: three that act on the roof wedge and three that do
    not (one short, one far along the axis, one pointing into the excavation)."""

    point = _roof_point(window)
    for item in ({"length": 10.0, "point": point}, {"length": 10.0, "point": point, "offset": 0.5},
                 {"length": 10.0, "point": point, "offset": -0.5}, {"length": 0.5, "point": point},
                 {"length": 10.0, "point": point, "offset": 1000.0},
                 {"length": 10.0, "point": point, "orientation": {"kind": "angle_x", "angle": 270.0}}):
        window.run("support_add", kind="spot_bolts", item=item)
    window.recompute()
    qapp().processEvents()


# ------------------------------------------------------------ T5: every bolt in the designers (RF-7), the cut (RF-9)


def test_decision36_the_designer_draws_every_bolt_the_idle_ones_faint_and_the_3d_views_keep_theirs():
    with program() as app:
        window = _window(app)
        _spot_bolts(window)
        window.actions_by_key["perimeter_designer"].trigger()
        bolts = window.view.scene.bolts
        assert len(bolts) == 6  # before, the three that act only: a bolt just put vanished
        assert [b[5] for b in bolts] == [True, True, True, False, False, False]
        window.view.grab()
        # the 3D views keep «Bolts Crossing Wedges»: the loose bolts are not drawn there
        window.set_view("wedges3d")
        qapp().processEvents()
        widget = window.pages["wedges3d"].views[0]
        assert "bolts" not in {s.key for s in widget.data().segments}
        assert window.actions_by_key["bolts_crossing"].isChecked()
        # the commands of «View» change the visibility of the view in front
        window.actions_by_key["bolts_all"].trigger()
        assert app.bolt_visibility() == "all" and app.designer_bolt_visibility() == "all"
        window.actions_by_key["bolts_none"].trigger()
        assert app.bolt_visibility() == "none" and app.designer_bolt_visibility() == "all"
        app.set_bolt_visibility("crossing")
        # out of a view that draws bolts, grey with the reason
        window.set_view("section")
        assert not window.actions_by_key["bolts_all"].isEnabled()
        assert window.actions_by_key["bolts_all"].statusTip() == "Only in a 3D view or a support designer"


def test_decision36_the_end_designer_draws_its_bolts_that_do_not_act_hollow():
    with program() as app:
        window = _window(app)
        data, _ = window.wedges_result()
        near = next(w for w in data["wedges"] if w["number"] == 9)
        centre = [float(v) for v in np.mean(np.asarray(near["outline"], dtype=float), axis=0)]
        window.run("support_add", kind="end_spot_bolts", item={"end": "near", "length": 30.0, "point": centre})
        window.run("support_add", kind="end_spot_bolts", item={"end": "near", "length": 0.05, "point": centre})
        window.recompute()
        window.actions_by_key["end_designer"].trigger()
        assert [p[4] for p in window.view.scene.points] == [True, False]
        window.view.grab()


def test_decision38_a_wedge_cut_by_a_truncation_surface_is_drawn_as_in_3d():
    with program() as app:
        window = _window(app)
        window.run("surface_set", kind="truncation", vertices=[list(p) for p in TRUNCATION_TUTORIAL_LINE])
        window.recompute()
        window.actions_by_key["perimeter_designer"].trigger()
        scene = window.view.scene
        data, _ = window.wedges_result()
        roof = next(w for w in data["wedges"] if w["number"] == 8)
        assert roof["truncated_by"] == ["truncation_surface"] and 8 in scene.cut
        assert [[list(p) for p in piece] for piece in scene.cut[8]] == [p["points"] for p in roof["pieces"]]
        assert set(scene.cut) == {8}  # the only wedge the surface cuts
        # its number by the point of the cut wedge nearest its apex: under the surface, not where the apex was
        label = next(lab for n, _, _, lab in scene.wedges if n == 8)
        assert label in [tuple(p) for p in scene.cut[8][0]] and label[1] <= TRUNCATION_TUTORIAL_LINE[0][1] + 1e-9
        # the pieces are the projection on the section of the wedge the 3D views draw
        solid = window.scene().wedge(8)
        flat = solid.vertices @ window.scene().frame[:2].T
        piece = np.asarray(scene.cut[8][0], dtype=float)
        assert all(np.linalg.norm(flat - p, axis=1).min() < 1e-6 for p in piece)
        assert layout.inside_section(piece, flat, tol=1e-6).all()
        # below the cut there is no wedge any more: a click there is not on the roof wedge
        from ogr_infrablock.gui.support_drawing import wedge_at

        outline = np.asarray(roof["outline"], dtype=float)
        top = outline[np.argmax(outline[:, 1])]
        assert top[1] > TRUNCATION_TUTORIAL_LINE[0][1]  # the apex was above the surface
        assert wedge_at(scene, float(top[0]), float(top[1]) - 1e-3) != 8
        window.view.grab()


# ------------------------------------------------------------ T6: the data tip of a bolt (RF-6)


def _tutorial(app):
    """The tutorial of perimeter support: the pattern of 5 m, mechanically anchored, 1.5 × 2.5 m, in MPa and MN as the
    tutorial."""

    window = _window(app)
    window.run("settings_set", units="metric_mpa")
    window.run("support_add", kind="patterns", item={"length": 5.0, "start": START, "end": END})
    window.recompute()
    qapp().processEvents()
    return window


def _tutorial_bolt(window) -> dict:
    """The bolt of the picture of a data tip of the tutorial (0.08 m in the wedge, 4.92 m anchored, 0.088 MN, 0.8754)."""

    from _reference import SUPPORT_TUTORIAL_BOLT as REF

    data, _ = window.wedges_result()
    bolt = min(data["bolts"], key=lambda b: abs(b["inside"] - REF["inside"]) + abs(b["force"] - 1000.0 * REF["force"]))
    assert abs(bolt["inside"] - REF["inside"]) < 0.005 and abs(bolt["anchored"] - REF["anchored"]) < 0.005
    assert abs(bolt["force"] - 1000.0 * REF["force"]) < 0.5 and abs(bolt["efficiency"] - REF["efficiency"]) < 5e-5
    return bolt


def test_decision62_the_tip_of_a_bolt_in_3d_gives_its_length_in_the_wedge_anchorage_force_and_efficiency():
    from ogr_ui.data_tip_mode import DataTipMode

    from ogr_infrablock.gui.data_tips import bolt_tip

    with program() as app:
        window = _tutorial(app)
        ref = _tutorial_bolt(window)
        segment = next(b for b in window.scene().bolts
                       if b.key[:4] == ("pattern", 0, ref["position"], ref["row"]) and b.wedge == ref["wedge"])
        text = bolt_tip(window, segment)
        assert "Wedge length 0.083 m · anchorage 4.917 m" in text, text
        assert "Force 0.08754 MN · efficiency 0.8754" in text, text
        assert "Acting on Roof [8] · failure: Tensile" in text, text
        app.set_data_tip_mode(DataTipMode.MINIMUM)
        assert bolt_tip(window, segment) == "Bolt: Bolt Property 1"
        app.set_data_tip_mode(DataTipMode.MAXIMUM)


def test_decision39_the_tip_of_a_bolt_in_the_designer_gives_a_line_for_each_wedge_it_acts_on():
    from ogr_infrablock.gui.data_tips import section_tip, support_tip

    with program() as app:
        window = _tutorial(app)
        ref = _tutorial_bolt(window)
        window.actions_by_key["perimeter_designer"].trigger()
        text = support_tip(window, "patterns", 0, ref["position"])
        line = next(t for t in text.splitlines() if "wedge length 0.083 m" in t)
        assert line.endswith(": wedge length 0.083 m, anchorage 4.917 m, 0.08754 MN, efficiency 0.8754, Tensile"), line
        # the cursor over that bolt of the designer gives it
        head, end = next(b[2:4] for b in window.view.scene.bolts if b[6] == ref["position"])
        middle = 0.5 * (np.asarray(head) + np.asarray(end))
        assert "wedge length 0.083 m" in section_tip(window, float(middle[0]), float(middle[1]))
        # a bolt of the pattern that acts on no wedge says so
        idle = next(b[6] for b in window.view.scene.bolts if not b[5])
        assert support_tip(window, "patterns", 0, idle).endswith("It acts on no wedge")


# ------------------------------------------------------------ T7: the menus and the double click in the designers


def _texts(menu) -> list[str]:
    return [a.text() for a in menu.actions() if not a.isSeparator()]


def _full(app):
    """The tutorial with its pattern, a spot bolt, its layer of shotcrete and a pressure on the floor."""

    window = _tutorial(app)
    window.run("support_add", kind="spot_bolts", item={"length": 4.0, "point": [277.5, 310.0]})
    window.run("support_add", kind="shotcrete_layers", item={"start": START, "end": END})
    contour = layout.Contour(window.document.project.section("section").vertices)
    s0, floor = contour.span(END, START)  # the floor, where the layer is not
    window.run("support_add", kind="pressures", item={"start": list(contour.at(s0 + 0.3 * floor)[0]),
                                                      "end": list(contour.at(s0 + 0.7 * floor)[0])})
    window.recompute()
    window.actions_by_key["perimeter_designer"].trigger()
    qapp().processEvents()
    return window


def _middle(path) -> tuple[float, float]:
    a, b = np.asarray(path[0], dtype=float), np.asarray(path[1], dtype=float)
    return tuple(float(v) for v in 0.5 * (a + b))


def test_decision34_the_menu_of_each_item_of_the_support_in_the_designer():
    with program() as app:
        window = _full(app)
        scene = window.view.scene
        bolt = next(b for b in scene.bolts if b[0] == "patterns")
        spot = next(b for b in scene.bolts if b[0] == "spot_bolts")
        layer, pressure = scene.layers[0], scene.pressures[0]
        texts = _texts(window.designer_menu(*_middle([bolt[2], bolt[3]])))
        assert texts[:3] == ["Edit Bolt Pattern 1...", "Delete Bolt Pattern 1", "Bolt Properties..."], texts
        texts = _texts(window.designer_menu(*_middle([spot[2], spot[3]])))
        assert texts[:3] == ["Edit Spot Bolt 1...", "Delete Spot Bolt 1", "Bolt Properties..."], texts
        texts = _texts(window.designer_menu(*_middle(layer[1][:2])))
        assert texts[:3] == ["Edit Shotcrete Layer 1...", "Delete Shotcrete Layer 1", "Shotcrete Properties..."]
        texts = _texts(window.designer_menu(*_middle(pressure[1][:2])))
        assert texts[:2] == ["Edit Pressure 1...", "Delete Pressure 1"] and "Shotcrete Properties..." not in texts
        # edit opens the dialog of the item; delete takes the whole pattern away in one step that undoes
        menu = window.designer_menu(*_middle([bolt[2], bolt[3]]))
        menu.actions()[0].trigger()
        qapp().processEvents()
        assert window.support_dialog.windowTitle() == "Edit Bolt Pattern"
        window.support_dialog.reject()
        menu.actions()[1].trigger()
        assert window.document.project.section("support").patterns == ()
        assert window.document.history.undo_name() == "Delete support"
        window.do_undo()
        assert len(window.document.project.section("support").patterns) == 1
        # «Bolt Properties...» is the command of the menu «Support»
        assert menu.actions()[2] is window.actions_by_key["bolt_properties"]


def test_decision34_away_from_the_support_the_menu_gives_the_commands_of_the_designer():
    with program() as app:
        window = _full(app)
        texts = _texts(window.designer_menu(10000.0, 10000.0))
        assert texts == ["Bolt Properties...", "Shotcrete Properties...", "Add Bolt Pattern...", "Add Spot Bolt...",
                         "Add Shotcrete Layer...", "Add Pressure..."]
        # over a bolt that crosses a wedge, the bolt's then the wedge's
        data, _ = window.wedges_result()
        apex = next(w for w in data["wedges"] if w["number"] == 8)["apex"]
        texts = _texts(window.designer_menu(apex[0], apex[1] - 0.2))
        assert texts == ["Edit Bolt Pattern 1...", "Delete Bolt Pattern 1", "Bolt Properties...",
                         "Scale Wedge Roof [8]..."], texts
        window.actions_by_key["end_designer"].trigger()
        texts = _texts(window.designer_menu(10000.0, 10000.0))
        assert texts == ["Bolt Properties...", "Shotcrete Properties...", "Add End Bolt Pattern...",
                         "Add End Spot Bolt...", "End Shotcrete and Pressure..."]
        # in the view of the section, none
        window.actions_by_key["opening_section_view"].trigger()
        assert window.designer_menu(10000.0, 10000.0) is None
    with program() as app:
        # over a wedge with no support under the cursor: the wedge's, then the designer's
        window = _window(app)
        window.actions_by_key["perimeter_designer"].trigger()
        texts = _texts(window.designer_menu(apex[0], apex[1] - 0.2))
        assert texts == ["Scale Wedge Roof [8]...", "Bolt Properties...", "Shotcrete Properties...",
                         "Add Bolt Pattern...", "Add Spot Bolt...", "Add Shotcrete Layer...", "Add Pressure..."]


def test_decision34_while_a_command_picks_the_menu_leaves_the_support_alone():
    with program() as app:
        window = _full(app)
        bolt = next(b for b in window.view.scene.bolts if b[0] == "patterns")
        window.do_delete_support()  # a command that picks items
        menu = window.designer_menu(*_middle([bolt[2], bolt[3]]))
        assert menu is None or not any("Bolt Pattern" in t for t in _texts(menu))
        window.do_cancel_command()


def test_decision34_of_two_patterns_on_top_of_each_other_the_menu_takes_the_nearest():
    with program() as app:
        window = _tutorial(app)
        window.run("support_add", kind="patterns", item={"length": 5.0, "start": START, "end": END,
                                                         "in_plane_spacing": 1.0, "offset": 1.0})
        window.recompute()
        window.actions_by_key["perimeter_designer"].trigger()
        scene = window.view.scene
        first = {tuple(np.round(b[2], 6)) for b in scene.bolts if b[1] == 0}
        second = next(b for b in scene.bolts if b[1] == 1 and tuple(np.round(b[2], 6)) not in first)
        texts = _texts(window.designer_menu(*_middle([second[2], second[3]])))
        assert texts[0] == "Edit Bolt Pattern 2...", texts
        common = next(b for b in scene.bolts if b[1] == 0)
        point = np.asarray(common[2]) + 0.3 * (np.asarray(common[3]) - np.asarray(common[2]))
        assert _texts(window.designer_menu(*point))[0] == "Edit Bolt Pattern 1..."


def test_decision34_a_double_click_on_an_item_opens_its_dialog():
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest

    with program() as app:
        window = _full(app)
        window.show()
        qapp().processEvents()
        layer = window.view.scene.layers[0]
        at = window.view.to_screen(*_middle(layer[1][:2]))
        before = getattr(window, "support_dialog", None)
        QTest.mouseDClick(window.view, Qt.MouseButton.LeftButton, pos=QPoint(round(at.x()), round(at.y())))
        qapp().processEvents()
        assert window.support_dialog is not before and window.support_dialog.windowTitle() == "Edit Shotcrete Layer"
        window.support_dialog.reject()
        qapp().processEvents()
        # away from the support, nothing opens
        dialog = window.support_dialog
        assert window.view.double_click(10000.0, 10000.0) is False and window.support_dialog is dialog
        window.hide()


# ------------------------------------------------------------ T8: «Apply» (RF-5)


def test_decision35_apply_changes_the_pattern_in_one_step_recomputes_and_leaves_the_dialog_open():
    from _reference import SUPPORT_TUTORIAL

    with program() as app:
        window = _tutorial(app)
        window.actions_by_key["perimeter_designer"].trigger()
        steps = len(window.document.history.steps())
        window.edit_support_item("patterns", 0)
        dialog = window.support_dialog
        assert dialog.apply_button is not None and dialog.apply_button.text() == "Apply"
        dialog.in_plane.set_internal(2.0)
        dialog.out_spacing.set_internal(2.0)
        dialog.apply_button.click()
        qapp().processEvents()
        assert dialog.isVisible() and len(window.document.history.steps()) == steps + 1
        assert window.document.history.undo_name() == "Edit bolt pattern"
        data, _ = window.wedges_result()
        fs = {w["number"]: w["fs"] for w in data["wedges"]}
        for number, expected in SUPPORT_TUTORIAL["mechanical 2 x 2"].items():  # recomputed, the dialog still open
            assert abs(fs[number] - expected) < 5e-4, (number, fs[number])
        # OK with nothing more to apply leaves no empty step
        dialog.accept()
        qapp().processEvents()
        assert len(window.document.history.steps()) == steps + 1
        # a value that does not do greys «Apply» with its reason, as OK
        window.edit_support_item("patterns", 0)
        dialog = window.support_dialog
        dialog.length.set_internal(0.0)
        dialog.gate()
        assert not dialog.apply_button.isEnabled() and dialog.apply_button.toolTip()
        dialog.reject()


def test_decision35_every_dialog_that_edits_has_apply_and_those_that_add_do_not():
    with program() as app:
        window = _full(app)
        data, _ = window.wedges_result()
        near = next(w for w in data["wedges"] if w["number"] == 9)
        centre = [float(v) for v in np.mean(np.asarray(near["outline"], dtype=float), axis=0)]
        window.run("support_add", kind="end_patterns", item={"point": centre})
        window.run("support_add", kind="end_spot_bolts", item={"end": "near", "point": centre})
        for kind in ("patterns", "spot_bolts", "shotcrete_layers", "pressures", "end_patterns", "end_spot_bolts"):
            window.edit_support_item(kind, 0)
            assert window.support_dialog.apply_button is not None, kind
            window.support_dialog.reject()
            qapp().processEvents()
        window.do_add_bolt_pattern()
        assert window.support_dialog.apply_button is None
        window.support_dialog.reject()


# ------------------------------------------------------------ T9: a bolt put that does not act (RF-8)


def test_decision37_the_status_bar_says_why_a_bolt_just_put_does_not_act():
    with program() as app:
        app.set_auto_compute(True)
        window = _window(app)
        window.actions_by_key["perimeter_designer"].trigger()
        point = _roof_point(window)
        bar = window.statusBar()

        def put(**item) -> str:
            bar.clearMessage()
            window.run_support("support_add", kind="spot_bolts", item={"point": point, **item})
            qapp().processEvents()
            return bar.currentMessage()

        assert put(length=0.5) == "Spot bolt 1 does not act: it ends inside Roof [8], without anchorage"
        assert put(length=10.0, offset=1000.0) == ("Spot bolt 2 does not act: it crosses Roof [8] in the section, not "
                                                   "in 3D (the wedge does not reach it)")
        assert put(length=10.0, orientation={"kind": "angle_x", "angle": 270.0}) == \
            "Spot bolt 3 does not act: it crosses no wedge"
        assert "does not act" not in put(length=10.0)  # it acts: nothing to say
        # editing one so that it acts no longer says it too
        bar.clearMessage()
        window.run_support("support_edit", kind="spot_bolts", number=4, item={"length": 0.5})
        assert bar.currentMessage().startswith("Spot bolt 4 does not act: it ends inside Roof [8]")


def test_decision37_without_auto_compute_it_is_said_after_compute():
    with program() as app:
        app.set_auto_compute(False)
        window = _window(app)
        window.actions_by_key["perimeter_designer"].trigger()
        bar = window.statusBar()
        bar.clearMessage()
        window.run_support("support_add", kind="spot_bolts", item={"point": _roof_point(window), "length": 0.5})
        assert "does not act" not in bar.currentMessage()
        window.recompute()
        assert bar.currentMessage().startswith("Spot bolt 1 does not act: it ends inside Roof [8]")
        app.set_auto_compute(True)


# ------------------------------------------------------------ T10: the tutorial of perimeter support, by the menus
# of the support itself (the validation of R01-08)


def test_r01_08_the_support_tutorial_without_the_menu_support_after_the_pattern():
    """The tutorial of perimeter support of the reference program: after the pattern, every step by the menus of the
    support itself (the bolt in 3D, the designer away from the support, the layer), never the menu «Support»; the
    factors of safety of its pictures at each step (spec 009, its validation)."""

    from _reference import SUPPORT_TUTORIAL
    from ogr_coreblock.support import BoltType
    from PySide6.QtWidgets import QPushButton

    from test_view3d_support import _screen

    def check(case: str) -> None:
        data, current = window.wedges_result()
        assert current
        fs = {w["number"]: w["fs"] for w in data["wedges"]}
        for number, expected in SUPPORT_TUTORIAL[case].items():
            assert abs(fs[number] - expected) < 5e-4, (case, number, fs[number])

    def actions(menu) -> dict:
        return {a.text(): a for a in menu.actions() if not a.isSeparator()}

    with program() as app:
        app.set_auto_compute(True)
        window = _tutorial(app)  # the pattern, put with «Support → Add Bolt Pattern...»
        check("mechanical 1.5 x 2.5")
        opened = []  # from here on, the menu «Support» is never opened
        window.menus["support"].aboutToShow.connect(lambda: opened.append(True))
        # 3D: the menu of a bolt of the pattern edits its spacing
        window.set_view("wedges3d")
        qapp().processEvents()
        widget = window.pages["wedges3d"].views[0]
        widget.show_view("side")
        widget.canvas.resize(800, 600)
        window.app.set_bolt_visibility("all")
        window.view_state.wedges = "none"
        window.refresh()
        view_input = next(v for v in window.view_inputs if v.widget is widget)
        bolt = next(b for b in widget.bolt_layers["bolts"] if b.key[0] == "pattern")
        view_input.context_menu(_screen(widget, [bolt.start, bolt.stop]))
        actions(view_input.menu)["Edit Bolt Pattern 1..."].trigger()
        dialog = window.support_dialog
        dialog.in_plane.set_internal(2.0)
        dialog.out_spacing.set_internal(2.0)
        dialog.accept()
        qapp().processEvents()
        check("mechanical 2 x 2")
        # 3D: the menu of a bolt gives its properties: a swellex
        bolt = next(b for b in widget.bolt_layers["bolts"] if b.key[0] == "pattern")
        view_input.context_menu(_screen(widget, [bolt.start, bolt.stop]))
        actions(view_input.menu)["Bolt Properties..."].trigger()
        dialog = window.bolt_dialog
        dialog.editor.kind_combo.setCurrentIndex(dialog.editor.kind_combo.findData(BoltType.SWELLEX))
        dialog.accept()
        qapp().processEvents()
        # the designer, away from the support: add the layer of shotcrete between the same vertices
        window.actions_by_key["perimeter_designer"].trigger()
        menu = window.designer_menu(10000.0, 10000.0)
        actions(menu)["Add Shotcrete Layer..."].trigger()
        window.support_dialog.accept()
        qapp().processEvents()
        window.view.picked.emit(*START)
        window.view.picked.emit(*END)
        qapp().processEvents()
        check("swellex 2 x 2, shotcrete 1 MPa")
        # the menu of the layer: its properties (a second of 0.5 MPa), then the layer with it
        layer = window.view.scene.layers[0]
        middle = _middle(layer[1][:2])
        actions(window.designer_menu(*middle))["Shotcrete Properties..."].trigger()
        dialog = window.shotcrete_dialog
        dialog.findChild(QPushButton, "add_shotcrete").click()
        dialog.editor.strength.set_internal(500.0)
        dialog.accept()
        qapp().processEvents()
        actions(window.designer_menu(*middle))["Edit Shotcrete Layer 1..."].trigger()
        dialog = window.support_dialog
        dialog.prop.setCurrentIndex(1)
        dialog.accept()
        qapp().processEvents()
        check("swellex 2 x 2, shotcrete 0.5 MPa")
        assert opened == []
