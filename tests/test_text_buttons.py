# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001, decisions 67 and 75, and spec 012, decision 50 (Revision 01, R01-11, RF-8): the buttons of text have a
border, which the themes of OGR-GUI give since its 0.2.9, and the fields of a page of the probabilistic analysis do not
move when the type of analysis changes.

Before: the sheet of the themes gave every tool button a transparent border, so «Copy», «Paste» or «Assign property to
selected rows:» read as labels; and the reason of a page of the probabilistic analysis went away and the fields moved
up a line."""

from __future__ import annotations

from _gui import program, qapp
from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QToolButton


def _contrast(a: QColor, b: QColor) -> float:
    def luminance(c: QColor) -> float:
        def channel(v: float) -> float:
            return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4

        return 0.2126 * channel(c.redF()) + 0.7152 * channel(c.greenF()) + 0.0722 * channel(c.blueF())

    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def _text_buttons(widget):
    return [b for b in widget.findChildren(QToolButton) if b.isVisibleTo(widget) and b.text()
            and b.toolButtonStyle() != Qt.ToolButtonStyle.ToolButtonIconOnly and not b.autoRaise()]


def _border_contrast(button) -> float:
    """The border of ``button`` as drawn, against what is just outside it."""

    image = button.window().grab().toImage()
    corner = button.mapTo(button.window(), QPoint(0, 0))
    middle_y = corner.y() + button.height() // 2
    outside = QColor(image.pixel(max(corner.x() - 3, 0), middle_y))
    # the border is inside the margin of the sheet of the theme (1 px): the strongest of the first pixels
    return max(_contrast(QColor(image.pixel(corner.x() + dx, middle_y)), outside) for dx in range(4))


def test_decision67_the_buttons_of_text_of_input_data_have_a_border_at_3_to_1_in_both_themes():
    with program() as app:
        window = app.new_project()
        app.qapp.processEvents()
        for theme_name in ("light", "dark"):
            app.change_theme(theme_name)
            window.do_input_data("joints")
            dialog = window.input_dialog
            qapp().processEvents()
            buttons = _text_buttons(dialog.joints_tab)
            texts = {b.text() for b in buttons}
            assert {"Copy", "Paste", "Assign property to selected rows:", "Previous", "Next"} <= texts, texts
            for button in buttons:
                assert _border_contrast(button) >= 3.0, (theme_name, button.text(), _border_contrast(button))
            dialog.reject()
            qapp().processEvents()
        app.change_theme("light")


def test_decision67_the_buttons_of_the_tool_bar_and_the_arrows_have_no_border():
    with program() as app:
        window = app.new_project()
        for theme_name in ("light", "dark"):
            app.change_theme(theme_name)
            qapp().processEvents()
            buttons = {action.text(): window.toolbar.widgetForAction(action) for action in window.toolbar.actions()}
            buttons["fold"] = window.wedges_panel.fold  # an arrow that folds, auto-raised
            for name, button in buttons.items():
                if isinstance(button, QToolButton):
                    assert _border_contrast(button) < 1.5, (theme_name, name, _border_contrast(button))
        app.change_theme("light")


def test_decision67_the_button_of_a_distribution_has_a_border():
    with program() as app:
        window = app.new_project()
        window.run("settings_set", analyses={"probabilistic": True}, compute=False)
        window.refresh()
        for theme_name in ("light", "dark"):
            app.change_theme(theme_name)
            window.do_input_data("properties")
            dialog = window.input_dialog
            page = dialog.water_page
            dialog.properties_editor.tabs.setCurrentWidget(page)
            page.type_combo.setCurrentIndex(page.type_combo.findData("constant"))
            qapp().processEvents()
            assert page.distribution.text() == "No distribution"
            contrast = _border_contrast(page.distribution)
            assert contrast >= 3.0, (theme_name, contrast)
            dialog.reject()
            qapp().processEvents()
        app.change_theme("light")


# ------------------------------------------------------------ spec 012, decision 50


def test_decision50_the_fields_of_sampling_and_random_numbers_do_not_move_with_the_type_of_analysis():
    with program() as app:
        window = app.new_project()
        window.do_project_settings()
        dialog = window.settings_dialog
        dialog.show()
        analysis = dialog.page("Analysis")
        combo = analysis.types["probabilistic"]
        for title, field in (("Sampling", "method"), ("Random Numbers", "fixed")):
            page = dialog.page(title)
            dialog.stack.setCurrentWidget(page)
            qapp().processEvents()
            widget = getattr(page, field)
            places = []
            for probabilistic in (False, True, False):
                combo.setCurrentIndex(combo.findData(probabilistic))
                qapp().processEvents()
                places.append(widget.mapTo(dialog, QPoint(0, 0)).y())
            assert len(set(places)) == 1, (title, places)
            assert page.reason.text() == "" or page.reason.isVisible()
        dialog.reject()
