# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The dialogs of the annotations (spec 011, RF-20, RF-21): the text of a text box, and «Format» (colour, width and
style of the line, fill and its colour, opacity, font, text and decimals of a dimension), not modal, with «Apply»."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QCheckBox,
    QColorDialog,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFormLayout,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
)

from ogr_ui.i18n import tr

from ogr_infrablock.core.views.model import DIMENSIONS, FILLED, LINES, MAX_DECIMALS, Annotation, write_style

#: the styles of a line (texts of the interface)
LINE_TEXTS = {"solid": "Solid", "dash": "Dashed", "dot": "Dotted"}


class TextDialog(QDialog):
    """The text of a new text box; «OK» is grey while it is empty (B6)."""

    def __init__(self, parent, text: str = "") -> None:
        super().__init__(parent)
        self.setWindowTitle(tr("Text Box"))
        self.edit = QPlainTextEdit(text)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        self.ok = buttons.button(QDialogButtonBox.StandardButton.Ok)
        layout = QVBoxLayout(self)
        layout.addWidget(self.edit)
        layout.addWidget(buttons)
        self.edit.textChanged.connect(self._gate)
        self._gate()

    def _gate(self) -> None:
        empty = not self.edit.toPlainText().strip()
        self.ok.setEnabled(not empty)
        self.ok.setToolTip(tr("Write the text first") if empty else "")

    def text(self) -> str:
        return self.edit.toPlainText()


class _ColourButton(QPushButton):
    def __init__(self, colour: str) -> None:
        super().__init__()
        self.set_colour(colour)
        self.clicked.connect(self._choose)

    def set_colour(self, colour: str) -> None:
        self.colour = QColor(colour).name()
        self.setText(self.colour)
        self.setStyleSheet(f"background-color: {self.colour};")

    def _choose(self) -> None:
        dialog = QColorDialog(QColor(self.colour), self)
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.colorSelected.connect(lambda c: self.set_colour(c.name()))
        self.dialog = dialog
        dialog.open()


class FormatDialog(QDialog):
    """RF-21: the format of an annotation; ``applied(values)`` with what ``annotation_edit`` takes («Apply» and
    «OK»)."""

    applied = Signal(dict)

    def __init__(self, parent, annotation: Annotation, ink: str) -> None:
        super().__init__(parent)
        self.setWindowTitle(tr("Format Annotation"))
        self.setModal(False)
        self.annotation = annotation
        style = annotation.style
        form = QFormLayout()
        self.ink = QCheckBox(tr("The colour of the theme"))
        self.ink.setChecked(style.colour is None)
        self.colour = _ColourButton(style.colour or ink)
        self.ink.toggled.connect(lambda on: self.colour.setEnabled(not on))
        self.colour.setEnabled(style.colour is not None)
        self.width = QDoubleSpinBox()
        self.width.setRange(0.1, 20.0)
        self.width.setSingleStep(0.5)
        self.width.setValue(style.width)
        self.line = QComboBox()
        for key in LINES:
            self.line.addItem(tr(LINE_TEXTS[key]), key)
        self.line.setCurrentIndex(LINES.index(style.line))
        self.fill = QCheckBox(tr("Fill"))
        self.fill.setChecked(style.fill)
        self.fill_colour = _ColourButton(style.fill_colour)
        self.opacity = QSpinBox()
        self.opacity.setRange(0, 100)
        self.opacity.setSuffix(" %")
        self.opacity.setValue(round(style.opacity * 100))
        self.font_size = QDoubleSpinBox()
        self.font_size.setRange(4.0, 96.0)
        self.font_size.setValue(style.font_size)
        self.bold = QCheckBox(tr("Bold"))
        self.bold.setChecked(style.bold)
        self.italic = QCheckBox(tr("Italic"))
        self.italic.setChecked(style.italic)
        self.text = QLineEdit(annotation.text)
        self.text.setPlaceholderText(tr("The value of the dimension") if annotation.kind in DIMENSIONS else "")
        self.decimals = QSpinBox()
        self.decimals.setRange(0, MAX_DECIMALS)
        self.decimals.setValue(annotation.decimals)
        form.addRow(tr("Colour"), self.colour)
        form.addRow(self.ink)
        form.addRow(tr("Line width"), self.width)
        form.addRow(tr("Line style"), self.line)
        form.addRow(tr("Opacity"), self.opacity)
        filled = annotation.kind in FILLED
        if filled:
            form.addRow(self.fill, self.fill_colour)
        written = annotation.kind in ("text",) + DIMENSIONS + ("axes",)
        if written:
            form.addRow(tr("Font size"), self.font_size)
            form.addRow(self.bold, self.italic)
        if annotation.kind in ("text",) + DIMENSIONS:
            form.addRow(tr("Text"), self.text)
        if annotation.kind in DIMENSIONS + ("axes",):
            form.addRow(tr("Decimals"), self.decimals)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Apply
                                   | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self._ok)
        buttons.rejected.connect(self.reject)
        buttons.button(QDialogButtonBox.StandardButton.Apply).clicked.connect(lambda: self.applied.emit(self.values()))
        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)

    def _ok(self) -> None:
        self.applied.emit(self.values())
        self.accept()

    def values(self) -> dict:
        """What ``annotation_edit`` takes."""

        from dataclasses import replace

        style = replace(self.annotation.style, colour=None if self.ink.isChecked() else self.colour.colour,
                        width=self.width.value(), line=self.line.currentData(), fill=self.fill.isChecked(),
                        fill_colour=self.fill_colour.colour, opacity=self.opacity.value() / 100.0,
                        font_size=self.font_size.value(), bold=self.bold.isChecked(), italic=self.italic.isChecked())
        values = {"style": write_style(style), "decimals": self.decimals.value()}
        if self.annotation.kind in ("text",) + DIMENSIONS:
            values["text"] = self.text.text()
        return values
