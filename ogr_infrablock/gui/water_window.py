# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What the main window does with the water (spec 007): «Analysis → Water Pressure Grid...», the points of the grid
in the view with their values when «View → Water Grid Values» is ticked (a preference of the user), and why the
action of the grid is grey (B6).

A mixin of :class:`~ogr_infrablock.gui.main_window.MainWindow`, as ``boundaries_window``; it edits the project only
through the API. The type of water of each joint property is edited in «Input Data» (``gui.water_page``).
"""

from __future__ import annotations

from PySide6.QtCore import Qt

from ogr_ui.i18n import tr

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.api.ops.water import describe
from ogr_infrablock.gui.actions import gate
from ogr_infrablock.gui.water_grid_dialog import KIND_QUANTITY, WaterGridDialog


class WaterWindow:
    """The water's part of the main window."""

    def _show_water(self) -> None:
        """RF-15: the points of the grid in the view, with their values written in the unit of their kind when the
        user wants them; the action of the grid grey with its reason in a shaft (B6)."""

        project = self.document.project
        grid = project.section("water").grid
        values = self.app.water_grid_values()
        labels = ()
        if values:
            quantity = KIND_QUANTITY[grid.kind]
            labels = tuple(unit_systems.write(v, quantity, project.units) for _, _, v in grid.points)
        self.view.set_water_grid(tuple((x, y) for x, y, _ in grid.points), labels)
        actions = self.actions_by_key
        if "water_grid" not in actions:
            return
        actions["water_grid_values"].setChecked(values)
        shaft = project.section("analysis").shaft
        gate(actions["water_grid"], not shaft,
             tr("In a vertical shaft the section is horizontal: the water is given by depth (Joint Properties)"))

    def do_water_grid(self) -> None:
        """RF-10: the dialog of the grid; accepted, its points, kind and method in one step."""

        grid = describe(self.document.project)["grid"]
        dialog = WaterGridDialog(self, grid, self.units())
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.accepted.connect(lambda: self._put_grid(dialog.values()))
        self.grid_dialog_water = dialog
        dialog.open()

    def _put_grid(self, values: dict) -> None:
        if self.run("water_grid_set", compute=False, **values) is not None:
            self.changed()

    def do_water_grid_values(self, on: bool) -> None:
        """RF-15: show or hide the values of the points of the grid in the view (a preference of the user)."""

        self.app.set_water_grid_values(bool(on))
