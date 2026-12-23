# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The data tip of a box of a number that also says why its value is not valid (spec 003, decision 24; spec 009, RF-35,
decision 42).

The ``ValueBox`` of OGR-CoreBlock writes that reason as its own tip each time its value changes, an empty one when the
value is valid: a tip set only once is lost with the first key. The change of the tip is what is listened to, and not the
signals of the box, which are blocked when the program sets a value."""

from __future__ import annotations

from ogr_coreblock.ui.editors import ValueBox
from PySide6.QtCore import QEvent, QObject


class _Tip(QObject):
    """Puts ``text`` back after whatever its box writes as its tip."""

    def __init__(self, box: ValueBox, text: str) -> None:
        super().__init__(box)
        self._box, self._text = box, text
        box.installEventFilter(self)
        self._write(box.invalid_reason())

    def _write(self, reason: str) -> None:
        self._box.setToolTip(f"{reason}\n\n{self._text}" if reason else self._text)

    def eventFilter(self, watched, event) -> bool:  # noqa: N802 (Qt API)
        if event.type() == QEvent.Type.ToolTipChange and not self._box.toolTip().endswith(self._text):
            self._write(self._box.toolTip())  # what the box wrote is its reason
        return False


def explain(box: ValueBox, text: str, label=None) -> None:
    """The data tip of ``box``, and of its ``label``: ``text``, after the reason when its value is not valid."""

    _Tip(box, text)
    if label is not None:
        label.setToolTip(text)
