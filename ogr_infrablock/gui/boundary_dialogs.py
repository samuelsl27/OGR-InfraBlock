# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""«End Truncation Planes...» and «End Ground Plane...» (spec 006, RF-14, RF-17; plan, «Planos»).

Two small forms: a box to turn each plane on and its distance from the face into the rock, in the length unit
of the project (B12), 0 or more. The distance of a plane that is off stays, grey, and is kept. Opened with
``open()``; the window puts the values through the API in one step.
"""

from __future__ import annotations

from PySide6.QtWidgets import QCheckBox, QLabel

from ogr_coreblock.ui.editors import Units
from ogr_ui.i18n import tr

from ogr_infrablock.gui.section_dialogs import FormDialog


class _PlaneDialog(FormDialog):
    def _plane(self, label: str, plane, units: Units):
        box = QCheckBox(label)
        box.setChecked(plane.on)
        distance = self.value_box(units, plane.distance, minimum=0.0, include_minimum=True)
        distance.setEnabled(plane.on)
        box.toggled.connect(distance.setEnabled)
        box.toggled.connect(self.gate)
        self.form.addRow(box)
        self.form.addRow(tr("Distance from the face"), distance)
        return box, distance


class EndPlanesDialog(_PlaneDialog):
    """RF-14: the truncation plane of the near end and that of the far end."""

    def __init__(self, parent, boundaries, units: Units) -> None:
        super().__init__(parent, tr("End Truncation Planes"))
        note = QLabel(tr("A plane parallel to the section, at a distance from the face into the rock, truncates the "
                         "end wedge; bolts may go through it."))
        note.setWordWrap(True)
        self.form.addRow(note)
        self.near, self.near_distance = self._plane(tr("Near end truncation"), boundaries.near_end, units)
        self.far, self.far_distance = self._plane(tr("Far end truncation"), boundaries.far_end, units)

    def values(self) -> dict:
        return {"near": self.near.isChecked(), "near_distance": self.near_distance.internal_value(),
                "far": self.far.isChecked(), "far_distance": self.far_distance.internal_value()}


class GroundPlaneDialog(_PlaneDialog):
    """RF-17: the ground as a plane above the roof face of a vertical shaft."""

    def __init__(self, parent, boundaries, units: Units) -> None:
        super().__init__(parent, tr("End Ground Plane"))
        note = QLabel(tr("The ground as a plane parallel to the section, at a distance above the roof face of the "
                         "shaft: it truncates the roof wedge, and the support of the face does not go through it."))
        note.setWordWrap(True)
        self.form.addRow(note)
        self.on, self.distance = self._plane(tr("Ground plane at the roof end"), boundaries.ground_plane, units)

    def values(self) -> dict:
        return {"on": self.on.isChecked(), "distance": self.distance.internal_value()}
