# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What the main window does with its views (spec 011, RF-1, RF-2, RF-6 to RF-8, RF-11 to RF-19, RF-22, RF-23; plan,
«Selector»).

A mixin of :class:`~ogr_infrablock.gui.main_window.MainWindow`, as the others. The central area is a stack: the view
of the section (with the modes of the two designers of spec 009, Ctrl+1, Ctrl+7, Ctrl+8) and the pages of this spec,
each made the first time it is chosen (decision 3: VTK takes a moment). Each view is a checkable action of «View» with
its shortcut and an entry of a drop-down of the tool bar, grey with its reason (B6). The window keeps what it shows of
the 3D views (``view_state``: which wedges, the separation, the contours, the measure) and the scene of the core
(``core.views.scene``) of the model in use, made again only when the project or its result change.
"""

from __future__ import annotations

import numpy as np
from PySide6.QtCore import Qt
from PySide6.QtGui import QStandardItemModel
from PySide6.QtWidgets import QComboBox, QMenu

from ogr_ui.i18n import tr

from ogr_infrablock.core.project.document import State
from ogr_infrablock.core.wedges.analysis import KEY
from ogr_infrablock.gui.actions import gate

#: the views of the selector in its order (RF-1): key, its English name and its action
VIEWS: tuple[tuple[str, str, str], ...] = (
    ("section", "Opening Section", "opening_section_view"),
    ("stereonet", "Stereonet", "stereonet_view"),
    ("wedges3d", "3D Wedge View", "wedge_view_3d"),
    ("multi", "Multi Perspective", "multi_perspective"),
    ("ends", "End Wedges", "end_wedges_view"),
    ("front_perspective", "Front, Perspective", "front_perspective"),
    ("perimeter", "Perimeter Support Designer", "perimeter_designer"),
    ("end", "End Support Designer", "end_designer"),
    # spec 013, RF-10: the plot of the axis (Ctrl+9); spec 012, RF-14: the probability view (Ctrl+0)
    ("axis_plot", "Tunnel Axis Plot", "tunnel_axis_plot"),
    ("probability", "Probability View", "probability_view"),
    # spec 014, RF-1: the report (Ctrl+I)
    ("report", "Info Viewer", "info_viewer"),
)
#: the views that are modes of the view of the section (spec 009)
SECTION_VIEWS = ("section", "perimeter", "end")
#: the parts of the model the 3D scene draws besides the result (the excavation, its axis and mode, its surfaces, its
#: bolts)
SCENE_PARTS = ("section", "excavation", "analysis", "boundaries", "support")
#: the views that show the wedges in 3D
VIEWS_3D = ("wedges3d", "multi", "ends", "front_perspective")
#: decision 57 (R01-07): the views whose wedges «Wedge Visibility» chooses: the 3D views and the perimeter designer
VISIBILITY_VIEWS = VIEWS_3D + ("perimeter",)
#: the submenus of «View» of what the panel of the view chooses (rule 3); the contours are the group «Contours» itself
#: (spec 001, decision 64)
SUBMENU_TITLES = {"wedges": "Wedge Visibility", "failure": "Bolt Failure Mode"}
#: the commands of what the measure snaps to (change of 2026-12-11, decision 44), in «Measure» (spec 001, decision 64)
SNAP_COMMANDS = ("snap_wedges", "snap_excavation", "snap_bolts")
#: the commands of «View» that act on a 3D view (grey elsewhere, B6)
VIEW_COMMANDS = ("previous_view", "four_views", "view_perspective", "view_plan", "view_front", "view_side",
                 "reset_rotation", "north_up", "reset_translation", "contour_options", "length_angles",
                 "animation")


class ViewsWindow:
    """The views' part of the main window."""

    def _build_views(self) -> None:
        from ogr_infrablock.gui.view3d_pages import ViewState

        self.current_view = "section"
        self.view_state = ViewState()
        self.pages: dict = {}
        self.view_windows: list = []
        self._scene_key = None
        self._scene = None
        self.view_selector = QComboBox()
        self.view_selector.setObjectName("view_selector")
        self.view_selector.setToolTip(tr("The view shown: the same as the actions of «View»"))
        self.view_selector.activated.connect(lambda index: self.set_view(self.view_selector.itemData(index)))
        self.toolbar.addSeparator()
        self.toolbar.addWidget(self.view_selector)
        self._fill_selector()
        self.view_inputs: list = []
        self.contour_note = ""
        from ogr_infrablock.gui.view_panel import ViewPanel

        self.view_panel = ViewPanel(self)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.view_panel)
        self.splitDockWidget(self.axis_panel, self.view_panel, Qt.Orientation.Vertical)
        self.actions_by_key["show_view_panel"].setChecked(True)
        self.view.cursor_moved.connect(self._section_tip)
        self._build_view_submenus()

    def _fill_selector(self) -> None:
        selector = self.view_selector
        selector.blockSignals(True)
        selector.clear()
        for key, text, _action in VIEWS:
            selector.addItem(tr(text), key)
        selector.blockSignals(False)

    # -------------------------------------------------------- what the views read

    def display(self):
        """The display options of the project (RF-19)."""

        return self.document.project.section("views").display

    def scene(self):
        """The 3D scene of the project and its result «wedges» when it belongs to the model in use (decision 33):
        made again only when one of them changes."""

        from ogr_infrablock.core.views.scene import build_scene

        document = self.document
        project = document.project
        result = document.results.get(KEY)
        current = result is not None and result.data is not None and document.state_of(KEY) is State.CURRENT
        # spec 012, decision 25: the wedges of a sample picked take the place of the mean ones
        picked = self.picked_wedges() if hasattr(self, "picked_wedges") else None
        if picked is not None:
            result, current = picked, True
        data = (picked if picked is not None else dict(result.data)) if current else None
        # what the scene is made of: the result, and the parts of the model it draws besides the wedges
        key = (result if current else None,) + tuple(project.section(k) for k in SCENE_PARTS)
        if self._scene_key is None or any(a is not b for a, b in zip(key, self._scene_key)):
            self._scene = build_scene(project, data)
            self._scene_key = key
        return self._scene

    def contour_layers(self, scene) -> list:
        """RF-17: the faces with contours of the wedges of ``scene`` (none until the user asks)."""

        from ogr_infrablock.gui.contours import contour_layers

        return contour_layers(self, scene)

    def wedge_tip(self, wedge) -> str:
        """RF-18: the data tip of a wedge in 3D, as «View → Data Tips» says."""

        from ogr_infrablock.gui.data_tips import wedge_tip

        return wedge_tip(self, wedge.data)

    # -------------------------------------------------------- the selector (RF-1, RF-11)

    def view_reasons(self) -> dict[str, str]:
        """Why each view cannot be shown now ("" when it can): the designers (spec 009) and «End Wedges» without
        end wedges (RF-11)."""

        reasons = {key: "" for key, _text, _action in VIEWS}
        reasons.update(self._support_reasons())
        reasons["probability"] = self.probability_reason()  # spec 012: with a probabilistic result
        if not self.document.project.section("analysis").end_wedges:
            from ogr_infrablock.core.messages import say
            from ogr_infrablock.gui.said import text_of

            reasons["ends"] = text_of(say("support.no_ends"))
        return reasons

    def set_view(self, key: str) -> bool:
        """Show the view ``key`` (RF-1); one that cannot be shown says why and nothing changes."""

        reason = self.view_reasons().get(key, "")
        if reason:
            self.statusBar().showMessage(reason, 8000)
            self._show_views()
            return False
        if key in SECTION_VIEWS:
            self.current_view = key
            self.stack.setCurrentWidget(self.view)
            return self.set_view_mode(key)
        page = self.page(key)
        self.current_view = key
        self.stack.setCurrentWidget(page)
        self.refresh()
        return True

    def show_saved_view(self) -> None:
        """Spec 001, decision 63 (R01-11, RF-2): the view the project was saved in; one that cannot be shown now leaves
        the section and says why on the status bar (``set_view``)."""

        view = self.document.window.get("view", "section")
        if view != self.current_view and view in {key for key, _text, _action in VIEWS}:
            self.set_view(view)

    def show_section_page(self) -> None:
        """The view of the section in front (a drawing command or a designer takes the window there)."""

        if self.current_view not in SECTION_VIEWS:
            self.current_view = self.view_mode
        self.stack.setCurrentWidget(self.view)

    def page(self, key: str):
        """The page of view ``key``, made the first time (decision 3)."""

        if key not in self.pages:
            self.pages[key] = make_page(self, key)
            self.stack.addWidget(self.pages[key])
        return self.pages[key]

    def current_page(self):
        return self.pages.get(self.current_view) if self.current_view not in SECTION_VIEWS else None

    def _show_views(self) -> None:
        """After every change: the actions and the selector as the views are (B6), and the page in front redrawn."""

        if not hasattr(self, "view_selector"):
            return
        if self.current_view in SECTION_VIEWS and self.current_view != self.view_mode:
            self.current_view = self.view_mode
        reasons = self.view_reasons()
        if reasons.get(self.current_view):
            self.current_view = "section"
            self.stack.setCurrentWidget(self.view)
        model = self.view_selector.model()
        for index, (key, _text, action_key) in enumerate(VIEWS):
            action = self.actions_by_key[action_key]
            action.setChecked(key == self.current_view)
            if key not in SECTION_VIEWS[1:]:
                gate(action, not reasons[key], reasons[key])
            if isinstance(model, QStandardItemModel):
                item = model.item(index)
                item.setEnabled(not reasons[key])
                item.setToolTip(reasons[key])
        self.view_selector.blockSignals(True)
        self.view_selector.setCurrentIndex([k for k, _t, _a in VIEWS].index(self.current_view))
        self.view_selector.blockSignals(False)
        page = self.current_page()
        if page is not None:
            page.refresh()
        for window in list(self.view_windows):
            window.refresh()
        three_d = self.current_view in VIEWS_3D
        why = tr("Only in a 3D view")
        for key in VIEW_COMMANDS:
            gate(self.actions_by_key[key], three_d, why)
        view = page.active_view() if three_d and page is not None else None
        self.actions_by_key["four_views"].setChecked(view is not None and view.options().layout == "quad")
        state = self.view_state
        chooses = self.current_view in VISIBILITY_VIEWS  # decision 57: the perimeter designer too
        gate(self.actions_by_key["show_all_wedges"], chooses and state.wedges != "all",
             tr("Only in a 3D view or the perimeter support designer") if not chooses else tr("Every wedge is shown"))
        from ogr_ui.data_tip_mode import DataTipMode

        self.actions_by_key["grayscale"].setChecked(self.display().grayscale)
        support = self.document.project.section("support")
        spots = bool(support.spot_bolts or support.end_spot_bolts)
        no_spots = tr("There are no spot bolts: add one in a support designer")
        gate(self.actions_by_key["edit_spot_bolts"], spots, no_spots)
        gate(self.actions_by_key["move_spot_bolts"], spots and three_d, no_spots if not spots else why)
        if state.moving_spots and not (spots and three_d):  # the handles go with their view or their bolts
            state.moving_spots = False
        self.actions_by_key["move_spot_bolts"].setChecked(state.moving_spots)
        if getattr(self, "spot_bolts_dialog", None) is not None:
            self.spot_bolts_dialog.fill()
        if self.measuring() and not three_d:  # a measure ends with its view
            self._measuring = False
            self.view_state.measure = []
        self.actions_by_key["length_angles"].setChecked(self.measuring())
        # change of 2026-12-11 (2), decisions 50, 51: the rulers, grey out of a 3D view or with an inclined axis
        from ogr_infrablock.gui.view3d_pages import rulers_reason

        tilted = rulers_reason(self.document.project)
        gate(self.actions_by_key["rulers_3d"], three_d and not tilted, why if not three_d else tilted)
        self.actions_by_key["rulers_3d"].setChecked(state.rulers and not tilted)
        # decision 60 (R01-08, RF-3): the force diagrams and the intersections, in the 3D views
        for key, on in (("bolt_force_diagrams", state.force_diagrams), ("bolt_intersections", state.intersections)):
            gate(self.actions_by_key[key], three_d, why)
            self.actions_by_key[key].setChecked(on)
        mode = self.app.data_tip_mode()
        for key, value in (("data_tips_max", DataTipMode.MAXIMUM), ("data_tips_min", DataTipMode.MINIMUM),
                           ("data_tips_none", DataTipMode.NONE)):
            self.actions_by_key[key].setChecked(mode is value)
        self.view_panel.show_view()
        self._show_view_submenus()

    def start_command(self, command) -> None:
        """A drawing command draws on the view of the section: it comes to the front."""

        self.show_section_page()
        super().start_command(command)

    # -------------------------------------------------------- the mouse over a 3D view (RF-8, RF-14, RF-16)

    def watch_view(self, widget) -> None:
        """Hear the wheel, the cursor and the clicks of a new 3D view (``gui.view3d_input``)."""

        from ogr_infrablock.gui.view3d_input import ViewInput

        self.view_inputs.append(ViewInput(self, widget))
        # change of 2026-12-11: the handles of the spot bolts and of the measure (decisions 42 and 44)
        widget.handle_moved.connect(lambda key, point, w=widget: self.handle_moved(w, key, point))
        widget.handle_released.connect(lambda key, point, w=widget: self.handle_released(w, key, point))
        widget.handle_cancelled.connect(lambda key, w=widget: self.handle_cancelled(w, key))

    def show_view_coordinates(self, widget, pos) -> None:
        """RF-8: the local coordinates of the cursor in a panel of the plan, the front or the side."""

        from ogr_infrablock.gui.view3d_input import coordinates_text

        self.statusBar().coord_label.setText(coordinates_text(self, widget.canvas, pos))

    def _build_view_submenus(self) -> None:
        """Rule 3: what the panel of the view chooses is in «View» too: the wedges shown, the mode of failure of the
        bolts shown and the contours, each a list of checkable entries (B7). Spec 001, decision 64 (R01-11, RF-5): in
        their group of «View» — the wedges shown in «3D View» after «Show All Wedges», the mode of failure in «Bolts»
        after the bolts drawn, the contours in «Contours» before its commands (no submenu of their own: the
        group is theirs). What the measure snaps to is in «Measure» (the table of actions)."""

        from PySide6.QtGui import QAction, QActionGroup

        from ogr_infrablock.gui.view3d_pages import WEDGE_VISIBILITY, WEDGE_VISIBILITY_TEXTS
        from ogr_infrablock.gui.view_panel import CONTOUR_TEXTS, FAILURE_TEXTS

        groups = self.view_menus
        self.view_submenus = {}
        for name, choices, choose, group_key, before_key in (
                ("wedges", [(k, WEDGE_VISIBILITY_TEXTS[k]) for k in WEDGE_VISIBILITY], self.set_wedge_visibility,
                 "view3d", "rulers_3d"),
                ("failure", list(FAILURE_TEXTS.items()), self.set_bolt_failure, "bolts", "bolt_force_diagrams"),
                ("contour", list(CONTOUR_TEXTS.items()), self.set_contour, "contours", "contour_central")):
            group_menu = groups[group_key]
            before = self.actions_by_key[before_key]
            if name == "contour":  # the group «Contours» is the list itself
                submenu = group_menu
            else:
                submenu = QMenu(tr(SUBMENU_TITLES[name]), group_menu)
                submenu.setObjectName(f"menu_{name}")
                group_menu.insertMenu(before, submenu)
            box = QActionGroup(submenu)
            entries = {}
            for key, text in choices:
                action = QAction(tr(text), submenu)
                action.setCheckable(True)
                action.setData(key)
                action.triggered.connect(lambda _=False, c=choose, k=key: c(k))
                box.addAction(action)
                if name == "contour":
                    submenu.insertAction(before, action)
                else:
                    submenu.addAction(action)
                entries[key] = action
            self.view_submenus[name] = (submenu, entries)
        self.snap_menu = groups["measure"]

    def _show_view_submenus(self) -> None:
        state = self.view_state
        three_d = self.current_view in VIEWS_3D
        for key in SNAP_COMMANDS:
            self.actions_by_key[key].setChecked(key[len("snap_"):] in state.snap)
            gate(self.actions_by_key[key], three_d, tr("Only in a 3D view"))
        reason = self.contour_central_reason()
        self.actions_by_key["contour_central"].setChecked(state.central)
        gate(self.actions_by_key["contour_central"], not reason, reason)
        chooses = self.current_view in VISIBILITY_VIEWS  # decision 57: the perimeter designer too
        for name, current in (("wedges", state.wedges), ("failure", state.bolt_failure), ("contour", state.contour)):
            submenu, entries = self.view_submenus[name]
            for key, action in entries.items():
                action.setChecked(key == current)
                if name == "wedges":
                    gate(action, chooses, tr("Only in a 3D view or the perimeter support designer"))
                else:
                    gate(action, three_d, tr("Only in a 3D view"))

    def _section_tip(self, x: float, y: float) -> None:
        """RF-18: the data tip of what is under the cursor in the view of the section or a designer."""

        from PySide6.QtGui import QCursor
        from PySide6.QtWidgets import QToolTip

        from ogr_infrablock.gui.data_tips import section_tip

        text = section_tip(self, x, y)
        if text != self.view.tip_text:
            self.view.tip_text = text
            if text:
                QToolTip.showText(QCursor.pos(), text, self.view)
            else:
                QToolTip.hideText()

    # -------------------------------------------------------- the panel of the view (RF-12 to RF-14)

    def _views_now(self) -> list:
        page = self.current_page()
        return list(page.views) if page is not None else []

    def set_wedge_visibility(self, mode: str) -> None:
        """RF-12: which wedges the 3D views show; «chosen» starts with those shown now."""

        state = self.view_state
        if mode == "chosen" and not state.chosen:
            from ogr_infrablock.gui.view3d_pages import shown_wedge

            design_fs = self.document.project.section("analysis").design_fs
            state.chosen = {w.number for w in self.scene().wedges if w.drawable and shown_wedge(w, state, design_fs)}
        state.wedges = mode
        self._apply_view_options()

    def visible_choices(self) -> list[tuple[int, str]]:
        """Decision 57: the wedges «Chosen Wedges» ticks, (number, «Roof [8]»): those the 3D views can draw."""

        from ogr_infrablock.gui.wedge_fields import wedge_title

        return [(w.number, wedge_title(w.data)) for w in self.scene().wedges if w.drawable]

    def show_end_wedges(self, ends) -> None:
        """Decision 57: the end wedges the end support designer shows, from the panel (as «View»)."""

        self._show_ends(tuple(ends))

    def wedge_drawn(self, wedge: dict) -> bool:
        """Decision 57: whether the perimeter designer draws ``wedge`` (a wedge of the result) with the wedges chosen
        in «Wedge Visibility»; the rule is the core's, as in the 3D views."""

        from types import SimpleNamespace

        from ogr_infrablock.core.views.visibility import wedge_shown

        state = self.view_state
        solid = SimpleNamespace(number=wedge["number"], kind=wedge["kind"], valid=wedge["valid"], data=wedge)
        return wedge_shown(solid, state.wedges, state.chosen, self.document.project.section("analysis").design_fs)

    def choose_wedge(self, number: int, shown: bool) -> None:
        state = self.view_state
        (state.chosen.add if shown else state.chosen.discard)(number)
        state.wedges = "chosen"
        self._apply_view_options()

    def set_bolt_failure(self, failure) -> None:
        """RF-13 (decision 19): only the bolts that act with this mode of failure (None: every bolt)."""

        self.view_state.bolt_failure = failure
        self.refresh()

    def set_separation(self, value: float) -> None:
        """RF-14: the separation of the wedges, from −1 to 1 of the diagonal of the wedges."""

        self.view_state.separation = max(-1.0, min(1.0, float(value)))
        self._apply_view_options()

    def step_separation(self, delta: float) -> None:
        """RF-14: Shift or Ctrl and the wheel (decision 21)."""

        self.set_separation(self.view_state.separation + delta)

    def _apply_view_options(self) -> None:
        page = self.current_page()
        if page is not None:
            page.apply_options()
        if self.current_view == "perimeter":  # decision 57: the designer draws the wedges chosen
            self._update_scene()
        self.view_panel.show_view()
        self._show_view_submenus()
        self._show_views_quietly()

    def _show_views_quietly(self) -> None:
        """The actions that follow the panel, without redrawing the views."""

        from ogr_infrablock.gui.actions import gate as _gate

        state = self.view_state
        chooses = self.current_view in VISIBILITY_VIEWS
        _gate(self.actions_by_key["show_all_wedges"], chooses and state.wedges != "all",
              tr("Only in a 3D view or the perimeter support designer") if not chooses else
              tr("Every wedge is shown"))

    def fill_view_menu(self, menu, number) -> None:
        """RF-12 (spec 010, RF-10): the commands of the window in the menu of a 3D view; over a wedge, its own."""

        if number is not None:
            wedge = self.scene().wedge(number)
            if wedge is not None and wedge.kind is not None:
                from ogr_infrablock.gui.wedge_fields import wedge_title

                scale = menu.addAction(tr("Scale Wedge {wedge}...").format(wedge=wedge_title(wedge.data)))
                scale.triggered.connect(lambda _=False, n=number: self.do_scale_wedges(n))
                gate(scale, self.actions_by_key["scale_wedges"].isEnabled(),
                     self.actions_by_key["scale_wedges"].statusTip())
                hide = menu.addAction(tr("Hide Wedge {wedge}").format(wedge=wedge_title(wedge.data)))
                hide.triggered.connect(lambda _=False, n=number: self.hide_wedge(n))
        for key in ("show_all_wedges", "reset_translation", "reset_rotation", "north_up", "move_spot_bolts"):
            if self.actions_by_key[key] not in menu.actions():  # over a spot bolt it is already at the top
                menu.addAction(self.actions_by_key[key])
        if self.measuring():  # decision 44: the snap of the measure, while measuring (the reference: right click)
            menu.addSeparator()
            for key in SNAP_COMMANDS:
                menu.addAction(self.actions_by_key[key])

    def _snap(self, name: str, on: bool) -> None:
        """Decision 44: the measure snaps, or not, to the vertices of the wedges, the excavation or the bolts."""

        if on:
            self.view_state.snap.add(name)
        else:
            self.view_state.snap.discard(name)
        self.refresh()

    def do_snap_wedges(self, on: bool) -> None:
        self._snap("wedges", on)

    def do_snap_excavation(self, on: bool) -> None:
        self._snap("excavation", on)

    def do_snap_bolts(self, on: bool) -> None:
        self._snap("bolts", on)

    def hide_wedge(self, number: int) -> None:
        """RF-12: the other wedges shown now stay; this one goes."""

        from ogr_infrablock.gui.view3d_pages import shown_wedge

        state = self.view_state
        design_fs = self.document.project.section("analysis").design_fs
        state.chosen = {w.number for w in self.scene().wedges if w.drawable and shown_wedge(w, state, design_fs)}
        state.chosen.discard(number)
        state.wedges = "chosen"
        self._apply_view_options()

    def do_show_all_wedges(self) -> None:
        self.view_state.wedges = "all"
        self._apply_view_options()

    def do_reset_translation(self) -> None:
        """RF-14: every wedge back to its place: no separation and no drag."""

        self.view_state.separation = 0.0
        for widget in self._views_now():
            widget.reset_separation()
        self._apply_view_options()

    def do_show_view_panel(self, shown: bool) -> None:
        self.view_panel.setVisible(shown)

    # -------------------------------------------------------- View: the 3D views (RF-7)

    def _active_view(self):
        page = self.current_page()
        return page.active_view() if page is not None else None

    def do_previous_view(self) -> None:
        view = self._active_view()
        if view is not None:
            view.previous_view()

    def do_four_views(self, on: bool) -> None:
        from dataclasses import replace

        view = self._active_view()
        if view is not None:
            view.set_options(replace(view.options(), layout="quad" if on else "single"))
        self._show_views()

    def _show_one(self, name: str) -> None:
        view = self._active_view()
        if view is not None:
            view.show_view(name)
        self._show_views()

    def do_view_perspective(self) -> None:
        self._show_one("perspective")

    def do_view_plan(self) -> None:
        self._show_one("plan")

    def do_view_front(self) -> None:
        self._show_one("front")

    def do_view_side(self) -> None:
        self._show_one("side")

    def do_reset_rotation(self) -> None:
        from ogr_infrablock.gui.view3d_pages import reset_rotation

        view = self._active_view()
        if view is not None:
            reset_rotation(view)

    def do_north_up(self) -> None:
        from ogr_infrablock.gui.view3d_pages import north_up

        view = self._active_view()
        if view is not None:
            north_up(view)

    # -------------------------------------------------------- View: the display options (RF-19)

    def do_display_options(self) -> None:
        """RF-19: «Display Options»; accepted, one step «Display options»."""

        from PySide6.QtCore import Qt as _Qt

        from ogr_infrablock.gui.display_dialog import DisplayDialog

        dialog = DisplayDialog(self, self.display(), self.app.save_display_defaults,
                               lambda: self.app.save_display_defaults(None))
        dialog.setAttribute(_Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.accepted.connect(lambda: self.set_display(**dialog.values()))
        self.display_dialog = dialog
        dialog.open()

    def set_display(self, **options) -> None:
        """Display options changed in one step; the views redraw (nothing is computed: decision 31)."""

        if self.run("display_set", **options) is not None:
            self.refresh()

    def do_grayscale(self, on: bool) -> None:
        self.set_display(grayscale=bool(on))

    # -------------------------------------------------------- View: the data tips (RF-18)

    def _set_tips(self, value: str) -> None:
        from ogr_ui.data_tip_mode import DataTipMode

        self.app.set_data_tip_mode(DataTipMode(value))

    def do_data_tips_max(self) -> None:
        self._set_tips("max")

    def do_data_tips_min(self) -> None:
        self._set_tips("min")

    def do_data_tips_none(self) -> None:
        self._set_tips("none")

    # -------------------------------------------------------- the contours and the measure (RF-16, RF-17)

    def set_contour(self, key: str) -> None:
        self.view_state.contour = key
        self.refresh()

    def set_contour_mesh(self, on: bool) -> None:
        self.view_state.mesh = bool(on)
        self.refresh()

    def contour_central_reason(self) -> str:
        """Decision 67 (R01-10): why the legend cannot be fitted to the central range ("" when it can)."""

        from ogr_infrablock.gui.contours import fixed_range

        if self.current_view not in VIEWS_3D:
            return tr("Only in a 3D view")
        if self.view_state.contour == "none":
            return tr("There are no contours in this view")
        if fixed_range(self):
            return tr("The range is fixed in «Contour Options...»")
        return ""

    def do_contour_central(self, on: bool) -> None:
        """Decision 67 (R01-10, RF-4): the automatic legend on the central range of the data, or on all of it."""

        self.view_state.central = bool(on)
        self.refresh()

    def do_contour_options(self) -> None:
        """RF-17: «Contour Options...» of OGR-GUI, for what is drawn (the contours of the normal stress first when
        there are none)."""

        if self.view_state.contour == "none":
            self.view_state.contour = "normal_stress" if self.document.project.section("stress").use else "water"
            self.refresh()
        self._open_contour_options()

    def _open_contour_options(self) -> None:
        from ogr_infrablock.gui.contours import open_contour_options

        open_contour_options(self)

    def do_animation(self) -> None:
        """RF-15: the dialog «Animation», not modal; a second call brings it to the front."""

        from PySide6.QtCore import Qt as _Qt

        from ogr_infrablock.gui.animation_dialog import AnimationDialog

        if getattr(self, "animation_dialog", None) is None:
            dialog = AnimationDialog(self)
            dialog.setAttribute(_Qt.WidgetAttribute.WA_DeleteOnClose)
            dialog.destroyed.connect(lambda *_: setattr(self, "animation_dialog", None))
            self.animation_dialog = dialog
        self.animation_dialog.show()
        self.animation_dialog.raise_()

    def do_bolt_force_diagrams(self, on: bool) -> None:
        """Decision 60 (R01-08, RF-3; the help of the reference program: «Force Diagrams» in the options or the menu of
        a bolt): the force diagram on each bolt drawn in the 3D views of this window."""

        self.view_state.force_diagrams = bool(on)
        self.refresh()

    def do_bolt_intersections(self, on: bool) -> None:
        """Decision 60 (R01-08, RF-3; the help: «Bolt-Joint Intersection … a small marker at each bolt-wedge
        intersection»): a cross where each bolt that acts leaves its wedge."""

        self.view_state.intersections = bool(on)
        self.refresh()

    def do_rulers_3d(self, on: bool) -> None:
        """Decision 51 (change of 2026-12-11 (2)): the rulers of the orthogonal panels on or off."""

        self.view_state.rulers = bool(on)
        self._apply_view_options()
        self._show_views()

    def do_length_angles(self, on: bool) -> None:
        """RF-16: measure in the 3D views (decision 23); Escape, or the command again, ends."""

        self._measuring = bool(on) and self.current_view in VIEWS_3D
        self.view_state.measure = []
        if self._measuring:
            self.view_state.moving_spots = False  # one tool of the views at a time (decision 42)
        self.refresh()
        if self._measuring:
            self.statusBar().showMessage(self.measure_text().splitlines()[0], 8000)

    def measuring(self) -> bool:
        return bool(getattr(self, "_measuring", False))

    def measure_click(self, point) -> None:
        """RF-16: a point of the measure; a fourth starts another."""

        state = self.view_state
        if len(state.measure) >= 3:
            state.measure = []
        state.measure.append([float(v) for v in point])
        self.refresh()
        self.statusBar().showMessage(" · ".join(self.measure_text().splitlines()[-2:]), 15000)

    def end_measure(self) -> None:
        self._measuring = False
        self.view_state.measure = []
        self.refresh()

    def measure_text(self) -> str:
        from ogr_infrablock.gui.measure import measure_text

        return measure_text(self)

    # -------------------------------------------------------- Window: windows of views (RF-23)

    def do_new_view_window(self) -> None:
        """RF-23 (decision 4): another window of this project with its own views, closed with this one."""

        from ogr_infrablock.gui.view_window import ViewWindow

        key = self.current_view if self.current_view in VIEWS_3D + ("stereonet",) else "wedges3d"
        window = ViewWindow(self, key)
        self.view_windows.append(window)
        window.destroyed.connect(lambda *_, w=window: self.view_windows.remove(w) if w in self.view_windows else None)
        window.show()
        return window

    # -------------------------------------------------------- View: the spot bolts (RF-13, from spec 009, RF-14)

    def do_move_spot_bolts(self, on: bool) -> None:
        """Decision 42: the spot bolts with their handles in the 3D views of this window; Escape, or the command
        again, ends. It ends a measure, and a measure ends it: one tool of the views at a time."""

        self.view_state.moving_spots = bool(on) and self.current_view in VIEWS_3D
        if self.view_state.moving_spots and self.measuring():
            self._measuring = False
            self.view_state.measure = []
        self.refresh()
        if self.view_state.moving_spots:
            self.statusBar().showMessage(tr("Drag the red head of a spot bolt to slide it, its blue end to turn and "
                                            "stretch it (Esc ends)"), 15000)

    def moving_spots(self) -> bool:
        return bool(self.view_state.moving_spots)

    def end_moving_spots(self) -> None:
        self.view_state.moving_spots = False
        self.refresh()

    def dragging(self) -> bool:
        """Whether a handle is being dragged now: Escape is then the view's, which lets it go."""

        return bool(getattr(self, "_dragging", None))

    def _spot_of(self, widget, key: str):
        """(bolt, translated) of the handle ``key`` of a spot bolt: the ``BoltSegment`` of the layer «spots» and
        whether the handle is its head."""

        translated = key.startswith("spothead")
        k = int(key[len("spothead" if translated else "spotend"):])
        spots = getattr(widget, "bolt_layers", {}).get("spots", [])
        return (spots[k] if k < len(spots) else None), translated

    def _spot_moved(self, widget, key: str, point):
        """The kind and index of the spot bolt of handle ``key`` dragged to ``point`` and what it becomes (the fields
        that change, or why it cannot)."""

        from ogr_infrablock.core.views.spot import moved_spot_bolt
        from ogr_infrablock.gui.data_tips import BOLT_KINDS

        bolt, translated = self._spot_of(widget, key)
        if bolt is None:
            return None
        point = np.asarray(point, dtype=float)
        head, end = (point, bolt.stop + point - bolt.start) if translated else (bolt.start, point)
        kind, index = BOLT_KINDS[bolt.key[0]], bolt.key[1]
        changes = moved_spot_bolt(self.document.project, self.scene(), kind, index, head, end, translated)
        return kind, index, head, end, changes

    def handle_moved(self, widget, key: str, point) -> None:
        """A handle dragged: the measure or the spot bolt reads as it is now, without giving the view new data (that
        would let the handle go)."""

        self._dragging = key
        if key.startswith("measure"):
            # decision 44: the readout follows the handle; the measure itself changes when it is let go
            live = [list(p) for p in self.view_state.measure]
            live["ABC".index(key[-1])] = [float(v) for v in point]
            self.live_measure = live
            self.view_panel.show_view()
            self.statusBar().showMessage(" · ".join(self.measure_text().splitlines()[-2:]))
        elif key.startswith("spot"):
            got = self._spot_moved(widget, key, point)
            if got is not None:
                self.statusBar().showMessage(self.spot_text(*got))

    def handle_released(self, widget, key: str, point) -> None:
        """A handle let go: the spot bolt changes in one step (decision 42); one that cannot goes back with why."""

        from ogr_infrablock.core.messages import Said
        from ogr_infrablock.gui.said import text_of

        self._dragging = None
        if key.startswith("measure"):
            self.live_measure = None
            self.view_state.measure["ABC".index(key[-1])] = [float(v) for v in point]
            self.refresh()  # the views get the measure moved, without framing (decision 41)
            self.statusBar().showMessage(" · ".join(self.measure_text().splitlines()[-2:]), 15000)
        elif key.startswith("spot"):
            got = self._spot_moved(widget, key, point)
            if got is None:
                return
            kind, index, _head, _end, changes = got
            if isinstance(changes, Said):
                self.statusBar().showMessage(text_of(changes), 10000)
                self.redraw_views()
                return
            if self.run("support_edit", kind=kind, number=index + 1, item=changes) is None:
                self.redraw_views()
                return
            self.pending_bolt_check = (kind, index)  # spec 009, decision 37 (R01-08, RF-8): said once computed
            self.changed()

    def handle_cancelled(self, widget, key: str) -> None:
        self._dragging = None
        if getattr(self, "live_measure", None) is not None:
            self.live_measure = None
            self.view_panel.show_view()
        self.statusBar().clearMessage()

    def redraw_views(self) -> None:
        """The 3D views get their data again, without framing: a handle let go for nothing goes back."""

        page = self.current_page()
        if page is not None and hasattr(page, "redraw"):
            page.redraw()

    def spot_text(self, kind: str, index: int, head, end, changes) -> str:
        """What the status bar says of a spot bolt being dragged (the help: «the length, orientation and coordinates
        of the bolt are displayed»): its head in local coordinates, its length and its local trend and plunge."""

        from ogr_coreblock.units import Quantity
        from ogr_ui.numbers import format_number

        from ogr_infrablock.core.messages import Said
        from ogr_infrablock.core.support.layout import local_trend_plunge
        from ogr_infrablock.gui.said import text_of

        if isinstance(changes, Said):
            return text_of(changes)
        frame = self.scene().frame
        h, e = frame @ np.asarray(head, dtype=float), frame @ np.asarray(end, dtype=float)
        units = self.units()
        unit = units.symbol(Quantity.LENGTH)

        def length(value: float) -> str:
            return format_number(units.shown(float(value), Quantity.LENGTH), 3)

        step = e - h
        size = float(np.linalg.norm(step))
        trend, plunge = local_trend_plunge(step) if size > 0.0 else (0.0, 0.0)
        name = tr("Spot bolt {number}") if kind == "spot_bolts" else tr("End spot bolt {number}")
        return tr("{bolt}: head ({x}, {y}, {z}) {unit} · length {length} {unit} · trend / plunge {trend}° / "
                  "{plunge}°").format(bolt=name.format(number=index + 1), x=length(h[0]), y=length(h[1]),
                                     z=length(h[2]), unit=unit, length=length(size), trend=format_number(trend, 1),
                                     plunge=format_number(plunge, 1))

    def fill_bolt_menu(self, menu, bolt) -> None:
        """Decision 43, and decision 59 (R01-08, RF-1; the help: «right-click directly ON a spot bolt»; the tutorial of
        perimeter support: «Right-click on ANY bolt in the pattern in any pane»): the commands of the bolt ``bolt`` (a
        ``BoltSegment``) of a 3D view — «Move Spot Bolts» for a spot bolt, then edit, delete and the bolt properties
        of its item (spec 009, decision 34), and the force diagrams and the intersections (decision 60)."""

        from ogr_infrablock.gui.data_tips import BOLT_KINDS

        kind, index = BOLT_KINDS[bolt.key[0]], bolt.key[1]
        if kind in ("spot_bolts", "end_spot_bolts"):
            menu.addAction(self.actions_by_key["move_spot_bolts"])
        self.fill_support_menu(menu, kind, index)
        menu.addSeparator()
        for key in ("bolt_force_diagrams", "bolt_intersections"):
            menu.addAction(self.actions_by_key[key])

    def edit_bolt(self, bolt) -> None:
        """Decision 59 (R01-08, RF-2): a double click on a bolt of a 3D view opens the dialog of its item."""

        from ogr_infrablock.gui.data_tips import BOLT_KINDS

        self.edit_support_item(BOLT_KINDS[bolt.key[0]], bolt.key[1])

    def do_edit_spot_bolts(self) -> None:
        """Decisions 20 and 42: the list of the spot bolts; each opens its dialog of spec 009 (the keyboard way of
        the handles)."""

        from ogr_infrablock.gui.spot_bolts import SpotBoltsDialog

        if getattr(self, "spot_bolts_dialog", None) is None:
            dialog = SpotBoltsDialog(self)
            dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
            dialog.destroyed.connect(lambda *_: setattr(self, "spot_bolts_dialog", None))
            self.spot_bolts_dialog = dialog
        self.spot_bolts_dialog.show()
        self.spot_bolts_dialog.raise_()

    # -------------------------------------------------------- File and Edit: the view as an image (RF-22)

    def do_copy_view(self) -> None:
        from ogr_infrablock.gui.export import copy_view

        copy_view(self)
        self.statusBar().showMessage(tr("The view was copied to the clipboard"), 5000)

    def do_export_image(self) -> None:
        """RF-22: the scale and the format, then where."""

        from PySide6.QtCore import Qt as _Qt

        from ogr_infrablock.gui.export import ExportDialog, front_widget, svg_possible

        dialog = ExportDialog(self, front_widget(self).size(), svg_possible(self))
        dialog.setAttribute(_Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.accepted.connect(lambda: self._export(dialog.values()))
        self.export_dialog = dialog
        dialog.open()

    def _export(self, values: dict) -> None:
        from pathlib import Path

        from ogr_infrablock.gui import questions
        from ogr_infrablock.gui.export import save_view

        name = (self.document.path.stem if self.document.path else self.project_name()) + "." + values["format"]
        path = questions.save_image_path(self, name, values["format"] == "svg")
        if not path:
            return
        try:
            save_view(self, path, values["scale"])
        except (OSError, ValueError) as error:
            questions.tell_error(self, tr("Export Image"), str(error))
            return
        self.statusBar().showMessage(tr("The view was exported to {name}").format(name=Path(path).name), 8000)

    # -------------------------------------------------------- View: the views (RF-1)

    def do_stereonet_view(self) -> None:
        self.set_view("stereonet")

    def do_wedge_view_3d(self) -> None:
        self.set_view("wedges3d")

    def do_multi_perspective(self) -> None:
        self.set_view("multi")

    def do_end_wedges_view(self) -> None:
        self.set_view("ends")

    def do_front_perspective(self) -> None:
        self.set_view("front_perspective")


def make_page(host, key: str, controls: bool = False):
    """The page of view ``key`` for ``host`` (the main window, or a window of views with the controls of
    OGR-CoreBlock under each 3D view, decision 4)."""

    from ogr_infrablock.gui import view3d_pages

    pages = {"wedges3d": view3d_pages.Wedges3DPage}
    if key == "probability":  # spec 012, RF-14
        from ogr_infrablock.gui.probability_view import ProbabilityPage

        return ProbabilityPage(host)
    if key == "report":  # spec 014, RF-1
        from ogr_infrablock.gui.report_page import ReportPage

        return ReportPage(host)
    if key == "axis_plot":  # spec 013, RF-10
        from ogr_infrablock.gui.axis_plot import AxisPlotPage

        return AxisPlotPage(host)
    if key == "stereonet":
        from ogr_infrablock.gui.stereonet_page import StereonetPage

        return StereonetPage(host)
    if key in ("multi", "ends", "front_perspective"):
        from ogr_infrablock.gui import view3d_more

        pages.update({"multi": view3d_more.MultiPage, "ends": view3d_more.EndsPage,
                      "front_perspective": view3d_more.FrontPerspectivePage})
    return pages[key](host, controls)
