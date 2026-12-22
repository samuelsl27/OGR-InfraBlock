# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The status bar of the window (spec 002, RF-24; spec 001, decision 55; Revision 01, R01-28, RF-3).

OGR-GUI's drawing bar (SNAP, GRID, ORTHO, OSNAP, the coordinates and the X,Y entry) with the labels that are off
readable and told apart from a disabled one: OGR-GUI writes them in grey with no border (``toggle_off``: 4.04 on the
dark bar, 4.08 on the light one, under the 4.5 of a text; and they look like the disabled buttons of the toolbar).
Here the text of a label that is off has 6.80 (dark) and 8.02 (light) and a border of its colour, as a button that is
off; one that is on keeps OGR-GUI's look with a border of its own background, so both are as large. A local copy,
asked of OGR-GUI with the arrows (``gui/theme.py``), to be removed when it comes.

The X,Y entry (spec 002, decisions 30 and 31; Revision 01, R01-09, RF-1 and RF-2): Enter reads the point with
:mod:`ogr_infrablock.gui.point_entry`, where a space separates x and y as a comma does; a text refused stays in the
entry, chosen whole and with the focus, so that what is typed next replaces it (OGR-GUI kept it unchosen and the next
point was written after it: «…306277.5 317a»). A local copy too, asked of OGR-GUI (``Promps/``).

The message (spec 002, decision 33; R01-09, RF-4): OGR-GUI cuts it with «…» where the indicators begin when it is
shown and when the bar changes size, not when a permanent label grows, moves, shows or hides — the prompt of the
command running grows when the command takes more letters, and the message stayed under it («…@distance<angEnter a
vertex [u=undo…»); and it looked for the labels in a way that misses those with a name, as all of this window's
(:meth:`StatusBar.message_room`). Here the room counts every widget and the message is cut again when it changes, with
the time it has left. It uses what ``ElidingStatusBar`` keeps
(``_full``, ``_shown``, ``_until``, ``_show``): a local copy, asked of OGR-GUI, removed when it comes.
"""

from __future__ import annotations

import time

from PySide6.QtCore import QEvent, Qt
from PySide6.QtWidgets import QStatusBar

from ogr_ui.i18n import tr
from ogr_ui.themes import current_theme
from ogr_ui.widgets.status_bar import OgrStatusBar

#: the text (and border) of a label that is off, by theme: 4.5:1 or more on the bar
OFF = {"light": "#444444", "dark": "#c8c8c8"}
#: the background OGR-GUI gives a label that is on
ON_BACKGROUND = "#b9d7f7"


class StatusBar(OgrStatusBar):
    """:class:`OgrStatusBar` with the labels that are off readable (RF-3) and :meth:`retheme` for them too (RF-4)."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        for label in self.toggles():
            label.toggled.connect(lambda _on, label=label: self._restyle(label))
        self.retheme()
        self._take_entry()
        for child in self.children():
            if child.isWidgetType():
                child.installEventFilter(self)

    # -------------------------------------------------------- the message cut again (decision 33 of spec 002)

    #: what a permanent widget does that changes the room of the message
    ROOM_EVENTS = (QEvent.Type.Move, QEvent.Type.Resize, QEvent.Type.Show, QEvent.Type.Hide)

    def childEvent(self, event) -> None:  # noqa: N802 (Qt API)
        super().childEvent(event)
        if event.type() == QEvent.Type.ChildAdded and event.child().isWidgetType():
            event.child().installEventFilter(self)

    def eventFilter(self, obj, event) -> bool:  # noqa: N802 (Qt API)
        if event.type() in self.ROOM_EVENTS and obj.parent() is self:
            self.fit_message()
        return False

    def message_room(self) -> int:
        """The width, in pixels, the message has left of the indicators: OGR-GUI's, counting every widget of the bar.
        OGR-GUI looks for them with ``findChildren(QWidget, "", …)``, which in PySide6 finds only those without an object
        name: the labels of this window have one (``slot_command``, ``analysis_notes``…), so the message was cut to the
        room left of the indicators and ran on under the prompt of the command, cut by Qt with no «…»."""

        right = self.width()
        for child in self.children():
            if child.isWidgetType() and child.isVisible() and child.x() > 0:
                right = min(right, child.x())
        return right - self.GAP_PX

    def fit_message(self) -> None:
        """The message shown, cut again to the room the indicators leave now, with the time it has left; nothing when
        it already fits as it is, when there is none or when Qt shows one of its own."""

        full = getattr(self, "_full", "")
        if not full or QStatusBar.currentMessage(self) != self._shown or not self.isVisible():
            return
        room = self.message_room()
        if room <= 0 or self.fontMetrics().elidedText(full, Qt.TextElideMode.ElideRight, room) == self._shown:
            return
        if self._until is None:
            self._show(0)
            return
        left = int((self._until - time.monotonic()) * 1000)
        if left > 0:
            self._show(left)

    # -------------------------------------------------------- the X,Y entry (decisions 30 and 31 of spec 002)

    def _take_entry(self) -> None:
        """Enter in the entry reads with :func:`~ogr_infrablock.gui.point_entry.read_point` in place of OGR-GUI's."""

        entry = self.coord_input
        try:
            entry.returnPressed.disconnect(entry._submit)
        except (RuntimeError, TypeError):  # OGR-GUI no longer has it: its own reading is the one
            pass
        entry.returnPressed.connect(self.submit_point)
        entry.setToolTip(tr("Type a point and press Enter: x, y or x y with a decimal point, @dx, dy from the last "
                            "point, or @distance<angle in degrees."))

    def submit_point(self) -> None:
        """The text of the entry as a point, emitted as OGR-GUI does (``coords_submitted``, the entry emptied), or its
        reason (``point_refused``) with the text chosen whole and the focus kept (RF-2)."""

        from ogr_infrablock.gui.point_entry import SHARED_WRITE_A_POINT, PointEntryError, read_point

        entry = self.coord_input
        text = entry.text()
        if not text.strip():
            return
        try:
            x, y = read_point(text, entry.reference())
        except PointEntryError as error:
            reason = str(error)
            if reason == SHARED_WRITE_A_POINT:
                said = tr("Write a point as x, y or x y with a decimal point (1.5, 2.5 or 1.5 2.5), @dx, dy or "
                          "@distance<angle.")
            else:
                said = tr(reason)
            entry.point_refused.emit(said)
            entry.selectAll()
            entry.setFocus()
            return
        entry.coords_submitted.emit(x, y)
        entry.clear()

    def toggles(self) -> list:
        return [self.snap, self.grid, self.ortho, self.osnap, *getattr(self, "_extra_toggles", {}).values()]

    def add_toggle(self, text: str, active: bool = False):
        known = text in getattr(self, "_extra_toggles", {})
        label = super().add_toggle(text, active)
        if not known:
            label.toggled.connect(lambda _on, label=label: self._restyle(label))
            self._restyle(label)
        return label

    def retheme(self) -> None:
        """The coordinates, the separator and the labels in the colours of the active theme."""

        super().retheme()
        if hasattr(self, "_extra_toggles"):  # OGR-GUI calls it once while it builds the bar, after its four labels
            for label in self.toggles():
                self._restyle(label)

    @staticmethod
    def _restyle(label) -> None:
        # after OGR-GUI's ``_refresh`` (the signal comes after it): the same padding and corners, a border always
        if label.isChecked():
            look = "background: %s; color: #10305a; font-weight: 500; border: 1px solid %s;" % (
                ON_BACKGROUND, ON_BACKGROUND)
        else:
            colour = OFF.get(current_theme(), OFF["light"])
            look = "background: transparent; color: %s; border: 1px solid %s;" % (colour, colour)
        label.setStyleSheet("padding: 1px 7px; border-radius: 3px; " + look)


__all__ = ["StatusBar", "OFF"]
