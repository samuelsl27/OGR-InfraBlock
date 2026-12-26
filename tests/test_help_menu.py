# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""Spec 001, RF-31 and decision 74: the menu «Help», the documentation in the browser and «About».

No test opens a browser: ``documentation._open_url`` is replaced, and put back after (rule 5)."""

from __future__ import annotations

from contextlib import contextmanager

from _gui import program, qapp
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QIcon, QPixmap
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QDialogButtonBox, QLabel

import ogr_coreblock
import ogr_ui
from ogr_ui.testing import commands

import ogr_infrablock
from ogr_infrablock.gui import documentation

ENGLISH = "https://opengeorock.org/docs/infrablock/index.html"
SPANISH = "https://opengeorock.org/es/docs/infrablock/index.html"


@contextmanager
def browser(answer=True):
    """A stand-in for the browser: the addresses it is given; ``answer``, what it says or the error it raises."""

    given = []

    def take(url):
        given.append(url)
        if isinstance(answer, Exception):
            raise answer
        return answer

    before = documentation._open_url
    documentation._open_url = take
    try:
        yield given
    finally:
        documentation._open_url = before


@contextmanager
def icon_of_the_program(icon):
    before = QApplication.windowIcon()
    QApplication.setWindowIcon(icon)
    try:
        yield
    finally:
        QApplication.setWindowIcon(before)


def _window(app, language):
    app.new_project()
    app.change_language(language)
    qapp().processEvents()
    (window,) = app.windows()
    return window


def _about(window):
    window.actions_by_key["about"].trigger()
    qapp().processEvents()
    return window.about_dialog


def _words(dialog) -> str:
    return "\n".join(label.text() for label in dialog.findChildren(QLabel))


# ------------------------------------------------------------ the documentation


def test_decision74_the_documentation_opens_in_the_language_of_the_interface():
    for language, url, said in (("en", ENGLISH, "Opening in your browser"), ("es", SPANISH, "Se abre en el navegador")):
        with browser() as given, program() as app:
            window = _window(app, language)
            assert given == []  # nothing is opened until it is asked for
            window.actions_by_key["help_topics"].trigger()
            assert given == [url]
            message = window.statusBar().currentMessage()
            assert said in message and url in message, message


def test_decision74_f1_opens_the_documentation():
    with browser() as given, program() as app:
        window = _window(app, "en")
        window.activateWindow()
        QTest.qWait(20)
        QTest.keyClick(window, Qt.Key.Key_F1)
        assert given == [ENGLISH]


def test_decision74_without_a_browser_the_status_bar_gives_the_address():
    for answer in (False, RuntimeError("no browser")):
        for language, url, said in (("en", ENGLISH, "No browser could be opened"),
                                    ("es", SPANISH, "No se ha podido abrir ningún navegador")):
            with browser(answer), program() as app:
                window = _window(app, language)
                assert documentation.open_documentation(window) is False
                message = window.statusBar().currentMessage()
                assert said in message and url in message, message
                assert QApplication.activeModalWidget() is None


def test_decision74_a_language_without_its_page_gets_the_english_one():
    assert documentation.documentation_url("fr") == ENGLISH


def test_decision74_the_help_menu_and_the_command_search_have_the_documentation():
    for language, texts, word in (("en", ["Help Topics", "About OGR InfraBlock"], "help topics"),
                                  ("es", ["Temas de ayuda", "Acerca de OGR InfraBlock"], "temas de ayuda")):
        with program() as app:
            window = _window(app, language)
            assert [a.text() for a in window.menus["help"].actions() if not a.isSeparator()] == texts
            assert texts[0] in commands.names(commands.find(window, word))


# ------------------------------------------------------------ «About»


def test_decision74_about_says_what_the_program_is_in_the_two_languages():
    wanted = {"en": ("OpenGeoRock suite", "Version", "Core", "Licence", "Author", "Website",
                     "underground excavations", "Affero", "no warranty", "independent calculations"),
              "es": ("Suite OpenGeoRock", "Versión", "Núcleo", "Licencia", "Autor", "Sitio web",
                     "excavaciones subterráneas", "Affero", "No hay garantía", "cálculos independientes")}
    for language, texts in wanted.items():
        with program() as app:
            window = _window(app, language)
            dialog = _about(window)
            assert dialog.isVisible() and dialog.windowTitle() == window.actions_by_key["about"].text()
            words = _words(dialog)
            for text in texts + ("OGR InfraBlock", "AGPL-3.0-or-later", "Samuel Sáez López"):
                assert text in words, (language, text)
            # the university is only where the doctorate is done: it is not behind the program (decision 76)
            assert "institution" not in dialog.rows and "Cartagena" not in words and "UPCT" not in words
            assert dialog.rows["version"].text() == ogr_infrablock.__version__
            assert dialog.rows["core"].text() == "OGR-CoreBlock " + ogr_coreblock.__version__
            assert dialog.rows["interface"].text() == "OGR-GUI " + ogr_ui.__version__
            dialog.findChild(QDialogButtonBox).button(QDialogButtonBox.StandardButton.Close).click()
            assert not dialog.isVisible()


def test_decision74_the_site_opens_through_the_same_door():
    with browser() as given, program() as app:
        window = _window(app, "en")
        site = _about(window).rows["website"]
        assert 'href="https://opengeorock.org"' in site.text()
        site.linkActivated.emit("https://opengeorock.org")
        assert given == ["https://opengeorock.org"]
        assert "https://opengeorock.org" in window.statusBar().currentMessage()


def test_decision74_the_logo_is_the_icon_of_the_program_and_none_leaves_no_gap():
    pixmap = QPixmap(256, 256)
    pixmap.fill(QColor("#c04000"))
    with program() as app:
        window = _window(app, "en")
        with icon_of_the_program(QIcon()):
            assert _about(window).logo is None
            window.about_dialog.close()
        with icon_of_the_program(QIcon(pixmap)):
            dialog = _about(window)
            assert dialog.logo.pixmap().toImage().pixelColor(40, 40) == QColor("#c04000")
            assert dialog.layout().itemAt(0).widget() is dialog.logo  # over the name


def _luminance(colour: QColor) -> float:
    parts = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
             for c in (colour.redF(), colour.greenF(), colour.blueF())]
    return 0.2126 * parts[0] + 0.7152 * parts[1] + 0.0722 * parts[2]


def _contrast(label: QLabel) -> float:
    """The contrast (WCAG 2.1) of what stands out most in ``label`` with its background, as drawn."""

    image = label.window().grab(label.geometry()).toImage()
    ground = _luminance(image.pixelColor(image.width() - 1, 0))
    best = 1.0
    for x in range(image.width()):
        for y in range(image.height()):
            ink = _luminance(image.pixelColor(x, y))
            best = max(best, (max(ink, ground) + 0.05) / (min(ink, ground) + 0.05))
    return best


def test_decision74_about_is_read_in_the_two_themes_also_changed_while_open():
    from ogr_ui.testing.columns import interface_fonts

    with interface_fonts(), program() as app:
        window = _window(app, "en")
        dialog = _about(window)
        for theme in ("light", "dark", "light"):
            app.change_theme(theme)
            qapp().processEvents()
            for label in (dialog.rows["version"], dialog.rows["website"], *dialog.paragraphs):
                assert _contrast(label) >= 4.5, (theme, label.text(), _contrast(label))
