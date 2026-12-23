# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""«Bolt Information» and «Filter Bolt Info...» (spec 009, RF-25; decision 27 of the spec).

A window that is not modal with a row per bolt that acts on a wedge — the wedge, where the bolt comes from, its
property, its length in the wedge and its anchorage with their share of the bolt, its failure mode, its efficiency
and the force it applies — in the units of the project (B12); the columns shown are a preference of the user, as
the data of the wedges (the reference program: «Bolt Information Filter»). It reads the result «wedges» the API
keeps; it edits nothing.
"""

from __future__ import annotations

import math

from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from ogr_ui.columns import fit_columns
from ogr_ui.i18n import tr

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.gui.wedge_colours import wedge_colour
from ogr_infrablock.gui.wedges_panel import swatch

#: RF-25: the columns, by key, with their English name and quantity (None: words or a number without unit)
COLUMNS: tuple[tuple[str, str, str | None], ...] = (
    ("wedge", "Wedge", None),
    ("source", "Support", None),
    ("property", "Bolt Property", None),
    ("inside", "Wedge Length", "length"),
    ("inside_share", "Wedge Length (%)", None),
    ("anchored", "Anchorage Length", "length"),
    ("anchored_share", "Anchorage Length (%)", None),
    ("failure", "Failure Mode", None),
    ("efficiency", "Efficiency", None),
    ("force", "Support Force", "force"),
)
COLUMN_KEYS = tuple(key for key, _, _ in COLUMNS)
#: the failure modes of OGR-CoreBlock 008, by their key in the result (English texts of the interface)
FAILURE_TEXTS = {"none": "None", "pullout": "Pullout", "tensile": "Tensile", "stripping": "Stripping",
                 "shear": "Shear", "compression": "Compression", "user_defined": "User-defined",
                 "simple_force": "Simple force"}
#: where a bolt comes from (English texts of the interface)
SOURCE_TEXTS = {"pattern": "Pattern {number}", "spot": "Spot bolt {number}", "end_pattern": "End pattern {number}",
                "end_spot": "End spot bolt {number}"}


def cell_text(bolt: dict, key: str, units: str, names: dict) -> str:
    """The value of column ``key`` for ``bolt``, written in ``units``."""

    if key == "wedge":
        return f"[{bolt['wedge']}]"
    if key == "source":
        return tr(SOURCE_TEXTS[bolt["source"]]).format(number=bolt["item"] + 1)
    if key == "property":
        return names.get(bolt["property"], bolt["property"])
    if key in ("inside_share", "anchored_share"):
        value = bolt[key.split("_")[0]] / bolt["length"] * 100.0 if bolt["length"] > 0.0 else math.nan
        return f"{value:.0f} %"
    if key == "failure":
        return tr(FAILURE_TEXTS[bolt["failure"]])
    if key == "efficiency":
        return "—" if bolt["efficiency"] is None else f"{bolt['efficiency']:.4f}"
    quantity = next(q for k, _, q in COLUMNS if k == key)
    return unit_systems.write(bolt[key], quantity, units)


class BoltInfoWindow(QDialog):
    """RF-25: the bolts that act, a row each, with the columns the user chose."""

    def __init__(self, window) -> None:
        super().__init__(window)
        self.window = window
        self.setModal(False)
        self.setWindowTitle(tr("Bolt Information"))
        self.state = QLabel()
        self.state.setWordWrap(True)
        self.table = QTableWidget()
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        fit_columns(self.table)  # change of 2026-12-17: each column whole (ogr_ui.columns)
        layout = QVBoxLayout(self)
        layout.addWidget(self.state)
        layout.addWidget(self.table)
        self.design = QLabel()
        self.design.setObjectName("bolt_info_design")
        self.design.setWordWrap(True)
        layout.addWidget(self.design)
        self.resize(760, 360)
        self.refresh()

    def refresh(self) -> None:
        data, current = self.window.wedges_result()
        units = self.window.document.project.units
        names = {p.key: p.name for p in self.window.document.project.section("support").bolt_properties}
        keys = [k for k in COLUMN_KEYS if k in self.window.app.bolt_fields()]
        bolts = (data or {}).get("bolts", [])
        self.table.clear()
        self.table.setColumnCount(len(keys))
        self.table.setRowCount(len(bolts))
        self.table.setHorizontalHeaderLabels([tr(text) for k, text, _ in COLUMNS if k in keys])
        for row, bolt in enumerate(bolts):
            for column, key in enumerate(keys):
                item = QTableWidgetItem(cell_text(bolt, key, units, names))
                if key == "wedge":
                    item.setIcon(swatch(wedge_colour(bolt["wedge"])))
                self.table.setItem(row, column, item)
        if data is None:
            self.state.setText(tr("The wedges are not computed: use Compute (F9) or Auto Compute"))
        elif not current:
            self.state.setText(tr("Out of date: the model has changed since they were computed"))
        elif not bolts:
            self.state.setText(tr("No bolt crosses a wedge"))
        else:
            self.state.setText("")
        self.state.setVisible(bool(self.state.text()))
        # spec 009, decision 45 (R01-24, RF-1): what the force is with a design standard
        standard = self.window.document.project.section("analysis").standard
        self.design.setText(tr("Design standard: the support force of each bolt is a design value, from its capacities "
                               "divided by the anchorage factors") if standard.over_design and bolts else "")
        self.design.setVisible(bool(self.design.text()))


class BoltFilterDialog(QDialog):
    """RF-25: which columns «Bolt Information» shows (a preference of the user)."""

    def __init__(self, parent, chosen) -> None:
        super().__init__(parent)
        self.setWindowTitle(tr("Filter Bolt Info"))
        layout = QVBoxLayout(self)
        self.boxes = {}
        for key, text, _ in COLUMNS:
            box = QCheckBox(tr(text))
            box.setChecked(key in chosen)
            layout.addWidget(box)
            self.boxes[key] = box
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def chosen(self) -> list[str]:
        return [key for key, box in self.boxes.items() if box.isChecked()]
