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
        self._follow_input_data()
        excavation = project.section("excavation")
        trend, _ = axis_of(project)
        self.axis_panel.show_axis(trend, excavation.plunge, project.section("analysis").shaft)

    def apply_axis(self, **axis) -> None:
        """RF-4: the trend or the plunge of the panel, one step «Tunnel axis», then recompute and redraw."""

        if self.run("excavation_set", compute=False, **axis) is not None:
            self.changed()

    def do_show_axis_panel(self, shown: bool) -> None:
        self.axis_panel.setVisible(shown)

    def _open_input_data(self):
        """The dialog «Input Data» open now, or None."""

        dialog = self.input_dialog
        try:
            return dialog if dialog is not None and dialog.isVisible() else None
        except RuntimeError:  # deleted on closing
            return None

    def do_input_data(self, tab: str = "general") -> None:
        """RF-25: «Input Data» (spec 004, RF-33: on the tab ``tab``); accepted, its values in one step «Input
        data». Spec 003, decision 21 (R01-11, RF-3): not modal, with «Apply»; asked again while it is open, it comes to
        the front on the tab asked."""

        tab = tab if isinstance(tab, str) else "general"
        dialog = self._open_input_data()
        if dialog is not None:
            dialog.open_tab(tab)
            dialog.raise_()
            dialog.activateWindow()
            return
        data = self.run("excavation_get")
        joints = self.run("joints_get")
        if data is None or joints is None:
            return
        project = self.document.project
        probabilistic = bool(project.section("settings").analyses.get("probabilistic"))  # spec 012
        analysis = project.section("analysis")
        design = {"design_fs": analysis.design_fs, "over_design": analysis.standard.over_design}
        dialog = InputDataDialog(self, data, self.units(), joints["joints"], water_context_of(project),
                                 probabilistic=probabilistic, design=design)
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.open_tab(tab)
        dialog.accepted.connect(lambda: self.apply_input_data(dialog.values()))
        dialog.applied.connect(lambda: self.apply_input_data(dialog.values(), dialog))
        #: decision 21: the model the dialog shows; another one in the document means it changed another way
        dialog.based_on = project
        self.input_dialog = dialog
        dialog.show()

    def apply_input_data(self, values: dict, dialog=None) -> None:
        """The values of «Input Data» in one step; ``dialog``, the dialog that stays open after «Apply» (decision 21),
        which shows the model it made."""

        if self.run("input_data_set", compute=False, **values) is not None:
            if dialog is not None:
                dialog.based_on = self.document.project
            self.changed()

    def _follow_input_data(self) -> None:
        """Spec 003, decision 21 (R01-11, RF-3): «Input Data» open while the model changed another way (undo, the panel
        of the axis, another dialog) is made again with the model, on the same tab and in the same place; what was typed
        and not applied is lost, and the status bar says so. Otherwise «Apply» would write over the change."""

        dialog = self._open_input_data()
        if dialog is None or getattr(dialog, "based_on", None) is self.document.project:
            return
        from ogr_infrablock.gui.input_data import TABS

        tab, geometry = TABS[dialog.tabs.currentIndex()], dialog.geometry()
        dialog.based_on = self.document.project  # once: closing it refreshes nothing, but be safe
        dialog.close()
        self.input_dialog = None
        self.do_input_data(tab)
        if self.input_dialog is not None:
            self.input_dialog.setGeometry(geometry)
        from ogr_ui.i18n import tr

        self.statusBar().showMessage(tr("Input Data shows the model again: it changed outside the dialog, and what was "
                                        "not applied is lost"), 10000)
