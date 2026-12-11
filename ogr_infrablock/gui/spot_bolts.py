# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""«Edit Spot Bolts...» (spec 011, RF-13, from spec 009, RF-14; decisions 20 and 42).

A list of the spot bolts of the perimeter and of the ends, each with its point, its offset along the tunnel, its
orientation and its length in the units of the project; «Edit...» (or a double click) opens its dialog of spec 009,
which moves it (its point on the boundary, its offset, its orientation, its length) in one step, and every view
redraws it. Not modal. It is the keyboard way (B7) of «Move Spot Bolts», the handles in 3D (change of 2026-12-11).
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QDialogButtonBox, QListWidget, QListWidgetItem, QPushButton, QVBoxLayout

from ogr_ui.i18n import tr

from ogr_infrablock.api import units as unit_systems


class SpotBoltsDialog(QDialog):
    """The spot bolts of the project of ``window``."""

    def __init__(self, window) -> None:
        super().__init__(window)
        self.window_ = window
        self.setWindowTitle(tr("Edit Spot Bolts"))
        self.setModal(False)
        self.list = QListWidget()
        self.list.setObjectName("spot_bolts")
        self.list.itemDoubleClicked.connect(lambda _item: self.edit())
        self.edit_button = QPushButton(tr("Edit..."))
        self.edit_button.clicked.connect(self.edit)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.addButton(self.edit_button, QDialogButtonBox.ButtonRole.ActionRole)
        buttons.rejected.connect(self.reject)
        layout = QVBoxLayout(self)
        layout.addWidget(self.list)
        layout.addWidget(buttons)
        self.resize(520, 300)
        self.fill()

    def fill(self) -> None:
        project = self.window_.document.project
        support = project.section("support")
        units = project.units
        names = {p.key: p.name for p in support.bolt_properties}
        chosen = self.list.currentRow()
        self.list.clear()

        def length(value: float) -> str:
            return unit_systems.write(value, "length", units)

        for index, bolt in enumerate(support.spot_bolts):
            text = tr("Spot bolt {number}: ({x}, {y}), offset {offset}, {length}, {name}").format(
                number=index + 1, x=length(bolt.point[0]), y=length(bolt.point[1]), offset=length(bolt.offset),
                length=length(bolt.length), name=names.get(bolt.property, bolt.property))
            self._add(text, "spot_bolts", index)
        for index, bolt in enumerate(support.end_spot_bolts):
            end = tr("near end") if bolt.end == "near" else tr("far end")
            text = tr("End spot bolt {number} ({end}): ({x}, {y}), {length}, {name}").format(
                number=index + 1, end=end, x=length(bolt.point[0]), y=length(bolt.point[1]),
                length=length(bolt.length), name=names.get(bolt.property, bolt.property))
            self._add(text, "end_spot_bolts", index)
        if self.list.count():
            self.list.setCurrentRow(min(max(chosen, 0), self.list.count() - 1))
        self.edit_button.setEnabled(self.list.count() > 0)
        self.edit_button.setToolTip("" if self.list.count() else tr("There are no spot bolts: add one in a support "
                                                                     "designer"))

    def _add(self, text: str, kind: str, index: int) -> None:
        item = QListWidgetItem(text)
        item.setData(Qt.ItemDataRole.UserRole, (kind, index))
        self.list.addItem(item)

    def edit(self) -> None:
        """The dialog of spec 009 of the spot bolt chosen (RF-28 of spec 009)."""

        item = self.list.currentItem()
        if item is None:
            return
        kind, index = item.data(Qt.ItemDataRole.UserRole)
        self.window_.edit_support_item(kind, index)
