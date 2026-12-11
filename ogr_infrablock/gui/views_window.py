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

from PySide6.QtCore import Qt
from PySide6.QtGui import QStandardItemModel
from PySide6.QtWidgets import QComboBox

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
)
#: the views that are modes of the view of the section (spec 009)
SECTION_VIEWS = ("section", "perimeter", "end")
#: the parts of the model the 3D scene draws besides the result (the excavation, its axis and mode, its surfaces, its
#: bolts)
SCENE_PARTS = ("section", "excavation", "analysis", "boundaries", "support")
#: the views that show the wedges in 3D
VIEWS_3D = ("wedges3d", "multi", "ends", "front_perspective")
#: the submenus of «View» of what the panel of the view chooses (rule 3)
SUBMENU_TITLES = {"wedges": "Wedge Visibility", "failure": "Bolt Failure Mode", "contour": "Contours"}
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
        # what the scene is made of: the result, and the parts of the model it draws besides the wedges
        key = (result if current else None,) + tuple(project.section(k) for k in SCENE_PARTS)
        if self._scene_key is None or any(a is not b for a, b in zip(key, self._scene_key)):
            self._scene = build_scene(project, dict(result.data) if current else None)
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
        gate(self.actions_by_key["show_all_wedges"], three_d and state.wedges != "all",
             why if not three_d else tr("Every wedge is shown"))
        from ogr_ui.data_tip_mode import DataTipMode

        self.actions_by_key["grayscale"].setChecked(self.display().grayscale)
        support = self.document.project.section("support")
        gate(self.actions_by_key["move_spot_bolts"], bool(support.spot_bolts or support.end_spot_bolts),
             tr("There are no spot bolts: add one in a support designer"))
        if getattr(self, "spot_bolts_dialog", None) is not None:
            self.spot_bolts_dialog.fill()
        if self.measuring() and not three_d:  # a measure ends with its view
            self._measuring = False
            self.view_state.measure = []
        self.actions_by_key["length_angles"].setChecked(self.measuring())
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

    def show_view_coordinates(self, widget, pos) -> None:
        """RF-8: the local coordinates of the cursor in a panel of the plan, the front or the side."""

        from ogr_infrablock.gui.view3d_input import coordinates_text

        self.statusBar().coord_label.setText(coordinates_text(self, widget.canvas, pos))

    def _build_view_submenus(self) -> None:
        """Rule 3: what the panel of the view chooses is in «View» too: the wedges shown, the mode of failure of the
        bolts shown and the contours, each a submenu of checkable entries (B7)."""

        from PySide6.QtGui import QAction, QActionGroup

        from ogr_infrablock.gui.view3d_pages import WEDGE_VISIBILITY, WEDGE_VISIBILITY_TEXTS
        from ogr_infrablock.gui.view_panel import CONTOUR_TEXTS, FAILURE_TEXTS

        menu = self.menus["view"]
        before = self.actions_by_key["previous_view"]
        self.view_submenus = {}
        for name, choices, choose in (
                ("wedges", [(k, WEDGE_VISIBILITY_TEXTS[k]) for k in WEDGE_VISIBILITY], self.set_wedge_visibility),
                ("failure", list(FAILURE_TEXTS.items()), self.set_bolt_failure),
                ("contour", list(CONTOUR_TEXTS.items()), self.set_contour)):
            submenu = menu.addMenu(tr(SUBMENU_TITLES[name]))
            menu.insertMenu(before, submenu)
            submenu.setObjectName(f"menu_{name}")
            group = QActionGroup(submenu)
            entries = {}
            for key, text in choices:
                action = QAction(tr(text), submenu)
                action.setCheckable(True)
                action.setData(key)
                action.triggered.connect(lambda _=False, c=choose, k=key: c(k))
                group.addAction(action)
                submenu.addAction(action)
                entries[key] = action
            self.view_submenus[name] = (submenu, entries)

    def _show_view_submenus(self) -> None:
        state = self.view_state
        three_d = self.current_view in VIEWS_3D
        for name, current in (("wedges", state.wedges), ("failure", state.bolt_failure), ("contour", state.contour)):
            submenu, entries = self.view_submenus[name]
            for key, action in entries.items():
                action.setChecked(key == current)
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
        self.view_panel.show_view()
        self._show_view_submenus()
        self._show_views_quietly()

    def _show_views_quietly(self) -> None:
        """The actions that follow the panel, without redrawing the views."""

        from ogr_infrablock.gui.actions import gate as _gate

        state = self.view_state
        three_d = self.current_view in VIEWS_3D
        _gate(self.actions_by_key["show_all_wedges"], three_d and state.wedges != "all",
              tr("Only in a 3D view") if not three_d else tr("Every wedge is shown"))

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
        for key in ("show_all_wedges", "reset_translation", "reset_rotation", "north_up"):
            menu.addAction(self.actions_by_key[key])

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

    def do_length_angles(self, on: bool) -> None:
        """RF-16: measure in the 3D views (decision 23); Escape, or the command again, ends."""

        self._measuring = bool(on) and self.current_view in VIEWS_3D
        self.view_state.measure = []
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

    def do_move_spot_bolts(self) -> None:
        """Decision 20: the list of the spot bolts; each opens its dialog of spec 009."""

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
    if key == "stereonet":
        from ogr_infrablock.gui.stereonet_page import StereonetPage

        return StereonetPage(host)
    if key in ("multi", "ends", "front_perspective"):
        from ogr_infrablock.gui import view3d_more

        pages.update({"multi": view3d_more.MultiPage, "ends": view3d_more.EndsPage,
                      "front_perspective": view3d_more.FrontPerspectivePage})
    return pages[key](host, controls)
