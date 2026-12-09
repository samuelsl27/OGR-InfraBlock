# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""«Analysis → Field Stress...» and its warning (spec 008, RF-1, RF-3 to RF-6, RF-9, RF-16, RF-22; decisions 1 and 23
of the spec; plan, «El diálogo "Field Stress..."»).

The warning says, before the dialog, that the stresses clamp the wedge and can only raise its factor of safety,
and that they are not for the long term; «Do not show this warning again» is a preference of the user (B11).

One dialog: «Use stresses in analysis», the type of field (the gravitational one grey with its reason in a vertical
shaft, B6), the group of the constant field (σ1, σ2, σ3, compression positive, in the stress unit of the project,
and the trend and plunge of σ1 and σ3), that of the gravitational field (the elevation of the ground, grey with its
reason when there is a ground surface; the trend of the major horizontal stress and the two ratios) and «Advanced»
(Poisson's ratio, the number of boundary elements, of sample points of each joint face, and «Report only the
stressed factor of safety»). The group of the type not chosen is grey with its reason. While a box is not a number,
or the field is not one (RF-5), OK is grey with the reason. Opened with ``open()``; the window puts :meth:`values`
through the API in one step «Field stress».
"""

from __future__ import annotations

from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGroupBox,
    QLabel,
    QSpinBox,
    QVBoxLayout,
)

from ogr_coreblock.ui.editors import Units, ValueBox
from ogr_coreblock.units import Quantity
from ogr_ui.dialog_size import open_at_content_size
from ogr_ui.i18n import tr
from ogr_ui.themes import theme_color

from ogr_infrablock.core.messages import FieldError
from ogr_infrablock.core.stress.model import (
    CONSTANT,
    ELEMENTS_RANGE,
    GRAVITATIONAL,
    SAMPLE_POINTS_RANGE,
    TYPE_TEXTS,
    TYPES,
    Gravitational,
    Principal,
    check_gravitational,
    check_principal,
)
from ogr_infrablock.gui.said import text_of
from ogr_infrablock.gui.section_dialogs import FormDialog

#: the fields of each group, as the API writes them
_CONSTANT = ("sigma1", "sigma1_trend", "sigma1_plunge", "sigma2", "sigma3", "sigma3_trend", "sigma3_plunge")
_GRAVITATIONAL = ("ground_elevation", "major_trend", "major_ratio", "minor_ratio")


class StressWarning(QDialog):
    """RF-1: what the field stress does and does not do; ``hidden()`` says whether the user ticked «Do not show
    this warning again»."""

    def __init__(self, parent) -> None:
        super().__init__(parent)
        self.setObjectName("stress_warning")
        self.setWindowTitle(tr("Field Stress"))
        text = QLabel(tr("The field stress clamps the wedge in its socket: it can only raise its factor of safety. "
                         "Do not use it for the long-term factor of safety: any movement of the wedge loses the "
                         "effect of the stress."))
        text.setWordWrap(True)
        text.setObjectName("stress_warning_text")
        self.again = QCheckBox(tr("Do not show this warning again"))
        self.again.setObjectName("stress_warning_again")
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText(tr("OK"))
        buttons.accepted.connect(self.accept)
        layout = QVBoxLayout(self)
        layout.addWidget(text)
        layout.addWidget(self.again)
        layout.addWidget(buttons)
        self._sized = False

    def hidden(self) -> bool:
        return self.again.isChecked()

    def showEvent(self, event) -> None:  # noqa: N802 (Qt API)
        if not self._sized:
            self._sized = True
            open_at_content_size(self, self.minimumSizeHint())
        super().showEvent(event)


class FieldStressDialog(FormDialog):
    """``stress``: what ``stress_get`` gives under «stress» (internal units); ``units`` those of the project;
    ``shaft``, the mode is a vertical shaft; ``ground``, there is a ground surface that fits the section;
    ``unit_weight``, that of the rock written in the units of the project."""

    def __init__(self, parent, stress: dict, units: Units, shaft: bool, ground: bool, unit_weight: str) -> None:
        super().__init__(parent, tr("Field Stress"))
        self.setObjectName("stress_dialog")
        self.units = units
        self.shaft = shaft
        self.use = QCheckBox(tr("Use stresses in analysis"))
        self.use.setObjectName("stress_use")
        self.use.setChecked(bool(stress["use"]))
        self.use.setToolTip(tr("Without it the wedges carry only their weight and the forces applied"))
        self.form.addRow(self.use)
        self.type = QComboBox()
        self.type.setObjectName("stress_type")
        for kind in TYPES:
            self.type.addItem(tr(TYPE_TEXTS[kind]), kind)
        if shaft:  # RF-22, B6: grey with its reason
            item = self.type.model().item(self.type.findData(GRAVITATIONAL))
            item.setEnabled(False)
            item.setToolTip(tr("Not in a vertical shaft: its section is horizontal and gives no depth"))
        self.type.setCurrentIndex(self.type.findData(stress["type"]))
        self.form.addRow(tr("Field stress type"), self.type)
        self.type_note = QLabel()
        self.type_note.setWordWrap(True)
        self.type_note.setObjectName("stress_type_note")
        self.type_note.setStyleSheet(f"color: {theme_color('warning')};")
        self.form.addRow(self.type_note)
        self.boxes: dict[str, ValueBox] = {}
        self.constant_group = self._constant(stress["constant"])
        self.gravity_group = self._gravitational(stress["gravitational"], ground, unit_weight)
        self.form.addRow(self.constant_group)
        self.form.addRow(self.gravity_group)
        self.form.addRow(self._advanced(stress))
        self.type.currentIndexChanged.connect(self._type_changed)
        ok = self.buttons.button(QDialogButtonBox.StandardButton.Ok)
        ok.setText(tr("OK"))
        self.buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(tr("Cancel"))
        self._type_changed()

    # -------------------------------------------------------- the groups

    def _box(self, key: str, value: float, quantity: Quantity, **limits) -> ValueBox:
        box = self.value_box(self.units, float(value), quantity, **limits)
        box.setObjectName(f"stress_{key}")
        box.valueChanged.connect(self.gate)
        self.boxes[key] = box
        return box

    def _constant(self, data: dict) -> QGroupBox:
        group = QGroupBox(tr("Constant field (compression +)"))
        group.setObjectName("stress_constant")
        form = QFormLayout(group)
        for number, magnitude, trend, plunge in (("1", "sigma1", "sigma1_trend", "sigma1_plunge"),
                                                 ("2", "sigma2", None, None),
                                                 ("3", "sigma3", "sigma3_trend", "sigma3_plunge")):
            form.addRow(tr("σ{n} magnitude").format(n=number), self._box(magnitude, data[magnitude], Quantity.STRESS))
            if trend is not None:
                form.addRow(tr("σ{n} trend").format(n=number), self._box(trend, data[trend], Quantity.ANGLE))
                form.addRow(tr("σ{n} plunge").format(n=number),
                            self._box(plunge, data[plunge], Quantity.ANGLE, minimum=-90.0, maximum=90.0))
        note = QLabel(tr("σ2 is perpendicular to σ1 and σ3"))
        note.setWordWrap(True)
        form.addRow(note)
        return group

    def _gravitational(self, data: dict, ground: bool, unit_weight: str) -> QGroupBox:
        group = QGroupBox(tr("Gravitational field"))
        group.setObjectName("stress_gravitational")
        form = QFormLayout(group)
        elevation = self._box("ground_elevation", data["ground_elevation"], Quantity.LENGTH)
        if ground:  # RF-6, B6
            elevation.setEnabled(False)
            elevation.setToolTip(tr("The ground surface is the ground: its height at each X is taken"))
        form.addRow(tr("Ground surface elevation (Y)"), elevation)
        form.addRow(tr("Trend of the major horizontal stress"),
                    self._box("major_trend", data["major_trend"], Quantity.ANGLE))
        form.addRow(tr("Major horizontal stress ratio σH/σv"),
                    self._box("major_ratio", data["major_ratio"], Quantity.DIMENSIONLESS, minimum=0.0))
        form.addRow(tr("Minor horizontal stress ratio σh/σv"),
                    self._box("minor_ratio", data["minor_ratio"], Quantity.DIMENSIONLESS, minimum=0.0))
        note = QLabel(tr("σv is the unit weight of the rock ({weight}, Input Data) by the depth below the ground; "
                         "one principal stress is vertical").format(weight=unit_weight))
        note.setWordWrap(True)
        note.setObjectName("stress_gravity_note")
        form.addRow(note)
        return group

    def _advanced(self, data: dict) -> QGroupBox:
        group = QGroupBox(tr("Advanced"))
        group.setObjectName("stress_advanced")
        form = QFormLayout(group)
        form.addRow(tr("Rock mass Poisson's ratio"),
                    self._box("poisson", data["poisson"], Quantity.DIMENSIONLESS, minimum=0.0, maximum=0.5,
                              include_maximum=False))
        self.elements = QSpinBox()
        self.elements.setObjectName("stress_elements")
        self.elements.setRange(*ELEMENTS_RANGE)
        self.elements.setValue(int(data["elements"]))
        self.elements.setToolTip(tr("Boundary elements of the section, shared by length: more is closer and slower"))
        form.addRow(tr("Number of boundary elements"), self.elements)
        self.points = QSpinBox()
        self.points.setObjectName("stress_sample_points")
        self.points.setRange(*SAMPLE_POINTS_RANGE)
        self.points.setValue(int(data["sample_points"]))
        self.points.setToolTip(tr("Triangles of each joint face, each sampled at its centroid"))
        form.addRow(tr("Number of joint sample points"), self.points)
        self.only = QCheckBox(tr("Report only the stressed factor of safety"))
        self.only.setObjectName("stress_only")
        self.only.setChecked(bool(data["stressed_only"]))
        self.only.setToolTip(tr("Give the factor of safety with stresses even where it is lower than without them "
                                "(not for design)"))
        form.addRow(self.only)
        # spec 009, RF-29: the pressures of the perimeter support as tractions on the boundary of the analysis
        self.pressures = QCheckBox(tr("Apply pressures as boundary conditions"))
        self.pressures.setObjectName("stress_pressures")
        self.pressures.setChecked(bool(data.get("pressures_as_boundary", True)))
        self.pressures.setToolTip(tr("The support pressures on the perimeter push the boundary of the stress analysis "
                                     "instead of leaving it free"))
        form.addRow(self.pressures)
        return group

    def _type_changed(self, *_args) -> None:
        """B6: the group of the type not chosen is grey with its reason; RF-22: a gravitational field in a shaft
        says it does not act."""

        kind = self.type.currentData()
        self.constant_group.setEnabled(kind == CONSTANT)
        self.gravity_group.setEnabled(kind == GRAVITATIONAL)
        self.constant_group.setToolTip("" if kind == CONSTANT else tr("Used only with the constant field"))
        self.gravity_group.setToolTip("" if kind == GRAVITATIONAL else tr("Used only with the gravitational field"))
        shaft_gravity = self.shaft and kind == GRAVITATIONAL
        self.type_note.setText(tr("Not in a vertical shaft: its section is horizontal and gives no depth")
                               if shaft_gravity else "")
        self.type_note.setVisible(shaft_gravity)
        self.gate()

    # -------------------------------------------------------- what it gives

    def _group(self, keys) -> dict:
        return {key: self.boxes[key].internal_value() for key in keys}

    def problem(self) -> str:
        """A box that is not a number, or RF-5: σ1 ≥ σ2 ≥ σ3, the lines of σ1 and σ3 perpendicular, K_H ≥ K_h."""

        for box in self.boxes.values():  # a grey group still has to hold a field: the model keeps both
            if box.invalid_reason():
                return box.invalid_reason()
        try:
            check_principal(Principal(**self._group(_CONSTANT)))
            check_gravitational(Gravitational(**self._group(_GRAVITATIONAL)))
        except FieldError as error:
            return _without_path(error)
        return ""

    def values(self) -> dict:
        """What ``stress_set`` takes, in internal units."""

        return {"use": self.use.isChecked(), "type": self.type.currentData(), "constant": self._group(_CONSTANT),
                "gravitational": self._group(_GRAVITATIONAL), "poisson": self.boxes["poisson"].internal_value(),
                "elements": self.elements.value(), "sample_points": self.points.value(),
                "stressed_only": self.only.isChecked(), "pressures_as_boundary": self.pressures.isChecked()}


def _without_path(error: FieldError) -> str:
    """The message of a refused field without the path of the file (the dialog shows the field itself)."""

    text = text_of(error.said)
    prefix = f"{error.path}: "
    return text[len(prefix):] if text.startswith(prefix) else text
