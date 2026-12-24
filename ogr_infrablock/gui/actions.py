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


#: spec 001, decision 64 (R01-11, RF-5): the submenus of «View», by key, with their title, in the order the table makes
#: them; those after a separator in the first level
VIEW_SUBMENUS: dict[str, str] = {"select": "Select View", "grid": "Grid and Snap", "panels": "Toolbars and Panels",
                                 "tips": "Data Tips", "view3d": "3D View", "measure": "Measure", "bolts": "Bolts",
                                 "contours": "Contours", "water": "Water Grid", "ends": "End Wedge Visibility",
                                 "axis_plot": "Tunnel Axis Plot", "probability": "Probability"}
SEPARATED_SUBMENUS = ("select", "grid", "view3d")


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
    #: spec 001, decision 64 (R01-11, RF-5): the submenu of «View» it is in (a key of VIEW_SUBMENUS), "" for its first level
    submenu: str = ""


ACTIONS: tuple[ActionSpec, ...] = (
    ActionSpec("new", "New", "file", "Ctrl+N", "Create the default project in a new window", toolbar=True),
    ActionSpec("open", "Open...", "file", "Ctrl+O", "Open a project file", toolbar=True),
    ActionSpec("open_location", "Open File Location", "file", "",
               "Open the folder of the project's file in the file explorer"),
    ActionSpec("save", "Save", "file", "Ctrl+S", "Save the project", toolbar=True, separator_before=True),
    ActionSpec("save_as", "Save As...", "file", "Ctrl+Shift+S", "Save the project in another file"),
    # spec 002: the section in 2D DXF (RF-26 to RF-30)
    ActionSpec("import_dxf", "Import DXF...", "file", "", "Take the section, a surface or drawing guides from a 2D DXF",
               separator_before=True),
    # spec 001, RF-38 (R01-34): the properties of another project
    ActionSpec("import_properties", "Import Properties...", "file", "",
               "Take joint, bolt and shotcrete properties from another project"),
    ActionSpec("export_dxf", "Export DXF...", "file", "", "Write the section to a 2D DXF"),
    # spec 011, RF-22: the view in front as an image
    ActionSpec("export_image", "Export Image...", "file", "", "Save the view in front as a PNG image or an SVG drawing"),
    # spec 014, RF-9 to RF-14: the report and the exports (decision 28: entries of «File», as those of 002 and 011)
    ActionSpec("save_report", "Save Report...", "file", "", "Save the report as an HTML page, a PDF or a text file",
               separator_before=True),
    ActionSpec("print_report", "Print Report...", "file", "", "Print the report, with a preview"),
    ActionSpec("export_wedge_table", "Export Wedge Table...", "file", "",
               "The data of the wedges, a row per wedge, to a CSV file or a spreadsheet"),
    ActionSpec("export_workbook", "Export Project Workbook...", "file", "",
               "The data of the project and of every wedge in a spreadsheet, a sheet per wedge"),
    ActionSpec("export_dxf_3d", "Export 3D DXF...", "file", "",
               "The excavation, the wedges and the bolts shown in the 3D views to a 3D DXF"),
    ActionSpec("export_exchange", "Export Exchange Data...", "file", "",
               "The section, the axis, the joints and their properties for other programs of the suite, as JSON"),
    # spec 015, RF-13: a queue of projects computed, a workbook each and a summary
    ActionSpec("batch_compute", "Batch Compute...", "file", "",
               "Compute a queue of projects or folders: a workbook of each and a summary", separator_before=True),
    # spec 012, RF-19: a deterministic project with the values of the sample picked
    ActionSpec("deterministic_from_picked", "Create Deterministic Model from Picked", "file", "",
               "A new deterministic project with the values of the sample picked", separator_before=True),
    ActionSpec("close", "Close", "file", "Ctrl+W", "Close this project", separator_before=True),
    ActionSpec("preferences", "Preferences...", "file", "", "Language and theme of the program",
               separator_before=True),
    ActionSpec("exit", "Exit", "file", "Ctrl+Q", "Close every project and leave the program", separator_before=True),
    ActionSpec("undo", "Undo", "edit", "Ctrl+Z", "Undo the last change of the model", toolbar=True),
    ActionSpec("redo", "Redo", "edit", "Ctrl+Y", "Redo the change undone last", toolbar=True),
    ActionSpec("history", "History...", "edit", "", "Every change of the model, to go back to any of them"),
    # spec 011, RF-22: Ctrl+C, as the reference program (a field of text with the focus keeps its own Ctrl+C)
    ActionSpec("copy_view", "Copy View", "edit", "Ctrl+C", "Copy the view in front to the clipboard as an image",
               separator_before=True),
    # spec 014, RF-9: the report to the clipboard, for a word processor
    ActionSpec("copy_report", "Copy Report", "edit", "", "Copy the report to the clipboard, with its tables"),
    # spec 001, decision 64 (R01-11, RF-5): «View» in submenus («submenu», VIEW_SUBMENUS), at most 20 a level
    # OGR-GUI's command search (RF-28): the window takes its action, with this text, Ctrl+K and this
    # tip; the three dots are OGR-GUI's
    ActionSpec("find_command", "Find Command...", "view", "Ctrl+K", "Find a menu command by its name and run it.",
               toolbar=True),
    # spec 009: the two support designers as modes of the view (RF-1, RF-2; the shortcuts of the reference program),
    # the end wedge shown and the bolts drawn (RF-27)
    ActionSpec("opening_section_view", "Opening Section", "view", "Ctrl+1", "Show the section, to draw and edit it",
               checkable=True, submenu="select"),
    # spec 011: the views of the selector (RF-1; the shortcuts of the reference program)
    ActionSpec("stereonet_view", "Stereonet", "view", "Ctrl+2",
               "The joints and the axis of the tunnel on a stereonet; the joints of the combination can be edited",
               checkable=True, submenu="select"),
    ActionSpec("wedge_view_3d", "3D Wedge View", "view", "Ctrl+3",
               "The excavation and its wedges in 3D: plan, perspective, front and side", checkable=True, submenu="select"),
    ActionSpec("multi_perspective", "Multi Perspective", "view", "Ctrl+4",
               "One perspective of each wedge, with its data", checkable=True, submenu="select"),
    ActionSpec("end_wedges_view", "End Wedges", "view", "Ctrl+5", "The two end wedges in perspective, with their data",
               checkable=True, submenu="select"),
    ActionSpec("front_perspective", "Front, Perspective", "view", "Ctrl+6",
               "The front of the excavation beside a perspective", checkable=True, submenu="select"),
    ActionSpec("perimeter_designer", "Perimeter Support Designer", "view", "Ctrl+7",
               "The section with the perimeter wedges, to put their support", checkable=True, submenu="select", separator_before=True),
    ActionSpec("end_designer", "End Support Designer", "view", "Ctrl+8",
               "The face of the end wedges, to put their support", checkable=True, submenu="select"),
    # spec 013, RF-10, RF-11, RF-14: the plot of the axis (Ctrl+9, the shortcut of the reference program), how it is
    # drawn and the orientation of its least and largest values (also in its context menu)
    ActionSpec("tunnel_axis_plot", "Tunnel Axis Plot", "view", "Ctrl+9",
               "A datum of the wedges against the trend and the plunge of the axis: contours, 3D bars or a curve",
               checkable=True, submenu="select", separator_before=True),
    # spec 012, RF-14: the probability view (Ctrl+0, the shortcut of the reference program)
    ActionSpec("probability_view", "Probability View", "view", "Ctrl+0",
               "The section with a bar on each segment: the support pressure, depth, weight, factor of safety or "
               "probability of failure of the probabilistic analysis", checkable=True, submenu="select"),
    # spec 014, RF-1: the report as a view (Ctrl+I, the shortcut of the reference program) and in the browser (RF-9)
    ActionSpec("info_viewer", "Info Viewer", "view", "Ctrl+I",
               "The report of the project: its data, its support and its wedges", checkable=True, submenu="select"),
    # spec 002: the view of the section (RF-35)
    ActionSpec("zoom_all", "Zoom All", "view", "", "Frame the whole section in the view", separator_before=True),
    ActionSpec("view_limits", "View Limits...", "view", "", "Frame a rectangle given by its corners"),
    ActionSpec("grid", "Grid", "view", "", "Show or hide the grid of the view", checkable=True, submenu="grid"),
    ActionSpec("grid_options", "Grid Options...", "view", "", "Style, spacing and colour of the grid", submenu="grid"),
    # the snaps of OGR-GUI (RF-24): F9 stays «Compute» (the owner's decision of 2026-12-08)
    ActionSpec("snap", "Snap", "view", "Shift+F9", "Snap to vertices, segments, the grid and extension lines",
               checkable=True, submenu="grid", separator_before=True),
    ActionSpec("ortho", "Ortho", "view", "F8", "Draw only horizontal and vertical segments", checkable=True, submenu="grid"),
    ActionSpec("osnap", "Object Snap", "view", "F3", "Extension lines from the vertices near the cursor",
               checkable=True, submenu="grid"),
    ActionSpec("show_toolbar", "Toolbar", "view", "", "Show or hide the toolbar", checkable=True, submenu="panels"),
    ActionSpec("show_status_bar", "Status Bar", "view", "", "Show or hide the status bar", checkable=True, submenu="panels"),
    # spec 003: the panel of the axis (RF-4, RF-5), until spec 011 brings the side panel
    ActionSpec("show_axis_panel", "Axis Panel", "view", "", "Show or hide the panel of the tunnel axis",
               checkable=True, submenu="panels", separator_before=True),
    # spec 011: the panel of the view and the commands of the 3D views (RF-7, RF-12, RF-14), and the data tips (RF-18)
    ActionSpec("show_view_panel", "View Panel", "view", "", "Show or hide the panel of the options of the view",
               checkable=True, submenu="panels"),
    # spec 005: the panel of the wedges (RF-22), until spec 011 brings the side panel, and its data
    ActionSpec("show_wedges_panel", "Wedges Panel", "view", "", "Show or hide the panel of the wedges",
               checkable=True, submenu="panels"),
    ActionSpec("filter_wedge_info", "Filter Wedge Info...", "view", "",
               "Choose the data the panel and the table of the wedges show"),
    ActionSpec("display_options", "Display Options...", "view", "",
               "Colours and opacity of the excavation, joint colours, the stereonet, the size of the bolts, grayscale", separator_before=True),
    ActionSpec("grayscale", "Grayscale", "view", "", "Every view in grays, for a black and white figure",
               checkable=True),
    ActionSpec("data_tips_max", "Data Tips Max", "view", "", "Data tips with every datum of what is under the pointer",
               checkable=True, submenu="tips"),
    ActionSpec("data_tips_min", "Data Tips Min", "view", "", "Data tips with the name and the main datum only",
               checkable=True, submenu="tips"),
    ActionSpec("data_tips_none", "No Data Tips", "view", "", "No data tips", checkable=True, submenu="tips"),
    ActionSpec("previous_view", "Previous View", "view", "", "Back to how the 3D view looked before", submenu="view3d"),
    ActionSpec("four_views", "Four Views", "view", "", "Plan, perspective, front and side at once, or one of them",
               checkable=True, submenu="view3d", separator_before=True),
    ActionSpec("view_perspective", "Perspective View", "view", "", "The perspective of the 3D view alone", submenu="view3d"),
    ActionSpec("view_plan", "Plan View", "view", "", "The plan of the 3D view alone", submenu="view3d"),
    ActionSpec("view_front", "Front View", "view", "", "The front of the 3D view alone", submenu="view3d"),
    ActionSpec("view_side", "Side View", "view", "", "The side of the 3D view alone", submenu="view3d"),
    ActionSpec("reset_rotation", "Reset Rotation", "view", "", "The perspective as it starts", submenu="view3d", separator_before=True),
    ActionSpec("north_up", "North Up", "view", "", "A perspective looking North, with North up", submenu="view3d"),
    ActionSpec("reset_translation", "Reset Wedge Translation", "view", "", "Every wedge back to its place", submenu="view3d", separator_before=True),
    ActionSpec("show_all_wedges", "Show All Wedges", "view", "", "Show every wedge in the 3D views", submenu="view3d"),
    # change of 2026-12-11 (2) of spec 011 (decision 51): the rulers of the orthogonal panels in the local axes
    ActionSpec("rulers_3d", "Rulers in Orthogonal Views", "view", "",
               "Rulers along the local axes X, Y, Z in the plan, the front and the side", checkable=True, submenu="view3d", separator_before=True),
    ActionSpec("animation", "Animation...", "view", "",
               "The wedges moving out of the excavation and back, and the perspective turning", submenu="view3d"),
    ActionSpec("length_angles", "Length & Angles", "view", "",
               "Measure in 3D the length between two points of the wedges and the angle with a third", checkable=True, submenu="measure"),
    # change of 2026-12-11 (decision 44): what the measure snaps to, in the submenu «Measure Snap» of «View»
    ActionSpec("snap_wedges", "Snap to Wedges", "view", "", "The measure snaps to the vertices of the wedges",
               checkable=True, submenu="measure", separator_before=True),
    ActionSpec("snap_excavation", "Snap to Excavation", "view", "",
               "The measure snaps to the vertices of the excavation and of the surfaces", checkable=True, submenu="measure"),
    ActionSpec("snap_bolts", "Snap to Bolts", "view", "", "The measure snaps to the ends of the bolts",
               checkable=True, submenu="measure"),
    ActionSpec("bolts_crossing", "Bolts Crossing Wedges", "view", "",
               "Draw only the bolts that cross a wedge: those that act", checkable=True, submenu="bolts"),
    ActionSpec("bolts_all", "All Bolts", "view", "", "Draw every bolt of the patterns", checkable=True, submenu="bolts"),
    ActionSpec("bolts_none", "No Bolts", "view", "", "Draw no bolt", checkable=True, submenu="bolts"),
    # spec 011, decision 60 (R01-08, RF-3): the force diagrams of the bolts and their intersections in the 3D views
    ActionSpec("bolt_force_diagrams", "Bolt Force Diagrams", "view", "",
               "Draw on each bolt in the 3D views the tensile force it can apply along it, coloured by the mode of "
               "failure", checkable=True, submenu="bolts", separator_before=True),
    ActionSpec("bolt_intersections", "Bolt–Joint Intersections", "view", "",
               "Mark in the 3D views where each bolt that acts leaves its wedge", checkable=True, submenu="bolts"),
    # spec 011 (from spec 009, RF-14; change of 2026-12-11, decision 42): the spot bolts, moved by their handles in 3D
    ActionSpec("move_spot_bolts", "Move Spot Bolts", "view", "",
               "Handles on the spot bolts in the 3D views: the red head slides the bolt, the blue end turns and "
               "stretches it", checkable=True, submenu="bolts", separator_before=True),
    ActionSpec("edit_spot_bolts", "Edit Spot Bolts...", "view", "",
               "The spot bolts of the perimeter and of the ends: their point, offset, orientation and length", submenu="bolts"),
    # spec 011, decision 67 (R01-10, RF-4)
    ActionSpec("contour_central", "Fit Legend to Central Range", "view", "",
               "The automatic legend without the 2 % of the area with the least values and the 2 % with the greatest: a "
               "stress peak at a corner does not squash the rest into one colour", checkable=True, submenu="contours",
               separator_before=True),
    ActionSpec("contour_options", "Contour Options...", "view", "",
               "What the contours on the joint faces show, their range, bands and palette", submenu="contours"),
    # spec 007: the values of the points of the grid of water pressures in the view (RF-15)
    ActionSpec("water_grid_values", "Water Grid Values", "view", "",
               "Write the value of each point of the water pressure grid in the view", checkable=True, submenu="water"),
    # spec 007, RF-27: the pressure the grid gives, in colour (R01-20)
    ActionSpec("water_grid_pressure", "Water Grid Pressure", "view", "",
               "Colour the section with the water pressure the grid gives, as the perimeter wedges take it",
               checkable=True, submenu="water"),
    ActionSpec("end_near", "Near End Wedge", "view", "",
               "Show the wedge of the near end (the roof in a shaft) in the end support designer", checkable=True, submenu="ends"),
    ActionSpec("end_far", "Far End Wedge", "view", "",
               "Show the wedge of the far end (the floor in a shaft) in the end support designer", checkable=True, submenu="ends"),
    ActionSpec("end_both", "Both End Wedges", "view", "", "Show the wedges of both ends in the end support designer",
               checkable=True, submenu="ends"),
    ActionSpec("axis_plot_contours", "Contour View", "view", "",
               "The plot of the axis as contours over the trend and the plunge", checkable=True, submenu="axis_plot"),
    ActionSpec("axis_plot_bars", "Chart View", "view", "", "The plot of the axis as 3D bars, turned with the mouse",
               checkable=True, submenu="axis_plot"),
    ActionSpec("axis_plot_minimum", "Go to Minimum", "view", "",
               "Put the axis of the model at the orientation of the least value of the plot", submenu="axis_plot", separator_before=True),
    ActionSpec("axis_plot_maximum", "Go to Maximum", "view", "",
               "Put the axis of the model at the orientation of the largest value of the plot", submenu="axis_plot"),
    # spec 012, RF-15, RF-17: the options of the probability view, and the mean wedges back from a sample picked
    ActionSpec("probability_display_options", "Probability Display Options...", "view", "",
               "The values written, the size, side, fill and colour of the bars of the probability view", submenu="probability"),
    ActionSpec("show_mean_wedges", "Show Mean Wedges", "view", "",
               "The wedges of the mean values back in every view, instead of the sample picked", submenu="probability"),
    ActionSpec("open_report_browser", "Open Report in Browser", "view", "",
               "Open the report in the web browser of the system", separator_before=True),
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
    # spec 013, RF-3, RF-6, RF-10, RF-17, RF-19: the orientation of the tunnel, in «Analysis» as in the reference program
    ActionSpec("tunnel_orientation_analyzer", "Tunnel Orientation Analyzer...", "analysis", "",
               "The orientations of the axis and the combinations that give the least or the largest value of a datum",
               separator_before=True),
    ActionSpec("axis_plot_settings", "Tunnel Axis Plot Settings...", "analysis", "",
               "The trends and plunges swept, the wedges, the combinations and the alignment drawn over the plot"),
    ActionSpec("axis_plot_user_data", "Axis Plot User Data...", "analysis", "",
               "Data of your own for the plot and the analyzer: expressions of the data of the wedges"),
    ActionSpec("compute_orientations", "Compute Orientations", "analysis", "",
               "Sweep the orientations of the axis: the wedges of each one, in the background"),
    # spec 015, RF-17 to RF-23: a case per row of a spreadsheet
    ActionSpec("automate", "Automate from Spreadsheet...", "analysis", "",
               "Compute a case of the project per row of a spreadsheet, the data that vary chosen here"),
    ActionSpec("export_axis_plot", "Export Axis Plot Data...", "analysis", "",
               "The datum of the plot in every orientation, to a CSV file"),
    # spec 005: every datum of every wedge (RF-22); Ctrl+I, the shortcut of the reference program
    # spec 014, decision 5: Ctrl+I is the report's now
    ActionSpec("wedge_info", "Wedge Information...", "analysis", "",
               "Every datum of every wedge in a table you can copy", separator_before=True),
    # spec 014, RF-4, RF-7: what the report shows, kept with the project
    ActionSpec("report_headings", "Report Headings...", "analysis", "", "Choose the headings of the report"),
    ActionSpec("report_wedge_data", "Report Wedge Data...", "analysis", "",
               "Choose the data of the table of the wedges of the report"),
    ActionSpec("report_images", "Report Images...", "analysis", "",
               "Choose the views whose images the report takes when it is saved, printed or copied"),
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
    # spec 012: the menu «Statistics» (RF-2, RF-4 to RF-8, RF-20 to RF-24), as the reference program's
    ActionSpec("statistics_joint_orientations", "Joint Orientations...", "statistics", "",
               "The Fisher dispersion, or the distributions of dip and dip direction, of each joint"),
    ActionSpec("statistics_joint_properties", "Joint Properties...", "statistics", "",
               "The distributions of the strength, waviness, water pressure and continuity of each joint property"),
    ActionSpec("statistics_bolts", "Bolt Properties...", "statistics", "",
               "The distributions of the capacities of each bolt property, and the random offset of the patterns"),
    ActionSpec("statistics_shotcrete", "Shotcrete Properties...", "statistics", "",
               "The distributions of the strength, thickness and unit weight of each shotcrete property"),
    ActionSpec("statistics_field_stress", "Field Stress...", "statistics", "",
               "The distributions of the field stress and of Poisson's ratio"),
    ActionSpec("plot_histogram", "Plot Histogram...", "statistics", "",
               "A histogram of a result or of an input of the samples, with its fit", separator_before=True),
    ActionSpec("plot_cumulative", "Plot Cumulative...", "statistics", "",
               "The cumulative probability of a result or of an input of the samples"),
    ActionSpec("plot_scatter", "Plot Scatter...", "statistics", "", "Two data of the samples, one against the other"),
    ActionSpec("export_samples", "Export Samples...", "statistics", "",
               "Every sample with its inputs and its results per segment and end wedge, to a CSV file",
               separator_before=True),
    ActionSpec("export_probability_view", "Export Probability View...", "statistics", "",
               "The values of the probability view per segment, to a CSV file"),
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
    # spec 011: the annotations of the 2D views (RF-20, RF-21), as the menu «Tools» of the reference program
    ActionSpec("tool_text", "Text Box", "tools", "", "A text on the view of the section or of a designer"),
    ActionSpec("tool_line", "Line", "tools", "", "A line between two points"),
    ActionSpec("tool_arrow", "Arrow", "tools", "", "An arrow pointing at its first point"),
    ActionSpec("tool_pencil", "Pencil", "tools", "", "A free line, drawn by dragging"),
    ActionSpec("tool_polyline", "Polyline", "tools", "", "A polyline of any number of points; Enter ends it"),
    ActionSpec("tool_polygon", "Polygon", "tools", "", "A closed polygon of any number of points; Enter ends it"),
    ActionSpec("tool_rectangle", "Rectangle", "tools", "", "A rectangle by two corners"),
    ActionSpec("tool_circle", "Circle", "tools", "", "A circle by its centre and a point on it"),
    ActionSpec("tool_image", "Image...", "tools", "", "A picture from a file, kept by its path"),
    ActionSpec("tool_dimension_length", "Dimension Length", "tools", "", "The length between two points",
               separator_before=True),
    ActionSpec("tool_dimension_x", "Dimension X", "tools", "", "The distance along X between two points"),
    ActionSpec("tool_dimension_y", "Dimension Y", "tools", "", "The distance along Y between two points"),
    ActionSpec("tool_dimension_angle", "Dimension Angle", "tools", "", "The angle at a point between two others"),
    ActionSpec("tool_axes", "Axes", "tools", "", "Axes with the coordinates of the model between two corners"),
    ActionSpec("format_annotation", "Format Annotation...", "tools", "",
               "Colour, line, fill, font, text and decimals of the annotation chosen", separator_before=True),
    ActionSpec("copy_annotation", "Copy Annotation", "tools", "", "A copy of the annotation chosen, beside it"),
    ActionSpec("hide_annotation", "Hide Annotation", "tools", "", "Hide the annotation chosen"),
    ActionSpec("delete_annotation", "Delete Annotation", "tools", "",
               "Delete the annotation chosen (Undo brings it back)"),
    ActionSpec("scale_image", "Scale Image...", "tools", "",
               "Place the image chosen at scale: click two points far apart on it and give their coordinates"),
    ActionSpec("relink_image", "Relink Image...", "tools", "", "Look again for the file of the image chosen"),
    ActionSpec("show_all_annotations", "Show All Annotations", "tools", "", "Show every annotation hidden",
               separator_before=True),
    ActionSpec("hide_all_annotations", "Hide All Annotations", "tools", "", "Hide every annotation"),
    # spec 011, RF-23: another window of views of the same project
    ActionSpec("new_view_window", "New View Window", "window", "",
               "Another window of the project with the stereonet or the 3D views, beside this one"),
    # spec 001, decision 62 (R01-11, RF-1): the project windows put to compare them
    ActionSpec("cascade", "Cascade", "window", "", "Every project window down and right of the one before",
               separator_before=True),
    ActionSpec("tile_side_by_side", "Tile Side by Side", "window", "",
               "Every project window beside the others, filling the screen"),
    ActionSpec("tile_stacked", "Tile Stacked", "window", "", "Every project window above the others, filling the screen"),
    # spec 001, decision 74: the documentation on the site of the suite
    ActionSpec("help_topics", "Help Topics", "help", "F1", "Open the documentation of the program in the browser"),
    ActionSpec("about", "About OGR InfraBlock", "help", "",
               "The versions of the program and of its parts, its author and its licence", separator_before=True),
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
