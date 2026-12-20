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
from PySide6.QtWidgets import QComboBox, QFormLayout, QHBoxLayout, QLabel, QVBoxLayout, QWidget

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
        # spec 012, RF-5: the distribution of the persistence or the trace length, in a probabilistic analysis
        from ogr_infrablock.gui.distribution_button import DistributionButton

        self.distribution = DistributionButton(self.value.internal_value, Quantity.LENGTH, units, "Continuity")
        self.distribution.setObjectName("continuity_distribution")
        self.distribution.changed.connect(self._edited)
        self.probabilistic = False
        self.value_row = QWidget()
        value = QHBoxLayout(self.value_row)
        value.setContentsMargins(0, 0, 0, 0)
        value.addWidget(self.value, 1)
        value.addWidget(self.distribution)
        self.form = QFormLayout()
        self.form.addRow(tr("Continuity"), self.kind)
        self.form.addRow(tr("Value"), self.value_row)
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
        self.distribution.set_value(prop.distributions.get("continuity_value"))
        self._loading = False
        self._show()

    def values(self) -> dict:
        return {"type": self.kind.currentData(), "value": self.value.internal_value()}

    def store(self, prop):
        distributions = dict(prop.distributions)
        if self.distribution.value is not None:  # spec 012, RF-5
            distributions["continuity_value"] = self.distribution.value
        continuity = self.values()
        if self.value.invalid_reason():
            # spec 001, decision 50: a number out of range (OGR-CoreBlock v0.1.18) is not kept in the property, which
            # keeps its last valid one (the water page does the same)
            continuity["value"] = continuity_of(prop)["value"]
        return prop.replace(extra={**prop.extra, "continuity": continuity}, distributions=distributions)

    def set_probabilistic(self, probabilistic: bool) -> None:
        """Spec 012, RF-5: the button of the distribution of the value, in a probabilistic analysis."""

        self.probabilistic = bool(probabilistic)
        self._show()

    def invalid_reason(self) -> str:
        return self.value.invalid_reason() if self.kind.currentData() != INFINITE else ""

    def _edited(self, *_args) -> None:
        self._show()
        if not self._loading:
            self.changed.emit()

    def _show(self) -> None:
        kind = self.kind.currentData()
        self.form.setRowVisible(self.value_row, kind != INFINITE)
        self.distribution.setVisible(self.probabilistic)
        self.note.setText(tr(NOTES[kind]))
