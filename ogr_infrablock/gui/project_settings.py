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
from ogr_infrablock.gui.factor_uses import FACTOR_USES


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


#: spec 012, RF-1: the types of analysis, by the value of the box of the probabilistic analysis
TYPE_TEXTS = {False: "Deterministic", True: "Probabilistic"}


class AnalysisPage(QWidget):
    """One box per registered analysis (RF-23, RF-24, RF-27); specs 005, 008 and 012 add theirs. Spec 012, RF-1
    (decision 2): an analysis unticked by default (the probabilistic one) is the «Analysis type» instead of a box."""

    title = "Analysis"
    changed = Signal()

    def __init__(self, settings: dict) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        self.types: dict[str, QComboBox] = {}
        form = QFormLayout()
        for key, analysis in ANALYSES.items():
            if analysis.on_demand:  # spec 013: a tool the user runs has no box
                continue
            if not analysis.default_on:
                combo = QComboBox()
                combo.setObjectName("analysis_type")
                for value, text in TYPE_TEXTS.items():
                    combo.addItem(tr(text), value)
                combo.currentIndexChanged.connect(lambda *_: self.changed.emit())
                self.types[key] = combo
                form.addRow(tr("Analysis type"), combo)
        layout.addLayout(form)
        layout.addWidget(QLabel(tr("Analyses to compute:")))
        self.boxes: dict[str, QCheckBox] = {}
        for key, analysis in ANALYSES.items():
            if analysis.default_on and not analysis.on_demand:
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
        return bool(self.boxes) or bool(self.types)

    def set_values(self, settings: dict) -> None:
        for key, box in self.boxes.items():
            box.setChecked(settings["analyses"].get(key, True))
        for key, combo in self.types.items():
            combo.setCurrentIndex(combo.findData(bool(settings["analyses"].get(key, False))))

    def probabilistic(self) -> bool:
        """Whether the type chosen is probabilistic (spec 012, RF-1)."""

        return any(bool(combo.currentData()) for combo in self.types.values())

    def values(self) -> dict:
        analyses = {key: box.isChecked() for key, box in self.boxes.items()}
        analyses.update({key: bool(combo.currentData()) for key, combo in self.types.items()})
        return {"analyses": analyses}

    def problem(self) -> str:
        if (self.boxes or self.types) and not any(self.values()["analyses"].values()):
            return say("settings.no_analysis", path=tr("Analyses")).render(tr)
        return ""


#: spec 012, RF-2: the methods of sampling, by their key
METHOD_TEXTS = {"latin_hypercube": "Latin Hypercube", "monte_carlo": "Monte Carlo"}


class _ProbabilisticPage(QWidget):
    """A page of the settings of the probabilistic analysis, grey with its reason in a deterministic one (B6)."""

    changed = Signal()

    def __init__(self) -> None:
        super().__init__()
        self.reason = QLabel()
        self.reason.setObjectName("probabilistic_reason")
        self.reason.setWordWrap(True)
        self.reason.setStyleSheet(f"color: {theme_color('muted')};")
        # spec 012, decision 50 (R01-11, RF-8): hidden, the reason keeps its place, so the fields do not move when the
        # type of analysis changes
        policy = self.reason.sizePolicy()
        policy.setRetainSizeWhenHidden(True)
        self.reason.setSizePolicy(policy)
        self.fields = QWidget()

    def follow_type(self, probabilistic: bool) -> None:
        self.fields.setEnabled(probabilistic)
        why = tr("The analysis is deterministic: choose Probabilistic in Analysis")
        # decision 50: the text stays, hidden, so that its place is the same in the two types
        self.reason.setText(why)
        self.reason.setVisible(not probabilistic)
        self.fields.setToolTip("" if probabilistic else why)

    def problem(self) -> str:
        return ""


class SamplingPage(_ProbabilisticPage):
    """Spec 012, RF-2, RF-11, RF-12: the method, the number of samples, the location dependent scaling and every
    combination."""

    title = "Sampling"

    def __init__(self, settings: dict) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.addWidget(self.reason)
        form = QFormLayout(self.fields)
        form.setContentsMargins(0, 0, 0, 0)
        self.method = QComboBox()
        self.method.setObjectName("sampling_method")
        for key, text in METHOD_TEXTS.items():
            self.method.addItem(tr(text), key)
        form.addRow(tr("Sampling method"), self.method)
        from PySide6.QtWidgets import QSpinBox

        self.samples = QSpinBox()
        self.samples.setObjectName("samples")
        self.samples.setRange(1, 100_000)
        self.samples.setSingleStep(100)
        form.addRow(tr("Number of samples"), self.samples)
        self.location = QCheckBox(tr("Location dependent scaling"))
        self.location.setObjectName("location_scaling")
        # R01-02 (spec 012, decision 46): what the box does, ticked and unticked, in a sentence read in the dialog
        said = tr("Ticked, each segment takes the least favourable of the scaled wedges that can rest on it, wherever "
                  "they lie; unticked, every scaled wedge counts on all the segments of the wedge before it was scaled.")
        self.location.setToolTip(said)
        form.addRow(self.location)
        self.location_note = QLabel(said)
        self.location_note.setObjectName("location_scaling_note")
        self.location_note.setWordWrap(True)
        form.addRow(self.location_note)
        self.combinations = QCheckBox(tr("Compute all joint combinations"))
        self.combinations.setObjectName("all_combinations")
        self.combinations.setToolTip(tr("The samples are shared among the combinations of three joints"))
        form.addRow(self.combinations)
        layout.addWidget(self.fields)
        layout.addStretch(1)
        self.set_values(settings)

    def set_values(self, settings: dict) -> None:
        data = settings.get("probabilistic") or {}
        self.method.setCurrentIndex(max(self.method.findData(data.get("method", "latin_hypercube")), 0))
        self.samples.setValue(int(data.get("samples", 10000)))
        self.location.setChecked(bool(data.get("location_scaling", True)))
        self.combinations.setChecked(bool(data.get("all_combinations", False)))

    def values(self) -> dict:
        return {"probabilistic": {"method": self.method.currentData(), "samples": self.samples.value(),
                                  "location_scaling": self.location.isChecked(),
                                  "all_combinations": self.combinations.isChecked()}}


class RandomNumbersPage(_ProbabilisticPage):
    """Spec 012, RF-3: a fixed seed (10116 by default) or a new one from the clock at each calculation."""

    title = "Random Numbers"

    def __init__(self, settings: dict) -> None:
        from PySide6.QtWidgets import QRadioButton, QSpinBox

        super().__init__()
        layout = QVBoxLayout(self)
        layout.addWidget(self.reason)
        inside = QVBoxLayout(self.fields)
        inside.setContentsMargins(0, 0, 0, 0)
        self.fixed = QRadioButton(tr("Pseudo-random (constant seed)"))
        self.fixed.setObjectName("fixed_seed")
        self.seed = QSpinBox()
        self.seed.setObjectName("seed")
        self.seed.setRange(0, 2 ** 31 - 1)
        self.random = QRadioButton(tr("Random (a new seed from the clock at each calculation)"))
        self.random.setObjectName("random_seed")
        row = QHBoxLayout()
        row.addWidget(QLabel(tr("Seed")))
        row.addWidget(self.seed)
        row.addStretch(1)
        explanation = QLabel(tr("With a constant seed every calculation gives the same numbers. A random seed is kept "
                                "with the result: give it here to repeat that calculation."))
        explanation.setWordWrap(True)
        inside.addWidget(self.fixed)
        inside.addLayout(row)
        inside.addWidget(self.random)
        inside.addWidget(explanation)
        layout.addWidget(self.fields)
        layout.addStretch(1)
        self.fixed.toggled.connect(lambda on: self.seed.setEnabled(on))
        self.set_values(settings)

    def set_values(self, settings: dict) -> None:
        seed = (settings.get("probabilistic") or {}).get("seed") or {"random": False, "value": 10116}
        self.seed.setValue(int(seed["value"]))
        (self.random if seed["random"] else self.fixed).setChecked(True)
        self.seed.setEnabled(not seed["random"])

    def values(self) -> dict:
        return {"probabilistic": {"seed": {"random": self.random.isChecked(), "value": self.seed.value()}}}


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
    over-design factor, and what each partial factor acts on (decision 25, R01-24)."""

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
        self.editor = DesignStandardEditor(mine, settings["design_standard"]["name"], factor_uses=FACTOR_USES)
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


class SummaryPage(QWidget):
    """Spec 014, RF-15 (decision 6): the summary of the project that heads its report: title, author, company, date
    (as the user writes it; «Today» writes today's) and comments. «Restore original program defaults» leaves it: it
    is no setting."""

    title = "Project Summary"
    changed = Signal()

    def __init__(self, settings: dict) -> None:
        from PySide6.QtCore import QDate
        from PySide6.QtWidgets import QLineEdit, QPlainTextEdit

        super().__init__()
        layout = QFormLayout(self)
        self.fields: dict = {}
        for key, label in (("title", tr("Project Title")), ("author", tr("Author")), ("company", tr("Company"))):
            edit = QLineEdit()
            edit.setObjectName(f"summary_{key}")
            layout.addRow(label, edit)
            self.fields[key] = edit
        row = QHBoxLayout()
        self.date = QLineEdit()
        self.date.setObjectName("summary_date")
        self.today = QPushButton(tr("Today"))
        self.today.setObjectName("summary_today")
        self.today.setToolTip(tr("Write today's date"))
        self.today.clicked.connect(lambda: self.date.setText(QDate.currentDate().toString("yyyy-MM-dd")))
        row.addWidget(self.date, 1)
        row.addWidget(self.today)
        layout.addRow(tr("Date"), row)
        self.fields["date"] = self.date
        self.comments = QPlainTextEdit()
        self.comments.setObjectName("summary_comments")
        self.comments.setTabChangesFocus(True)
        # five lines, as the summary of the reference program; the page does not push the tree of pages aside
        self.comments.setFixedHeight(self.comments.fontMetrics().lineSpacing() * 5 + 12)
        self.comments.setMinimumWidth(220)
        layout.addRow(tr("Comments"), self.comments)
        note = QLabel(tr("The summary heads the report of the project"))
        note.setWordWrap(True)
        layout.addRow(note)
        self.set_values(settings)

    def set_values(self, settings: dict) -> None:
        summary = settings.get("summary")
        if summary is None:  # the factory settings have no summary: it stays as it is
            return
        for key, edit in self.fields.items():
            edit.setText(summary.get(key, ""))
        self.comments.setPlainText(summary.get("comments", ""))

    def values(self) -> dict:
        out = {key: edit.text() for key, edit in self.fields.items()}
        out["comments"] = self.comments.toPlainText()
        return {"summary": out}

    def problem(self) -> str:
        return ""


#: the pages of the dialog, in order; each spec adds its own (spec 003: «Excavation» and «Design»; spec 014: «Project
#: Summary», last, as in the reference program)
PAGES: list[Callable[[dict], QWidget]] = [UnitsPage, AnalysisPage, ExcavationPage, DesignPage, SamplingPage,
                                          RandomNumbersPage, SummaryPage]
#: the factory settings «Restore original program defaults» puts back (RF-26; spec 003, RF-7, RF-14,
#: RF-16, RF-23: a tunnel, end wedges computed, design FS 1 and no standard; the user's standards stay)
FACTORY = {"units": unit_systems.DEFAULT_UNITS, "mode": "tunnel", "end_wedges": True, "design_fs": 1.0,
           "design_standard": {"name": "none"},
           # spec 012: deterministic; Latin Hypercube, 10 000 samples, the constant seed 10116 (the defaults of spec 001)
           "probabilistic": {"method": "latin_hypercube", "samples": 10000, "seed": {"random": False, "value": 10116},
                             "location_scaling": True, "all_combinations": False}}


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
        self.tree.setMaximumWidth(200)
        self.tree.setMinimumWidth(170)  # spec 014: a wide page (the summary) does not squeeze the names of the pages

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
            for key, value in page.values().items():
                if key == "probabilistic":  # spec 012: two pages give parts of it
                    merged.setdefault(key, {}).update(value)
                else:
                    merged[key] = value
        return merged

    def _check(self) -> None:
        """RF-24: a page that is not valid says why, and OK says it too while it is disabled; spec 012, RF-2: the pages
        of the probabilistic analysis follow its type."""

        analysis = self.page("Analysis")
        probabilistic = analysis.probabilistic() if analysis is not None else False
        for page in self.pages:
            if hasattr(page, "follow_type"):
                page.follow_type(probabilistic)
        problems = [p.problem() for p in self.pages]
        for page, problem in zip(self.pages, problems):
            if hasattr(page, "warning"):
                page.warning.setText(problem)
        first = next((p for p in problems if p), "")
        self.ok.setEnabled(not first)
        self.ok.setToolTip(first)

    def restore_factory(self) -> None:
        values = {**FACTORY, "analyses": {key: analysis.default_on for key, analysis in ANALYSES.items()
                                          if not analysis.on_demand}}
        for page in self.pages:
            page.set_values(values)
        self._check()
        self._on_forget()

    def accept(self) -> None:
        if not self.ok.isEnabled():
            return
        super().accept()

