# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The status bar of the window (spec 002, RF-24; spec 001, decision 55; Revision 01, R01-28, RF-3).

OGR-GUI's drawing bar (SNAP, GRID, ORTHO, OSNAP, the coordinates and the X,Y entry) with the labels that are off
readable and told apart from a disabled one: OGR-GUI writes them in grey with no border (``toggle_off``: 4.04 on the
dark bar, 4.08 on the light one, under the 4.5 of a text; and they look like the disabled buttons of the toolbar).
Here the text of a label that is off has 6.80 (dark) and 8.02 (light) and a border of its colour, as a button that is
off; one that is on keeps OGR-GUI's look with a border of its own background, so both are as large. A local copy,
asked of OGR-GUI with the arrows (``gui/theme.py``), to be removed when it comes.
"""

from __future__ import annotations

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
