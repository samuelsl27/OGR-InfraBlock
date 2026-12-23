# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""«Import DXF...»: what a 2D DXF gives and which of its closed contours is the section (spec 002,
RF-26 to RF-29), or which of its pieces is the ground or the truncation surface (spec 006, RF-30).

The unit of the drawing (proposed by its header) and the tolerance to join ends read it again; the
closed contours are listed and drawn small, the chosen one in the accent colour. With more than one,
none is chosen until the user chooses (RF-28); with none, the gap of the longest chain is said, in the
length unit of the project (RF-29); what was not read is counted (RF-27). «Import as» chooses what the
piece becomes (spec 006, RF-30): the section lists the closed contours, the ground surface the open polylines
and the truncation surface both, each checked as when it is drawn, with the reason it cannot be next to it.
Opened with ``open()``.

Spec 006, decision 19 (Revision 01, R01-09, RF-6): it opens with the target the layers of the drawing propose (the
reading's ``target_proposed``: a polyline in a layer «GROUNDSURFACE» is the ground), and with a surface as the target
the only piece of the list whose layer says that surface is chosen; both can be changed. The section is still chosen by
the user among several contours (spec 002, RF-28).

Spec 002, RF-38 (R01-35): «Drawing guides» lists every piece with a box, all ticked: annotations to trace over.
"""

from __future__ import annotations

from pathlib import Path
from typing import Callable

from PySide6.QtCore import QPointF, QSize, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QComboBox, QDialog, QDialogButtonBox, QFormLayout, QHBoxLayout, QLabel, \
    QListWidget, QPushButton, QVBoxLayout, QWidget

from ogr_coreblock.ui.editors import Units, ValueBox
from ogr_coreblock.units import Quantity
from ogr_ui.dialog_size import open_at_content_size
from ogr_ui.i18n import tr
from ogr_ui.numbers import format_number
from ogr_ui.themes import theme_color

from ogr_infrablock.core.section.dxf import UNITS, piece_targets
from ogr_infrablock.gui.said import said_of, text_of


class DrawingPreview(QWidget):
    """The pieces of the drawing, small: open chains muted, closed contours in ink, the chosen one in
    the accent colour."""

    def __init__(self) -> None:
        super().__init__()
        self.setMinimumSize(260, 220)
        self.closed: list = []
        self.open: list = []
        #: the piece chosen: («closed» or «open», its index), or None
        self.chosen: tuple[str, int] | None = None
        #: spec 002, RF-38: the pieces ticked as guides
        self.ticked: set[tuple[str, int]] = set()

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
                    if (kind, index) == self.chosen:
                        colour, width = theme_color("accent"), 2.2
                    elif (kind, index) in self.ticked:
                        colour, width = theme_color("accent"), 1.2
                    painter.setPen(QPen(QColor(colour), width))
                    path = QPainterPath(at(piece[0]))
                    for p in piece[1:]:
                        path.lineTo(at(p))
                    if kind == "closed":
                        path.closeSubpath()
                    painter.drawPath(path)
        painter.end()


#: what an import may be (spec 006, RF-30), with the English of the combo box
TARGET_TEXTS = {"section": "Section", "ground": "Ground surface", "truncation": "Truncation surface",
                "guide": "Drawing guides"}


class DxfImportDialog(QDialog):
    def __init__(self, parent, path: str, read: Callable[[str, float | None], dict | None], units: Units,
                 first: dict, check: Callable[[str, list, bool], dict | None] | None = None) -> None:
        """``check(kind, vertices, closed)``: whether a piece makes that surface with the section of the
        project (the API's ``surface_check``), for «Import as» (spec 006)."""

        super().__init__(parent)
        self.setWindowTitle(tr("Import DXF"))
        self.path, self.read, self.units, self.result = path, read, units, first
        self.check = check
        #: the pieces listed: («closed» or «open», index, vertices, why it cannot be imported or "")
        self.entries: list[tuple[str, int, list, str]] = []
        self.target = QComboBox()
        for key, text in TARGET_TEXTS.items():
            if key in ("section", "guide") or check is not None:
                self.target.addItem(tr(text), key)
        proposed = self.target.findData(first.get("target_proposed"))
        if proposed >= 0:
            self.target.setCurrentIndex(proposed)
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
        form.addRow(tr("Import as"), self.target)
        self.all, self.none = QPushButton(tr("Select All")), QPushButton(tr("Clear All"))
        self.all.clicked.connect(lambda: self._tick(True))
        self.none.clicked.connect(lambda: self._tick(False))
        middle = QHBoxLayout()
        middle.addWidget(self.contours, 1)
        middle.addWidget(self.preview, 1)
        layout = QVBoxLayout(self)
        layout.addLayout(form)
        self.list_label = QLabel(tr("Closed contours"))
        above = QHBoxLayout()
        above.addWidget(self.list_label, 1)
        for button in (self.all, self.none):
            above.addWidget(button)
            keep = button.sizePolicy()  # spec 001, decision 53: nothing moves when the target changes
            keep.setRetainSizeWhenHidden(True)
            button.setSizePolicy(keep)
        layout.addLayout(above)
        layout.addLayout(middle, 1)
        layout.addWidget(self.message)
        layout.addWidget(self.buttons)
        self.unit.currentIndexChanged.connect(self._read_again)
        self.tolerance.editingFinished.connect(self._read_again)
        self.contours.currentRowChanged.connect(self._chosen)
        self.contours.itemChanged.connect(self._ticks)
        self.target.currentIndexChanged.connect(lambda *_: self._fill())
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
        target = self.target.currentData()
        blocked = self.contours.blockSignals(True)
        self.contours.clear()
        self.entries = []
        guide = target == "guide"
        self.all.setVisible(guide)
        self.none.setVisible(guide)
        if target in ("section", "truncation", "guide"):
            for index, contour in enumerate(result["contours"]):
                if target == "section":
                    why = "" if contour["valid"] else text_of(said_of(contour["message"]))
                elif guide:
                    why = ""
                else:
                    why = self._why(target, contour["vertices"], True)
                self.entries.append(("closed", index, contour["vertices"], why))
        if target in ("ground", "truncation", "guide"):
            for index, chain in enumerate(result["open"]):
                self.entries.append(("open", index, chain, "" if guide else self._why(target, chain, False)))
        for kind, index, points, why in self.entries:
            template = tr("Contour {number}: {count} vertices") if kind == "closed" \
                else tr("Polyline {number}: {count} vertices")
            text = template.format(number=index + 1, count=len(points))
            if why:
                text += " — " + why
            self.contours.addItem(text)
            if guide:  # RF-38: all of them, until some are unticked
                self.contours.item(self.contours.count() - 1).setCheckState(Qt.CheckState.Checked)
        self.list_label.setText({"section": tr("Closed contours"), "ground": tr("Open polylines"),
                                 "truncation": tr("Closed contours and open polylines"),
                                 "guide": tr("Closed contours and open polylines")}[target])
        self.preview.closed = [c["vertices"] for c in result["contours"]]
        self.preview.open = result["open"]
        self.preview.chosen = None
        self.preview.ticked = {entry[:2] for entry in self.entries} if guide else set()
        chosen = None if guide else 0 if len(self.entries) == 1 else self._of_target(target)
        if chosen is not None:
            self.contours.setCurrentRow(chosen)
            self.preview.chosen = self.entries[chosen][:2]
        self.contours.blockSignals(blocked)
        said = []
        # spec 006, decision 17 (R01-28, RF-8): what the reading says of the closed contours (none, or choose the
        # section) is for the section; the gap of the longest chain, for a target that takes a closed contour
        if "message" in result and target == "section":
            said.append(text_of(said_of(result["message"])))
        gap = result["gap"]
        if gap is not None and target in ("section", "truncation"):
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

    def _tick(self, on: bool) -> None:
        state = Qt.CheckState.Checked if on else Qt.CheckState.Unchecked
        blocked = self.contours.blockSignals(True)
        for row in range(self.contours.count()):
            self.contours.item(row).setCheckState(state)
        self.contours.blockSignals(blocked)
        self.contours.viewport().update()
        self._ticks()

    def _ticks(self, *_args) -> None:
        if self.target.currentData() != "guide":
            return
        self.preview.ticked = {entry[:2] for row, entry in enumerate(self.entries)
                               if self.contours.item(row).checkState() == Qt.CheckState.Checked}
        self.preview.update()
        self._gate()

    def _of_target(self, target: str) -> int | None:
        """Decision 19: the row of the only piece whose layers say the surface ``target``, or None (none or several,
        or the section: the user chooses, spec 002, RF-28)."""

        if target == "section":
            return None
        result = self.result
        rows = []
        for row, (kind, index, _, _) in enumerate(self.entries):
            if kind == "closed":
                layers = result["contours"][index].get("layers", [])
            else:
                layers = (result.get("open_layers") or [[]] * len(result["open"]))[index]
            if target in piece_targets(layers, kind == "closed"):
                rows.append(row)
        return rows[0] if len(rows) == 1 else None

    def _why(self, kind: str, points: list, closed: bool) -> str:
        """Why a piece cannot be the surface ``kind`` (spec 006, RF-30), or ""."""

        checked = self.check(kind, [list(p) for p in points], closed) if self.check is not None else None
        if checked is None or checked["valid"]:
            return ""
        return text_of(said_of(checked["message"]))

    def _chosen(self, row: int) -> None:
        self.preview.chosen = self.entries[row][:2] if 0 <= row < len(self.entries) else None
        self.preview.update()
        self._gate()

    def problem(self) -> str:
        target = self.target.currentData()
        if not self.entries:
            if target == "section":
                return tr("There is no closed contour to import")
            return tr("There is no open polyline to import") if target == "ground" else tr("There is nothing to import")
        if target == "guide":
            return "" if self.preview.ticked else tr("Choose at least one polyline")
        row = self.contours.currentRow()
        if row < 0:
            return tr("Choose the contour that is the section") if target == "section" \
                else tr("Choose the piece that is the surface")
        return self.entries[row][3]

    def _gate(self) -> None:
        reason = self.problem()
        ok = self.buttons.button(QDialogButtonBox.StandardButton.Ok)
        ok.setEnabled(not reason)
        ok.setToolTip(reason)

    def accept(self) -> None:
        if not self.problem():
            super().accept()

    def values(self) -> dict:
        if self.target.currentData() == "guide":
            ticked = {kind: sorted(index + 1 for k, index in self.preview.ticked if k == kind)
                      for kind in ("closed", "open")}
            return {"path": self.path, "unit": self.unit.currentData(), "tolerance": self.result["tolerance"],
                    "target": "guide", "contours": ticked["closed"], "chains": ticked["open"]}
        kind, index, _, _ = self.entries[self.contours.currentRow()]
        values = {"path": self.path, "unit": self.unit.currentData(), "tolerance": self.result["tolerance"],
                  "target": self.target.currentData()}
        values["contour" if kind == "closed" else "chain"] = index + 1
        return values
