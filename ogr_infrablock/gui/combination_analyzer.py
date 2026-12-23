# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""«Joints > Combination Analyzer...» (spec 005, RF-26 to RF-32, from the old RF-16 to RF-26 of spec 004).

Not modal. It says how many combinations of three joints there are; «Compute Combinations» computes the wedges
of each in the background, with progress and Cancel (``ogr_ui.background.run_task``), through the API
(``combinations_compute``). The list sorts by two criteria and filters by wedges; choosing a row highlights its
combination in the stereonet; «Use selected combination» puts it in the model, with Undo. The worst
combination of the list shown is summed up under it; «Copy» and «Export CSV...» write the list in the units of the
project. The list is not saved (decision 3): it says when the model has changed since it was computed, but not for
using one of its combinations (decision 22). «One Row per Combination» leaves the most critical wedge of each
(decision 23).
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QBrush, QColor, QGuiApplication
from PySide6.QtWidgets import (
    QCheckBox,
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
from ogr_ui.columns import fit_columns, fitter_of
from ogr_ui.dialog_size import hold_buttons
from ogr_ui.i18n import tr
from ogr_ui.themes import theme_color

from ogr_infrablock.api.ops import call
from ogr_infrablock.api.ops.wedges import COLUMNS, cell, table
from ogr_infrablock.core.excavation.naming import NAMES as WEDGE_NAMES
from ogr_infrablock.core.joints.combinations import all_combinations, count
from ogr_infrablock.core.messages import ProjectError
from ogr_infrablock.core.project.fingerprint import combinations_fingerprint
from ogr_infrablock.core.wedges.combinations import SORT_KEYS, Row, filter_rows, most_critical, sort_rows, worst
from ogr_infrablock.gui import questions
from ogr_infrablock.gui.actions import gate
from ogr_infrablock.gui.joint_values import joint_colour
from ogr_infrablock.gui.said import text_of
from ogr_infrablock.gui.wedge_colours import wedge_colour
from ogr_infrablock.gui.wedge_fields import design_text
from ogr_infrablock.gui.wedges_panel import swatch

#: RF-29: the texts of the criteria of order (English, texts of the interface)
SORT_TEXTS = {"required_pressure": "Required Pressure", "fs": "Factor of Safety", "weight": "Weight",
              "volume": "Volume", "apex_height": "Apex Height"}
#: RF-29: the filters that are not a wedge name
FILTER_TEXTS = {"all": "All Wedges", "perimeter": "Perimeter Wedges", "end": "End Wedges"}
#: RF-31: the summary of the worst combination (English, texts of the interface)
WORST_TEXTS = {"max_pressure": "Largest required pressure: {wedge} of joints {joints}, {value}",
               "min_fs": "Least factor of safety: {wedge} of joints {joints}, {value}"}
#: the combinations without a wedge in the list that are written by their joints; beyond, only how many there are
NAMED = 8


class CombinationAnalyzer(QDialog):
    def __init__(self, window) -> None:
        super().__init__(window)
        self.window_ = window
        self.result: dict | None = None
        self._computed: tuple = ()  # the combinations the list was computed for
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
        self.single = QCheckBox(tr("One Row per Combination"))
        self.single.setObjectName("combinations_single")
        self.single.setToolTip(tr("Of each combination, its most critical wedge among those shown, by the two criteria"))
        controls.addWidget(self.single, 4, 1, 1, 2)
        controls.setColumnStretch(1, 1)
        controls.setColumnStretch(2, 1)
        layout.addLayout(controls)
        splitter = self.splitter = QSplitter()
        splitter.setChildrenCollapsible(False)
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
        self.single.toggled.connect(self.show_rows)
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
        # decision 22: the list is of every combination, so using one of them does not leave it out of date
        if self.result is not None and self.result["combinations_fingerprint"] != combinations_fingerprint(
                self.window_.document.project):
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
        joints = self.window_.document.project.section("joints").count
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
        self._computed = all_combinations(joints)
        self.follow_model()
        self.show_rows()

    # -------------------------------------------------------- the list (RF-28, RF-29, RF-31)

    def _criteria(self) -> tuple[str, str | None]:
        """The two criteria of order; None for a second one that repeats the first."""

        by, then_by = self.sort_by.currentData(), self.then_by.currentData()
        return by, then_by if then_by != by else None

    def _shown(self) -> list[Row]:
        """The rows shown: filtered, one per combination if asked for, and sorted as the boxes say."""

        if self.result is None:
            return []
        rows = [Row(tuple(r["combination"]), r["number"], r["name"], r["kind"], r["fs"], r["required_pressure"],
                    r["weight"], r["volume"], r["apex_height"], r["mode"], tuple(r["sliding_joints"]), r["valid"])
                for r in self.result["rows"]]
        by, then_by = self._criteria()
        rows = filter_rows(rows, self.which.currentData())
        if self.single.isChecked():
            rows = most_critical(rows, by, then_by)
        return sort_rows(rows, by, bool(self.sort_order.currentData()), then_by, bool(self.then_order.currentData()))

    def rows(self) -> list[dict]:
        """The rows shown, as the API writes them."""

        return [r.data() for r in self._shown()]

    def show_rows(self, *_args) -> None:
        units = self.window_.document.project.units
        shown = self._shown()
        rows = [r.data() for r in shown]
        self.table.clear()
        self.table.setColumnCount(len(COLUMNS))
        self.table.setHorizontalHeaderLabels([tr(header) for _, header, _ in COLUMNS])
        options = self.window_.document.project.section("analysis")
        for column, (key, _, _) in enumerate(COLUMNS):  # spec 005, decision 27 (R01-24)
            self.table.horizontalHeaderItem(column).setToolTip(design_text(key, options))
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
        self._show_worst(units, shown)
        self._gate_use()
        self._criteria_in_view()

    def _criteria_in_view(self) -> None:
        """Decision 22: the columns of the two criteria beside the wedge, and the list wide enough for them (they were
        cut or under the stereonet). Only the place on screen changes: the copy and the CSV keep theirs."""

        header = self.table.horizontalHeader()
        keys = [key for key, _, _ in COLUMNS]
        first = ["combination", "wedge", *(key for key in self._criteria() if key)]
        for place, key in enumerate(first + [key for key in keys if key not in first]):
            header.moveSection(header.visualIndex(keys.index(key)), place)
        fitter = fitter_of(self.table)
        fitter.content_width()  # measured now, not when control returns to the event loop
        needs = fitter.widths(share=False)
        side = self.table.verticalHeader()
        need = (sum(needs[keys.index(key)] for key in first) + side.sizeHint().width() + 2 * self.table.frameWidth()
                + self.table.verticalScrollBar().sizeHint().width())
        if need != self.table.minimumWidth():
            self.table.setMinimumWidth(need)
        self.table.horizontalScrollBar().setValue(0)
        fitter.changed()  # and the room left over shared again when it does

    def showEvent(self, event) -> None:  # noqa: N802 (Qt API)
        super().showEvent(event)
        self._criteria_in_view()  # the style and the font of the screen are known now

    def _show_worst(self, units: str, shown: list[Row]) -> None:
        """RF-31: the worst of the wedges of the list, and the combinations that have none in it."""

        if self.result is None:
            self.worst_label.setText(tr("Compute the combinations to see the worst one"))
            return
        found = worst(shown)
        parts = []
        for key, text in WORST_TEXTS.items():
            row = None if found[key] is None else found[key].data()
            if row is None:
                continue
            value = cell(row, "required_pressure" if key == "max_pressure" else "fs", units, tr)
            parts.append(tr(text).format(wedge=cell(row, "wedge", units, tr), joints=cell(row, "combination", units),
                                         value=value))
        if not parts:
            parts.append(tr("Every valid wedge of the list is stable and needs no pressure") if any(
                r.valid for r in shown) else tr("There is no valid wedge in the list"))
        there = {r.combination for r in shown}
        none = ["-".join(str(n) for n in c) for c in self._computed if c not in there]
        if none and len(none) <= NAMED:
            parts.append(tr("Combinations without a wedge in the list: {joints}").format(joints=", ".join(none)))
        elif none:
            parts.append(tr("{count} combinations without a wedge in the list").format(count=len(none)))
        self.worst_label.setText("\n".join(parts))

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
