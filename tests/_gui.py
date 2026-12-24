# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What the tests of the window share (spec 001).

A program with its preferences emptied before and after (the runner already points them at a folder
of the process: ``OGR_SETTINGS_DIR``; rule 5), the questions of ``gui.questions`` answered by the
test and given back after, and the language and theme put back as they were found.
"""

from __future__ import annotations

import shutil
import tempfile
from contextlib import contextmanager
from pathlib import Path

from PySide6.QtWidgets import QApplication

from ogr_infrablock.gui import questions


def qapp() -> QApplication:
    return QApplication.instance() or QApplication([])


@contextmanager
def program():
    """A controller with empty preferences; every window closed after, without questions."""

    from ogr_ui import qt_catalog, themes
    from ogr_ui.i18n import current_language, set_language

    from ogr_infrablock.gui.app import InfraBlockApp, preferences
    from ogr_infrablock.i18n import install

    application = qapp()
    install()
    language, sheet = current_language(), application.styleSheet()
    from ogr_ui.themes import suite_style

    styled = suite_style.installed(application)
    from ogr_infrablock.gui import text_buttons

    framing = text_buttons.installed()
    icon = application.windowIcon()  # the controller puts the program's (spec 001, decision 73)
    prefs = preferences()
    prefs.settings().clear()
    controller = InfraBlockApp(application, prefs)
    try:
        yield controller
    finally:
        for window in controller.windows():
            window.closing_quietly = True
            window.close()
        application.processEvents()
        prefs.settings().clear()
        prefs.settings().sync()
        set_language(language)
        qt_catalog.reset_qt_translator(application)
        if application.styleSheet() != sheet:
            themes.apply_theme(application, "light")  # the light palette back
            application.setStyleSheet(sheet)
        # R01-28 (spec 001, decisions 55 and 61): the style of the suite (``apply_saved_look`` puts it) and the colour
        # scheme of the theme, as they were
        from ogr_infrablock.gui import theme

        if suite_style.installed(application) and not styled:
            themes.remove_style(application)
        if text_buttons.installed() and not framing:  # spec 001, decision 67 (R01-11)
            text_buttons.remove(application)
        theme.forget_scheme(application)
        application.setWindowIcon(icon)


@contextmanager
def answers(**replacements):
    """The functions of ``gui.questions`` the test answers, put back after."""

    before = {name: getattr(questions, name) for name in replacements}
    for name, value in replacements.items():
        setattr(questions, name, value)
    try:
        yield
    finally:
        for name, value in before.items():
            setattr(questions, name, value)


@contextmanager
def folder():
    path = Path(tempfile.mkdtemp(prefix="ogr-infrablock-gui-"))
    try:
        yield path
    finally:
        shutil.rmtree(path, ignore_errors=True)


def menu_tree(menu) -> list:
    """Every action of ``menu`` and of its submenus, in order (spec 001, decision 64: «View» has submenus)."""

    found = []
    for action in menu.actions():
        if action.menu() is not None:
            found.append(action)
            found += menu_tree(action.menu())
        elif not action.isSeparator():
            found.append(action)
    return found


def recorder():
    """A stand-in for ``questions.tell_error`` that keeps what it was told."""

    told = []

    def tell(parent, title, text):
        told.append(text)

    tell.told = told
    return tell
