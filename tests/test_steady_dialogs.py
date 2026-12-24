# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001, decision 53 (Revision 01, R01-27, RF-3): a dialog keeps its size and its buttons while its content
changes; what no longer fits scrolls inside it.

Each dialog is walked as a user does: every check box and option button, every drop-down, every tab, every number
emptied and out of its range. The size of the dialog and the place of its first button (OK) are those it opened with,
in English and in Spanish, at its opening size and shrunk to its minimum. Before the change the red reason of a bad
number under a form grew it 18 px, the worst combination of the analyzer 30 px, and showing «Joint Properties» widened
«Input Data» 172 px. A scroll bar that appears is allowed: that is what is asked for."""

from __future__ import annotations

from _gui import answers, program, qapp
from PySide6.QtCore import QPoint, QSize
from PySide6.QtTest import QTest
from PySide6.QtWidgets import (QAbstractButton, QApplication, QCheckBox, QComboBox, QDialog, QDialogButtonBox,
                               QFormLayout, QLabel, QRadioButton, QTabWidget, QWidget)
from ogr_ui.i18n import set_language
from ogr_ui.testing.columns import interface_fonts
from test_combination_analyzer import five_joints

from ogr_coreblock.ui.editors import ValueBox
from ogr_coreblock.units import Quantity

#: actions that open no dialog of their own (or a browser), close the window, ask for a file or run a long task
SKIP = {"new", "open", "open_location", "close", "exit", "preferences", "save", "save_as", "help_topics", "print_report",
        "find_command", "new_view_window", "open_report_browser", "batch_compute", "automate", "copy_view",
        "copy_report", "compute_orientations", "export_samples", "tool_image", "relink_image", "compute",
        "import_dxf", "export_dxf", "save_report", "export_wedge_table", "export_workbook", "export_exchange",
        "export_axis_plot", "export_probability_view"}
GROUND_LINE = [(-30.0, 25.0), (30.0, 25.0)]


def _state(dialog) -> tuple:
    box = dialog.findChild(QDialogButtonBox)
    first = None
    if box is not None:
        shown = [b for b in box.buttons() if b.isVisible()]
        if shown:
            first = shown[0].mapTo(dialog, QPoint(0, 0)).toTuple()
    return QWidget.size(dialog).toTuple(), first


def walk(dialog) -> list:
    """The changes of size or of the place of OK while ``dialog`` is walked: [(what was done, (size, OK))]."""

    QTest.qWait(30)
    start = _state(dialog)
    moves = []

    def look(what: str) -> None:
        qapp().processEvents()
        now = _state(dialog)
        if now != start:
            moves.append((what, now))

    for button in dialog.findChildren(QAbstractButton):
        if isinstance(button, (QCheckBox, QRadioButton)) and button.isVisible() and button.isEnabled():
            was = button.isChecked()
            button.click()
            look(f"{type(button).__name__} {button.text()!r}")
            if isinstance(button, QCheckBox) and button.isChecked() != was:
                button.click()
                look(f"{type(button).__name__} {button.text()!r} back")
    for combo in dialog.findChildren(QComboBox):
        if not (combo.isVisible() and combo.isEnabled()):
            continue
        was = combo.currentIndex()
        for index in range(min(combo.count(), 8)):
            combo.setCurrentIndex(index)
            combo.activated.emit(index)
            look(f"drop-down {combo.itemText(index)!r}")
        combo.setCurrentIndex(was)
        combo.activated.emit(was)
    for tabs in dialog.findChildren(QTabWidget):
        if tabs.isVisible():
            was = tabs.currentIndex()
            for index in range(tabs.count()):
                tabs.setCurrentIndex(index)
                look(f"tab {tabs.tabText(index)!r}")
            tabs.setCurrentIndex(was)
    for box in dialog.findChildren(ValueBox):
        if box.isVisible() and box.isEnabled():
            text = box.lineEdit().text()
            box.lineEdit().setText("")
            look(f"number {text!r} emptied")
            box.lineEdit().setText("-99999999")
            look(f"number {text!r} out of range")
            box.lineEdit().setText(text)
            look(f"number {text!r} back")
    return moves


def _steady(dialog, shrink: bool) -> list:
    """The changes of ``dialog`` walked at its opening size and, with ``shrink``, again at its minimum."""

    moves = walk(dialog)
    if shrink:
        dialog.resize(dialog.minimumSize())
        qapp().processEvents()
        moves += [("(at its minimum) " + what, now) for what, now in walk(dialog)]
    return moves


def _window(app):
    window = five_joints(app)
    window.run("surface_set", kind="ground", vertices=[list(p) for p in GROUND_LINE])
    window.changed()
    qapp().processEvents()
    return window


def _no_file(*_args, **_kwargs):
    return ""


def _dialogs_of_the_window(window, shrink: bool) -> dict:
    """{key of the action: [changes]} for each dialog an action of the window opens."""

    found = {}
    seen = set()
    for key, action in window.actions_by_key.items():
        if key in SKIP or not action.isEnabled():
            continue
        before = {id(w) for w in QApplication.topLevelWidgets() if w.isVisible()}
        action.trigger()
        qapp().processEvents()
        opened = [w for w in QApplication.topLevelWidgets()
                  if w.isVisible() and id(w) not in before and isinstance(w, QDialog)]
        for dialog in opened:
            name = type(dialog).__name__
            if name not in seen:
                seen.add(name)
                found[f"{key} ({name})"] = _steady(dialog, shrink)
            dialog.close()
            qapp().processEvents()
        if window.command is not None:
            window.end_command()
    return found


def test_decision53_every_dialog_of_the_window_keeps_its_size_and_its_ok():
    with interface_fonts():
        for language, shrink in (("en", True), ("es", False)):
            with program() as app, answers(**{name: _no_file for name in (
                    "open_path", "save_path", "open_text_path", "save_text_path", "open_dxf_path", "save_dxf_path",
                    "open_joints_path", "open_properties_path", "save_csv_path", "open_image_path",
                    "save_image_path", "save_report_path", "save_table_path", "save_workbook_path", "save_dxf3d_path", "save_json_path")}):
                set_language(language)
                app.hide_field_stress_warning()  # the dialog, not its warning
                window = _window(app)
                found = _dialogs_of_the_window(window, shrink)
                assert len(found) >= 25, sorted(found)  # the walk reached the dialogs
                moved = {key: moves[:2] for key, moves in found.items() if moves}
                assert moved == {}, (language, moved)


def test_decision53_the_forms_that_grew_keep_their_size():
    """The forms a command or an edit opens, which the walk of the actions does not reach: «Edit Pressure» with its
    rows of points and «Whole perimeter», «View Limits» (+33 px before, a reason of two lines), the arc, the circle and
    the tolerance."""

    from ogr_infrablock.gui.annotation_dialogs import ScaleImageDialog
    from ogr_infrablock.gui.section_dialogs import ArcDialog, CircleDialog, ToleranceDialog, ViewLimitsDialog
    from ogr_infrablock.gui.support_dialogs import PressureDialog

    with program() as app:
        window = _window(app)
        units = window.units()
        pressure = PressureDialog(window, units, {"magnitude": 50.0, "active": False, "whole": False,
                                                  "start": [0.0, 0.0], "end": [1.0, 1.0]}, edit=True)
        for dialog in (pressure, ScaleImageDialog(window, units, (900, 700), [(0.0, 0.0), (900.0, 0.0)],
                                                  [(0.0, 0.0), (9.0, 0.0)]), ViewLimitsDialog(window, (0.0, 0.0, 10.0, 10.0), units), ArcDialog(window, units),
                       CircleDialog(window, units),
                       ToleranceDialog(window, "Simplify Boundary", "Removes the vertices.", 0.01, units)):
            dialog.open()
            qapp().processEvents()
            assert _steady(dialog, shrink=True) == [], type(dialog).__name__
            dialog.close()


def test_decision53_a_reason_of_one_line_brings_no_scroll_bar_and_a_taller_content_scrolls():
    from ogr_infrablock.gui.section_dialogs import FormDialog, GridOptionsDialog

    with program() as app:
        window = _window(app)
        dialog = GridOptionsDialog(window, {"visible": True, "style": "lines", "spacing": 1.0, "colour": None},
                                   window.units())
        dialog.open()
        qapp().processEvents()
        start = _state(dialog)
        dialog.automatic.setChecked(False)
        dialog.spacing.lineEdit().setText("")
        qapp().processEvents()
        assert dialog.reason_label.isVisible() and _state(dialog) == start
        assert not dialog.scroll.verticalScrollBar().isVisible()  # the line kept for the reason (decision 53)
        dialog.close()
        # a content taller than the screen opens inside it, with the bar, and does not grow
        tall = FormDialog(window, "Tall")
        for row in range(120):
            tall.form.addRow(QLabel(f"Row {row}"), QLabel("value"))
        tall.open()
        qapp().processEvents()
        room = tall.screen().availableGeometry().height()
        assert tall.height() <= room and tall.scroll.verticalScrollBar().isVisible()
        tall.close()


def test_decision53_input_data_opens_wide_enough_for_joint_properties_and_does_not_widen():
    with program() as app:
        window = _window(app)
        window.do_input_data("general")
        dialog = window.input_dialog
        qapp().processEvents()
        start = _state(dialog)
        dialog.tabs.setCurrentIndex(2)  # «Joint Properties»: its true width only once shown
        qapp().processEvents()
        assert _state(dialog) == start  # it was 172 px wider
        page = dialog.tabs.widget(2)
        assert page.width() >= page.minimumSizeHint().width()  # whole, without a sideways bar
        assert not dialog.scroll.horizontalScrollBar().isVisible()
        dialog.reject()


def test_decision53_the_analyzer_keeps_its_size_when_computed_and_out_of_date():
    with program() as app:
        window = five_joints(app)
        window.actions_by_key["combination_analyzer"].trigger()
        analyzer = window.analyzer
        qapp().processEvents()
        for shrink in (False, True):
            if shrink:
                analyzer.resize(analyzer.minimumSize())
                qapp().processEvents()
            start = _state(analyzer)
            analyzer.compute()  # the worst combination appears (+30 px before)
            qapp().processEvents()
            assert analyzer.worst_label.text() and _state(analyzer) == start
            window.run("excavation_set", trend=10.0 + 10.0 * shrink, plunge=0.0)  # «Out of date» (+20 px before)
            window.changed()
            qapp().processEvents()
            assert analyzer.state.isVisible() and _state(analyzer) == start
        analyzer.close()


def test_decision53_the_editors_of_the_core_this_program_opens_are_held():
    """«Bolt properties» («Grouted dowel» widened it 23 px) and the editor of a distribution of a button of a page of
    the joint properties: their editor in the scroll area, the reason and the buttons outside, and their size kept."""

    from ogr_infrablock.gui.distribution_button import DistributionButton
    from ogr_infrablock.gui.support_dialogs import bolt_properties_dialog

    with program() as app:
        window = _window(app)
        dialog = bolt_properties_dialog(window, window.document.project.section("support"), window.units())
        dialog.show()
        qapp().processEvents()
        assert dialog.scroll.widget() is dialog.editor and dialog.reason_label.parentWidget() is dialog
        assert _steady(dialog, shrink=True) == []
        dialog.close()
        button = DistributionButton(lambda: 10.0, Quantity.ANGLE, window.units(), "Friction angle")
        editor = button.edit()
        qapp().processEvents()
        assert editor.scroll.widget() is editor.editor
        assert _steady(editor, shrink=False) == []
        editor.close()
        button.deleteLater()


def test_decision53_a_form_keeps_its_rows_in_order_in_its_body():
    """The form is the same one, in a body: what each dialog puts in ``form`` is still there, before the reason and
    the buttons, which stay outside the scroll area."""

    from ogr_infrablock.gui.section_dialogs import ToleranceDialog

    with program() as app:
        window = _window(app)
        dialog = ToleranceDialog(window, "Simplify Boundary", "Removes the vertices.", 0.01, window.units())
        assert isinstance(dialog.body.layout(), QFormLayout) and dialog.body.layout() is dialog.form
        assert dialog.scroll.widget() is dialog.body
        layout = dialog.layout()
        assert [layout.itemAt(i).widget() for i in range(layout.count())] == [dialog.scroll, dialog.reason_label,
                                                                             dialog.buttons]
        assert dialog.minimumSize() == QSize(0, 0)  # fixed only when first shown
        dialog.open()
        qapp().processEvents()
        assert dialog.minimumSize().width() > 0 and dialog.size().expandedTo(dialog.minimumSize()) == dialog.size()
        dialog.close()
