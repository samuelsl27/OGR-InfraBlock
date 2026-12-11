# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The dialog «Display Options» (spec 011, RF-9, RF-19; decision 26).

The colour and the opacity of the excavation in 3D, the joint colours on the faces of the wedges, the joints that do
not form the wedges in the stereonet, its projection, the size of the bolts of the end support designer and the
grayscale of every view. Accepted, they change in one step «Display options» (``display_set``); «Defaults» makes them
those of the new projects or gives back those of the program (a preference of the user, as the default settings of
spec 001, RF-26). The dialog edits its own copy (``values``).
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QCheckBox,
    QColorDialog,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QMenu,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
)

from ogr_ui.i18n import tr

from ogr_infrablock.core.views.model import END_BOLT_SIZE, Display, write_display

#: the projections of the stereonet (OGR-CoreBlock 014), as its menu names them
PROJECTION_TEXTS = {"equal_angle": "Equal angle", "equal_area": "Equal area"}


class DisplayDialog(QDialog):
    """``values()`` gives what ``display_set`` takes; ``made_default`` and ``forgotten`` are the two «Defaults»."""

    def __init__(self, parent, display: Display, make_default, forget_default) -> None:
        super().__init__(parent)
        self.setWindowTitle(tr("Display Options"))
        self._colour = display.excavation_colour
        form = QFormLayout()
        self.colour = QPushButton()
        self.colour.setObjectName("excavation_colour")
        self.colour.clicked.connect(self._choose_colour)
        self.opacity = QSpinBox()
        self.opacity.setRange(0, 100)
        self.opacity.setSuffix(" %")
        self.opacity.setValue(round(display.excavation_opacity * 100))
        self.joint_colours = QCheckBox(tr("Show the joint colours on the faces of the wedges"))
        self.joint_colours.setChecked(display.joint_colours)
        self.unused = QCheckBox(tr("Show the joints that do not form the wedges"))
        self.unused.setChecked(display.unused_joints)
        self.projection = QComboBox()
        for key, text in PROJECTION_TEXTS.items():
            self.projection.addItem(tr(text), key)
        self.projection.setCurrentIndex(list(PROJECTION_TEXTS).index(display.projection))
        self.bolt_size = QSpinBox()
        self.bolt_size.setRange(*END_BOLT_SIZE)
        self.bolt_size.setSingleStep(10)
        self.bolt_size.setSuffix(" %")
        self.bolt_size.setValue(display.end_bolt_size)
        self.grayscale = QCheckBox(tr("Grayscale"))
        self.grayscale.setChecked(display.grayscale)
        form.addRow(tr("Excavation colour"), self.colour)
        form.addRow(tr("Excavation opacity"), self.opacity)
        form.addRow(self.joint_colours)
        form.addRow(self.unused)
        form.addRow(tr("Stereonet projection"), self.projection)
        form.addRow(tr("Bolt size in the end support designer"), self.bolt_size)
        form.addRow(self.grayscale)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        self.defaults = buttons.addButton(tr("Defaults"), QDialogButtonBox.ButtonRole.ResetRole)
        menu = QMenu(self.defaults)
        self.make_default = menu.addAction(tr("Make Current Settings the Default"))
        self.make_default.triggered.connect(lambda: make_default(write_display(self.display())))
        self.restore = menu.addAction(tr("Restore the Program's Defaults"))
        self.restore.triggered.connect(self._restore)
        self._forget = forget_default
        self.defaults.setMenu(menu)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)
        self._show_colour()

    def _show_colour(self) -> None:
        self.colour.setText(self._colour)
        self.colour.setStyleSheet(f"background-color: {self._colour};")

    def _choose_colour(self) -> None:
        dialog = QColorDialog(QColor(self._colour), self)
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.colorSelected.connect(self.set_colour)
        self.colour_dialog = dialog
        dialog.open()

    def set_colour(self, colour) -> None:
        self._colour = QColor(colour).name()
        self._show_colour()

    def _restore(self) -> None:
        """The options of the program in the dialog, and no default of the user any more."""

        self._forget()
        self.load(Display())

    def load(self, display: Display) -> None:
        self._colour = display.excavation_colour
        self._show_colour()
        self.opacity.setValue(round(display.excavation_opacity * 100))
        self.joint_colours.setChecked(display.joint_colours)
        self.unused.setChecked(display.unused_joints)
        self.projection.setCurrentIndex(list(PROJECTION_TEXTS).index(display.projection))
        self.bolt_size.setValue(display.end_bolt_size)
        self.grayscale.setChecked(display.grayscale)

    def display(self) -> Display:
        return Display(self._colour, self.opacity.value() / 100.0, self.joint_colours.isChecked(),
                       self.unused.isChecked(), self.projection.currentData(), self.bolt_size.value(),
                       self.grayscale.isChecked())

    def values(self) -> dict:
        """What ``display_set`` takes."""

        return write_display(self.display())
