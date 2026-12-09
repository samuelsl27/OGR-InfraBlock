# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Every action of the window, declared once (spec 001, RF-17, RF-29 to RF-31, RF-34; plan,
«Acciones declaradas en una tabla»).

The menus, the tool bar, the inventory of the API (``gui.inventory``) and the command search of
OGR-GUI (which reads the menus) are built from this table, so an action can never be forgotten outside
a menu (rule 3). The texts are English keys of ``tr()``; the shortcuts are the window's, so they
answer wherever the focus is (B7).
"""

from __future__ import annotations

from dataclasses import dataclass

#: The menus in the order of the work flow (RF-31). A menu with no action yet is not shown: its spec
#: brings it (002 and 006: Geometry; 004: Joints; 009: Support; 012: Statistics; 011: Tools). The
#: names are those of OGR SupraBlock where the two programs share a menu (decision 18).
MENUS: tuple[tuple[str, str], ...] = (
    ("file", "File"),
    ("edit", "Edit"),
    ("view", "View"),
    ("analysis", "Analysis"),
    ("geometry", "Geometry"),
    ("joints", "Joints"),
    ("support", "Support"),
    ("statistics", "Statistics"),
    ("tools", "Tools"),
    ("window", "Window"),
    ("help", "Help"),
)
#: menus whose entries are made while the program runs (the open projects): never empty
DYNAMIC_MENUS = ("window",)


@dataclass(frozen=True)
class ActionSpec:
    key: str
    text: str  # English, a key of tr(); three dots «...» when it opens a dialog, as OGR-GUI (decision of 2026-12-08)
    menu: str
    shortcut: str = ""
    tip: str = ""  # what the status bar says while the pointer is on it
    toolbar: bool = False
    checkable: bool = False
    separator_before: bool = False


ACTIONS: tuple[ActionSpec, ...] = (
    ActionSpec("new", "New", "file", "Ctrl+N", "Create the default project in a new window", toolbar=True),
    ActionSpec("open", "Open...", "file", "Ctrl+O", "Open a project file", toolbar=True),
    ActionSpec("open_location", "Open File Location", "file", "",
               "Open the folder of the project's file in the file explorer"),
    ActionSpec("save", "Save", "file", "Ctrl+S", "Save the project", toolbar=True, separator_before=True),
    ActionSpec("save_as", "Save As...", "file", "Ctrl+Shift+S", "Save the project in another file"),
    # spec 002: the section in 2D DXF (RF-26 to RF-30)
    ActionSpec("import_dxf", "Import DXF...", "file", "", "Take the section from a closed contour of a 2D DXF",
               separator_before=True),
    ActionSpec("export_dxf", "Export DXF...", "file", "", "Write the section to a 2D DXF"),
    ActionSpec("close", "Close", "file", "Ctrl+W", "Close this project", separator_before=True),
    ActionSpec("preferences", "Preferences...", "file", "", "Language and theme of the program",
               separator_before=True),
    ActionSpec("exit", "Exit", "file", "Ctrl+Q", "Close every project and leave the program", separator_before=True),
    ActionSpec("undo", "Undo", "edit", "Ctrl+Z", "Undo the last change of the model", toolbar=True),
    ActionSpec("redo", "Redo", "edit", "Ctrl+Y", "Redo the change undone last", toolbar=True),
    ActionSpec("history", "History...", "edit", "", "Every change of the model, to go back to any of them"),
    # OGR-GUI's command search (RF-28): the window takes its action, with this text, Ctrl+K and this
    # tip; the three dots are OGR-GUI's
    ActionSpec("find_command", "Find Command...", "view", "Ctrl+K", "Find a menu command by its name and run it.",
               toolbar=True),
    # spec 002: the view of the section (RF-35)
    ActionSpec("zoom_all", "Zoom All", "view", "", "Frame the whole section in the view", separator_before=True),
    ActionSpec("view_limits", "View Limits...", "view", "", "Frame a rectangle given by its corners"),
    ActionSpec("grid", "Grid", "view", "", "Show or hide the grid of the view", checkable=True, separator_before=True),
    ActionSpec("grid_options", "Grid Options...", "view", "", "Style, spacing and colour of the grid"),
    # the snaps of OGR-GUI (RF-24): F9 stays «Compute» (the owner's decision of 2026-12-08)
    ActionSpec("snap", "Snap", "view", "Shift+F9", "Snap to vertices, segments, the grid and extension lines",
               checkable=True, separator_before=True),
    ActionSpec("ortho", "Ortho", "view", "F8", "Draw only horizontal and vertical segments", checkable=True),
    ActionSpec("osnap", "Object Snap", "view", "F3", "Extension lines from the vertices near the cursor",
               checkable=True),
    ActionSpec("show_toolbar", "Toolbar", "view", "", "Show or hide the toolbar", checkable=True,
               separator_before=True),
    ActionSpec("show_status_bar", "Status Bar", "view", "", "Show or hide the status bar", checkable=True),
    # spec 003: the panel of the axis (RF-4, RF-5), until spec 011 brings the side panel
    ActionSpec("show_axis_panel", "Axis Panel", "view", "", "Show or hide the panel of the tunnel axis",
               checkable=True),
    # spec 005: the panel of the wedges (RF-22), until spec 011 brings the side panel, and its data
    ActionSpec("show_wedges_panel", "Wedges Panel", "view", "", "Show or hide the panel of the wedges",
               checkable=True),
    ActionSpec("filter_wedge_info", "Filter Wedge Info...", "view", "",
               "Choose the data the panel and the table of the wedges show"),
    # spec 007: the values of the points of the grid of water pressures in the view (RF-15)
    ActionSpec("water_grid_values", "Water Grid Values", "view", "",
               "Write the value of each point of the water pressure grid in the view", checkable=True),
    # spec 009: the two support designers as modes of the view (RF-1, RF-2; the shortcuts of the reference program),
    # the end wedge shown and the bolts drawn (RF-27)
    ActionSpec("opening_section_view", "Opening Section", "view", "Ctrl+1", "Show the section, to draw and edit it",
               checkable=True, separator_before=True),
    ActionSpec("perimeter_designer", "Perimeter Support Designer", "view", "Ctrl+7",
               "The section with the perimeter wedges, to put their support", checkable=True),
    ActionSpec("end_designer", "End Support Designer", "view", "Ctrl+8",
               "The face of the end wedges, to put their support", checkable=True),
    ActionSpec("end_near", "Near End Wedge", "view", "",
               "Show the wedge of the near end (the roof in a shaft) in the end support designer", checkable=True),
    ActionSpec("end_far", "Far End Wedge", "view", "",
               "Show the wedge of the far end (the floor in a shaft) in the end support designer", checkable=True),
    ActionSpec("end_both", "Both End Wedges", "view", "", "Show the wedges of both ends in the end support designer",
               checkable=True),
    ActionSpec("bolts_crossing", "Bolts Crossing Wedges", "view", "",
               "Draw only the bolts that cross a wedge: those that act", checkable=True, separator_before=True),
    ActionSpec("bolts_all", "All Bolts", "view", "", "Draw every bolt of the patterns", checkable=True),
    ActionSpec("bolts_none", "No Bolts", "view", "", "Draw no bolt", checkable=True),
    ActionSpec("compute", "Compute", "analysis", "F9", "Compute the results that do not belong to the model",
               toolbar=True),
    ActionSpec("auto_compute", "Auto Compute", "analysis", "",
               "Compute again after every change of the model", checkable=True),
    # Ctrl+J: the shortcut of the reference program (decision 7)
    ActionSpec("project_settings", "Project Settings...", "analysis", "Ctrl+J",
               "Units, analyses, mode, end wedges and design of the project", toolbar=True, separator_before=True),
    # spec 003: the general data of the excavation; Ctrl+D, the shortcut of the reference program
    ActionSpec("input_data", "Input Data...", "analysis", "Ctrl+D",
               "Axis, length, unit weights, seismic force and minimum wedge size of the excavation"),
    # spec 008: the field stress (RF-1 to RF-9, RF-16), in the menu «Analysis» as in the reference program
    ActionSpec("field_stress", "Field Stress...", "analysis", "",
               "The stresses around the excavation that clamp the wedges: their field and their analysis"),
    # spec 007: the grid of water pressures (RF-10), in the menu «Analysis» as in the reference program
    ActionSpec("water_grid", "Water Pressure Grid...", "analysis", "",
               "Points of measured or computed water pressures and how they are interpolated"),
    # spec 010: the scaling of the wedges and the filters (RF-3, RF-12), in the menu «Analysis» as in the reference
    ActionSpec("scale_wedges", "Scale Wedges...", "analysis", "",
               "Limit the size of the wedges by the traces, persistences, volume, weight, area, apex height or length "
               "seen in the excavation"),
    ActionSpec("failure_mode_filter", "Failure Mode Filter...", "analysis", "",
               "Leave out the wedges of the failure modes or joint codes you choose"),
    # spec 005: every datum of every wedge (RF-22); Ctrl+I, the shortcut of the reference program
    ActionSpec("wedge_info", "Wedge Information...", "analysis", "Ctrl+I",
               "Every datum of every wedge in a table you can copy", separator_before=True),
    # spec 009: the support (the menu «Support»), its properties, what is installed and «Bolt Information»
    ActionSpec("bolt_properties", "Bolt Properties...", "support", "",
               "Type, capacities, orientation efficiency and shear of each bolt property"),
    ActionSpec("shotcrete_properties", "Shotcrete Properties...", "support", "",
               "Thickness, shear strength and unit weight of each shotcrete property"),
    ActionSpec("add_bolt_pattern", "Add Bolt Pattern...", "support", "",
               "A pattern of bolts between two points of the boundary, anticlockwise", separator_before=True),
    ActionSpec("add_spot_bolt", "Add Spot Bolt...", "support", "", "One bolt at a point of the boundary"),
    ActionSpec("add_shotcrete_layer", "Add Shotcrete Layer...", "support", "",
               "A layer of shotcrete between two points of the boundary, anticlockwise"),
    ActionSpec("add_pressure", "Add Pressure...", "support", "",
               "A support pressure, active or passive, between two points of the boundary or on all of it"),
    ActionSpec("add_end_bolt_pattern", "Add End Bolt Pattern...", "support", "",
               "A grid of bolts on one or both faces of the tunnel", separator_before=True),
    ActionSpec("add_end_spot_bolt", "Add End Spot Bolt...", "support", "", "One bolt at a point of a face"),
    ActionSpec("end_shotcrete_pressure", "End Shotcrete and Pressure...", "support", "",
               "The shotcrete layers and the pressure on the faces of the tunnel"),
    ActionSpec("edit_support", "Edit Support", "support", "",
               "Click a bolt, a layer or a pressure in a designer to change it", separator_before=True),
    ActionSpec("delete_support", "Delete Support", "support", "",
               "Click the support to delete in a designer and press Enter (Undo brings it back)"),
    ActionSpec("reverse_direction", "Reverse Direction", "support", "R",
               "Turn round the stretch being picked, without starting again"),
    ActionSpec("bolt_info", "Bolt Information...", "support", "",
               "Every bolt that crosses a wedge with its lengths, failure mode, efficiency and force",
               separator_before=True),
    ActionSpec("filter_bolt_info", "Filter Bolt Info...", "support", "", "Choose the columns of «Bolt Information»"),
    # spec 002: the section of the excavation (the menu «Geometry», decision 26 of its re-evaluation)
    ActionSpec("add_section", "Add Opening Section", "geometry", "",
               "Draw the section with the mouse or by coordinates; it replaces the one there is"),
    ActionSpec("section_template", "Section Template...", "geometry", "",
               "A circular, horseshoe or D-shaped section with its dimensions; it replaces the one there is"),
    ActionSpec("delete_section", "Delete Opening Section", "geometry", "", "Delete the section (Undo brings it back)"),
    ActionSpec("add_vertices", "Add Vertices", "geometry", "", "Add vertices on the segments of the section",
               separator_before=True),
    ActionSpec("move_vertices", "Move Vertices", "geometry", "",
               "Move the vertices chosen by two points, a displacement, a distance and angle, or to a point"),
    ActionSpec("delete_vertices", "Delete Vertices", "geometry", "", "Delete the vertices chosen"),
    ActionSpec("simplify", "Simplify Boundary...", "geometry", "",
               "Remove the vertices nearly in line with their neighbours", separator_before=True),
    ActionSpec("cleanup", "Geometry Cleanup...", "geometry", "",
               "Join vertices that nearly repeat and remove the collinear ones"),
    # the options of a drawing command: their letter is their shortcut, while a command takes them
    ActionSpec("draw_undo", "Undo Vertex", "geometry", "U", "Take back the last vertex drawn",
               separator_before=True),
    ActionSpec("draw_close", "Close Polygon", "geometry", "C",
               "Close the section or the truncation surface drawn and put it in the project"),
    ActionSpec("draw_table", "Coordinate Table...", "geometry", "T",
               "Type or paste the vertices in a table, or import them from a text file"),
    ActionSpec("draw_circle", "Circle...", "geometry", "I", "Make the section a circle, by its centre and a point "
               "or its radius"),
    ActionSpec("draw_arc", "Arc...", "geometry", "A", "Draw an arc from the last vertex"),
    # spec 006: the surfaces and planes that bound the wedges (the menu «Boundaries» of the reference program)
    ActionSpec("add_ground_surface", "Add Ground Surface", "geometry", "",
               "Draw the ground surface above the section, or type its vertices; it replaces the one there is",
               separator_before=True),
    ActionSpec("edit_ground_surface", "Edit Ground Surface...", "geometry", "",
               "Change the vertices of the ground surface in a table"),
    ActionSpec("move_ground_surface", "Move Ground Surface", "geometry", "",
               "Move the ground surface by two points or a displacement"),
    ActionSpec("delete_ground_surface", "Delete Ground Surface", "geometry", "",
               "Delete the ground surface (Undo brings it back)"),
    ActionSpec("add_truncation_surface", "Add Truncation Surface", "geometry", "",
               "Draw an open or closed surface that truncates the perimeter wedges; bolts go through it",
               separator_before=True),
    ActionSpec("edit_truncation_surface", "Edit Truncation Surface...", "geometry", "",
               "Change the vertices of the truncation surface in a table"),
    ActionSpec("move_truncation_surface", "Move Truncation Surface", "geometry", "",
               "Move the truncation surface by two points or a displacement"),
    ActionSpec("delete_truncation_surface", "Delete Truncation Surface", "geometry", "",
               "Delete the truncation surface (Undo brings it back)"),
    ActionSpec("end_truncation_planes", "End Truncation Planes...", "geometry", "",
               "Truncate the end wedges with a plane at a distance from each face", separator_before=True),
    ActionSpec("end_ground_plane", "End Ground Plane...", "geometry", "",
               "The ground as a plane at a distance above the roof face of a vertical shaft"),
    ActionSpec("finish_command", "Finish Command", "geometry", "", "End the command running, as Enter does",
               separator_before=True),
    ActionSpec("cancel_command", "Cancel Command", "geometry", "Esc", "Stop the drawing command running"),
    # spec 004: the joints (RF-13, RF-27, RF-33); the first two open «Input Data» on their tab
    ActionSpec("joint_orientations", "Joint Orientations...", "joints", "",
               "Dip, dip direction and property of each joint, and the three joints that form the wedges"),
    ActionSpec("joint_properties", "Joint Properties...", "joints", "",
               "Strength model and parameters of the joint properties"),
    ActionSpec("import_joints", "Import Joints...", "joints", "",
               "Take joints from a file of the stereonet program or from a CSV table"),
    ActionSpec("previous_combination", "Previous Joint Combination", "joints", "",
               "Go to the previous combination of three joints", separator_before=True),
    ActionSpec("next_combination", "Next Joint Combination", "joints", "", "Go to the next combination of three joints"),
    # spec 005: the wedges of every combination of three joints (RF-26)
    ActionSpec("combination_analyzer", "Combination Analyzer...", "joints", "",
               "The wedges of every combination of three joints, sorted, and the worst"),
    ActionSpec("about", "About OGR InfraBlock", "help", "", "The versions of the program and of its parts"),
)

ACTION_KEYS = tuple(spec.key for spec in ACTIONS)


def menus_in_use() -> tuple[tuple[str, str], ...]:
    """The menus this build shows: those with an action, and the dynamic ones (RF-31)."""

    used = {spec.menu for spec in ACTIONS}
    return tuple((key, title) for key, title in MENUS if key in used or key in DYNAMIC_MENUS)


def gate(action, enabled: bool, reason: str) -> None:
    """Enable ``action``, or disable it saying why (B6, RF-29).

    Like ``ogr_ui.disabled_reasons.gate``, whose filter puts the reason on the status bar, but an
    enabled action keeps the tip of what it does (``tip`` property) instead of losing it."""

    action.setEnabled(bool(enabled))
    action.setStatusTip((action.property("tip") or "") if enabled else reason)
