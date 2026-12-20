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
END_ACTIONS = {("near",): "end_near", ("far",): "end_far", ("near", "far"): "end_both"}
VISIBILITY_ACTIONS = {"crossing": "bolts_crossing", "all": "bolts_all", "none": "bolts_none"}
#: the commands of the perimeter and of the ends (decision 2: they take the window to their designer)
PERIMETER_ACTIONS = ("add_bolt_pattern", "add_spot_bolt", "add_shotcrete_layer", "add_pressure")
END_ACTIONS_SUPPORT = ("add_end_bolt_pattern", "add_end_spot_bolt", "end_shotcrete_pressure")


class SupportWindow:
    """The support's part of the main window."""

    def _build_support(self) -> None:
        self.view_mode = "section"
        self.end_shown: tuple[str, ...] = ("near",)
        self.only_pattern: int | None = None
        self.support_marks: list = []
        self.bolt_info_window = None
        self.view.cursor_moved.connect(self._hover)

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
        for ends, key in END_ACTIONS.items():
            self.actions_by_key[key].setChecked(self.end_shown == ends)
            gate(self.actions_by_key[key], self.view_mode == "end", tr("Only in the end support designer"))
        visibility = self.app.bolt_visibility()
        for value, key in VISIBILITY_ACTIONS.items():
            self.actions_by_key[key].setChecked(visibility == value)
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
        scene = build_scene(self.document.project, data, self.view_mode, self.end_shown, self.app.bolt_visibility(),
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

    def do_bolts_crossing(self) -> None:
        self.app.set_bolt_visibility("crossing")

    def do_bolts_all(self) -> None:
        self.app.set_bolt_visibility("all")

    def do_bolts_none(self) -> None:
        self.app.set_bolt_visibility("none")

    # -------------------------------------------------------- the API, with the marks of RF-19

    def run_support(self, name: str, **arguments):
        """An operation of the support; its error is said and, an overlap of pressures, marked (RF-19)."""

        try:
            done = call(self.app.workspace, name, project_id=self.project_id, compute=False, **arguments)
        except ProjectError as error:
            self.statusBar().showMessage(text_of(error.said), 10000)
            self.support_marks = [list(error.stretch)] if getattr(error, "stretch", None) else []
            self._update_scene()
            return None
        self.support_marks = []
        self.changed()
        return done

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

        dialog = bolt_properties_dialog(self, self.document.project.section("support"), self.units())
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
                                 apex=self._apex("perimeter")), lambda d: self._pick_pattern(d.values()))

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
                                  apex=self._apex("perimeter")), lambda d: self._pick_spot(d.values()))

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
        self._open(EndPatternDialog(self, support, self.units(), data, apex=self._apex("end"), shaft=self._shaft()),
                   lambda d: self._pick_inside("end_patterns", d.values()))

    def do_add_end_spot_bolt(self) -> None:
        from ogr_infrablock.gui.support_dialogs import EndSpotBoltDialog

        if not self._enter("end"):
            return
        support = self.document.project.section("support")
        data = write_item(EndSpotBolt(end=self.end_shown[0], property=support.bolt_properties[0].key))
        self._open(EndSpotBoltDialog(self, support, self.units(), data, apex=self._apex("end"), shaft=self._shaft()),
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

    def edit_support_item(self, kind: str, index: int) -> None:
        """RF-28: the dialog of item ``index`` of ``kind``; accepted, the item changes in one step, or its points are
        picked again («Pick points again»)."""

        from ogr_infrablock.gui import support_dialogs as dialogs

        support = self.document.project.section("support")
        data = write_item(support.items(kind)[index])
        number = index + 1
        units = self.units()
        if kind == "patterns":
            dialog = dialogs.PatternDialog(self, support, units, data, edit=True, apex=self._apex("perimeter"))
            dialog.hide_others.toggled.connect(lambda on: self._only_pattern(index if on else None))
            dialog.finished.connect(lambda *_: self._only_pattern(None))
            repick = lambda values: self._pick_pattern(values, number)  # noqa: E731
        elif kind == "spot_bolts":
            dialog = dialogs.SpotBoltDialog(self, support, units, data, edit=True, apex=self._apex("perimeter"))
            repick = lambda values: self._pick_spot(values, number)  # noqa: E731
        elif kind in ("shotcrete_layers", "pressures"):
            dialog = (dialogs.LayerDialog(self, support, units, data, edit=True) if kind == "shotcrete_layers"
                      else dialogs.PressureDialog(self, units, data, edit=True))
            repick = lambda values: self._pick_stretch(kind, values, number)  # noqa: E731
        elif kind == "end_patterns":
            dialog = dialogs.EndPatternDialog(self, support, units, data, edit=True, apex=self._apex("end"),
                                              shaft=self._shaft())
            repick = lambda values: self._pick_inside(kind, values, number)  # noqa: E731
        else:
            dialog = dialogs.EndSpotBoltDialog(self, support, units, data, edit=True, apex=self._apex("end"),
                                               shaft=self._shaft())
            repick = lambda values: self._pick_inside(kind, values, number)  # noqa: E731

        def accepted(d):
            values = d.values()
            if d.repick:
                for key in ("start", "end", "point"):
                    values.pop(key, None)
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

