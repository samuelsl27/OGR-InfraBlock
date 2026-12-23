# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What the main window does with the section of the excavation (spec 002): its view, the grid and
the snaps, the drawing commands and the actions of the menu «Geometry» and of «View».

A mixin of :class:`~ogr_infrablock.gui.main_window.MainWindow`, so that each spec's part of the window
is read on its own; it uses what the window has (``document``, ``run``, ``changed``, ``actions_by_key``,
``status_slot``) and edits the project only through the API.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QEvent, QObject, Qt

from ogr_coreblock.ui.editors import Units
from ogr_coreblock.units import Quantity
from ogr_ui.i18n import tr
from ogr_ui.numbers import format_number

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.core.messages import say
from ogr_infrablock.gui.actions import gate
from ogr_infrablock.gui import questions
from ogr_infrablock.gui.coordinate_table import CoordinateTableDialog
from ogr_infrablock.gui.dxf_dialog import DxfImportDialog
from ogr_infrablock.gui.said import said_of, text_of
from ogr_infrablock.gui.section_commands import AddVertices, DeleteVertices, DrawSection, MoveVertices
from ogr_infrablock.gui.section_dialogs import ArcDialog, CircleDialog, GridOptionsDialog, TemplateDialog, \
    ToleranceDialog, ViewLimitsDialog
from ogr_infrablock.gui.section_view import SectionView

#: the actions that need a section, grey without one with the reason (spec 002, RF-33)
NEEDS_A_SECTION = ("delete_section", "add_vertices", "move_vertices", "delete_vertices", "simplify", "cleanup",
                   "export_dxf")
#: the actions of the option letters of the drawing commands (spec 002, RF-4 to RF-9)
LETTER_ACTIONS = {"u": "draw_undo", "c": "draw_close", "t": "draw_table", "i": "draw_circle", "a": "draw_arc"}
#: spec 002, decision 34 (R01-09, RF-5): the commands of the section in the menu of the right button (None: a line)
SECTION_MENU = ("add_vertices", "move_vertices", "delete_vertices", None, "simplify", "cleanup", None, "delete_section")
#: and those that end the command running, after its options
COMMAND_MENU = (None, "finish_command", "cancel_command")


class _LettersInEntry(QObject):
    """A letter of an option typed in the X,Y entry of OGR-GUI and Enter runs the option; Enter on an
    empty entry finishes the command (plan, «Letras de opción»). Anything else is the entry's."""

    def __init__(self, window) -> None:
        super().__init__(window)
        self.window = window

    def eventFilter(self, obj, event) -> bool:  # noqa: N802 (Qt API)
        if event.type() == QEvent.Type.KeyPress and event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            command = self.window.command
            text = obj.text().strip().lower()
            if command is not None and text in command.letters():
                obj.clear()
                command.option(text)
                return True
            if command is not None and not text:
                command.finish()
                return True
        return False


class _TypingToEntry(QObject):
    """Spec 002, decision 29 (Revision 01, R01-27, RF-2): while a drawing command runs, a character typed with the
    focus on the drawing goes to the X,Y entry of OGR-GUI, which takes the focus; after a click on the drawing the
    keys were lost and the command kept waiting (B7: no command depends on the focus).

    Keys without text (Enter finishes, Escape cancels, arrows, Delete) and those with Ctrl or Alt stay with the
    drawing and the window. The letters of the options are shortcuts of the window while the command takes them: Qt
    runs them before the key reaches the drawing, so they never come here. Without a command, or with the status bar
    hidden (no entry), nothing changes."""

    def __init__(self, window) -> None:
        super().__init__(window)
        self.window = window

    def eventFilter(self, obj, event) -> bool:  # noqa: N802 (Qt API)
        if event.type() != QEvent.Type.KeyPress or self.window.command is None:
            return False
        text = event.text()
        modifiers = event.modifiers() & (Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.AltModifier
                                         | Qt.KeyboardModifier.MetaModifier)
        entry = self.window.statusBar().coord_input
        if not text or not text.isprintable() or modifiers or not entry.isVisible():
            return False
        from PySide6.QtCore import QCoreApplication
        from PySide6.QtGui import QKeyEvent

        entry.setFocus(Qt.FocusReason.OtherFocusReason)
        QCoreApplication.sendEvent(entry, QKeyEvent(QEvent.Type.KeyPress, event.key(), event.modifiers(), text,
                                                    event.isAutoRepeat(), event.count()))
        return True


class SectionWindow:
    """The section's part of the main window."""

    def _build_view(self) -> None:
        """The view of the section (spec 002, RF-35), the first of the stack of views of the central area (spec
        011, RF-1: ``gui.views_window``)."""

        from PySide6.QtWidgets import QStackedWidget

        self.view = SectionView(self)
        self.stack = QStackedWidget()
        self.stack.setObjectName("views")
        self.stack.addWidget(self.view)
        self.setCentralWidget(self.stack)
        self.view.cursor_moved.connect(self._show_cursor)
        self.command = None
        self.view.picked.connect(lambda x, y: self.command is not None and self.command.point(x, y))
        self.view.window_picked.connect(
            lambda *rect: self.command is not None and self.command.window_rect(*rect))
        self.view.finished.connect(lambda: self.command is not None and self.command.finish())
        bar = self.statusBar()
        bar.manual_coords_submitted.connect(self._typed_point)
        self._letters_filter = _LettersInEntry(self)
        bar.coord_input.installEventFilter(self._letters_filter)
        self._typing_filter = _TypingToEntry(self)
        self.view.installEventFilter(self._typing_filter)
        self.grid_dialog: GridOptionsDialog | None = None
        # the GRID indicator is the one place its state lives; the menu follows it (RF-23, RF-24)
        self.statusBar().grid.toggled.connect(self._grid_toggled)
        self.apply_grid()
        # the same for the snaps (RF-24): the indicator moves the engine and the menu
        bar, settings = self.statusBar(), self.view.engine.settings
        for key, label in (("snap", bar.snap), ("ortho", bar.ortho), ("osnap", bar.osnap)):
            label.toggled.connect(lambda on, k=key: self._snap_toggled(k, on))
            self._snap_toggled(key, label.isChecked())

    def _snap_toggled(self, key: str, on: bool) -> None:
        setattr(self.view.engine.settings, key, on)
        self.actions_by_key[key].setChecked(on)
        self.view.update()

    def apply_grid(self) -> None:
        """The grid the user keeps (``gui.app``) in the view, the indicator and the menu (RF-23)."""

        grid = self.app.grid()
        view = self.view
        view.grid_visible, view.grid_style = grid["visible"], grid["style"]
        view.grid_spacing, view.grid_colour = grid["spacing"], grid["colour"]
        self.statusBar().grid.setChecked(grid["visible"])
        self.actions_by_key["grid"].setChecked(grid["visible"])
        view.update()

    def _grid_toggled(self, on: bool) -> None:
        self.actions_by_key["grid"].setChecked(on)
        if self.app.grid()["visible"] != on:
            self.app.set_grid({"visible": on})

    def units(self) -> Units:
        """The units of the project, to show and read numbers in the window (B12), with the decimals of each unit (spec
        001, decision 54): those of the API, so a dialog writes what the panel and the report write."""

        key = self.document.project.units
        return Units(system=unit_systems.system(key), decimals=unit_systems.decimals_of(key))

    def _show_cursor(self, x: float, y: float) -> None:
        """RF-35: the coordinates of the cursor in the length unit of the project."""

        from ogr_coreblock.units import Quantity

        units = self.units()
        self.statusBar().coord_label.setText(tr("X: {x}   Y: {y} {unit}").format(
            x=format_number(units.shown(x, Quantity.LENGTH), 3, signed=True),
            y=format_number(units.shown(y, Quantity.LENGTH), 3, signed=True), unit=units.symbol(Quantity.LENGTH)))

    def _show_section(self) -> None:
        """The section of the project in the view (spec 002, RF-35), redrawn after every change (B2)."""

        section = self.document.project.section("section")
        vertices = () if section is None else section.vertices
        self.view.empty_text = text_of(say("section.none"))
        if self.view.section != vertices:
            self.view.set_section(vertices)
        for key in NEEDS_A_SECTION:
            if key in self.actions_by_key:
                gate(self.actions_by_key[key], section is not None, text_of(say("section.none")))
        self.gate_command_actions()

    # -------------------------------------------------------- the drawing commands (RF-3 to RF-14)

    def start_command(self, command) -> None:
        """Run ``command``; the one running before ends (as Escape)."""

        if self.command is not None:
            self.end_command()
        self.command = command
        self.view.markers = []
        # spec 002, decision 29 (R01-27, RF-2): what is typed after choosing the command goes to the X,Y entry through
        # the drawing, also when the focus was on another widget (a field of the side panel)
        self.view.setFocus(Qt.FocusReason.OtherFocusReason)
        self.command_changed()

    def end_command(self) -> None:
        self.command = None
        self.command_changed()

    def command_changed(self) -> None:
        """Show what the command running asks and draws, and enable its letters (B6)."""

        command, view = self.command, self.view
        slot = self.status_slot("command")
        slot.setText(command.prompt() if command is not None else "")
        slot.setVisible(command is not None)
        view.preview = command.preview() if command is not None else []
        view.follow(view.preview)  # decision 32 (R01-09, RF-3): what is drawn out of the view brings the view to it
        view.rubber = command is not None and command.rubber()
        view.windows_enabled = command is not None and command.picks_windows()
        view.selected = set(getattr(command, "selected", ()))
        view.free_points = getattr(command, "free", False)  # spec 011, RF-28
        view.labels = command.labels() if hasattr(command, "labels") else []
        reference = command.reference() if command is not None else None
        view.set_reference(reference)
        units = self.units()
        self.statusBar().set_point_reference(None if reference is None else (
            units.shown(reference[0], Quantity.LENGTH), units.shown(reference[1], Quantity.LENGTH)))
        self.gate_command_actions()
        view.update()

    def gate_command_actions(self) -> None:
        command = self.command
        letters = command.letters() if command is not None else ()
        for letter, key in LETTER_ACTIONS.items():
            if key in self.actions_by_key:
                gate(self.actions_by_key[key], letter in letters,
                     tr("Only while drawing a section or a surface") if command is None
                     else tr("Not at this step of the command"))
        gate(self.actions_by_key["cancel_command"], command is not None, tr("No drawing command is running"))
        gate(self.actions_by_key["finish_command"], command is not None and command.can_finish(),
             tr("No drawing command is running") if command is None else tr("Not at this step of the command"))

    # -------------------------------------------------------- the menu of the right button (decision 34; R01-09, RF-5)

    def fill_menu(self, menu, keys) -> None:
        """The actions ``keys`` of the menus in ``menu`` (they keep their state and the reason when grey, rule 3); None
        is a line, never first nor two together."""

        for key in keys:
            if key is None:
                actions = menu.actions()
                if actions and not actions[-1].isSeparator():
                    menu.addSeparator()
            elif key in self.actions_by_key:
                menu.addAction(self.actions_by_key[key])

    def geometry_menu(self, x: float, y: float):
        """The menu of the right button at (x, y) of the view of the section: the options of the drawing command
        running (the letters it takes now, «Finish Command» and «Cancel Command»), or else the commands of the surface
        under the cursor (spec 006, decision 18), or else those of the section, when (x, y) is in it or on its contour;
        None elsewhere and in a designer (its own menu)."""

        from PySide6.QtWidgets import QMenu

        from ogr_infrablock.gui.section_view import distance_to_polyline, inside_polygon

        if getattr(self, "view_mode", "section") != "section":
            return None
        menu = QMenu(self)
        if self.command is not None:
            letters = self.command.letters()
            options = [key for letter, key in LETTER_ACTIONS.items() if letter in letters]
            self.fill_menu(menu, options + list(COMMAND_MENU))
        else:
            kind = self.surface_at(x, y)
            section = self.view.section
            if kind is not None:
                self.fill_surface_menu(menu, kind)
            elif section and (inside_polygon(section, x, y)
                              or distance_to_polyline(section, x, y, closed=True) <= self.view.pick_tolerance()):
                self.fill_menu(menu, SECTION_MENU)
        if menu.actions() and menu.actions()[-1].isSeparator():
            menu.removeAction(menu.actions()[-1])
        return menu if [a for a in menu.actions() if not a.isSeparator()] else None

    def _typed_point(self, x: float, y: float) -> None:
        """A point of the X,Y entry, in the length unit of the project, to the command (RF-3)."""

        if self.command is None:
            self.statusBar().showMessage(tr("Start a drawing command to give it points"), 5000)
            return
        units = self.units()
        if hasattr(self.command, "typed"):  # spec 011, RF-28: a point to click, not to type
            self.command.typed(units.internal(x, Quantity.LENGTH), units.internal(y, Quantity.LENGTH))
            return
        self.command.point(units.internal(x, Quantity.LENGTH), units.internal(y, Quantity.LENGTH))

    def mark_crossings(self, crossings) -> None:
        """RF-19: where a refused section crosses itself, until the next change (none: take the marks
        away)."""

        if crossings or self.view.markers:
            self.view.markers = list(crossings)
            self.view.update()

    def put_section(self, vertices, notes=()) -> bool:
        """Put the section drawn (RF-5, RF-7, RF-8, RF-11); what it says, and ``notes`` of the drawing
        (a circle made with the fewest segments), in the status bar. Whether it was put."""

        done = self.run("section_set", vertices=[list(p) for p in vertices], compute=False)
        if done is None:
            return False
        said = [text_of(note) for note in notes] + [text_of(said_of(note)) for note in done["notes"]]
        if done["replaced"]:
            said.insert(0, tr("The section was replaced: Ctrl+Z brings back the previous one"))
        self.changed()
        if said:
            self.statusBar().showMessage(" · ".join(said), 10000)
        return True

    def said_by(self, done: dict, *extra: str) -> None:
        """What an edit of the section says (its notes, and ``extra`` first), on the status bar."""

        said = [e for e in extra if e] + [text_of(said_of(note)) for note in done.get("notes", [])]
        if said:
            self.statusBar().showMessage(" · ".join(said), 10000)

    def do_section_template(self) -> None:
        """RF-31: the template dialog; accepted, the template is the section, in one step."""

        dialog = TemplateDialog(self, self.units())
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.accepted.connect(lambda: self._put_template(dialog.values()))
        self.template_dialog = dialog
        dialog.open()

    def _put_template(self, values: dict) -> None:
        done = self.run("section_template", compute=False, **values)
        if done is not None:
            self.changed()
            self.said_by(done, tr("The section was replaced: Ctrl+Z brings back the previous one")
                         if done["replaced"] else "")

    def do_delete_section(self) -> None:
        """RF-15: the project without a section, in one step; Ctrl+Z brings it back (B9)."""

        if self.run("section_delete", compute=False) is not None:
            self.changed()
            self.statusBar().showMessage(tr("The section was deleted: Ctrl+Z brings it back"), 10000)

    def _tolerance_dialog(self, operation: str, title: str, explanation: str) -> None:
        from ogr_infrablock.core.section.geometry import default_tolerance

        section = self.document.project.section("section")
        if section is None:
            return
        dialog = ToleranceDialog(self, title, explanation, default_tolerance(section.vertices), self.units())
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.accepted.connect(lambda: self._clean(operation, dialog.values()))
        self.tolerance_dialog = dialog
        dialog.open()

    def _clean(self, operation: str, values: dict) -> None:
        done = self.run(operation, compute=False, **values)
        if done is not None:
            self.changed()
            self.tell(said_of(done["message"]))

    def do_simplify(self) -> None:
        """RF-16."""

        self._tolerance_dialog("section_simplify", tr("Simplify Boundary"),
                               tr("Removes the vertices nearer the line of their two neighbours than the tolerance."))

    def do_cleanup(self) -> None:
        """RF-17."""

        self._tolerance_dialog("section_cleanup", tr("Geometry Cleanup"),
                               tr("Joins the consecutive vertices nearer than the tolerance and removes the collinear "
                                  "ones."))

    # -------------------------------------------------------- DXF (RF-26 to RF-30)

    def _read_dxf(self, path: str, unit: str = "m", tolerance: float | None = None) -> dict | None:
        """``dxf_read`` of the API (it needs no project); its error is said, and None returned."""

        from ogr_infrablock.api.ops import call
        from ogr_infrablock.core.messages import ProjectError

        try:
            return call(self.app.workspace, "dxf_read", path=path, unit=unit, tolerance=tolerance)
        except ProjectError as error:
            self.tell(error.said)
            return None

    def do_import_dxf(self) -> None:
        path = questions.open_dxf_path(self)
        if not path:
            return
        first = self._read_dxf(path)
        if first is None:
            return
        if first["units_proposed"] and first["units_proposed"] != "m":
            first = self._read_dxf(path, first["units_proposed"]) or first
        dialog = DxfImportDialog(self, path, lambda unit, tol: self._read_dxf(path, unit, tol), self.units(), first,
                                 lambda kind, vertices, closed: self.run("surface_check", kind=kind,
                                                                         vertices=vertices, closed=closed))
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.accepted.connect(lambda: self._put_dxf(dialog.values()))
        self.dxf_dialog = dialog
        dialog.open()

    def _put_guides(self, values: dict) -> None:
        """RF-38: the polylines ticked, as guides on the view of the section, which shows them."""

        done = self.run("dxf_guides", **{k: v for k, v in values.items() if k != "target"})
        if done is None:
            return
        self.set_view("section")
        self.refresh()
        items = self.document.project.section("views").annotations
        self.frame_points([p for number in done["numbers"] for p in items[number - 1].points])
        self.statusBar().showMessage(tr("Guides added: {count}. Points snap to them and they do not enter the "
                                        "calculation").format(count=done["count"]), 10000)

    def _put_dxf(self, values: dict) -> None:
        if values.get("target") == "guide":
            self._put_guides(values)
            return
        done = self.run("dxf_import", compute=False, **values)
        if done is not None:
            self.changed()
            if values.get("target", "section") == "section":
                replaced = tr("The section was replaced: Ctrl+Z brings back the previous one")
            else:
                replaced = tr("The surface was replaced: Ctrl+Z brings back the previous one")
            self.said_by(done, replaced if done["replaced"] else "")

    def do_export_dxf(self) -> None:
        """RF-30: the section in a DXF R12, in the layer «SECTION»."""

        name = (self.document.path.stem if self.document.path else self.project_name()) + ".dxf"
        path = questions.save_dxf_path(self, name)
        if path and self.run("dxf_export", path=path) is not None:
            self.statusBar().showMessage(tr("The section was exported to {name}").format(name=Path(path).name), 10000)

    def do_add_section(self) -> None:
        self.start_command(DrawSection(self))

    def do_draw_undo(self) -> None:
        if self.command is not None:
            self.command.option("u")

    def do_draw_close(self) -> None:
        if self.command is not None:
            self.command.option("c")

    def open_table(self, command) -> None:
        """RF-6: the table with the vertices of ``command``; accepted, they go back to it (RF-7)."""

        dialog = CoordinateTableDialog(self, command.points, self.units())
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.accepted.connect(lambda: self.command is command and command.take_table(dialog.points()))
        self.table_dialog = dialog
        dialog.open()

    def open_circle(self, command) -> None:
        """RF-8: the circle dialog; accepted, ``command`` asks for its centre."""

        dialog = CircleDialog(self, self.units())
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.accepted.connect(lambda: self.command is command and command.take_circle(dialog.values()))
        self.circle_dialog = dialog
        dialog.open()

    def open_arc(self, command) -> None:
        """RF-9: the arc dialog; accepted, ``command`` asks for the points of the arc."""

        dialog = ArcDialog(self, self.units())
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.accepted.connect(lambda: self.command is command and command.take_arc(dialog.values()))
        self.arc_dialog = dialog
        dialog.open()

    def do_draw_arc(self) -> None:
        if self.command is not None:
            self.command.option("a")

    def tell(self, said) -> None:
        """A message of the core on the status bar, in the language of the interface."""

        self.statusBar().showMessage(text_of(said), 10000)

    def do_draw_circle(self) -> None:
        if self.command is not None:
            self.command.option("i")

    def do_draw_table(self) -> None:
        if self.command is not None:
            self.command.option("t")

    def do_add_vertices(self) -> None:
        self.start_command(AddVertices(self))

    def do_move_vertices(self) -> None:
        self.start_command(MoveVertices(self))

    def do_delete_vertices(self) -> None:
        self.start_command(DeleteVertices(self))

    def do_finish_command(self) -> None:
        if self.command is not None and self.command.can_finish():
            self.command.finish()

    def do_cancel_command(self) -> None:
        if self.command is not None:
            self.command.cancel()

    # -------------------------------------------------------- View

    def do_zoom_all(self) -> None:
        self.view.fit()

    def do_view_limits(self) -> None:
        dialog = ViewLimitsDialog(self, self.view.visible_rect(), self.units())
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.accepted.connect(lambda: self.view.show_rect(*dialog.values()))
        self.limits_dialog = dialog
        dialog.open()

    def do_grid(self, on: bool) -> None:
        self.statusBar().grid.setChecked(on)

    def do_snap(self, on: bool) -> None:
        self.statusBar().snap.setChecked(on)

    def do_ortho(self, on: bool) -> None:
        self.statusBar().ortho.setChecked(on)

    def do_osnap(self, on: bool) -> None:
        self.statusBar().osnap.setChecked(on)

    def do_grid_options(self) -> None:
        dialog = GridOptionsDialog(self, self.app.grid(), self.units())
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.accepted.connect(lambda: self.app.set_grid(dialog.values()))
        dialog.destroyed.connect(lambda *_: setattr(self, "grid_dialog", None))
        self.grid_dialog = dialog
        dialog.open()
