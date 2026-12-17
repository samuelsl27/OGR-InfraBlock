# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The panel of the wedges (spec 005, RF-16, RF-17, RF-19, RF-22 to RF-24; plan, «Panel acoplable “Wedges”»).

A dock on the right, under the panel of the axis, until spec 011 brings the side panel. One line per wedge:
a square of its colour, its name and number and the fields chosen in «Filter Wedge Info...» with their units.
A wedge that is not valid is grey and says why (B6); the wedge of least factor of safety and that of the
largest required pressure are in bold and marked (B5). Under the list, why a code forms no wedge, and the
seismic force applied. The panel reads the result the window gives it; it never edits the project.
"""

from __future__ import annotations

import math

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QBrush, QColor, QFont, QIcon, QPixmap
from PySide6.QtWidgets import (QDockWidget, QFrame, QLabel, QListWidget, QListWidgetItem, QPushButton, QScrollArea,
                               QVBoxLayout, QWidget)

from ogr_ui.i18n import tr
from ogr_ui.themes import theme_color

from ogr_infrablock.gui.said import said_of as message_of
from ogr_infrablock.gui.said import text_of
from ogr_infrablock.gui.wedge_colours import wedge_colour
from ogr_infrablock.gui.wedge_fields import (angle_limited_text, stress_text, support_text, truncated_text, value_text,
                                             wedge_title)

#: the side of the square of colour of each wedge, in pixels
SWATCH = 12
#: the width the panel asks for at first (the user can drag it wider): long lines wrap, they do not widen
#: the window and narrow the view of the section
PANEL_WIDTH = 300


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


class WedgesPanel(QDockWidget):
    """``show_wedges(data, units, fields, current)`` shows a result «wedges» (``WedgeSet.data``)."""

    def __init__(self, window) -> None:
        super().__init__(tr("Wedges"), window)
        self.setObjectName("wedges_panel")
        self.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetMovable
                         | QDockWidget.DockWidgetFeature.DockWidgetFloatable)
        body = _Body()
        layout = QVBoxLayout(body)
        self.state = QLabel()
        self.state.setObjectName("wedges_state")
        self.state.setWordWrap(True)
        layout.addWidget(self.state)
        self.list = QListWidget()
        self.list.setObjectName("wedges_list")
        self.list.setWordWrap(True)
        self.list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        layout.addWidget(self.list, 1)
        # decision 11 of spec 005: in a low panel a bare label got less height than its text and, centred,
        # lost its first line at the top and its last at the bottom. The notes scroll on their own from the top,
        # take the height they need when there is room, and no room at all when there are none.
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

    def show_wedges(self, data: dict | None, units: str, fields, current: bool) -> None:
        """The wedges of ``data`` (None: not computed), each with ``fields`` written in ``units``; an
        out-of-date result is shown grey with the reason (RF-22, B6)."""

        self.list.clear()
        if data is None:
            self.state.setText(tr("The wedges are not computed: use Compute (F9) or Auto Compute"))
            self._set_notes("")
            return
        self.state.setText("" if current else tr("Out of date: the model has changed since they were computed"))
        self.state.setVisible(not current)
        critical = data.get("critical", {})
        grey = QBrush(QColor(theme_color("separator")))
        for wedge in data["wedges"]:
            parts = [wedge_title(wedge)]
            parts += [f"{tr(item.text)}: {value_text(wedge, item, units)}" for item in fields if not item.per_joint]
            marks = []
            if wedge["number"] == critical.get("min_fs"):
                marks.append(tr("lowest FS"))
            if wedge["number"] == critical.get("max_pressure"):
                marks.append(tr("most pressure"))
            text = "  ·  ".join(parts)
            if marks:
                text += "  ◀ " + ", ".join(marks)
            cut = truncated_text(wedge)
            if cut:  # spec 006, RF-21: always in view, whatever the fields chosen (B11)
                text += "\n" + tr("Truncated by {what}").format(what=cut)
            if wedge.get("water_raises_fs"):  # spec 007, RF-18: always in view (B11)
                text += "\n" + tr("The water raises its factor of safety")
            stressed = stress_text(wedge, data)
            if stressed:  # spec 008, RF-17, RF-18: always in view (B11)
                text += "\n" + stressed
            supported = support_text(wedge)
            if supported:  # spec 009, RF-26: always in view (B11)
                text += "\n" + supported
            limited = angle_limited_text(wedge)
            if limited:  # spec 005, change of 2026-12-17 (decision 12): always in view (B11)
                text += "\n" + limited
            if not wedge["valid"]:
                text += "\n" + tr("Not valid: {reason}").format(reason=said_of(wedge["reason"]))
            item = QListWidgetItem(swatch(wedge_colour(wedge["number"])), text)
            item.setData(Qt.ItemDataRole.UserRole, wedge["number"])
            if marks:
                font = QFont(item.font())
                font.setBold(True)
                item.setFont(font)
            if not wedge["valid"] or not current:
                item.setForeground(grey)
            if not wedge["valid"]:
                item.setToolTip(said_of(wedge["reason"]))
            self.list.addItem(item)
        notes = [said_of(n) for n in data.get("notes", ())]
        for missing in data.get("not_formed", ()):
            notes.append(tr("Code {code}: {reason}").format(code=missing["code"], reason=said_of(missing["reason"])))
        seismic = seismic_text(data.get("seismic"), units)
        if seismic:
            notes.append(seismic)
        self._set_notes("\n".join(notes))

    def _set_notes(self, text: str) -> None:
        self.notes.setText(text)
        self.notes_area.setVisible(bool(text))

    def numbers(self) -> list[int]:
        return [self.list.item(i).data(Qt.ItemDataRole.UserRole) for i in range(self.list.count())]
