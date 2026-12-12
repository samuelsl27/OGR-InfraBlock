# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The dialogs of the report and of the 3D DXF (spec 014, RF-4, RF-7, RF-12, RF-13; decisions 7 to 9, 12, 19, 20; plan,
«Diálogos»).

«Report Headings...»: a box per heading in its order, those the project does not use saying so; «Report Images...»:
a box per view of the selector, grey with its reason when it cannot be shown (B6); «Export 3D DXF...»: local or global
coordinates and what is exported, as the 3D views show it. The data of the table of the wedges are chosen with the
dialog of spec 005 (``wedge_info.FieldFilterDialog``, with «As in the Panel»). None of them is modal: the window opens
them and acts on «OK».
"""

from __future__ import annotations

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QLabel,
    QRadioButton,
    QVBoxLayout,
)

from ogr_ui.dialog_size import open_at_content_size
from ogr_ui.i18n import tr

from ogr_infrablock.api.report.content import TITLES


def _buttons(dialog: QDialog) -> QDialogButtonBox:
    buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
    buttons.button(QDialogButtonBox.StandardButton.Ok).setText(tr("OK"))
    buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(tr("Cancel"))
    buttons.accepted.connect(dialog.accept)
    buttons.rejected.connect(dialog.reject)
    dialog.ok = buttons.button(QDialogButtonBox.StandardButton.Ok)
    return buttons


class HeadingsDialog(QDialog):
    """RF-4: the headings of the report; ``chosen()`` once accepted. ``unused``: those the project does not use
    (decision 8), said beside their box."""

    def __init__(self, window, headings, chosen, unused) -> None:
        super().__init__(window)
        self.setWindowTitle(tr("Report Headings"))
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(tr("The headings of the report:")))
        self.boxes: dict[str, QCheckBox] = {}
        for key in headings:
            text = tr(TITLES[key])
            if key in unused:
                text = tr("{heading} (not used by this project)").format(heading=text)
            box = QCheckBox(text)
            box.setObjectName(f"heading_{key}")
            box.setChecked(key in chosen)
            box.toggled.connect(lambda _on: self._check())
            self.boxes[key] = box
            layout.addWidget(box)
        layout.addWidget(_buttons(self))
        self._check()
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        open_at_content_size(self, QSize(360, 420))

    def _check(self) -> None:
        some = any(b.isChecked() for b in self.boxes.values())
        self.ok.setEnabled(some)
        self.ok.setToolTip("" if some else tr("Choose one heading at least"))

    def chosen(self) -> list[str]:
        return [key for key, box in self.boxes.items() if box.isChecked()]


class ImagesDialog(QDialog):
    """RF-7: the views whose images the report takes; ``reasons``, why a view cannot be shown now (grey, B6): it can
    still be chosen for when it can."""

    def __init__(self, window, views, chosen, reasons) -> None:
        super().__init__(window)
        self.setWindowTitle(tr("Report Images"))
        layout = QVBoxLayout(self)
        note = QLabel(tr("The report takes an image of each view chosen when it is saved, printed or copied, at the "
                         "size of the view in the window:"))
        note.setWordWrap(True)
        layout.addWidget(note)
        self.boxes: dict[str, QCheckBox] = {}
        for key, text in views:
            box = QCheckBox(tr(text))
            box.setObjectName(f"image_{key}")
            box.setChecked(key in chosen)
            reason = reasons.get(key, "")
            if reason:
                box.setToolTip(reason)
                box.setText(tr("{view} — {reason}").format(view=tr(text), reason=reason))
            self.boxes[key] = box
            layout.addWidget(box)
        layout.addWidget(_buttons(self))
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        open_at_content_size(self, QSize(420, 420))

    def chosen(self) -> list[str]:
        return [key for key, box in self.boxes.items() if box.isChecked()]


class Dxf3dDialog(QDialog):
    """RF-12, RF-13: local or global coordinates; ``what`` says what is exported (the visibility of the views)."""

    def __init__(self, window, what: str) -> None:
        super().__init__(window)
        self.setWindowTitle(tr("Export 3D DXF"))
        layout = QVBoxLayout(self)
        self.local = QRadioButton(tr("Local coordinates: the section in the plane XY, the axis along Z"))
        self.local.setObjectName("dxf_local")
        self.world = QRadioButton(tr("Global coordinates: East, North and elevation"))
        self.world.setObjectName("dxf_global")
        self.local.setChecked(True)
        layout.addWidget(self.local)
        layout.addWidget(self.world)
        label = QLabel(what)
        label.setWordWrap(True)
        label.setObjectName("dxf_what")
        layout.addWidget(label)
        layout.addWidget(_buttons(self))
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        open_at_content_size(self, QSize(420, 200))

    def coordinates(self) -> str:
        return "local" if self.local.isChecked() else "global"
