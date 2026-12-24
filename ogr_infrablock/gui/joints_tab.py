# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The tab «Joint Orientations» of «Input Data» (spec 004, RF-1, RF-4–RF-6, RF-9–RF-13, RF-29; plan,
«Pestañas de "Datos de entrada"» and «Estereográfica del diálogo»).

The table of OGR-CoreBlock 016a (number, dip, dip direction and property; add, delete, copy, paste and
assign), the three selectors of the combination with the number and the colour of each joint, the arrows
that go through every combination with «combination k of N», what is said of parallel joints or of a
combination put back to 1-2-3, and the stereonet of OGR-CoreBlock 014 with the joints and the axis of the
tunnel, redrawn at every edit (RF-10). The tab edits its own copy: :meth:`JointsTab.values` gives what
``input_data_set`` takes.
"""

from __future__ import annotations

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from ogr_coreblock.ui.editors import JointOrientationTable, Units
from ogr_coreblock.ui.editors.fields import swatch
from ogr_coreblock.ui.stereonet import StereoLine, StereonetData, StereonetWidget, StereoPlane
from ogr_ui.i18n import tr
from ogr_ui.themes import theme_color

from ogr_infrablock.core.joints.combinations import count, parallel_pairs, position, stepped
from ogr_infrablock.core.joints.model import MINIMUM_JOINTS, Joint, Joints
from ogr_infrablock.gui.joint_values import joint_colour, joints_of, rows_of
from ogr_infrablock.gui.said import text_of

#: RF-10: the stereonet of the tab is at least this big, so that it reads at 1366×768
NET_SIZE = QSize(300, 300)


class JointTable(JointOrientationTable):
    """The table of OGR-CoreBlock that says which rows it is about to delete (RF-5): its command «delete»
    calls ``self.delete_rows``, so the combination can follow its joints before ``changed`` is emitted."""

    rows_removing = Signal(list)

    def delete_rows(self) -> None:
        rows = self.selected_rows()
        if rows:
            self.rows_removing.emit(rows)
        super().delete_rows()


class JointsTab(QWidget):
    """``data`` is ``joints_get(...)["joints"]``; ``properties`` the editor's (:func:`properties_of`);
    ``axis`` (trend, plunge) the one the calculation uses (spec 003)."""

    changed = Signal()

    def __init__(self, data: dict, properties, axis: tuple[float, float], units: Units | None = None,
                 parent=None) -> None:
        super().__init__(parent)
        self.combination: tuple[int, int, int] = tuple(data["combination"])
        self._axis = tuple(axis)
        self._reset_note = ""
        self.table = JointTable(units=units)
        self.table.set_properties(properties)
        self.table.set_rows(rows_of(data))

        self.selectors = [QComboBox() for _ in range(3)]
        self.previous = QToolButton()
        self.next = QToolButton()
        for button, step in ((self.previous, -1), (self.next, 1)):
            button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)
            button.clicked.connect(lambda _checked=False, s=step: self.step(s))
        self.count_label = QLabel()
        self.note = QLabel()
        self.note.setWordWrap(True)
        self.show_unused = QCheckBox()
        self.show_unused.setChecked(True)
        self.stereonet = StereonetWidget()
        self.stereonet.setMinimumSize(NET_SIZE)
        self.stereonet.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        self.combination_box = QGroupBox()
        line = QHBoxLayout()
        self._and = [QLabel(), QLabel()]
        for index, selector in enumerate(self.selectors):
            line.addWidget(selector)
            if index < 2:
                line.addWidget(self._and[index])
        line.addStretch(1)
        arrows = QHBoxLayout()
        arrows.addWidget(self.previous)
        arrows.addWidget(self.next)
        arrows.addWidget(self.count_label, 1)
        inside = QVBoxLayout(self.combination_box)
        inside.addLayout(line)
        inside.addLayout(arrows)
        left = QVBoxLayout()
        left.addWidget(self.table, 1)
        left.addWidget(self.combination_box)
        left.addWidget(self.note)
        right = QVBoxLayout()
        right.addWidget(self.stereonet, 1)
        right.addWidget(self.show_unused)
        layout = QHBoxLayout(self)
        layout.addLayout(left, 3)
        layout.addLayout(right, 2)

        self.table.rows_removing.connect(self._removing)
        self.table.changed.connect(self._rows_changed)
        for index, selector in enumerate(self.selectors):
            selector.activated.connect(lambda _i, k=index: self._chosen(k))
        self.show_unused.toggled.connect(self._draw)
        self.retranslate()
        self._rows_changed()

    # -------------------------------------------------------- texts

    def retranslate(self) -> None:
        self.combination_box.setTitle(tr("Joint Combination"))
        for label in self._and:
            label.setText(tr("and"))
        self.previous.setText(tr("Previous"))
        self.next.setText(tr("Next"))
        self.show_unused.setText(tr("Show unused joints"))
        self._show_combination()

    # -------------------------------------------------------- what it holds

    def rows(self):
        return self.table.rows()

    def joint_count(self) -> int:
        return len(self.table.rows())

    def joints(self) -> Joints:
        """The joints of the table with the combination, for the checks of the core (no properties)."""

        return Joints(tuple(Joint(r.dip, r.dip_direction % 360.0, r.property) for r in self.rows()), self.combination,
                      ())

    def values(self) -> dict:
        """What ``input_data_set`` takes for the joints (``joints``, ``combination`` and, spec 012, the ``statistics``
        of the table in a probabilistic analysis)."""

        out = {"joints": joints_of(self.rows()), "combination": list(self.combination)}
        if getattr(self, "probabilistic", False):
            shown = self.table.values()
            out["statistics"] = {"method": shown.statistics, "fisher_option": shown.fisher_option}
        return out

    def set_probabilistic(self, probabilistic: bool, statistics: dict | None = None) -> None:
        """Spec 012, RF-4: the columns of the statistics of the table in a probabilistic analysis (a table without
        statistics shows Fisher without dispersions: no joint is random until one is given)."""

        self.probabilistic = bool(probabilistic)
        if not probabilistic:
            self.table.set_statistics("none")
            return
        statistics = statistics or {"method": "none", "fisher_option": "std"}
        method = statistics["method"] if statistics["method"] != "none" else "fisher"
        # decision 7 (R02-16): the dispersions are already what the option says; the table took them for deviations and
        # converts them when the option changes, which is only for the user's choice: they are put back as they were
        rows = self.table.rows()
        self.table.set_statistics(method, statistics["fisher_option"])
        self.table.set_rows(rows)

    def problem(self) -> str:
        """Why the joints cannot be accepted, or ""."""

        n = self.joint_count()
        if n < MINIMUM_JOINTS:
            return tr("At least three joints are needed: there are {count}").format(count=n)
        return self.table.invalid_reason()

    def set_properties(self, properties) -> None:
        """The joint properties of the other tab, as they are edited (RF-7)."""

        self.table.set_properties(properties)

    def set_axis(self, trend: float, plunge: float) -> None:
        """The axis of the tunnel the stereonet draws (RF-9), as the tab «General» changes it."""

        self._axis = (trend, plunge)
        self._draw()

    # -------------------------------------------------------- the combination (RF-5, RF-12, RF-13)

    def _removing(self, rows: list) -> None:
        """RF-5: the rows after a deleted one move up; a deleted joint of the combination puts it back to
        1-2-3, said in the note."""

        removed = {row + 1 for row in rows}
        if removed & set(self.combination):
            self.combination = (1, 2, 3)
            self._reset_note = tr("A joint of the combination was deleted: the combination is 1, 2 and 3 again")
        else:
            self.combination = tuple(n - sum(1 for r in removed if r < n) for n in self.combination)

    def _rows_changed(self) -> None:
        n = self.joint_count()
        if n >= MINIMUM_JOINTS and not all(1 <= k <= n for k in self.combination):
            self.combination = (1, 2, 3)
        self._fill_selectors()
        self._show_combination()
        self.changed.emit()

    def _fill_selectors(self) -> None:
        n = self.joint_count()
        for index, selector in enumerate(self.selectors):
            blocked = selector.blockSignals(True)
            selector.clear()
            for number in range(1, n + 1):
                selector.addItem(swatch(joint_colour(number)), f"J{number}", number)
            if n >= MINIMUM_JOINTS:
                selector.setCurrentIndex(self.combination[index] - 1)
            selector.setEnabled(n >= MINIMUM_JOINTS)
            selector.blockSignals(blocked)

    def _chosen(self, index: int) -> None:
        """RF-12: a joint chosen that is in another selector swaps with it."""

        number = self.selectors[index].currentData()
        combination = list(self.combination)
        if number in combination:
            other = combination.index(number)
            combination[other] = combination[index]
        combination[index] = number
        self.set_combination(tuple(combination))

    def set_combination(self, combination) -> None:
        self.combination = tuple(int(n) for n in combination)
        self._reset_note = ""
        self._fill_selectors()
        self._show_combination()
        self.changed.emit()

    def step(self, step: int) -> None:
        """RF-13: the next (1) or the previous (−1) combination, in lexicographic order and round."""

        if count(self.joint_count()) > 1:
            self.set_combination(stepped(self.combination, self.joint_count(), step))

    def _show_combination(self) -> None:
        n = self.joint_count()
        total = count(n)
        if n < MINIMUM_JOINTS:
            self.count_label.setText(tr("At least three joints are needed: there are {count}").format(count=n))
        elif total == 1:
            self.count_label.setText(tr("Three joints: a single combination"))
        else:
            self.count_label.setText(tr("Combination {index} of {count}").format(
                index=position(self.combination, n), count=total))
        # B6: grey with its reason
        why = tr("There are only three joints: there is no other combination")
        for button, tip in ((self.previous, tr("The previous combination of three joints")),
                            (self.next, tr("The next combination of three joints"))):
            button.setEnabled(total > 1)
            button.setToolTip(tip if total > 1 else why)
        notes = []
        if n >= MINIMUM_JOINTS:
            notes = [text_of(said) for said in parallel_pairs(self.joints())]
        if self._reset_note:
            notes.append(self._reset_note)
        self.note.setText("\n".join(notes))
        self.note.setStyleSheet(f"color: {theme_color('warning')};")
        self.note.setVisible(bool(notes))
        self._draw()

    # -------------------------------------------------------- the stereonet (RF-9–RF-11)

    def stereonet_data(self) -> StereonetData:
        """The joints as great circles with their number and orientation, those of the combination in their
        colour and the others in light grey (or left out), and the axis of the tunnel with its radial trace."""

        unused_shown = self.show_unused.isChecked()
        grey = theme_color("separator")
        planes = []
        for number, row in enumerate(self.rows(), start=1):
            used = number in self.combination
            if not used and not unused_shown:
                continue
            planes.append(StereoPlane(f"j{number}", f"J{number}", row.dip, row.dip_direction % 360.0,
                                      joint_colour(number) if used else grey, style="solid" if used else "dash"))
        trend, plunge = self._axis
        axis = StereoLine("axis", tr("Tunnel axis"), trend, plunge, theme_color("ink"), symbol="cross",
                          trace="radius")
        return StereonetData(planes=tuple(planes), lines=(axis,))

    def _draw(self, *_args) -> None:
        if hasattr(self, "stereonet"):
            self.stereonet.set_data(self.stereonet_data())
