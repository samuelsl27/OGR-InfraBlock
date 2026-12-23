# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What the main window does with the wedges (spec 005, RF-22 to RF-24, RF-26): the panel of the wedges, the
critical wedges in the status bar, «Wedge Information», the filter of its data and the combination analyzer.

A mixin of :class:`~ogr_infrablock.gui.main_window.MainWindow`, as ``joints_window``: it reads the result of the
analysis «wedges» the API keeps and never edits the project but through the API (``run``).
"""

from __future__ import annotations

from PySide6.QtCore import Qt

from ogr_ui.i18n import tr

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.core.joints.combinations import count
from ogr_infrablock.core.project.document import State
from ogr_infrablock.core.wedges.analysis import KEY
from ogr_infrablock.gui.actions import gate
from ogr_infrablock.gui.wedge_fields import chosen, fs_text, wedge_title
from ogr_infrablock.gui.wedges_panel import WedgesPanel

#: the narrowest the critical wedges of the status bar get, in pixels
STATUS_MIN_WIDTH = 120


def critical_text(data: dict | None, units: str) -> str:
    """RF-23: «Lowest FS: Roof [8] 0.000 · Most pressure: Roof [8] 31.8 kPa» for the status bar."""

    if not data:
        return ""
    by_number = {w["number"]: w for w in data["wedges"]}
    critical = data.get("critical", {})
    parts = []
    lowest = by_number.get(critical.get("min_fs"))
    if lowest is not None:
        parts.append(tr("Lowest FS: {wedge} {fs}").format(wedge=wedge_title(lowest), fs=fs_text(lowest["fs"])))
    elif any(w["valid"] for w in data["wedges"]):
        parts.append(tr("Every wedge is stable"))
    most = by_number.get(critical.get("max_pressure"))
    if most is not None:
        pressure = unit_systems.write(most["required_pressure"], "stress", units)
        parts.append(tr("Most pressure: {wedge} {pressure}").format(wedge=wedge_title(most), pressure=pressure))
    return "  ·  ".join(parts)


class WedgesWindow:
    """The wedges' part of the main window."""

    def _build_wedges_panel(self) -> None:
        self.wedges_panel = WedgesPanel(self)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.wedges_panel)
        self.actions_by_key["show_wedges_panel"].setChecked(True)
        self.wedge_info_window = None
        self.analyzer = None

    def wedges_result(self) -> tuple[dict | None, bool]:
        """The data of the result «wedges» the project has, and whether it belongs to the model in use."""

        document = self.document
        picked = self.picked_wedges() if hasattr(self, "picked_wedges") else None
        if picked is not None:  # spec 012, decision 25: the wedges of the sample picked
            return dict(picked), True
        result = document.results.get(KEY)
        if result is None or result.data is None:
            return None, False
        return dict(result.data), document.state_of(KEY) is State.CURRENT

    def wedge_fields(self):
        """The fields the panel and the table show (a preference of the user, decision 9)."""

        return chosen(self.app.wedge_fields())

    def _show_wedges(self) -> None:
        data, current = self.wedges_result()
        units = self.document.project.units
        self.wedges_panel.show_wedges(data, units, self.wedge_fields(), current, self.document.project.section("analysis"))
        label = self.status_slot("wedges")
        text = critical_text(data, units) if current else ""
        label.setText(text)
        # it may be cut when the window is narrow (it never widens the window): the whole text is in its tip
        label.setMinimumWidth(STATUS_MIN_WIDTH)
        label.setToolTip(text or tr("The wedge of least factor of safety and that of the largest required pressure"))
        if self.wedge_info_window is not None:
            self.wedge_info_window.refresh()
        joints = self.document.project.section("joints")
        gate(self.actions_by_key["combination_analyzer"], count(joints.count) > 1,
             tr("There are only three joints: there is no other combination to analyse"))
        if self.analyzer is not None:
            self.analyzer.follow_model()

    def do_show_wedges_panel(self, shown: bool) -> None:
        self.wedges_panel.setVisible(shown)

    def do_wedge_info(self) -> None:
        """RF-22: «Wedge Information», not modal; a second call brings it to the front."""

        if self.wedge_info_window is None:
            from ogr_infrablock.gui.wedge_info import WedgeInfoWindow

            self.wedge_info_window = WedgeInfoWindow(self)
            self.wedge_info_window.destroyed.connect(lambda *_: setattr(self, "wedge_info_window", None))
        self.wedge_info_window.show()
        self.wedge_info_window.raise_()

    def do_filter_wedge_info(self) -> None:
        """RF-22: the data the panel and the table show; accepted, every window shows them."""

        from ogr_infrablock.gui.wedge_info import FieldFilterDialog

        dialog = FieldFilterDialog(self, [f.key for f in self.wedge_fields()])
        dialog.accepted.connect(lambda: self.app.set_wedge_fields(dialog.chosen()))
        self.filter_dialog = dialog
        dialog.open()

    def do_combination_analyzer(self) -> None:
        """RF-26: the analyzer of every combination of three joints, not modal."""

        if self.analyzer is None:
            from ogr_infrablock.gui.combination_analyzer import CombinationAnalyzer

            self.analyzer = CombinationAnalyzer(self)
            self.analyzer.destroyed.connect(lambda *_: setattr(self, "analyzer", None))
        self.analyzer.show()
        self.analyzer.raise_()
