# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""«Joints > Combination Analyzer...» (spec 005, RF-26 to RF-32, from the old RF-16 to RF-26 of spec 004).

Not modal. It says how many combinations of three joints there are; «Compute Combinations» computes the wedges
of each in the background, with progress and Cancel (``ogr_ui.background.run_task``), through the API
(``combinations_compute``). The list sorts by two criteria and filters by wedges; choosing a row highlights its
combination in the stereonet; «Use selected combination» puts it in the model, with Undo. The worst
combination is summed up under the list; «Copy» and «Export CSV...» write the list in the units of the project.
The list is not saved (decision 3): it says when the model has changed since it was computed.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QBrush, QColor, QGuiApplication
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from ogr_coreblock.ui.stereonet import StereonetData, StereonetWidget, StereoPlane
from ogr_ui.background import TaskCancelled, run_task
from ogr_ui.columns import fit_columns
from ogr_ui.i18n import tr
from ogr_ui.themes import theme_color

from ogr_infrablock.api.ops import call
from ogr_infrablock.api.ops.wedges import COLUMNS, cell, table
from ogr_infrablock.core.excavation.naming import NAMES as WEDGE_NAMES
from ogr_infrablock.core.joints.combinations import count
from ogr_infrablock.core.messages import ProjectError
from ogr_infrablock.core.project.fingerprint import model_fingerprint
from ogr_infrablock.core.wedges.combinations import SORT_KEYS, Row, filter_rows, sort_rows
from ogr_infrablock.gui import questions
from ogr_infrablock.gui.actions import gate
from ogr_infrablock.gui.joint_values import joint_colour
from ogr_infrablock.gui.said import text_of
from ogr_infrablock.gui.wedge_colours import wedge_colour
from ogr_infrablock.gui.wedges_panel import swatch
from ogr_infrablock.gui.steady_dialogs import hold_buttons

#: RF-29: the texts of the criteria of order (English, texts of the interface)
SORT_TEXTS = {"required_pressure": "Required Pressure", "fs": "Factor of Safety", "weight": "Weight",
              "volume": "Volume", "apex_height": "Apex Height"}
#: RF-29: the filters that are not a wedge name
FILTER_TEXTS = {"all": "All Wedges", "perimeter": "Perimeter Wedges", "end": "End Wedges"}
#: RF-31: the summary of the worst combination (English, texts of the interface)
WORST_TEXTS = {"max_pressure": "Largest required pressure: {wedge} of joints {joints}, {value}",
               "min_fs": "Least factor of safety: {wedge} of joints {joints}, {value}"}


class CombinationAnalyzer(QDialog):
    def __init__(self, window) -> None:
        super().__init__(window)
        self.window_ = window
        self.result: dict | None = None
        self.setWindowTitle(tr("Combination Analyzer"))
        # spec 001, decision 53 (R01-27, RF-3): all but the row of buttons in a body that scrolls instead of growing the
        # dialog when the worst combination or «Out of date» appear (+30 and +20 px before)
        self.body = QWidget()
        self.body.setObjectName("combinations_body")
        layout = QVBoxLayout(self.body)
        layout.setContentsMargins(0, 0, 0, 0)
        self.count_label = QLabel()
        self.count_label.setObjectName("combinations_count")
        layout.addWidget(self.count_label)
        controls = QGridLayout()
        self.compute_button = QPushButton(tr("Compute Combinations"))
        self.compute_button.setObjectName("compute_combinations")
        self.compute_button.clicked.connect(self.compute)
        controls.addWidget(self.compute_button, 0, 0, 1, 2)
        self.sort_by, self.sort_order = self._order_boxes("required_pressure", True)
        self.then_by, self.then_order = self._order_boxes("fs", False)
        controls.addWidget(QLabel(tr("Sort By")), 1, 0)
        controls.addWidget(self.sort_by, 1, 1)
        controls.addWidget(self.sort_order, 1, 2)
        controls.addWidget(QLabel(tr("Then By")), 2, 0)
        controls.addWidget(self.then_by, 2, 1)
        controls.addWidget(self.then_order, 2, 2)
        controls.addWidget(QLabel(tr("Show")), 3, 0)
        self.which = QComboBox()
        self.which.setObjectName("combinations_filter")
        for key, text in FILTER_TEXTS.items():
            self.which.addItem(tr(text), key)
        for name in WEDGE_NAMES:
            self.which.addItem(tr(name), name)
        controls.addWidget(self.which, 3, 1, 1, 2)
        layout.addLayout(controls)
        splitter = QSplitter()
        self.table = QTableWidget()
        self.table.setObjectName("combinations_table")
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.itemSelectionChanged.connect(self._selected)
        fit_columns(self.table)  # change of 2026-12-17: each column whole (ogr_ui.columns)
        splitter.addWidget(self.table)
        self.stereonet = StereonetWidget()
        self.stereonet.setMinimumSize(QSize(260, 260))
        self.stereonet.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        splitter.addWidget(self.stereonet)
        splitter.setStretchFactor(0, 3)
        layout.addWidget(splitter, 1)
        self.worst_label = QLabel()
        self.worst_label.setObjectName("combinations_worst")
        self.worst_label.setWordWrap(True)
        layout.addWidget(self.worst_label)
        self.state = QLabel()
        self.state.setObjectName("combinations_state")
        self.state.setWordWrap(True)
        layout.addWidget(self.state)
        outer = QVBoxLayout(self)
        outer.addWidget(self.body, 1)
        row = QHBoxLayout()
        self.use_button = QPushButton(tr("Use selected combination"))
        self.use_button.setObjectName("use_combination")
        self.use_button.clicked.connect(self.use_selected)
        self.copy_button = QPushButton(tr("Copy"))
        self.copy_button.clicked.connect(self.copy)
        self.export_button = QPushButton(tr("Export CSV..."))
        self.export_button.clicked.connect(self.export)
        for button in (self.use_button, self.copy_button, self.export_button):
            row.addWidget(button)
        row.addStretch(1)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.button(QDialogButtonBox.StandardButton.Close).setText(tr("Close"))
        buttons.rejected.connect(self.close)
        row.addWidget(buttons)
        outer.addLayout(row)
        for box in (self.sort_by, self.sort_order, self.then_by, self.then_order, self.which):
            box.currentIndexChanged.connect(self.show_rows)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.follow_model()
        self.show_rows()
        self.scroll = hold_buttons(self, self.body, QSize(900, 560), reserve=(self.worst_label, self.state))

    def _order_boxes(self, key: str, descending: bool) -> tuple[QComboBox, QComboBox]:
        by = QComboBox()
        for sort_key in SORT_KEYS:
            by.addItem(tr(SORT_TEXTS[sort_key]), sort_key)
        by.setCurrentIndex(SORT_KEYS.index(key))
        order = QComboBox()
        order.addItem(tr("Ascending"), False)
        order.addItem(tr("Descending"), True)
        order.setCurrentIndex(1 if descending else 0)
        return by, order

    # -------------------------------------------------------- the model (RF-26, RF-32)

    def follow_model(self) -> None:
        """The number of combinations of the model, and whether the list belongs to it (RF-32)."""

        joints = self.window_.document.project.section("joints")
        total = count(joints.count)
        self.count_label.setText(tr("{joints} joints: {count} combinations of three").format(joints=joints.count,
                                                                                           count=total))
        if self.result is not None and self.result["model_fingerprint"] != model_fingerprint(self.window_.document.project):
            self.state.setText(tr("Out of date: the model has changed since the list was computed"))
        else:
            self.state.setText("")
        self.state.setVisible(bool(self.state.text()))
        self._draw(self._selected_combination())
        has_rows = self.result is not None and bool(self.result["rows"])
        for button in (self.copy_button, self.export_button):
            gate(button, has_rows, tr("Compute the combinations first"))
        self._gate_use()

    def compute(self) -> None:
        """RF-27: every combination in the background, with progress and Cancel."""

        project_id = self.window_.project_id
        workspace = self.window_.app.workspace

        def work(progress):
            return call(workspace, "combinations_compute", project_id=project_id, which="all", progress=progress)

        try:
            self.result = run_task(self.window_, work, tr("Computing the combinations"))
        except TaskCancelled:
            self.window_.statusBar().showMessage(tr("The combinations were not computed: cancelled"), 10000)
            return
        except ProjectError as error:
            self.window_.statusBar().showMessage(text_of(error.said), 10000)
            return
        self.follow_model()
        self.show_rows()

    # -------------------------------------------------------- the list (RF-28, RF-29, RF-31)

    def rows(self) -> list[dict]:
        """The rows shown: filtered and sorted as the boxes say."""

        if self.result is None:
            return []
        rows = [Row(tuple(r["combination"]), r["number"], r["name"], r["kind"], r["fs"], r["required_pressure"],
                    r["weight"], r["volume"], r["apex_height"], r["mode"], tuple(r["sliding_joints"]), r["valid"])
                for r in self.result["rows"]]
        then_by = self.then_by.currentData()
        rows = sort_rows(filter_rows(rows, self.which.currentData()), self.sort_by.currentData(),
                         bool(self.sort_order.currentData()), then_by if then_by != self.sort_by.currentData() else None,
                         bool(self.then_order.currentData()))
        return [r.data() for r in rows]

    def show_rows(self, *_args) -> None:
        units = self.window_.document.project.units
        rows = self.rows()
        self.table.clear()
        self.table.setColumnCount(len(COLUMNS))
        self.table.setHorizontalHeaderLabels([tr(header) for _, header, _ in COLUMNS])
        self.table.setRowCount(len(rows))
        grey = QBrush(QColor(theme_color("separator")))
        for r, row in enumerate(rows):
            for c, (key, _, _) in enumerate(COLUMNS):
                item = QTableWidgetItem(cell(row, key, units, tr))
                if key == "wedge":
                    item.setIcon(swatch(wedge_colour(row["number"])))
                if c == 0:
                    item.setData(Qt.ItemDataRole.UserRole, tuple(row["combination"]))
                if not row["valid"]:
                    item.setForeground(grey)
                    item.setToolTip(tr("Not valid"))
                self.table.setItem(r, c, item)
        self._show_worst(units)
        self._gate_use()

    def _show_worst(self, units: str) -> None:
        if self.result is None:
            self.worst_label.setText(tr("Compute the combinations to see the worst one"))
            return
        worst = self.result["worst"]
        parts = []
        for key, text in WORST_TEXTS.items():
            row = worst.get(key)
            if row is None:
                continue
            value = cell(row, "required_pressure" if key == "max_pressure" else "fs", units, tr)
            parts.append(tr(text).format(wedge=cell(row, "wedge", units, tr), joints=cell(row, "combination", units),
                                         value=value))
        self.worst_label.setText("\n".join(parts) or tr("No combination forms a valid wedge"))

    # -------------------------------------------------------- the selected combination (RF-30)

    def _selected_combination(self) -> tuple[int, int, int] | None:
        items = self.table.selectedItems() if hasattr(self, "table") else []
        for item in items:
            if item.column() == 0:
                return item.data(Qt.ItemDataRole.UserRole)
        return None

    def _selected(self) -> None:
        self._draw(self._selected_combination())
        self._gate_use()

    def _gate_use(self) -> None:
        if not hasattr(self, "use_button"):
            return
        chosen = self._selected_combination()
        current = tuple(self.window_.document.project.section("joints").combination)
        if chosen is None:
            gate(self.use_button, False, tr("Choose a row of the list first"))
        else:
            gate(self.use_button, tuple(chosen) != current, tr("That is the combination of the model already"))

    def _draw(self, combination) -> None:
        """The joints of the model, those of the chosen combination (or of the model) in their colour."""

        joints = self.window_.document.project.section("joints")
        highlighted = set(combination or joints.combination)
        grey = theme_color("separator")
        planes = [StereoPlane(f"j{n}", f"J{n}", j.dip, j.dip_direction % 360.0,
                              joint_colour(n) if n in highlighted else grey,
                              style="solid" if n in highlighted else "dash")
                  for n, j in enumerate(joints.joints, start=1)]
        self.stereonet.set_data(StereonetData(planes=tuple(planes)))

    def use_selected(self) -> None:
        """RF-30: the chosen combination in the model, one step «Joint combination» (Undo takes it back)."""

        chosen = self._selected_combination()
        if chosen is None:
            return
        if self.window_.run("joints_combination", combination=list(chosen), compute=False) is not None:
            self.window_.changed()

    # -------------------------------------------------------- copy and export (RF-32)

    def copy(self) -> None:
        QGuiApplication.clipboard().setText(table(self.rows(), self.window_.document.project.units, tr))
        self.window_.statusBar().showMessage(tr("The list of combinations is on the clipboard"), 5000)

    def export(self, path: str | None = None) -> bool:
        """The list as CSV (commas, a header), in the units of the project; the path is asked for unless given."""

        if not path:
            path = questions.save_csv_path(self, tr("Combinations"))
            if not path:
                return False
        try:
            Path(path).write_text(table(self.rows(), self.window_.document.project.units, tr, ","), encoding="utf-8")
        except OSError as error:
            self.window_.statusBar().showMessage(tr("The list cannot be written: {reason}").format(
                reason=error.strerror or str(error)), 10000)
            return False
        self.window_.statusBar().showMessage(tr("Exported to {name}").format(name=Path(path).name), 5000)
        return True
