# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""A border on the buttons of text (spec 001, decision 67; Revision 01, R01-11, RF-8).

The sheets of OGR-GUI's themes give every ``QToolButton`` a transparent border, right for a tool bar; out of one, a
button of text reads as a label («Copy», «Paste», «Assign property to selected rows:» of the table of joint
orientations of OGR-CoreBlock, the button of a distribution of this program). Until the themes give it (asked of
OGR-GUI on 2026-12-22, a soft dependency), an application filter gives each such button, when Qt polishes it, a sheet
of its own with a border in the colour ``muted`` of the theme (6.7:1 on the light dialog, 6.0:1 on the dark one: a
mark at 3:1 or more, WCAG 2.1, 1.4.11; the ``mid`` of the palettes gives 1.7 and 1.2) and the ``selection_mark`` under
the pointer; :func:`retheme` gives every framed button the colours of a new theme. It acts like OGR-GUI's
``button_floor``: on the polish of the widget, never on the sheet of the application, which ``current_theme`` compares
with those of ``THEMES``.

A button in a tool bar, one raised only under the pointer (``autoRaise``: the arrows of the panels) and one of icon
only keep the theme's look. :func:`install` puts the filter once; :func:`remove` takes it away (the tests, rule 5).
"""

from __future__ import annotations

from PySide6.QtCore import QEvent, QObject, Qt
from PySide6.QtWidgets import QApplication, QToolBar, QToolButton

#: the sheet of a framed button: its border and its border under the pointer, the colours of the theme
SHEET = ("QToolButton {{ border: 1px solid {border}; border-radius: 3px; padding: 3px 6px; }}"
         " QToolButton:hover {{ border-color: {hover}; }}")


def sheet() -> str:
    """:data:`SHEET` in the colours of the theme now active."""

    from ogr_ui.themes import theme_color

    return SHEET.format(border=theme_color("muted"), hover=theme_color("selection_mark"))


#: the property that marks a button this module framed
MARK = "ogr_text_button"


def wants_frame(button: QToolButton) -> bool:
    """Whether ``button`` is a button of text out of a tool bar."""

    if button.autoRaise() or button.toolButtonStyle() == Qt.ToolButtonStyle.ToolButtonIconOnly:
        return False
    if not button.text() and not (button.defaultAction() and button.defaultAction().text()):
        return False
    parent = button.parentWidget()
    while parent is not None:
        if isinstance(parent, QToolBar):
            return False
        parent = parent.parentWidget()
    return True


def framed(button: QToolButton) -> bool:
    """Whether this module gave ``button`` its border."""

    return bool(button.property(MARK))


def frame(button: QToolButton) -> None:
    if not framed(button) and not button.styleSheet():
        button.setProperty(MARK, True)
        button.setStyleSheet(sheet())


def retheme() -> None:
    """Every framed button with the colours of the theme just applied."""

    now = sheet()
    for widget in QApplication.allWidgets():
        if isinstance(widget, QToolButton) and framed(widget) and widget.styleSheet() != now:
            widget.setStyleSheet(now)


class TextButtons(QObject):
    """The application filter."""

    def eventFilter(self, obj, event) -> bool:  # noqa: N802 (Qt API)
        if event.type() == QEvent.Type.Polish and isinstance(obj, QToolButton) and not framed(obj):
            if wants_frame(obj):
                frame(obj)
        return False


_filter: TextButtons | None = None


def install(app: QApplication | None = None) -> TextButtons:
    """Put the filter on the application, once."""

    global _filter
    app = app or QApplication.instance()
    if _filter is None:
        _filter = TextButtons()
        app.installEventFilter(_filter)
    return _filter


def remove(app: QApplication | None = None) -> None:
    global _filter
    app = app or QApplication.instance()
    if _filter is not None and app is not None:
        app.removeEventFilter(_filter)
    _filter = None


def installed() -> bool:
    return _filter is not None
