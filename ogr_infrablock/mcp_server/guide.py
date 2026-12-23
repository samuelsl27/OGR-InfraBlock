# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What a language model needs to know to use OGR InfraBlock (spec 015, non-functional requirement «Documentation»).

English on purpose: the reader is a model (as the guides of OGR Slip2D and OGR Data). ``INSTRUCTIONS`` travels with
every connection; ``GUIDE`` is the whole text, served as the resource ``ogr-infrablock://guide``. Every rule that
changes a number is in the short one. ``DESCRIPTION`` is all a server of OGR-CoreBlock's automation (C-017) needs to
say of this program (spec 015, decision 47); it imports no SDK, so the command can read it before it knows whether the
SDK is installed.
"""

from ogr_coreblock.automation.mcp.description import ServerDescription

from ogr_infrablock.api.workspace import Workspace

SOURCE_URL = "https://github.com/samuelsl27/OGR-InfraBlock"

#: RF-6: the line every description of a tool ends with
UNITS_LINE = "Values in internal units: kN, kPa, m, kN/m3, degrees."

INSTRUCTIONS = """\
OGR InfraBlock: stability of the wedges that three joint sets form around an underground excavation
(a tunnel of any axis or a vertical shaft): perimeter and end wedges, factor of safety, required
support pressure, support, water, seismic force, field stress, probabilistic analysis, tunnel
orientation, report, batch calculation and automation from a spreadsheet.
Units in and out: kN, kPa, m, kN/m3, degrees (whatever units the project shows). A factor of safety
of an unconditionally stable wedge is "inf".
Workflow: project_new (a circular section and three joints) or project_open -> section_set /
section_template -> input_data_set (axis, joints, properties) -> wedges_get -> project_save.
Pass the project_id you get back; it may be left out while only one project is open.
Rules that change the number:
- The wedges are formed by the THREE joints of the combination (joints_set combination, default
  1-2-3); combinations_compute tries every combination.
- The axis is trend/plunge of the tunnel; in a vertical shaft (settings_set mode='shaft') the plunge
  is 90 and cannot change; the end wedges are computed unless settings_set end_wedges=false.
- The length of the tunnel acts only with length_on=true; a water pressure of a joint property acts
  only with its type (none, constant, elevation, distance...); the field stress only with use=true.
- A water pressure grid around a tunnel that drains overestimates the water many times unless
  water_grid_set drained=true (with method='modified_chugh'): the boundary of the excavation goes into
  the grid with zero pressure. water_at gives the pressure the grid puts at points of the section.
- The required support pressure is the uniform pressure normal to the boundary that brings the wedge
  to the design factor of safety (settings_set design_fs).
- Bolts (support_add) point from their head into the rock: local trend clockwise seen from +Y from the
  axis direction (0, towards the far end) to +X (90); local plunge positive towards -Y (down in a
  tunnel); out_of_plane_angle positive towards +Z (the near end); at the far end the near direction is
  mirrored in Z. A datum given from the rock to the opening: trend + 180 and the plunge negated
  (perimeter and near end; the guide gives the far end).
- properties_import brings joint, bolt and shotcrete properties of another project file; when a name is
  taken by a property with other data, say if_same_name (replace or add). properties_import_read lists them.
- To trace a section: dxf_guides puts the polylines of a drawing as annotations; image_scale places an image
  annotation by two known points (pixels of its file, metres of the section). Neither enters the calculation.
- Edits do not compute by themselves unless compute=true (or the window's Autocompute); results read
  with wedges_get are computed when out of date. compute(everything=true) computes all.
- compute, orientation_compute, combinations_compute, batch_run and automation_run may answer a job:
  poll job_get, stop with job_cancel.
Every edit is one undo step (undo, redo, history). If the OGR InfraBlock window is open, the calls act
on ITS projects: the user sees each change and can undo it; server_info says where calls go.
Files are read from any folder but written only inside the working folder (server_info gives it);
batch_run and automation_run write next to their projects and sheet, so those must be inside it.
view_image gives a picture of a view (needs the window). Full guide: resource ogr-infrablock://guide.
"""

GUIDE = """\
# OGR InfraBlock — guide for agents

## Where the calls go
* `server_info` says it: to the window of the program when it is open (its projects, its history: the user sees
  every change and undoes it with Ctrl+Z), else to the server's own projects. Relative paths are taken from the
  working folder (`--workdir`, by default the folder the server started in).
* Files are read from any folder, but written only inside the working folder: a path to write outside it (or with
  `..` that leads out) is refused with `mcp.outside_workdir`, and so is `project_save` without a path of a project
  opened from outside. `batch_run` writes a workbook next to each project and `automation_run` its results next to
  the sheet (unless `results_folder` is given), so their projects and sheet must be inside the working folder too.
* `language_set('es')` gives the messages (and the files that batch_run, automation_run and the exports write) in
  Spanish; the keys and the values do not change.

## Units
Every value you send or receive is in internal units: lengths m, forces kN, stresses and pressures kPa, unit weights
kN/m3, angles degrees, areas m2, volumes m3. The unit system of a project (settings_set units) changes only what the
window shows and what the files of the user (reports, workbooks, automation sheets) are written in. An infinitely
stable factor of safety is "inf"; a value that does not exist is null.

## The model
* Section (`section_*`): the opening in its own plane, x to the right and y up, metres. `section_template` makes
  circular, horseshoe and D-shaped ones; `section_set` takes vertices.
* Axis and data (`excavation_set`, or `input_data_set` for the dialog «Input Data» in one step): trend, plunge,
  length (with length_on), unit weights of rock and water, seismic force, minimum wedge size, and the volume below
  which a wedge is negligible and not valid (negligible_volume, 1e-4 m3; it acts always: lower it for a model at
  laboratory scale). `input_data_set` takes the design factor of safety too (design_fs, as `settings_set`).
* Joints (`joints_set`): dip and dip direction of each joint, the property it takes, the combination of three that
  forms the wedges, and the joint properties (strength model and its parameters, waviness, water, continuity).
* Surfaces (`surface_*`, `end_planes_set`, `ground_plane_set`), water grid (`water_grid_*`), field stress
  (`stress_*`), support (`support_*`), scaling and filters (`scaling_*`, `filter_*`), views (`display_set`,
  `annotation_*`), probabilistic analysis (`probabilistic_*`, `settings_set analyses={'probabilistic': true}`),
  orientation of the tunnel (`orientation_*`), report and exports (`report_*`, `*_export`).
* Support (`support_add`, `support_edit`): the section has x to the right, y up and z along the axis towards whoever
  looks at it (the near end); the axis itself, towards the far end, is -z. A bolt goes from its head on the boundary
  (or a face) into the rock. `orientation.kind` normal (into the rock), angle_x (`angle` anticlockwise from +x),
  drilling_point (radial from `point`) or trend_plunge (local `trend` clockwise seen from +y, from the axis direction,
  0, to +x, 90; in a horizontal tunnel the trend of the axis plus it is the trend of the bolt; local `plunge`
  positive towards -y). `out_of_plane_angle` tilts the first three out of the section towards +z when positive. An
  end bolt with trend and plunge at the far end takes the mirror image in z of the near one (180 and 0 is normal to
  both faces). Data from a program that gives the line from the rock to the opening: trend + 180 and the plunge
  negated at the perimeter and the near end, 180 - trend and the same plunge at the far end; an out-of-plane angle
  of the opposite convention, negated.

## Results
* `wedges_get` (all) and `wedge_get` (one, by its number 1 to 10): factor of safety, weight, volume, required
  pressure, failure mode, apex height, the faces of each joint… `wedges_get` also gives the codes of joints that form
  no wedge, with their reason, and the critical wedges.
* `combinations_compute`: every combination of three joints, sorted. `orientation_compute` then `orientation_plot`:
  the sweep of tunnel axes.

## Long calculations
compute, orientation_compute, combinations_compute, batch_run and automation_run answer their result when they end
within 2 s; otherwise `{job_id, state: 'running'}`. `job_get(job_id)` gives the state (running, done, failed,
cancelled), the progress and, at the end, the result or the error; `job_cancel` stops it.

## Batch and automation
* `batch_run(paths, summary_path)`: every .ogrib of the paths (files or folders) computed apart; a workbook per project
  in a folder with its name next to it, and a summary with a row per project. No project changes.
* Automation: `automation_variables` lists the data a sheet can vary (their key, unit and value);
  `automation_template(keys, path)` writes a sheet with a column per key (row 1 the names with their units, row 2 the
  keys, row 3 the values of the project); add a row per case; `automation_run(sheet, fields, ...)` computes each row
  as a copy of the project and writes the results and the log of errors in a folder next to the sheet.
  A datum with `used: false` moves no number (water of another type, a box not ticked…): a row that gives it a
  value other than the project's is not computed, and the error says what to turn on (`action`). A key the project
  does not have is an error of each row that gives it a value. Read the log: «No errors found» means every value
  was applied.

## Errors
An error says its code, its message, the field it refers to (`excavation.trend`) and the value refused, when there
are. A value refused leaves the project as it was.
"""

#: spec 015, decision 47: what the server of OGR-CoreBlock's automation says of this program; its own projects compute
#: after each change (as the window's Autocompute)
DESCRIPTION = ServerDescription(
    text="Stability of the wedges around underground excavations: perimeter and end wedges, support, water, seismic "
         "force, field stress, probabilistic analysis, tunnel orientation, report, batch calculation and automation.",
    instructions=INSTRUCTIONS, guide=GUIDE, source_url=SOURCE_URL, units_line=UNITS_LINE,
    units="kN, kPa, m, kN/m3, degrees", workspace=lambda: Workspace(auto_compute=True))
