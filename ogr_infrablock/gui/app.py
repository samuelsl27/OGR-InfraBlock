# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The controller of the program: its windows, its preferences and its look (spec 001, RF-5, RF-13,
RF-16, RF-17, RF-20, RF-26, RF-33; plan, «Una ventana por proyecto dentro de un proceso»).

One workspace of the API holds every open project; one window shows each. The documents live in the
workspace, not in the windows, so the windows can be rebuilt in another language with the same
projects, histories and results (RF-33, as OGR Data does).

The preferences that outlive a session (language, theme, automatic computation, recent files, the
user's default settings) are kept by ``ogr_ui.Preferences``, which the tests point at a folder of
their own (``OGR_SETTINGS_DIR``, rule 5).
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import ogr_coreblock
import ogr_ui
from ogr_ui import file_folders, qt_catalog, themes, window_places
from ogr_ui.dialogs.preferences_dialog import PreferencesDialog
from ogr_ui.i18n import current_language, set_language, tr
from ogr_ui.user_prefs import Preferences

import ogr_infrablock
from ogr_infrablock.api.ops import call
from ogr_infrablock.api.ops.settings import analysis_data
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.core.excavation.model import ANALYSIS
from ogr_infrablock.core.messages import ProjectError, say
from ogr_infrablock.gui import questions, theme
from ogr_infrablock.gui.app_icon import app_icon
from ogr_infrablock.gui.main_window import MainWindow, text_of

APPLICATION = "OGR InfraBlock"
FILE_STEM = "ogr-infrablock"
RECENT_KEY, RECENT_MAX = "recent_files", 8
AUTO_COMPUTE_KEY = "auto_compute"
DEFAULTS_KEY = "project_defaults"
#: the grid of the view of the section (spec 002, RF-23): a preference of the user, not of a project
GRID_KEY = "grid"
GRID_DEFAULTS = {"visible": True, "style": "lines", "spacing": None, "colour": None}
#: spec 005, RF-22: the data the panel and the table of the wedges show, a preference of the user
WEDGE_FIELDS_KEY = "wedge_fields"
#: spec 007, RF-15: whether the view writes the values of the points of the water pressure grid
WATER_VALUES_KEY = "water_grid_values"
#: spec 007, RF-27: whether the view colours the pressure the grid gives
WATER_PRESSURE_KEY = "water_grid_pressure"
#: spec 008, RF-1: whether the user hid the warning of the field stress
STRESS_WARNING_KEY = "field_stress_warning"
#: spec 009, RF-25, RF-27: the columns of «Bolt Information» and the bolts the designers draw
BOLT_FIELDS_KEY = "bolt_fields"
BOLT_VISIBILITY_KEY = "bolt_visibility"
#: spec 009, decision 36 (R01-08, RF-7): the bolts the designers draw, their own (the one above is the 3D views')
DESIGNER_BOLT_VISIBILITY_KEY = "designer_bolt_visibility"
#: spec 011, RF-18: how much a data tip says
DATA_TIPS_KEY = "data_tips"
#: spec 011, RF-19: the display options the user made those of the new projects
DISPLAY_DEFAULTS_KEY = "display_defaults"
#: spec 011, decision 58 (R01-07): how the panels of the last window closed were laid out
PANELS_KEY = "main_window_state"
#: spec 001, decision 62 (R01-11, RF-1): the least size of the first window of all (the size every window had before)
FIRST_SIZE = (1100, 700)


def tiles(count: int, available, minimum, side_by_side: bool) -> list:
    """Spec 001, decision 62 (R01-11, RF-1): the rectangles of ``count`` windows tiled in ``available`` (a ``QRect``),
    side by side (columns, row after row) or stacked (rows, column after column). A window cannot be smaller than
    ``minimum`` (a ``QSize``): when ``count`` columns (rows) would be narrower (lower) than it, fewer are made and the
    rest go to the next row (column)."""

    from PySide6.QtCore import QRect

    if count <= 0:
        return []
    if side_by_side:
        across = min(count, max(1, available.width() // max(1, minimum.width())))
        down = math.ceil(count / across)
    else:
        down = min(count, max(1, available.height() // max(1, minimum.height())))
        across = math.ceil(count / down)
    width, height = available.width() // across, available.height() // down
    cells = []
    for k in range(count):
        column, row = (k % across, k // across) if side_by_side else (k // down, k % down)
        cells.append(QRect(available.left() + column * width, available.top() + row * height, width, height))
    return cells


def preferences() -> Preferences:
    return Preferences(APPLICATION, FILE_STEM)


class InfraBlockApp:
    def __init__(self, qapp, prefs: Preferences | None = None) -> None:
        self.qapp = qapp
        # spec 001, decision 73: the program's icon for every window and dialog, those without a parent too
        qapp.setWindowIcon(app_icon())
        self.prefs = prefs or preferences()
        # the window decides when to compute (quick here, long in the background: RF-22)
        self.workspace = Workspace(auto_compute=False)
        self._windows: list[MainWindow] = []
        #: spec 001, decision 62 (R01-11, RF-1): the project window activated last, which the next one follows
        self._used: MainWindow | None = None
        self._preferences_dialog = None
        # spec 001, decision 67 (R01-11, RF-8): a border on the buttons of text out of a tool bar (local copy until the
        # themes of OGR-GUI give it)
        from ogr_infrablock.gui import text_buttons

        text_buttons.install(qapp)

    # -------------------------------------------------------- preferences (RF-17, RF-20, RF-26)

    def _get(self, key: str, default=None):
        return self.prefs.settings().value(key, default)

    def _set(self, key: str, value) -> None:
        settings = self.prefs.settings()
        if value is None:
            settings.remove(key)
        else:
            settings.setValue(key, value)
        settings.sync()

    @property
    def auto_compute(self) -> bool:
        return str(self._get(AUTO_COMPUTE_KEY, "true")).lower() != "false"

    def set_auto_compute(self, on: bool) -> None:
        self._set(AUTO_COMPUTE_KEY, "true" if on else "false")
        for window in self.windows():
            if on:
                window.recompute()  # what became out of date while it was off (RF-20)
            else:
                window.refresh()

    def wedge_fields(self) -> list[str]:
        """Spec 005, RF-22: the keys of the data of a wedge the panel and the table show."""

        from ogr_infrablock.gui.wedge_fields import DEFAULT_FIELDS

        text = self._get(WEDGE_FIELDS_KEY)
        try:
            value = json.loads(text) if text else None
        except (TypeError, ValueError):
            value = None
        return [str(k) for k in value] if isinstance(value, list) else list(DEFAULT_FIELDS)

    def set_wedge_fields(self, keys) -> None:
        self._set(WEDGE_FIELDS_KEY, json.dumps(list(keys)))
        for window in self.windows():
            window.refresh()

    def water_grid_values(self) -> bool:
        """Spec 007, RF-15: whether the view writes the values of the points of the grid (not by default, as the
        reference program)."""

        return self._get(WATER_VALUES_KEY) == "true"

    def set_water_grid_values(self, on: bool) -> None:
        self._set(WATER_VALUES_KEY, "true" if on else "false")
        for window in self.windows():
            window.refresh()

    def water_grid_pressure(self) -> bool:
        """Spec 007, RF-27: whether the view colours the pressure the grid gives (not by default)."""

        return self._get(WATER_PRESSURE_KEY) == "true"

    def set_water_grid_pressure(self, on: bool) -> None:
        self._set(WATER_PRESSURE_KEY, "true" if on else "false")
        for window in self.windows():
            window.refresh()

    def bolt_fields(self) -> list[str]:
        """Spec 009, RF-25: the columns of «Bolt Information» (all of them until the user chooses)."""

        from ogr_infrablock.gui.bolt_info import COLUMN_KEYS

        text = self._get(BOLT_FIELDS_KEY)
        try:
            value = json.loads(text) if text else None
        except (TypeError, ValueError):
            value = None
        return [str(k) for k in value] if isinstance(value, list) else list(COLUMN_KEYS)

    def set_bolt_fields(self, keys) -> None:
        self._set(BOLT_FIELDS_KEY, json.dumps(list(keys)))
        for window in self.windows():
            window.refresh()

    def designer_bolt_visibility(self) -> str:
        """Spec 009, decision 36 (R01-08, RF-7): the bolts the two designers draw: all (by default; those that do not
        act faint), those that cross a wedge or none."""

        from ogr_infrablock.gui.support_drawing import VISIBILITY

        value = self._get(DESIGNER_BOLT_VISIBILITY_KEY)
        return value if value in VISIBILITY else "all"

    def set_designer_bolt_visibility(self, value: str) -> None:
        self._set(DESIGNER_BOLT_VISIBILITY_KEY, value)
        for window in self.windows():
            window.refresh()

    def bolt_visibility(self) -> str:
        """Spec 011, RF-13 (spec 009, RF-27): the bolts the 3D views draw: those that cross a wedge (by default), all or
        none; the designers have their own since R01-08 (:meth:`designer_bolt_visibility`)."""

        from ogr_infrablock.gui.support_drawing import VISIBILITY

        value = self._get(BOLT_VISIBILITY_KEY)
        return value if value in VISIBILITY else VISIBILITY[0]

    def set_bolt_visibility(self, value: str) -> None:
        self._set(BOLT_VISIBILITY_KEY, value)
        for window in self.windows():
            window.refresh()

    def data_tip_mode(self):
        """Spec 011, RF-18 (decision 25): how much a data tip says, «Max» by default."""

        from ogr_ui.data_tip_mode import DataTipMode

        value = self._get(DATA_TIPS_KEY)
        return next((m for m in DataTipMode if m.value == value), DataTipMode.MAXIMUM)

    def set_data_tip_mode(self, mode) -> None:
        self._set(DATA_TIPS_KEY, mode.value)
        for window in self.windows():
            window.refresh()

    def field_stress_warning_hidden(self) -> bool:
        """Spec 008, RF-1: whether the user ticked «Do not show this warning again» (decision 1)."""

        return self._get(STRESS_WARNING_KEY) == "hidden"

    def hide_field_stress_warning(self) -> None:
        self._set(STRESS_WARNING_KEY, "hidden")

    def recent_files(self) -> list[str]:
        value = self._get(RECENT_KEY, [])
        if isinstance(value, str):
            value = [value] if value else []
        return [str(v) for v in value][:RECENT_MAX]

    def add_recent(self, path) -> None:
        path = str(Path(path).resolve())
        recent = [p for p in self.recent_files() if Path(p) != Path(path)]
        self._set(RECENT_KEY, [path, *recent][:RECENT_MAX])

    def remove_recent(self, path) -> None:
        self._set(RECENT_KEY, [p for p in self.recent_files() if p != str(path)])

    def user_defaults(self) -> dict | None:
        text = self._get(DEFAULTS_KEY)
        try:
            value = json.loads(text) if text else None
        except (TypeError, ValueError):
            return None
        return value if isinstance(value, dict) else None

    def save_user_defaults(self, values: dict) -> None:
        """«Make current settings the default» with the values of the dialog (RF-26)."""

        stored = {"units": values["units"], "settings": {"analyses": dict(values.get("analyses", {}))}}
        # spec 003, RF-28: the mode, the end wedges, the design FS and the standard are settings too
        changes = {key: values.get(key) for key in ("mode", "end_wedges", "design_fs", "design_standard", "standards")}
        if any(v is not None for v in changes.values()):
            try:
                stored["analysis"] = analysis_data(ANALYSIS.write(ANALYSIS.default()), **changes)
            except ProjectError:
                pass  # a standard that is not there is not stored: the defaults are not trusted
        if isinstance(values.get("probabilistic"), dict):  # spec 012: the settings of the sampling too
            from ogr_infrablock.core.messages import FieldError
            from ogr_infrablock.core.probabilistic.model import PROBABILISTIC

            data = PROBABILISTIC.write(PROBABILISTIC.default())
            data.update({k: v for k, v in values["probabilistic"].items() if k in data and k != "variables"})
            try:
                stored["probabilistic"] = PROBABILISTIC.write(PROBABILISTIC.read(data, "probabilistic"))
            except FieldError:
                pass  # not trusted
        self._set(DEFAULTS_KEY, json.dumps(stored))

    def forget_user_defaults(self) -> None:
        self._set(DEFAULTS_KEY, None)

    def display_defaults(self) -> dict | None:
        """Spec 011, RF-19 (decision 26): the display options of the new projects, as the file writes them (None: those
        of the program); one this version does not read is not trusted."""

        from ogr_infrablock.core.messages import FieldError
        from ogr_infrablock.core.views.model import read_display, write_display

        text = self._get(DISPLAY_DEFAULTS_KEY)
        try:
            return write_display(read_display(json.loads(text), "display")) if text else None
        except (TypeError, ValueError, FieldError):
            return None

    def save_display_defaults(self, display: dict | None) -> None:
        """«Make current settings the default» of «Display Options» (None: back to those of the program)."""

        self._set(DISPLAY_DEFAULTS_KEY, None if display is None else json.dumps(display))

    def grid(self) -> dict:
        """The grid of the view (spec 002, RF-23): shown, «lines» or «dots», spacing in metres (None:
        automatic) and colour (None: the theme's). A stored value that is not valid is not trusted."""

        grid = dict(GRID_DEFAULTS)
        try:
            stored = json.loads(self._get(GRID_KEY) or "{}")
        except (TypeError, ValueError):
            stored = {}
        if isinstance(stored, dict):
            if isinstance(stored.get("visible"), bool):
                grid["visible"] = stored["visible"]
            if stored.get("style") in ("lines", "dots"):
                grid["style"] = stored["style"]
            spacing = stored.get("spacing")
            if isinstance(spacing, (int, float)) and not isinstance(spacing, bool) and spacing > 0:
                grid["spacing"] = float(spacing)
            if isinstance(stored.get("colour"), str) and stored["colour"].startswith("#"):
                grid["colour"] = stored["colour"]
        return grid

    def set_grid(self, changes: dict) -> None:
        """Change the grid, remember it and show it in every window."""

        grid = {**self.grid(), **changes}
        self._set(GRID_KEY, json.dumps(grid))
        for window in self.windows():
            window.apply_grid()

    # -------------------------------------------------------- projects (RF-5, RF-13, RF-16)

    def windows(self) -> list[MainWindow]:
        return list(self._windows)

    def used(self, window: MainWindow) -> None:
        """Spec 001, decision 62 (R01-11, RF-1): ``window`` was activated: the next project window follows it."""

        self._used = window

    def last_used(self) -> MainWindow | None:
        """The project window activated last that is still open and shown; without one, the last shown."""

        shown = [w for w in self._windows if w.isVisible()]
        if self._used in shown:
            return self._used
        return shown[-1] if shown else None

    def _show(self, project_id: str) -> MainWindow:
        window = MainWindow(self, project_id)
        # spec 001, decision 62 (R01-11, RF-1): the size and the state of the window used last, a little down and right;
        # with none open, those of the last one closed (also in another session); the first of all, most of the screen
        from PySide6.QtCore import QSize

        window_places.place_project_window(window, used=self.last_used(), preferences=self.prefs,
                                           base=QSize(*FIRST_SIZE))
        saved = self._get(PANELS_KEY)  # spec 011, decision 58: the panels as the user left them
        if saved is not None:
            window.restore_panels(saved)
        self._windows.append(window)
        window.show()
        self._used = window
        self._gate_arrange()
        return window

    def _gate_arrange(self) -> None:
        """Spec 001, decision 62: «Cascade» and «Tile» of every window follow how many projects are open."""

        for window in self._windows:
            window._gate_arrange()

    def arrange(self, kind: str) -> None:
        """Spec 001, decision 62 (R01-11, RF-1): the project windows (not the windows of views) in cascade («cascade»),
        side by side («side_by_side») or stacked («stacked»), in the available area of the screen of the window used
        last, in the order of «Window»; a maximized or minimized one becomes normal first."""

        from PySide6.QtCore import QPoint, QRect, QSize

        windows = [w for w in self._windows if w.isVisible() or w.isMinimized()]
        if not windows:
            return
        used = self.last_used() or windows[0]
        available = used.screen().availableGeometry()
        for window in windows:
            if window.isMaximized() or window.isMinimized() or window.isFullScreen():
                window.showNormal()
        self.qapp.processEvents()
        if kind == "cascade":
            step = window_places.CASCADE
            size = QSize(max(int(available.width() * 0.75), available.width() - step * (len(windows) - 1)),
                         max(int(available.height() * 0.75), available.height() - step * (len(windows) - 1)))
            size = size.boundedTo(available.size())
            room = QPoint(available.width() - size.width(), available.height() - size.height())
            places = []
            for k in range(len(windows)):
                # back to the corner when the next step would leave the screen
                offset = step * (k % (1 + min(room.x(), room.y()) // step)) if step else 0
                places.append(QRect(available.topLeft() + QPoint(offset, offset), size))
        else:
            minimum = QSize(max(w.minimumSizeHint().width() for w in windows),
                            max(w.minimumSizeHint().height() for w in windows))
            places = tiles(len(windows), available, minimum, kind == "side_by_side")
        for window, frame in zip(windows, places):
            # the frame of the window in ``frame``: its own geometry is inside its title and borders
            inner, outer = window.geometry(), window.frameGeometry()
            window.setGeometry(frame.adjusted(inner.left() - outer.left(), inner.top() - outer.top(),
                                              inner.right() - outer.right(), inner.bottom() - outer.bottom()))
        self.activate(used)

    def new_project(self) -> MainWindow:
        defaults = self.user_defaults()
        display = self.display_defaults()
        if display is not None:  # spec 011, RF-19: the display options the user made the default
            from ogr_infrablock.core.views.model import ProbabilityDisplay, write_probability

            # spec 012: with the default options of the probability view
            defaults = {**(defaults or {}), "views": {"display": display, "annotations": [],
                                                      "probability": write_probability(ProbabilityDisplay())}}
        # spec 001, decision 57 (R01-28, RF-6): the properties it starts with, named in the language of the window
        summary = call(self.workspace, "project_new", defaults=defaults, compute=False, tr=tr)
        window = self._show(summary["project_id"])
        window.changed()
        return window

    def open_paths(self, paths, parent=None) -> list[MainWindow]:
        """RF-8, RF-9, RF-13: each file in its window; one already open is brought to the front; one
        that cannot be read says why and leaves the open projects as they were."""

        shown = []
        for path in paths:
            try:
                summary = call(self.workspace, "project_open", path=str(path), compute=False)
            except ProjectError as error:
                questions.tell_error(parent, tr("Open"), text_of(error.said))
                continue
            if summary["already_open"]:
                window = self.window_of(summary["project_id"])
                self.activate(window)
            else:
                window = self._show(summary["project_id"])
                if "converted" in summary:
                    converted = say("file.converted", **summary["converted"]["fields"])
                    window.statusBar().showMessage(text_of(converted), 15000)
                window.changed()
                window.show_saved_view()  # spec 001, decision 63 (R01-11, RF-2)
            self.add_recent(path)
            # spec 001, decision 66 (R01-11, RF-7): its folder, where the next file dialog of the program starts
            file_folders.remember_folder(window, path)
            shown.append(window)
        return shown

    def open_recent(self, path: str, parent: MainWindow) -> None:
        if not Path(path).is_file():
            self.remove_recent(path)
            parent.statusBar().showMessage(
                tr("«{name}» is no longer there: taken off the list").format(name=Path(path).name), 10000)
            return
        self.open_paths([path], parent)

    def window_of(self, project_id: str) -> MainWindow:
        return next(w for w in self._windows if w.project_id == project_id)

    def activate(self, window: MainWindow) -> None:
        window.show()
        window.raise_()
        window.activateWindow()

    def may_close(self, window: MainWindow) -> bool:
        """RF-15: a project with unsaved changes asks once: save, don't save, or cancel."""

        if not window.document.modified:
            return True
        answer = questions.ask_unsaved(window, window.project_name())
        if answer == questions.SAVE:
            return window.save(as_new=False)
        return answer == questions.DISCARD

    def forget(self, window: MainWindow) -> None:
        """A window has closed: its project too, unless the window is being rebuilt."""

        if window in self._windows:
            self._windows.remove(window)
        if not getattr(window, "rebuilding", False):  # spec 011, decision 58: for the next window
            self._set(PANELS_KEY, window.panels_state())
            # spec 001, decision 62 (R01-11, RF-1): its size, place and state, for the next window opened with none open
            window_places.remember_project_window(window, self.prefs)
        if self._used is window:
            self._used = None
        self._gate_arrange()
        if not getattr(window, "rebuilding", False) and window.project_id in self.workspace.documents:
            call(self.workspace, "project_close", project_id=window.project_id, discard=True)

    def exit(self) -> bool:
        """RF-16: cancel the calculation running, then ask project by project; Cancel in any stops
        the exit and closes nothing. A window whose calculation is stopping closes once it has."""

        for window in self.windows():
            window.cancel_calculation()
        for window in self.windows():
            if not self.may_close(window):
                return False
        for window in self.windows():
            window.closing_quietly = True
            window.close()
        return True

    # -------------------------------------------------------- look (RF-33)

    def show_preferences(self, parent: MainWindow) -> None:
        dialog = PreferencesDialog(parent, active_theme=themes.current_theme(self.qapp))
        dialog.language_changed.connect(self.change_language)
        dialog.theme_changed.connect(self.change_theme)
        self._preferences_dialog = dialog
        dialog.open()

    def change_theme(self, name: str) -> None:
        theme.apply(self.qapp, name)
        # spec 001, decision 51: since OGR-GUI 0.2.4 (OGR-CoreBlock v0.1.15) the icons follow the theme by themselves;
        # the window no longer makes the one of the command search again. Decision 56 (R01-28, RF-4): what a window
        # keeps coloured (its status bar, its sheet) takes the colours of the new theme
        for window in self.windows():
            window.apply_theme_colours()
        from ogr_infrablock.gui import text_buttons

        text_buttons.retheme()  # spec 001, decision 67 (R01-11, RF-8)
        self.prefs.save_theme(name)

    def change_language(self, code: str) -> None:
        """The new language at once: every window is built again with the same project, history,
        results, size and place (RF-33; as OGR Data, without retranslating widget by widget)."""

        set_language(code)
        qt_catalog.switch_qt_translator(self.qapp, code)
        self.prefs.save_language(code)
        self.rebuild_windows()

    def rebuild_windows(self) -> None:
        active = self.qapp.activeWindow()
        for old in self.windows():
            new = MainWindow(self, old.project_id)
            new.restoreGeometry(old.saveGeometry())
            new.restore_panels(old.panels_state())  # spec 011, decision 58
            new.toolbar.setVisible(old.toolbar.isVisible())
            new.actions_by_key["show_toolbar"].setChecked(old.toolbar.isVisible())
            new.statusBar().setVisible(old.statusBar().isVisible())
            new.actions_by_key["show_status_bar"].setChecked(old.statusBar().isVisible())
            self._windows[self._windows.index(old)] = new
            if old.isVisible():
                new.show()
                if not old.isMaximized():  # restoreGeometry keeps a window inside the screen it guesses
                    new.resize(old.size())
                    new.move(old.pos())
            was_used = self._used is old
            old.rebuilding = True
            old.closing_quietly = True
            old.close()
            old.deleteLater()
            if was_used:  # spec 001, decision 62
                self._used = new
            if old is active:
                self.activate(new)

    def about_text(self) -> str:
        return tr("OGR InfraBlock {program}\nOGR-CoreBlock {core}\nOGR-GUI {gui}\n\n"
                  "Stability of the wedges that joints form around underground excavations.\n"
                  "© 2026 Samuel Sáez López (UPCT). AGPL-3.0-or-later.").format(
            program=ogr_infrablock.__version__, core=ogr_coreblock.__version__, gui=ogr_ui.__version__)


def apply_saved_look(qapp, prefs: Preferences) -> None:
    """The language and the theme of the last session, before any window is built."""

    language = prefs.saved_language()
    if language and language != current_language():
        set_language(language)
    qt_catalog.switch_qt_translator(qapp, current_language())
    # spec 001, decisions 55 and 61 (R01-28, RF-1, RF-3): the style of the suite, which draws the arrows of the numeric
    # fields and the chosen row of a list (OGR-GUI 0.2.7), once, before the theme (the palette the light theme keeps is
    # the style's)
    themes.install_style(qapp)
    saved = prefs.saved_theme()
    if saved:
        theme.apply(qapp, saved)
