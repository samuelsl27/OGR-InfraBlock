# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""«Statistics → Bolt Properties... / Shotcrete Properties... / Field Stress...» (spec 012, RF-6 to RF-8; decision 12).

As the dialogs of the reference program (its captures 098, 099): the properties on the left («Show only used» leaves
those some installed support uses), the table of the variables of the one chosen (datum, distribution, mean, standard
deviation, relative limits) with «Add» and «Delete», and the editor of a distribution of OGR-CoreBlock 016c under it for
the row chosen. With the bolts, «Use random bolt offset» (RF-7) and, while it is unticked and there are perimeter
patterns, the line under it that says what is not tested (decision 49, R01-25 of the review). The mean of a variable is its datum (decision 6): the
editor shows it fixed. Not modal; «Apply» and «OK» send everything in one step «Probabilistic settings»
(``probabilistic_set``); what does not act, or leaves the range of its datum, is said and nothing changes (RF-8).
"""

from __future__ import annotations

import math

from PySide6.QtCore import QEvent, Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from ogr_coreblock.statistics import Distribution
from ogr_coreblock.ui.editors import DistributionEditor, DistributionValue
from ogr_coreblock.ui.editors.distribution import distribution_name
from ogr_coreblock.units import Quantity
from ogr_ui.columns import fit_columns
from ogr_ui.i18n import tr
from ogr_ui.themes import theme_color

from ogr_infrablock.core.probabilistic.model import BOLT_KEYS, KIND_KEYS, KINDS, SHOTCRETE_KEYS, STRESS_KEYS
from ogr_infrablock.core.probabilistic.variables import (
    BOLT_INDEX,
    BOLT_NAMES,
    BOLT_QUANTITIES,
    SHOTCRETE_NAMES,
    SHOTCRETE_QUANTITIES,
    STRESS_NAMES,
    STRESS_QUANTITIES,
    used_bolt_properties,
    used_shotcrete_properties,
    why_not,
)

#: the title of each dialog
TITLES = {"bolts": "Bolt Property Statistics", "shotcrete": "Shotcrete Property Statistics",
          "stress": "Field Stress Statistics"}
_NAMES = {"bolts": BOLT_NAMES, "shotcrete": SHOTCRETE_NAMES, "stress": STRESS_NAMES}
_QUANTITIES = {"bolts": BOLT_QUANTITIES, "shotcrete": SHOTCRETE_QUANTITIES, "stress": STRESS_QUANTITIES}
_KEYS = {"bolts": BOLT_KEYS, "shotcrete": SHOTCRETE_KEYS, "stress": STRESS_KEYS}
#: the column of each value in the table
COLUMNS = ("Datum", "Distribution", "Mean", "Std. Dev.", "Rel. Min", "Rel. Max")


def _quantity(name: str | None) -> Quantity:
    return Quantity.DIMENSIONLESS if name is None else Quantity[name.upper()]


class StatisticsDialog(QDialog):
    """The variables of ``area`` (``bolts``, ``shotcrete`` or ``stress``) of the project of ``window``."""

    def __init__(self, window, area: str) -> None:
        super().__init__(window)
        self.window_ = window
        self.area = area
        self.setWindowTitle(tr(TITLES[area]))
        self.setModal(False)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        data = window.run("probabilistic_get") or {"probabilistic": {"variables": {area: {}},
                                                                      "random_bolt_offset": False}}
        given = data["probabilistic"]["variables"][area]
        #: the working copy: key → datum → {kind, std, relative_minimum, relative_maximum}
        self.variables = {"": dict(given)} if area == "stress" else {k: dict(v) for k, v in given.items()}
        self.items = QListWidget()
        self.items.setObjectName("statistics_items")
        self.only_used = QCheckBox(tr("Show Only Used Properties"))
        self.only_used.setObjectName("only_used")
        self.only_used.setVisible(area != "stress")
        self.table = QTableWidget(0, len(COLUMNS))
        self.table.setObjectName("statistics_table")
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        fit_columns(self.table)  # change of 2026-12-17: each column whole (ogr_ui.columns)
        self.table.setMinimumHeight(130)  # the editor and its chart under it would leave the rows no room
        self.add = QPushButton(tr("Add"))
        self.add.setObjectName("add_variable")
        self.delete = QPushButton(tr("Delete"))
        self.delete.setObjectName("delete_variable")
        self.reason = QLabel()
        self.reason.setWordWrap(True)
        self.reason.setStyleSheet(f"color: {theme_color('muted')};")
        self.editor = DistributionEditor(units=window.units(), mean_fixed=True)
        self.editor.setObjectName("variable_distribution")
        self.offset = QCheckBox(tr("Use Random Bolt Offset"))
        self.offset.setObjectName("random_bolt_offset")
        self.offset.setToolTip(tr("Each sample takes the out-of-plane offset of each perimeter pattern between 0 and its "
                                  "out-of-plane spacing"))
        self.offset.setChecked(bool(data["probabilistic"].get("random_bolt_offset")))
        self.offset.setVisible(area == "bolts")
        # decision 49 (R01-25): without the offset every sample leaves the patterns where they are along the tunnel, so
        # a small wedge that could fall between two rows of bolts is never tried there; said in the colour of what is
        # not on the side of safety (guía de interfaz)
        self.offset_note = QLabel(tr("Unticked, every sample leaves the perimeter patterns where they are along the "
                                     "tunnel: the result does not show that they hold the small wedges that may fall "
                                     "between their bolts."))
        self.offset_note.setObjectName("random_bolt_offset_note")
        self.offset_note.setWordWrap(True)
        self.offset_note.setStyleSheet(f"color: {theme_color('warning')};")
        self.problem = QLabel()
        self.problem.setObjectName("statistics_problem")
        self.problem.setWordWrap(True)
        self.problem.setStyleSheet(f"color: {theme_color('error')};")
        left = QVBoxLayout()
        left.addWidget(self.items, 1)
        left.addWidget(self.only_used)
        actions = QHBoxLayout()
        actions.addWidget(self.add)
        actions.addWidget(self.delete)
        actions.addStretch(1)
        right = QVBoxLayout()
        right.addWidget(self.table, 1)
        right.addLayout(actions)
        right.addWidget(self.reason)
        right.addWidget(self.editor)
        body = QHBoxLayout()
        body.addLayout(left, 1)
        body.addLayout(right, 3)
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Apply
                                        | QDialogButtonBox.StandardButton.Cancel)
        self.buttons.button(QDialogButtonBox.StandardButton.Ok).setText(tr("OK"))
        self.buttons.button(QDialogButtonBox.StandardButton.Apply).setText(tr("Apply"))
        self.buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(tr("Cancel"))
        self.buttons.button(QDialogButtonBox.StandardButton.Apply).clicked.connect(self.apply)
        self.buttons.accepted.connect(self._ok)
        self.buttons.rejected.connect(self.reject)
        layout = QVBoxLayout(self)
        layout.addLayout(body, 1)
        layout.addWidget(self.offset)
        layout.addWidget(self.offset_note)
        layout.addWidget(self.problem)
        layout.addWidget(self.buttons)
        self.items.currentRowChanged.connect(lambda *_: self._show_table())
        self.only_used.toggled.connect(lambda *_: self._fill_items())
        self.table.currentCellChanged.connect(lambda *_: self._show_row())
        self.add.clicked.connect(self.add_variable)
        self.delete.clicked.connect(self.delete_variable)
        self.editor.changed.connect(self._edited)
        self.offset.toggled.connect(lambda *_: self.show_offset_note())
        self._filling = False
        self.show_offset_note()
        self._fill_items()
        self.resize(820, 560)

    # -------------------------------------------------------- the random offset (decision 49)
    def show_offset_note(self) -> None:
        """The line under «Use random bolt offset»: shown while it is unticked and the project has perimeter patterns
        (the only ones it offsets: spot bolts and the patterns of the ends stay, decision 13)."""

        patterns = bool(self.window_.document.project.section("support").patterns)
        self.offset_note.setVisible(self.area == "bolts" and patterns and not self.offset.isChecked())

    def event(self, event) -> bool:
        # not modal: the support may change in the window while it is open; looked at again each time it comes back
        if event.type() == QEvent.Type.WindowActivate:
            self.show_offset_note()
        return super().event(event)

    # -------------------------------------------------------- the properties
    def _properties(self) -> list[tuple[str, str]]:
        """(key, name) of the properties of the area («» and «Field Stress» for the stress)."""

        project = self.window_.document.project
        if self.area == "stress":
            return [("", tr("Field Stress"))]
        support = project.section("support")
        found = support.bolt_properties if self.area == "bolts" else support.shotcrete_properties
        used = used_bolt_properties(project) if self.area == "bolts" else used_shotcrete_properties(project)
        return [(p.key, p.name) for p in found if not self.only_used.isChecked() or p.key in used]

    def _fill_items(self) -> None:
        current = self.current_key()
        self.items.blockSignals(True)
        self.items.clear()
        for key, name in self._properties():
            item = QListWidgetItem(name)
            item.setData(Qt.ItemDataRole.UserRole, key)
            self.items.addItem(item)
        self.items.blockSignals(False)
        keys = [self.items.item(i).data(Qt.ItemDataRole.UserRole) for i in range(self.items.count())]
        self.items.setCurrentRow(keys.index(current) if current in keys else (0 if keys else -1))
        self._show_table()

    def current_key(self) -> str | None:
        item = self.items.currentItem()
        return None if item is None else item.data(Qt.ItemDataRole.UserRole)

    # -------------------------------------------------------- the variables of the property chosen
    def mean_of(self, key: str, datum: str) -> float:
        """The datum ``datum`` of property ``key``: the mean of its distribution (decision 6)."""

        project = self.window_.document.project
        if self.area == "stress":
            stress = project.section("stress")
            if datum == "poisson":
                return float(stress.poisson)
            if datum in ("major_ratio", "minor_ratio"):
                return float(getattr(stress.gravitational, datum))
            return float(getattr(stress.constant, datum))
        support = project.section("support")
        if self.area == "bolts":
            return float(support.bolt(key).values()[BOLT_INDEX[datum]])
        return float(getattr(support.shotcrete(key), datum))

    def free_data(self, key: str) -> list[str]:
        """The data of property ``key`` that may still be random (RF-8: those that act and have no variable yet)."""

        project = self.window_.document.project
        taken = self.variables.get(key, {})
        return [d for d in _KEYS[self.area] if d not in taken and why_not(project, self.area, key, d) is None]

    def _show_table(self) -> None:
        key = self.current_key()
        self._filling = True
        try:
            self.table.clearContents()
            self.table.setHorizontalHeaderLabels([tr(c) for c in COLUMNS])
            rows = list(self.variables.get(key, {}).items()) if key is not None else []
            self.table.setRowCount(len(rows))
            units = self.window_.units()
            for row, (datum, dist) in enumerate(rows):
                quantity = _quantity(_QUANTITIES[self.area][datum])
                mean = self.mean_of(key, datum)
                kind = KINDS[dist["kind"]]
                cells = [tr(_NAMES[self.area][datum]), distribution_name(kind),
                         _shown(units, mean, quantity), _shown(units, dist["std"], quantity),
                         _shown(units, dist["relative_minimum"], quantity),
                         _shown(units, dist["relative_maximum"], quantity)]
                for column, text in enumerate(cells):
                    cell = QTableWidgetItem(text)
                    cell.setData(Qt.ItemDataRole.UserRole, datum)
                    self.table.setItem(row, column, cell)
            if rows:
                self.table.setCurrentCell(0, 0)
        finally:
            self._filling = False
        free = self.free_data(key) if key is not None else []
        reason = ""
        if key is not None and not free:
            first = next((why_not(self.window_.document.project, self.area, key, d) for d in _KEYS[self.area]
                          if d not in self.variables.get(key, {})), None)
            reason = tr(first) if first else tr("Every datum of it has a distribution")
        self.add.setEnabled(bool(free))
        self.add.setToolTip(reason)
        self.reason.setText(reason)
        self.delete.setEnabled(bool(self.variables.get(key)))
        self.delete.setToolTip("" if self.variables.get(key) else tr("There is no variable to delete"))
        self._show_row()

    def current_datum(self) -> str | None:
        cell = self.table.item(self.table.currentRow(), 0) if self.table.currentRow() >= 0 else None
        return None if cell is None else cell.data(Qt.ItemDataRole.UserRole)

    def _show_row(self) -> None:
        if self._filling or not self._open():
            return
        key, datum = self.current_key(), self.current_datum()
        self.editor.setEnabled(datum is not None)
        if datum is None:
            return
        dist = self.variables[key][datum]
        self._filling = True
        try:
            self.editor._quantity = _quantity(_QUANTITIES[self.area][datum])
            self.editor.set_units(self.window_.units())
            self.editor.set_value(DistributionValue(KINDS[dist["kind"]], self.mean_of(key, datum), dist["std"],
                                                    dist["relative_minimum"], dist["relative_maximum"]))
        finally:
            self._filling = False

    def _open(self) -> bool:
        """Whether the project of the dialog is still open (a dialog left open outlives its project a moment)."""

        window = self.window_
        return window.project_id in window.app.workspace.documents

    def _edited(self) -> None:
        if self._filling or not self._open():
            return
        key, datum = self.current_key(), self.current_datum()
        if datum is None:
            return
        value = self.editor.value()
        self.variables[key][datum] = {"kind": KIND_KEYS[Distribution(value.kind)], "std": float(value.std),
                                      "relative_minimum": float(value.relative_minimum),
                                      "relative_maximum": float(value.relative_maximum)}
        row = self.table.currentRow()
        units = self.window_.units()
        quantity = _quantity(_QUANTITIES[self.area][datum])
        for column, text in ((1, distribution_name(value.kind)), (3, _shown(units, value.std, quantity)),
                             (4, _shown(units, value.relative_minimum, quantity)),
                             (5, _shown(units, value.relative_maximum, quantity))):
            item = self.table.item(row, column)
            if item is not None:
                item.setText(text)

    def add_variable(self) -> str | None:
        """A variable of the next datum free, normal with a deviation of a tenth of the datum and limits of 3σ."""

        key = self.current_key()
        free = self.free_data(key) if key is not None else []
        if not free:
            return None
        datum = free[0]
        mean = self.mean_of(key, datum)
        std = abs(mean) / 10.0 or 1.0
        low = high = 3.0 * std
        if datum == "poisson":  # 0 ≤ ν < 0.5
            std = min(std, 0.05)
            low, high = min(3.0 * std, mean), min(3.0 * std, 0.499 - mean)
        elif self.area == "shotcrete":  # greater than 0
            low = min(low, 0.9 * mean)
        elif self.area == "bolts" or datum in ("major_ratio", "minor_ratio"):  # 0 or more
            low = min(low, mean)
        self.variables.setdefault(key, {})[datum] = {"kind": "normal", "std": std, "relative_minimum": low,
                                                     "relative_maximum": high}
        self._show_table()
        for row in range(self.table.rowCount()):
            if self.table.item(row, 0).data(Qt.ItemDataRole.UserRole) == datum:
                self.table.setCurrentCell(row, 0)
        return datum

    def delete_variable(self) -> None:
        key, datum = self.current_key(), self.current_datum()
        if datum is None:
            return
        del self.variables[key][datum]
        if not self.variables[key] and self.area != "stress":
            del self.variables[key]
        self._show_table()

    # -------------------------------------------------------- applying (RF-8)
    def given(self) -> dict:
        """What ``probabilistic_set`` takes from the dialog."""

        if self.area == "stress":
            out = {"stress": dict(self.variables.get("", {}))}
        else:
            out = {self.area: {k: dict(v) for k, v in self.variables.items() if v}}
        if self.area == "bolts":
            out["random_bolt_offset"] = self.offset.isChecked()
        return out

    def apply(self) -> bool:
        from ogr_infrablock.api.ops import call
        from ogr_infrablock.core.messages import ProjectError
        from ogr_infrablock.gui.said import text_of

        window = self.window_
        try:
            call(window.app.workspace, "probabilistic_set", project_id=window.project_id, compute=False,
                 **self.given())
        except ProjectError as error:
            self.problem.setText(text_of(error.said))
            return False
        self.problem.setText("")
        window.changed()
        return True

    def _ok(self) -> None:
        if self.apply():
            self.accept()


def _shown(units, value: float, quantity: Quantity) -> str:
    if value is None or not math.isfinite(value):
        return "—"
    # the decimals of the window's units (spec 001, decision 54), as every other number of the window
    return units.text(float(value), quantity) if quantity != Quantity.DIMENSIONLESS else f"{value:g}"
