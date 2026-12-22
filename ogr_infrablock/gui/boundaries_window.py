# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What the main window does with the surfaces and planes that bound the wedges (spec 006): the actions of the
menu «Geometry» to add, edit, move and delete the ground and the truncation surface, the two dialogs of the
planes, what the view draws and why an action is grey (B6).

A mixin of :class:`~ogr_infrablock.gui.main_window.MainWindow`, as ``section_window``; it edits the project
only through the API.
"""

from __future__ import annotations

from PySide6.QtCore import Qt

from ogr_ui.i18n import tr

from ogr_infrablock.core.messages import say
from ogr_infrablock.gui.actions import gate
from ogr_infrablock.gui.boundary_dialogs import EndPlanesDialog, GroundPlaneDialog
from ogr_infrablock.gui.coordinate_table import CoordinateTableDialog
from ogr_infrablock.gui.said import said_of, text_of
from ogr_infrablock.gui.section_commands import DrawSurface, MoveSurface

#: the actions on an existing surface, by its kind
SURFACE_ACTIONS = {"ground": ("edit_ground_surface", "move_ground_surface", "delete_ground_surface"),
                   "truncation": ("edit_truncation_surface", "move_truncation_surface",
                                  "delete_truncation_surface")}


class BoundariesWindow:
    """The surfaces' and planes' part of the main window."""

    def _show_boundaries(self) -> None:
        """RF-25: the surfaces in the view; RF-16, RF-17, RF-29: the actions enabled, or grey saying why."""

        project = self.document.project
        boundaries = project.section("boundaries")
        ground, truncation = boundaries.ground, boundaries.truncation
        self.view.set_boundaries(() if ground is None else ground.vertices,
                                 () if truncation is None else truncation.vertices,
                                 truncation is not None and truncation.closed)
        section = project.section("section") is not None
        options = project.section("analysis")
        no_section = text_of(say("section.none"))
        actions = self.actions_by_key
        if "add_ground_surface" not in actions:
            return
        gate(actions["add_ground_surface"], section and not options.shaft,
             no_section if not section else tr("In a vertical shaft the ground is a plane at the roof end: use End "
                                                "Ground Plane..."))
        gate(actions["add_truncation_surface"], section, no_section)
        for kind, keys in SURFACE_ACTIONS.items():
            there = boundaries.surface(kind) is not None
            reason = tr("There is no ground surface") if kind == "ground" else tr("There is no truncation surface")
            for key in keys:
                gate(actions[key], there, reason)
        if not section:
            planes_reason = no_section
        elif not options.end_wedges:
            planes_reason = tr("The end wedges are not computed: turn them on in Project Settings")
        else:
            planes_reason = ""
        gate(actions["end_truncation_planes"], not planes_reason, planes_reason)
        if not options.shaft:
            ground_plane_reason = tr("Only in a vertical shaft: choose it in Project Settings")
        else:
            ground_plane_reason = planes_reason
        gate(actions["end_ground_plane"], not ground_plane_reason, ground_plane_reason)

    # -------------------------------------------------------- the surfaces (RF-1, RF-8, RF-9, RF-24)

    def put_surface(self, kind: str, vertices, closed: bool = False) -> bool:
        """Put the surface drawn; what it says (a replacement, its notes) on the status bar; refused, the
        reason there and the crossings marked in the view (RF-4, RF-31). Whether it was put."""

        done = self.run("surface_set", kind=kind, vertices=[list(p) for p in vertices], closed=bool(closed),
                        compute=False)
        if done is None:
            return False
        said = [text_of(said_of(note)) for note in done["notes"]]
        if done["replaced"]:
            said.insert(0, tr("The surface was replaced: Ctrl+Z brings back the previous one"))
        self.changed()
        if said:
            self.statusBar().showMessage(" · ".join(said), 10000)
        return True

    # -------------------------------------------------------- the menu of the right button (decision 18; R01-09, RF-5)

    def surface_at(self, x: float, y: float) -> str | None:
        """The surface drawn under (x, y) — within the pick distance of the view of its line —, the nearer if both
        are; None if none."""

        from ogr_infrablock.gui.section_view import distance_to_polyline

        view = self.view
        found = [(distance_to_polyline(points, x, y, closed), kind)
                 for kind, points, closed in (("ground", view.ground, False),
                                              ("truncation", view.truncation, view.truncation_closed)) if points]
        found = [(d, kind) for d, kind in found if d <= view.pick_tolerance()]
        return min(found)[1] if found else None

    def fill_surface_menu(self, menu, kind: str) -> None:
        """«Edit…», «Move» and «Delete» of the surface ``kind``: the actions of the menu «Geometry»."""

        self.fill_menu(menu, SURFACE_ACTIONS[kind])

    def do_add_ground_surface(self) -> None:
        self.start_command(DrawSurface(self, "ground"))

    def do_add_truncation_surface(self) -> None:
        self.start_command(DrawSurface(self, "truncation"))

    def _edit_surface(self, kind: str) -> None:
        """RF-24: the table with the vertices of the surface (a closed one with its first again at the end, so
        that it stays closed); accepted, they replace it in one step."""

        surface = self.document.project.section("boundaries").surface(kind)
        if surface is None:
            return
        points = list(surface.vertices) + ([surface.vertices[0]] if surface.closed else [])
        dialog = CoordinateTableDialog(self, points, self.units())
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        command = DrawSurface(self, kind)
        dialog.accepted.connect(lambda: command.take_table(dialog.points()))
        self.table_dialog = dialog
        dialog.open()

    def do_edit_ground_surface(self) -> None:
        self._edit_surface("ground")

    def do_edit_truncation_surface(self) -> None:
        self._edit_surface("truncation")

    def do_move_ground_surface(self) -> None:
        self.start_command(MoveSurface(self, "ground"))

    def do_move_truncation_surface(self) -> None:
        self.start_command(MoveSurface(self, "truncation"))

    def _delete_surface(self, kind: str) -> None:
        if self.run("surface_delete", kind=kind, compute=False) is not None:
            self.changed()
            self.statusBar().showMessage(tr("The surface was deleted: Ctrl+Z brings it back"), 10000)

    def do_delete_ground_surface(self) -> None:
        self._delete_surface("ground")

    def do_delete_truncation_surface(self) -> None:
        self._delete_surface("truncation")

    # -------------------------------------------------------- the planes (RF-14, RF-17)

    def do_end_truncation_planes(self) -> None:
        dialog = EndPlanesDialog(self, self.document.project.section("boundaries"), self.units())
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.accepted.connect(lambda: self._put_planes("end_planes_set", dialog.values()))
        self.planes_dialog = dialog
        dialog.open()

    def do_end_ground_plane(self) -> None:
        dialog = GroundPlaneDialog(self, self.document.project.section("boundaries"), self.units())
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.accepted.connect(lambda: self._put_planes("ground_plane_set", dialog.values()))
        self.planes_dialog = dialog
        dialog.open()

    def _put_planes(self, operation: str, values: dict) -> None:
        if self.run(operation, compute=False, **values) is not None:
            self.changed()
