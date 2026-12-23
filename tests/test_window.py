# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001: the main window, off screen.

RF-3 (menus), RF-5, RF-9 to RF-11, RF-13, RF-15 to RF-22, RF-30 to RF-32, RF-34. Every question
the window would wait for is answered by the test (``_gui.answers``)."""

from __future__ import annotations

import json
import os
import stat
from pathlib import Path

from _fakes import BROKEN, CALLS, LONG, ON_STEP, END, PERIMETER, analyses
from _gui import answers, folder, program, qapp, recorder
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QPushButton

import ogr_coreblock
import ogr_ui
from ogr_ui.testing import menus

import ogr_infrablock
from ogr_infrablock.gui import questions


def _menu_titles(window) -> list[str]:
    return [a.text() for a in window.menuBar().actions()]


# ------------------------------------------------------------ T14: start and menus


def test_the_program_starts_with_the_default_project_and_every_action_in_a_menu():
    with program() as app:
        window = app.new_project()
        assert window.isVisible() and window.windowTitle().startswith("Project 1[*]")
        assert window.document.project.units == "metric_kpa" and not window.isWindowModified()
        assert menus.unreachable(window, window.actions_by_key) == []
        assert menus.silent_disabled(window, window.actions_by_key) == []
        assert menus.silent_disabled(window) == []
        assert _menu_titles(window) == ["File", "Edit", "View", "Analysis", "Geometry", "Joints", "Support",
                                        "Statistics", "Tools", "Window", "Help"]  # Tools: spec 011; Statistics: 012
        file_menu = [a.text() for a in window.menus["file"].actions() if not a.isSeparator()]
        assert file_menu == ["New", "Open...", "Open Recent", "Open File Location", "Save", "Save As...",
                             "Import DXF...", "Import Properties...", "Export DXF...", "Export Image...", "Save Report...",
                             "Print Report...", "Export Wedge Table...", "Export Project Workbook...", "Export 3D DXF...",
                             "Export Exchange Data...", "Batch Compute...", "Create Deterministic Model from Picked",
                             "Close", "Preferences...", "Exit"]
        # DXF: spec 002; the image of a view: spec 011; the report and the exports: spec 014; the model of a sample: 012;
        # the batch: spec 015; the properties of another project: spec 001, RF-38
        # an entry that opens a dialog ends in three dots, as in OGR-GUI (decision of 2026-12-08)
        texts = [a.text() for menu in window.menus.values() for a in menu.actions()]
        assert not [t for t in texts if "…" in t], texts
        assert window.calc_label.text() == "Ready"  # no analysis registered: nothing to compute


def test_the_file_menu_has_the_shortcuts_of_the_spec():
    # RF-17 (and RF-18, RF-20, RF-23, RF-28 for the other menus)
    with program() as app:
        window = app.new_project()
        wanted = {"new": "Ctrl+N", "open": "Ctrl+O", "save": "Ctrl+S", "save_as": "Ctrl+Shift+S", "close": "Ctrl+W",
                  "exit": "Ctrl+Q", "undo": "Ctrl+Z", "redo": "Ctrl+Y", "compute": "F9", "project_settings": "Ctrl+J",
                  "find_command": "Ctrl+K",
                  # spec 002, RF-24: the snaps (F9 stays «Compute»)
                  "snap": "Shift+F9", "ortho": "F8", "osnap": "F3",
                  # spec 002, RF-4, RF-5: the option letters of the drawing commands, and Escape
                  "draw_undo": "U", "draw_close": "C", "draw_table": "T", "draw_circle": "I", "draw_arc": "A",
                  "cancel_command": "Esc",
                  # spec 003, RF-25: «Input Data», as the reference program
                  "input_data": "Ctrl+D",
                  # spec 014, decision 5: the report («Info Viewer»), as the reference program (it was «Wedge
                  # Information»'s, spec 005, RF-22, until the report came)
                  "info_viewer": "Ctrl+I",
                  # spec 009, RF-1, RF-2: the section and the two designers, as the reference program; the letter
                  # that turns round a stretch being picked (decision 10)
                  "opening_section_view": "Ctrl+1", "perimeter_designer": "Ctrl+7", "end_designer": "Ctrl+8",
                  "reverse_direction": "R",
                  # spec 011, RF-1: the other views of the selector, as the reference program
                  "stereonet_view": "Ctrl+2", "wedge_view_3d": "Ctrl+3", "multi_perspective": "Ctrl+4",
                  "end_wedges_view": "Ctrl+5", "front_perspective": "Ctrl+6",
                  # spec 011, RF-22: copy the view, as the reference program
                  "copy_view": "Ctrl+C",
                  # spec 012, RF-14: the probability view, as the reference program
                  "probability_view": "Ctrl+0", "tunnel_axis_plot": "Ctrl+9"}
        have = {key: window.actions_by_key[key].shortcut().toString() for key in wanted}
        assert have == wanted
        others = [a.shortcut().toString() for key, a in window.actions_by_key.items() if key not in wanted]
        assert set(others) == {""}, others


def test_the_toolbar_has_the_commands_of_the_spec_and_undo_its_history():
    # RF-30: New, Open, Save, Undo with its history, Redo, Compute, Project Settings, Find Command
    with program() as app:
        window = app.new_project()
        keys = [a.data() for a in window.toolbar.actions() if not a.isSeparator()]
        # spec 011, RF-1: and, last, the drop-down of the views
        assert keys == ["new", "open", "save", "undo", "redo", "find_command", "compute", "project_settings", None]
        assert window.toolbar.widgetForAction(window.toolbar.actions()[-1]) is window.view_selector
        assert window.toolbar.widgetForAction(window.actions_by_key["undo"]).menu() is window.undo_menu
        # spec 001, decision 65 (R01-11, RF-6): every button with the icon of the suite, alone (it replaced the decision
        # of 2026-12-08, «every button with its text»); the name in its tip
        find = window.toolbar.widgetForAction(window.actions_by_key["find_command"])
        assert find.toolButtonStyle() == Qt.ToolButtonStyle.ToolButtonIconOnly and not find.icon().isNull()
        assert find.toolTip().startswith("Find Command")


def test_a_disabled_entry_says_why_on_the_status_bar_under_the_pointer():
    # RF-29: Qt shows no status tip of a disabled entry; the filter of OGR-GUI does
    with program() as app:
        window = app.new_project()
        window.show()
        edit = window.menus["edit"]
        redo = window.actions_by_key["redo"]
        assert not redo.isEnabled()
        edit.popup(window.mapToGlobal(window.menuBar().actionGeometry(edit.menuAction()).bottomLeft()))
        qapp().processEvents()
        QTest.mouseMove(edit, edit.actionGeometry(redo).center())
        qapp().processEvents()
        assert window.statusBar().currentMessage() == "There is nothing to redo"
        edit.hide()


def test_about_gives_the_versions():
    with program() as app:
        text = app.about_text()
        for version in (ogr_infrablock.__version__, ogr_coreblock.__version__, ogr_ui.__version__):
            assert version in text
        window = app.new_project()
        window.do_about()
        assert window.about_box.isVisible() and "OGR-CoreBlock" in window.about_box.text()


# ------------------------------------------------------------ T15: File


def test_open_file_location_waits_for_a_saved_file():
    with program() as app, folder() as where:
        window = app.new_project()
        action = window.actions_by_key["open_location"]
        assert not action.isEnabled() and "never been saved" in action.statusTip()
        shown = []
        with answers(save_path=lambda w, name: str(where / "tunel.ogrib"), reveal=shown.append):
            assert window.do_save()
            action.trigger()
        assert action.isEnabled() and shown == [where]
        assert window.windowTitle().startswith("tunel.ogrib")


def test_a_broken_file_says_why_and_leaves_the_open_projects():
    with program() as app, folder() as where:
        window = app.new_project()
        bad = where / "bad.ogrib"
        bad.write_text('{"format": "ogrib", "format_version": 1, "written_by": {}}', encoding="utf-8")
        tell = recorder()
        with answers(tell_error=tell):
            assert app.open_paths([bad], window) == []
        assert len(tell.told) == 1 and "units: the field is missing" in tell.told[0]
        assert app.windows() == [window] and len(app.workspace.documents) == 1


def test_a_file_changed_on_disk_asks_before_it_is_replaced():
    with program() as app, folder() as where:
        window = app.new_project()
        path = where / "a.ogrib"
        with answers(save_path=lambda w, name: str(path)):
            window.do_save()
        theirs = path.read_bytes().replace(b'"metric_kpa"', b'"metric_mpa"')
        path.write_bytes(theirs)
        asked = []
        with answers(ask_changed_on_disk=lambda w, name: asked.append(name) or questions.CANCEL):
            assert not window.do_save()
        assert asked == ["a.ogrib"] and path.read_bytes() == theirs
        with answers(ask_changed_on_disk=lambda w, name: questions.OVERWRITE):
            assert window.do_save()
        assert b'"metric_kpa"' in path.read_bytes()


def test_a_file_that_cannot_be_written_says_why_and_offers_save_as():
    with program() as app, folder() as where:
        window = app.new_project()
        path = where / "locked.ogrib"
        with answers(save_path=lambda w, name: str(path)):
            window.do_save()
        os.chmod(path, stat.S_IREAD)
        try:
            offered, tell = [], recorder()
            with answers(tell_error=tell, save_path=lambda w, name: offered.append(name) or ""):
                assert not window.do_save()
            assert len(tell.told) == 1 and "locked.ogrib cannot be saved" in tell.told[0]
            assert offered == ["locked.ogrib"]
        finally:
            os.chmod(path, stat.S_IREAD | stat.S_IWRITE)


# ------------------------------------------------------------ T16: recent files


def test_recent_files_keep_eight_and_drop_a_missing_one_saying_so():
    with program() as app, folder() as where:
        window = app.new_project()
        paths = []
        for n in range(9):
            path = where / f"p{n}.ogrib"
            with answers(save_path=lambda w, name, p=path: str(p)):
                window.do_save_as()
            paths.append(path)
        recent = app.recent_files()
        assert len(recent) == 8 and Path(recent[0]).name == "p8.ogrib" and "p0.ogrib" not in str(recent)
        assert Path(os.environ["OGR_SETTINGS_DIR"], "ogr-infrablock.ini").is_file()
        paths[5].unlink()
        app.open_recent(str(paths[5].resolve()), window)
        assert "p5.ogrib» is no longer there" in window.statusBar().currentMessage()
        assert len(app.recent_files()) == 7
        window._fill_recent()
        assert [a.text() for a in window.recent_menu.actions()][0] == "p8.ogrib"


# ------------------------------------------------------------ T17: projects, closing and exit


def test_a_file_already_open_brings_its_window_and_the_window_menu_lists_the_projects():
    with program() as app, folder() as where:
        window = app.new_project()
        path = where / "a.ogrib"
        with answers(save_path=lambda w, name: str(path)):
            window.do_save()
        assert app.open_paths([path]) == [window] and len(app.windows()) == 1
        second = app.new_project()
        second._fill_window_menu()
        entries = [(a.text(), a.isChecked()) for a in second.menus["window"].actions()]
        # spec 011, RF-23: «New View Window» first, then (spec 001, decision 62, R01-11) the orders that put the windows,
        # then the projects
        assert entries == [("New View Window", False), ("", False), ("Cascade", False), ("Tile Side by Side", False),
                           ("Tile Stacked", False), ("", False), ("a.ogrib", False), ("Project 2", True)]


def test_closing_asks_only_for_changes_of_the_model():
    with analyses(PERIMETER, END):
        with program() as app:
            window = app.new_project()
            window.actions_by_key["show_toolbar"].trigger()  # a change of display only
            asked = []
            with answers(ask_unsaved=lambda w, name: asked.append(name) or questions.CANCEL):
                window.apply_settings({"units": "metric_mpa", "analyses": {"perimeter": True, "end": True}})
                window.do_undo()  # back to the state of the new project
                assert window.close()
            assert asked == [] and app.windows() == [] and app.workspace.documents == {}


def test_exit_cancels_the_calculation_running_then_asks_and_closes_when_it_has_stopped():
    # RF-16. The progress dialog is modal for the whole program, so only the system closes a window
    # during a calculation (shutting down): the exit comes from the event loop of the calculation.
    import threading

    from PySide6.QtCore import QTimer

    with analyses(LONG, PERIMETER):
        with program() as app:
            window = app.new_project()
            window._tasks_threaded = True
            in_progress = threading.Event()
            exited = threading.Event()
            seen = {}

            def step():  # in the calculation's thread: wait, once, for the exit to come
                if not in_progress.is_set():
                    in_progress.set()
                    exited.wait(10)

            def leave():
                in_progress.wait(10)

                def answer(w, name):
                    seen["stopped before asking"] = w.task_worker is not None and w.task_worker.stop.is_set()
                    return questions.DISCARD

                with answers(ask_unsaved=answer):
                    seen["exit"] = app.exit()
                seen["still open while it stops"] = window in app.windows()
                exited.set()

            ON_STEP.append(step)
            window.apply_settings({"analyses": {"long": True, "perimeter": False}})
            QTimer.singleShot(0, leave)
            window.do_compute()  # spec 012, decision 17: a long analysis runs with «Compute», not after every change
            assert seen == {"stopped before asking": True, "exit": True, "still open while it stops": True}
            assert app.windows() == [] and app.workspace.documents == {}
            assert not window.isVisible()


def test_exit_asks_project_by_project_and_cancel_closes_nothing():
    with program() as app:
        one, two = app.new_project(), app.new_project()
        for window in (one, two):
            window.apply_settings({"units": "metric_mpa"})
        asked = []

        def answer(w, name):
            asked.append(name)
            return questions.DISCARD if name == "Project 1" else questions.CANCEL

        with answers(ask_unsaved=answer):
            assert not app.exit()
        assert asked == ["Project 1", "Project 2"] and len(app.windows()) == 2
        with answers(ask_unsaved=lambda w, name: questions.DISCARD):
            assert app.exit()
        assert app.windows() == [] and app.workspace.documents == {}


# ------------------------------------------------------------ T19: undo


def test_undo_names_its_step_and_the_drop_down_goes_back():
    with program() as app:
        window = app.new_project()
        undo = window.actions_by_key["undo"]
        assert not undo.isEnabled() and undo.statusTip() == "There is nothing to undo"
        window.apply_settings({"units": "metric_mpa"})
        window.apply_settings({"units": "imperial_psf"})
        assert undo.isEnabled() and undo.text() == "Undo: Project settings"
        window._fill_undo_menu()
        steps = window.undo_menu.actions()
        assert [a.text() for a in steps] == ["Project settings", "Project settings", "Project as opened or created"]
        assert steps[0].isChecked()
        steps[2].trigger()
        assert window.document.project.units == "metric_kpa" and window.actions_by_key["redo"].isEnabled()
        window.do_history()
        assert window.history_dialog.isVisible() and window.history_dialog.steps.count() == 3
        window.history_dialog._go(window.history_dialog.steps.item(1))
        assert window.document.project.units == "metric_mpa"


# ------------------------------------------------------------ T20: the calculation and the status bar


def test_without_auto_compute_results_wait_for_compute():
    with analyses(PERIMETER, END):
        with program() as app:
            app.set_auto_compute(False)
            window = app.new_project()
            assert CALLS == [] and window.calc_label.text() == "Results not computed"
            compute = window.actions_by_key["compute"]
            assert compute.isEnabled() and compute.shortcut().toString() == "F9"
            compute.trigger()
            assert CALLS == ["perimeter", "end"] and window.calc_label.text() == "Ready"
            assert not compute.isEnabled() and compute.statusTip() == "The results already belong to the model"
            window.apply_settings({"analyses": {"perimeter": True, "end": False}})
            assert window.calc_label.text() == "Results not computed"
            assert window.notes_label.text() == "End: analysis disabled in the project settings"
            window.actions_by_key["auto_compute"].trigger()  # on again: what was out of date is computed
            assert app.auto_compute and window.calc_label.text() == "Ready" and CALLS[-1] == "perimeter"


def test_a_failing_analysis_is_said_on_the_status_bar():
    with analyses(PERIMETER, BROKEN):
        with program() as app:
            window = app.new_project()
            assert window.notes_label.text() == "Broken: the calculation failed: the block is empty"
            assert window.calc_label.text() == "Ready"


def test_a_long_analysis_runs_in_the_background_and_cancel_leaves_the_old_result():
    with analyses(LONG, PERIMETER):
        with program() as app:
            window = app.new_project()
            # spec 012, decision 17: a long analysis is computed by «Compute», not after every change
            assert window.document.state_of("long").value == "missing"
            window.do_compute()
            assert window.document.state_of("long").value == "current"
            window._tasks_threaded = True  # the background thread, even off screen (ogr_ui.background)
            stops = []

            def cancel():  # what the Cancel button of the progress dialog does
                worker = getattr(window, "task_worker", None)
                if worker is not None and not stops:
                    stops.append(1)
                    worker.stop.set()

            ON_STEP.append(cancel)
            window.apply_settings({"analyses": {"long": True, "perimeter": False}})
            window.do_compute()
            assert stops == [1]
            assert "cancelled" in window.statusBar().currentMessage()
            assert window.document.state_of("long").value == "stale"
            assert window.calc_label.text() == "Results not computed"


# ------------------------------------------------------------ T23: no order depends on the focus


def test_shortcuts_answer_with_the_focus_anywhere_and_after_a_dialog():
    with program() as app:
        window = app.new_project()
        window.activateWindow()
        assert QTest.qWaitForWindowActive(window)
        # a widget of the window that is not a text field (a text field keeps Ctrl+Z for its own text)
        editor = QPushButton("child", window)
        window.toolbar.addWidget(editor)  # the central widget is the view of the section (spec 002)
        editor.setFocus()
        qapp().processEvents()
        window.apply_settings({"units": "metric_mpa"})
        window.do_project_settings()
        window.settings_dialog.reject()
        qapp().processEvents()
        # the system gives the activation back to the window when a dialog closes; the off-screen
        # platform has no window manager to do it
        window.activateWindow()
        assert QTest.qWaitForWindowActive(window)
        editor.setFocus()
        QTest.keyClick(editor, Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier)
        qapp().processEvents()
        assert window.document.project.units == "metric_kpa", "Ctrl+Z did not reach the window"
        QTest.keyClick(editor, Qt.Key.Key_Y, Qt.KeyboardModifier.ControlModifier)
        assert window.document.project.units == "metric_mpa", "Ctrl+Y did not reach the window"
        for spec_key in ("new", "save", "compute", "undo", "redo", "close", "exit"):
            action = window.actions_by_key[spec_key]
            assert action.shortcutContext() == Qt.ShortcutContext.WindowShortcut and action in window.actions()


def test_the_window_saves_what_the_api_saves():
    with program() as app, folder() as where:
        window = app.new_project()
        path = where / "w.ogrib"
        with answers(save_path=lambda w, name: str(path)):
            window.do_save()
        document = json.loads(path.read_text(encoding="utf-8"))
        assert document["format"] == "ogrib" and document["units"] == "metric_kpa"


def test_computing_does_not_make_closing_ask():
    # RF-15: a result never counts as a change (the reference program asks after a probabilistic run)
    with analyses(PERIMETER, END):
        with program() as app:
            app.set_auto_compute(False)
            window = app.new_project()
            window.actions_by_key["compute"].trigger()
            assert not window.isWindowModified()
            asked = []
            with answers(ask_unsaved=lambda w, name: asked.append(name) or questions.CANCEL):
                assert window.close()
            assert asked == []


def test_other_specs_have_their_place_on_the_status_bar():
    with program() as app:
        window = app.new_project()
        slot = window.status_slot("joints")
        slot.setText("J1: 45/180")
        assert window.status_slot("joints") is slot and slot.objectName() == "slot_joints"
        assert slot in window.statusBar().findChildren(type(slot))


def test_a_long_text_on_the_status_bar_does_not_widen_the_window():
    # Change of 2026-12-17 (OGR-GUI 0.2.2, StatusLabel): the state, the notes of the analyses and the places of the
    # other specs keep their size whatever their text; a cut text is whole in the tooltip
    from ogr_ui.widgets import StatusLabel

    with program() as app:
        window = app.new_project()
        labels = [window.calc_label, window.notes_label, window.status_slot("probabilistic")]
        assert all(isinstance(label, StatusLabel) for label in labels)
        before = window.minimumSizeHint().width()
        long = " · ".join(f"Wedge {n} overturns in sample {n * 7}" for n in range(2000))
        for label in labels:
            label.setText(long)
            label.setVisible(True)
        assert window.minimumSizeHint().width() <= before + 3 * 60 * window.fontMetrics().averageCharWidth()
        assert window.minimumSizeHint().width() < 5000
        window.resize(900, 600)
        assert labels[1].is_cut() and long.split(" · ")[0] in labels[1].shown_tool_tip()
