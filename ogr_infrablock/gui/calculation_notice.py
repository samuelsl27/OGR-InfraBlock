# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What a long calculation says while it runs, in its progress dialog (spec 012, decision 45; spec 013, decision 38):
«Computing in this process only (why): about … left».

The dialog is OGR-GUI's (``TaskProgressDialog``, which ``ogr_ui.background.run_task`` opens as a child of the window);
it shows a phase with a fixed text only, so the message goes in a line of its own under the bar. The calculation tells
the relay on its own thread (``core.project.compute.notices_to``); a signal brings the message to the window's thread.
If OGR-GUI's dialog one day takes a text of the calculation, this line becomes its."""

from __future__ import annotations

from typing import Callable

from PySide6.QtCore import QObject, Signal
from PySide6.QtWidgets import QLabel

from ogr_infrablock.core.project.compute import notices_to
from ogr_infrablock.gui.said import text_of

#: the object name of the line of the message in the dialog
NOTICE_NAME = "calculation_notice"


class NoticeRelay(QObject):
    """Called with a message of the core (or None) on any thread; writes it in the progress dialog of ``window``."""

    said = Signal(object)

    def __init__(self, window) -> None:
        super().__init__(window)
        self.window = window
        self.said.connect(self.show)

    def __call__(self, said) -> None:
        self.said.emit(said)

    def show(self, said) -> None:
        """On the window's thread: the message in the latest progress dialog of the window, or the line hidden."""

        from ogr_ui.dialogs.progress_dialog import TaskProgressDialog

        dialogs = self.window.findChildren(TaskProgressDialog)
        if not dialogs:
            return
        visible = [dialog for dialog in dialogs if dialog.isVisible()]
        dialog = (visible or dialogs)[-1]
        label = dialog.findChild(QLabel, NOTICE_NAME)
        if label is None:
            label = QLabel(dialog)
            label.setObjectName(NOTICE_NAME)
            label.setWordWrap(True)
            layout = dialog.layout()
            layout.insertWidget(layout.indexOf(dialog.bar) + 1, label)
        label.setText("" if said is None else text_of(said))
        label.setVisible(said is not None)


def relay_of(window) -> NoticeRelay:
    """The relay of ``window``, made the first time."""

    relay = getattr(window, "_notice_relay", None)
    if relay is None:
        relay = window._notice_relay = NoticeRelay(window)
    return relay


def noticed(window, compute: Callable):
    """``compute()`` with what the calculation says written in the progress dialog of ``window``."""

    with notices_to(relay_of(window)):
        return compute()
