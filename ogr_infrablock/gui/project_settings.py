# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""«Analysis > Project Settings...» (spec 001, RF-23 to RF-27; plan, «Ajustes del proyecto»).

A tree of pages on the left and the page on the right. Each spec adds its page to :data:`PAGES`;
spec 001 brings «Units» and «Analysis». A page with no field is not shown (with no analysis
registered, «Analysis» has none). The dialog edits a copy: accepting makes one step of the history,
«Project settings» (RF-18).
"""

from __future__ import annotations

from typing import Callable

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QMenu,
    QPushButton,
    QStackedWidget,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from ogr_coreblock.design import STANDARDS, DesignStandard
from ogr_coreblock.ui.editors import DesignStandardEditor, Units, ValueBox
from ogr_coreblock.units import Quantity
from ogr_ui.dialog_size import open_at_content_size
from ogr_ui.i18n import tr
from ogr_ui.themes import theme_color
from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.core.messages import say
from ogr_infrablock.core.project.compute import ANALYSES


class UnitsPage(QWidget):
    """The six systems of OGR-CoreBlock 012, and the units they give (RF-23, RF-25)."""

    title = "Units"

    def __init__(self, settings: dict) -> None:
        super().__init__()
        layout = QFormLayout(self)
        self.system = QComboBox()
        for key in unit_systems.UNIT_KEYS:
            self.system.addItem(tr(unit_systems.label(key)), key)
        self.system.currentIndexChanged.connect(self._show_units)
        layout.addRow(tr("Units"), self.system)
        self.units = QLabel()
        self.units.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addRow(tr("Resulting units"), self.units)
        self.set_values(settings)

    def _show_units(self) -> None:
        listed = unit_systems.unit_list(self.system.currentData())
        self.units.setText("\n".join(tr("{quantity}: {unit}").format(quantity=tr(name), unit=symbol)
                                     for name, symbol in listed))

    def set_values(self, settings: dict) -> None:
        self.system.setCurrentIndex(self.system.findData(settings["units"]))
        self._show_units()

    def values(self) -> dict:
        return {"units": self.system.currentData()}

    def problem(self) -> str:
        return ""


class AnalysisPage(QWidget):
    """One box per registered analysis (RF-23, RF-24, RF-27); specs 005, 008 and 012 add theirs."""

    title = "Analysis"

    def __init__(self, settings: dict) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(tr("Analyses to compute:")))
        self.boxes: dict[str, QCheckBox] = {}
        for key, analysis in ANALYSES.items():
            box = QCheckBox(tr(analysis.name))
            self.boxes[key] = box
            layout.addWidget(box)
        self.warning = QLabel()
        self.warning.setWordWrap(True)
        self.warning.setStyleSheet("color: #c0392b")
        layout.addWidget(self.warning)
        layout.addStretch(1)
        self.set_values(settings)

    def has_fields(self) -> bool:
        return bool(self.boxes)

    def set_values(self, settings: dict) -> None:
        for key, box in self.boxes.items():
            box.setChecked(settings["analyses"].get(key, True))

    def values(self) -> dict:
        return {"analyses": {key: box.isChecked() for key, box in self.boxes.items()}}

    def problem(self) -> str:
        if self.boxes and not any(box.isChecked() for box in self.boxes.values()):
            return say("settings.no_analysis", path=tr("Analyses")).render(tr)
        return ""


#: spec 003, RF-7: the modes of analysis, by their key
MODE_TEXTS = {"tunnel": "Tunnel", "shaft": "Vertical Shaft"}


class ExcavationPage(QWidget):
    """Spec 003, RF-7, RF-14: tunnel or vertical shaft, and whether the end wedges are computed."""

    title = "Excavation"
    changed = Signal()

    def __init__(self, settings: dict) -> None:
        super().__init__()
        layout = QFormLayout(self)
        self.mode = QComboBox()
        for key, text in MODE_TEXTS.items():
            self.mode.addItem(tr(text), key)
        layout.addRow(tr("Analysis mode"), self.mode)
        self.end_wedges = QCheckBox(tr("Compute end wedges"))
        layout.addRow(self.end_wedges)
        self.set_values(settings)

    def set_values(self, settings: dict) -> None:
        self.mode.setCurrentIndex(self.mode.findData(settings["mode"]))
        self.end_wedges.setChecked(settings["end_wedges"])

    def values(self) -> dict:
        return {"mode": self.mode.currentData(), "end_wedges": self.end_wedges.isChecked()}

    def problem(self) -> str:
        return ""


class DesignPage(QWidget):
    """Spec 003, RF-16, RF-23, RF-24: the design factor of safety and the design standard, with the
    editor of OGR-CoreBlock (spec 016c), which says that with a standard the factor of safety is an
    over-design factor."""

    title = "Design"
    changed = Signal()

    def __init__(self, settings: dict) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        form = QFormLayout()
        self.design_fs = ValueBox(units=Units(), quantity=Quantity.SAFETY_FACTOR, minimum=0.0, include_minimum=False)
        self.design_fs.reason_changed.connect(lambda *_: self.changed.emit())
        form.addRow(tr("Design factor of safety"), self.design_fs)
        layout.addLayout(form)
        mine = tuple(DesignStandard(s["name"], tuple(s["factors"])) for s in settings["standards"])
        self.editor = DesignStandardEditor(mine, settings["design_standard"]["name"])
        self.editor.changed.connect(self.changed.emit)
        # the long names of the standards would make «Start from» wider than the screen of the guide (1366)
        self.editor.base_combo.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.editor.base_combo.setMinimumContentsLength(18)
        layout.addWidget(self.editor, 1)
        self.warning = QLabel()
        self.warning.setWordWrap(True)
        self.warning.setStyleSheet(f"color: {theme_color('error')};")
        layout.addWidget(self.warning)
        self.set_values(settings)

    def set_values(self, settings: dict) -> None:
        self.design_fs.set_internal(settings["design_fs"])
        name = settings["design_standard"]["name"]
        names = [s.name for s in list(STANDARDS.values()) + list(self.editor.values().standards)]
        if name in names:
            self.editor.list.setCurrentRow(names.index(name))

    def values(self) -> dict:
        choice = self.editor.values()
        return {"design_fs": self.design_fs.internal_value(), "design_standard": choice.selected.name,
                "standards": [{"name": s.name, "factors": list(s.factors)} for s in choice.standards]}

    def problem(self) -> str:
        return self.design_fs.invalid_reason() or self.editor.invalid_reason()


#: the pages of the dialog, in order; each spec adds its own (spec 003: «Excavation» and «Design»)
PAGES: list[Callable[[dict], QWidget]] = [UnitsPage, AnalysisPage, ExcavationPage, DesignPage]
#: the factory settings «Restore original program defaults» puts back (RF-26; spec 003, RF-7, RF-14,
#: RF-16, RF-23: a tunnel, end wedges computed, design FS 1 and no standard; the user's standards stay)
FACTORY = {"units": unit_systems.DEFAULT_UNITS, "mode": "tunnel", "end_wedges": True, "design_fs": 1.0,
           "design_standard": {"name": "none"}}


class ProjectSettingsDialog(QDialog):
    """``settings`` is what ``settings_get`` gives. ``on_defaults(values)`` stores the user's
    defaults and ``on_forget()`` forgets them (the window passes them; RF-26)."""

    def __init__(self, parent, settings: dict, on_defaults: Callable[[dict], None],
                 on_forget: Callable[[], None]) -> None:
        super().__init__(parent)
        self.setWindowTitle(tr("Project Settings"))
        self._on_defaults, self._on_forget = on_defaults, on_forget
        self.pages: list[QWidget] = []
        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.stack = QStackedWidget()
        for make in PAGES:
            page = make(settings)
            if hasattr(page, "has_fields") and not page.has_fields():
                page.deleteLater()
                continue
            self.pages.append(page)
            self.stack.addWidget(page)
            QTreeWidgetItem(self.tree, [tr(page.title)])
            for box in getattr(page, "boxes", {}).values():
                box.toggled.connect(self._check)
            if hasattr(page, "changed"):
                page.changed.connect(self._check)
        self.tree.currentItemChanged.connect(lambda *_: self.stack.setCurrentIndex(
            self.tree.indexOfTopLevelItem(self.tree.currentItem())))
        self.tree.setCurrentItem(self.tree.topLevelItem(0))
        self.tree.setMaximumWidth(180)

        body = QHBoxLayout()
        body.addWidget(self.tree)
        body.addWidget(self.stack, 1)
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        self.ok = self.buttons.button(QDialogButtonBox.StandardButton.Ok)
        self.ok.setText(tr("OK"))
        self.buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(tr("Cancel"))
        self.defaults = QPushButton(tr("Defaults..."))
        menu = QMenu(self.defaults)
        self.make_default = menu.addAction(tr("Make current settings the default"))
        self.make_default.triggered.connect(lambda: self._on_defaults(self.values()))
        self.restore = menu.addAction(tr("Restore original program defaults"))
        self.restore.triggered.connect(self.restore_factory)
        self.defaults.setMenu(menu)
        self.buttons.addButton(self.defaults, QDialogButtonBox.ButtonRole.ResetRole)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        layout = QVBoxLayout(self)
        layout.addLayout(body, 1)
        layout.addWidget(self.buttons)
        self._check()
        open_at_content_size(self, QSize(520, 340))

    def page(self, title: str) -> QWidget | None:
        return next((p for p in self.pages if p.title == title), None)

    def values(self) -> dict:
        merged: dict = {}
        for page in self.pages:
            merged.update(page.values())
        return merged

    def _check(self) -> None:
        """RF-24: a page that is not valid says why, and OK says it too while it is disabled."""

        problems = [p.problem() for p in self.pages]
        for page, problem in zip(self.pages, problems):
            if hasattr(page, "warning"):
                page.warning.setText(problem)
        first = next((p for p in problems if p), "")
        self.ok.setEnabled(not first)
        self.ok.setToolTip(first)

    def restore_factory(self) -> None:
        values = {**FACTORY, "analyses": {key: True for key in ANALYSES}}
        for page in self.pages:
            page.set_values(values)
        self._check()
        self._on_forget()

    def accept(self) -> None:
        if not self.ok.isEnabled():
            return
        super().accept()

