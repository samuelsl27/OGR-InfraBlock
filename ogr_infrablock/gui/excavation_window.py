# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What the main window does with the axis of the excavation and the mode of analysis (spec 003): the
panel of the axis, «Input Data» and what they show.

A mixin of :class:`~ogr_infrablock.gui.main_window.MainWindow`, as ``section_window``: it edits the
project only through the API (``run``) and then calls ``changed`` (recompute and redraw, RF-4).
"""

from __future__ import annotations

from PySide6.QtCore import Qt

from ogr_infrablock.core.excavation.model import axis_of
from ogr_infrablock.gui.axis_panel import AxisPanel
from ogr_infrablock.gui.input_data import InputDataDialog


def water_context_of(project) -> dict:
    """Spec 007: what the page «Water Pressure» says of ``project`` (``gui.water_page``): the mode, the surface
    that is the piezometric line (the ground one, or the truncation one without it, when it fits the section),
    the plane at the roof end of a shaft, the points of the grid and whether the length is ticked."""

    from ogr_infrablock.core.water.pressure import water_context

    context = water_context(project)
    boundaries = project.section("boundaries")
    surface = None
    if context.surface is not None:
        surface = "ground" if boundaries.ground is not None else "truncation"
    plane = None
    if context.plane is not None:
        plane = "ground_plane" if boundaries.ground_plane.on else "near_end_plane"
    return {"shaft": context.shaft, "surface": surface, "plane": plane, "grid_points": len(context.grid.points),
            "length_on": project.section("excavation").length_on}


class ExcavationWindow:
    """The excavation's part of the main window."""

    def _build_axis_panel(self) -> None:
        self.axis_panel = AxisPanel(self)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.axis_panel)
        self.actions_by_key["show_axis_panel"].setChecked(True)
        self.input_dialog = None

    def has_document(self) -> bool:
        """Whether the project of the window is still open (a window that closes loses it first)."""

        return self.project_id in self.app.workspace.documents

    def _show_excavation(self) -> None:
        project = self.document.project
        excavation = project.section("excavation")
        trend, _ = axis_of(project)
        self.axis_panel.show_axis(trend, excavation.plunge, project.section("analysis").shaft)

    def apply_axis(self, **axis) -> None:
        """RF-4: the trend or the plunge of the panel, one step «Tunnel axis», then recompute and redraw."""

        if self.run("excavation_set", compute=False, **axis) is not None:
            self.changed()

    def do_show_axis_panel(self, shown: bool) -> None:
        self.axis_panel.setVisible(shown)

    def do_input_data(self, tab: str = "general") -> None:
        """RF-25: «Input Data» (spec 004, RF-33: on the tab ``tab``); accepted, its values in one step «Input
        data»."""

        data = self.run("excavation_get")
        joints = self.run("joints_get")
        if data is None or joints is None:
            return
        probabilistic = bool(self.document.project.section("settings").analyses.get("probabilistic"))  # spec 012
        dialog = InputDataDialog(self, data, self.units(), joints["joints"], water_context_of(self.document.project),
                                 probabilistic=probabilistic)
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.open_tab(tab if isinstance(tab, str) else "general")
        dialog.accepted.connect(lambda: self.apply_input_data(dialog.values()))
        self.input_dialog = dialog
        dialog.open()

    def apply_input_data(self, values: dict) -> None:
        if self.run("input_data_set", compute=False, **values) is not None:
            self.changed()
