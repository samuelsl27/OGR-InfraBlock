# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The page «Joint Structure» of the editor of joint properties of «Input Data» (spec 010, RF-1; plan, «Página
"Joint Structure"»).

A page of the common editor of OGR-CoreBlock (``JointPropertiesEditor.add_page``), as the water of spec 007: the
continuity of the property shown —infinite, a persistence or a trace length— and its value in the length unit of the
project, hidden while it is infinite (the value is kept). What is edited goes to the ``extra["continuity"]`` of the
property, as the API writes it.
"""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QComboBox, QFormLayout, QLabel, QVBoxLayout, QWidget

from ogr_coreblock.ui.editors import Units, ValueBox
from ogr_coreblock.units import Quantity
from ogr_ui.i18n import tr

from ogr_infrablock.core.joints.model import CONTINUITIES, CONTINUITY_TEXTS, INFINITE, Continuity, write_continuity


def continuity_of(prop) -> dict:
    """The continuity of a property of the editor, as the API writes it (infinite when it has none yet)."""

    return dict(prop.extra.get("continuity") or write_continuity(Continuity()))


#: what each continuity limits, under the value (English texts of ``tr()``)
NOTES = {INFINITE: "The joint is infinitely long: the wedges are the largest the excavation allows",
         "persistence": "No face of this joint on a wedge is longer than this in any direction",
         "trace_length": "The trace of this joint along the excavation is not longer than this"}


class ContinuityPage(QWidget):
    changed = Signal()

    def __init__(self, units: Units, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("continuity_page")
        self._loading = False
        self.kind = QComboBox()
        self.kind.setObjectName("continuity_type")
        for key in CONTINUITIES:
            self.kind.addItem(tr(CONTINUITY_TEXTS[key]), key)
        self.value = ValueBox(quantity=Quantity.LENGTH, units=units, minimum=0.0, include_minimum=False)
        self.value.setObjectName("continuity_value")
        self.note = QLabel()
        self.note.setWordWrap(True)
        self.form = QFormLayout()
        self.form.addRow(tr("Continuity"), self.kind)
        self.form.addRow(tr("Value"), self.value)
        layout = QVBoxLayout(self)
        layout.addLayout(self.form)
        layout.addWidget(self.note)
        layout.addStretch(1)
        self.kind.currentIndexChanged.connect(self._edited)
        self.value.valueChanged.connect(self._edited)
        self._show()

    def title(self) -> str:
        return tr("Joint Structure")

    def load(self, prop) -> None:
        self._loading = True
        continuity = continuity_of(prop)
        self.kind.setCurrentIndex(max(self.kind.findData(continuity["type"]), 0))
        self.value.set_internal(float(continuity["value"]))
        self._loading = False
        self._show()

    def values(self) -> dict:
        return {"type": self.kind.currentData(), "value": self.value.internal_value()}

    def store(self, prop):
        return prop.replace(extra={**prop.extra, "continuity": self.values()})

    def invalid_reason(self) -> str:
        return self.value.invalid_reason() if self.kind.currentData() != INFINITE else ""

    def _edited(self, *_args) -> None:
        self._show()
        if not self._loading:
            self.changed.emit()

    def _show(self) -> None:
        kind = self.kind.currentData()
        self.form.setRowVisible(self.value, kind != INFINITE)
        self.note.setText(tr(NOTES[kind]))
