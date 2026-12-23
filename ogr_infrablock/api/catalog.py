# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What each operation of the API is and an example of each (spec 015, RF-1, RF-5, RF-6, RF-8; decisions 6, 13).

``KINDS`` says what an operation does to a project: ``read`` changes nothing; ``edit`` changes it in one step of the
history (RF-5); ``history`` moves within the history; ``compute`` keeps results and adds no step; ``file`` writes a
file and changes nothing; ``project`` creates, opens, saves or closes a project. The MCP server takes from it the
hints of its tools (read only, destructive).

``EXAMPLES`` is a walk through every operation, in order, on the project of the quick-start tutorial: each step is
an operation and the arguments of a real call (without ``project_id`` when it acts on that project). Strings may
hold ``{folder}`` (a folder of the walk) and ``{other}`` (the project the first ``project_new`` creates). The test
of the catalogue runs it, so every example works; the MCP server writes the first example of each operation in its
description. ``FILES`` are the files the walk reads that no step writes.

``PARAMETERS`` describes the parameters many operations share; the docstring of an operation names the others.
``READ_PATHS`` and ``WRITE_PATHS`` are the parameters that are paths of files or folders, read or written (relative
ones are taken from the working folder of the MCP server, which writes only inside it: RF-24). ``HIDDEN`` are the
parameters a call from outside cannot give (functions). ``CATALOG`` is all of it as OGR-CoreBlock's automation takes
it (spec 015, decision 46).
"""

from __future__ import annotations

from ogr_coreblock.automation.program import Catalog

KINDS: dict[str, str] = {
    "project_new": "project", "project_open": "project", "project_save": "project", "project_close": "project",
    "project_list": "read", "project_validate": "read", "project_summary": "read",
    "properties_import_read": "read", "properties_import": "edit",
    "settings_get": "read", "settings_set": "edit",
    "compute": "compute", "history": "read", "history_go_to": "history", "undo": "history", "redo": "history",
    "section_get": "read", "section_set": "edit", "section_template": "edit", "section_delete": "edit",
    "section_check": "read", "section_add_vertex": "edit", "section_move_vertices": "edit",
    "section_delete_vertices": "edit", "section_simplify": "edit", "section_cleanup": "edit",
    "dxf_read": "read", "dxf_import": "edit", "dxf_guides": "edit", "dxf_export": "file",
    "excavation_get": "read", "excavation_set": "edit",
    "joints_get": "read", "joints_set": "edit", "joints_combination": "edit", "joints_import_read": "read",
    "joints_import": "edit", "input_data_set": "edit", "joint_orientation_set": "edit",
    "wedges_get": "read", "wedge_get": "read", "combinations_compute": "read",
    "boundaries_get": "read", "surface_check": "read", "surface_set": "edit", "surface_move": "edit",
    "surface_delete": "edit", "end_planes_set": "edit", "ground_plane_set": "edit",
    "water_grid_get": "read", "water_grid_set": "edit", "water_grid_read": "read", "water_grid_export": "file",
    "water_at": "read",
    "stress_get": "read", "stress_set": "edit", "stress_at": "read", "wedge_stress_get": "read",
    "support_get": "read", "support_properties_set": "edit", "support_add": "edit", "support_edit": "edit",
    "support_delete": "edit", "end_support_set": "edit", "support_bolts": "read",
    "scaling_get": "read", "scaling_set": "edit", "scaling_maximize": "edit", "filter_get": "read",
    "filter_set": "edit",
    "views_get": "read", "display_set": "edit", "annotation_add": "edit", "annotation_edit": "edit",
    "image_scale": "edit",
    "annotation_delete": "edit", "annotations_shown": "edit", "wedge_water_get": "read",
    "probabilistic_get": "read", "probabilistic_set": "edit", "probability_view": "read",
    "probabilistic_values": "read", "probabilistic_scatter": "read", "probabilistic_nearest": "read",
    "probabilistic_sample": "read", "probabilistic_model": "project", "probabilistic_export": "file",
    "probability_display_set": "edit",
    "orientation_get": "read", "orientation_set": "edit", "orientation_compute": "compute",
    "user_data_check": "read", "orientation_plot": "read", "orientation_critical": "read", "orientation_use": "edit",
    "orientation_export": "file",
    "report_get": "read", "report_set": "edit", "report_generate": "file", "wedges_export": "file",
    "workbook_export": "file", "dxf3d_export": "file", "exchange_export": "file",
    "automation_variables": "read", "automation_template": "file", "automation_run": "file",
    "batch_run": "file",
}

#: operations that take something away (the hint «destructive» of the MCP tools); Undo brings an edit back
DESTRUCTIVE = ("project_close", "section_delete", "section_delete_vertices", "surface_delete", "support_delete",
               "annotation_delete")

#: decision 16: what may take long (a job of the MCP server)
LONG = ("compute", "orientation_compute", "combinations_compute", "batch_run", "automation_run")

#: files the walk reads that no step writes
FILES: dict[str, str] = {
    # the header of an image of 2 × 2 pixels, all that image_scale reads of it (RF-28)
    "plan.gif": "GIF89a\x02\x00\x02\x00",
    "joints.csv": "Dip;Dip Direction;Set\n60;30;A\n61;31;A\n60;150;B\n59;151;B\n60;270;C\n",
    "water.txt": "x,y,value\n265,300,10\n278,300,20\n271,322,5\n",
}

_SQUARE = [[-3.0, 0.0], [3.0, 0.0], [3.0, 4.0], [0.0, 6.0], [-3.0, 4.0]]
_JOINTS = [{"dip": 60.0, "dip_direction": 30.0, "property": "rough"},
           {"dip": 60.0, "dip_direction": 150.0, "property": "smooth"},
           {"dip": 60.0, "dip_direction": 270.0, "property": "smooth"},
           {"dip": 35.0, "dip_direction": 200.0, "property": "smooth"}]

EXAMPLES: tuple[tuple[str, dict], ...] = (
    # spec 001: projects, settings, history, calculation
    ("project_new", {}),
    ("project_list", {}),
    ("project_summary", {}),
    ("settings_get", {}),
    ("settings_set", {"design_fs": 1.5}),
    ("history", {}),
    ("undo", {}),
    ("redo", {}),
    ("history_go_to", {"index": 1}),
    ("compute", {"everything": True}),
    # spec 002: the section (on the other project, so the tutorial keeps its own)
    ("section_get", {}),
    ("section_check", {"vertices": [[0.0, 0.0], [4.0, 0.0], [4.0, 3.0], [0.0, 3.0]]}),
    ("section_template", {"project_id": "{other}", "kind": "circular", "radius": 4.0, "segments": 24}),
    ("section_set", {"project_id": "{other}", "vertices": _SQUARE}),
    ("section_add_vertex", {"project_id": "{other}", "x": 0.0, "y": 0.0}),
    ("section_move_vertices", {"project_id": "{other}", "vertices": [2], "dx": 0.0, "dy": -0.5}),
    ("section_delete_vertices", {"project_id": "{other}", "vertices": [2]}),
    ("section_simplify", {"project_id": "{other}", "tolerance": 0.01}),
    ("section_cleanup", {"project_id": "{other}", "tolerance": 0.01}),
    ("dxf_export", {"path": "{folder}/section.dxf"}),
    ("dxf_read", {"path": "{folder}/section.dxf"}),
    ("dxf_import", {"project_id": "{other}", "path": "{folder}/section.dxf"}),
    ("dxf_guides", {"project_id": "{other}", "path": "{folder}/section.dxf"}),
    ("section_delete", {"project_id": "{other}"}),
    # spec 003: the axis and the data of the excavation
    ("excavation_get", {}),
    ("excavation_set", {"rock_unit_weight": 26.0}),
    ("input_data_set", {"excavation": {"rock_unit_weight": 27.0}}),
    # spec 004: the joints
    ("joints_get", {}),
    ("joints_set", {"joints": _JOINTS}),
    ("joints_combination", {"step": 1}),
    ("joints_combination", {"combination": [1, 2, 3]}),
    ("joint_orientation_set", {"number": 4, "dip": 40.0, "dip_direction": 200.0}),
    ("joints_import_read", {"path": "{folder}/joints.csv"}),
    ("joints_import", {"project_id": "{other}", "path": "{folder}/joints.csv", "replace": True}),
    # spec 005: the wedges
    ("wedges_get", {}),
    ("wedge_get", {"number": 8}),
    ("combinations_compute", {"sort_by": "fs", "descending": False}),
    # spec 006: the surfaces and planes
    ("boundaries_get", {}),
    ("surface_check", {"kind": "ground", "vertices": [[250.0, 330.0], [290.0, 330.0]]}),
    ("surface_set", {"kind": "ground", "vertices": [[250.0, 330.0], [290.0, 330.0]]}),
    ("surface_move", {"kind": "ground", "dx": 0.0, "dy": 1.0}),
    ("surface_delete", {"kind": "ground"}),
    ("end_planes_set", {"near": True, "near_distance": 2.0}),
    ("ground_plane_set", {"on": True, "distance": 1.0}),
    # spec 007: the grid of water pressures
    ("water_grid_read", {"path": "{folder}/water.txt"}),
    ("water_grid_set", {"points": [[265.0, 300.0, 10.0], [278.0, 300.0, 20.0], [271.0, 322.0, 5.0]]}),
    ("water_grid_get", {}),
    ("water_at", {"points": [[271.0, 296.0], [271.0, 302.0]]}),
    ("water_grid_export", {"path": "{folder}/water out.txt"}),
    # spec 008: the field stress
    ("stress_get", {}),
    ("stress_set", {"use": True, "elements": 100, "sample_points": 50}),
    ("stress_at", {"points": [[271.0, 300.0]]}),
    ("wedge_stress_get", {"number": 8}),
    ("stress_set", {"use": False}),
    # spec 009: the support
    ("support_get", {}),
    ("support_properties_set", {"shotcrete_properties": [{"key": "shotcrete1", "name": "Shotcrete 5 cm",
                                                          "colour": "#c9a227", "thickness": 0.05,
                                                          "strength": 1000.0, "unit_weight": 26.0}]}),
    ("support_add", {"kind": "patterns", "item": {"start": [277.5, 306.0], "end": [264.5, 303.0]}}),
    ("support_edit", {"kind": "patterns", "number": 1, "item": {"length": 3.0}}),
    ("support_bolts", {}),
    ("end_support_set", {"pressure": {"applied": True, "magnitude": 50.0}}),
    ("support_delete", {"items": [["patterns", 1]]}),
    # spec 010: the scaling and the filters
    ("scaling_get", {}),
    ("scaling_set", {"limits": {"volume": {"on": True, "value": 30.0}}}),
    ("scaling_maximize", {}),
    ("filter_get", {}),
    ("filter_set", {"modes_on": True, "modes": {"falling": False}}),
    # spec 011: the views
    ("views_get", {}),
    ("display_set", {"grayscale": True}),
    ("annotation_add", {"kind": "line", "points": [[265.0, 300.0], [277.0, 300.0]]}),
    ("annotation_edit", {"number": 1, "text": "Floor"}),
    ("annotations_shown", {"shown": False}),
    ("annotation_delete", {"numbers": [1]}),
    ("annotation_add", {"kind": "image", "points": [[0.0, 1.0], [2.0, 0.0]], "image": "{folder}/plan.gif"}),
    ("image_scale", {"number": 1, "pixels": [[0, 0], [2, 0]], "section_points": [[260.0, 310.0], [280.0, 310.0]]}),
    ("wedge_water_get", {"number": 8}),
    # spec 012: the probabilistic analysis
    ("probabilistic_get", {}),
    ("joints_set", {"properties": [
        {"key": "rough", "name": "rough", "parameters": {"mohr_coulomb": [10.0, 35.0, 0.0]},
         "distributions": {"friction_angle": {"kind": "normal", "std": 5.0, "relative_minimum": 15.0,
                                              "relative_maximum": 15.0}}},
        {"key": "smooth", "name": "smooth", "parameters": {"mohr_coulomb": [0.0, 20.0, 0.0]}}]}),
    ("probabilistic_set", {"type": "probabilistic", "samples": 40, "seed": 7}),
    ("compute", {"workers": 1}),
    ("probability_view", {}),
    ("probabilistic_values", {"datum": "pressure", "segments": [9], "bins": 10}),
    ("probabilistic_scatter", {"x": "property:rough:friction_angle", "y": "fs", "segments": [2]}),
    ("probabilistic_nearest", {"value": 0.0, "datum": "pressure", "segments": [9]}),
    ("probabilistic_sample", {"sample": 0}),
    ("probabilistic_model", {"sample": 0}),
    ("probabilistic_export", {"path": "{folder}/samples.csv"}),
    ("probability_display_set", {"fill": True}),
    ("settings_set", {"analyses": {"probabilistic": False}}),
    # spec 013: the orientation of the tunnel
    ("orientation_get", {}),
    ("orientation_set", {"trend": {"intervals": 4}, "plunge": {"intervals": 2}}),
    ("orientation_compute", {"workers": 1}),
    ("user_data_check", {"expression": "max_pressure * exposed_area ^ 2", "datum": "load"}),
    ("orientation_plot", {}),
    ("orientation_critical", {"following": 3}),
    ("orientation_export", {"path": "{folder}/orientations.csv"}),
    ("orientation_use", {"trend": 50.0}),
    # spec 014: the report and the exports
    ("report_get", {}),
    ("report_set", {"fields": ["fs", "weight", "required_pressure"]}),
    ("report_generate", {"format": "text", "path": "{folder}/report.txt"}),
    ("wedges_export", {"path": "{folder}/wedges.csv"}),
    ("workbook_export", {"path": "{folder}/workbook.xlsx"}),
    ("dxf3d_export", {"path": "{folder}/wedges 3d.dxf"}),
    ("exchange_export", {"path": "{folder}/exchange.json"}),
    # spec 015: the automation from a spreadsheet
    ("automation_variables", {}),
    ("automation_template", {"keys": ["excavation.trend", "joints.joints[0].dip"], "path": "{folder}/cases.xlsx"}),
    ("automation_run", {"sheet": "{folder}/cases.xlsx", "fields": ["fs", "required_pressure"]}),
    # files of projects
    ("project_save", {"path": "{folder}/project.ogrib"}),
    ("project_validate", {"path": "{folder}/project.ogrib"}),
    ("batch_run", {"paths": ["{folder}/project.ogrib"], "summary_path": "{folder}/summary.xlsx"}),
    ("project_open", {"path": "{folder}/project.ogrib"}),
    ("properties_import_read", {"project_id": "{other}", "path": "{folder}/project.ogrib"}),
    ("properties_import", {"project_id": "{other}", "path": "{folder}/project.ogrib",
                           "chosen": [{"kind": "joints", "key": "rough"},
                                      {"kind": "shotcrete", "key": "shotcrete1", "if_same_name": "add"}]}),
    ("project_close", {"project_id": "{other}", "discard": True}),
)

#: decision 13: the parameters many operations share
PARAMETERS: dict[str, str] = {
    "project_id": "The project, as project_new or project_open gave it («p1»); may be left out while only one project "
                  "is open.",
    "compute": "Compute what is out of date after the change (true), or leave it for «compute» (false); left out: as "
               "the server or the window does.",
    "path": "Path of the file (relative ones are taken from the working folder).",
    "number": "The number of the item or the wedge, from 1 (the wedges 1 to 10, as the window names them).",
    "kind": "Which kind of item (the docstring lists the choices).",
    "vertices": "Points [[x, y], …] in metres in the plane of the section, or the numbers of vertices from 1.",
    "points": "Points [[x, y], …] (or [[x, y, value], …]) in metres.",
    "datum": "The datum (the docstring lists the choices).",
    "trend": "Trend in degrees from North (0 to 360).",
    "plunge": "Plunge in degrees below the horizontal (−90 to 90).",
    "dip": "Dip in degrees (0 to 90).",
    "dip_direction": "Dip direction in degrees from North (0 to 360).",
    "wedges": "Which wedges: «all», «perimeter», «end» or a number.",
    "segments": "Numbers of segments of the section (from 1).",
    "end": "An end wedge: «near» or «far».",
    "fields": "The data of the wedges, by key (fs, weight, required_pressure, mode, apex_height…).",
    "item": "The fields of the item (as support_get writes them); those not given keep their value.",
    "dx": "Displacement along x, in metres.",
    "dy": "Displacement along y, in metres.",
    "tolerance": "Tolerance in metres (by default 1e-4 of the diagonal of the section).",
    "options": "The options named, as views_get writes them.",
    "paths": "Paths of .ogrib projects or of folders that hold them (relative ones from the working folder).",
    "x": "x in metres in the plane of the section (probabilistic_scatter: the datum or input column of the x axis).",
    "y": "y in metres in the plane of the section (probabilistic_scatter, probabilistic_nearest: the datum or input "
         "column of the y axis).",
    "combination": "Three joint numbers from 1, e.g. [1, 2, 4].",
    "joints": "The joints, each {dip, dip_direction, property}, as joints_get writes them (the whole list).",
    "properties": "The joint properties, each as joints_get writes them (key, name, model, parameters, waviness, "
                  "water, continuity); the whole list.",
    "length": "Length of the tunnel in metres (acts with length_on).",
    "length_on": "Whether the length of the tunnel limits the wedges.",
    "rock_unit_weight": "Unit weight of the rock, kN/m3.",
    "water_unit_weight": "Unit weight of the water, kN/m3.",
    "negligible_volume": "Volume in m3 below which a wedge is negligible and not valid, with the minimum size on or off "
                         "(1e-4 by default; lower it for a model at laboratory scale).",
    "drained": "water_grid_set: the excavation drains — its boundary goes into the grid with zero pressure for the "
               "perimeter wedges, and the end wedges take zero pressure on their face; needs method modified_chugh.",
    "units": "Unit system of the project: metric_mpa, metric_kpa, metric_tonnes, imperial_tons, imperial_ksf, "
             "imperial_psf (values in the API stay internal).",
    "defaults": "The user's default settings (as the window keeps them); left out: those of the program.",
    "discard": "Close even with unsaved changes (they are lost).",
    "overwrite": "Overwrite a file changed on disk since it was read or written.",
    "replace": "Replace the joints there are (else add after them).",
    "chosen": "The properties to import, each {kind (joints, bolts or shotcrete), key, if_same_name}, with the keys of "
              "properties_import_read; left out: all of them.",
    "if_same_name": "A property of that name with other data is in the project: replace it, or add this one with "
                    "another name (each item of chosen may have its own).",
    "unit": "The unit of the drawing: mm, cm, m, in, ft.",
    "contours": "The numbers (from 1) of the closed contours of dxf_read to take.",
    "chains": "The numbers (from 1) of the open chains of dxf_read to take.",
    "pixels": "Two points of the image, [[column, row], [column, row]], in pixels of its file from its top left corner.",
    "section_points": "The coordinates [[x, y], [x, y]] of those two points in the section, in metres.",
    "centre": "Centre [x, y] in metres.",
    "radius": "Radius in metres.",
    "depth": "Horseshoe: depth h of the floor below the centre of the arc, metres (0 < h < radius).",
    "width": "D-shaped: width B in metres (the half circle has radius B/2).",
    "wall": "D-shaped: height H of the vertical walls in metres.",
    "closed": "A closed truncation surface (a polygon) instead of an open line.",
    "near": "Whether the truncation plane of the near end acts.",
    "far": "Whether the truncation plane of the far end acts.",
    "near_distance": "Distance of the near end plane from the face, metres (0 or more).",
    "far_distance": "Distance of the far end plane from the face, metres (0 or more).",
    "on": "Whether it acts.",
    "distance": "Distance from the roof face, metres (0 or more).",
    "use": "Whether the field stress is used.",
    "type": "stress_set: «constant» or «gravitational»; probabilistic_set: «deterministic» or «probabilistic».",
    "poisson": "Poisson's ratio of the rock mass.",
    "elements": "Number of boundary elements of the section.",
    "sample_points": "Number of points sampled on each joint face.",
    # spec 008, decision 28 (2026-12-21, R01-22): what the box does (the text before described another option)
    "stressed_only": "Give the factor of safety with the field stress even where it is lower than without it (not for "
                     "design); the required pressure is then the larger of that without the field stress and that "
                     "which brings it to the design factor of safety.",
    "pressures_as_boundary": "Apply the support pressures as a boundary load of the stress calculation.",
    "bolt_properties": "The bolt properties, each as support_get writes them; the whole list.",
    "shotcrete_properties": "The shotcrete properties, each as support_get writes them; the whole list.",
    "items": "The items to delete, [[kind, number], …], e.g. [[\"patterns\", 1]].",
    "pressure": "The pressure on the ends: {applied, magnitude (kPa), active}; those given change.",
    "shotcrete": "end_support_set: the keys of the shotcrete properties of the end layers, in order; "
                 "probabilistic_set: the random variables of the shotcrete properties, as probabilistic_get writes them.",
    "bolts": "probabilistic_set: the random variables of the bolt properties, as probabilistic_get writes them; "
             "dxf3d_export: the bolts written («crossing», «all», «none»).",
    "stress": "The random variables of the field stress, as probabilistic_get writes them.",
    "method": "water_grid_set: the interpolation (thin_plate_spline, local_thin_plate_spline, chugh, modified_chugh, "
              "delaunay, inverse_distance, linear_by_elevation); probabilistic_set: latin_hypercube or monte_carlo.",
    "samples": "Number of samples of the probabilistic analysis.",
    "seed": "Seed of the random numbers (with random_seed false the results repeat).",
    "random_seed": "A seed from the clock each time (the results do not repeat).",
    "location_scaling": "Ticked, each segment takes the least favourable of the scaled wedges that can rest on it, "
                        "wherever they lie; unticked, every scaled wedge counts on all the segments of the wedge before "
                        "it was scaled.",
    "all_combinations": "Use every combination of three joints, not only the one in use.",
    "random_bolt_offset": "Ticked, each sample offsets every perimeter pattern along the tunnel at random, between 0 "
                          "and its out-of-plane spacing; unticked, the patterns stay where they are and the result does "
                          "not show that they hold the small wedges that may fall between their bolts.",
    "axis": "What the sweep varies: trend_plunge, trend or plunge.",
    "combine": "How the combinations of joints are combined: worst, best or mean.",
    "critical": "minimum or maximum.",
    "following": "How many orientations after the critical ones.",
    "sort_by": "Sort the rows by required_pressure, fs, weight, volume or apex_height.",
    "descending": "Largest first.",
    "then_by": "Then by required_pressure, fs, weight, volume or apex_height (or null).",
    "then_descending": "Largest first in the second key.",
    "which": "Which wedges: all, perimeter or end.",
    "one_per_combination": "Only the most critical wedge of each combination, by sort_by and then then_by.",
    "modes_on": "Whether the failure mode filter is applied.",
    "modes": "The modes allowed by name (sliding_12, sliding_13, sliding_23, sliding_1, sliding_2, sliding_3, stable, "
             "falling, lifting): true or false.",
    "codes_on": "Whether the joint code filter is applied.",
    "codes": "Eight true/false, the codes 000 to 111 allowed.",
    "headings": "The headings of the report shown, by key (report_get lists them).",
    "images": "The views drawn in the report, by key (report_get lists them).",
    "shown": "Show (true) or hide (false).",
    "percentile": "Percentile of the value (0 to 100).",
    "value": "The value of the chart picked (the datum's units).",
    "x_scale": "Width of the chart in the units of x (to measure the distance on the screen).",
    "y_scale": "Height of the chart in the units of y.",
    "y_value": "The y of the point picked of a scatter.",
    "workers": "Processes of the calculation (1: in this one; left out: as it decides).",
    "summary_path": "Where to write the summary (.xlsx or .csv); left out: «batch summary.xlsx» next to the first "
                    "project.",
}

#: spec 015, RF-24 (decision 44): the paths an operation only reads, taken from the working folder of the MCP
#: server and accepted in any folder
READ_PATHS: dict[str, tuple[str, ...]] = {
    "project_open": ("path",), "project_validate": ("path",), "dxf_read": ("path",), "dxf_import": ("path",),
    "dxf_guides": ("path",),
    "properties_import_read": ("path",), "properties_import": ("path",),
    "joints_import_read": ("path",), "joints_import": ("path",), "water_grid_read": ("path",),
}

#: spec 015, RF-24 (decision 44): the paths an operation writes, or next to which it writes (a batch writes the
#: workbook of each project in a folder next to it; the automation its results next to the sheet by default): only
#: inside the working folder of the MCP server
WRITE_PATHS: dict[str, tuple[str, ...]] = {
    "project_save": ("path",), "dxf_export": ("path",), "water_grid_export": ("path",),
    "orientation_export": ("path",), "probabilistic_export": ("path",), "report_generate": ("path",),
    "wedges_export": ("path",), "workbook_export": ("path",), "dxf3d_export": ("path",), "exchange_export": ("path",),
    "automation_template": ("path",), "automation_run": ("sheet", "results_folder"),
    "batch_run": ("paths", "summary_path"),
}

#: spec 015, RF-24: given no path, these write the file the project came from
WRITES_ORIGIN = ("project_save",)

#: decision 13: the open-ended operations (``**options``) and their one parameter of the MCP tools, with its
#: description; report_generate's are the window's
OPEN_ENDED: dict[str, tuple[str, str]] = {
    "display_set": ("options", "The options named and their values, as views_get writes them."),
    "probability_display_set": ("options", "The options named and their values, as views_get writes them."),
    "annotation_add": ("fields", "The fields of the annotation (view, text, style, decimals, image, hidden), as "
                                 "views_get writes them."),
    "annotation_edit": ("fields", "The fields of the annotation (view, text, style, decimals, image, hidden), as "
                                  "views_get writes them."),
}

#: decision 15: after these the window shows the project in its window, or closes it
OPENS_PROJECT = ("project_new", "project_open", "probabilistic_model")
CLOSES_PROJECT = ("project_close",)

#: what a call from outside cannot give: functions of the window (cancel, progress, translator)
HIDDEN = ("cancelled", "progress", "tr")

#: spec 015, decision 46: all of the above as the catalogue of OGR-CoreBlock's automation (C-017)
CATALOG = Catalog(kinds=KINDS, destructive=DESTRUCTIVE, long=LONG, parameters=PARAMETERS, hidden=HIDDEN,
                  examples=EXAMPLES, read_paths=READ_PATHS, write_paths=WRITE_PATHS, writes_origin=WRITES_ORIGIN,
                  open_ended=OPEN_ENDED, opens_project=OPENS_PROJECT, closes_project=CLOSES_PROJECT)


def first_example(name: str) -> dict | None:
    """The arguments of the first example of ``name`` in the walk, or None."""

    return CATALOG.first_example(name)
