# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The dialog «Scale Wedges» (spec 010, RF-3 to RF-5, RF-9 to RF-11; plan, «Diálogo "Scale Wedges"»).

Not modal: «Apply» recomputes without closing it (RF-11). For each parameter a box, its current value and the limit:
the trace length and the persistence of each joint of the combination and the volume, the weight, the excavation
face area, the apex height and the out-of-plane length, every value in the units of the project (B12). The limits
are those of all the wedges or of the wedge chosen in «Wedge to Scale»; what is edited is kept for each while the
dialog is open, and «Apply» sends them all in one step. A box not ticked keeps its value (decision 13); ticking one
with no value takes the current value. The current values are those of the wedge as computed, or with «All Wedges»
the largest of the wedges and which has it (RF-5). The out-of-plane length of an end wedge is grey with its reason
(B6). «Maximize» unticks every limit, in one step that undoes (RF-9, B9).
"""

from __future__ import annotations

import math

from PySide6.QtCore import QSize, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
)

from ogr_coreblock.ui.editors import Units, ValueBox
from ogr_coreblock.units import Quantity
from ogr_ui.dialog_size import open_at_content_size
from ogr_ui.i18n import tr
from ogr_ui.themes import theme_color

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.core.wedges.options import BLOCK_MEASURES, JOINT_MEASURES
from ogr_infrablock.gui.joint_values import orientation_text
from ogr_infrablock.gui.wedge_colours import wedge_colour
from ogr_infrablock.gui.wedges_panel import swatch

#: the rows of the third group: key, English text, quantity
BLOCK_ROWS = (("volume", "Volume", Quantity.VOLUME), ("weight", "Weight", Quantity.FORCE),
              ("exposed_area", "Face Area", Quantity.AREA), ("apex_height", "Apex Height", Quantity.LENGTH),
              ("z_length", "Out of Plane Length", Quantity.LENGTH))
#: the titles of the two groups of the joints
GROUP_TITLES = {"trace": "Trace Lengths", "persistence": "Maximum Persistence"}
_QUANTITY_KEYS = {Quantity.VOLUME: "volume", Quantity.FORCE: "force", Quantity.AREA: "area", Quantity.LENGTH: "length"}


def _blank() -> dict:
    off = {"on": False, "value": None}
    return {"trace": [dict(off) for _ in range(3)], "persistence": [dict(off) for _ in range(3)],
            **{key: dict(off) for key in BLOCK_MEASURES}}


class _Row:
    """A limit: its box, its current value and its value."""

    def __init__(self, text: str, quantity: Quantity, units: Units) -> None:
        self.box = QCheckBox(text)
        self.current = QLabel()
        self.value = ValueBox(quantity=quantity, units=units, minimum=0.0)
        self.quantity = quantity
        self.current_value: float | None = None
        #: decision 33 (R01-11, RF-9): the current value shown in a limit with no value of its own (None: it has one)
        self.proposed: float | None = None
        self.box.toggled.connect(self._ticked)

    def _usable_current(self) -> float | None:
        value = self.current_value
        if value is None or (isinstance(value, float) and math.isnan(value)) or value <= 0.0:
            return None
        return float(value)

    def _ticked(self, on: bool) -> None:
        if on and self.value.internal_value() <= 0.0 and self._usable_current() is not None:
            self.value.set_internal(self._usable_current())
        self.value.setEnabled(on and self.box.isEnabled())
        self.value.setToolTip("" if self.value.isEnabled() else tr("Tick the box to give this limit"))

    def load(self, limit: dict) -> None:
        """The limit ``limit``; spec 010, decision 33 (R01-11, RF-9): one with no value of its own shows the current
        value (grey while not ticked), which ticking keeps; it showed 0 before."""

        self.box.setChecked(bool(limit.get("on")) and self.box.isEnabled())
        value = limit.get("value")
        if value is None:
            self.proposed = self._usable_current()
            self.value.set_internal(self.proposed if self.proposed is not None else 0.0)
        else:
            self.proposed = None
            self.value.set_internal(float(value))
        self._ticked(self.box.isChecked())

    def limit(self) -> dict:
        value = self.value.internal_value()
        given = value if value > 0.0 else None
        if not self.box.isChecked() and self.proposed is not None and given == self.proposed:
            given = None  # decision 33: the current value shown is no value of its own
        return {"on": self.box.isChecked() and given is not None, "value": given}

    def show_current(self, value: float | None, units: str, wedge: int | None = None) -> None:
        self.current_value = value
        if value is None or (isinstance(value, float) and math.isnan(value)):
            self.current.setText("—")
            return
        text = unit_systems.write(value, _QUANTITY_KEYS[self.quantity], units)
        self.current.setText(text if wedge is None else f"{text}  [{wedge}]")


class ScaleWedgesDialog(QDialog):
    """``data`` is what ``scaling_get`` gives; ``joints`` the numbers, dips and dip directions of the three joints
    of the combination; ``target`` the wedge chosen at first (None: all). ``applied(targets)`` and ``maximized()``
    ask the window to change the project."""

    applied = Signal(dict)
    maximized = Signal()

    def __init__(self, parent, data: dict, units: Units, joints, target: int | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("scale_wedges_dialog")
        self.setWindowTitle(tr("Scale Wedges"))
        self.units = units
        self.units_key = data["units"]
        self._edited: dict = {}
        self._target = "all"
        self._loading = False
        layout = QVBoxLayout(self)
        self.rows: dict = {}
        for key, title in GROUP_TITLES.items():
            group = QGroupBox(tr(title))
            grid = self._grid(group)
            for k, (number, dip, direction) in enumerate(joints):
                text = tr("Joint {number}: {orientation}").format(number=number,
                                                                    orientation=orientation_text(dip, direction))
                self._add(grid, k + 1, (key, k), text, Quantity.LENGTH)
            layout.addWidget(group)
        group = QGroupBox(tr("Wedge Data"))
        grid = self._grid(group)
        for row, (key, text, quantity) in enumerate(BLOCK_ROWS, start=1):
            self._add(grid, row, key, tr(text), quantity)
        layout.addWidget(group)
        chooser = QHBoxLayout()
        chooser.addWidget(QLabel(tr("Wedge to Scale")))
        self.target = QComboBox()
        self.target.setObjectName("scale_target")
        self.target.addItem(tr("All Wedges"), "all")
        for wedge in data["wedges"]:
            self.target.addItem(swatch(wedge_colour(wedge["number"])), f"{wedge['number']} {tr(wedge['name'])}",
                                wedge["number"])
        chooser.addWidget(self.target, 1)
        layout.addLayout(chooser)
        self.reason = QLabel()
        self.reason.setWordWrap(True)
        self.reason.setStyleSheet(f"color: {theme_color('error')};")
        self.reason.setVisible(False)
        layout.addWidget(self.reason)
        buttons = QHBoxLayout()
        self.maximize_button = QPushButton(tr("Maximize"))
        self.maximize_button.setToolTip(tr("Untick every limit of every wedge: the wedges are the largest again "
                                           "(the continuity of the joints and the tunnel length stay)"))
        self.apply_button = QPushButton(tr("Apply"))
        self.ok_button = QPushButton(tr("OK"))
        self.cancel_button = QPushButton(tr("Cancel"))
        self.ok_button.setDefault(True)
        buttons.addWidget(self.maximize_button)
        buttons.addStretch(1)
        for button in (self.apply_button, self.ok_button, self.cancel_button):
            buttons.addWidget(button)
        layout.addLayout(buttons)
        self.maximize_button.clicked.connect(self._maximize)
        self.apply_button.clicked.connect(self.apply)
        self.ok_button.clicked.connect(self._ok)
        self.cancel_button.clicked.connect(self.reject)
        self.target.currentIndexChanged.connect(self._target_changed)
        for row in self.rows.values():
            row.box.toggled.connect(self.gate)
            row.value.reason_changed.connect(self.gate)
        self.update_data(data)
        if target is not None:
            self.choose(target)
        open_at_content_size(self, QSize(520, 560))

    # -------------------------------------------------------- building

    def _grid(self, group: QGroupBox) -> QGridLayout:
        grid = QGridLayout(group)
        grid.addWidget(QLabel(tr("Current Values")), 0, 1)
        grid.addWidget(QLabel(tr("Scaling Values")), 0, 2)
        grid.setColumnStretch(0, 1)
        return grid

    def _add(self, grid: QGridLayout, row: int, key, text: str, quantity: Quantity) -> None:
        item = _Row(text, quantity, self.units)
        name = key if isinstance(key, str) else f"{key[0]}_{key[1] + 1}"
        item.box.setObjectName(f"scale_{name}")
        item.value.setObjectName(f"scale_value_{name}")
        self.rows[key] = item
        grid.addWidget(item.box, row, 0)
        grid.addWidget(item.current, row, 1)
        grid.addWidget(item.value, row, 2)

    # -------------------------------------------------------- what it shows

    def update_data(self, data: dict) -> None:
        """The limits and the current values of ``data`` (``scaling_get``): after «Apply» the window gives them
        again; what was edited and not applied is lost only for the targets applied."""

        self.data = data
        self._show()

    def choose(self, target) -> None:
        """Show the limits of ``target`` («all» or a wedge number) (RF-10)."""

        index = self.target.findData(target)
        if index >= 0:
            self.target.setCurrentIndex(index)

    def _limits_of(self, target) -> dict:
        if target in self._edited:
            return self._edited[target]
        scaling = self.data["scaling"]
        if target == "all":
            return scaling["all"]
        return scaling["wedges"].get(str(target)) or _blank()

    def _target_changed(self, *_args) -> None:
        if not self._loading:
            self._edited[self._target] = self._read()
        self._target = self.target.currentData()
        self._show()

    def _show(self) -> None:
        self._loading = True
        target = self.target.currentData()
        self._target = target
        limits = self._limits_of(target)
        current = self.data["current"]
        is_end = target != "all" and any(w["number"] == target and w["kind"] == "end" for w in self.data["wedges"])
        z = self.rows["z_length"]
        z.box.setEnabled(not is_end)
        z.box.setToolTip(tr("An end wedge has no length along the axis of the tunnel") if is_end else "")
        for key in JOINT_MEASURES:
            for k in range(3):
                row = self.rows[(key, k)]
                if target == "all":
                    best = current["all"][key][k]
                    row.show_current(None if best is None else best["value"], self.units_key,
                                     None if best is None else best["wedge"])
                else:
                    row.show_current((current["wedges"].get(str(target)) or {}).get(key, [None] * 3)[k],
                                     self.units_key)
                row.load(limits[key][k])
        for key in BLOCK_MEASURES:
            row = self.rows[key]
            if target == "all":
                best = current["all"][key]
                row.show_current(None if best is None else best["value"], self.units_key,
                                 None if best is None else best["wedge"])
            else:
                row.show_current((current["wedges"].get(str(target)) or {}).get(key), self.units_key)
            row.load(limits[key])
        self._loading = False
        self.gate()

    def _read(self) -> dict:
        return {"trace": [self.rows[("trace", k)].limit() for k in range(3)],
                "persistence": [self.rows[("persistence", k)].limit() for k in range(3)],
                **{key: self.rows[key].limit() for key in BLOCK_MEASURES}}

    def invalid_reason(self) -> str:
        for row in self.rows.values():
            if row.box.isChecked() and row.value.invalid_reason():
                return f"{row.box.text()}: {row.value.invalid_reason()}"
            if row.box.isChecked() and row.value.internal_value() <= 0.0:
                return tr("{what}: give a value greater than 0").format(what=row.box.text())
        return ""

    def gate(self, *_args) -> None:
        reason = self.invalid_reason()
        self.reason.setText(reason)
        self.reason.setVisible(bool(reason))
        for button in (self.apply_button, self.ok_button):
            button.setEnabled(not reason)
            button.setToolTip(reason)

    # -------------------------------------------------------- the buttons

    def targets(self) -> dict:
        """What «Apply» sends: the limits of every target edited, the one shown included."""

        edited = dict(self._edited)
        edited[self.target.currentData()] = self._read()
        return {("all" if key == "all" else str(key)): value for key, value in edited.items()}

    def apply(self) -> None:
        """RF-11: the limits to the project, the dialog open."""

        if self.invalid_reason():
            return
        targets = self.targets()
        self._edited = {}
        self.applied.emit(targets)

    def _ok(self) -> None:
        self.apply()
        if not self.invalid_reason():
            self.accept()

    def _maximize(self) -> None:
        """RF-9: every limit unticked (in one step that undoes)."""

        self._edited = {}
        self.maximized.emit()
