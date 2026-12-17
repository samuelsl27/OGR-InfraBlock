# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The dialogs of the orientation of the tunnel (spec 013, RF-3, RF-4, RF-6 to RF-9, RF-17, RF-18, RF-20, RF-21;
decisions 9 to 15, 19, 30; plan, «Diálogos»).

- :class:`SweepForm`: the settings of the sweep the analyzer and the plot share (decision 9): the kind of sweep, the
  ranges and intervals of the trend and the plunge, the wedges and every combination, with what it would cost (RF-21)
  and what is wrong said as it is written (B6).
- :class:`AxisPlotSettingsDialog` («Tunnel Axis Plot Settings...»): the form, how the plot takes the combinations and
  the orientations of a real alignment (RF-18).
- :class:`OrientationAnalyzer` («Tunnel Orientation Analyzer...», not modal, as the analyzer of combinations): the datum
  and the critical value, the form, «Compute Critical Orientations», the list (the critical ones first, then the
  following ones), «Use», «Copy List», «Export CSV...», the state of the list and the note of RF-20.
- :class:`UserDataDialog` («Axis Plot User Data...»): the data of the user, each a name and an expression checked as it
  is written, with the lists of the variables, the functions and the operators (decision 15).

Every change goes through the API (``orientation_set``, ``orientation_use``…), one step that undoes.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QFont, QGuiApplication
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QRadioButton,
    QSpinBox,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from ogr_ui.columns import fit_columns
from ogr_ui.dialog_size import open_at_content_size
from ogr_ui.i18n import tr
from ogr_ui.themes import theme_color
from ogr_ui.widgets.number_box import NumberBox

from ogr_infrablock.api.ops import call
from ogr_infrablock.api.ops.orientation import LIST_COLUMNS, critical_table, shown, unit_symbol, value_cell
from ogr_infrablock.core.messages import ProjectError
from ogr_infrablock.gui import questions
from ogr_infrablock.gui.actions import gate
from ogr_infrablock.gui.said import said_of, text_of

#: RF-3: the kinds of sweep (English, texts of the interface: those of the reference program)
AXIS_TEXTS = {"trend_plunge": "Trend and Plunge", "trend": "Trend only (constant Plunge)",
              "plunge": "Plunge only (constant Trend)"}
#: RF-2: the selections that are not a wedge number
WEDGE_TEXTS = {"all": "All Wedges", "perimeter": "Perimeter Wedges", "end": "End Wedges"}
#: decision 11: how the plot takes an orientation among the combinations
COMBINE_TEXTS = {"worst": "The worst combination", "best": "The best combination", "mean": "The mean of the combinations"}
#: RF-6: the critical values
CRITICAL_TEXTS = {"minimum": "Minimum", "maximum": "Maximum"}
#: decision 15: what the tabs of a datum of the user list
FUNCTION_TEXTS = {"abs": "abs(x): absolute value", "sqrt": "sqrt(x): square root", "exp": "exp(x): e to the x",
                  "ln": "ln(x): natural logarithm", "log10": "log10(x): logarithm in base 10",
                  "sin": "sin(x): sine of x degrees", "cos": "cos(x): cosine of x degrees",
                  "tan": "tan(x): tangent of x degrees", "asin": "asin(x): arc sine, in degrees",
                  "acos": "acos(x): arc cosine, in degrees", "atan": "atan(x): arc tangent, in degrees",
                  "min": "min(x, y): the smaller", "max": "max(x, y): the larger", "pow": "pow(x, y): x to the y"}
OPERATOR_TEXTS = {"+": "+ add", "-": "- subtract", "*": "* multiply", "/": "/ divide", "^": "^ power",
                  "(": "( open", ")": ") close"}
#: the internal unit of each quantity, as the variables of a datum of the user are (decision 15)
INTERNAL_UNITS = {"volume": "m³", "force": "kN", "area": "m²", "length": "m", "stress": "kPa"}


def _said(message: dict | None) -> str:
    return "" if message is None else text_of(said_of(message))


def datum_entries(data: list[dict]) -> list[tuple[str, str]]:
    """(key, text) of each datum for a drop-down, the design FS written in (B5)."""

    return [(item["key"], tr(item["text"]).format(fs=item["fs"]) if not item["user"] else item["text"])
            for item in data]


# ------------------------------------------------------------ the form of the sweep (RF-3, RF-4, RF-21)


class SweepForm(QWidget):
    """The settings of the sweep shared by the analyzer and the plot (decision 9); ``changed`` is called after each
    change; ``settings()`` gives them as ``orientation_set`` takes them; ``problem()`` says what is wrong ("" if
    nothing)."""

    def __init__(self, window, changed=None) -> None:
        super().__init__()
        self.window_ = window
        self._changed = changed
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        group = QGroupBox(tr("Tunnel Orientations"))
        grid = QGridLayout(group)
        self.axis = QComboBox()
        self.axis.setObjectName("sweep_axis")
        for key, text in AXIS_TEXTS.items():
            self.axis.addItem(tr(text), key)
        grid.addWidget(QLabel(tr("Tunnel Axis")), 0, 0)
        grid.addWidget(self.axis, 0, 1, 1, 3)
        for column, text in enumerate((tr("Min."), tr("Max."), tr("Num. Intervals")), start=1):
            grid.addWidget(QLabel(text), 1, column)
        self.boxes: dict[str, tuple] = {}
        for row, (key, text, low, high) in enumerate((("trend", tr("Trend (°)"), -360.0, 720.0),
                                                      ("plunge", tr("Plunge (°)"), 0.0, 90.0)), start=2):
            grid.addWidget(QLabel(text), row, 0)
            minimum, maximum = NumberBox(), NumberBox()
            for box in (minimum, maximum):
                box.setRange(low, high)
                box.setDecimals(2)
                box.setKeyboardTracking(False)
                box.valueChanged.connect(self._follow)
            intervals = QSpinBox()
            intervals.setRange(1, 360)
            intervals.setKeyboardTracking(False)
            intervals.valueChanged.connect(self._follow)
            for box, name in ((minimum, "minimum"), (maximum, "maximum"), (intervals, "intervals")):
                box.setObjectName(f"sweep_{key}_{name}")
            grid.addWidget(minimum, row, 1)
            grid.addWidget(maximum, row, 2)
            grid.addWidget(intervals, row, 3)
            self.boxes[key] = (minimum, maximum, intervals)
        layout.addWidget(group)
        form = QFormLayout()
        self.wedges = QComboBox()
        self.wedges.setObjectName("sweep_wedges")
        for key, text in WEDGE_TEXTS.items():
            self.wedges.addItem(tr(text), key)
        for number in range(1, 11):
            self.wedges.addItem(tr("Wedge {number}").format(number=number), number)
        form.addRow(tr("Wedge Selection"), self.wedges)
        layout.addLayout(form)
        self.every = QCheckBox(tr("Consider All Joint Combinations"))
        self.every.setObjectName("sweep_every")
        layout.addWidget(self.every)
        self.cost = QLabel()
        self.cost.setObjectName("sweep_cost")
        self.cost.setWordWrap(True)
        layout.addWidget(self.cost)
        self.problem_label = QLabel()
        self.problem_label.setObjectName("sweep_problem")
        self.problem_label.setWordWrap(True)
        self.problem_label.setStyleSheet(f"color: {theme_color('error')};")
        layout.addWidget(self.problem_label)
        self.axis.currentIndexChanged.connect(self._follow)
        self.wedges.currentIndexChanged.connect(self._follow)
        self.every.toggled.connect(self._follow)
        self._one = None
        self._filling = False
        self.set_values()

    def set_values(self) -> None:
        """The settings of the project."""

        got = self.window_.run("orientation_get", estimate=True)
        if got is None:
            return
        self._one = got["estimate"]["one"]
        part = got["orientation"]
        self._filling = True
        try:
            self.axis.setCurrentIndex(self.axis.findData(part["axis"]))
            for key in ("trend", "plunge"):
                minimum, maximum, intervals = self.boxes[key]
                minimum.setValue(part[key]["minimum"])
                maximum.setValue(part[key]["maximum"])
                intervals.setValue(part[key]["intervals"])
            self.wedges.setCurrentIndex(self.wedges.findData(part["wedges"]))
            self.every.setChecked(part["all_combinations"])
        finally:
            self._filling = False
        self._follow()

    def settings(self) -> dict:
        out = {"axis": self.axis.currentData(), "wedges": self.wedges.currentData(),
               "all_combinations": self.every.isChecked()}
        for key in ("trend", "plunge"):
            minimum, maximum, intervals = self.boxes[key]
            out[key] = {"minimum": minimum.value(), "maximum": maximum.value(), "intervals": intervals.value()}
        return out

    def problem(self) -> str:
        return self.problem_label.text()

    def _follow(self, *_args) -> None:
        """B6 and RF-21 as the form is written: the kinds a shaft cannot sweep, the box of the combinations with three
        joints, what is wrong and what it would cost."""

        if self._filling:
            return
        project = self.window_.document.project
        shaft = project.section("analysis").shaft
        model = self.axis.model()
        for index in range(self.axis.count()):
            item = model.item(index)
            plunge = self.axis.itemData(index) != "trend"
            item.setEnabled(not (shaft and plunge))
            item.setToolTip(tr("In a vertical shaft only the trend is swept: the plunge is 90°")
                            if shaft and plunge else "")
        axis = self.axis.currentData()
        for key in ("trend", "plunge"):
            used = axis == "trend_plunge" or axis == key
            for box in self.boxes[key]:
                box.setEnabled(used)
                box.setToolTip("" if used else tr("Not swept: the axis of the model gives this angle"))
        three = project.section("joints").count <= 3
        self.every.setEnabled(not three)
        self.every.setToolTip(tr("There are three joints: one combination only") if three else "")
        try:
            got = call(self.window_.app.workspace, "orientation_get", project_id=self.window_.project_id,
                       estimate=True, settings=self.settings(), one=self._one)
        except ProjectError as error:
            self.problem_label.setText(text_of(error.said))
            self.problem_label.setVisible(True)
            self.cost.setText("")
        else:
            self.problem_label.setText("")
            self.problem_label.setVisible(False)
            estimate = got["estimate"]
            self.cost.setText(tr("{calculations} calculations of the wedges: about {seconds} s").format(
                calculations=estimate["calculations"], seconds=f"{max(1.0, estimate['seconds']):.0f}"))
        if self._changed is not None:
            self._changed()


# ------------------------------------------------------------ «Tunnel Axis Plot Settings...» (RF-3, RF-4, RF-10, RF-18)


class AxisPlotSettingsDialog(QDialog):
    """Not modal; «Apply» and «OK» put the settings in the model in one step «Tunnel orientation settings»."""

    def __init__(self, window) -> None:
        super().__init__(window)
        self.window_ = window
        self.setWindowTitle(tr("Tunnel Axis Plot Settings"))
        layout = QVBoxLayout(self)
        self.form = SweepForm(window, self._check)
        layout.addWidget(self.form)
        combine = QFormLayout()
        self.combine = QComboBox()
        self.combine.setObjectName("plot_combine")
        for key, text in COMBINE_TEXTS.items():
            self.combine.addItem(tr(text), key)
        combine.addRow(tr("With every combination, each orientation shows"), self.combine)
        layout.addLayout(combine)
        group = QGroupBox(tr("Alignment drawn over the plot"))
        inside = QVBoxLayout(group)
        self.trace = QTableWidget(0, 3)
        self.trace.setObjectName("plot_trace")
        self.trace.setHorizontalHeaderLabels([tr("Trend (°)"), tr("Plunge (°)"), tr("Label")])
        self.trace.setMinimumHeight(110)
        fit_columns(self.trace)  # change of 2026-12-17: each column whole (ogr_ui.columns)
        self.trace.itemChanged.connect(lambda _item: self._check())
        inside.addWidget(self.trace)
        row = QHBoxLayout()
        self.add_point = QPushButton(tr("Add Point"))
        self.add_point.clicked.connect(lambda: self.add_trace_point(0.0, 0.0, ""))
        self.delete_point = QPushButton(tr("Delete Point"))
        self.delete_point.clicked.connect(self._delete_point)
        row.addWidget(self.add_point)
        row.addWidget(self.delete_point)
        row.addStretch(1)
        inside.addLayout(row)
        layout.addWidget(group)
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Apply
                                        | QDialogButtonBox.StandardButton.Cancel
                                        | QDialogButtonBox.StandardButton.RestoreDefaults)
        for which, text in ((QDialogButtonBox.StandardButton.Ok, "OK"), (QDialogButtonBox.StandardButton.Apply, "Apply"),
                            (QDialogButtonBox.StandardButton.Cancel, "Cancel"),
                            (QDialogButtonBox.StandardButton.RestoreDefaults, "Defaults")):
            self.buttons.button(which).setText(tr(text))
        self.buttons.accepted.connect(self._ok)
        self.buttons.rejected.connect(self.close)
        self.buttons.button(QDialogButtonBox.StandardButton.Apply).clicked.connect(self.apply)
        self.buttons.button(QDialogButtonBox.StandardButton.RestoreDefaults).clicked.connect(self.defaults)
        layout.addWidget(self.buttons)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.follow_model()
        open_at_content_size(self, QSize(560, 600))

    def follow_model(self) -> None:
        part = self.window_.document.project.section("orientation")
        self.combine.setCurrentIndex(self.combine.findData(part.combine))
        self.trace.blockSignals(True)
        self.trace.setRowCount(0)
        for point in part.trace:
            self._add_row(point.trend, point.plunge, point.label)
        self.trace.blockSignals(False)
        self._check()

    def _add_row(self, trend: float, plunge: float, label: str) -> None:
        row = self.trace.rowCount()
        self.trace.insertRow(row)
        for column, value in enumerate((f"{trend:g}", f"{plunge:g}", label)):
            self.trace.setItem(row, column, QTableWidgetItem(value))

    def add_trace_point(self, trend: float, plunge: float, label: str) -> None:
        self.trace.blockSignals(True)
        self._add_row(trend, plunge, label)
        self.trace.blockSignals(False)
        self._check()

    def _delete_point(self) -> None:
        row = self.trace.currentRow()
        if row >= 0:
            self.trace.removeRow(row)
            self._check()

    def trace_points(self) -> list[dict] | None:
        """RF-18: the points of the table, None when a number cannot be read."""

        out = []
        for row in range(self.trace.rowCount()):
            cells = [self.trace.item(row, c).text() if self.trace.item(row, c) else "" for c in range(3)]
            try:
                out.append({"trend": float(cells[0]), "plunge": float(cells[1]), "label": cells[2]})
            except ValueError:
                return None
        return out

    def settings(self) -> dict:
        return {**self.form.settings(), "combine": self.combine.currentData(), "trace": self.trace_points() or []}

    def _check(self) -> None:
        """B6: what is wrong said, and «OK» and «Apply» grey with it."""

        if not hasattr(self, "buttons"):
            return
        problem = self.form.problem()
        if not problem and self.trace_points() is None:
            problem = tr("A point of the alignment has a trend or a plunge that is not a number")
        if not problem:
            try:
                call(self.window_.app.workspace, "orientation_get", project_id=self.window_.project_id,
                     settings={"trace": self.trace_points()})
            except ProjectError as error:
                problem = text_of(error.said)
        for which in (QDialogButtonBox.StandardButton.Ok, QDialogButtonBox.StandardButton.Apply):
            button = self.buttons.button(which)
            button.setEnabled(not problem)
            button.setToolTip(problem)
        self.form.problem_label.setText(problem)
        self.form.problem_label.setVisible(bool(problem))

    def apply(self) -> bool:
        done = self.window_.run("orientation_set", **self.settings())
        if done is None:
            return False
        self.window_.refresh()
        return True

    def _ok(self) -> None:
        if self.apply():
            self.close()

    def defaults(self) -> None:
        """The settings of a new project (trend 0–360° in 36, plunge 0–90° in 9, every wedge…), not applied yet."""

        from ogr_infrablock.core.orientation.model import Orientation, write_range

        default = Orientation()
        form = self.form
        form._filling = True
        try:
            form.axis.setCurrentIndex(form.axis.findData(default.axis))
            for key, value in (("trend", default.trend), ("plunge", default.plunge)):
                written = write_range(value)
                minimum, maximum, intervals = form.boxes[key]
                minimum.setValue(written["minimum"])
                maximum.setValue(written["maximum"])
                intervals.setValue(written["intervals"])
            form.wedges.setCurrentIndex(form.wedges.findData(default.wedges))
            form.every.setChecked(default.all_combinations)
        finally:
            form._filling = False
        self.combine.setCurrentIndex(self.combine.findData(default.combine))
        form._follow()


# ------------------------------------------------------------ «Tunnel Orientation Analyzer...» (RF-6 to RF-9, RF-20)


class OrientationAnalyzer(QDialog):
    """Not modal. The list comes from the API (``orientation_critical``); it says when it is out of date (RF-9)."""

    def __init__(self, window) -> None:
        super().__init__(window)
        self.window_ = window
        self.found: dict | None = None
        self.setWindowTitle(tr("Tunnel Orientation Analyzer"))
        layout = QVBoxLayout(self)
        splitter = QSplitter()
        left = QWidget()
        side = QVBoxLayout(left)
        side.setContentsMargins(0, 0, 0, 0)
        group = QGroupBox(tr("Critical Data"))
        form = QFormLayout(group)
        self.datum = QComboBox()
        self.datum.setObjectName("analyzer_datum")
        form.addRow(tr("Data Type"), self.datum)
        row = QHBoxLayout()
        self.critical = {}
        for key, text in CRITICAL_TEXTS.items():
            button = QRadioButton(tr(text))
            button.setObjectName(f"analyzer_{key}")
            row.addWidget(button)
            self.critical[key] = button
        self.critical["minimum"].setChecked(True)
        form.addRow(tr("Critical Value"), row)
        self.following = QSpinBox()
        self.following.setObjectName("analyzer_following")
        self.following.setRange(0, 1000)
        self.following.setValue(10)
        self.following.setToolTip(tr("The orientations listed after those of the critical value, by value"))
        form.addRow(tr("Also the next"), self.following)
        side.addWidget(group)
        self.form = SweepForm(window, self._gate)
        side.addWidget(self.form)
        self.compute_button = QPushButton(tr("Compute Critical Orientations"))
        self.compute_button.setObjectName("compute_critical_orientations")
        self.compute_button.clicked.connect(self.compute)
        side.addWidget(self.compute_button)
        side.addStretch(1)
        splitter.addWidget(left)
        right = QWidget()
        inside = QVBoxLayout(right)
        inside.setContentsMargins(0, 0, 0, 0)
        self.table = QTableWidget()
        self.table.setObjectName("analyzer_table")
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.itemSelectionChanged.connect(self._gate)
        fit_columns(self.table)  # change of 2026-12-17: each column whole (ogr_ui.columns)
        inside.addWidget(self.table, 1)
        self.critical_label = QLabel()
        self.critical_label.setObjectName("analyzer_critical")
        self.critical_label.setWordWrap(True)
        inside.addWidget(self.critical_label)
        self.state = QLabel()
        self.state.setObjectName("analyzer_state")
        self.state.setWordWrap(True)
        self.state.setStyleSheet(f"color: {theme_color('error')};")
        inside.addWidget(self.state)
        self.note = QLabel()
        self.note.setObjectName("analyzer_note")
        self.note.setWordWrap(True)
        inside.addWidget(self.note)
        splitter.addWidget(right)
        left.setMaximumWidth(500)
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([480, 520])
        layout.addWidget(splitter, 1)
        row = QHBoxLayout()
        self.use_button = QPushButton(tr("Use"))
        self.use_button.setObjectName("analyzer_use")
        self.use_button.clicked.connect(self.use_selected)
        self.copy_button = QPushButton(tr("Copy List"))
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
        layout.addLayout(row)
        self.datum.currentIndexChanged.connect(self.show_rows)
        self.following.valueChanged.connect(self.show_rows)
        for button in self.critical.values():
            button.toggled.connect(lambda on: self.show_rows() if on else None)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self._fill_data()
        self.follow_model()
        open_at_content_size(self, QSize(980, 560))

    def _fill_data(self) -> None:
        chosen = self.datum.currentData() or "max_pressure"
        self.datum.blockSignals(True)
        self.datum.clear()
        for key, text in datum_entries(self.window_.orientation_data()):
            self.datum.addItem(text, key)
        index = self.datum.findData(chosen)
        self.datum.setCurrentIndex(index if index >= 0 else self.datum.findData("max_pressure"))
        self.datum.blockSignals(False)

    def critical_value(self) -> str:
        return "minimum" if self.critical["minimum"].isChecked() else "maximum"

    def follow_model(self) -> None:
        """The data of the model and the list again (RF-9: out of date when the model has changed)."""

        self._fill_data()
        self.show_rows()

    def compute(self) -> bool:
        """RF-6: the settings of the form in the model (one step, when they changed), the sweep in the background with
        progress and Cancel, then the list."""

        if self.form.problem():
            return False
        if self.window_.run("orientation_set", **self.form.settings()) is None:
            return False
        done = self.window_.compute_orientations()
        self.show_rows()
        return done

    def show_rows(self, *_args) -> None:
        """RF-6, RF-7, RF-20: the list of the datum and critical value chosen (the critical rows first, in bold)."""

        window = self.window_
        self.found = None
        reason = window.orientation_reason()
        if not reason:
            self.found = window.run("orientation_critical", datum=self.datum.currentData(),
                                    critical=self.critical_value(), following=self.following.value())
        found = self.found
        self.table.setSortingEnabled(False)
        self.table.clear()
        if found is None:
            self.table.setColumnCount(0)
            self.table.setRowCount(0)
            missing = window.orientation_state().value == "missing"
            self.critical_label.setText(tr("Press Compute Critical Orientations") if missing or not reason else reason)
            self.state.setText("")
            self.note.setText("")
            self._gate()
            return
        units, datum, quantity = found["units"], found["datum"], found["quantity"]
        symbol = unit_symbol(quantity, units)
        title = self.datum.currentText()
        headers = [tr(c) for c in LIST_COLUMNS] + [f"{title} ({symbol})" if symbol else title]
        self.table.setColumnCount(len(headers))
        self.table.setHorizontalHeaderLabels(headers)
        self.table.setRowCount(len(found["rows"]))
        bold = QFont(self.table.font())
        bold.setBold(True)
        for r, row in enumerate(found["rows"]):
            value = row["value"]
            cells = [(row["combination"], str(row["combination"])),
                     (row["combination"], ", ".join(str(n) for n in row["joints"])),
                     (row["trend"], f"{row['trend']:.2f}"), (row["plunge"], f"{row['plunge']:.2f}"),
                     (value, value_cell(value, datum, None, units, tr) if quantity is None
                      else f"{shown(value, quantity, units):.6g}")]
            for c, (sort_value, text) in enumerate(cells):
                item = QTableWidgetItem(text)
                item.setData(Qt.ItemDataRole.UserRole, row)
                item.setData(Qt.ItemDataRole.EditRole, sort_value if c != 1 else text)
                item.setText(text)
                if row["critical"]:
                    item.setFont(bold)
                    item.setToolTip(tr("Critical value"))
                self.table.setItem(r, c, item)
        self.table.setSortingEnabled(True)
        if found["critical_value"] is None:
            self.critical_label.setText(tr("No orientation has a value of this datum"))
        else:
            count = sum(1 for row in found["rows"] if row["critical"])
            value = value_cell(found["critical_value"], datum, quantity, units, tr)
            self.critical_label.setText(tr("{critical} value: {value}, in {count} orientations and combinations (in "
                                           "bold)").format(critical=tr(CRITICAL_TEXTS[found["critical"]]), value=value,
                                                           count=count))
        self.state.setText(tr("Out of date: the model has changed since the orientations were computed")
                           if found["state"] == "stale" else "")
        self.state.setVisible(bool(self.state.text()))
        self.note.setText(_said(found["note"]))
        self.note.setVisible(bool(self.note.text()))
        self._gate()

    def selected_row(self) -> dict | None:
        items = self.table.selectedItems() if hasattr(self, "table") else []
        return items[0].data(Qt.ItemDataRole.UserRole) if items else None

    def _gate(self) -> None:
        if not hasattr(self, "use_button"):
            return
        problem = self.form.problem()
        gate(self.compute_button, not problem, problem)
        has_rows = self.found is not None and bool(self.found["rows"])
        for button in (self.copy_button, self.export_button):
            gate(button, has_rows, tr("Compute the critical orientations first"))
        gate(self.use_button, self.selected_row() is not None, tr("Choose a row of the list first"))

    def use_selected(self) -> None:
        """RF-8: the orientation and the combination of the row in the model, one step «Use orientation»."""

        row = self.selected_row()
        if row is None:
            return
        if self.window_.run("orientation_use", trend=row["trend"], plunge=row["plunge"], combination=row["joints"],
                            compute=False) is not None:
            self.window_.changed()

    def copy(self) -> None:
        if self.found is None:
            return
        QGuiApplication.clipboard().setText(critical_table(self.found, tr))
        self.window_.statusBar().showMessage(tr("The list of orientations is on the clipboard"), 5000)

    def export(self, path: str | None = None) -> bool:
        """RF-7: the list as CSV, in the units of the project; the path is asked for unless given."""

        if self.found is None:
            return False
        if not path:
            path = questions.save_table_path(self, tr("Critical orientations"))  # spec 014, RF-16
            if not path:
                return False
        done = self.window_.run("orientation_export", path=str(path), what="list", datum=self.datum.currentData(),
                                critical=self.critical_value(), following=self.following.value())
        if done is None:
            return False
        self.window_.statusBar().showMessage(tr("Exported to {name}").format(name=Path(path).name), 5000)
        return True


# ------------------------------------------------------------ «Axis Plot User Data...» (RF-17)


class UserDataDialog(QDialog):
    """Not modal. The list of the data of the user and the editor of one: its name, its expression checked as it is
    written (``user_data_check``) and the tabs of the variables (with their internal unit), the functions and the
    operators; a double click writes one into the expression. «Save» and «Delete» are one step each."""

    def __init__(self, window) -> None:
        super().__init__(window)
        self.window_ = window
        self.editing: str | None = None
        self.setWindowTitle(tr("User Data"))
        layout = QHBoxLayout(self)
        left = QVBoxLayout()
        left.addWidget(QLabel(tr("Existing User Data")))
        self.list = QListWidget()
        self.list.setObjectName("user_data_list")
        self.list.currentItemChanged.connect(self._chosen)
        left.addWidget(self.list, 1)
        row = QHBoxLayout()
        self.new_button = QPushButton(tr("New"))
        self.new_button.clicked.connect(self.new)
        self.delete_button = QPushButton(tr("Delete"))
        self.delete_button.clicked.connect(self.delete)
        row.addWidget(self.new_button)
        row.addWidget(self.delete_button)
        left.addLayout(row)
        layout.addLayout(left, 1)
        right = QVBoxLayout()
        form = QFormLayout()
        self.name = QLineEdit()
        self.name.setObjectName("user_data_name")
        self.expression = QLineEdit()
        self.expression.setObjectName("user_data_expression")
        form.addRow(tr("Name"), self.name)
        form.addRow(tr("Equation"), self.expression)
        right.addLayout(form)
        self.check = QLabel()
        self.check.setObjectName("user_data_check")
        self.check.setWordWrap(True)
        right.addWidget(self.check)
        self.tabs = QTabWidget()
        self.variables = self._list("user_data_variables")
        for item in self.window_.orientation_data():
            if item["user"]:
                continue
            unit = INTERNAL_UNITS.get(item["quantity"], "")
            text = tr(item["text"]).format(fs=item["fs"])
            entry = QListWidgetItem(f"{item['key']} — {text}" + (f" ({unit})" if unit else ""))
            entry.setData(Qt.ItemDataRole.UserRole, item["key"])
            self.variables.addItem(entry)
        for key, text in (("trend", tr("Trend of the axis (°)")), ("plunge", tr("Plunge of the axis (°)"))):
            entry = QListWidgetItem(f"{key} — {text}")
            entry.setData(Qt.ItemDataRole.UserRole, key)
            self.variables.addItem(entry)
        self.functions = self._list("user_data_functions")
        for key, text in FUNCTION_TEXTS.items():
            entry = QListWidgetItem(tr(text))
            entry.setData(Qt.ItemDataRole.UserRole, key + "(")
            self.functions.addItem(entry)
        self.operators = self._list("user_data_operators")
        for key, text in OPERATOR_TEXTS.items():
            entry = QListWidgetItem(tr(text))
            entry.setData(Qt.ItemDataRole.UserRole, key)
            self.operators.addItem(entry)
        self.tabs.addTab(self.variables, tr("Variables"))
        self.tabs.addTab(self.functions, tr("Functions"))
        self.tabs.addTab(self.operators, tr("Operators"))
        right.addWidget(self.tabs, 1)
        row = QHBoxLayout()
        self.save_button = QPushButton(tr("Save"))
        self.save_button.setObjectName("user_data_save")
        self.save_button.clicked.connect(self.save)
        row.addWidget(self.save_button)
        row.addStretch(1)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.button(QDialogButtonBox.StandardButton.Close).setText(tr("Close"))
        buttons.rejected.connect(self.close)
        row.addWidget(buttons)
        right.addLayout(row)
        layout.addLayout(right, 2)
        self.name.textChanged.connect(self.validate)
        self.expression.textChanged.connect(self.validate)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.follow_model()
        open_at_content_size(self, QSize(760, 480))

    def _list(self, name: str) -> QListWidget:
        widget = QListWidget()
        widget.setObjectName(name)
        widget.itemDoubleClicked.connect(self.insert)
        return widget

    def follow_model(self) -> None:
        user = self.window_.document.project.section("orientation").user_data
        current = self.editing
        self.list.blockSignals(True)
        self.list.clear()
        for datum in user:
            item = QListWidgetItem(f"{datum.name}: {datum.expression}")
            item.setData(Qt.ItemDataRole.UserRole, datum.name)
            self.list.addItem(item)
            if datum.name == current:
                self.list.setCurrentItem(item)
        self.list.blockSignals(False)
        if current is not None and all(d.name != current for d in user):
            self.editing = None
        gate(self.delete_button, self.editing is not None, tr("Choose a datum of the list first"))
        self.validate()

    def _chosen(self, item, _previous=None) -> None:
        if item is None:
            return
        name = item.data(Qt.ItemDataRole.UserRole)
        datum = self.window_.document.project.section("orientation").user_datum(name)
        if datum is None:
            return
        self.editing = name
        self.name.setText(datum.name)
        self.expression.setText(datum.expression)
        gate(self.delete_button, True, "")

    def new(self) -> None:
        self.editing = None
        self.list.clearSelection()
        self.name.setText("")
        self.expression.setText("")
        gate(self.delete_button, False, tr("Choose a datum of the list first"))
        self.name.setFocus()

    def insert(self, item) -> None:
        """A variable, a function or an operator written at the cursor of the expression."""

        self.expression.insert(item.data(Qt.ItemDataRole.UserRole))
        self.expression.setFocus()

    def validate(self, *_args) -> bool:
        """Decision 15: the name and the expression checked as they are written; «Save» grey with the reason."""

        if not hasattr(self, "save_button"):
            return False
        name, expression = self.name.text().strip(), self.expression.text()
        if not name and not expression.strip():
            self.check.setText(tr("Write a name and an equation of the data"))
            gate(self.save_button, False, self.check.text())
            return False
        got = call(self.window_.app.workspace, "user_data_check", project_id=self.window_.project_id,
                   expression=expression, datum=name, previous=self.editing)
        if got["valid"]:
            self.check.setText(tr("Valid equation"))
            self.check.setStyleSheet("")
        else:
            # the field of the dialog instead of its path in the file
            error = dict(got["error"])
            field = tr("Name") if str(got["path"]).endswith(".name") else tr("Equation")
            error["fields"] = {**error["fields"], "path": field}
            self.check.setText(_said(error))
            self.check.setStyleSheet(f"color: {theme_color('error')};")
        gate(self.save_button, got["valid"], self.check.text())
        return got["valid"]

    def save(self) -> bool:
        """The datum written (a new one, or the one chosen changed), one step «Tunnel orientation settings»."""

        if not self.validate():
            return False
        user = [{"name": d.name, "expression": d.expression}
                for d in self.window_.document.project.section("orientation").user_data]
        entry = {"name": self.name.text().strip(), "expression": self.expression.text()}
        if self.editing is not None:
            user = [entry if d["name"] == self.editing else d for d in user]
        else:
            user.append(entry)
        if self.window_.run("orientation_set", user_data=user) is None:
            return False
        self.editing = entry["name"]
        self.window_.refresh()
        self.follow_model()
        return True

    def delete(self) -> bool:
        if self.editing is None:
            return False
        user = [{"name": d.name, "expression": d.expression}
                for d in self.window_.document.project.section("orientation").user_data if d.name != self.editing]
        if self.window_.run("orientation_set", user_data=user) is None:
            return False
        self.new()
        self.window_.refresh()
        self.follow_model()
        return True
