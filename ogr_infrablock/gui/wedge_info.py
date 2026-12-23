# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""«Analysis > Wedge Information...» and «View > Filter Wedge Info...» (spec 005, RF-10, RF-11, RF-16, RF-17,
RF-19, RF-22, RF-24).

«Wedge Information» is not modal: it stays beside the window and follows its changes. A table with a column per
wedge (its name and number, the square of its colour) and a row per datum chosen, a datum of each joint in a row
per joint, every value in the units of the project with its unit (B12). «Copy» puts the table on the clipboard
as text with tabs, which a spreadsheet pastes. Until spec 014 brings the report, it is the full table of the
wedges.

«Filter Wedge Info...» chooses the data the panel and the table show (the same filter for both, a preference of
the user): a box per datum, «Select All», «Clear All» and «Defaults».
"""

from __future__ import annotations

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from ogr_ui.columns import fit_columns
from ogr_ui.dialog_size import open_at_content_size
from ogr_ui.i18n import tr

from ogr_infrablock.gui.wedge_colours import wedge_colour
from ogr_infrablock.gui.wedge_fields import (
    DEFAULT_FIELDS,
    FIELDS,
    angle_limited_text,
    design_text,
    open_area_text,
    field_tip,
    position_text,
    rows_of,
    stress_text,
    support_text,
    truncated_text,
    value_text,
    wedge_title,
)
from ogr_infrablock.gui.wedges_panel import design_text_of, seismic_text, swatch


class WedgeInfoWindow(QDialog):
    """``refresh()`` shows the wedges of the window as they are now."""

    def __init__(self, window) -> None:
        super().__init__(window)
        self.window_ = window
        self.setWindowTitle(tr("Wedge Information"))
        layout = QVBoxLayout(self)
        self.state = QLabel()
        self.state.setObjectName("wedge_info_state")
        self.state.setWordWrap(True)
        layout.addWidget(self.state)
        self.table = QTableWidget()
        self.table.setObjectName("wedge_info_table")
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        fit_columns(self.table)  # change of 2026-12-17: each column whole (ogr_ui.columns)
        layout.addWidget(self.table, 1)
        self.seismic = QLabel()
        layout.addWidget(self.seismic)
        self.design = QLabel()  # spec 005, decision 27 (R01-24, RF-1)
        self.design.setObjectName("wedge_info_design")
        self.design.setWordWrap(True)
        layout.addWidget(self.design)
        row = QHBoxLayout()
        self.copy_button = QPushButton(tr("Copy"))
        self.copy_button.setToolTip(tr("Copy the table as text with tabs, which a spreadsheet pastes"))
        self.copy_button.clicked.connect(self.copy)
        self.filter_button = QPushButton(tr("Filter Wedge Info..."))
        self.filter_button.clicked.connect(lambda: window.do_filter_wedge_info())
        row.addWidget(self.copy_button)
        row.addWidget(self.filter_button)
        row.addStretch(1)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.button(QDialogButtonBox.StandardButton.Close).setText(tr("Close"))
        buttons.rejected.connect(self.close)
        row.addWidget(buttons)
        layout.addLayout(row)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.refresh()
        open_at_content_size(self, QSize(720, 480))

    def refresh(self) -> None:
        data, current = self.window_.wedges_result()
        units = self.window_.document.project.units
        options = self.window_.document.project.section("analysis")
        wedges = data["wedges"] if data else []
        numbers = data["combination"] if data else (1, 2, 3)
        rows = rows_of(self.window_.wedge_fields(), numbers)
        # spec 006, RF-21: a row with what truncates each wedge, outside the filter, when any is truncated; spec
        # 007, RF-18 (B11): a row with the wedges whose factor of safety the water raises, when there is any
        # spec 006, RF-21: a row with what truncates each wedge, outside the filter, when any is truncated; spec
        # 007, RF-18 (B11): a row with the wedges whose factor of safety the water raises, when there is any; spec 008,
        # RF-17, RF-18 (B11): the factors of safety with and without the field stress, and RF-25, RF-26 (decision 31): the
        # part of its joints that opens with it, and its warning; spec 009, RF-26 (B11): with and
        # without the support; spec 005, change of 2026-12-17 (decision 12, B11): the joints whose angle of
        # Barton-Bandis was limited; spec 005, decision 20 (R01-06, RF-2, RF-3): where else it is as large. Each only
        # when some wedge has it
        water = tr("The water raises its factor of safety")
        extras = [(tr("Truncated By"), lambda w: truncated_text(w)),
                  (tr("Water and FS"), lambda w: water if w.get("water_raises_fs") else ""),
                  (tr("Field Stress"), lambda w: stress_text(w, data, cell=True)),
                  (tr("Open Joint Area"), lambda w: open_area_text(w)),
                  (tr("Support"), lambda w: support_text(w, cell=True)),
                  (tr("Barton-Bandis Angle"), lambda w: angle_limited_text(w, cell=True)),
                  (tr("Position"), lambda w: position_text(w, units, cell=True))]
        extras = [(label, text) for label, text in extras if any(text(wedge) for wedge in wedges)]
        self.table.clear()
        self.table.setColumnCount(len(wedges))
        self.table.setRowCount(len(rows) + len(extras))
        self.table.setVerticalHeaderLabels([label for label, _, _ in rows] + [label for label, _ in extras])
        for row, (_, item, _) in enumerate(rows):
            # decisions 24 and 27: what the name of the datum does not say, and what it is with a design standard
            if item.tip or design_text(item.key, options):
                self.table.verticalHeaderItem(row).setToolTip(field_tip(item, units, options))
        for column, wedge in enumerate(wedges):
            header = QTableWidgetItem(swatch(wedge_colour(wedge["number"])), wedge_title(wedge))
            if not wedge["valid"]:
                header.setToolTip(tr("Not valid"))
            self.table.setHorizontalHeaderItem(column, header)
            for row, (_, item, joint) in enumerate(rows):
                self.table.setItem(row, column, QTableWidgetItem(value_text(wedge, item, units, joint)))
            for row, (_, text) in enumerate(extras):
                self.table.setItem(len(rows) + row, column, QTableWidgetItem(text(wedge) or "—"))
        if data is None:
            self.state.setText(tr("The wedges are not computed: use Compute (F9) or Auto Compute"))
        elif not current:
            self.state.setText(tr("Out of date: the model has changed since they were computed"))
        else:
            self.state.setText("")
        self.state.setVisible(bool(self.state.text()))
        seismic = seismic_text(data.get("seismic") if data else None, units)
        self.seismic.setText(seismic)
        self.seismic.setVisible(bool(seismic))
        self.design.setText(design_text_of(data))
        self.design.setVisible(bool(self.design.text()))

    def text(self) -> str:
        """The table as text: the header of the wedges, then a line per datum, separated by tabs."""

        columns = self.table.columnCount()
        lines = ["\t".join([""] + [self.table.horizontalHeaderItem(c).text() for c in range(columns)])]
        for row in range(self.table.rowCount()):
            cells = [self.table.verticalHeaderItem(row).text()]
            cells += [self.table.item(row, c).text() for c in range(columns)]
            lines.append("\t".join(cells))
        return "\n".join(lines) + "\n"

    def copy(self) -> None:
        QGuiApplication.clipboard().setText(self.text())
        self.window_.statusBar().showMessage(tr("The table of the wedges is on the clipboard"), 5000)


class FieldFilterDialog(QDialog):
    """The data the panel and the table of the wedges show; ``chosen()`` once accepted."""

    def __init__(self, window, keys, report: bool = False, panel_keys=None) -> None:
        super().__init__(window)
        # spec 014, decision 9: the same dialog chooses the data of the table of the report, with «As in the Panel»
        self.setWindowTitle(tr("Report Wedge Data") if report else tr("Filter Wedge Info"))
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(tr("The data of the table of the wedges of the report:") if report else
                                tr("The data the panel and the table of the wedges show:")))
        grid = QGridLayout()
        self.boxes: dict[str, QCheckBox] = {}
        half = (len(FIELDS) + 1) // 2
        for index, item in enumerate(FIELDS):
            box = QCheckBox(tr(item.text))
            box.setObjectName(f"field_{item.key}")
            box.setChecked(item.key in keys)
            options = window.document.project.section("analysis")
            if item.tip or design_text(item.key, options):  # decisions 24 and 27
                box.setToolTip(field_tip(item, options=options))
            box.toggled.connect(lambda _on: self._check())
            self.boxes[item.key] = box
            grid.addWidget(box, index % half, index // half)
        layout.addLayout(grid)
        row = QHBoxLayout()
        for text, keys_of in ((tr("Select All"), lambda: [f.key for f in FIELDS]), (tr("Clear All"), lambda: []),
                              (tr("Defaults"), lambda: list(DEFAULT_FIELDS))):
            button = QPushButton(text)
            button.clicked.connect(lambda _=False, k=keys_of: self.set_keys(k()))
            row.addWidget(button)
        if report:
            self.as_panel = QPushButton(tr("As in the Panel"))
            self.as_panel.setObjectName("as_in_the_panel")
            self.as_panel.setToolTip(tr("The data the panel of the wedges shows"))
            self.as_panel.clicked.connect(lambda: self.set_keys(list(panel_keys or ())))
            row.addWidget(self.as_panel)
        row.addStretch(1)
        layout.addLayout(row)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        self.ok = buttons.button(QDialogButtonBox.StandardButton.Ok)
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText(tr("OK"))
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(tr("Cancel"))
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self._check()
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        open_at_content_size(self, QSize(420, 360))

    def set_keys(self, keys) -> None:
        for key, box in self.boxes.items():
            box.setChecked(key in keys)
        self._check()

    def _check(self) -> None:
        """Spec 014, B6: with no datum chosen OK is grey and says why."""

        if not hasattr(self, "ok"):
            return
        some = any(box.isChecked() for box in self.boxes.values())
        self.ok.setEnabled(some)
        self.ok.setToolTip("" if some else tr("Choose one datum at least"))

    def chosen(self) -> list[str]:
        return [key for key, box in self.boxes.items() if box.isChecked()]
