# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""«Batch Compute...» (spec 015, RF-13 to RF-16; decisions 18 to 22).

A queue of projects and folders, the summary workbook, «Compute» in the background with its progress and Cancel, and
the log: a line per project with its state and its reason. Not modal; what is grey says why (B6).
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QDialog,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
)

from ogr_ui.background import TaskCancelled
from ogr_ui.dialog_size import open_at_content_size
from ogr_ui.i18n import tr

from ogr_infrablock.api.ops.batch import summary_name
from ogr_infrablock.core.messages import ProjectError, say
from ogr_infrablock.gui import questions
from ogr_infrablock.gui.said import text_of

PATH_ROLE = Qt.ItemDataRole.UserRole


class BatchDialog(QDialog):
    def __init__(self, window) -> None:
        super().__init__(window)
        self.window_of = window
        self.result: dict | None = None
        self.setWindowTitle(tr("Batch Compute"))
        layout = QVBoxLayout(self)
        intro = QLabel(tr("Each project of the queue is computed apart and is not changed: its workbook goes to a "
                          "folder with its name next to it, and the summary gives a row per project."))
        intro.setWordWrap(True)
        layout.addWidget(intro)
        layout.addWidget(QLabel(tr("Queue:")))
        row = QHBoxLayout()
        self.queue = QListWidget()
        self.queue.setObjectName("batch_queue")
        self.queue.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection)
        self.queue.itemSelectionChanged.connect(self._check)
        row.addWidget(self.queue, 1)
        side = QVBoxLayout()
        self.add_files_button = QPushButton(tr("Add Projects..."))
        self.add_files_button.clicked.connect(lambda: self.add_files())
        self.add_folder_button = QPushButton(tr("Add Folder..."))
        self.add_folder_button.clicked.connect(lambda: self.add_folder())
        self.remove_button = QPushButton(tr("Remove"))
        self.remove_button.clicked.connect(self.remove)
        self.clear_button = QPushButton(tr("Clear"))
        self.clear_button.clicked.connect(self.clear)
        for button in (self.add_files_button, self.add_folder_button, self.remove_button, self.clear_button):
            side.addWidget(button)
        side.addStretch(1)
        row.addLayout(side)
        layout.addLayout(row, 1)
        grid = QGridLayout()
        grid.addWidget(QLabel(tr("Summary workbook:")), 0, 0)
        self.summary = QLineEdit()
        self.summary.setObjectName("batch_summary")
        # spec 015, decision 59 (R01-28, RF-6): the name the run gives it, in the language of the window
        self.summary.setPlaceholderText(summary_name(tr))
        self.summary.setToolTip(tr("Left empty: «{name}» next to the first project").format(name=summary_name(tr)))
        grid.addWidget(self.summary, 0, 1)
        browse = QPushButton(tr("Browse..."))
        browse.clicked.connect(self._browse)
        grid.addWidget(browse, 0, 2)
        layout.addLayout(grid)
        buttons = QHBoxLayout()
        self.compute_button = QPushButton(tr("Compute"))
        self.compute_button.setObjectName("batch_compute")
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
        self.log.setObjectName("batch_log")
        self.log.setWordWrap(True)
        layout.addWidget(self.log, 1)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self._check()
        open_at_content_size(self, QSize(720, 540))

    # -------------------------------------------------------- the queue

    def paths(self) -> list[str]:
        return [self.queue.item(i).data(PATH_ROLE) for i in range(self.queue.count())]

    def _add(self, path: str, text: str) -> None:
        if path in self.paths():
            return
        item = QListWidgetItem(text)
        item.setData(PATH_ROLE, path)
        item.setToolTip(path)
        self.queue.addItem(item)

    def add_files(self, paths=None) -> None:
        for path in paths if paths is not None else questions.open_project_paths(self.window_of, self):
            self._add(str(Path(path)), Path(path).name)
        self._check()

    def add_folder(self, folder=None) -> None:
        folder = folder if folder is not None else questions.open_folder_path(self.window_of, self)
        if folder:
            self._add(str(Path(folder)), tr("{folder} (the projects of the folder)").format(folder=Path(folder).name))
        self._check()

    def remove(self) -> None:
        for item in self.queue.selectedItems():
            self.queue.takeItem(self.queue.row(item))
        self._check()

    def clear(self) -> None:
        self.queue.clear()
        self._check()

    def _browse(self) -> None:
        path = questions.save_sheet_path(self.window_of, tr("Summary Workbook"), summary_name(tr), self)
        if path:
            self.summary.setText(path)

    def _check(self) -> None:
        some = self.queue.count() > 0
        self.compute_button.setEnabled(some)
        self.compute_button.setToolTip("" if some else tr("Add projects or a folder to the queue"))
        chosen = bool(self.queue.selectedItems())
        self.remove_button.setEnabled(chosen)
        self.remove_button.setToolTip("" if chosen else tr("Choose the projects to take out of the queue"))
        self.clear_button.setEnabled(some)
        self.clear_button.setToolTip("" if some else tr("The queue is empty"))
        done = self.result is not None
        self.open_button.setEnabled(done)
        self.open_button.setToolTip("" if done else tr("Compute first"))

    # -------------------------------------------------------- the run (RF-13 to RF-16)

    def compute(self) -> dict | None:
        from ogr_infrablock.gui.automation_window import run_cancellable

        self.log.clear()
        arguments = {"paths": self.paths(), "tr": tr}
        if self.summary.text().strip():
            arguments["summary_path"] = self.summary.text().strip()
        try:
            result = run_cancellable(self.window_of, "batch_run", **arguments)
        except TaskCancelled:
            self.log.addItem(text_of(say("compute.cancelled")))
            return None
        except ProjectError as error:
            self.log.addItem(text_of(error.said))
            return None
        self.result = result
        for entry in result["projects"]:
            line = f"{entry['name']}: {entry['state_text']}"
            why = entry.get("reason") or "; ".join(entry.get("warnings") or [])
            if why:
                line += " — " + why
            self.log.addItem(line)
        if result["cancelled"]:
            self.log.addItem(text_of(say("compute.cancelled")))
        self.log.addItem(tr("Summary: {path}").format(path=result["summary"]))
        self._check()
        return result

    def open_folder(self) -> None:
        if self.result is not None:
            questions.reveal(Path(self.result["summary"]).parent)
