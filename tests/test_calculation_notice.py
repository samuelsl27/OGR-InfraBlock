# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 012, decision 45 (R01-30, RF-5): when this process computes alone, the progress dialog says so with the time
left, in the language of the interface, and the line goes when the calculation ends. The dialog is made and never
shown (no modal dialog in a test)."""

from __future__ import annotations

from _gui import program, qapp
from test_probabilistic_window import _tutorial

from ogr_infrablock.core import processes
from ogr_infrablock.core.messages import Term, say
from ogr_infrablock.core.probabilistic import engine
from ogr_infrablock.core.project.compute import notice
from ogr_infrablock.gui.calculation_notice import NOTICE_NAME, noticed, relay_of


def test_rf5_the_line_of_the_progress_dialog_says_it_translated_and_goes_at_the_end():
    from ogr_ui.dialogs.progress_dialog import TaskProgressDialog
    from ogr_ui.i18n import set_language
    from PySide6.QtWidgets import QLabel

    with program() as app:
        window = app.new_project()
        dialog = TaskProgressDialog(window, "Computing", on_cancel=lambda: None)
        set_language("es")
        try:
            message = say("processes.left_minutes", reason=Term(processes.REASON_TERMS["memory"]), minutes=3)
            noticed(window, lambda: notice(message))
            qapp().processEvents()
            line = dialog.findChild(QLabel, NOTICE_NAME)
            assert line is not None and not line.isHidden()
            assert line.text() == "Calculando solo en este proceso (falta memoria libre): quedan unos 3 min"
            layout = dialog.layout()
            assert layout.indexOf(line) == layout.indexOf(dialog.bar) + 1  # under the bar
            noticed(window, lambda: notice(None))
            qapp().processEvents()
            assert line.isHidden()
        finally:
            set_language("en")
            dialog.finish()


def test_rf5_the_main_window_hears_what_the_probabilistic_analysis_says_while_it_computes_alone():
    with program() as app:
        window = _tutorial(app, samples=12, compute=False)
        heard = []
        relay_of(window).said.connect(heard.append)
        memory, inline = processes.available_memory, engine.INLINE_SECONDS
        processes.available_memory = lambda: int(1.4 * 2**30)  # no room for a group: this process alone
        engine.INLINE_SECONDS = 0.0  # a group is asked for, however quick the samples
        try:
            window.do_compute()
        finally:
            processes.available_memory, engine.INLINE_SECONDS = memory, inline
        qapp().processEvents()
        assert heard and heard[0].code == "processes.left_seconds" and heard[-1] is None
        assert heard[0].fields["reason"] == Term("not enough free memory")


def test_decision48_rf2_the_time_left_of_the_group_in_the_dialog_translated():
    """Spec 012, decision 48 (RF-2 of R01-13): while the group computes, «About N s left», in the language of the
    interface, under the bar; and the main window hears it from the probabilistic analysis with the group."""

    from ogr_ui.dialogs.progress_dialog import TaskProgressDialog
    from ogr_ui.i18n import set_language
    from PySide6.QtWidgets import QLabel

    with program() as app:
        window = app.new_project()
        dialog = TaskProgressDialog(window, "Computing", on_cancel=lambda: None)
        set_language("es")
        try:
            noticed(window, lambda: notice(say("probabilistic.left_seconds", seconds=42)))
            qapp().processEvents()
            assert dialog.findChild(QLabel, NOTICE_NAME).text() == "Quedan unos 42 s"
            noticed(window, lambda: notice(say("probabilistic.left_minutes", minutes=7)))
            qapp().processEvents()
            assert dialog.findChild(QLabel, NOTICE_NAME).text() == "Quedan unos 7 min"
        finally:
            set_language("en")
            dialog.finish()
    with program() as app:
        window = _tutorial(app, samples=40, compute=False)
        heard = []
        relay_of(window).said.connect(heard.append)
        inline, workers = engine.INLINE_SECONDS, engine.default_workers
        engine.INLINE_SECONDS = 0.0  # a group is asked for, however quick the samples
        engine.default_workers = lambda: 3
        try:
            window.do_compute()
        finally:
            engine.INLINE_SECONDS, engine.default_workers = inline, workers
        qapp().processEvents()
        assert heard and heard[-1] is None
        assert {h.code for h in heard[:-1]} <= {"probabilistic.left_seconds", "probabilistic.left_minutes"}
        assert len(heard) >= 2
