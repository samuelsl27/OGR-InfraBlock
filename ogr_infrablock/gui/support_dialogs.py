# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The dialogs of the support (spec 009, RF-5, RF-9, RF-12, RF-13, RF-15 to RF-18, RF-27, RF-28, RF-31; plan,
«Diálogos»).

Each takes the values of an item as the API writes them (internal units) and gives them back (``values()``), with
every number in the units of the project (B12) and checked as it is typed (the OK grey with the reason). To add,
the points are picked in the designer after OK; to edit, they are typed here or picked again («Pick points
again»). The largest apex height of the wedges is written at the foot as a guide to the length (RF-9; the reference
program writes it so, capture 059). The bolt properties are the common editor of OGR-CoreBlock (C-016b), with its
choice of active or passive hidden: a bolt is always passive in a tunnel (decision 17); the shotcrete properties, a
list with the common editor of the shotcrete beside it. Every dialog is opened with ``open()``.
"""

from __future__ import annotations

import dataclasses
import math

from PySide6.QtCore import QSize, Signal
from PySide6.QtGui import QColor, QIcon, QPixmap
from PySide6.QtWidgets import (
    QButtonGroup,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QRadioButton,
    QVBoxLayout,
    QWidget,
)

from ogr_coreblock.support import BoltType, EfficiencyMethod
from ogr_coreblock.ui.editors import BoltPropertiesDialog, BoltProperty as EditorBolt, ShotcreteEditor, Units
from ogr_coreblock.ui.editors import Shotcrete
from ogr_coreblock.ui.editors.fields import ColourButton
from ogr_coreblock.units import Quantity
from ogr_ui.i18n import tr

from ogr_infrablock.core.support.model import BoltProperty, ShotcreteProperty
from ogr_infrablock.gui.section_dialogs import FormDialog
from ogr_infrablock.gui.steady_dialogs import hold_buttons, hold_editor

#: the orientations of a bolt by their key (RF-6, RF-13, RF-15), English texts of the interface
ORIENTATION_TEXTS = {"normal": "Normal to the boundary", "trend_plunge": "Local trend and plunge",
                     "angle_x": "Angle with the local X axis", "drilling_point": "From a drilling point"}
END_ORIENTATION_TEXTS = {"normal": "Normal to the face", "trend_plunge": "Local trend and plunge"}
#: the ends an end pattern applies to (RF-15), in a tunnel and in a shaft (spec 003: roof and floor)
END_TEXTS = {"both": "Both ends", "near": "Near end only", "far": "Far end only"}
SHAFT_END_TEXTS = {"both": "Both ends", "near": "Roof only", "far": "Floor only"}


def swatch(colour: str) -> QIcon:
    pixmap = QPixmap(12, 12)
    pixmap.fill(QColor(colour))
    return QIcon(pixmap)


class SupportDialog(FormDialog):
    """A form of an item of the support, with the helpers to build it.

    Spec 009, decision 35 (R01-08, RF-5): editing, «Apply» gives the values to the window (``applied``) and leaves the
    dialog open, as the help of the reference program says («to view the results of changes without closing the
    dialog»)."""

    #: decision 35: the values given with «Apply»
    applied = Signal(dict)

    def __init__(self, parent, title: str, units: Units) -> None:
        super().__init__(parent, title)
        self.units = units
        #: «Pick points again»: the window closes the dialog and asks for the points
        self.repick = False
        #: decision 35: the «Apply» of a dialog that edits (None while adding)
        self.apply_button = None

    def gate(self, *_args) -> None:
        super().gate()
        if getattr(self, "apply_button", None) is not None:
            reason = self.problem()
            self.apply_button.setEnabled(not reason)
            self.apply_button.setToolTip(reason)

    def _add_apply(self) -> None:
        """Decision 35: «Apply» between OK and Cancel, grey with the reason as OK."""

        self.apply_button = self.buttons.addButton(QDialogButtonBox.StandardButton.Apply)
        self.apply_button.setText(tr("Apply"))
        self.apply_button.setObjectName("apply")
        self.apply_button.clicked.connect(self.apply)
        self.gate()

    def apply(self) -> None:
        if self.problem():
            return
        self.applied.emit(self.values())

    def property_combo(self, properties, current: str) -> QComboBox:
        combo = QComboBox()
        for prop in properties:
            combo.addItem(swatch(prop.colour), prop.name, prop.key)
        combo.setCurrentIndex(max(0, combo.findData(current)))
        return combo

    def length_box(self, value: float, positive: bool = True):
        if positive:
            return self.value_box(self.units, value, Quantity.LENGTH, minimum=0.0, include_minimum=False)
        return self.value_box(self.units, value, Quantity.LENGTH)

    def angle_box(self, value: float, low: float | None = None, high: float | None = None):
        limits = {}
        if low is not None:
            limits["minimum"] = low
        if high is not None:
            limits["maximum"] = high
        return self.value_box(self.units, value, Quantity.ANGLE, **limits)

    def point_row(self, label: str, point) -> tuple:
        x = self.length_box(point[0], positive=False)
        y = self.length_box(point[1], positive=False)
        row = QHBoxLayout()
        row.addWidget(QLabel("X"))
        row.addWidget(x)
        row.addWidget(QLabel("Y"))
        row.addWidget(y)
        holder = QWidget()
        holder.setLayout(row)
        self.form.addRow(label, holder)
        return x, y

    def orientation_rows(self, texts: dict, data: dict) -> None:
        self.orientation = QComboBox()
        for key, text in texts.items():
            self.orientation.addItem(tr(text), key)
        self.orientation.setCurrentIndex(max(0, self.orientation.findData(data["kind"])))
        self.form.addRow(tr("Orientation"), self.orientation)
        self.trend = self.angle_box(data["trend"])
        self.plunge = self.angle_box(data["plunge"], -90.0, 90.0)
        self.form.addRow(tr("Local trend"), self.trend)
        self.form.addRow(tr("Local plunge"), self.plunge)
        self.angle = None
        self.drilling = None
        if "angle_x" in texts:
            self.angle = self.angle_box(data["angle"])
            self.form.addRow(tr("Angle with X"), self.angle)
        self._orientation_data = dict(data)
        self.orientation.currentIndexChanged.connect(self._orientation_changed)
        self._orientation_changed()

    def _orientation_changed(self, *_args) -> None:
        kind = self.orientation.currentData()
        self.trend.setEnabled(kind == "trend_plunge")
        self.plunge.setEnabled(kind == "trend_plunge")
        if self.angle is not None:
            self.angle.setEnabled(kind == "angle_x")
        if getattr(self, "out_of_plane", None) is not None:
            self.out_of_plane.setEnabled(kind != "trend_plunge")
        if self.drilling is not None:
            for box in self.drilling:
                box.setEnabled(kind == "drilling_point")
        self.gate()

    def orientation_values(self) -> dict:
        data = dict(self._orientation_data)
        data["kind"] = self.orientation.currentData()
        data["trend"] = self.trend.internal_value()
        data["plunge"] = self.plunge.internal_value()
        if self.angle is not None:
            data["angle"] = self.angle.internal_value()
        if self.drilling is not None:
            data["point"] = [self.drilling[0].internal_value(), self.drilling[1].internal_value()]
        return data

    def apex_note(self, height: float | None, kind: str) -> None:
        """RF-9: the largest apex height of the wedges, a guide to the length."""

        if height is None:
            return
        text = (tr("Largest apex height of the perimeter wedges: {height}") if kind == "perimeter"
                else tr("Largest apex height of the end wedges: {height}"))
        label = QLabel(text.format(height=self.units.text(height, Quantity.LENGTH)))
        label.setObjectName("apex_note")
        self.form.addRow(label)

    def repick_button(self, text: str) -> None:
        """«Pick points again» of a dialog that edits; with it, «Apply» (decision 35: every dialog that edits has
        both)."""

        button = QPushButton(text)
        button.setObjectName("repick")
        button.clicked.connect(self._repick)
        self.form.addRow(button)
        self._add_apply()

    def _repick(self) -> None:
        if self.problem():
            return
        self.repick = True
        self.accept()


class PatternDialog(SupportDialog):
    """RF-5, RF-6, RF-9, RF-27, RF-28: a bolt pattern on the perimeter."""

    def __init__(self, parent, support, units: Units, data: dict, edit: bool = False, apex: float | None = None):
        super().__init__(parent, tr("Edit Bolt Pattern") if edit else tr("Add Bolt Pattern"), units)
        self.data = dict(data)
        self.prop = self.property_combo(support.bolt_properties, data["property"])
        self.form.addRow(tr("Bolt property"), self.prop)
        self.length = self.length_box(data["length"])
        self.form.addRow(tr("Bolt length"), self.length)
        self.orientation_rows(ORIENTATION_TEXTS, data["orientation"])
        self.out_of_plane = self.angle_box(data["out_of_plane_angle"], -90.0, 90.0)
        self.form.addRow(tr("Out-of-plane angle"), self.out_of_plane)
        self.in_plane = self.length_box(data["in_plane_spacing"])
        self.form.addRow(tr("In-plane spacing"), self.in_plane)
        self.out_spacing = self.length_box(data["out_of_plane_spacing"])
        self.form.addRow(tr("Out-of-plane spacing"), self.out_spacing)
        self.offset = self.length_box(data["offset"], positive=False)
        self.form.addRow(tr("Out-of-plane offset"), self.offset)
        self.hide_others = None
        if edit:
            self.drilling = self.point_row(tr("Drilling point"), data["orientation"]["point"])
            self.start = self.point_row(tr("Start point"), data["start"])
            self.end = self.point_row(tr("End point"), data["end"])
            self.hide_others = QCheckBox(tr("Hide other patterns"))
            self.form.addRow(self.hide_others)
            self.repick_button(tr("Pick points again"))
        self._orientation_changed()
        self.apex_note(apex, "perimeter")

    def values(self) -> dict:
        out = {"property": self.prop.currentData(), "length": self.length.internal_value(),
               "orientation": self.orientation_values(), "out_of_plane_angle": self.out_of_plane.internal_value(),
               "in_plane_spacing": self.in_plane.internal_value(),
               "out_of_plane_spacing": self.out_spacing.internal_value(), "offset": self.offset.internal_value()}
        if hasattr(self, "start"):
            out["start"] = [self.start[0].internal_value(), self.start[1].internal_value()]
            out["end"] = [self.end[0].internal_value(), self.end[1].internal_value()]
        return out


class SpotBoltDialog(SupportDialog):
    """RF-12, RF-28: a spot bolt on the perimeter."""

    def __init__(self, parent, support, units: Units, data: dict, edit: bool = False, apex: float | None = None):
        super().__init__(parent, tr("Edit Spot Bolt") if edit else tr("Add Spot Bolt"), units)
        self.prop = self.property_combo(support.bolt_properties, data["property"])
        self.form.addRow(tr("Bolt property"), self.prop)
        self.length = self.length_box(data["length"])
        self.form.addRow(tr("Bolt length"), self.length)
        self.orientation_rows({k: v for k, v in ORIENTATION_TEXTS.items() if k != "drilling_point"},
                              data["orientation"])
        self.out_of_plane = self.angle_box(data["out_of_plane_angle"], -90.0, 90.0)
        self.form.addRow(tr("Out-of-plane angle"), self.out_of_plane)
        self.offset = self.length_box(data["offset"], positive=False)
        self.form.addRow(tr("Out-of-plane offset"), self.offset)
        if edit:
            self.point = self.point_row(tr("Point"), data["point"])
            self.repick_button(tr("Pick the point again"))
        self._orientation_changed()
        self.apex_note(apex, "perimeter")

    def values(self) -> dict:
        out = {"property": self.prop.currentData(), "length": self.length.internal_value(),
               "orientation": self.orientation_values(), "out_of_plane_angle": self.out_of_plane.internal_value(),
               "offset": self.offset.internal_value()}
        if hasattr(self, "point"):
            out["point"] = [self.point[0].internal_value(), self.point[1].internal_value()]
        return out


class LayerDialog(SupportDialog):
    """RF-17, RF-28: a shotcrete layer on the perimeter."""

    def __init__(self, parent, support, units: Units, data: dict, edit: bool = False):
        super().__init__(parent, tr("Edit Shotcrete Layer") if edit else tr("Add Shotcrete Layer"), units)
        self.prop = self.property_combo(support.shotcrete_properties, data["property"])
        self.form.addRow(tr("Shotcrete property"), self.prop)
        if edit:
            self.start = self.point_row(tr("Start point"), data["start"])
            self.end = self.point_row(tr("End point"), data["end"])
            self.repick_button(tr("Pick points again"))

    def values(self) -> dict:
        out = {"property": self.prop.currentData()}
        if hasattr(self, "start"):
            out["start"] = [self.start[0].internal_value(), self.start[1].internal_value()]
            out["end"] = [self.end[0].internal_value(), self.end[1].internal_value()]
        return out


class PressureDialog(SupportDialog):
    """RF-18, RF-28: a pressure on the perimeter: its magnitude, active or passive (passive by default), and its
    stretch or the whole perimeter."""

    def __init__(self, parent, units: Units, data: dict, edit: bool = False):
        super().__init__(parent, tr("Edit Pressure") if edit else tr("Add Pressure"), units)
        self.magnitude = self.value_box(units, data["magnitude"], Quantity.STRESS, minimum=0.0, include_minimum=False)
        self.form.addRow(tr("Pressure"), self.magnitude)
        self.passive = QRadioButton(tr("Passive"))
        self.active = QRadioButton(tr("Active"))
        (self.active if data["active"] else self.passive).setChecked(True)
        group = QButtonGroup(self)
        group.addButton(self.passive)
        group.addButton(self.active)
        row = QHBoxLayout()
        row.addWidget(self.passive)
        row.addWidget(self.active)
        holder = QWidget()
        holder.setLayout(row)
        self.form.addRow(tr("Force application"), holder)
        self.whole = QCheckBox(tr("Whole perimeter"))
        self.whole.setChecked(data["whole"])
        self.form.addRow(self.whole)
        if edit:
            self.start = self.point_row(tr("Start point"), data["start"])
            self.end = self.point_row(tr("End point"), data["end"])
            self.whole.toggled.connect(self._whole_changed)
            self.repick_button(tr("Pick points again"))
            self._whole_changed()

    def _whole_changed(self, *_args) -> None:
        for box in (*self.start, *self.end):
            box.setEnabled(not self.whole.isChecked())
        self.gate()

    def values(self) -> dict:
        out = {"magnitude": self.magnitude.internal_value(), "active": self.active.isChecked(),
               "whole": self.whole.isChecked()}
        if hasattr(self, "start"):
            out["start"] = [self.start[0].internal_value(), self.start[1].internal_value()]
            out["end"] = [self.end[0].internal_value(), self.end[1].internal_value()]
        return out


class EndPatternDialog(SupportDialog):
    """RF-15, RF-28: a bolt pattern at the ends."""

    def __init__(self, parent, support, units: Units, data: dict, edit: bool = False, apex: float | None = None,
                 shaft: bool = False):
        super().__init__(parent, tr("Edit End Bolt Pattern") if edit else tr("Add End Bolt Pattern"), units)
        self.prop = self.property_combo(support.bolt_properties, data["property"])
        self.form.addRow(tr("Bolt property"), self.prop)
        self.length = self.length_box(data["length"])
        self.form.addRow(tr("Bolt length"), self.length)
        self.orientation_rows(END_ORIENTATION_TEXTS, data["orientation"])
        self.horizontal = self.length_box(data["horizontal_spacing"])
        self.form.addRow(tr("Horizontal spacing"), self.horizontal)
        self.vertical = self.length_box(data["vertical_spacing"])
        self.form.addRow(tr("Vertical spacing"), self.vertical)
        self.ends = QComboBox()
        for key, text in (SHAFT_END_TEXTS if shaft else END_TEXTS).items():
            self.ends.addItem(tr(text), key)
        self.ends.setCurrentIndex(max(0, self.ends.findData(data["ends"])))
        self.form.addRow(tr("Apply to"), self.ends)
        if edit:
            self.point = self.point_row(tr("Point of the grid"), data["point"])
            self.repick_button(tr("Pick the point again"))
        self.apex_note(apex, "end")

    def values(self) -> dict:
        out = {"property": self.prop.currentData(), "length": self.length.internal_value(),
               "orientation": self.orientation_values(), "horizontal_spacing": self.horizontal.internal_value(),
               "vertical_spacing": self.vertical.internal_value(), "ends": self.ends.currentData()}
        if hasattr(self, "point"):
            out["point"] = [self.point[0].internal_value(), self.point[1].internal_value()]
        return out


class EndSpotBoltDialog(SupportDialog):
    """RF-13, RF-28: a spot bolt at one end."""

    def __init__(self, parent, support, units: Units, data: dict, edit: bool = False, apex: float | None = None,
                 shaft: bool = False):
        super().__init__(parent, tr("Edit End Spot Bolt") if edit else tr("Add End Spot Bolt"), units)
        self.end = QComboBox()
        names = {"near": tr("Roof") if shaft else tr("Near end"), "far": tr("Floor") if shaft else tr("Far end")}
        for key in ("near", "far"):
            self.end.addItem(names[key], key)
        self.end.setCurrentIndex(max(0, self.end.findData(data["end"])))
        self.form.addRow(tr("End"), self.end)
        self.prop = self.property_combo(support.bolt_properties, data["property"])
        self.form.addRow(tr("Bolt property"), self.prop)
        self.length = self.length_box(data["length"])
        self.form.addRow(tr("Bolt length"), self.length)
        self.orientation_rows(END_ORIENTATION_TEXTS, data["orientation"])
        if edit:
            self.point = self.point_row(tr("Point"), data["point"])
            self.repick_button(tr("Pick the point again"))
        self.apex_note(apex, "end")

    def values(self) -> dict:
        out = {"end": self.end.currentData(), "property": self.prop.currentData(),
               "length": self.length.internal_value(), "orientation": self.orientation_values()}
        if hasattr(self, "point"):
            out["point"] = [self.point[0].internal_value(), self.point[1].internal_value()]
        return out


class EndSupportDialog(SupportDialog):
    """RF-16: the shotcrete layers of the ends (a list of properties) and their pressure."""

    def __init__(self, parent, support, units: Units):
        super().__init__(parent, tr("End Shotcrete and Pressure"), units)
        self.support = support
        self.available = QListWidget()
        self.installed = QListWidget()
        for prop in support.shotcrete_properties:
            item = QListWidgetItem(swatch(prop.colour), prop.name)
            item.setData(256, prop.key)
            self.available.addItem(item)
        for key in support.end_shotcrete:
            self._install(key)
        add, remove = QPushButton(tr("Add")), QPushButton(tr("Remove"))
        add.setObjectName("add_layer")
        remove.setObjectName("remove_layer")
        add.clicked.connect(lambda: [self._install(i.data(256)) for i in self.available.selectedItems()])
        remove.clicked.connect(lambda: [self.installed.takeItem(self.installed.row(i))
                                        for i in self.installed.selectedItems()])
        self.available.itemDoubleClicked.connect(lambda i: self._install(i.data(256)))
        self.installed.itemDoubleClicked.connect(lambda i: self.installed.takeItem(self.installed.row(i)))
        lists = QHBoxLayout()
        left, middle, right = QVBoxLayout(), QVBoxLayout(), QVBoxLayout()
        left.addWidget(QLabel(tr("Shotcrete properties")))
        left.addWidget(self.available)
        middle.addStretch(1)
        middle.addWidget(add)
        middle.addWidget(remove)
        middle.addStretch(1)
        right.addWidget(QLabel(tr("Layers on the ends")))
        right.addWidget(self.installed)
        for column in (left, middle, right):
            lists.addLayout(column)
        holder = QWidget()
        holder.setLayout(lists)
        self.form.addRow(holder)
        pressure = support.end_pressure
        self.applied = QCheckBox(tr("Apply a pressure on the ends"))
        self.applied.setChecked(pressure.applied)
        self.form.addRow(self.applied)
        self.magnitude = self.value_box(units, pressure.magnitude, Quantity.STRESS, minimum=0.0,
                                        include_minimum=False)
        self.form.addRow(tr("Pressure"), self.magnitude)
        self.active = QCheckBox(tr("Active (else passive)"))
        self.active.setChecked(pressure.active)
        self.form.addRow(self.active)
        self.applied.toggled.connect(self._applied_changed)
        self._applied_changed()

    def _install(self, key: str) -> None:
        prop = self.support.shotcrete(key)
        item = QListWidgetItem(swatch(prop.colour), prop.name)
        item.setData(256, key)
        self.installed.addItem(item)

    def _applied_changed(self, *_args) -> None:
        self.magnitude.setEnabled(self.applied.isChecked())
        self.active.setEnabled(self.applied.isChecked())
        self.gate()

    def values(self) -> dict:
        return {"shotcrete": [self.installed.item(i).data(256) for i in range(self.installed.count())],
                "pressure": {"applied": self.applied.isChecked(), "magnitude": self.magnitude.internal_value(),
                             "active": self.active.isChecked()}}


# ------------------------------------------------------------ the properties (RF-31)


def to_editor(prop: BoltProperty) -> EditorBolt:
    """A bolt property of the model as the common editor takes it (always passive, decision 17)."""

    parameters = {kind: tuple(math.inf if v is None else float(v) for v in row)
                  for kind, row in zip(BoltType, prop.parameters)}
    method = prop.method if prop.method != EfficiencyMethod.NONE else EfficiencyMethod.COSINE
    return EditorBolt(prop.key, prop.name, prop.colour, prop.kind, parameters, tuple(prop.table), False,
                      prop.use_efficiency, method, prop.use_shear)


def from_editor(prop: EditorBolt) -> dict:
    """A property of the common editor as the API writes it."""

    from ogr_infrablock.core.support.model import write_bolt_property

    parameters = tuple(tuple(None if (i == 4 and math.isinf(v)) else float(v) for i, v in
                             enumerate(prop.parameters[kind])) for kind in BoltType)
    method = prop.efficiency if prop.efficiency != EfficiencyMethod.NONE else EfficiencyMethod.COSINE
    value = BoltProperty(prop.key, prop.name, prop.colour, BoltType(prop.kind), parameters,
                         tuple(tuple(map(float, row)) for row in prop.table), bool(prop.use_efficiency), method,
                         bool(prop.use_shear))
    return write_bolt_property(value)


def bolt_properties_dialog(parent, support, units: Units) -> BoltPropertiesDialog:
    """RF-31: the common editor of bolt properties (C-016b), with the properties in use marked and its choice of
    active or passive hidden (decision 17)."""

    dialog = BoltPropertiesDialog([to_editor(p) for p in support.bolt_properties], parent, units=units,
                                  used=support.used_bolts())
    hold_editor(dialog)  # spec 001, decision 53 (R01-27, RF-3): «Grouted dowel» widened it 23 px
    editor = dialog.editor
    # the choice of active or passive of the slopes: hidden, the bolts of a tunnel are passive (decision 17)
    for widget in (getattr(editor, "application", None), getattr(editor, "_application_label", None)):
        if widget is not None:
            widget.setVisible(False)
    return dialog


class ShotcretePropertiesDialog(QDialog):
    """RF-31: the shotcrete properties: a list with a name and a colour each, the common editor of the shotcrete
    (thickness, shear strength, unit weight and the estimate from the compressive strength) for the one chosen; one
    the support uses cannot be deleted (decision 15)."""

    def __init__(self, parent, support, units: Units) -> None:
        super().__init__(parent)
        self.setWindowTitle(tr("Shotcrete Properties"))
        self.units = units
        self.used = support.used_shotcrete()
        self.items = [dataclasses.replace(p) for p in support.shotcrete_properties]
        self.list = QListWidget()
        self.name = QLineEdit()
        # the colour of the layers of the property (B4: the palette of the views, the common button of OGR-CoreBlock)
        self.colour = ColourButton()
        self.colour.setObjectName("shotcrete_colour")
        self.editor = ShotcreteEditor(units=units)
        add, delete = QPushButton(tr("Add")), QPushButton(tr("Delete"))
        add.setObjectName("add_shotcrete")
        delete.setObjectName("delete_shotcrete")
        self.delete_button = delete
        self.reason = QLabel()
        self.reason.setWordWrap(True)
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        left = QVBoxLayout()
        left.addWidget(self.list)
        row = QHBoxLayout()
        row.addWidget(add)
        row.addWidget(delete)
        left.addLayout(row)
        right = QVBoxLayout()
        right.addWidget(QLabel(tr("Name")))
        name_row = QHBoxLayout()
        name_row.addWidget(self.name, 1)
        name_row.addWidget(self.colour)
        right.addLayout(name_row)
        right.addWidget(self.editor)
        right.addWidget(self.reason)
        # spec 001, decision 53 (R01-27, RF-3): the list and the editor in a body that scrolls instead of growing the
        # dialog (an empty number widened it 2 px)
        self.body = QWidget()
        self.body.setObjectName("shotcrete_body")
        body = QHBoxLayout(self.body)
        body.setContentsMargins(0, 0, 0, 0)
        body.addLayout(left)
        body.addLayout(right, 1)
        layout = QVBoxLayout(self)
        layout.addWidget(self.body, 1)
        layout.addWidget(self.buttons)
        self.scroll = hold_buttons(self, self.body, QSize(0, 0))
        self._current = -1
        self.list.currentRowChanged.connect(self._chosen)
        add.clicked.connect(self.add)
        delete.clicked.connect(self.delete)
        self._fill()
        self.list.setCurrentRow(0)

    def _fill(self) -> None:
        self.list.blockSignals(True)
        self.list.clear()
        for prop in self.items:
            self.list.addItem(QListWidgetItem(swatch(prop.colour), prop.name))
        self.list.blockSignals(False)

    def _store(self) -> None:
        if 0 <= self._current < len(self.items):
            values = self.editor.values()
            self.items[self._current] = dataclasses.replace(
                self.items[self._current], name=self.name.text().strip() or self.items[self._current].name,
                colour=self.colour.colour(), thickness=values.thickness, strength=values.strength, unit_weight=values.unit_weight)

    def _chosen(self, row: int) -> None:
        self._store()
        self._current = row
        if 0 <= row < len(self.items):
            prop = self.items[row]
            self.name.setText(prop.name)
            self.colour.set_colour(prop.colour)
            self.editor.set_value(Shotcrete(prop.thickness, prop.strength, prop.unit_weight))
            used = prop.key in self.used
            self.delete_button.setEnabled(not used and len(self.items) > 1)
            self.reason.setText(tr("Used by the support installed: it cannot be deleted") if used else "")

    def add(self) -> None:
        self._store()
        keys = {p.key for p in self.items}
        number = len(self.items) + 1
        while f"shotcrete{number}" in keys:
            number += 1
        colours = ("#c9a227", "#6b8e23", "#8b4513", "#4682b4", "#9932cc")
        self.items.append(ShotcreteProperty(f"shotcrete{number}", tr("Shotcrete Property {number}").format(
            number=number), colours[(number - 1) % len(colours)]))
        self._current = -1
        self._fill()
        self.list.setCurrentRow(len(self.items) - 1)

    def delete(self) -> None:
        row = self.list.currentRow()
        if 0 <= row < len(self.items) and self.items[row].key not in self.used and len(self.items) > 1:
            del self.items[row]
            self._current = -1
            self._fill()
            self.list.setCurrentRow(min(row, len(self.items) - 1))

    def values(self) -> list[dict]:
        from ogr_infrablock.core.support.model import write_shotcrete_property

        self._store()
        return [write_shotcrete_property(p) for p in self.items]
