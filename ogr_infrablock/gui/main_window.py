# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The main window of one project (spec 001, RF-9 to RF-11, RF-15 to RF-22, RF-29 to RF-32,
RF-34).

One window per project, all in one process (RF-13; the controller is ``gui.app``). The window holds
no model: it shows the document the API keeps and edits it through the operations of the API
(RF-35), so a window can be rebuilt (a change of language, RF-33) without losing anything.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QByteArray, QEvent, Qt
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import QMainWindow, QMenu, QToolButton

from ogr_ui import command_search, disabled_reasons, file_folders
from ogr_ui.background import TaskCancelled
from ogr_ui.i18n import tr
from ogr_ui.widgets import StatusLabel
from ogr_ui.widgets.status_bar import OgrStatusBar
from ogr_infrablock.api.ops import call
from ogr_infrablock.core.messages import ProjectError, Said, Term, say
from ogr_infrablock.core.project.compute import ANALYSES
from ogr_infrablock.core.project.document import State
from ogr_infrablock.gui import documentation, questions
from ogr_infrablock.gui.about_dialog import AboutDialog
from ogr_infrablock.gui.actions import ACTIONS, SEPARATED_SUBMENUS, VIEW_SUBMENUS, gate, menus_in_use
from ogr_infrablock.gui.annotations_window import AnnotationsWindow
from ogr_infrablock.gui.app_icon import app_icon
from ogr_infrablock.gui.automation_window import AutomationWindow
from ogr_infrablock.gui.calculation_notice import run_noticed
from ogr_infrablock.gui.boundaries_window import BoundariesWindow
from ogr_infrablock.gui.excavation_window import ExcavationWindow
from ogr_infrablock.gui.history_dialog import HistoryDialog, step_names
from ogr_infrablock.gui.joints_window import JointsWindow
from ogr_infrablock.gui.orientation_window import OrientationWindow
from ogr_infrablock.gui.report_window import ReportWindow
from ogr_infrablock.gui.probabilistic_window import ProbabilisticWindow
from ogr_infrablock.gui.project_settings import ProjectSettingsDialog
from ogr_infrablock.gui.said import text_of
from ogr_infrablock.gui.scaling_window import ScalingWindow
from ogr_infrablock.gui.section_window import SectionWindow
from ogr_infrablock.gui.stress_window import StressWindow
from ogr_infrablock.gui.support_window import SupportWindow
from ogr_infrablock.gui.views_window import ViewsWindow
from ogr_infrablock.gui.water_window import WaterWindow
from ogr_infrablock.gui.wedges_window import WedgesWindow

#: spec 011, decision 58: the version of the state of the panels; a state of another is not restored
PANELS_VERSION = 1
#: spec 001, decision 65 (R01-11, RF-6): the icon of the suite of each command of the tool bar
TOOLBAR_ICONS = {"new": "new_project", "open": "open_project", "save": "save", "undo": "undo", "redo": "redo",
                 "find_command": "find_command", "compute": "compute", "project_settings": "project_settings"}


class MainWindow(ViewsWindow, AnnotationsWindow, SupportWindow, SectionWindow, BoundariesWindow, ExcavationWindow, JointsWindow, WedgesWindow, WaterWindow,
                 StressWindow, ScalingWindow, ProbabilisticWindow, OrientationWindow, ReportWindow, AutomationWindow,
                 QMainWindow):
    def __init__(self, app, project_id: str) -> None:
        super().__init__()
        self.app = app
        self.project_id = project_id
        # spec 001, decision 73: also in a window built without the controller (its dialogs take their parent's)
        self.setWindowIcon(app_icon())
        #: True while the controller closes this window itself (exit, a new language): no question
        self.closing_quietly = False
        #: True when the window was closed during a calculation: it closes once that has stopped (RF-16)
        self.close_when_done = False
        self.actions_by_key: dict[str, QAction] = {}
        self.menus: dict[str, QMenu] = {}
        self.history_dialog: HistoryDialog | None = None
        self._build_actions()
        self._build_menus()
        self._build_toolbar()
        self._build_status_bar()
        self._build_view()
        self._build_support()
        self._build_axis_panel()
        self._build_wedges_panel()
        self._build_scaling()
        self._build_probabilistic()
        self._build_orientation()
        self._build_report()
        self._build_views()
        self._build_annotations()
        self.reasons = disabled_reasons.install(self)
        # spec 001, decision 66 (R01-11, RF-7): the file dialogs start in the last folder of this window, the folder of
        # its project, the last folder of the program or Documents (``ogr_ui.file_folders``, which did not know where
        # this window keeps its project); decision 62: the controller places the window (``window_places``)
        file_folders.attach(self, preferences=app.prefs, project_path=lambda window: window.document.path)
        self.refresh()

    # -------------------------------------------------------- what it shows

    @property
    def document(self):
        return self.app.workspace.get(self.project_id)

    def project_name(self) -> str:
        document = self.document
        if document.path is not None:
            return document.path.name
        return tr("Project {number}").format(number=self.project_id.lstrip("p"))

    # -------------------------------------------------------- building

    def _build_actions(self) -> None:
        for spec in ACTIONS:
            if spec.key == "find_command":
                # OGR-GUI's command search (RF-28): its action already has the text, Ctrl+K as a
                # shortcut of the window and its tip; a window rebuilt in another language gets a new one
                action = command_search.install(self).action
                action.setData(spec.key)
                action.setProperty("tip", action.statusTip() or tr(spec.tip))
                self.actions_by_key[spec.key] = action
                continue
            action = QAction(tr(spec.text), self)
            # its English name for the command search, whatever the language shown (RF-28)
            action.setProperty(command_search.TR_KEY, spec.text)
            if spec.shortcut:
                action.setShortcut(QKeySequence(spec.shortcut))
                # the window's shortcut: it answers wherever the focus is in the window (B7, RF-34)
                action.setShortcutContext(Qt.ShortcutContext.WindowShortcut)
            if spec.tip:
                action.setStatusTip(tr(spec.tip))
                action.setProperty("tip", tr(spec.tip))
            action.setCheckable(spec.checkable)
            action.setData(spec.key)
            action.triggered.connect(getattr(self, f"do_{spec.key}"))
            self.addAction(action)  # shortcuts work even with the menu bar hidden
            self.actions_by_key[spec.key] = action

    def _build_menus(self) -> None:
        bar = self.menuBar()
        for key, title in menus_in_use():
            menu = bar.addMenu(tr(title))
            menu.setObjectName(f"menu_{key}")
            self.menus[key] = menu
        #: spec 001, decision 64 (R01-11, RF-5): the submenus of «View», made where their first action goes
        self.view_menus: dict[str, QMenu] = {}
        for spec in ACTIONS:
            menu = self.menus[spec.menu]
            if spec.submenu:
                if spec.submenu not in self.view_menus:
                    if spec.submenu in SEPARATED_SUBMENUS:
                        menu.addSeparator()
                    submenu = menu.addMenu(tr(VIEW_SUBMENUS[spec.submenu]))
                    submenu.setObjectName(f"menu_view_{spec.submenu}")
                    self.view_menus[spec.submenu] = submenu
                menu = self.view_menus[spec.submenu]
                if spec.separator_before and not menu.isEmpty():
                    menu.addSeparator()
            elif spec.separator_before:
                menu.addSeparator()
            menu.addAction(self.actions_by_key[spec.key])
            if spec.key == "open":
                self.recent_menu = menu.addMenu(tr("Open Recent"))
                self.recent_menu.aboutToShow.connect(self._fill_recent)
                self._fill_recent()
        self.menus["window"].aboutToShow.connect(self._fill_window_menu)
        self._fill_window_menu()

    def _build_toolbar(self) -> None:
        self.toolbar = self.addToolBar(tr("Main"))
        self.toolbar.setObjectName("main_toolbar")
        self.toolbar.setMovable(False)
        for spec in ACTIONS:
            if spec.toolbar:
                self.toolbar.addAction(self.actions_by_key[spec.key])
        # the history of the model as the drop down of Undo (RF-18)
        self.undo_menu = QMenu(self)
        self.undo_menu.aboutToShow.connect(self._fill_undo_menu)
        button = self.toolbar.widgetForAction(self.actions_by_key["undo"])
        if isinstance(button, QToolButton):
            button.setMenu(self.undo_menu)
            button.setPopupMode(QToolButton.ToolButtonPopupMode.MenuButtonPopup)
        # spec 001, decision 65 (R01-11, RF-6): the icon of the suite on every button, alone (it replaces the decision
        # of 2026-12-08, «every button with its text»); the name and the shortcut in its tip
        self.toolbar.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)
        self.set_toolbar_icons()
        self.actions_by_key["show_toolbar"].setChecked(True)

    def set_toolbar_icons(self) -> None:
        """Spec 001, decision 65: the icons of the bar, built in the theme now active (an icon keeps the colours of the
        theme it was built with: :meth:`apply_theme_colours` calls this again), and each button's tip."""

        from ogr_ui.resources import icons

        for key, name in TOOLBAR_ICONS.items():
            action = self.actions_by_key[key]
            action.setIcon(icons.icon(name))
            if key not in ("undo", "redo"):  # those two say their step (``refresh``)
                shortcut = action.shortcut().toString(QKeySequence.SequenceFormat.NativeText)
                name_shown = action.text().replace("...", "")
                action.setToolTip(tr("{name} ({shortcut})").format(name=name_shown, shortcut=shortcut) if shortcut
                                  else name_shown)
        if hasattr(self, "set_support_icons"):
            self.set_support_icons()

    def _build_status_bar(self) -> None:
        # the drawing status bar of OGR-GUI: an ElidingStatusBar with SNAP, GRID, ORTHO, OSNAP, the
        # coordinates and the X,Y entry (spec 002, RF-24, RF-35; plan, «La ventana usa OgrStatusBar»)
        # its labels that are off readable, the X,Y entry with a space and the message cut again: OGR-GUI 0.2.7
        # (spec 001, decision 61; the local copies of decision 55 and of spec 002, decisions 30, 31 and 33, gone)
        bar = OgrStatusBar(self)
        self.setStatusBar(bar)
        # Change of 2026-12-17 (OGR-GUI 0.2.2, with OGR-CoreBlock v0.1.9): the labels whose text grows are
        # StatusLabel, whose size does not depend on its text, so a long one never widens the window; a cut one
        # gives its whole text in its tooltip
        #: the state of the calculation (RF-32)
        self.calc_label = StatusLabel()
        self.calc_label.setObjectName("calc_state")
        #: what each analysis says when it is disabled or failed (RF-21, RF-27)
        self.notes_label = StatusLabel()
        self.notes_label.setObjectName("analysis_notes")
        bar.addPermanentWidget(self.notes_label)
        bar.addPermanentWidget(self.calc_label)
        #: the places other specs fill (the three joints: 004; minimum FS: 005; coordinates: 002, 011)
        self.status_slots: dict[str, StatusLabel] = {}
        self.actions_by_key["show_status_bar"].setChecked(True)

    def apply_theme_colours(self) -> None:
        """Spec 001, decision 56 (R01-28, RF-4): what this window keeps coloured takes the colours of the theme just
        applied — the coordinates, the separator and the labels of its status bar (OGR-GUI's ``retheme``, which the
        window never called: the coordinates stayed in the old colour, 1.27 on the new bar), and the view in front
        given its data again (a 3D view gets colours of the theme with them: its look has the theme, so the others do
        it when shown). The rest of the window reads the theme when it paints or refreshes; the mark of the active tab
        is in OGR-GUI's sheet since 0.2.7 (decision 61)."""

        self.statusBar().retheme()
        self.set_toolbar_icons()  # decision 65 (R01-11, RF-6)
        self._show_views()

    def status_slot(self, key: str) -> StatusLabel:
        """A permanent place of the status bar, made the first time a spec asks for it (RF-32)."""

        if key not in self.status_slots:
            label = StatusLabel()
            label.setObjectName(f"slot_{key}")
            self.statusBar().insertPermanentWidget(0, label)
            self.status_slots[key] = label
        return self.status_slots[key]

    # -------------------------------------------------------- the panels (spec 011, decision 58; R01-07)

    def panels_state(self) -> QByteArray:
        """Which panels are shown, where, floating or not, and their widths and heights (``saveState``)."""

        return self.saveState(PANELS_VERSION)

    def restore_panels(self, state) -> bool:
        """The panels as ``state`` says (one of :meth:`panels_state`); one that does not read is left out and the
        panels stay as they are. The commands of «View» that show them follow."""

        try:
            done = isinstance(state, QByteArray) and self.restoreState(state, PANELS_VERSION)
        except (TypeError, ValueError):
            done = False
        for key, dock in (("show_axis_panel", self.axis_panel), ("show_view_panel", self.view_panel),
                          ("show_wedges_panel", self.wedges_panel)):
            self.actions_by_key[key].setChecked(not dock.isHidden())
        return bool(done)

    # -------------------------------------------------------- refreshing (RF-15, RF-18, RF-29, RF-32)

    def refresh(self) -> None:
        document = self.document
        self.setWindowTitle(tr("{name}[*] — OGR InfraBlock").format(name=self.project_name()))
        self.setWindowModified(document.modified)
        history = document.history
        undo, redo = self.actions_by_key["undo"], self.actions_by_key["redo"]
        gate(undo, history.can_undo(), tr("There is nothing to undo"))
        undo.setText(tr("Undo: {step}").format(step=tr(history.undo_name())) if history.can_undo() else tr("Undo"))
        gate(redo, history.can_redo(), tr("There is nothing to redo"))
        redo.setText(tr("Redo: {step}").format(step=tr(history.redo_name())) if history.can_redo() else tr("Redo"))
        for action, short in ((undo, tr("Undo")), (redo, tr("Redo"))):
            action.setIconText(short)  # the tool bar keeps its short name; the step is in its tip
            # with its shortcut, as the other buttons of the bar (decision 65, R01-11)
            action.setToolTip(tr("{name} ({shortcut})").format(
                name=action.text(), shortcut=action.shortcut().toString(QKeySequence.SequenceFormat.NativeText)))
        gate(self.actions_by_key["history"], bool(history.steps()), tr("The model has not been changed yet"))
        gate(self.actions_by_key["open_location"], document.path is not None,
             tr("The project has never been saved: it has no folder yet"))
        if not ANALYSES:
            gate(self.actions_by_key["compute"], False, tr("There is no analysis to compute yet"))
        else:
            gate(self.actions_by_key["compute"], bool(document.out_of_date()),
                 tr("The results already belong to the model"))
        self.actions_by_key["auto_compute"].setChecked(self.app.auto_compute)
        self._gate_arrange()
        self._show_section()
        self._show_boundaries()
        self._show_water()
        self._show_excavation()
        self._show_joints()
        self._show_wedges()
        self._show_stress()
        self._show_support()
        self._show_scaling()
        self._show_probabilistic()
        self._show_views()
        self._show_orientation()
        self._show_report()
        self._show_annotations()
        self._show_automation()
        self._show_calculation()
        if self.history_dialog is not None:
            self.history_dialog.refresh()

    def _show_calculation(self, computing: bool = False) -> None:
        document = self.document
        states = document.states()
        if computing:
            state = tr("Computing...")
        elif document.out_of_date():  # spec 013: an analysis on demand is never «not computed» here
            state = tr("Results not computed")
        else:
            state = tr("Ready")
        self.calc_label.setText(state)
        notes = []
        for key, s in states.items():
            if s is State.DISABLED:
                # spec 012, decision 2: an analysis unticked by default (the probabilistic one) unticked is a choice of
                # the type of analysis, not one disabled
                if ANALYSES[key].default_on:
                    notes.append(text_of(say("compute.disabled", analysis=Term(ANALYSES[key].name))))
            elif s is State.FAILED:
                notes.append(text_of(document.results[key].error))
        self.notes_label.setText(" · ".join(notes))
        self.notes_label.setVisible(bool(notes))

    # -------------------------------------------------------- the API, and what follows a change

    def run(self, name: str, **arguments):
        """An operation of the API on this project; its error is said, and None returned."""

        try:
            return call(self.app.workspace, name, project_id=self.project_id, **arguments)
        except ProjectError as error:
            self.statusBar().showMessage(text_of(error.said), 10000)
            # a section refused because it crosses itself: where, in the view (spec 002, RF-19)
            self.mark_crossings(getattr(error, "crossings", ()))
            return None

    def changed(self) -> None:
        """After every change of the model: compute what is out of date if the user wants it
        (RF-19, RF-20), then show it."""

        if self.app.auto_compute:
            self.recompute(long=False)
        else:
            self.refresh()

    def recompute(self, long: bool = True) -> None:
        """RF-19, RF-22: the quick analyses here, the long ones in the background with Cancel; spec 012, decision 17:
        the long ones only with «Compute» (``long``), not after every change."""

        out = self.document.out_of_date()
        long = [k for k in out if ANALYSES[k].may_be_long] if long else []
        quick = [k for k in out if not ANALYSES[k].may_be_long]
        self._show_calculation(computing=True)
        if quick:
            self.run("compute", analyses=quick)
        if long:
            try:
                # spec 012, decision 45: what the calculation says while it runs, in the progress dialog
                run_noticed(self, lambda progress: call(
                    self.app.workspace, "compute", project_id=self.project_id, analyses=long, progress=progress),
                    tr("Computing"))
            except TaskCancelled:
                self.statusBar().showMessage(text_of(say("compute.cancelled")), 10000)
        if self.close_when_done:  # closed while it computed: now that it has stopped (RF-16)
            self.close()
            return
        self.refresh()

    def calculating(self) -> bool:
        """Whether a calculation of this window runs in the background now (``ogr_ui.background``)."""

        return getattr(self, "task_worker", None) is not None

    def cancel_calculation(self) -> None:
        """Stop the calculation running, as its Cancel button does; the previous results stay, out
        of date (RF-16, RF-22)."""

        worker = getattr(self, "task_worker", None)
        if worker is not None:
            worker.stop.set()

    # -------------------------------------------------------- File (RF-9 to RF-11, RF-17)

    def do_new(self) -> None:
        self.app.new_project()

    def do_open(self) -> None:
        path = questions.open_path(self)
        if path:
            self.app.open_paths([path], self)

    def do_open_location(self) -> None:
        if self.document.path is not None:
            questions.reveal(self.document.path.parent)

    def do_save(self) -> bool:
        return self.save(as_new=False)

    def do_import_properties(self) -> None:
        """RF-38: «Import Properties...», a dialog that is not modal."""

        from ogr_infrablock.gui.import_properties import ImportPropertiesDialog

        dialog = ImportPropertiesDialog(self)
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.properties_dialog = dialog
        dialog.show()
        dialog.browse()

    def apply_properties(self, path: str, chosen: list[dict]) -> dict | None:
        """RF-41: import the properties ``chosen`` of the project at ``path`` in one step; what the API answered, or
        None when it refused (said on the status bar)."""

        done = self.run("properties_import", path=path, chosen=chosen, compute=False)
        if done is not None:
            self.changed()
            self.statusBar().showMessage(tr("Properties imported from «{name}»: {count}").format(
                name=Path(path).name, count=len(done["imported"])), 10000)
        return done

    def do_save_as(self) -> bool:
        return self.save(as_new=True)

    def save(self, as_new: bool) -> bool:
        """RF-10, RF-11: save, asking where when there is no file yet; a file changed on disk asks
        before it is replaced; a file that cannot be written says why and offers another."""

        document = self.document
        path = None
        if as_new or document.path is None:
            path = questions.save_path(self, document.path.name if document.path else self.project_name())
            if not path:
                return False
        error = self._save_to(path, overwrite=False)
        if error is not None and error.code == "file.changed_on_disk":
            answer = questions.ask_changed_on_disk(self, document.path.name)
            if answer == questions.SAVE_AS:
                return self.save(as_new=True)
            if answer != questions.OVERWRITE:
                return False
            error = self._save_to(None, overwrite=True)
        if error is not None:
            questions.tell_error(self, tr("Save"), text_of(error))
            return False if as_new else self.save(as_new=True)
        self.app.add_recent(self.document.path)
        file_folders.remember_folder(self, self.document.path)  # spec 001, decision 66 (R01-11, RF-7)
        self.statusBar().showMessage(tr("Saved {name}").format(name=self.document.path.name), 5000)
        self.refresh()
        return True

    def _save_to(self, path, overwrite: bool) -> Said | None:
        # spec 001, decision 63 (R01-11, RF-2): the view in front goes in the file, out of the model
        self.document.window["view"] = self.current_view
        try:
            call(self.app.workspace, "project_save", project_id=self.project_id, path=path, overwrite=overwrite)
        except ProjectError as error:
            return error.said
        return None

    def do_close(self) -> None:
        self.close()

    def do_preferences(self) -> None:
        self.app.show_preferences(self)

    def do_exit(self) -> None:
        self.app.exit()

    def _fill_recent(self) -> None:
        self.recent_menu.clear()
        recent = self.app.recent_files()
        if not recent:
            empty = self.recent_menu.addAction(tr("No recent files"))
            gate(empty, False, tr("No project has been opened or saved yet"))
            return
        for path in recent:
            action = self.recent_menu.addAction(Path(path).name)
            action.setStatusTip(path)
            action.setData(path)
            action.triggered.connect(lambda _=False, p=path: self.app.open_recent(p, self))

    # -------------------------------------------------------- Edit (RF-18)

    def do_undo(self) -> None:
        if self.run("undo", compute=False) is not None:
            self.changed()

    def do_redo(self) -> None:
        if self.run("redo", compute=False) is not None:
            self.changed()

    def go_to_step(self, index: int) -> None:
        if self.run("history_go_to", index=index, compute=False) is not None:
            self.changed()

    def do_history(self) -> None:
        if self.history_dialog is None:
            self.history_dialog = HistoryDialog(self)
            self.history_dialog.destroyed.connect(lambda *_: setattr(self, "history_dialog", None))
        self.history_dialog.show()
        self.history_dialog.raise_()

    def _fill_undo_menu(self) -> None:
        self.undo_menu.clear()
        history = self.document.history
        names = step_names(history)
        for index in range(len(names) - 1, -1, -1):  # the newest first
            action = self.undo_menu.addAction(names[index])
            action.setCheckable(True)
            action.setChecked(index == history.index)
            action.triggered.connect(lambda _=False, i=index: self.go_to_step(i))

    # -------------------------------------------------------- View

    def do_show_toolbar(self, shown: bool) -> None:
        self.toolbar.setVisible(shown)

    def do_show_status_bar(self, shown: bool) -> None:
        self.statusBar().setVisible(shown)

    # -------------------------------------------------------- Analysis (RF-19 to RF-27)

    def do_compute(self) -> None:
        self.recompute()

    def do_auto_compute(self, on: bool) -> None:
        self.app.set_auto_compute(on)

    def do_project_settings(self) -> None:
        settings = self.run("settings_get")
        if settings is None:
            return
        dialog = ProjectSettingsDialog(self, settings, self.app.save_user_defaults, self.app.forget_user_defaults)
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.accepted.connect(lambda: self.apply_settings(dialog.values()))
        self.settings_dialog = dialog
        dialog.open()

    def apply_settings(self, values: dict) -> None:
        if self.run("settings_set", compute=False, **values) is not None:
            self.changed()

    # -------------------------------------------------------- Window and Help

    def _gate_arrange(self) -> None:
        """Spec 001, decision 62 (R01-11, RF-1): putting the windows needs two projects."""

        several = len(self.app.windows()) > 1
        for key in ("cascade", "tile_side_by_side", "tile_stacked"):
            gate(self.actions_by_key[key], several, tr("There is only one project open"))

    def do_cascade(self) -> None:
        self.app.arrange("cascade")

    def do_tile_side_by_side(self) -> None:
        self.app.arrange("side_by_side")

    def do_tile_stacked(self) -> None:
        self.app.arrange("stacked")

    def changeEvent(self, event) -> None:  # noqa: N802 (Qt API)
        # spec 001, decision 62 (R01-11, RF-1): the window activated last is the one a new project window follows
        if event.type() == QEvent.Type.ActivationChange and self.isActiveWindow():
            self.app.used(self)
        super().changeEvent(event)

    def _fill_window_menu(self) -> None:
        menu = self.menus["window"]
        self._gate_arrange()
        menu.clear()
        # spec 011, RF-23: the actions of «Window» first, then the projects with their windows of views
        for spec in ACTIONS:
            if spec.menu == "window":
                if spec.separator_before:
                    menu.addSeparator()
                menu.addAction(self.actions_by_key[spec.key])
        menu.addSeparator()
        for window in self.app.windows():
            action = menu.addAction(window.project_name())
            action.setCheckable(True)
            action.setChecked(window is self)
            action.setStatusTip(tr("Bring this project's window to the front"))
            action.triggered.connect(lambda _=False, w=window: self.app.activate(w))
            for view_window in getattr(window, "view_windows", []):
                entry = menu.addAction("    " + view_window.title())
                entry.setStatusTip(tr("Bring this window of views to the front"))
                entry.triggered.connect(lambda _=False, v=view_window: (v.show(), v.raise_(), v.activateWindow()))

    def do_help_topics(self) -> None:
        documentation.open_documentation(self)  # spec 001, decision 74

    def do_about(self) -> None:
        self.about_dialog = AboutDialog(self)
        self.about_dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.about_dialog.open()

    # -------------------------------------------------------- closing (RF-15)

    def closeEvent(self, event) -> None:  # noqa: N802 (Qt API)
        if self.closing_quietly or self.app.may_close(self):
            if self.calculating():
                # RF-16: the calculation stops first; the window closes when it has (recompute)
                self.cancel_calculation()
                self.closing_quietly = self.close_when_done = True
                event.ignore()
                return
            event.accept()
            for view_window in list(getattr(self, "view_windows", [])):  # spec 011, RF-23: they close with it
                view_window.close()
            self.app.forget(self)
        else:
            event.ignore()

