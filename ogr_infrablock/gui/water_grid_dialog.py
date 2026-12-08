# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""«Analysis → Water Pressure Grid...» (spec 007, RF-10, RF-11, RF-21; plan, «Diálogo "Water Pressure Grid..."»).

The table of coordinates of spec 002 with a third column, the value of each point, and above it the kind of the
values (pore pressure, total head, pressure head: the header of the column says its unit, B12) and the method of
interpolation. It types, pastes, imports and exports as that table does (B8), in the units of the project. While
a cell is not a number, or two rows are at the same place with different values (RF-21), OK is grey with the
reason (B6). Opened with ``open()``; the window applies :meth:`values` through the API in one step «Water
pressure grid».
"""

from __future__ import annotations

from PySide6.QtWidgets import QComboBox, QFormLayout

from ogr_coreblock.ui.editors import Units
from ogr_coreblock.units import Quantity
from ogr_ui.i18n import tr

from ogr_infrablock.core.water.model import KINDS, METHODS, same_places
from ogr_infrablock.gui.coordinate_table import CoordinateTableDialog

#: RF-10: the kinds of value, their names (texts of the interface) and their quantities
KIND_TEXTS = {"pore_pressure": "Pore pressure", "total_head": "Total head", "pressure_head": "Pressure head"}
KIND_QUANTITY = {"pore_pressure": Quantity.STRESS, "total_head": Quantity.LENGTH, "pressure_head": Quantity.LENGTH}
#: RF-12: the methods of interpolation (texts of the interface)
METHOD_TEXTS = {"thin_plate_spline": "Thin plate spline", "local_thin_plate_spline": "Local thin plate spline",
                "chugh": "Chugh", "modified_chugh": "Modified Chugh", "delaunay": "Delaunay triangulation (linear)",
                "inverse_distance": "Inverse distance", "linear_by_elevation": "Linear by elevation"}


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
        form = QFormLayout()
        form.addRow(tr("Value of the points"), self.kind)
        form.addRow(tr("Interpolation"), self.method)
        self.layout().insertLayout(0, form)
        self.kind.currentIndexChanged.connect(self._kind_changed)

    def _kind_changed(self, *_args) -> None:
        """RF-10: the header and the unit of the values follow the kind; the numbers stay as they are written."""

        key = self.kind.currentData()
        self.set_extra(tr(KIND_TEXTS[key]), KIND_QUANTITY[key])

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
        """What ``water_grid_set`` takes: the points in internal units, the kind and the method."""

        return {"points": [list(p) for p in self.points()], "kind": self.kind.currentData(),
                "method": self.method.currentData()}
