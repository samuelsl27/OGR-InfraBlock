# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What the main window does with the support (spec 009, RF-1 to RF-5, RF-9, RF-11 to RF-13, RF-15 to RF-19,
RF-25 to RF-28, RF-31; plan, «Ventana»).

A mixin of :class:`~ogr_infrablock.gui.main_window.MainWindow`, as the others: the two designers as modes of the view
of the section («View»: «Opening Section» Ctrl+1, «Perimeter Support Designer» Ctrl+7, «End Support Designer» Ctrl+8,
the shortcuts of the reference program), the end wedge shown and the bolts drawn; the menu «Support» with the
properties, adding each kind of support, editing and deleting by clicking on it, reversing a stretch being picked and
«Bolt Information». A command of the perimeter takes the window to its designer, one of the ends to its own
(decision 2), instead of being grey. The window edits the project only through the API.
"""

from __future__ import annotations

from PySide6.QtCore import Qt

from ogr_ui.i18n import tr

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.api.ops import call
from ogr_infrablock.core.messages import ProjectError, say
from ogr_infrablock.core.support.model import (
    EndPattern,
    EndSpotBolt,
    Pattern,
    Pressure,
    ShotcreteLayer,
    SpotBolt,
    read_item,
    write_item,
)
from ogr_infrablock.gui.actions import gate
from ogr_infrablock.gui.said import text_of
from ogr_infrablock.gui.support_commands import PickItems, PickPoint, PickStretch
from ogr_infrablock.gui.support_drawing import build_scene, hit

#: the actions of the view of the support (RF-1, RF-2, RF-27): mode, end wedges shown, bolts drawn
MODE_ACTIONS = {"section": "opening_section_view", "perimeter": "perimeter_designer", "end": "end_designer"}
#: spec 009, decision 44 (R01-11, RF-6): the bar each designer shows, with the commands to add its support
DESIGNER_TOOLBARS = {
    "perimeter": ("add_bolt_pattern", "add_spot_bolt", "add_shotcrete_layer", "add_pressure", "bolt_properties",
                  "shotcrete_properties"),
    "end": ("add_end_bolt_pattern", "add_end_spot_bolt", "end_shotcrete_pressure", "bolt_properties")}
#: their titles
DESIGNER_TOOLBAR_TITLES = {"perimeter": "Perimeter Support", "end": "End Support"}
#: the icon of each command of those bars: a key of the suite where it has one, else one of this program
#: (:data:`OWN_ICONS`)
SUPPORT_ICONS = {"add_bolt_pattern": "support_pattern", "add_spot_bolt": "add_support",
                 "add_shotcrete_layer": "infrablock_shotcrete_layer", "add_pressure": "infrablock_support_pressure",
                 "bolt_properties": "define_support", "shotcrete_properties": "infrablock_shotcrete_properties",
                 "add_end_bolt_pattern": "infrablock_end_bolt_pattern", "add_end_spot_bolt": "add_support",
                 "end_shotcrete_pressure": "infrablock_shotcrete_layer"}
#: the icons this program adds to the catalogue of OGR-GUI (Font Awesome 6 Free, as the suite's)
OWN_ICONS = {"infrablock_shotcrete_layer": ("fa6s.paint-roller", "#4b0082"),
             "infrablock_support_pressure": ("fa6s.arrows-down-to-line", "#4b0082"),
             "infrablock_shotcrete_properties": ("fa6s.swatchbook", None),
             "infrablock_end_bolt_pattern": ("fa6s.table-cells-large", "#4b0082")}
END_ACTIONS = {("near",): "end_near", ("far",): "end_far", ("near", "far"): "end_both"}
VISIBILITY_ACTIONS = {"crossing": "bolts_crossing", "all": "bolts_all", "none": "bolts_none"}
#: the commands of the perimeter and of the ends (decision 2: they take the window to their designer)
PERIMETER_ACTIONS = ("add_bolt_pattern", "add_spot_bolt", "add_shotcrete_layer", "add_pressure")
END_ACTIONS_SUPPORT = ("add_end_bolt_pattern", "add_end_spot_bolt", "end_shotcrete_pressure")
#: decision 37 (R01-08, RF-8): the kinds of item that are bolts
BOLT_ITEMS = ("patterns", "spot_bolts", "end_patterns", "end_spot_bolts")
#: decision 34 (R01-08, RF-1): the commands of an item in its menu, edit and delete, by kind (English texts)
ITEM_TEXTS = {"patterns": ("Edit Bolt Pattern {number}...", "Delete Bolt Pattern {number}"),
              "spot_bolts": ("Edit Spot Bolt {number}...", "Delete Spot Bolt {number}"),
              "shotcrete_layers": ("Edit Shotcrete Layer {number}...", "Delete Shotcrete Layer {number}"),
              "pressures": ("Edit Pressure {number}...", "Delete Pressure {number}"),
              "end_patterns": ("Edit End Bolt Pattern {number}...", "Delete End Bolt Pattern {number}"),
              "end_spot_bolts": ("Edit End Spot Bolt {number}...", "Delete End Spot Bolt {number}")}
#: decision 34: the properties of each kind of item in its menu (a pressure has none apart: its dialog is its property)
ITEM_PROPERTIES = {"patterns": "bolt_properties", "spot_bolts": "bolt_properties", "end_patterns": "bolt_properties",
                   "end_spot_bolts": "bolt_properties", "shotcrete_layers": "shotcrete_properties"}
#: decision 34: the commands of each designer in its menu away from the support (the shortcuts of the panel of the
#: designer of the reference program); None, a separator
DESIGNER_MENUS = {"perimeter": ("bolt_properties", "shotcrete_properties", None, "add_bolt_pattern", "add_spot_bolt",
                                "add_shotcrete_layer", "add_pressure"),
                  "end": ("bolt_properties", "shotcrete_properties", None, "add_end_bolt_pattern",
                          "add_end_spot_bolt", "end_shotcrete_pressure")}


class SupportWindow:
    """The support's part of the main window."""

    def _build_support(self) -> None:
        self._build_designer_toolbars()
        self.view_mode = "section"
        self.end_shown: tuple[str, ...] = ("near",)
        self.only_pattern: int | None = None
        self.support_marks: list = []
        self.bolt_info_window = None
        self.view.cursor_moved.connect(self._hover)
        self.view.double_click = self._double_click  # decision 34 (R01-08, RF-2)

    def _build_designer_toolbars(self) -> None:
        """Spec 009, decision 44 (R01-11, RF-6): a bar for each designer with its commands, shown only in it (the
        commands stay in «Support»: rule 3); not in the menu of the bars, since the designer decides."""

        from PySide6.QtWidgets import QToolBar

        self.designer_toolbars: dict[str, QToolBar] = {}
        for designer, keys in DESIGNER_TOOLBARS.items():
            bar = QToolBar(tr(DESIGNER_TOOLBAR_TITLES[designer]), self)
            bar.setObjectName(f"{designer}_toolbar")
            bar.setMovable(False)
            bar.toggleViewAction().setVisible(False)
            for key in keys:
                bar.addAction(self.actions_by_key[key])
            self.addToolBar(bar)
            bar.hide()
            self.designer_toolbars[designer] = bar
        self.set_support_icons()

    def set_support_icons(self) -> None:
        """The icons of the commands of the bars of the designers, in the theme now active (again when it changes)."""

        from ogr_ui.resources import icons

        mine = {key: value for key, value in OWN_ICONS.items() if not icons.has(key)}
        if mine:
            icons.register(mine)
        for key, name in SUPPORT_ICONS.items():
            self.actions_by_key[key].setIcon(icons.icon(name))

    def _show_designer_toolbars(self) -> None:
        shown = getattr(self, "current_view", "section")
        for designer, bar in getattr(self, "designer_toolbars", {}).items():
            bar.setVisible(shown == designer)

    def _hover(self, x: float, y: float) -> None:
        moved = getattr(self.command, "moved", None)
        if moved is not None:
            moved(x, y)

    # -------------------------------------------------------- what it shows (RF-1 to RF-3, RF-27)

    def _support_reasons(self) -> dict[str, str]:
        """Why each designer cannot be used now ("" when it can) (RF-3, B6)."""

        project = self.document.project
        no_section = text_of(say("support.no_section")) if project.section("section") is None else ""
        no_ends = no_section or ("" if project.section("analysis").end_wedges else text_of(say("support.no_ends")))
        return {"perimeter": no_section, "end": no_ends}

    def _show_support(self) -> None:
        reasons = self._support_reasons()
        if self.view_mode != "section" and reasons[self.view_mode]:
            self.view_mode = "section"
        for mode, key in MODE_ACTIONS.items():
            action = self.actions_by_key[key]
            action.setChecked(self.view_mode == mode)
            if mode != "section":
                gate(action, not reasons[mode], reasons[mode])
        for key in PERIMETER_ACTIONS:
            gate(self.actions_by_key[key], not reasons["perimeter"], reasons["perimeter"])
        for key in END_ACTIONS_SUPPORT:
            gate(self.actions_by_key[key], not reasons["end"], reasons["end"])
        self._show_designer_toolbars()
        for ends, key in END_ACTIONS.items():
            self.actions_by_key[key].setChecked(self.end_shown == ends)
            gate(self.actions_by_key[key], self.view_mode == "end", tr("Only in the end support designer"))
        # decision 36 (R01-08, RF-7): the visibility of the view in front, the designers' or the 3D views'
        visibility = self.bolt_visibility_here()
        where = self.bolt_visibility_view()
        for value, key in VISIBILITY_ACTIONS.items():
            self.actions_by_key[key].setChecked(where is not None and visibility == value)
            gate(self.actions_by_key[key], where is not None, tr("Only in a 3D view or a support designer"))
        designer = self.view_mode != "section"
        has_items = self._has_items()
        for key in ("edit_support", "delete_support"):
            gate(self.actions_by_key[key], designer and has_items,
                 tr("Switch to a support designer with support in it") if not (designer and has_items) else "")
        command = self.command
        gate(self.actions_by_key["reverse_direction"], isinstance(command, PickStretch) and bool(command.letters()),
             tr("Only while picking the end of a pattern, layer or pressure"))
        self._update_scene()
        if self.bolt_info_window is not None:
            self.bolt_info_window.refresh()
        self.say_bolt_crossing()

    def _has_items(self) -> bool:
        support = self.document.project.section("support")
        if self.view_mode == "perimeter":
            return support.perimeter_installed()
        if self.view_mode == "end":
            return bool(support.end_patterns or support.end_spot_bolts)
        return False

    def _update_scene(self) -> None:
        data, _ = self.wedges_result()
        units = self.document.project.units
        selected = self.command.selection() if hasattr(self.command, "selection") else ()
        drawn = getattr(self, "wedge_drawn", None) if self.view_mode == "perimeter" else None  # decision 57
        scene = build_scene(self.document.project, data, self.view_mode, self.end_shown,
                            self.app.designer_bolt_visibility(),
                            self.only_pattern, selected, lambda v: unit_systems.write(v, "stress", units), drawn)
        if scene is not None:
            preview = getattr(self.command, "support_preview", None)
            scene.preview = preview() if preview is not None else None
            scene.marks = list(self.support_marks)
            display = self.document.project.section("views").display  # spec 011, RF-19
            self.view.grayscale = display.grayscale
            scene.point_size = display.end_bolt_size / 100.0
            if display.grayscale:
                from ogr_infrablock.gui.support_drawing import grey_scene
                from ogr_infrablock.gui.view3d_pages import grey

                grey_scene(scene, grey)
        self.view.mode = self.view_mode
        self.view.grayscale = self.document.project.section("views").display.grayscale  # spec 011, RF-19
        changed = (scene is None) != (self.view.scene is None)
        self.view.scene = scene
        if changed and self.view._auto_frame:
            self.view.fit()
        self.view.update()

    def command_changed(self) -> None:
        super().command_changed()
        if hasattr(self, "view_mode"):
            gate(self.actions_by_key["reverse_direction"],
                 isinstance(self.command, PickStretch) and bool(self.command.letters()),
                 tr("Only while picking the end of a pattern, layer or pressure"))
            self._update_scene()

    # -------------------------------------------------------- View (RF-1, RF-2, RF-27)

    def set_view_mode(self, mode: str) -> bool:
        reason = self._support_reasons().get(mode, "")
        if reason:
            self.statusBar().showMessage(reason, 8000)
            self.refresh()
            return False
        self.view_mode = mode
        if hasattr(self, "stack"):  # spec 011: the view of the section comes to the front of the stack of views
            self.current_view = mode
            self.stack.setCurrentWidget(self.view)
        self.view._auto_frame = True
        self.refresh()
        self.view.fit()
        return True

    def do_opening_section_view(self) -> None:
        self.set_view_mode("section")

    def do_perimeter_designer(self) -> None:
        self.set_view_mode("perimeter")

    def do_end_designer(self) -> None:
        self.set_view_mode("end")

    def _show_ends(self, ends: tuple[str, ...]) -> None:
        self.end_shown = ends
        self.refresh()

    def do_end_near(self) -> None:
        self._show_ends(("near",))

    def do_end_far(self) -> None:
        self._show_ends(("far",))

    def do_end_both(self) -> None:
        self._show_ends(("near", "far"))

    def bolt_visibility_view(self) -> str | None:
        """Decision 36 (R01-08, RF-7): «designer» or «3d», whose visibility of the bolts the view in front uses; None
        when it draws no bolt."""

        from ogr_infrablock.gui.views_window import VIEWS_3D

        current = getattr(self, "current_view", self.view_mode)
        if current in ("perimeter", "end") and self.view_mode == current:
            return "designer"
        return "3d" if current in VIEWS_3D else None

    def bolt_visibility_here(self) -> str:
        """The visibility of the bolts of the view in front (that of the 3D views out of the designers)."""

        if self.bolt_visibility_view() == "designer":
            return self.app.designer_bolt_visibility()
        return self.app.bolt_visibility()

    def set_bolt_visibility(self, value: str) -> None:
        """Decision 36: the commands of «View» and the panel change the visibility of the view in front."""

        if self.bolt_visibility_view() == "designer":
            self.app.set_designer_bolt_visibility(value)
        else:
            self.app.set_bolt_visibility(value)

    def do_bolts_crossing(self) -> None:
        self.set_bolt_visibility("crossing")

    def do_bolts_all(self) -> None:
        self.set_bolt_visibility("all")

    def do_bolts_none(self) -> None:
        self.set_bolt_visibility("none")

    # -------------------------------------------------------- the API, with the marks of RF-19

    def run_support(self, name: str, **arguments):
        """An operation of the support; its error is said and, an overlap of pressures, marked (RF-19)."""

        self.pending_bolt_check = None
        try:
            done = call(self.app.workspace, name, project_id=self.project_id, compute=False, **arguments)
        except ProjectError as error:
            self.statusBar().showMessage(text_of(error.said), 10000)
            self.support_marks = [list(error.stretch)] if getattr(error, "stretch", None) else []
            self._update_scene()
            return None
        self.support_marks = []
        kind = arguments.get("kind")
        if name in ("support_add", "support_edit") and kind in BOLT_ITEMS:  # decision 37 (R01-08, RF-8)
            items = self.document.project.section("support").items(kind)
            self.pending_bolt_check = (kind, arguments["number"] - 1 if name == "support_edit" else len(items) - 1)
        self.changed()
        return done

    def say_bolt_crossing(self) -> None:
        """Decision 37 (R01-08, RF-8): once the result belongs to the model, what the bolts just put do, said on the
        status bar when none of them acts (``core.support.crossing``): it crosses a wedge in the section but not in
        3D, it ends inside one, it is on the face of an end wedge without leaving it, or it crosses none."""

        from ogr_infrablock.core.support.crossing import SOURCES, crossing
        from ogr_infrablock.gui.bolt_info import SOURCE_TEXTS
        from ogr_infrablock.gui.wedge_fields import wedge_title

        pending = getattr(self, "pending_bolt_check", None)
        if pending is None:
            return
        data, current = self.wedges_result()
        if not current or data is None:
            return  # without «Auto Compute», it is said after «Compute»
        self.pending_bolt_check = None
        kind, index = pending
        project = self.document.project
        if not 0 <= index < len(project.section("support").items(kind)):
            return
        got = crossing(project, data, kind, index)
        names = {w["number"]: wedge_title(w) for w in data.get("wedges", [])}
        item = tr(SOURCE_TEXTS[SOURCES[kind]]).format(number=index + 1)
        # short enough for the status bar of a window of 1366 px beside its permanent fields (R01-08, ux-review)
        texts = {"through": tr("{item} does not act: it crosses {wedges} in the section, not in 3D (the wedge does not "
                               "reach it)"),
                 "ends_inside": tr("{item} does not act: it ends inside {wedges}, without anchorage"),
                 "face": tr("{item} does not act: it does not leave the face of {wedges} (too short, or pointing out)"),
                 "none": tr("{item} does not act: it crosses no wedge")}
        if got.case in texts:
            wedges = ", ".join(names.get(n, f"[{n}]") for n in getattr(got, got.case, []))
            self.statusBar().showMessage(texts[got.case].format(item=item, wedges=wedges), 15000)

    def _apex(self, kind: str):
        data, _ = self.wedges_result()
        heights = [w["apex_height"] for w in (data or {}).get("wedges", []) if w["kind"] == kind and w["valid"]]
        return max(heights) if heights else None

    def _enter(self, mode: str) -> bool:
        if self.view_mode != mode:
            return self.set_view_mode(mode)
        return True

    # -------------------------------------------------------- Support: properties (RF-31)

    def do_bolt_properties(self) -> None:
        from ogr_infrablock.gui.support_dialogs import bolt_properties_dialog, from_editor

        project = self.document.project
        dialog = bolt_properties_dialog(self, project.section("support"), self.units(),
                                        project.section("analysis").standard)
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.applied.connect(lambda values: self.run_support(
            "support_properties_set", bolt_properties=[from_editor(p) for p in values]))
        self.bolt_dialog = dialog
        dialog.show()

    def do_shotcrete_properties(self) -> None:
        from ogr_infrablock.gui.support_dialogs import ShotcretePropertiesDialog

        dialog = ShotcretePropertiesDialog(self, self.document.project.section("support"), self.units())
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.accepted.connect(lambda: self.run_support("support_properties_set",
                                                         shotcrete_properties=dialog.values()))
        self.shotcrete_dialog = dialog
        dialog.open()

    # -------------------------------------------------------- Support: adding (RF-5, RF-12, RF-13, RF-15–RF-18)

    def _open(self, dialog, accepted) -> None:
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.accepted.connect(lambda: accepted(dialog))
        self.support_dialog = dialog
        dialog.open()

    def do_add_bolt_pattern(self) -> None:
        from ogr_infrablock.gui.support_dialogs import PatternDialog

        if not self._enter("perimeter"):
            return
        support = self.document.project.section("support")
        self._open(PatternDialog(self, support, self.units(), write_item(Pattern(property=support.bolt_properties[0].key)),
                                 apex=self._apex("perimeter"), section=self._vertices(), shaft=self._shaft()),
                   lambda d: self._pick_pattern(d.values()))

    def _pick_pattern(self, values: dict, number: int | None = None) -> None:
        item = read_item("patterns", {**write_item(Pattern()), **values}, "item")
        radial = item.orientation.kind == "drilling_point"

        def done(start, end, drilling):
            fields = {**values, "start": list(start), "end": list(end)}
            if drilling:
                fields["orientation"] = {**values["orientation"], "point": list(drilling)}
            if number is None:
                self.run_support("support_add", kind="patterns", item=fields)
            else:
                self.run_support("support_edit", kind="patterns", number=number, item=fields)

        self.start_command(PickStretch(self, "patterns", item, done, drilling=radial))

    def do_add_spot_bolt(self) -> None:
        from ogr_infrablock.gui.support_dialogs import SpotBoltDialog

        if not self._enter("perimeter"):
            return
        support = self.document.project.section("support")
        self._open(SpotBoltDialog(self, support, self.units(), write_item(SpotBolt(property=support.bolt_properties[0].key)),
                                  apex=self._apex("perimeter"), section=self._vertices(), shaft=self._shaft()),
                   lambda d: self._pick_spot(d.values()))

    def _pick_spot(self, values: dict, number: int | None = None) -> None:
        def done(point):
            fields = {**values, "point": list(point)}
            if number is None:
                self.run_support("support_add", kind="spot_bolts", item=fields)
            else:
                self.run_support("support_edit", kind="spot_bolts", number=number, item=fields)

        self.start_command(PickPoint(self, "contour", done, tr("Enter the point of the bolt on the boundary")))

    def do_add_shotcrete_layer(self) -> None:
        from ogr_infrablock.gui.support_dialogs import LayerDialog

        if not self._enter("perimeter"):
            return
        support = self.document.project.section("support")
        data = write_item(ShotcreteLayer(property=support.shotcrete_properties[0].key))
        self._open(LayerDialog(self, support, self.units(), data), lambda d: self._pick_stretch("shotcrete_layers",
                                                                                                d.values()))

    def do_add_pressure(self) -> None:
        from ogr_infrablock.gui.support_dialogs import PressureDialog

        if not self._enter("perimeter"):
            return

        def accepted(dialog):
            values = dialog.values()
            if values["whole"]:
                self.run_support("support_add", kind="pressures", item=values)
            else:
                self._pick_stretch("pressures", values)

        self._open(PressureDialog(self, self.units(), write_item(Pressure())), accepted)

    def _pick_stretch(self, kind: str, values: dict, number: int | None = None) -> None:
        defaults = {"shotcrete_layers": ShotcreteLayer(), "pressures": Pressure()}[kind]
        item = read_item(kind, {**write_item(defaults), **values}, "item")

        def done(start, end, _drilling):
            fields = {**values, "start": list(start), "end": list(end)}
            if number is None:
                self.run_support("support_add", kind=kind, item=fields)
            else:
                self.run_support("support_edit", kind=kind, number=number, item=fields)

        self.start_command(PickStretch(self, kind, item, done))

    def do_add_end_bolt_pattern(self) -> None:
        from ogr_infrablock.gui.support_dialogs import EndPatternDialog

        if not self._enter("end"):
            return
        support = self.document.project.section("support")
        data = write_item(EndPattern(property=support.bolt_properties[0].key))
        self._open(EndPatternDialog(self, support, self.units(), data, apex=self._apex("end"), shaft=self._shaft(),
                                    section=self._vertices()),
                   lambda d: self._pick_inside("end_patterns", d.values()))

    def do_add_end_spot_bolt(self) -> None:
        from ogr_infrablock.gui.support_dialogs import EndSpotBoltDialog

        if not self._enter("end"):
            return
        support = self.document.project.section("support")
        data = write_item(EndSpotBolt(end=self.end_shown[0], property=support.bolt_properties[0].key))
        self._open(EndSpotBoltDialog(self, support, self.units(), data, apex=self._apex("end"), shaft=self._shaft(),
                                     section=self._vertices()),
                   lambda d: self._pick_inside("end_spot_bolts", d.values()))

    def _pick_inside(self, kind: str, values: dict, number: int | None = None) -> None:
        def done(point):
            fields = {**values, "point": list(point)}
            if number is None:
                self.run_support("support_add", kind=kind, item=fields)
            else:
                self.run_support("support_edit", kind=kind, number=number, item=fields)

        text = tr("Enter a point of the grid inside the section") if kind == "end_patterns" else \
            tr("Enter the point of the bolt inside the section")
        self.start_command(PickPoint(self, "inside", done, text))

    def _shaft(self) -> bool:
        return self.document.project.section("analysis").shaft

    def _vertices(self):
        """The vertices of the section, for the drawing of a dialog of a bolt (spec 009, RF-34); None without one."""

        section = self.document.project.section("section")
        return None if section is None else [tuple(v) for v in section.vertices]

    def do_end_shotcrete_pressure(self) -> None:
        from ogr_infrablock.gui.support_dialogs import EndSupportDialog

        if not self._enter("end"):
            return
        self._open(EndSupportDialog(self, self.document.project.section("support"), self.units()),
                   lambda d: self.run_support("end_support_set", **d.values()))

    # -------------------------------------------------------- Support: editing and deleting (RF-28)

    def do_edit_support(self) -> None:
        self.start_command(PickItems(self, "edit"))

    def do_delete_support(self) -> None:
        self.start_command(PickItems(self, "delete"))

    def do_reverse_direction(self) -> None:
        if self.command is not None:
            self.command.option("r")

    def support_item_at(self, x: float, y: float):
        return hit(self.view.scene, x, y, self.view.pick_tolerance())

    def delete_support_items(self, items) -> None:
        self.run_support("support_delete", items=[[kind, index + 1] for kind, index in items])
        self.statusBar().showMessage(tr("The support was deleted: Ctrl+Z brings it back"), 10000)

    # -------------------------------------------------------- the menus and the double click (decision 34, R01-08)

    def fill_support_menu(self, menu, kind: str, index: int) -> None:
        """RF-1: the commands of item ``index`` (from 0) of ``kind`` in its menu: edit it, delete it (a pattern
        whole, the help of the reference program: «It is not possible to delete individual bolts in a pattern») and
        its properties."""

        edit, delete = ITEM_TEXTS[kind]
        action = menu.addAction(tr(edit).format(number=index + 1))
        action.setObjectName("edit_this_support")
        action.triggered.connect(lambda _=False, k=kind, i=index: self.edit_support_item(k, i))
        action = menu.addAction(tr(delete).format(number=index + 1))
        action.setObjectName("delete_this_support")
        action.triggered.connect(lambda _=False, k=kind, i=index: self.delete_support_items([(k, i)]))
        if kind in ITEM_PROPERTIES:
            menu.addAction(self.actions_by_key[ITEM_PROPERTIES[kind]])

    def fill_designer_menu(self, menu) -> None:
        """RF-1: away from the support, the commands of the designer in front (properties and adding)."""

        for key in DESIGNER_MENUS.get(self.view_mode, ()):
            if key is None:
                menu.addSeparator()
            else:
                menu.addAction(self.actions_by_key[key])

    def designer_menu(self, x: float, y: float):
        """RF-1: the menu of the designer at (x, y): the commands of the item of the support under it (none while a
        command is picking: the click is the command's), then those of the wedge under it, and away from the support
        the commands of the designer; None in the view of the section."""

        from PySide6.QtWidgets import QMenu

        if self.view_mode == "section":
            return None
        menu = QMenu(self)
        found = self.support_item_at(x, y) if self.command is None else None
        if found is not None:
            self.fill_support_menu(menu, *found)
        elif self.command is None:
            # spec 006, decision 18 (R01-09, RF-5): the surface under the cursor, as in the view of the section
            surface = self.surface_at(x, y)
            if surface is not None:
                self.fill_surface_menu(menu, surface)
        wedge = getattr(self, "wedge_menu_actions", None)
        if wedge is not None:
            wedge(menu, x, y)
        if found is None and self.command is None:
            menu.addSeparator()
            self.fill_designer_menu(menu)
        return menu if [a for a in menu.actions() if not a.isSeparator()] else None

    def _double_click(self, x: float, y: float) -> bool:
        """RF-2: a double click on an item of the support of a designer, with no command, opens its dialog."""

        if self.view_mode == "section" or self.command is not None:
            return False
        found = self.support_item_at(x, y)
        if found is None:
            return False
        self.edit_support_item(*found)
        return True

    def edit_support_item(self, kind: str, index: int) -> None:
        """RF-28: the dialog of item ``index`` of ``kind``; accepted, the item changes in one step, or its points are
        picked again («Pick points again»)."""

        from ogr_infrablock.gui import support_dialogs as dialogs

        support = self.document.project.section("support")
        data = write_item(support.items(kind)[index])
        number = index + 1
        units = self.units()
        if kind == "patterns":
            dialog = dialogs.PatternDialog(self, support, units, data, edit=True, apex=self._apex("perimeter"),
                                           section=self._vertices(), shaft=self._shaft())
            dialog.hide_others.toggled.connect(lambda on: self._only_pattern(index if on else None))
            dialog.finished.connect(lambda *_: self._only_pattern(None))
            repick = lambda values: self._pick_pattern(values, number)  # noqa: E731
        elif kind == "spot_bolts":
            dialog = dialogs.SpotBoltDialog(self, support, units, data, edit=True, apex=self._apex("perimeter"),
                                            section=self._vertices(), shaft=self._shaft())
            repick = lambda values: self._pick_spot(values, number)  # noqa: E731
        elif kind in ("shotcrete_layers", "pressures"):
            dialog = (dialogs.LayerDialog(self, support, units, data, edit=True) if kind == "shotcrete_layers"
                      else dialogs.PressureDialog(self, units, data, edit=True))
            repick = lambda values: self._pick_stretch(kind, values, number)  # noqa: E731
        elif kind == "end_patterns":
            dialog = dialogs.EndPatternDialog(self, support, units, data, edit=True, apex=self._apex("end"),
                                              shaft=self._shaft(), section=self._vertices())
            repick = lambda values: self._pick_inside(kind, values, number)  # noqa: E731
        else:
            dialog = dialogs.EndSpotBoltDialog(self, support, units, data, edit=True, apex=self._apex("end"),
                                               shaft=self._shaft(), section=self._vertices())
            repick = lambda values: self._pick_inside(kind, values, number)  # noqa: E731

        # decision 35 (R01-08, RF-5): «Apply» changes the item in one step and leaves the dialog; OK then gives only
        # what was not applied yet (no empty step in the history)
        applied: list = []

        def apply(values: dict) -> None:
            if self.run_support("support_edit", kind=kind, number=number, item=values) is not None:
                applied[:] = [values]

        dialog.applied.connect(apply)

        def accepted(d):
            values = d.values()
            if applied and not d.repick and values == applied[0]:
                return
            if d.repick:
                for key in ("start", "end", "point"):
                    values.pop(key, None)
                # from a 3D view (decision 59, R01-08) the points are picked in the designer of the item
                if not self._enter("end" if kind.startswith("end_") else "perimeter"):
                    return
                repick(values)
            else:
                self.run_support("support_edit", kind=kind, number=number, item=values)

        self._open(dialog, accepted)

    def _only_pattern(self, index: int | None) -> None:
        """RF-27: «Hide other patterns» while a pattern is edited."""

        self.only_pattern = index
        self._update_scene()

    # -------------------------------------------------------- Bolt Information (RF-25)

    def do_bolt_info(self) -> None:
        if self.bolt_info_window is None:
            from ogr_infrablock.gui.bolt_info import BoltInfoWindow

            self.bolt_info_window = BoltInfoWindow(self)
            self.bolt_info_window.destroyed.connect(lambda *_: setattr(self, "bolt_info_window", None))
        self.bolt_info_window.show()
        self.bolt_info_window.raise_()

    def do_filter_bolt_info(self) -> None:
        from ogr_infrablock.gui.bolt_info import BoltFilterDialog

        dialog = BoltFilterDialog(self, self.app.bolt_fields())
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.accepted.connect(lambda: self.app.set_bolt_fields(dialog.chosen()))
        self.bolt_filter_dialog = dialog
        dialog.open()

