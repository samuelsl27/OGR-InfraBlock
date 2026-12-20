# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""«Joints → Import Joints...» (spec 004, RF-27; plan, «Menú "Juntas"»).

A dialog that is not modal: the file chosen (a file of the stereonet program, recognised by its content, or
a CSV table), what it holds (its sets with their poles and mean plane, its planes and user planes, and what
was left out or is not imported, with the reasons of OGR-CoreBlock 011), what to import (sets, single
planes, user planes), whether the sets are weighted by Terzaghi, whether to replace the joints there are or
append to them, and whether a repeated plane is imported too. «Import» puts it in the project through the
API in one step «Import joints»; until it can, it is grey with the reason (B6).

Spec 012, RF-4 and decision 47 (Revision 01, R01-33): the summary gives the K of Fisher of each set, and a box,
checked by default and in both kinds of analysis, imports it as the dispersion of its joint (the table goes to Fisher
with K); grey with its reason without «Sets» or without a K. Appending, a line says what that changes in the joints
there are (``fisher_note``).
"""

from __future__ import annotations

from PySide6.QtCore import QSize
from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QRadioButton,
    QVBoxLayout,
)

from ogr_ui.dialog_size import open_at_content_size
from ogr_ui.i18n import tr
from ogr_ui.themes import theme_color

from ogr_infrablock.api.ops import call
from ogr_infrablock.core.joints.importing import fisher_note
from ogr_infrablock.core.messages import ProjectError
from ogr_infrablock.gui import questions
from ogr_infrablock.gui.joint_values import orientation_text
from ogr_infrablock.gui.said import said_of, text_of

#: what can be imported, by its key, with its English text (RF-27)
KIND_TEXTS = {"sets": "Sets", "planes": "Individual planes", "user_planes": "User planes"}


class ImportJointsDialog(QDialog):
    """Belongs to ``window`` (a :class:`~ogr_infrablock.gui.main_window.MainWindow`), which applies."""

    def __init__(self, window) -> None:
        super().__init__(window)
        self.window_ = window
        self.setWindowTitle(tr("Import Joints"))
        self.read: dict | None = None
        self._error = ""
        self.path = QLineEdit()
        self.path.setReadOnly(True)
        self.browse_button = QPushButton(tr("Browse..."))
        self.browse_button.clicked.connect(self.browse)
        self.summary = QPlainTextEdit()
        self.summary.setReadOnly(True)
        self.kinds = {key: QCheckBox(tr(text)) for key, text in KIND_TEXTS.items()}
        self.kinds["sets"].setChecked(True)
        self.weighted = QCheckBox(tr("Weighted (Terzaghi)"))
        self.weighted.setToolTip(tr("The mean plane of each set with the weights of Terzaghi for the bias of the "
                                    "lines of survey"))
        # spec 012, decision 47: the K of Fisher of each set, imported by default
        self.fisher = QCheckBox(tr("Fisher K of the sets"))
        self.fisher.setChecked(True)
        self.replace = QRadioButton(tr("Replace the joints"))
        self.append = QRadioButton(tr("Append to the joints"))
        self.replace.setChecked(True)
        self.duplicates = QCheckBox(tr("Add duplicate planes"))
        self.reason_label = QLabel()
        self.reason_label.setWordWrap(True)
        self.reason_label.setStyleSheet(f"color: {theme_color('error')};")
        self.note_label = QLabel()  # decision 47 (4): what the K changes in the joints there are
        self.note_label.setWordWrap(True)
        self.note_label.setVisible(False)
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        self.buttons.button(QDialogButtonBox.StandardButton.Ok).setText(tr("Import"))
        self.buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(tr("Cancel"))
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)

        file_line = QHBoxLayout()
        file_line.addWidget(QLabel(tr("Joint file")))
        file_line.addWidget(self.path, 1)
        file_line.addWidget(self.browse_button)
        what = QGroupBox(tr("Import"))
        what_layout = QVBoxLayout(what)
        for box in self.kinds.values():
            what_layout.addWidget(box)
        what_layout.addWidget(self.weighted)
        what_layout.addWidget(self.fisher)
        how = QGroupBox(tr("Joints of the project"))
        how_layout = QVBoxLayout(how)
        how_layout.addWidget(self.replace)
        how_layout.addWidget(self.append)
        how_layout.addWidget(self.duplicates)
        options = QHBoxLayout()
        options.addWidget(what)
        options.addWidget(how)
        layout = QVBoxLayout(self)
        layout.addLayout(file_line)
        layout.addWidget(self.summary, 1)
        layout.addLayout(options)
        layout.addWidget(self.note_label)
        layout.addWidget(self.reason_label)
        layout.addWidget(self.buttons)
        for box in (*self.kinds.values(), self.weighted, self.fisher, self.replace):
            box.toggled.connect(self._changed)
        self.gate()
        open_at_content_size(self, QSize(560, 520))

    # -------------------------------------------------------- the file

    def browse(self) -> None:
        """Choose a file and read it (``joints_import_read``): what it holds goes to the summary."""

        path = questions.open_joints_path(self.window_)
        if path:
            self.load(path)

    def load(self, path: str) -> None:
        self.path.setText(str(path))
        self._read()

    def _read(self) -> None:
        path = self.path.text()
        self.read, self._error = None, ""
        if path:
            try:
                self.read = call(self.window_.app.workspace, "joints_import_read", path=path,
                                 weighted=self.weighted.isChecked())
            except ProjectError as error:
                self._error = text_of(error.said)
        self._show()

    def _changed(self, *_args) -> None:
        if self.sender() is self.weighted and self.read is not None:
            self._read()  # the means of the sets with or without the weights
            return
        self.gate()

    def _show(self) -> None:
        read = self.read
        if read is None:
            self.summary.setPlainText(self._error)
        else:
            self.summary.setPlainText("\n".join(self._summary_lines(read)))
        available = self.available()
        for key, box in self.kinds.items():
            box.setEnabled(available.get(key, False))
            box.setToolTip("" if available.get(key, False) else tr("The file has none"))
        self.gate()

    @staticmethod
    def _summary_lines(read: dict) -> list[str]:
        lines = [tr("Sets: {count}").format(count=len(read["sets"]))]
        for joint_set in read["sets"]:
            fields = {"name": joint_set["name"], "poles": joint_set["poles"]}
            if joint_set["dip"] is None:
                line = tr("{name}: {poles} poles, mean plane {mean}").format(mean=tr("no mean plane"), **fields)
            else:
                fields["mean"] = orientation_text(joint_set["dip"], joint_set["dip_direction"])
                # spec 012, decision 47: its K of Fisher, or none (one pole, or all equal)
                k = joint_set.get("k")
                line = (tr("{name}: {poles} poles, mean plane {mean}, no Fisher K").format(**fields) if k is None
                        else tr("{name}: {poles} poles, mean plane {mean}, Fisher K {k}").format(k=f"{k:.2f}",
                                                                                                **fields))
            lines.append("  " + line)
        lines.append(tr("Planes: {count}").format(count=read["planes"]))
        lines.append(tr("User planes: {count}").format(count=len(read["user_planes"])))
        for plane in read["user_planes"]:
            lines.append(f"  {plane['label']}: {orientation_text(plane['dip'], plane['dip_direction'])}")
        for title, key in ((tr("Rows left out:"), "skipped"), (tr("Notices:"), "notices"),
                           (tr("Not imported:"), "not_imported")):
            if read[key]:
                lines.append(title)
                lines += ["  " + text_of(said_of(item)) for item in read[key]]
        return lines

    def available(self) -> dict[str, bool]:
        """What the file read has, by kind."""

        read = self.read
        if read is None:
            return {}
        return {"sets": any(s["dip"] is not None for s in read["sets"]), "planes": read["planes"] > 0,
                "user_planes": bool(read["user_planes"])}

    # -------------------------------------------------------- what to import and the gate

    def chosen(self) -> list[str]:
        available = self.available()
        return [key for key, box in self.kinds.items() if box.isChecked() and available.get(key, False)]

    def fisher_problem(self) -> str:
        """Spec 012, decision 47: why the K of Fisher cannot be imported ("" when it can): only the sets bring it, and
        a set of one pole or of equal poles has none."""

        if "sets" not in self.chosen():
            return tr("Only the sets bring it: choose Sets")
        if not any(s.get("k") is not None for s in self.read["sets"]):
            return tr("No set of the file has a Fisher K")
        return ""

    def fisher_chosen(self) -> bool:
        return self.read is not None and self.fisher.isChecked() and not self.fisher_problem()

    def values(self) -> dict:
        """What ``joints_import`` takes."""

        return {"path": self.path.text(), "kinds": self.chosen(), "weighted": self.weighted.isChecked(),
                "replace": self.replace.isChecked(), "duplicates": self.duplicates.isChecked(),
                "fisher": self.fisher_chosen()}

    def problem(self) -> str:
        if not self.path.text():
            return tr("Choose a file of joints")
        if self.read is None:
            return self._error or tr("The file cannot be read")
        if not self.chosen():
            return tr("Choose what to import from what the file has")
        return ""

    def ok_button(self):
        return self.buttons.button(QDialogButtonBox.StandardButton.Ok)

    def gate(self, *_args) -> None:
        reason = self.problem()
        self.ok_button().setEnabled(not reason)
        self.ok_button().setToolTip(reason)
        self.reason_label.setText(reason)
        self.reason_label.setVisible(bool(reason))
        self.weighted.setEnabled(self.kinds["sets"].isChecked() and self.available().get("sets", False))
        why = self.fisher_problem() if self.read is not None else tr("Choose a file of joints")
        self.fisher.setEnabled(not why)
        self.fisher.setToolTip(why or tr("Each set takes the Fisher K of its poles as the dispersion of its joint, "
                                         "and the table of orientations goes to Fisher with K"))
        note = None
        if self.fisher_chosen():
            note = fisher_note(self.window_.document.project.section("joints"), self.replace.isChecked())
        self.note_label.setText(text_of(note) if note is not None else "")
        self.note_label.setVisible(note is not None)

    def accept(self) -> None:
        """Import through the window in one step; a refusal (fewer than three joints…) stays said here."""

        if self.problem():
            return
        done = self.window_.apply_import(self.values())
        if done is None:
            self.reason_label.setText(self.window_.statusBar().currentMessage())
            self.reason_label.setVisible(True)
            return
        super().accept()
