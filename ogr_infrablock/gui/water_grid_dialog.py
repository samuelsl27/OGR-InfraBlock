# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""«Analysis → Water Pressure Grid...» (spec 007, RF-10, RF-11, RF-21, RF-23, RF-24, RF-26; plan, «Diálogo "Water
Pressure Grid..."»).

The table of coordinates of spec 002 with a third column, the value of each point, and above it the kind of the
values (pore pressure, total head, pressure head: the header of the column says its unit, B12), the method of
interpolation and whether the excavation drains, with a note that says what is interpolated (RF-26). Ticking that box
takes the modified Chugh method and greys the others with their reason (RF-24, B6). It types, pastes, imports and
exports as that table does (B8), in the units of the project. While a cell is not a number, or two rows are at the
same place with different values (RF-21), OK is grey with the reason (B6). Opened with ``open()``; the window applies
:meth:`values` through the API in one step «Water pressure grid».
"""

from __future__ import annotations

from PySide6.QtWidgets import QCheckBox, QComboBox, QFormLayout, QLabel

from ogr_coreblock.ui.editors import Units
from ogr_coreblock.units import Quantity
from ogr_ui.i18n import tr
from ogr_ui.themes import theme_color

from ogr_infrablock.core.water.model import DRAINED_METHODS, KINDS, METHOD_TEXTS, METHODS, same_places
from ogr_infrablock.gui.coordinate_table import CoordinateTableDialog

#: RF-10: the kinds of value, their names (texts of the interface) and their quantities
KIND_TEXTS = {"pore_pressure": "Pore pressure", "total_head": "Total head", "pressure_head": "Pressure head"}
KIND_QUANTITY = {"pore_pressure": Quantity.STRESS, "total_head": Quantity.LENGTH, "pressure_head": Quantity.LENGTH}
#: RF-12: the methods of interpolation (texts of the interface): ``METHOD_TEXTS`` of the model, which the report writes
#: too


class WaterGridDialog(CoordinateTableDialog):
    """``grid`` is what ``water_grid_get`` gives under «grid» (internal units); ``units`` those of the project."""

    def __init__(self, parent, grid: dict, units: Units) -> None:
        kind = grid["kind"]
        super().__init__(parent, [tuple(p) for p in grid["points"]], units,
                         extra=(tr(KIND_TEXTS[kind]), KIND_QUANTITY[kind]))
        self.setWindowTitle(tr("Water Pressure Grid"))
        self.setObjectName("water_grid_dialog")
        self.kind = QComboBox()
        self.kind.setObjectName("water_grid_kind")
        for key in KINDS:
            self.kind.addItem(tr(KIND_TEXTS[key]), key)
        self.kind.setCurrentIndex(self.kind.findData(kind))
        self.method = QComboBox()
        self.method.setObjectName("water_grid_method")
        for key in METHODS:
            self.method.addItem(tr(METHOD_TEXTS[key]), key)
        self.method.setCurrentIndex(self.method.findData(grid["method"]))
        self.method.setToolTip(tr("Where the method gives no value, the local thin plate spline, and then the "
                                  "inverse distance, give it"))
        # RF-23, RF-24: the excavation drains
        self.drained = QCheckBox(tr("The excavation drains"))
        self.drained.setObjectName("water_grid_drained")
        self.drained.setToolTip(tr("Its boundary goes into the grid with zero pressure, a point every metre at most, "
                                   "for the perimeter wedges; the end wedges take zero pressure on their face. The "
                                   "grid is then interpolated by the modified Chugh method"))
        self.drained.setChecked(bool(grid.get("drained", False)))
        # RF-26: what is interpolated, and what the box asks of the points
        self.note = QLabel(tr("The values are interpolated as they are given and turned into pressure at each point "
                              "of a joint (γw·(h − y) for a total head, γw·hp for a pressure head); a negative "
                              "pressure is dropped only then."))
        self.note.setObjectName("water_grid_note")
        self.note.setWordWrap(True)
        self.risk = QLabel(tr("With the excavation draining, the pressure is taken linear between it and the nearest "
                              "points, and near it the pressure grows faster than that: with no points near it, the "
                              "small wedges may take less water than they have."))
        self.risk.setObjectName("water_grid_risk")
        self.risk.setWordWrap(True)
        form = QFormLayout()
        form.addRow(tr("Value of the points"), self.kind)
        form.addRow(tr("Interpolation"), self.method)
        form.addRow(self.drained)
        form.addRow(self.note)
        form.addRow(self.risk)
        self.layout().insertLayout(0, form)
        self.kind.currentIndexChanged.connect(self._kind_changed)
        self.drained.toggled.connect(self._drained_changed)
        self._drained_changed()

    def _kind_changed(self, *_args) -> None:
        """RF-10: the header and the unit of the values follow the kind; the numbers stay as they are written."""

        key = self.kind.currentData()
        self.set_extra(tr(KIND_TEXTS[key]), KIND_QUANTITY[key])

    def _drained_changed(self, *_args) -> None:
        """RF-24: with the box ticked only the modified Chugh method, the others grey with their reason (B6) and the
        method taken if another was chosen; RF-26: the risk it brings, in the colour of a warning."""

        drained = self.drained.isChecked()
        model = self.method.model()
        for row in range(self.method.count()):
            allowed = not drained or self.method.itemData(row) in DRAINED_METHODS
            item = model.item(row)
            item.setEnabled(allowed)
            item.setToolTip("" if allowed else tr("With the excavation draining, the other methods fall well below "
                                                  "the pressure near it"))
        if drained and self.method.currentData() not in DRAINED_METHODS:
            self.method.setCurrentIndex(self.method.findData(DRAINED_METHODS[0]))
        # B11: what may be on the unsafe side, in the colour of a warning while it acts; always there, so that
        # ticking the box moves nothing (spec 001, decision 53)
        self.risk.setStyleSheet(f"color: {theme_color('warning' if drained else 'muted')};")

    def problem(self) -> str:
        reason = super().problem()
        if reason:
            return reason
        rows, points = [], []
        for row in range(self.table.rowCount()):
            values = [self._value(row, column) for column in range(self.columns)]
            if None not in values:
                rows.append(row)
                points.append(tuple(values))
        clashes, _ = same_places(points)
        if clashes:
            first, second = clashes[0]
            return tr("Rows {first} and {second} are at the same place with different values").format(
                first=rows[first] + 1, second=rows[second] + 1)
        return ""

    def values(self) -> dict:
        """What ``water_grid_set`` takes: the points in internal units, the kind, the method and whether the
        excavation drains."""

        return {"points": [list(p) for p in self.points()], "kind": self.kind.currentData(),
                "method": self.method.currentData(), "drained": self.drained.isChecked()}
