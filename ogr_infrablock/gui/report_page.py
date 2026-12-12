# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The view «Info Viewer» of the selector (spec 014, RF-1; decision 5; plan, «La vista del informe»).

A rich text browser, read only, that shows the report the window asks of the API (``report_html``) in the colours of
the theme; ``refresh()`` writes it again only when the project, its results, the language or the theme change (the
window keeps the key of what it wrote).
"""

from __future__ import annotations

from PySide6.QtWidgets import QTextBrowser, QVBoxLayout, QWidget


class ReportPage(QWidget):
    """The page of the selector; ``refresh()`` shows the report of the window."""

    key = "report"

    def __init__(self, host, controls: bool = False) -> None:
        super().__init__()
        self.host = host
        self.views: list = []
        self.setObjectName("report_view")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.browser = QTextBrowser()
        self.browser.setObjectName("report_browser")
        self.browser.setOpenLinks(False)
        layout.addWidget(self.browser)
        self._shown = None

    def active_view(self):
        return None

    def refresh(self) -> None:
        key, html = self.host.report_screen()
        if key != self._shown:
            bar = self.browser.verticalScrollBar()
            at = bar.value()
            self.browser.setHtml(html)
            bar.setValue(at)
            self._shown = key
