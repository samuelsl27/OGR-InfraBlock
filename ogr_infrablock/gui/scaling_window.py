# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What the main window does with the scaling of the wedges and the filters (spec 010): «Analysis → Scale
Wedges...» (not modal, RF-3 to RF-5, RF-9 to RF-11), «Analysis → Failure Mode Filter...» (RF-12, RF-13), the menu of
a wedge in the panel and in the designers (RF-10) and the mark of the status bar while a filter excludes wedges
(RF-14).

A mixin of :class:`~ogr_infrablock.gui.main_window.MainWindow`, as ``stress_window``; it edits the project only
through the API.
"""

from __future__ import annotations

from PySide6.QtCore import QPoint, Qt
from PySide6.QtWidgets import QMenu

from ogr_ui.i18n import tr

from ogr_infrablock.gui.actions import gate
from ogr_infrablock.gui.filter_dialog import FailureModeFilterDialog
from ogr_infrablock.gui.said import said_of, text_of
from ogr_infrablock.gui.scale_dialog import ScaleWedgesDialog
from ogr_infrablock.gui.support_drawing import wedge_at
from ogr_infrablock.gui.wedge_fields import wedge_title


def _filtered(wedge: dict) -> bool:
    reason = wedge.get("reason") or {}
    return str(reason.get("code", "")).startswith("wedge.filtered")


class ScalingWindow:
    """The scaling's and the filters' part of the main window."""

    def _build_scaling(self) -> None:
        self.scale_dialog = None
        self.filter_dialog_window = None
        panel = self.wedges_panel.list
        panel.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        panel.customContextMenuRequested.connect(self._panel_menu)
        self.view.context_requested.connect(self._view_menu)

    def _combination_joints(self) -> list[tuple[int, float, float]]:
        joints = self.document.project.section("joints")
        return [(number, joint.dip, joint.dip_direction) for number, joint in zip(joints.combination, joints.chosen())]

    # -------------------------------------------------------- «Scale Wedges...»

    def do_scale_wedges(self, target=None) -> None:
        """RF-3: the dialog, not modal, on all the wedges or on ``target`` (RF-10); a second call brings it to the
        front with that wedge."""

        target = target if isinstance(target, int) and not isinstance(target, bool) else None
        if self.scale_dialog is not None:
            if target is not None:
                self.scale_dialog.choose(target)
            self.scale_dialog.show()
            self.scale_dialog.raise_()
            return
        data = self.run("scaling_get")
        if data is None:
            return
        dialog = ScaleWedgesDialog(self, data, self.units(), self._combination_joints(), target)
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.applied.connect(self._apply_scaling)
        dialog.maximized.connect(self._maximize_scaling)
        dialog.destroyed.connect(lambda *_: setattr(self, "scale_dialog", None))
        self.scale_dialog = dialog
        dialog.show()

    def _apply_scaling(self, targets: dict) -> None:
        if self.run("scaling_set", targets=targets, compute=False) is not None:
            self.changed()

    def _maximize_scaling(self) -> None:
        """RF-9: one step that undoes (B9)."""

        if self.run("scaling_maximize", compute=False) is not None:
            self.changed()

    # -------------------------------------------------------- «Failure Mode Filter...»

    def do_failure_mode_filter(self) -> None:
        data = self.run("filter_get")
        if data is None:
            return
        dialog = FailureModeFilterDialog(self, data["filter"], self._combination_joints())
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.accepted.connect(lambda: self._put_filter(dialog.values()))
        self.filter_dialog_window = dialog
        dialog.open()

    def _put_filter(self, values: dict) -> None:
        if self.run("filter_set", compute=False, **values) is not None:
            self.changed()

    # -------------------------------------------------------- the menu of a wedge (RF-10)

    def wedge_menu(self, number: int, name: str) -> QMenu:
        """The menu of wedge ``number``: «Scale Wedge [n]...»."""

        menu = QMenu(self)
        action = menu.addAction(tr("Scale Wedge {wedge}...").format(wedge=name))
        action.setObjectName("scale_this_wedge")
        action.triggered.connect(lambda: self.do_scale_wedges(int(number)))
        gate(action, self.actions_by_key["scale_wedges"].isEnabled(), self.actions_by_key["scale_wedges"].statusTip())
        return menu

    def _menu_for(self, number: int | None):
        data, _ = self.wedges_result()
        if number is None or not data:
            return None
        wedge = next((w for w in data["wedges"] if w["number"] == number), None)
        return None if wedge is None else self.wedge_menu(number, wedge_title(wedge))

    def _panel_menu(self, at: QPoint) -> None:
        item = self.wedges_panel.list.itemAt(at)
        if item is None:
            return
        menu = self._menu_for(item.data(0, Qt.ItemDataRole.UserRole))
        if menu is not None:
            self.context_menu = menu
            menu.popup(self.wedges_panel.list.viewport().mapToGlobal(at))

    def wedge_menu_actions(self, menu, x: float, y: float) -> None:
        """The commands of the wedge under (x, y) of a designer in ``menu`` (RF-10), after those of the support."""

        data, _ = self.wedges_result()
        number = wedge_at(self.view.scene, x, y)
        wedge = next((w for w in (data or {}).get("wedges", []) if w["number"] == number), None)
        if wedge is None:
            return
        if menu.actions():
            menu.addSeparator()
        action = menu.addAction(tr("Scale Wedge {wedge}...").format(wedge=wedge_title(wedge)))
        action.setObjectName("scale_this_wedge")
        action.triggered.connect(lambda: self.do_scale_wedges(int(number)))
        gate(action, self.actions_by_key["scale_wedges"].isEnabled(), self.actions_by_key["scale_wedges"].statusTip())

    def _view_menu(self, x: float, y: float, where) -> None:
        """RF-10, and spec 009, decision 34 (R01-08, RF-1): the menu of a designer, with the support and the wedge
        under the cursor."""

        menu = self.designer_menu(x, y)
        if menu is None:
            menu = self.geometry_menu(x, y)  # spec 002, decision 34 (R01-09, RF-5): the view of the section
        if menu is not None:
            self.context_menu = menu
            menu.popup(where)

    # -------------------------------------------------------- what it shows

    def _show_scaling(self) -> None:
        """The gates of the two actions, the mark of the filter on the status bar (RF-14) and the open dialog."""

        project = self.document.project
        has_section = project.section("section") is not None
        for key in ("scale_wedges", "failure_mode_filter"):
            gate(self.actions_by_key[key], has_section, tr("There is no section: draw one or use a template"))
        data, current = self.wedges_result()
        excluded = [w for w in (data or {}).get("wedges", ()) if _filtered(w)]
        label = self.status_slot("filter")
        applied = project.section("filter").excludes_any()
        if applied and data:
            label.setText(tr("Filter: {count} of {total} wedges excluded").format(count=len(excluded),
                                                                                total=len(data["wedges"])))
            label.setToolTip("\n".join(f"{wedge_title(w)}: {text_of(said_of(w['reason']))}" for w in excluded)
                             or tr("The filters exclude no wedge of this combination"))
        label.setVisible(bool(applied and data))
        if self.scale_dialog is not None and current:
            data = self.run("scaling_get", compute=False)
            if data is not None:
                self.scale_dialog.update_data(data)
