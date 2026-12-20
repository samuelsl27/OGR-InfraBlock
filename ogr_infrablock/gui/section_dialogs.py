# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The small dialogs of the section (spec 002): the grid, the view limits, the templates, the circle,
the arc and the tolerances of «Simplify» and «Clean Up» (RF-8, RF-9, RF-16, RF-17, RF-23, RF-25,
RF-31; plan, «Diálogos no modales o abiertos con open()»).

Each is opened with ``open()``, never ``exec()`` (AGENTS.md): it does not wait, and the window applies
its :meth:`values` when it is accepted, through the API. Numbers are :class:`ValueBox` of OGR-CoreBlock
(the unit of the project next to them, the text selected on entering, the reason of a bad value in
line, Escape that undoes only the box: B8, B12); OK is grey with the reason while a value is bad (B6).
"""

from __future__ import annotations

from PySide6.QtCore import QSize
from PySide6.QtWidgets import QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFormLayout, QHBoxLayout, QLabel, \
    QVBoxLayout, QWidget

from ogr_coreblock.ui.editors import Units, ValueBox
from ogr_coreblock.ui.editors.fields import ColourButton
from ogr_coreblock.units import Quantity
from ogr_ui.i18n import tr
from ogr_ui.themes import theme_color

from ogr_infrablock.gui.steady_dialogs import hold_buttons


class FormDialog(QDialog):
    """A form with OK and Cancel; OK is grey, with the reason under the form, while :meth:`problem`
    says something is wrong."""

    def __init__(self, parent, title: str) -> None:
        """``title``: already translated (each dialog passes ``tr("…")``, so the test of texts sees it)."""

        super().__init__(parent)
        self.setWindowTitle(title)
        self.form = QFormLayout()
        self.reason_label = QLabel()
        self.reason_label.setWordWrap(True)
        self.reason_label.setStyleSheet(f"color: {theme_color('error')};")
        self.reason_label.setVisible(False)
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        # spec 001, decision 53 (R01-27, RF-3): the form in a body that scrolls instead of growing the dialog; the
        # reason and the buttons outside, always in view, and the room of one line kept for the reason
        self.body = QWidget()
        self.body.setObjectName("form_body")
        self.body.setLayout(self.form)
        self.form.setContentsMargins(0, 0, 0, 0)
        layout = QVBoxLayout(self)
        layout.addWidget(self.body, 1)
        layout.addWidget(self.reason_label)
        layout.addWidget(self.buttons)
        self.scroll = hold_buttons(self, self.body, QSize(360, 160), reserve=self.reason_label)
        self._gated = False

    def value_box(self, units: Units, value: float, quantity: Quantity = Quantity.LENGTH, **limits) -> ValueBox:
        box = ValueBox(units=units, quantity=quantity, **limits)
        box.set_internal(value)
        box.reason_changed.connect(self.gate)
        return box

    def problem(self) -> str:
        """Why the values cannot be accepted, or an empty string."""

        for box in self.findChildren(ValueBox):
            if box.isEnabled() and box.invalid_reason():
                return box.invalid_reason()
        return ""

    def gate(self, *_args) -> None:
        reason = self.problem()
        ok = self.buttons.button(QDialogButtonBox.StandardButton.Ok)
        ok.setEnabled(not reason)
        ok.setToolTip(reason)
        self.reason_label.setText(reason)
        self.reason_label.setVisible(bool(reason))

    def accept(self) -> None:
        if self.problem():
            return
        super().accept()

    def setVisible(self, visible: bool) -> None:  # noqa: N802 (Qt API)
        if visible and not self._gated:
            # before the first show, where ``hold_buttons`` fixes the size: a reason already there is measured
            self._gated = True
            self.gate()
        super().setVisible(visible)


# ------------------------------------------------------------ the grid (RF-23)


class GridOptionsDialog(FormDialog):
    """«Grid Options...»: shown, lines or dots, automatic spacing or a given one (in the length unit of
    the project), the colour of the theme or another."""

    def __init__(self, parent, grid: dict, units: Units) -> None:
        super().__init__(parent, tr("Grid Options"))
        self.show_grid = QCheckBox(tr("Show grid"))
        self.show_grid.setChecked(bool(grid["visible"]))
        self.style = QComboBox()
        self.style.addItem(tr("Lines"), "lines")
        self.style.addItem(tr("Dots"), "dots")
        self.style.setCurrentIndex(self.style.findData(grid["style"]))
        self.automatic = QCheckBox(tr("Automatic spacing"))
        self.automatic.setChecked(grid["spacing"] is None)
        self.spacing = self.value_box(units, grid["spacing"] or 1.0, minimum=0.0, include_minimum=False)
        self.theme_colour = QCheckBox(tr("Colour of the theme"))
        self.theme_colour.setChecked(grid["colour"] is None)
        self.colour = ColourButton(grid["colour"] or "#b4b4b4")
        self.automatic.toggled.connect(self._enable)
        self.theme_colour.toggled.connect(self._enable)
        self.form.addRow(self.show_grid)
        self.form.addRow(tr("Style"), self.style)
        self.form.addRow(self.automatic)
        self.form.addRow(tr("Spacing"), self.spacing)
        colour = QWidget()
        row = QHBoxLayout(colour)
        row.setContentsMargins(0, 0, 0, 0)
        row.addWidget(self.theme_colour)
        row.addWidget(self.colour)
        row.addStretch(1)
        self.form.addRow(tr("Colour"), colour)
        self._enable()

    def _enable(self, *_args) -> None:
        self.spacing.setEnabled(not self.automatic.isChecked())
        self.colour.setEnabled(not self.theme_colour.isChecked())
        self.gate()

    def values(self) -> dict:
        return {"visible": self.show_grid.isChecked(), "style": self.style.currentData(),
                "spacing": None if self.automatic.isChecked() else self.spacing.internal_value(),
                "colour": None if self.theme_colour.isChecked() else self.colour.colour()}


# ------------------------------------------------------------ view limits (RF-25)


class ViewLimitsDialog(FormDialog):
    """«View Limits...»: the corners of the rectangle the view must contain, in the length unit of the
    project; it starts at what the view shows."""

    def __init__(self, parent, shown: tuple[float, float, float, float], units: Units) -> None:
        super().__init__(parent, tr("View Limits"))
        self.boxes = [self.value_box(units, value) for value in shown]
        for label, box in zip((tr("X min"), tr("Y min"), tr("X max"), tr("Y max")), self.boxes):
            self.form.addRow(label, box)
            box.valueChanged.connect(self.gate)

    def problem(self) -> str:
        reason = super().problem()
        if reason:
            return reason
        x0, y0, x1, y1 = (box.internal_value() for box in self.boxes)
        if not x0 < x1:
            return tr("X min must be less than X max")
        if not y0 < y1:
            return tr("Y min must be less than Y max")
        return ""

    def values(self) -> tuple[float, float, float, float]:
        return tuple(box.internal_value() for box in self.boxes)


# ------------------------------------------------------------ circles and arcs while drawing (RF-8, RF-9)


class _Conversion:
    """How a circle or an arc becomes a polyline: a number of segments, or segments of about a length."""

    def _add_conversion(self, units: Units, segments: int, length: float) -> None:
        from PySide6.QtWidgets import QSpinBox

        self.segments = QSpinBox()
        self.segments.setRange(1, 2000)
        self.segments.setValue(segments)
        self.by_length = QCheckBox(tr("Approximate segment length"))
        self.length = self.value_box(units, length, minimum=0.0, include_minimum=False)
        self.by_length.toggled.connect(self._conversion_changed)
        self.form.addRow(tr("Number of segments"), self.segments)
        self.form.addRow(self.by_length, self.length)
        self._conversion_changed()

    def _conversion_changed(self, *_args) -> None:
        self.segments.setEnabled(not self.by_length.isChecked())
        self.length.setEnabled(self.by_length.isChecked())
        self.gate()

    def conversion(self) -> dict:
        """``{"segments": n}`` or ``{"length": metres}``."""

        if self.by_length.isChecked():
            return {"length": self.length.internal_value()}
        return {"segments": self.segments.value()}


class CircleDialog(_Conversion, FormDialog):
    """«Circle...»: by centre and a point on it, or by centre and radius; 40 segments or about 0.1 m
    each (the reference program's defaults, RF-8)."""

    def __init__(self, parent, units: Units) -> None:
        from ogr_infrablock.core.section.templates import CIRCLE_SEGMENTS, SEGMENT_LENGTH

        super().__init__(parent, tr("Circle"))
        self.method = QComboBox()
        self.method.addItem(tr("Centre and a point on the circle"), "centre_point")
        self.method.addItem(tr("Centre and radius"), "centre_radius")
        self.radius = self.value_box(units, 1.0, minimum=0.0, include_minimum=False)
        self.method.currentIndexChanged.connect(self._method_changed)
        self.form.addRow(tr("Definition"), self.method)
        self.form.addRow(tr("Radius"), self.radius)
        self._add_conversion(units, CIRCLE_SEGMENTS, SEGMENT_LENGTH)
        self._method_changed()

    def _method_changed(self, *_args) -> None:
        self.radius.setEnabled(self.method.currentData() == "centre_radius")
        self.gate()

    def values(self) -> dict:
        values = {"method": self.method.currentData(), **self.conversion()}
        if values["method"] == "centre_radius":
            values["radius"] = self.radius.internal_value()
        return values


class ArcDialog(_Conversion, FormDialog):
    """«Arc...»: from the last vertex, by three points, by centre and angle (positive anticlockwise) or
    by end and radius (the minor arc; positive anticlockwise, negative clockwise); 10 segments by
    default (RF-9)."""

    def __init__(self, parent, units: Units) -> None:
        from ogr_infrablock.core.section.templates import ARC_SEGMENTS, SEGMENT_LENGTH

        super().__init__(parent, tr("Arc"))
        self.method = QComboBox()
        self.method.addItem(tr("Three points"), "three_points")
        self.method.addItem(tr("Centre and angle"), "centre_angle")
        self.method.addItem(tr("End and radius"), "end_radius")
        self.angle = self.value_box(units, 90.0, Quantity.ANGLE, minimum=-360.0, maximum=360.0)
        self.radius = self.value_box(units, 1.0)
        self.angle.valueChanged.connect(self.gate)
        self.radius.valueChanged.connect(self.gate)
        self.method.currentIndexChanged.connect(self._method_changed)
        self.form.addRow(tr("Definition"), self.method)
        self.form.addRow(tr("Angle (anticlockwise)"), self.angle)
        self.form.addRow(tr("Radius (negative: clockwise)"), self.radius)
        self._add_conversion(units, ARC_SEGMENTS, SEGMENT_LENGTH)
        self._method_changed()

    def _method_changed(self, *_args) -> None:
        method = self.method.currentData()
        self.angle.setEnabled(method == "centre_angle")
        self.radius.setEnabled(method == "end_radius")
        self.gate()

    def problem(self) -> str:
        reason = super().problem()
        if not reason and self.radius.isEnabled() and self.radius.internal_value() == 0.0:
            return tr("The radius cannot be 0")
        if not reason and self.angle.isEnabled() and self.angle.internal_value() == 0.0:
            return tr("The angle cannot be 0")
        return reason

    def values(self) -> dict:
        values = {"method": self.method.currentData(), **self.conversion()}
        if values["method"] == "centre_angle":
            values["angle"] = self.angle.internal_value()
        elif values["method"] == "end_radius":
            values["radius"] = self.radius.internal_value()
        return values


# ------------------------------------------------------------ templates (RF-31)


class TemplateDialog(FormDialog):
    """«Section Template...»: circular, horseshoe or D-shaped, its centre and dimensions in the length
    unit of the project, and the segments of a full circle (RF-31)."""

    def __init__(self, parent, units: Units) -> None:
        from PySide6.QtWidgets import QSpinBox

        from ogr_infrablock.core.section.templates import DEFAULTS, KINDS, MIN_SEGMENTS

        super().__init__(parent, tr("Section Template"))
        names = {"circular": tr("Circular"), "horseshoe": tr("Horseshoe"), "d_shaped": tr("D-shaped")}
        self.kind = QComboBox()
        for kind in KINDS:
            self.kind.addItem(names[kind], kind)
        self.centre_x = self.value_box(units, DEFAULTS["centre"][0])
        self.centre_y = self.value_box(units, DEFAULTS["centre"][1])
        self.radius = self.value_box(units, DEFAULTS["radius"], minimum=0.0, include_minimum=False)
        self.depth = self.value_box(units, DEFAULTS["depth"], minimum=0.0, include_minimum=False)
        self.width = self.value_box(units, DEFAULTS["width"], minimum=0.0, include_minimum=False)
        self.wall = self.value_box(units, DEFAULTS["wall"], minimum=0.0, include_minimum=False)
        self.segments = QSpinBox()
        self.segments.setRange(MIN_SEGMENTS, 2000)
        self.segments.setValue(DEFAULTS["segments"])
        self.form.addRow(tr("Template"), self.kind)
        self.form.addRow(tr("Centre X"), self.centre_x)
        self.form.addRow(tr("Centre Y"), self.centre_y)
        self.form.addRow(tr("Radius"), self.radius)
        self.form.addRow(tr("Depth of the floor below the centre"), self.depth)
        self.form.addRow(tr("Width"), self.width)
        self.form.addRow(tr("Height of the walls"), self.wall)
        self.form.addRow(tr("Segments of a full circle"), self.segments)
        self.kind.currentIndexChanged.connect(self._kind_changed)
        for box in (self.radius, self.depth):
            box.valueChanged.connect(self.gate)
        self.kind.setCurrentIndex(self.kind.findData("circular"))
        self._kind_changed()

    def _kind_changed(self, *_args) -> None:
        kind = self.kind.currentData()
        self.radius.setEnabled(kind in ("circular", "horseshoe"))
        self.depth.setEnabled(kind == "horseshoe")
        self.width.setEnabled(kind == "d_shaped")
        self.wall.setEnabled(kind == "d_shaped")
        self.gate()

    def problem(self) -> str:
        reason = super().problem()
        if not reason and self.depth.isEnabled() and not self.depth.internal_value() < self.radius.internal_value():
            return tr("The floor must be below the centre and above the bottom of the circle (0 < h < R)")
        return reason

    def values(self) -> dict:
        kind = self.kind.currentData()
        values = {"kind": kind, "centre": [self.centre_x.internal_value(), self.centre_y.internal_value()],
                  "segments": self.segments.value()}
        if kind in ("circular", "horseshoe"):
            values["radius"] = self.radius.internal_value()
        if kind == "horseshoe":
            values["depth"] = self.depth.internal_value()
        if kind == "d_shaped":
            values["width"] = self.width.internal_value()
            values["wall"] = self.wall.internal_value()
        return values


# ------------------------------------------------------------ simplify and clean up (RF-16, RF-17)


class ToleranceDialog(FormDialog):
    """«Simplify Boundary...» and «Geometry Cleanup...»: the tolerance, proposed as 1e-4 of the
    diagonal of the section (the owner's decision of 2026-12-08), in the length unit of the project."""

    def __init__(self, parent, title: str, explanation: str, tolerance: float, units: Units) -> None:
        super().__init__(parent, title)
        note = QLabel(explanation)
        note.setWordWrap(True)
        self.tolerance = self.value_box(units, tolerance, minimum=0.0, include_minimum=False)
        self.form.addRow(note)
        self.form.addRow(tr("Tolerance"), self.tolerance)

    def values(self) -> dict:
        return {"tolerance": self.tolerance.internal_value()}
