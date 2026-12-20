# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 011, decisions 59 to 62 (R01-08 of the Revision 01): the support in the 3D views, off screen — the shotcrete
(RF-4), the force diagrams and the intersections (RF-3), the menu and the double click of every bolt (RF-1, RF-2) and
its data tip (RF-6), with the tutorial of perimeter support of the reference program put through the API."""

from __future__ import annotations

import numpy as np
from _gui import program, qapp
from _reference import SUPPORT_TUTORIAL_POINTS
from test_view3d_pages import _widget, _window

from ogr_infrablock.gui.view3d_pages import FAILURE_COLOURS, SHOTCRETE_OPACITY, grey

START, END = (list(p) for p in SUPPORT_TUTORIAL_POINTS)


def _supported(app, shotcrete: bool = True):
    """The tutorial: the pattern of 5 m from (277.5, 306) to (264.5, 303) and, with ``shotcrete``, a layer between the
    same vertices."""

    window = _window(app)
    window.run("support_add", kind="patterns", item={"length": 5.0, "start": START, "end": END})
    if shotcrete:
        window.run("support_add", kind="shotcrete_layers", item={"start": START, "end": END})
    window.recompute()
    qapp().processEvents()
    return window


def _layers(widget) -> dict:
    return {s.key: s for s in widget.data().segments}


def test_decision61_the_shotcrete_is_drawn_translucent_in_its_colour_and_grey_with_the_grayscale():
    with program() as app:
        window = _supported(app)
        widget = _widget(window)
        colour = window.document.project.section("support").shotcrete_properties[0].colour
        shotcrete = [s for s in widget.data().surfaces if s.key.startswith("shotcrete")]
        assert len(shotcrete) == 1
        assert shotcrete[0].colour.lower() == colour.lower() and shotcrete[0].opacity == SHOTCRETE_OPACITY
        assert shotcrete[0].name == "Shotcrete: Shotcrete Property 1"
        window.actions_by_key["grayscale"].trigger()
        qapp().processEvents()
        shotcrete = [s for s in widget.data().surfaces if s.key.startswith("shotcrete")]
        assert shotcrete[0].colour == grey(colour)
        window.actions_by_key["grayscale"].trigger()
        # deleting the layer takes it away
        window.run("support_delete", items=[["shotcrete_layers", 1]])
        window.recompute()
        qapp().processEvents()
        assert not [s for s in widget.data().surfaces if s.key.startswith("shotcrete")]


def test_decision60_the_force_diagrams_and_the_intersections_are_drawn_with_their_wedges_when_asked():
    with program() as app:
        window = _supported(app, shotcrete=False)
        widget = _widget(window)
        actions = window.actions_by_key
        layers = _layers(widget)
        assert not any(k.startswith(("diagram", "cross")) for k in layers)
        assert actions["bolt_force_diagrams"].isEnabled() and not actions["bolt_force_diagrams"].isChecked()
        actions["bolt_force_diagrams"].trigger()
        qapp().processEvents()
        layers = _layers(widget)
        bolts = {k[len("bolts"):]: s for k, s in layers.items() if k.startswith("bolts") and k != "bolts"}
        diagrams = {k[len("diagram"):]: s for k, s in layers.items() if k.startswith("diagram")}
        assert set(diagrams) == set(bolts) == {"3", "6", "8"}
        for number, layer in diagrams.items():
            assert layer.block == f"w{number}"  # it moves with the wedge, as its bolts
            assert set(layer.colours) <= {c.lower() for c in FAILURE_COLOURS.values()} | set(FAILURE_COLOURS.values())
        # the mechanical bolt of the tutorial is limited by one mode all along: one colour
        assert len({c for layer in diagrams.values() for c in layer.colours}) == 1
        # the panel follows, with the legend of the colours
        panel = window.view_panel
        assert panel.diagrams.isChecked() and panel.legend.isVisibleTo(panel) and "Tensile" in panel.legend.text()
        actions["bolt_intersections"].trigger()
        qapp().processEvents()
        crosses = {k[len("cross"):]: s for k, s in _layers(widget).items() if k.startswith("cross")}
        assert set(crosses) == {"3", "6", "8"} and crosses["8"].block == "w8"
        acting = sum(len(widget.bolt_layers[f"bolts{n}"]) for n in ("3", "6", "8"))
        assert sum(len(s.starts) for s in crosses.values()) == 3 * acting  # three strokes each
        # from the panel, off again: the action follows and the legend goes
        panel.diagrams.setChecked(False)
        panel.crosses.setChecked(False)
        qapp().processEvents()
        assert not actions["bolt_force_diagrams"].isChecked() and not actions["bolt_intersections"].isChecked()
        assert not any(k.startswith(("diagram", "cross")) for k in _layers(widget))
        assert not panel.legend.isVisibleTo(panel)
        # out of a 3D view the two commands are grey with their reason (B6)
        window.set_view("section")
        assert not actions["bolt_force_diagrams"].isEnabled()
        assert actions["bolt_force_diagrams"].statusTip() == "Only in a 3D view"


def test_decision60_all_the_bolts_drawn_have_their_diagram_and_the_grayscale_turns_it_grey():
    with program() as app:
        window = _supported(app, shotcrete=False)
        widget = _widget(window)
        window.app.set_bolt_visibility("all")
        window.actions_by_key["bolt_force_diagrams"].trigger()
        qapp().processEvents()
        layers = _layers(widget)
        assert "diagram" in layers and layers["diagram"].block is None  # those that do not act: loose, as their bolts
        drawn = sum(len(s.starts) for k, s in layers.items() if k.startswith("bolts"))
        strokes = sum(len(s.starts) for k, s in layers.items() if k.startswith("diagram"))
        assert strokes == drawn * (41 + 1)  # 40 strokes of the diagram and the two that close it
        window.actions_by_key["grayscale"].trigger()
        qapp().processEvents()
        colours = {c for k, s in _layers(widget).items() if k.startswith("diagram") for c in s.colours}
        assert all(c == grey(c) for c in colours)
        window.actions_by_key["grayscale"].trigger()
        window.app.set_bolt_visibility("crossing")
        assert np.isfinite(window.scene().frame).all()


# ------------------------------------------------------------ decision 59: the menu and the double click of a bolt


def _side_view(window):
    """The side panel alone, every bolt drawn and no wedge in front of them (the bolts that do not act are loose)."""

    widget = _widget(window)
    widget.show_view("side")
    widget.canvas.resize(800, 600)
    window.app.set_bolt_visibility("all")
    window.view_state.wedges = "none"
    window.refresh()
    qapp().processEvents()
    return widget, next(v for v in window.view_inputs if v.widget is widget)


def _screen(widget, points):
    from PySide6.QtCore import QPoint
    from ogr_coreblock.ui.view3d.camera import project

    canvas = widget.canvas
    (x, y), = project(canvas.camera("single"), [np.mean(points, axis=0)], canvas.width(), canvas.height())[0]
    return QPoint(round(x), round(y))


def test_decision59_the_menu_of_a_bolt_of_a_pattern_in_3d_edits_deletes_and_gives_its_properties():
    with program() as app:
        window = _supported(app, shotcrete=False)
        widget, view_input = _side_view(window)
        bolt = next(b for b in widget.bolt_layers["bolts"] if b.key[0] == "pattern")

        def menu() -> list:
            view_input.context_menu(_screen(widget, [bolt.start, bolt.stop]))
            return [a for a in view_input.menu.actions() if not a.isSeparator()]

        texts = [a.text() for a in menu()]
        assert texts[:5] == ["Edit Bolt Pattern 1...", "Delete Bolt Pattern 1", "Bolt Properties...",
                             "Bolt Force Diagrams", "Bolt–Joint Intersections"], texts
        assert widget.segment_selection() is not None
        menu()[3].trigger()  # the force diagrams, from the menu of the bolt (the tutorial)
        assert window.view_state.force_diagrams
        menu()[0].trigger()
        qapp().processEvents()
        assert window.support_dialog.windowTitle() == "Edit Bolt Pattern"
        window.support_dialog.reject()
        qapp().processEvents()
        menu()[1].trigger()
        assert window.document.project.section("support").patterns == ()
        window.do_undo()
        assert len(window.document.project.section("support").patterns) == 1


def test_decision59_a_double_click_on_a_bolt_opens_its_dialog_and_elsewhere_maximizes_the_panel():
    from PySide6.QtCore import QEvent, QPointF, Qt
    from PySide6.QtGui import QMouseEvent

    with program() as app:
        window = _supported(app, shotcrete=False)
        widget, view_input = _side_view(window)
        bolt = next(b for b in widget.bolt_layers["bolts"] if b.key[0] == "pattern")

        def double(point) -> bool:
            event = QMouseEvent(QEvent.Type.MouseButtonDblClick, QPointF(point), QPointF(point),
                                Qt.MouseButton.LeftButton, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier)
            return view_input.eventFilter(widget.canvas, event)

        before = getattr(window, "support_dialog", None)
        assert double(_screen(widget, [bolt.start, bolt.stop]))
        qapp().processEvents()
        assert window.support_dialog is not before and window.support_dialog.windowTitle() == "Edit Bolt Pattern"
        window.support_dialog.reject()
        # away from the bolts the filter leaves it to the view (which maximizes a panel of the four)
        assert not double(_screen(widget, [1e4 * window.scene().frame[0]]))
