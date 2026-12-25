# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The panel of the wedges (spec 005, RF-16, RF-17, RF-19, RF-22 to RF-24; plan, «Panel acoplable “Wedges”»; decision
18, the change of 2026-12-20: a table, and the codes without a wedge folded).

A dock on the right, under the panel of the view (spec 011, decision 56: it takes the height the others do not use). The
wedges are a table: a row per wedge with the square of its colour, its name and number, its factor of safety and the
other numbers chosen in «Filter Wedge Info...», right-aligned, with their unit in the header (as the tables of the
report, spec 014, decision 3); under each row, the width of the table, a line with the words: the mark of the critical
wedges (B5), the mode, the other data in words and what is always in view of a wedge (B11: truncated, the water, the
field stress, the support, the limit of Barton-Bandis) and why a wedge is not valid (B6, grey). Under the table, the
codes and the ends that form no wedge, folded in one line that opens, and the notes that change how the results read,
always in view. The panel reads the result the window gives it; it never edits the project.
"""

from __future__ import annotations

import math

from PySide6.QtCore import QRect, QSize, Qt
from PySide6.QtGui import QBrush, QColor, QFont, QFontMetrics, QIcon, QPixmap
from PySide6.QtWidgets import (QDockWidget, QFrame, QHeaderView, QLabel, QPushButton, QScrollArea, QSizePolicy,
                               QStyledItemDelegate, QToolButton, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget)

from ogr_ui.i18n import tr
from ogr_ui.themes import theme_color

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.api.report.fields import number_text
from ogr_infrablock.gui.said import said_of as message_of
from ogr_infrablock.gui.said import text_of
from ogr_infrablock.gui.wedge_colours import wedge_colour
from ogr_infrablock.gui.wedge_fields import (angle_limited_text, field_tip, open_warning_text, position_bolts_text,
                                             position_text, stress_text, support_text, truncated_text, value_text, wedge_title)

#: the side of the square of colour of each wedge, in pixels
SWATCH = 12
#: the width the panel asks for at first (the user can drag it wider): long lines wrap, they do not widen
#: the window and narrow the view of the section
PANEL_WIDTH = 300
#: decision 18: the short name of the header of each field written in a column (its whole name is its tip)
SHORT_TEXTS = {"fs": "FS", "volume": "Volume", "weight": "Weight", "z_length": "z-Length", "exposed_area": "Face Area",
               "required_pressure": "Pressure", "resisting_force": "Resisting", "driving_force": "Driving",
               "shear_force": "Shear", "apex_height": "Apex Height", "apex_angle": "Apex Angle",
               "scale_factor": "Scaling"}
#: decision 18: the data written in words go in the line under the row; the mode says what it is without its name
BARE_WORDS = ("mode",)
#: decision 18 (RF-3 of R01-07): the notes folded with the codes that form no wedge
FOLDED_NOTES = ("wedge.no_end",)
#: decision 18: the most lines the notes under the table take before they scroll
NOTE_LINES = 6
#: decision 56 of spec 011: the least the table keeps when the column is short: its header and this many wedges
#: of three lines (a row and its line)
LEAST_ROWS = 3


class _Body(QWidget):
    def sizeHint(self) -> QSize:  # noqa: N802 (Qt API)
        return QSize(PANEL_WIDTH, super().sizeHint().height())

    def minimumSizeHint(self) -> QSize:  # noqa: N802 (Qt API)
        return QSize(PANEL_WIDTH // 2, super().minimumSizeHint().height())


def swatch(colour: str) -> QIcon:
    pixmap = QPixmap(SWATCH, SWATCH)
    pixmap.fill(QColor(colour))
    return QIcon(pixmap)


def said_of(data: dict) -> str:
    """A message of the result (``Said.as_dict``) in the language of the window."""

    return text_of(message_of(data))


def seismic_text(seismic: dict | None, units: str) -> str:
    """RF-19: «Seismic force: k = 0.1 towards 090/00» or «… in the direction of sliding»."""

    if not seismic:
        return ""
    k = f"{seismic['coefficient']:g}"
    direction = seismic["direction"]
    if direction == "sliding":
        return tr("Seismic force: k = {k} in the direction of sliding").format(k=k)
    east, north, up = direction
    trend = math.degrees(math.atan2(east, north)) % 360.0
    plunge = math.degrees(math.asin(max(-1.0, min(1.0, -up))))
    return tr("Seismic force: k = {k} towards {trend}/{plunge}").format(k=k, trend=f"{trend:03.0f}",
                                                                       plunge=f"{plunge:02.0f}")


def design_text_of(data: dict | None) -> str:
    """R01-24, RF-1 (spec 005, decision 27): the notes of a result that say which of its values are characteristic and
    which come from the design values; "" without a design standard."""

    return "\n".join(said_of(note) for note in (data or {}).get("notes", ())
                     if str(note.get("code")).startswith("design."))


def in_column(item) -> bool:
    """Decision 18: a field written in a column of the table: the factor of safety and the numbers (a quantity, or the
    scaling parameter); the fields per joint are in «Wedge Information» only, as before."""

    return not item.per_joint and (item.key in ("fs", "scale_factor") or item.quantity is not None)


def header_of(item, units: str) -> str:
    """«Weight» and, under it, «(kN)»: the short name and the unit of the project (B12)."""

    unit = unit_systems.symbol(item.quantity, units) if item.quantity else ""
    text = tr(SHORT_TEXTS.get(item.key, item.text))
    return f"{text}\n({unit})" if unit else text


def folded_text(codes: int, ends: int) -> str:
    """RF-3 of R01-07: «4 codes without a wedge», «1 code and 2 ends without a wedge» (short: one line of the
    panel)."""

    parts = []
    if codes:
        parts.append(tr("1 code") if codes == 1 else tr("{count} codes").format(count=codes))
    if ends:
        parts.append(tr("1 end") if ends == 1 else tr("{count} ends").format(count=ends))
    if not parts:
        return ""
    what = parts[0] if len(parts) == 1 else tr("{first} and {second}").format(first=parts[0], second=parts[1])
    return tr("{what} without a wedge").format(what=what)


#: the room the style leaves around the text of a cell, and between the square of colour and the name, in pixels
CELL_MARGIN = 4


class _LineDelegate(QStyledItemDelegate):
    """The heights the tree would measure wrong: the line under a row wraps over the whole width of the table, not
    over the width of its first column; a name wraps over its column less its square of colour."""

    def sizeHint(self, option, index) -> QSize:  # noqa: N802 (Qt API)
        hint = super().sizeHint(option, index)
        table = self.parent()
        if index.parent().isValid():
            width = table.viewport().width() - table.indentation() - 2 * CELL_MARGIN
        elif index.column() == 0:
            width = table.header().sectionSize(0) - table.iconSize().width() - 3 * CELL_MARGIN
        else:
            return hint
        text = index.data(Qt.ItemDataRole.DisplayRole) or ""
        font = index.data(Qt.ItemDataRole.FontRole) or option.font
        rect = QFontMetrics(font).boundingRect(QRect(0, 0, max(40, width), 100000), Qt.TextFlag.TextWordWrap, text)
        return QSize(max(hint.width(), 40), max(hint.height(), rect.height() + CELL_MARGIN))


class WedgeTable(QTreeWidget):
    """The table of the wedges (decision 18): a row per wedge, whose child is the line of its words; always open."""

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("wedges_list")
        self.setRootIsDecorated(False)
        self.setItemsExpandable(False)
        self.setExpandsOnDoubleClick(False)
        self.setUniformRowHeights(False)
        self.setWordWrap(True)
        self.setIndentation(SWATCH + 8)  # the line starts under the name, past the square of colour
        self.setIconSize(QSize(SWATCH, SWATCH))
        self.setTextElideMode(Qt.TextElideMode.ElideNone)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setVerticalScrollMode(QTreeWidget.ScrollMode.ScrollPerPixel)
        self.setSelectionBehavior(QTreeWidget.SelectionBehavior.SelectRows)
        self.setItemDelegate(_LineDelegate(self))
        header = self.header()
        header.setStretchLastSection(False)
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        header.setMinimumSectionSize(24)
        # R02-21: the names wrap at the width of their column, which the columns of the numbers change without the
        # table changing its own. The height of a row does not change a width, so this does not loop
        header.sectionResized.connect(lambda *_: self.scheduleDelayedItemsLayout())

    def resizeEvent(self, event) -> None:  # noqa: N802 (Qt API)
        super().resizeEvent(event)
        # the names and the lines wrap at the new width: their heights are measured again
        self.scheduleDelayedItemsLayout()

    def minimumSizeHint(self) -> QSize:  # noqa: N802 (Qt API)
        # decision 56 of spec 011: the table keeps its header and a few rows when the column is short
        line = self.fontMetrics().lineSpacing()
        header = max(self.header().sizeHint().height(), 2 * line)
        return QSize(super().minimumSizeHint().width(), header + LEAST_ROWS * (3 * line + 4) + 2 * self.frameWidth())


class WedgesPanel(QDockWidget):
    """``show_wedges(data, units, fields, current)`` shows a result «wedges» (``WedgeSet.data``)."""

    def __init__(self, window) -> None:
        super().__init__(tr("Wedges"), window)
        self.setObjectName("wedges_panel")
        self.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetMovable
                         | QDockWidget.DockWidgetFeature.DockWidgetFloatable)
        # decision 56 of spec 011: the one panel of the column that grows
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
        body = _Body()
        layout = QVBoxLayout(body)
        self.state = QLabel()
        self.state.setObjectName("wedges_state")
        self.state.setWordWrap(True)
        layout.addWidget(self.state)
        self.list = WedgeTable()
        layout.addWidget(self.list, 1)
        #: the fields of the columns after the name, as shown now
        self.columns: list = []
        # RF-3 of R01-07: the codes and the ends that form no wedge, folded in one line that opens
        self.fold = QToolButton()
        self.fold.setObjectName("wedges_fold")
        self.fold.setCheckable(True)
        self.fold.setAutoRaise(True)
        self.fold.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.fold.setArrowType(Qt.ArrowType.RightArrow)
        self.fold.setToolTip(tr("Show or hide why these codes and ends form no wedge"))
        self.fold.toggled.connect(self._folded)
        self.fold.setVisible(False)
        layout.addWidget(self.fold)
        # decision 11 of spec 005: in a low panel a bare label got less height than its text and, centred,
        # lost its first line at the top and its last at the bottom. The notes scroll on their own from the top,
        # take the height they need up to NOTE_LINES lines, and no room at all when there are none.
        self.notes = QLabel()
        self.notes.setObjectName("wedges_notes")
        self.notes.setWordWrap(True)
        self.notes.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.notes_area = QScrollArea()
        self.notes_area.setObjectName("wedges_notes_area")
        self.notes_area.setWidget(self.notes)
        self.notes_area.setWidgetResizable(True)
        self.notes_area.setFrameShape(QFrame.Shape.NoFrame)
        self.notes_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.notes_area.setVisible(False)
        layout.addWidget(self.notes_area)
        self.filter_button = QPushButton(tr("Filter List..."))
        self.filter_button.setObjectName("wedges_filter")
        self.filter_button.setToolTip(tr("Choose the data the panel and the table of the wedges show"))
        self.filter_button.clicked.connect(lambda: window.do_filter_wedge_info())
        layout.addWidget(self.filter_button)
        self.setWidget(body)
        #: the notes always in view and those folded (the codes and the ends without a wedge)
        self._open_notes: list[str] = []
        self._folded_notes: list[str] = []

    # -------------------------------------------------------- the table (decision 18)

    def show_wedges(self, data: dict | None, units: str, fields, current: bool, options=None) -> None:
        """The wedges of ``data`` (None: not computed), each with ``fields`` written in ``units``; an
        out-of-date result is shown grey with the reason (RF-22, B6). ``options``: the part «analysis», whose design
        standard the tips of the headers speak of (decision 27)."""

        table = self.list
        table.clear()
        self.columns = [item for item in fields if in_column(item)]
        words = [item for item in fields if not item.per_joint and not in_column(item)]
        table.setColumnCount(1 + len(self.columns))
        header = QTreeWidgetItem([tr("Wedge")] + [header_of(item, units) for item in self.columns])
        header.setTextAlignment(0, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        header.setToolTip(0, tr("Its name and its number, in its colour"))
        for column, item in enumerate(self.columns, start=1):
            header.setToolTip(column, field_tip(item, units, options))
            header.setTextAlignment(column, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        table.setHeaderItem(header)
        heads = table.header()
        heads.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for column in range(1, 1 + len(self.columns)):
            heads.setSectionResizeMode(column, QHeaderView.ResizeMode.ResizeToContents)
        if data is None:
            self.state.setText(tr("The wedges are not computed: use Compute (F9) or Auto Compute"))
            self.state.setVisible(True)
            self._set_notes([], [])
            return
        self.state.setText("" if current else tr("Out of date: the model has changed since they were computed"))
        self.state.setVisible(not current)
        critical = data.get("critical", {})
        grey = QBrush(QColor(theme_color("separator")))
        rows = []
        for wedge in data["wedges"]:
            row = QTreeWidgetItem([wedge_title(wedge)] + [self._cell(wedge, item, units) for item in self.columns])
            row.setIcon(0, swatch(wedge_colour(wedge["number"])))
            row.setData(0, Qt.ItemDataRole.UserRole, wedge["number"])
            for column in range(1, 1 + len(self.columns)):
                row.setTextAlignment(column, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)
            row.setTextAlignment(0, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
            marks = []
            if wedge["number"] == critical.get("min_fs"):
                marks.append(tr("lowest FS"))
            if wedge["number"] == critical.get("max_pressure"):
                marks.append(tr("most pressure"))
            line = self._line(wedge, data, words, units, marks)
            items = [row]
            if line:
                child = QTreeWidgetItem([line])
                child.setData(0, Qt.ItemDataRole.UserRole, wedge["number"])
                child.setFlags(child.flags() & ~Qt.ItemFlag.ItemIsSelectable)
                row.addChild(child)
                items.append(child)
            for item in items:
                if marks:  # B5: the critical wedges in bold, their row and their line
                    for column in range(item.columnCount() or 1):
                        font = QFont(table.font())
                        font.setBold(True)
                        item.setFont(column, font)
                if not wedge["valid"] or not current:
                    for column in range(1 + len(self.columns)):
                        item.setForeground(column, grey)
                if not wedge["valid"]:
                    item.setToolTip(0, said_of(wedge["reason"]))
            rows.append(row)
        # all the rows at once, opened, then the lines across: each span lays the tree out if a layout is pending
        table.addTopLevelItems(rows)
        table.expandAll()
        for row in rows:
            if row.childCount():
                row.child(0).setFirstColumnSpanned(True)
        opened, folded = [], []
        for note in data.get("notes", ()):
            (folded if note.get("code") in FOLDED_NOTES else opened).append(said_of(note))
        codes = [tr("Code {code}: {reason}").format(code=missing["code"], reason=said_of(missing["reason"]))
                 for missing in data.get("not_formed", ())]
        seismic = seismic_text(data.get("seismic"), units)
        if seismic:
            opened.append(seismic)
        self._set_notes(opened, codes + folded, len(codes), len(folded))

    @staticmethod
    def _cell(wedge: dict, item, units: str) -> str:
        """A number without its unit, which is in the header (spec 014, decision 3); «Stable» and «—» as they are."""

        return number_text(wedge, item, units, tr=tr)

    @staticmethod
    def _line(wedge: dict, data: dict, words, units: str, marks: list[str]) -> str:
        """The line under the row of ``wedge``: the marks, the data in words, then what is always in view (B11) and
        why it is not valid (B6)."""

        first = []
        if marks:
            first.append("◀ " + ", ".join(marks))
        for item in words:
            text = value_text(wedge, item, units)
            first.append(text if item.key in BARE_WORDS else f"{tr(item.text)}: {text}")
        lines = ["  ·  ".join(first)] if first else []
        cut = truncated_text(wedge)
        if cut:  # spec 006, RF-21: always in view, whatever the fields chosen (B11)
            lines.append(tr("Truncated by {what}").format(what=cut))
        if wedge.get("water_raises_fs"):  # spec 007, RF-18: always in view (B11)
            lines.append(tr("The water raises its factor of safety"))
        stressed = stress_text(wedge, data)
        if stressed:  # spec 008, RF-17, RF-18: always in view (B11)
            lines.append(stressed)
        opens = open_warning_text(wedge)
        if opens:  # spec 008, RF-26 (decision 31): always in view, next to the line above (B11)
            lines.append(opens)
        supported = support_text(wedge)
        if supported:  # spec 009, RF-26: always in view (B11)
            lines.append(supported)
        limited = angle_limited_text(wedge)
        if limited:  # spec 005, change of 2026-12-17 (decision 12): always in view (B11)
            lines.append(limited)
        place = position_text(wedge, units)
        if place:  # spec 005, decision 20 (R01-06, RF-2, RF-3): always in view (B11)
            lines.append(place)
            bolts = position_bolts_text(wedge)
            if bolts:
                lines.append(bolts)
        if not wedge["valid"]:
            lines.append(tr("Not valid: {reason}").format(reason=said_of(wedge["reason"])))
        return "\n".join(lines)

    # -------------------------------------------------------- the notes (RF-3 of R01-07; decision 11)

    def _set_notes(self, opened: list[str], folded: list[str], codes: int = 0, ends: int = 0) -> None:
        self._open_notes, self._folded_notes = list(opened), list(folded)
        self.fold.setText(folded_text(codes, ends))
        self.fold.setVisible(bool(folded))
        self._show_notes()

    def _folded(self, opened: bool) -> None:
        self.fold.setArrowType(Qt.ArrowType.DownArrow if opened else Qt.ArrowType.RightArrow)
        self._show_notes()

    def _show_notes(self) -> None:
        lines = (self._folded_notes if self.fold.isChecked() else []) + self._open_notes
        self.notes.setText("\n".join(lines))
        self.notes_area.setVisible(bool(lines))
        self._fit_notes()

    def _fit_notes(self) -> None:
        """Decision 18: the notes take the height of their lines up to :data:`NOTE_LINES`; more scroll."""

        if not self.notes.text():
            return
        width = max(40, self.notes_area.viewport().width())
        need = self.notes.heightForWidth(width)
        most = NOTE_LINES * self.notes.fontMetrics().lineSpacing() + 4
        self.notes_area.setFixedHeight(max(self.notes.fontMetrics().lineSpacing() + 4, min(need, most)))

    def resizeEvent(self, event) -> None:  # noqa: N802 (Qt API)
        super().resizeEvent(event)
        self._fit_notes()

    # -------------------------------------------------------- what the window and the tests read

    def numbers(self) -> list[int]:
        return [self.row(i).data(0, Qt.ItemDataRole.UserRole) for i in range(self.list.topLevelItemCount())]

    def row(self, index: int) -> QTreeWidgetItem:
        """The row of the ``index``-th wedge."""

        return self.list.topLevelItem(index)

    def headers(self) -> list[str]:
        header = self.list.headerItem()
        return [header.text(column) for column in range(self.list.columnCount())]

    def cell(self, index: int, key: str) -> str:
        """The cell of the field ``key`` («name» for the first column) of the ``index``-th wedge; "" if not shown."""

        if key == "name":
            return self.row(index).text(0)
        keys = [item.key for item in self.columns]
        return self.row(index).text(1 + keys.index(key)) if key in keys else ""

    def line(self, index: int) -> str:
        """The line of words under the ``index``-th wedge ("" when it has none)."""

        row = self.row(index)
        return row.child(0).text(0) if row.childCount() else ""

    def row_text(self, index: int) -> str:
        """Everything the ``index``-th wedge shows: its cells, each after its header, and its line."""

        heads = [text.replace("\n", " ") for text in self.headers()]
        row = self.row(index)
        cells = [row.text(0)] + [f"{heads[c]}: {row.text(c)}" for c in range(1, self.list.columnCount())]
        return "  ·  ".join(cells) + ("\n" + self.line(index) if self.line(index) else "")
