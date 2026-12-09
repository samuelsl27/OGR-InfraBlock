# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What the main window does with the field stress (spec 008): «Analysis → Field Stress...» with its warning first
(RF-1), and the mark of the status bar while the factors of safety include the field stress (RF-18, B11).

A mixin of :class:`~ogr_infrablock.gui.main_window.MainWindow`, as ``water_window``; it edits the project only
through the API. The panel of the wedges and «Wedge Information» mark each wedge themselves.
"""

from __future__ import annotations

from PySide6.QtCore import Qt

from ogr_ui.i18n import tr

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.api.ops.stress import describe
from ogr_infrablock.core.stress.field import ground_line
from ogr_infrablock.gui.stress_dialog import FieldStressDialog, StressWarning


class StressWindow:
    """The field stress's part of the main window."""

    def do_field_stress(self) -> None:
        """RF-1: the warning, unless the user hid it; then the dialog."""

        if self.app.field_stress_warning_hidden():
            self._open_field_stress()
            return
        warning = StressWarning(self)
        warning.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        warning.accepted.connect(lambda: self._after_warning(warning.hidden()))
        self.stress_warning = warning
        warning.open()

    def _after_warning(self, hidden: bool) -> None:
        if hidden:
            self.app.hide_field_stress_warning()
        self._open_field_stress()

    def _open_field_stress(self) -> None:
        project = self.document.project
        weight = unit_systems.write(project.section("excavation").rock_unit_weight, "unit_weight", project.units)
        dialog = FieldStressDialog(self, describe(project)["stress"], self.units(), project.section("analysis").shaft,
                                   ground_line(project) is not None, weight)
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.accepted.connect(lambda: self._put_stress(dialog.values()))
        self.stress_dialog = dialog
        dialog.open()

    def _put_stress(self, values: dict) -> None:
        if self.run("stress_set", compute=False, **values) is not None:
            self.changed()

    def _show_stress(self) -> None:
        """RF-18: «FS with field stress» on the status bar while the wedges shown include it (B11)."""

        data, _ = self.wedges_result()
        acting = bool(data and (data.get("stress") or {}).get("acts"))
        label = self.status_slot("stress")
        label.setText(tr("FS with field stress") if acting else "")
        label.setToolTip(tr("The factors of safety of the perimeter wedges include the field stress, which can only "
                            "raise them: not for the long term") if acting else "")
        label.setVisible(acting)
