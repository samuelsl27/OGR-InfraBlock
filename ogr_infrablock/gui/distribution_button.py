# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The distribution of a datum of a page of the editor of joint properties (spec 012, RF-5; decision 9): a button
beside the datum, shown in a probabilistic analysis, with the summary of the distribution («Normal, σ = 5»), that opens
the editor of a distribution of OGR-CoreBlock 016c with the datum as its mean (decision 6), as the common editor does
for its parameters."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QToolButton

from ogr_coreblock.ui.editors import DistributionDialog, DistributionValue
from ogr_coreblock.ui.editors.orientations import distribution_summary
from ogr_ui.i18n import tr

from ogr_infrablock.gui.steady_dialogs import hold_editor


class DistributionButton(QToolButton):
    """``mean()`` gives the datum; ``value`` the distribution (None: none); ``changed`` when it is applied."""

    changed = Signal()

    def __init__(self, mean, quantity, units, label: str, parent=None) -> None:
        super().__init__(parent)
        self.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)
        self._mean, self._quantity, self._units, self._label = mean, quantity, units, label
        self.value: DistributionValue | None = None
        self.dialog = None
        self.clicked.connect(self.edit)
        self.show_value()

    def set_value(self, value: DistributionValue | None) -> None:
        self.value = value
        self.show_value()

    def show_value(self) -> None:
        self.setText(distribution_summary(self.value or DistributionValue()))
        self.setToolTip(tr("The distribution of this datum in the probabilistic analysis"))

    def edit(self) -> DistributionDialog:
        value = (self.value or DistributionValue()).with_mean(self._mean())
        dialog = DistributionDialog(value, self, quantity=self._quantity, units=self._units, label=tr(self._label),
                                    mean_fixed=True)
        hold_editor(dialog)  # spec 001, decision 53 (R01-27, RF-3): its size and its buttons stay
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.applied.connect(self._applied)
        self.dialog = dialog
        dialog.show()
        return dialog

    def _applied(self, value: DistributionValue) -> None:
        self.set_value(value)
        self.changed.emit()
