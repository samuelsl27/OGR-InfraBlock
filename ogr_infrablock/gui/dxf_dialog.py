# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""«Import DXF...»: what a 2D DXF gives and which of its closed contours is the section (spec 002,
RF-26 to RF-29).

The unit of the drawing (proposed by its header) and the tolerance to join ends read it again; the
closed contours are listed and drawn small, the chosen one in the accent colour. With more than one,
none is chosen until the user chooses (RF-28); with none, the gap of the longest chain is said, in the
length unit of the project (RF-29); what was not read is counted (RF-27). The surfaces of spec 006 will
be chosen here too. Opened with ``open()``.
"""

from __future__ import annotations

from pathlib import Path
from typing import Callable

from PySide6.QtCore import QPointF, QSize, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QComboBox, QDialog, QDialogButtonBox, QFormLayout, QHBoxLayout, QLabel, \
    QListWidget, QVBoxLayout, QWidget

from ogr_coreblock.ui.editors import Units, ValueBox
from ogr_coreblock.units import Quantity
from ogr_ui.dialog_size import open_at_content_size
from ogr_ui.i18n import tr
from ogr_ui.numbers import format_number
from ogr_ui.themes import theme_color

from ogr_infrablock.core.section.dxf import UNITS
from ogr_infrablock.gui.said import said_of, text_of


class DrawingPreview(QWidget):
    """The pieces of the drawing, small: open chains muted, closed contours in ink, the chosen one in
    the accent colour."""

    def __init__(self) -> None:
        super().__init__()
        self.setMinimumSize(260, 220)
        self.closed: list = []
        self.open: list = []
        self.chosen: int | None = None

    def paintEvent(self, event) -> None:  # noqa: N802 (Qt API)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), QColor(theme_color("canvas_bg")))
        points = [p for piece in self.closed + self.open for p in piece]
        if points:
            xs, ys = [p[0] for p in points], [p[1] for p in points]
            x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
            size = max(x1 - x0, y1 - y0, 1e-9)
            scale = 0.9 * min(self.width(), self.height()) / size
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2

            def at(p):
                return QPointF(self.width() / 2 + (p[0] - cx) * scale, self.height() / 2 - (p[1] - cy) * scale)

            for kind, pieces in (("open", self.open), ("closed", self.closed)):
                for index, piece in enumerate(pieces):
                    colour = theme_color("muted") if kind == "open" else theme_color("ink")
                    width = 1.0
                    if kind == "closed" and index == self.chosen:
                        colour, width = theme_color("accent"), 2.2
                    painter.setPen(QPen(QColor(colour), width))
                    path = QPainterPath(at(piece[0]))
                    for p in piece[1:]:
                        path.lineTo(at(p))
                    if kind == "closed":
                        path.closeSubpath()
                    painter.drawPath(path)
        painter.end()


class DxfImportDialog(QDialog):
    def __init__(self, parent, path: str, read: Callable[[str, float | None], dict | None], units: Units,
                 first: dict) -> None:
        super().__init__(parent)
        self.setWindowTitle(tr("Import DXF"))
        self.path, self.read, self.units, self.result = path, read, units, first
        self.unit = QComboBox()
        for key in UNITS:
            self.unit.addItem(key, key)
        self.unit.setCurrentIndex(self.unit.findData(first.get("units_proposed") or "m"))
        self.tolerance = ValueBox(units=units, quantity=Quantity.LENGTH, minimum=0.0, include_minimum=False)
        self.tolerance.set_internal(first["tolerance"] or 1e-6)
        self.contours = QListWidget()
        self.preview = DrawingPreview()
        self.message = QLabel()
        self.message.setWordWrap(True)
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        form = QFormLayout()
        form.addRow(tr("Drawing"), QLabel(Path(path).name))
        form.addRow(tr("Unit of the drawing"), self.unit)
        form.addRow(tr("Tolerance to join ends"), self.tolerance)
        middle = QHBoxLayout()
        middle.addWidget(self.contours, 1)
        middle.addWidget(self.preview, 1)
        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(QLabel(tr("Closed contours")))
        layout.addLayout(middle, 1)
        layout.addWidget(self.message)
        layout.addWidget(self.buttons)
        self.unit.currentIndexChanged.connect(self._read_again)
        self.tolerance.editingFinished.connect(self._read_again)
        self.contours.currentRowChanged.connect(self._chosen)
        self._fill()
        self._sized = False

    def showEvent(self, event) -> None:  # noqa: N802 (Qt API)
        if not self._sized:
            self._sized = True
            open_at_content_size(self, self.minimumSizeHint().expandedTo(QSize(560, 440)))
        super().showEvent(event)

    def _read_again(self, *_args) -> None:
        tolerance = None if self.tolerance.invalid_reason() else self.tolerance.internal_value()
        result = self.read(self.unit.currentData(), tolerance)
        if result is not None:
            self.result = result
            self._fill()

    def _length(self, value: float) -> str:
        return self.units.text(value, Quantity.LENGTH)

    def _fill(self) -> None:
        result = self.result
        blocked = self.contours.blockSignals(True)
        self.contours.clear()
        for number, contour in enumerate(result["contours"], 1):
            text = tr("Contour {number}: {count} vertices").format(number=number, count=contour["count"])
            if not contour["valid"]:
                text += " — " + text_of(said_of(contour["message"]))
            self.contours.addItem(text)
        self.preview.closed = [c["vertices"] for c in result["contours"]]
        self.preview.open = result["open"]
        self.preview.chosen = None
        if len(result["contours"]) == 1:
            self.contours.setCurrentRow(0)
            self.preview.chosen = 0
        self.contours.blockSignals(blocked)
        said = []
        if "message" in result:
            said.append(text_of(said_of(result["message"])))
        gap = result["gap"]
        if gap is not None:
            ax, ay = (self.units.shown(v, Quantity.LENGTH) for v in gap["a"])
            bx, by = (self.units.shown(v, Quantity.LENGTH) for v in gap["b"])
            places = self.units.places(Quantity.LENGTH)
            said.append(tr("The longest chain has a gap of {gap} between ({ax}, {ay}) and ({bx}, {by})").format(
                gap=self._length(gap["distance"]), ax=format_number(ax, places), ay=format_number(ay, places),
                bx=format_number(bx, places), by=format_number(by, places)))
        if result["skipped"]:
            kinds = ", ".join(f"{kind} ({count})" for kind, count in sorted(result["skipped"].items()))
            said.append(tr("{count} entities were not read: {kinds}").format(
                count=sum(result["skipped"].values()), kinds=kinds))
        self.message.setText("\n".join(said))
        self.preview.update()
        self._gate()

    def _chosen(self, row: int) -> None:
        self.preview.chosen = row if row >= 0 else None
        self.preview.update()
        self._gate()

    def problem(self) -> str:
        if not self.result["contours"]:
            return tr("There is no closed contour to import")
        row = self.contours.currentRow()
        if row < 0:
            return tr("Choose the contour that is the section")
        if not self.result["contours"][row]["valid"]:
            return text_of(said_of(self.result["contours"][row]["message"]))
        return ""

    def _gate(self) -> None:
        reason = self.problem()
        ok = self.buttons.button(QDialogButtonBox.StandardButton.Ok)
        ok.setEnabled(not reason)
        ok.setToolTip(reason)

    def accept(self) -> None:
        if not self.problem():
            super().accept()

    def values(self) -> dict:
        return {"path": self.path, "contour": self.contours.currentRow() + 1, "unit": self.unit.currentData(),
                "tolerance": self.result["tolerance"]}
