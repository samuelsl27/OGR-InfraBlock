# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""«Automate from Spreadsheet...» (spec 015, RF-17 to RF-23; decisions 23 to 33).

The data of the project that can vary, by groups, with their value and unit (those the project does not use now in
italics, with a note under the list that says what the italics mean and, in the tip of the row, why and what to turn
on: Revision 01, R01-29, decision 57); the data of each wedge the results give; «Write Template...» (which says the
data chosen that the project does not use); the sheet to compute; where the results go, «Save each case as a
project», «All joint combinations» (the italics of every combination) and the folder of results; «Compute» in the
background with its progress and Cancel; the log. Not modal; what is grey says why (B6).
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QRadioButton,
    QSplitter,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from ogr_ui.background import TaskCancelled
from ogr_ui.dialog_size import open_at_content_size
from ogr_ui.i18n import tr

from ogr_infrablock.core.messages import ProjectError, say, said_of
from ogr_infrablock.core.wedges.fields import FIELDS
from ogr_infrablock.gui.wedge_fields import design_text, field_tip
from ogr_infrablock.gui import questions
from ogr_infrablock.gui.said import text_of

KEY_ROLE = Qt.ItemDataRole.UserRole


class AutomationDialog(QDialog):
    def __init__(self, window, data: dict, joints: int) -> None:
        super().__init__(window)
        self.window_of = window
        self.data = data
        self.result: dict | None = None
        self.setWindowTitle(tr("Automate from Spreadsheet"))
        layout = QVBoxLayout(self)
        intro = QLabel(tr("Each row of the sheet is a case of this project with the values it gives; the project does "
                          "not change. Choose the data that vary, write the template, fill a row per case and compute "
                          "it. The values are in the units of the project."))
        intro.setWordWrap(True)
        layout.addWidget(intro)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        # the data that vary (RF-17), with the button of the template below them (RF-18)
        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.addWidget(QLabel(tr("Data that vary:")))
        self.tree = QTreeWidget()
        self.tree.setObjectName("automation_data")
        self.tree.setHeaderLabels([tr("Datum"), tr("Value"), tr("Unit")])
        self.items: dict[str, QTreeWidgetItem] = {}
        self._fill_tree()
        self.tree.itemChanged.connect(lambda *_: self._check())
        left_layout.addWidget(self.tree, 1)
        # R01-29, decision 57 (RF-3): what the italics mean
        self.italics_note = QLabel(tr("In italics: data the project does not use now (their tip says why and what to "
                                      "change). A row of the sheet that gives one of them a value other than the "
                                      "project's is not computed."))
        self.italics_note.setObjectName("automation_italics")
        self.italics_note.setWordWrap(True)
        note_font = self.italics_note.font()
        note_font.setItalic(True)
        self.italics_note.setFont(note_font)
        left_layout.addWidget(self.italics_note)
        self.template_button = QPushButton(tr("Write Template..."))
        self.template_button.setObjectName("automation_template")
        self.template_button.clicked.connect(lambda: self.write_template())
        row = QHBoxLayout()
        row.addWidget(self.template_button)
        row.addStretch(1)
        left_layout.addLayout(row)
        splitter.addWidget(left)
        # the data of each wedge (RF-19) and the sheet with its options (RF-19 to RF-23)
        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.addWidget(QLabel(tr("Results of each wedge:")))
        self.fields = QListWidget()
        self.fields.setObjectName("automation_fields")
        for item in FIELDS:
            entry = QListWidgetItem(tr(item.text))
            entry.setData(KEY_ROLE, item.key)
            entry.setFlags(entry.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            entry.setCheckState(Qt.CheckState.Checked if item.key in data["default_fields"]
                                else Qt.CheckState.Unchecked)
            options = window.document.project.section("analysis")
            if item.tip or design_text(item.key, options):  # spec 005, decisions 24 and 27
                entry.setToolTip(field_tip(item, options=options))
            self.fields.addItem(entry)
        self.fields.itemChanged.connect(lambda *_: self._check())
        right_layout.addWidget(self.fields, 1)
        box = QGroupBox(tr("Compute a sheet"))
        grid = QGridLayout(box)
        grid.addWidget(QLabel(tr("Sheet:")), 0, 0)
        self.sheet = QLineEdit()
        self.sheet.setObjectName("automation_sheet")
        self.sheet.textChanged.connect(lambda *_: self._check())
        grid.addWidget(self.sheet, 0, 1)
        browse = QPushButton(tr("Browse..."))
        browse.clicked.connect(self._browse_sheet)
        grid.addWidget(browse, 0, 2)
        self.right_side = QRadioButton(tr("Results to the right of the cases"))
        self.right_side.setChecked(True)
        self.other_sheet = QRadioButton(tr("Results in another sheet"))
        grid.addWidget(self.right_side, 1, 0, 1, 3)
        grid.addWidget(self.other_sheet, 2, 0, 1, 3)
        self.save_projects = QCheckBox(tr("Save each case as a project"))
        grid.addWidget(self.save_projects, 3, 0, 1, 3)
        self.all_combinations = QCheckBox(tr("All joint combinations (a row per case and combination)"))
        many = joints > 3
        self.all_combinations.setEnabled(many)
        self.all_combinations.setToolTip("" if many else tr("With three joints there is one combination only"))
        self.all_combinations.toggled.connect(self._mark_use)
        grid.addWidget(self.all_combinations, 4, 0, 1, 3)
        grid.addWidget(QLabel(tr("Results folder:")), 5, 0)
        self.folder = QLineEdit()
        self.folder.setPlaceholderText(tr("«<sheet> results» next to the sheet"))
        grid.addWidget(self.folder, 5, 1, 1, 2)
        right_layout.addWidget(box)
        splitter.addWidget(right)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([560, 440])  # the names of the data are the longer texts
        self.splitter = splitter
        layout.addWidget(splitter, 1)
        buttons = QHBoxLayout()
        self.compute_button = QPushButton(tr("Compute"))
        self.compute_button.setObjectName("automation_compute")
        self.compute_button.clicked.connect(lambda: self.compute())
        self.open_button = QPushButton(tr("Open Results Folder"))
        self.open_button.clicked.connect(self.open_folder)
        close = QPushButton(tr("Close"))
        close.clicked.connect(self.close)
        buttons.addWidget(self.compute_button)
        buttons.addWidget(self.open_button)
        buttons.addStretch(1)
        buttons.addWidget(close)
        layout.addLayout(buttons)
        layout.addWidget(QLabel(tr("Log:")))
        self.log = QListWidget()
        self.log.setObjectName("automation_log")
        self.log.setWordWrap(True)
        self.log.setMaximumHeight(130)
        layout.addWidget(self.log)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self._check()
        open_at_content_size(self, QSize(1000, 620))

    def _fill_tree(self) -> None:
        groups: dict[str, QTreeWidgetItem] = {}
        for variable in self.data["variables"]:
            group = groups.get(variable["group"])
            if group is None:
                group = QTreeWidgetItem([_shown(variable, "group")])
                group.setFlags(group.flags() & ~Qt.ItemFlag.ItemIsUserCheckable)
                groups[variable["group"]] = group
                self.tree.addTopLevelItem(group)
            value = variable["value_in_units"]
            unit = tr("internal units") if variable["unit"] == "internal" else variable["unit"]
            item = QTreeWidgetItem([_shown(variable, "text"), "" if value is None else f"{value:.6g}", unit])
            item.setData(0, KEY_ROLE, variable["key"])
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(0, Qt.CheckState.Unchecked)
            _mark(item, variable)
            self.items[variable["key"]] = item
            group.addChild(item)
        self.tree.expandAll()
        for column in range(3):
            self.tree.resizeColumnToContents(column)
        self.tree.header().setStretchLastSection(False)
        self.tree.header().setSectionResizeMode(0, self.tree.header().ResizeMode.Stretch)

    def _mark_use(self, every: bool) -> None:
        """R01-29, decision 56: with «All joint combinations» each joint is used: the italics of the run that will be
        computed."""

        data = self.window_of.run("automation_variables", all_combinations=bool(every))
        if data is None:
            return
        self.data = data
        for variable in data["variables"]:
            item = self.items.get(variable["key"])
            if item is not None:
                _mark(item, variable)

    # -------------------------------------------------------- choices

    def chosen_keys(self) -> list[str]:
        keys = []
        for g in range(self.tree.topLevelItemCount()):
            group = self.tree.topLevelItem(g)
            for c in range(group.childCount()):
                item = group.child(c)
                if item.checkState(0) == Qt.CheckState.Checked:
                    keys.append(item.data(0, KEY_ROLE))
        return keys

    def choose(self, keys) -> None:
        wanted = set(keys)
        for g in range(self.tree.topLevelItemCount()):
            group = self.tree.topLevelItem(g)
            for c in range(group.childCount()):
                item = group.child(c)
                item.setCheckState(0, Qt.CheckState.Checked if item.data(0, KEY_ROLE) in wanted
                                   else Qt.CheckState.Unchecked)
        self._check()

    def chosen_fields(self) -> list[str]:
        return [self.fields.item(i).data(KEY_ROLE) for i in range(self.fields.count())
                if self.fields.item(i).checkState() == Qt.CheckState.Checked]

    def _check(self) -> None:
        some = bool(self.chosen_keys())
        self.template_button.setEnabled(some)
        self.template_button.setToolTip("" if some else text_of(say("automation.no_keys_chosen")))
        sheet = self.sheet.text().strip()
        reason = ""
        if not sheet:
            reason = tr("Choose the sheet to compute")
        elif not Path(sheet).is_file():
            reason = tr("The sheet is not there")
        elif not self.chosen_fields():
            reason = tr("Choose one result of each wedge at least")
        self.compute_button.setEnabled(not reason)
        self.compute_button.setToolTip(reason)
        csv = sheet.lower().endswith(".csv")
        self.other_sheet.setEnabled(not csv)
        self.other_sheet.setToolTip(text_of(say("automation.sheet_needs_xlsx")) if csv else "")
        if csv and self.other_sheet.isChecked():
            self.right_side.setChecked(True)
        done = self.result is not None
        self.open_button.setEnabled(done)
        self.open_button.setToolTip("" if done else tr("Compute first"))

    def _browse_sheet(self) -> None:
        path = questions.open_sheet_path(self.window_of, self)
        if path:
            self.sheet.setText(path)

    # -------------------------------------------------------- the template and the run

    def write_template(self, path: str | None = None) -> bool:
        """RF-18: the template of the data chosen; the sheet to compute becomes it."""

        stem = Path(self.window_of.project_name()).stem
        path = path or questions.save_sheet_path(self.window_of, tr("Write Template"), stem + " cases.xlsx", self)
        if not path:
            return False
        done = self.window_of.run("automation_template", keys=self.chosen_keys(), path=str(path), tr=tr)
        if done is None:
            return False
        self.sheet.setText(str(path))
        self.log.addItem(tr("Template written: {path}").format(path=path))
        # R01-29, decision 57: the data chosen that a row cannot change while the project does not use them
        chosen = set(self.chosen_keys())
        unused = [f"{_shown(v, 'group')} — {_shown(v, 'text')}" for v in self.data["variables"]
                  if v["key"] in chosen and not v["used"]]
        if unused:
            self.log.addItem(tr("Data chosen that the project does not use now: {names}. A row that gives one of them "
                                "a value other than the project's is not computed.").format(names=", ".join(unused)))
        return True

    def compute(self) -> dict | None:
        from ogr_infrablock.gui.automation_window import run_cancellable

        self.log.clear()
        arguments = {"project_id": self.window_of.project_id, "sheet": self.sheet.text().strip(),
                     "fields": self.chosen_fields(), "output": "sheet" if self.other_sheet.isChecked() else "right",
                     "save_projects": self.save_projects.isChecked(),
                     "all_combinations": self.all_combinations.isEnabled() and self.all_combinations.isChecked(),
                     "tr": tr}
        if self.folder.text().strip():
            arguments["results_folder"] = self.folder.text().strip()
        try:
            result = run_cancellable(self.window_of, "automation_run", **arguments)
        except TaskCancelled:
            self.log.addItem(text_of(say("compute.cancelled")))
            return None
        except ProjectError as error:
            self.log.addItem(text_of(error.said))
            return None
        self.result = result
        head = say("automation.no_errors") if not result["errors"] else say("automation.errors",
                                                                             count=len(result["errors"]))
        self.log.addItem(text_of(head))
        for message in result["errors"] + result["notes"]:
            self.log.addItem(text_of(said_of(message)))
        self.log.addItem(tr("{computed} cases computed; results: {path}").format(computed=result["computed"],
                                                                                path=result["output"]))
        self._check()
        return result

    def open_folder(self) -> None:
        if self.result is not None:
            questions.reveal(Path(self.result["output"]).parent)



def _mark(item: QTreeWidgetItem, variable: dict) -> None:
    """A datum the project does not use now in italics, with why and what to turn on in the tip of its row
    (R01-29, decision 57); one used, upright and without a tip."""

    font = item.font(0)
    font.setItalic(not variable["used"])
    tip = ""
    if not variable["used"]:
        action = variable["templates"].get("action")
        lines = [tr(variable["reason"])]
        if action:
            lines.append(tr("To use it, {action}").format(action=text_of(said_of(action))))
        tip = "\n".join(lines)
    for column in range(3):
        item.setFont(column, font)
        item.setToolTip(column, tip)


def _shown(variable: dict, part: str) -> str:
    """The group or the name of a datum in the language of the window (its English template translated, with its
    fields: the name of a property is never translated)."""

    templates = variable["templates"]
    return tr(templates[part]).format(**templates["names"])
