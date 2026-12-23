# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""«Analysis → Input Data...» (spec 003, RF-12, RF-17–RF-20, RF-25; spec 004, RF-7, RF-8, RF-33; plans,
«Datos de entrada» and «Pestañas de "Datos de entrada"»).

Tabs, as the reference program has them: «General» (spec 003: the axis, the length of the tunnel, the unit
weights, the seismic force, the minimum wedge size and the volume of a negligible wedge), «Joint Orientations» (spec 004: the table, the
combination and the stereonet, ``gui.joints_tab``) and «Joint Properties» (spec 004: the common editor of
OGR-CoreBlock 016a, which does not delete a property the joints use, with the page «Water Pressure» of spec 007). Each optional group is a box that
enables its fields when ticked. OK and «Apply» are grey with the reason while a value is bad (B6). Numbers in the units
of the project (B12), with ``ValueBox``.

Spec 003, decision 21 (Revision 01, R01-11, RF-3, RF-4): not modal (``show()``), with «Apply», which gives
:meth:`values` to the window (``applied``) and leaves the dialog open; OK gives them too (``accepted``) and closes. The
window puts them through the API in one step «Input data» (``input_data_set``) and, while the dialog is open, makes it
again when the model changes another way. «General» shows the design factor of safety too, the datum of «Project
Settings ▸ Design».
"""

from __future__ import annotations

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from ogr_coreblock.strength import StrengthModel
from ogr_coreblock.ui.editors import JointPropertiesEditor, Units, ValueBox
from ogr_coreblock.units import Quantity
from ogr_ui.dialog_size import hold_buttons
from ogr_ui.i18n import tr
from ogr_ui.themes import theme_color

from ogr_infrablock.core.joints.calculation import BARTON_BANDIS_MAX_ANGLE
from ogr_infrablock.gui.axis_panel import TURNS
from ogr_infrablock.gui.joint_values import properties_of, property_data
from ogr_infrablock.gui.joints_tab import JointsTab
from ogr_infrablock.gui.continuity_page import ContinuityPage
from ogr_infrablock.gui.value_tips import explain
from ogr_infrablock.gui.water_page import WaterPage

#: the tabs by key, in their order (spec 004, RF-33: «Joint Orientations...» and «Joint Properties...» open theirs)
TABS = ("general", "joints", "properties")
#: RF-20: the ways of giving the direction of the seismic force, by their key
DIRECTION_TEXTS = {"sliding": "Sliding direction", "local": "Local X, Y, Z", "north_east_down": "North, East, Down",
                   "trend_plunge": "Trend and plunge"}


class InputDataDialog(QDialog):
    """``excavation`` is what ``excavation_get`` gives; ``joints`` what ``joints_get`` gives under «joints»;
    ``units`` those of the project; ``water``, what the page «Water Pressure» of the properties says of this
    project (spec 007, ``gui.water_page``); ``design``, the design factor of safety and whether a design standard makes
    it an over-design factor (``{"design_fs", "over_design"}``, spec 003, decision 21)."""

    #: spec 003, decision 21: «Apply» was pressed with values that can be accepted
    applied = Signal()

    def __init__(self, parent, excavation: dict, units: Units, joints: dict, water: dict | None = None,
                 probabilistic: bool = False, design: dict | None = None) -> None:
        super().__init__(parent)
        self._design = dict(design or {"design_fs": 1.0, "over_design": False})
        self._water = dict(water or {"shaft": excavation["mode"] == "shaft"})
        self.setWindowTitle(tr("Input Data"))
        self._units = units
        self._shaft = excavation["mode"] == "shaft"
        self.tabs = QTabWidget()
        self.tabs.addTab(self._general(excavation), tr("General"))
        self.probabilistic = probabilistic  # spec 012
        self._joint_tabs(joints, excavation)
        self.reason_label = QLabel()
        self.reason_label.setWordWrap(True)
        self.reason_label.setStyleSheet(f"color: {theme_color('error')};")
        self.reason_label.setVisible(False)
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Apply
                                        | QDialogButtonBox.StandardButton.Cancel)
        self.buttons.button(QDialogButtonBox.StandardButton.Ok).setText(tr("OK"))
        self.buttons.button(QDialogButtonBox.StandardButton.Apply).setText(tr("Apply"))
        self.buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(tr("Cancel"))
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        self.buttons.button(QDialogButtonBox.StandardButton.Apply).clicked.connect(self.apply)
        layout = QVBoxLayout(self)
        layout.addWidget(self.tabs, 1)
        layout.addWidget(self.reason_label)
        layout.addWidget(self.buttons)
        for group in (self.length_group, self.seismic_group, self.size_group):
            group.toggled.connect(self.gate)
        self._show_direction()
        self.gate()
        # spec 001, decision 53 (R01-27, RF-3): sized when first shown, with every page of the tabs measured (the
        # editor of joint properties asks for 449 px more once shown), and fixed: a reason or a page no longer widen it
        self.scroll = hold_buttons(self, self.tabs, QSize(900, 600), reserve=self.reason_label)

    # -------------------------------------------------------- the tabs of the joints (spec 004)

    def _joint_tabs(self, joints: dict, excavation: dict) -> None:
        properties = properties_of(joints)
        axis = excavation["axis"]
        self.joints_tab = JointsTab(joints, properties, (axis["trend"], axis["plunge"]), self._units)
        # spec 005, change of 2026-12-17 (decision 12): the curve and the tangent of Barton-Bandis with the limit the
        # calculation uses
        self.properties_editor = JointPropertiesEditor(properties, units=self._units, used=self._used(),
                                                       max_angle=BARTON_BANDIS_MAX_ANGLE)
        self._note_tension()
        # spec 007, RF-1: the water of each property, a page of the common editor
        self.water_page = WaterPage(self._water, self._units)
        self.properties_editor.add_page(self.water_page)
        # spec 010, RF-1: the continuity of each property, another page
        self.continuity_page = ContinuityPage(self._units)
        self.properties_editor.add_page(self.continuity_page)
        # spec 012, RF-4, RF-5: in a probabilistic analysis, the statistics of the table and the distributions of the
        # editor and of its pages
        probabilistic = self.probabilistic
        self.joints_tab.set_probabilistic(probabilistic, joints.get("statistics"))
        self.properties_editor.set_probabilistic(probabilistic)
        self.water_page.set_probabilistic(probabilistic)
        self.continuity_page.set_probabilistic(probabilistic)
        self.tabs.addTab(self.joints_tab, tr("Joint Orientations"))
        self.tabs.addTab(self.properties_editor, tr("Joint Properties"))
        self.joints_tab.changed.connect(self._joints_changed)
        self.properties_editor.changed.connect(self._properties_changed)
        for box in (self.trend, self.plunge):
            box.valueChanged.connect(self._axis_changed)

    def _note_tension(self) -> None:
        """Spec 004, RF-35, decision 16 (R01-23): under the tensile strength (d of the power curve), what a joint that
        opens gives. A note and not a tooltip: a ``ValueBox`` takes its own tooltip for the reason of a bad value."""

        said = {
            StrengthModel.MOHR_COULOMB: tr("On a joint that opens only the tensile strength acts, not the cohesion. With "
                                           "field stress, the part in more tension than this strength resists nothing, "
                                           "and the rest of the three joints also resists in shear."),
            StrengthModel.POWER_CURVE: tr("d also acts as the tensile strength: on a joint that opens only d acts, not c "
                                          "or the curve. With field stress, the part in more tension than d resists "
                                          "nothing, and the rest of the three joints also resists in shear."),
        }
        self.tension_notes = {}
        for model, text in said.items():
            grid = self.properties_editor.parameter_boxes(model)[-1].parentWidget().layout()  # the last of its model
            note = QLabel(text)
            note.setWordWrap(True)
            note.setStyleSheet(f"color: {theme_color('muted')};")
            grid.addWidget(note, grid.rowCount(), 0, 1, grid.columnCount(), Qt.AlignmentFlag.AlignTop)
            self.tension_notes[model] = note

    def _used(self) -> set[str]:
        return {row.property for row in self.joints_tab.rows()}

    def _joints_changed(self) -> None:
        """RF-8: the editor does not delete a property a joint uses; which ones are used follows the table."""

        self.properties_editor.set_used(self._used())
        self.gate()

    def _properties_changed(self) -> None:
        """RF-7: the table offers the properties as they are edited (names, colours, new ones)."""

        self.joints_tab.set_properties(self.properties_editor.items())
        self.gate()

    def _axis_changed(self, *_args) -> None:
        """RF-9: the stereonet draws the axis as it is typed."""

        if self.trend.invalid_reason() or self.plunge.invalid_reason():
            return
        self.joints_tab.set_axis(self.trend.internal_value() % 360.0, 90.0 if self._shaft else self.plunge.internal_value())

    # -------------------------------------------------------- the tab «General»

    def _box(self, value: float, quantity: Quantity, **limits) -> ValueBox:
        box = ValueBox(units=self._units, quantity=quantity, **limits)
        box.set_internal(value)
        box.reason_changed.connect(self.gate)
        return box

    def _general(self, data: dict) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)

        axis = QGroupBox(tr("Tunnel Axis Orientation"))
        form = QFormLayout(axis)
        self.trend = self._box(data["trend"], Quantity.ANGLE, minimum=-TURNS, maximum=TURNS)
        self.plunge = self._box(90.0 if self._shaft else data["plunge"], Quantity.ANGLE, minimum=0.0, maximum=90.0)
        self.plunge.setEnabled(not self._shaft)
        form.addRow(tr("Trend"), self.trend)
        form.addRow(tr("Plunge"), self.plunge)
        self.shaft_note = QLabel(tr("Vertical shaft: the plunge is 90°; the trend orients the Y axis of the section")
                                 if self._shaft else "")
        self.shaft_note.setWordWrap(True)
        self.shaft_note.setVisible(self._shaft)
        form.addRow(self.shaft_note)
        layout.addWidget(axis)

        # spec 003, decision 21 (R01-11, RF-4): the design factor of safety, the datum of «Project Settings ▸ Design»; one
        # row with its note beside it, not a group (the dialog keeps within 1366 × 768)
        design = QWidget()
        form = QFormLayout(design)
        form.setContentsMargins(9, 0, 9, 0)
        self.design_fs = self._box(self._design["design_fs"], Quantity.SAFETY_FACTOR, minimum=0.0,
                                   include_minimum=False)
        self.design_note = QLabel(tr("With a design standard the design factor of safety is an over-design factor")
                                  if self._design.get("over_design") else "")
        self.design_note.setWordWrap(True)
        self.design_note.setStyleSheet(f"color: {theme_color('muted')};")
        row = QHBoxLayout()
        row.addWidget(self.design_fs, 1)
        row.addWidget(self.design_note, 1)
        form.addRow(tr("Design factor of safety"), row)
        # decision 24: kept while the box is typed in, as the two below
        explain(self.design_fs, tr("The factor of safety the required support pressure is computed for; the same "
                                   "datum as in Project Settings"), form.labelForField(row))
        layout.addWidget(design)

        self.length_group = QGroupBox(tr("Tunnel Length"))
        self.length_group.setCheckable(True)
        self.length_group.setChecked(data["length"]["on"])
        form = QFormLayout(self.length_group)
        self.length = self._box(data["length"]["value"], Quantity.LENGTH, minimum=0.0, include_minimum=False)
        form.addRow(tr("Length"), self.length)
        layout.addWidget(self.length_group)

        weights = QGroupBox(tr("Unit Weight"))
        form = QFormLayout(weights)
        self.rock = self._box(data["unit_weight"]["rock"], Quantity.UNIT_WEIGHT, minimum=0.0, include_minimum=False)
        self.water = self._box(data["unit_weight"]["water"], Quantity.UNIT_WEIGHT, minimum=0.0, include_minimum=False)
        form.addRow(tr("Rock"), self.rock)
        form.addRow(tr("Water"), self.water)
        layout.addWidget(weights)

        layout.addWidget(self._seismic(data["seismic"]))

        self.size_group = QGroupBox(tr("Minimum Wedge Size"))
        self.size_group.setCheckable(True)
        self.size_group.setChecked(data["minimum_size"]["on"])
        form = QFormLayout(self.size_group)
        self.size_weight = self._box(data["minimum_size"]["weight"], Quantity.WEIGHT, minimum=0.0)
        self.size_angle = self._box(data["minimum_size"]["apex_angle"], Quantity.ANGLE, minimum=0.0, maximum=90.0)
        form.addRow(tr("Weight"), self.size_weight)
        form.addRow(tr("Minimum apex angle"), self.size_angle)
        explain(self.size_angle, tr("A wedge with a smaller «Apex Angle» is not valid, even if it is large or "
                                    "unstable"), form.labelForField(self.size_angle))  # decision 23 (R01-37)
        layout.addWidget(self.size_group)

        # spec 003, decision 20 (R01-04): always acts, so it is not in the group that ticks the minimum size
        negligible = QGroupBox(tr("Negligible Wedges"))
        form = QFormLayout(negligible)
        self.negligible_volume = self._box(data["negligible_volume"], Quantity.VOLUME, minimum=0.0)
        form.addRow(tr("Smaller than"), self.negligible_volume)
        explain(self.negligible_volume, tr("A wedge of less volume is not valid, ticked or not the minimum wedge size: "
                                           "slivers the joints cut off the boundary. Lower it for a model at "
                                           "laboratory scale"), form.labelForField(self.negligible_volume))
        layout.addWidget(negligible)
        layout.addStretch(1)
        return page

    def _seismic(self, data: dict) -> QGroupBox:
        self.seismic_group = QGroupBox(tr("Seismic Force"))
        self.seismic_group.setCheckable(True)
        self.seismic_group.setChecked(data["on"])
        self.seismic_form = form = QFormLayout(self.seismic_group)
        self.direction = QComboBox()
        for key, text in DIRECTION_TEXTS.items():
            self.direction.addItem(tr(text), key)
        self.direction.setCurrentIndex(self.direction.findData(data["direction"]))
        self.direction.currentIndexChanged.connect(self._show_direction)
        form.addRow(tr("Direction"), self.direction)
        self.seismic_coefficient = self._box(data["coefficient"], Quantity.DIMENSIONLESS, minimum=0.0)
        form.addRow(tr("Seismic coefficient"), self.seismic_coefficient)
        self.local = [self._box(v, Quantity.DIMENSIONLESS) for v in data["local"]]
        for label, box in zip((tr("Coefficient along X"), tr("Coefficient along Y"), tr("Coefficient along Z")),
                              self.local):
            form.addRow(label, box)
        self.ned = [self._box(v, Quantity.DIMENSIONLESS) for v in data["north_east_down"]]
        for label, box in zip((tr("Coefficient to the North"), tr("Coefficient to the East"),
                               tr("Coefficient downwards")), self.ned):
            form.addRow(label, box)
        self.seismic_trend = self._box(data["trend"], Quantity.ANGLE, minimum=-TURNS, maximum=TURNS)
        self.seismic_plunge = self._box(data["plunge"], Quantity.ANGLE, minimum=-90.0, maximum=90.0)
        form.addRow(tr("Trend of the force"), self.seismic_trend)
        form.addRow(tr("Plunge of the force"), self.seismic_plunge)
        return self.seismic_group

    def _show_direction(self, *_args) -> None:
        """RF-20: the fields of the direction chosen; the others keep their values, hidden."""

        key = self.direction.currentData()
        shown = {self.seismic_coefficient: key in ("sliding", "trend_plunge"),
                 self.seismic_trend: key == "trend_plunge", self.seismic_plunge: key == "trend_plunge"}
        shown.update({box: key == "local" for box in self.local})
        shown.update({box: key == "north_east_down" for box in self.ned})
        for box, visible in shown.items():
            self.seismic_form.setRowVisible(box, visible)
        self.gate()

    # -------------------------------------------------------- checking and the values

    def ok_button(self):
        return self.buttons.button(QDialogButtonBox.StandardButton.Ok)

    def apply_button(self):
        return self.buttons.button(QDialogButtonBox.StandardButton.Apply)

    def apply(self) -> None:
        """Spec 003, decision 21 (RF-3): the values to the model, the dialog open."""

        if not self.problem():
            self.applied.emit()

    def open_tab(self, key: str) -> None:
        """Show the tab ``key`` of :data:`TABS` (spec 004, RF-33)."""

        self.tabs.setCurrentIndex(TABS.index(key))

    def problem(self) -> str:
        """Why the values cannot be accepted (the first box enabled and shown with a bad value), or ""."""

        general = self.tabs.widget(0)
        for box in general.findChildren(ValueBox):
            if box.isEnabled() and not box.isHidden() and box.invalid_reason():
                return box.invalid_reason()
        if not hasattr(self, "properties_editor"):
            return ""
        return self.joints_tab.problem() or self.properties_editor.invalid_reason()

    def gate(self, *_args) -> None:
        reason = self.problem()
        for button in (self.ok_button(), self.apply_button()):
            button.setEnabled(not reason)
            button.setToolTip(reason)
        self.reason_label.setText(reason)
        self.reason_label.setVisible(bool(reason))

    def accept(self) -> None:
        if self.problem():
            return
        super().accept()

    def values(self) -> dict:
        """What ``input_data_set`` takes: the data of the excavation and the joints (internal units)."""

        joints = {**self.joints_tab.values(),
                  "properties": [property_data(p) for p in self.properties_editor.values()]}
        return {"excavation": self.excavation_values(), "joints": joints,
                "design_fs": self.design_fs.internal_value()}  # spec 003, decision 21

    def excavation_values(self) -> dict:
        """What ``excavation_set`` takes (internal units); the plunge only out of a shaft (RF-8)."""

        values = {"trend": self.trend.internal_value(),
                  "length_on": self.length_group.isChecked(), "length": self.length.internal_value(),
                  "rock_unit_weight": self.rock.internal_value(), "water_unit_weight": self.water.internal_value(),
                  "seismic": {"on": self.seismic_group.isChecked(), "direction": self.direction.currentData(),
                              "coefficient": self.seismic_coefficient.internal_value(),
                              "local": [box.internal_value() for box in self.local],
                              "north_east_down": [box.internal_value() for box in self.ned],
                              "trend": self.seismic_trend.internal_value(),
                              "plunge": self.seismic_plunge.internal_value()},
                  "minimum_size": {"on": self.size_group.isChecked(), "weight": self.size_weight.internal_value(),
                                   "apex_angle": self.size_angle.internal_value()},
                  "negligible_volume": self.negligible_volume.internal_value()}
        if not self._shaft:
            values["plunge"] = self.plunge.internal_value()
        return values
