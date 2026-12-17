# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""«Coordinate Table...» while drawing the section (spec 002, RF-6, RF-7; plan, «Tabla de
coordenadas»).

A table X, Y in the length unit of the project, opened with the vertices already drawn: insert,
delete and append rows; cut, copy and paste (text with a tab between the columns, as a spreadsheet
gives and takes it); import and export text separated by commas, semicolons, tabs or spaces
(``core.section.coordinates``). An empty row is left out. While a cell is not a number, OK is grey
with the row said (B6). Opened with ``open()`` (AGENTS.md); the window reads :meth:`points` when it
is accepted.

Spec 007 (RF-10, RF-11): a third column, a value with its own header and quantity (the grid of water pressures,
``gui.water_grid_dialog``); its quantity may change while the dialog is open, and its numbers are then read in
the new unit, as they are written.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import QAbstractItemView, QApplication, QDialog, QDialogButtonBox, QHBoxLayout, \
    QLabel, QTableWidget, QTableWidgetItem, QToolButton, QVBoxLayout

from ogr_coreblock.ui.editors import Units
from ogr_coreblock.units import Quantity
from ogr_ui.columns import fit_columns
from ogr_ui.dialog_size import open_at_content_size
from ogr_ui.i18n import tr
from ogr_ui.numbers import read_number
from ogr_ui.themes import theme_color

from ogr_infrablock.core.messages import ProjectError
from ogr_infrablock.core.section.coordinates import read_table, write_rows, write_table
from ogr_infrablock.gui import questions
from ogr_infrablock.gui.said import text_of

#: the role that keeps the internal value a cell was filled with, and the one with the text it was
#: written with: a cell left as it was gives its value back exactly (no rounding through the unit)
_VALUE, _WRITTEN = Qt.ItemDataRole.UserRole, Qt.ItemDataRole.UserRole + 1


def _written(value: float) -> str:
    """A number for a cell: a decimal point, up to 15 significant figures, no trailing zeros."""

    text = format(float(value), ".15g")
    return "0" if text in ("-0", "") else text


class CoordinateTableDialog(QDialog):
    """``extra``: the header (translated, without its unit) and the quantity of a third column (spec 007)."""

    def __init__(self, parent, points, units: Units, extra: tuple[str, Quantity] | None = None) -> None:
        super().__init__(parent)
        self.units = units
        self.setWindowTitle(tr("Coordinate Table"))
        self.quantities = [Quantity.LENGTH, Quantity.LENGTH] + ([extra[1]] if extra else [])
        self.table = QTableWidget(0, len(self.quantities))
        self._extra_header = extra[0] if extra else ""
        self._headers()
        # change of 2026-12-17 (ogr-gui 0.2.3): every column whole, the long headers on two lines; what is left
        # over, for all
        fit_columns(self.table)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.itemChanged.connect(self.gate)
        self.message = QLabel()
        self.message.setWordWrap(True)
        self.message.setStyleSheet(f"color: {theme_color('error')};")
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        # the buttons in the language of the program, as «Input Data» has them (owner's request of 2026-12-08)
        self.buttons.button(QDialogButtonBox.StandardButton.Ok).setText(tr("OK"))
        self.buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(tr("Cancel"))
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        self.actions: dict[str, QAction] = {}
        bar = QHBoxLayout()
        bar.setSpacing(2)
        for key, text, slot, shortcut in (
                ("insert_row", tr("Insert Row"), self.insert_row, None),
                ("delete_rows", tr("Delete Rows"), self.delete_rows, QKeySequence.StandardKey.Delete),
                ("append_row", tr("Append Row"), self.append_row, None),
                ("cut", tr("Cut"), self.cut, QKeySequence.StandardKey.Cut),
                ("copy", tr("Copy"), self.copy, QKeySequence.StandardKey.Copy),
                ("paste", tr("Paste"), self.paste, QKeySequence.StandardKey.Paste),
                ("import", tr("Import..."), self.import_file, None),
                ("export", tr("Export..."), self.export_file, None)):
            action = QAction(text, self)
            action.triggered.connect(lambda _checked=False, s=slot: s())
            if shortcut is not None:
                action.setShortcut(QKeySequence(shortcut))
                action.setShortcutContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
                self.table.addAction(action)
            self.actions[key] = action
            button = QToolButton()
            button.setDefaultAction(action)
            button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)
            bar.addWidget(button)
        bar.addStretch(1)
        layout = QVBoxLayout(self)
        layout.addLayout(bar)
        layout.addWidget(self.table, 1)
        layout.addWidget(self.message)
        layout.addWidget(self.buttons)
        for point in points:
            self._set_row(self.table.rowCount(), point, internal=True)
        self._sized = False
        self.gate()

    @property
    def columns(self) -> int:
        return len(self.quantities)

    def _headers(self) -> None:
        symbol = self.units.symbol(Quantity.LENGTH)
        labels = [f"X ({symbol})", f"Y ({symbol})"]
        if self.columns == 3:
            labels.append(self._extra_header + f" ({self.units.symbol(self.quantities[2])})")
        self.table.setHorizontalHeaderLabels(labels)

    def set_extra(self, header: str, quantity: Quantity) -> None:
        """Spec 007: the header and the quantity of the third column; its numbers are read again in the new unit,
        as they are written."""

        self._extra_header = header
        self.quantities[2] = quantity
        for row in range(self.table.rowCount()):
            item = self.table.item(row, 2)
            if item is not None:
                item.setData(_VALUE, None)
        self._headers()
        self.gate()

    # -------------------------------------------------------- cells

    def _cell(self, value: float, internal: bool, column: int = 0) -> QTableWidgetItem:
        quantity = self.quantities[column]
        shown = self.units.shown(value, quantity) if internal else value
        item = QTableWidgetItem(_written(shown))
        item.setData(_VALUE, value if internal else self.units.internal(value, quantity))
        item.setData(_WRITTEN, item.text())
        return item

    def _set_row(self, row: int, pair, internal: bool) -> None:
        blocked = self.table.blockSignals(True)
        if row >= self.table.rowCount():
            self.table.insertRow(row)
        for column, value in enumerate(pair):
            self.table.setItem(row, column, self._cell(float(value), internal, column))
        self.table.blockSignals(blocked)

    def _value(self, row: int, column: int) -> float | None:
        """The internal value of a cell; None when empty; ValueError when it is not a number."""

        item = self.table.item(row, column)
        text = item.text().strip() if item is not None else ""
        if not text:
            return None
        if item.data(_WRITTEN) == item.text() and item.data(_VALUE) is not None:
            return float(item.data(_VALUE))
        return self.units.internal(read_number(text), self.quantities[column])

    def points(self) -> list[tuple[float, ...]]:
        """The rows of the table in internal units (the vertices in metres), its empty rows left out."""

        points = []
        for row in range(self.table.rowCount()):
            values = [self._value(row, column) for column in range(self.columns)]
            if None not in values:
                points.append(tuple(values))
        return points

    def problem(self) -> str:
        for row in range(self.table.rowCount()):
            try:
                values = [self._value(row, column) for column in range(self.columns)]
            except ValueError:
                return tr("Row {row}: write a number with a decimal point").format(row=row + 1)
            if 0 < values.count(None) < self.columns:
                return tr("Row {row}: write a number with a decimal point").format(row=row + 1)
        return ""

    def gate(self, *_args) -> None:
        reason = self.problem()
        ok = self.buttons.button(QDialogButtonBox.StandardButton.Ok)
        ok.setEnabled(not reason)
        ok.setToolTip(reason)
        self.message.setText(reason)

    def accept(self) -> None:
        if not self.problem():
            super().accept()

    def showEvent(self, event) -> None:  # noqa: N802 (Qt API)
        if not self._sized:
            self._sized = True
            open_at_content_size(self, self.minimumSizeHint().expandedTo(QSize(460, 420)))
        super().showEvent(event)

    # -------------------------------------------------------- rows and the clipboard

    def _selected_rows(self) -> list[int]:
        rows = sorted({index.row() for index in self.table.selectedIndexes()})
        if not rows and self.table.currentRow() >= 0:
            rows = [self.table.currentRow()]
        return rows

    def insert_row(self) -> None:
        row = max(self.table.currentRow(), 0)
        self.table.insertRow(row)
        self.gate()

    def append_row(self) -> None:
        self.table.insertRow(self.table.rowCount())
        self.gate()

    def delete_rows(self) -> None:
        for row in reversed(self._selected_rows()):
            self.table.removeRow(row)
        self.gate()

    def copy(self) -> None:
        lines = []
        for row in self._selected_rows():
            cells = [self.table.item(row, c).text() if self.table.item(row, c) else "" for c in range(self.columns)]
            lines.append("\t".join(cells))
        QApplication.clipboard().setText("\n".join(lines))

    def cut(self) -> None:
        self.copy()
        self.delete_rows()

    def paste(self) -> None:
        self.paste_text(QApplication.clipboard().text())

    def paste_text(self, text: str) -> bool:
        """Rows of text from the row of the cursor on (more rows when they are needed), in the unit of
        the project; a text that cannot be read changes nothing and says why."""

        try:
            rows = read_table(text, columns=self.columns)
        except ProjectError as error:
            self.message.setText(text_of(error.said))
            return False
        start = self.table.currentRow() if self.table.currentRow() >= 0 else self.table.rowCount()
        for offset, pair in enumerate(rows):
            self._set_row(start + offset, pair, internal=False)
        self.gate()
        return True

    # -------------------------------------------------------- files

    def import_file(self) -> None:
        path = questions.open_text_path(self)
        if not path:
            return
        try:
            text = Path(path).read_text(encoding="utf-8-sig", errors="replace")
        except OSError as exc:
            self.message.setText(str(exc))
            return
        try:
            rows = read_table(text, columns=self.columns)
        except ProjectError as error:
            self.message.setText(text_of(error.said))  # the table stays as it was
            return
        self.table.setRowCount(0)
        for row, pair in enumerate(rows):
            self._set_row(row, pair, internal=False)
        self.gate()

    def export_file(self) -> None:
        path = questions.save_text_path(self)
        if not path:
            return
        if self.columns == 2:
            shown = [(self.units.shown(x, Quantity.LENGTH), self.units.shown(y, Quantity.LENGTH)) for x, y in self.points()]
            Path(path).write_text(write_table(shown, self.units.symbol(Quantity.LENGTH)), encoding="utf-8")
            return
        shown = [tuple(self.units.shown(v, q) for v, q in zip(row, self.quantities)) for row in self.points()]
        headers = [self.table.horizontalHeaderItem(c).text() for c in range(self.columns)]
        Path(path).write_text(write_rows(shown, headers), encoding="utf-8")
