# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""«File → Import Properties...» (spec 001, RF-38 to RF-40, decisions 68 to 70; Revision 01, R01-34).

A dialog that is not modal: the project file chosen and, in one table, its joint, bolt and shotcrete properties to
tick, with their data in the units of this project and how each one stands against it. One whose name is taken by
another property asks, in its row, whether to add it with another name (what it starts with: nothing there changes) or
to replace the project's. Before importing it says what that changes, from the import itself, done without applying it.
«Import» puts it in the project through the API in one step; until it can, it is grey with the reason (B6).
"""

from __future__ import annotations

from PySide6.QtCore import QEvent, QSize, Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from ogr_ui.columns import fit_columns
from ogr_ui.dialog_size import open_at_content_size
from ogr_ui.i18n import tr
from ogr_ui.themes import theme_color

from ogr_infrablock.api.ops.properties import NEW, SAME, TAKEN, listed, source_of, unsaved
from ogr_infrablock.api.report.content import property_rows
from ogr_infrablock.core.messages import ProjectError
from ogr_infrablock.core.project.properties import ADD, REPLACE, Choice, import_properties
from ogr_infrablock.gui import questions
from ogr_infrablock.gui.said import text_of
from ogr_infrablock.gui.support_dialogs import swatch

#: the kinds of property, by their key, with their English text
KIND_TEXTS = {"joints": "Joint", "bolts": "Bolt", "shotcrete": "Shotcrete"}
PROPERTY, KIND, STATE, DATA = range(4)
#: the lines of the box of notes: its height does not change with them, so nothing below it moves
NOTE_LINES = 4


def data_rows(item: dict, units: str) -> list[tuple[str, str]]:
    """Every datum of a property (label, value with its unit), as the report writes them."""

    rows = property_rows(item["kind"], item["data"], units, tr)
    if item["distributions"]:
        rows = [*rows, (tr("Distributions"), str(len(item["distributions"])))]
    return rows


def short_data(item: dict, units: str) -> str:
    """What tells a property from another in one line: its model and parameters, and of the rest only what is not as in
    a property just made (no waviness, infinite, without water)."""

    data, rows = item["data"], data_rows(item, units)
    parts = [f"{label} {value}" for label, value in rows]
    if item["kind"] == "shotcrete":
        return "; ".join(parts)
    parts[0] = rows[0][1]  # the model or the type needs no label
    if item["kind"] == "joints":
        rest = len(property_rows("joints", data, units, tr))
        plain = {rest - 3: data["waviness"] == 0.0, rest - 2: data["continuity"]["type"] == "infinite",
                 rest - 1: data["water"]["type"] == "none"}
        parts = [part for index, part in enumerate(parts) if not plain.get(index, False)]
    return "; ".join(parts)


class ImportPropertiesDialog(QDialog):
    """Belongs to ``window`` (a :class:`~ogr_infrablock.gui.main_window.MainWindow`), which applies."""

    def __init__(self, window) -> None:
        super().__init__(window)
        self.window_ = window
        self.setWindowTitle(tr("Import Properties"))
        self.source = None
        self.items: list[dict] = []
        self._error = ""
        self._against = None  # the project the rows were compared with
        self._filling = False
        self.boxes: list[QCheckBox] = []  # one per row, reached with the keyboard
        self.path = QLineEdit()
        self.path.setReadOnly(True)
        self.browse_button = QPushButton(tr("Browse..."))
        self.browse_button.clicked.connect(self.browse)
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels([tr("Property"), tr("Kind"), tr("In this project"), tr("Values")])
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setWordWrap(False)
        fit_columns(self.table, elastic=(DATA,))
        self.all_button = QPushButton(tr("Select All"))
        self.all_button.clicked.connect(lambda: self._tick_all(True))
        self.none_button = QPushButton(tr("Clear All"))
        self.none_button.clicked.connect(lambda: self._tick_all(False))
        self.notes = QPlainTextEdit()
        self.notes.setReadOnly(True)
        self.notes.setFixedHeight(self.notes.fontMetrics().lineSpacing() * NOTE_LINES + 12)
        self.reason_label = QLabel()
        self.reason_label.setWordWrap(True)
        self.reason_label.setStyleSheet(f"color: {theme_color('error')};")
        self.reason_label.setMinimumHeight(self.reason_label.fontMetrics().lineSpacing() * 2)
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        self.buttons.button(QDialogButtonBox.StandardButton.Ok).setText(tr("Import"))
        self.buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(tr("Cancel"))
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)

        file_line = QHBoxLayout()
        file_line.addWidget(QLabel(tr("Project file")))
        file_line.addWidget(self.path, 1)
        file_line.addWidget(self.browse_button)
        ticks = QHBoxLayout()
        ticks.addWidget(self.all_button)
        ticks.addWidget(self.none_button)
        ticks.addStretch(1)
        layout = QVBoxLayout(self)
        layout.addLayout(file_line)
        layout.addWidget(self.table, 1)
        layout.addLayout(ticks)
        layout.addWidget(QLabel(tr("To check after importing")))
        layout.addWidget(self.notes)
        layout.addWidget(self.reason_label)
        layout.addWidget(self.buttons)
        self.gate()
        open_at_content_size(self, QSize(860, 480))

    # -------------------------------------------------------- the file

    def browse(self) -> None:
        path = questions.open_properties_path(self.window_)
        if path:
            self.load(path)

    def load(self, path: str) -> None:
        """Read the properties of the file; one that cannot be read leaves the table empty with the reason."""

        self.path.setText(str(path))
        self.source, self._error = None, ""
        QGuiApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            self.source, _ = source_of(path)
        except ProjectError as error:
            self._error = text_of(error.said)
        finally:
            QGuiApplication.restoreOverrideCursor()
        self._list()

    def project(self):
        return self.window_.document.project

    def _list(self) -> None:
        """The rows against the project as it is now; what was ticked and answered stays, by its key."""

        ticked = {(c.kind, c.key): c.if_same_name for c in self.choices()}
        project = self._against = self.project()
        self.items = listed(project, self.source) if self.source is not None else []
        self._filling = True
        self.boxes = []
        self.table.setRowCount(0)
        self.table.setRowCount(len(self.items))
        for row, item in enumerate(self.items):
            key = (item["kind"], item["key"])
            tip = "\n".join(f"{label}: {value}" for label, value in data_rows(item, project.units))
            box = QCheckBox(item["name"])
            box.setIcon(swatch(item["data"]["colour"]))
            box.setToolTip(tip)
            box.setChecked(key in ticked and item["state"] != SAME)
            box.toggled.connect(self._ticked)
            self.boxes.append(box)
            self.table.setCellWidget(row, PROPERTY, box)
            cells = [QTableWidgetItem(), QTableWidgetItem(tr(KIND_TEXTS[item["kind"]])), QTableWidgetItem(),
                     QTableWidgetItem(short_data(item, project.units))]
            for column, cell in enumerate(cells):
                cell.setToolTip(tip)
                self.table.setItem(row, column, cell)
            if item["state"] == SAME:
                for cell in cells:
                    cell.setFlags(Qt.ItemFlag.NoItemFlags)
                box.setEnabled(False)
                cells[STATE].setText(tr("Already there, the same"))
                continue
            if item["state"] == TAKEN:
                combo = QComboBox()
                combo.addItem(tr("Add as «{name}»").format(name=item["new_name"]), ADD)
                combo.addItem(tr("Replace the project's"), REPLACE)
                combo.setCurrentIndex(max(0, combo.findData(ticked.get(key))))
                combo.currentIndexChanged.connect(self.gate)
                self.table.setCellWidget(row, STATE, combo)
            else:
                cells[STATE].setText(tr("Not there yet"))
        self._filling = False
        self.gate()

    # -------------------------------------------------------- what to import

    def tick(self, row: int, on: bool = True) -> None:
        self.boxes[row].setChecked(on)

    def _tick_all(self, on: bool) -> None:
        self._filling = True
        for row, item in enumerate(self.items):
            if item["state"] != SAME:
                self.tick(row, on)
        self._filling = False
        self.gate()

    def _ticked(self, *_args) -> None:
        if not self._filling:
            self.gate()

    def answer(self, row: int) -> QComboBox | None:
        """The question of a row whose name is taken (RF-39)."""

        return self.table.cellWidget(row, STATE)

    def choices(self) -> list[Choice]:
        out = []
        for row, item in enumerate(self.items):
            if self.boxes[row].isChecked():
                combo = self.answer(row)
                out.append(Choice(item["kind"], item["key"], combo.currentData() if combo is not None else None))
        return out

    def _preview(self) -> tuple[str, list[str]]:
        """Why it cannot be imported ("" when it can) and what to check once it is. The names it will take, which
        depend on what else is ticked, go to the rows."""

        if self.source is None:
            return self._error or tr("Choose a project file"), []
        if not self.items:
            return tr("The file has no properties"), []
        choices = self.choices()
        if not choices:
            if all(item["state"] == SAME for item in self.items):
                return tr("The project already has every property of the file"), []
            return tr("Tick the properties to import"), []
        try:
            _, done, notes = import_properties(self.project(), self.source, choices)
        except ProjectError as error:
            return text_of(error.said), []
        names = {(d.kind, d.source_key): d.name for d in done}
        self._filling = True
        for row, item in enumerate(self.items):
            name = names.get((item["kind"], item["key"]))
            combo = self.answer(row)
            if combo is not None:
                shown = name if name is not None and combo.currentData() == ADD else item["new_name"]
                combo.setItemText(0, tr("Add as «{name}»").format(name=shown))
            elif item["state"] == NEW:
                renamed = name is not None and name != item["name"]
                text = tr("Add as «{name}»").format(name=name) if renamed else tr("Not there yet")
                self.table.item(row, STATE).setText(text)
        self._filling = False
        return "", [text_of(note) for note in notes]

    def ok_button(self):
        return self.buttons.button(QDialogButtonBox.StandardButton.Ok)

    def gate(self, *_args) -> None:
        reason, notes = self._preview()
        if self.source is not None and unsaved(self.window_.app.workspace, self.path.text()):
            notes.insert(0, tr("The file is open with changes that are not saved: they are not read"))
        self.ok_button().setEnabled(not reason)
        self.ok_button().setToolTip(reason)
        self.reason_label.setText(reason)
        self.notes.setPlainText("\n".join(notes))
        some = any(item["state"] != SAME for item in self.items)
        for button in (self.all_button, self.none_button):
            button.setEnabled(some)
            button.setToolTip("" if some else reason)
        for row in range(len(self.items)):
            combo = self.answer(row)
            if combo is not None:
                combo.setEnabled(self.boxes[row].isChecked())
                combo.setToolTip("" if combo.isEnabled() else tr("Tick the property to choose"))

    def event(self, event) -> bool:
        # not modal: the project may have changed since the rows were compared with it
        if event.type() == QEvent.Type.WindowActivate and self._stale():
            self._list()
        return super().event(event)

    def _stale(self) -> bool:
        return self.source is not None and self._against is not self.project()

    def accept(self) -> None:
        """Import through the window in one step; a refusal stays said here."""

        if self._stale():
            self._list()  # what the user reads is no longer what would be done: they see it again first
            return
        if not self.ok_button().isEnabled():
            return
        chosen = [{"kind": c.kind, "key": c.key, **({"if_same_name": c.if_same_name} if c.if_same_name else {})}
                  for c in self.choices()]
        done = self.window_.apply_properties(self.path.text(), chosen)
        if done is None:
            self.reason_label.setText(self.window_.statusBar().currentMessage())
            return
        super().accept()
