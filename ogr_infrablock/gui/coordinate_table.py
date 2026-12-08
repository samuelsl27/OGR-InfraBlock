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
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import QAbstractItemView, QApplication, QDialog, QDialogButtonBox, QHBoxLayout, \
    QHeaderView, QLabel, QTableWidget, QTableWidgetItem, QToolButton, QVBoxLayout

from ogr_coreblock.ui.editors import Units
from ogr_coreblock.units import Quantity
from ogr_ui.dialog_size import open_at_content_size
from ogr_ui.i18n import tr
from ogr_ui.numbers import read_number
from ogr_ui.themes import theme_color

from ogr_infrablock.core.messages import ProjectError
from ogr_infrablock.core.section.coordinates import read_table, write_table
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
    def __init__(self, parent, points, units: Units) -> None:
        super().__init__(parent)
        self.units = units
        self.setWindowTitle(tr("Coordinate Table"))
        symbol = units.symbol(Quantity.LENGTH)
        self.table = QTableWidget(0, 2)
        self.table.setHorizontalHeaderLabels([f"X ({symbol})", f"Y ({symbol})"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.itemChanged.connect(self.gate)
        self.message = QLabel()
        self.message.setWordWrap(True)
        self.message.setStyleSheet(f"color: {theme_color('error')};")
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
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
        for x, y in points:
            self._set_row(self.table.rowCount(), (x, y), internal=True)
        self._sized = False
        self.gate()

    # -------------------------------------------------------- cells

    def _cell(self, value: float, internal: bool) -> QTableWidgetItem:
        shown = self.units.shown(value, Quantity.LENGTH) if internal else value
        item = QTableWidgetItem(_written(shown))
        item.setData(_VALUE, value if internal else self.units.internal(value, Quantity.LENGTH))
        item.setData(_WRITTEN, item.text())
        return item

    def _set_row(self, row: int, pair, internal: bool) -> None:
        blocked = self.table.blockSignals(True)
        if row >= self.table.rowCount():
            self.table.insertRow(row)
        for column, value in enumerate(pair):
            self.table.setItem(row, column, self._cell(float(value), internal))
        self.table.blockSignals(blocked)

    def _value(self, row: int, column: int) -> float | None:
        """The internal value of a cell; None when empty; ValueError when it is not a number."""

        item = self.table.item(row, column)
        text = item.text().strip() if item is not None else ""
        if not text:
            return None
        if item.data(_WRITTEN) == item.text() and item.data(_VALUE) is not None:
            return float(item.data(_VALUE))
        return self.units.internal(read_number(text), Quantity.LENGTH)

    def points(self) -> list[tuple[float, float]]:
        """The vertices of the table in metres, its empty rows left out."""

        points = []
        for row in range(self.table.rowCount()):
            x, y = self._value(row, 0), self._value(row, 1)
            if x is not None and y is not None:
                points.append((x, y))
        return points

    def problem(self) -> str:
        for row in range(self.table.rowCount()):
            try:
                values = [self._value(row, 0), self._value(row, 1)]
            except ValueError:
                return tr("Row {row}: write a number with a decimal point").format(row=row + 1)
            if values.count(None) == 1:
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
            cells = [self.table.item(row, c).text() if self.table.item(row, c) else "" for c in (0, 1)]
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
            rows = read_table(text)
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
            rows = read_table(text)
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
        shown = [(self.units.shown(x, Quantity.LENGTH), self.units.shown(y, Quantity.LENGTH)) for x, y in self.points()]
        Path(path).write_text(write_table(shown, self.units.symbol(Quantity.LENGTH)), encoding="utf-8")
