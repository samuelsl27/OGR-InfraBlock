# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The page «Water Pressure» of the editor of joint properties of «Input Data» (spec 007, RF-1, RF-5; plan,
«Página "Water Pressure" del editor de propiedades»).

A page of the common editor of OGR-CoreBlock (``JointPropertiesEditor.add_page``): it shows the water of the
property shown and keeps what is edited in its ``extra["water"]``, as the API writes it. The types of the other
mode are grey with their reason (B6) and stay chosen if the property has one, with a note that its joints have no
water there (RF-17); the fields are those of the type chosen, in the units of the project (B12); a note says what
the type takes in this project (the surface, the plane, the grid, the length of the shaft).
"""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QCheckBox, QComboBox, QFormLayout, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from ogr_coreblock.ui.editors import Units, ValueBox
from ogr_coreblock.units import Quantity
from ogr_ui.i18n import tr
from ogr_ui.themes import theme_color

from ogr_infrablock.core.water.model import (
    CONSTANT,
    DISTANCE,
    ELEVATION,
    GRID,
    PLANE,
    SHAFT_TYPES,
    SURFACE,
    TUNNEL_TYPES,
    TYPE_TEXTS,
    TYPES,
    ZERO_ON_BOUNDARY_TYPES,
    WaterPressure,
    write_water,
)


def water_of(prop) -> dict:
    """The water of a property of the editor, as the API writes it («none» when it has none yet)."""

    return dict(prop.extra.get("water") or write_water(WaterPressure()))


class WaterPage(QWidget):
    """``context``: what the water of this project has (``water_context_of`` of ``gui.excavation_window``):
    ``shaft``, ``surface`` (the kind of the surface that is the piezometric line, or None), ``plane`` (the plane
    at the roof end, or None), ``grid_points`` and ``length_on``."""

    changed = Signal()

    def __init__(self, context: dict, units: Units, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("water_page")
        self.context = dict(context)
        self.units = units
        self._loading = False
        self.type_combo = QComboBox()
        self.type_combo.setObjectName("water_type")
        shaft = bool(self.context.get("shaft"))
        allowed = SHAFT_TYPES if shaft else TUNNEL_TYPES
        for kind in TYPES:
            self.type_combo.addItem(tr(TYPE_TEXTS[kind]), kind)
            if kind not in allowed:  # B6: grey with its reason
                item = self.type_combo.model().item(self.type_combo.count() - 1)
                item.setEnabled(False)
                item.setToolTip(self._other_mode_reason(kind))
        self.pressure = ValueBox(quantity=Quantity.STRESS, units=units, minimum=0.0)
        self.elevation = ValueBox(quantity=Quantity.LENGTH, units=units)
        self.distance = ValueBox(quantity=Quantity.LENGTH, units=units)
        self.zero = QCheckBox(tr("Zero pressure on the boundary"))
        # decision 31 (R01-21): what the assumption is worth against the seepage towards the excavation
        self.zero.setToolTip(tr("The excavation drains: no pressure on its boundary, growing with the distance from "
                                "it up to the hydrostatic one at the farthest point of each joint. It is an "
                                "assumption, usually conservative: it gives more water than the seepage towards the "
                                "excavation. In a wedge that goes into the rock deeper than the excavation is wide "
                                "it can give less"))
        self.note = QLabel()
        self.note.setWordWrap(True)
        self.note.setObjectName("water_note")
        # spec 012, RF-5: the distribution of the constant pressure, in a probabilistic analysis
        from ogr_infrablock.gui.distribution_button import DistributionButton

        self.distribution = DistributionButton(self.pressure.internal_value, Quantity.STRESS, units, "Water pressure")
        self.distribution.setObjectName("water_distribution")
        self.distribution.changed.connect(self._edited)
        self.probabilistic = False
        self.pressure_row = QWidget()
        pressure = QHBoxLayout(self.pressure_row)
        pressure.setContentsMargins(0, 0, 0, 0)
        pressure.addWidget(self.pressure, 1)
        pressure.addWidget(self.distribution)
        self.form = QFormLayout()
        self.form.addRow(tr("Water pressure"), self.type_combo)
        self.form.addRow(tr("Pressure"), self.pressure_row)
        self.form.addRow(tr("Elevation of the water table (Y)"), self.elevation)
        self.form.addRow(tr("Phreatic surface above the roof end"), self.distance)
        self.form.addRow(self.zero)
        layout = QVBoxLayout(self)
        layout.addLayout(self.form)
        layout.addWidget(self.note)
        layout.addStretch(1)
        self.type_combo.currentIndexChanged.connect(self._edited)
        for box in (self.pressure, self.elevation, self.distance):
            box.valueChanged.connect(self._edited)
        self.zero.toggled.connect(self._edited)
        self._show()

    def title(self) -> str:
        return tr("Water Pressure")

    @staticmethod
    def _other_mode_reason(kind: str) -> str:
        if kind in TUNNEL_TYPES:
            return tr("Only in a tunnel: in a vertical shaft the section is horizontal")
        return tr("Only in a vertical shaft: choose it in Project Settings")

    # -------------------------------------------------------- the property (``add_page``)

    def load(self, prop) -> None:
        self._loading = True
        water = water_of(prop)
        self.type_combo.setCurrentIndex(max(self.type_combo.findData(water["type"]), 0))
        self.pressure.set_internal(float(water["pressure"]))
        self.elevation.set_internal(float(water["elevation"]))
        self.distance.set_internal(float(water["distance"]))
        self.zero.setChecked(bool(water["zero_on_boundary"]))
        self.distribution.set_value(prop.distributions.get("water_pressure"))
        self._loading = False
        self._show()

    def values(self) -> dict:
        """The water shown, as the API writes it."""

        return {"type": self.type_combo.currentData(), "pressure": self.pressure.internal_value(),
                "elevation": self.elevation.internal_value(), "distance": self.distance.internal_value(),
                "zero_on_boundary": self.zero.isChecked()}

    def store(self, prop):
        distributions = dict(prop.distributions)
        if self.distribution.value is not None:  # spec 012, RF-5
            distributions["water_pressure"] = self.distribution.value
        water = self.values()
        stored = water_of(prop)
        # spec 001, decision 50: since OGR-CoreBlock v0.1.18 a box keeps a number out of its range, and the editor keeps
        # what its fields show in the property shown while they are edited; such a number is not kept: the property
        # keeps its last valid one (another property chosen, OK would send it unseen)
        for key, box in (("pressure", self.pressure), ("elevation", self.elevation), ("distance", self.distance)):
            if box.invalid_reason():
                water[key] = stored[key]
        return prop.replace(extra={**prop.extra, "water": water}, distributions=distributions)

    def set_probabilistic(self, probabilistic: bool) -> None:
        """Spec 012, RF-5: the button of the distribution of the constant pressure, in a probabilistic analysis."""

        self.probabilistic = bool(probabilistic)
        self._show()

    def invalid_reason(self) -> str:
        for box in self._shown_boxes():
            if box.invalid_reason():
                return box.invalid_reason()
        return ""

    # -------------------------------------------------------- what it shows

    def _shown_boxes(self) -> list:
        kind = self.type_combo.currentData()
        return [box for box, used in ((self.pressure, kind == CONSTANT), (self.elevation, kind == ELEVATION),
                                      (self.distance, kind == DISTANCE)) if used]

    def _edited(self, *_args) -> None:
        self._show()
        if not self._loading:
            self.changed.emit()

    def _show(self) -> None:
        kind = self.type_combo.currentData()
        for box, used in ((self.pressure_row, kind == CONSTANT), (self.elevation, kind == ELEVATION),
                          (self.distance, kind == DISTANCE)):
            self.form.setRowVisible(box, used)
        self.distribution.setVisible(self.probabilistic)
        self.form.setRowVisible(self.zero, kind in ZERO_ON_BOUNDARY_TYPES)
        text, warning = self._note(kind)
        self.note.setText(text)
        self.note.setVisible(bool(text))
        self.note.setStyleSheet(f"color: {theme_color('warning')};" if warning else "")

    def _note(self, kind: str) -> tuple[str, bool]:
        """What the type takes in this project, and whether it is a warning (no water, B11)."""

        context = self.context
        shaft = bool(context.get("shaft"))
        if kind not in (SHAFT_TYPES if shaft else TUNNEL_TYPES):
            return (tr("This type is for a tunnel: in a vertical shaft its joints have no water") if shaft else
                    tr("This type is for a vertical shaft: in a tunnel its joints have no water")), True
        if kind == SURFACE:
            surface = context.get("surface")
            if surface == "ground":
                return tr("The ground surface is the piezometric line"), False
            if surface == "truncation":
                return tr("There is no ground surface: the truncation surface is the piezometric line"), False
            return tr("There is no ground or truncation surface that fits the section: its joints have no water"), True
        if kind == GRID:
            count = int(context.get("grid_points", 0))
            if not count:
                return tr("The water pressure grid has no points: give them in Analysis → Water Pressure Grid..."), True
            return tr("The water pressure grid has {count} points (Analysis → Water Pressure Grid...)").format(
                count=count), False
        if kind in (DISTANCE, PLANE) and not context.get("length_on"):
            return tr("The depth is measured from the roof end: tick Tunnel Length in the General tab"), True
        if kind == PLANE:
            plane = context.get("plane")
            if plane == "ground_plane":
                return tr("The ground plane at the roof end is the phreatic surface"), False
            if plane == "near_end_plane":
                return tr("The truncation plane of the roof end is the phreatic surface"), False
            return tr("Neither the ground plane nor the truncation plane at the roof end is on: its joints have no "
                      "water"), True
        if kind == DISTANCE:
            return tr("The perimeter wedges are taken at half the length of the shaft below its roof end"), False
        if kind == ELEVATION:
            return tr("A Y of the section: the pressure grows with the depth below it"), False
        return "", False
