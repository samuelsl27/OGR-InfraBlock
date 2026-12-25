# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What the calculation layer says, as English templates with fields (spec 001, plan «El núcleo no
escribe textos»).

The core knows no language (principle 5 of Block). A message is a code, its English template and
its fields. The API returns it in English; the window translates the template with ``tr()`` (the
template is the key) and the fields of type :class:`Term`. The test of texts reads this catalogue,
so every template has its Spanish (rule 2).

Spec 015, decision 43: the machinery (``Term``, ``Said``, the errors) is that of OGR-CoreBlock's automation (C-017);
the catalogue and the thin ``say``, ``said_of``, ``ProjectError`` and ``FieldError`` stay here, so the rest of the
program does not change.
"""

from __future__ import annotations

from typing import Mapping

from ogr_coreblock.automation.messages import FieldError as _FieldError
from ogr_coreblock.automation.messages import Messages, Said, Term
from ogr_coreblock.automation.messages import ProjectError as _ProjectError
from ogr_coreblock.automation.messages import said_of as _said_of

__all__ = ["CATALOGUE", "MESSAGES", "TYPE_NAMES", "FieldError", "ProjectError", "Said", "Term", "said_of", "say"]


#: code → English template. Fields are written ``{name}``.
MESSAGES: dict[str, str] = {
    # reading a project file (RF-8, RF-9)
    "file.not_json": "The file is not valid JSON: {detail}",
    "file.not_text": "The file is not UTF-8 text",
    "file.not_project": "The file is not an OGR InfraBlock project",
    "file.newer": "The file is of format version {found}, later than this program's {current}: open it "
                  "with a later OGR InfraBlock",
    "file.no_conversion": "There is no conversion from format version {found}",
    "file.converted": "Converted from format {old} to {new}; it will be saved in {new}",
    "file.cannot_read": "{name} cannot be opened: {reason}",
    "file.cannot_write": "{name} cannot be saved: {reason}",
    "file.changed_on_disk": "{name} has changed on disk since it was opened or saved",
    "field.unknown": "{path}: this version does not know this field (a later version of the format, or a "
                     "mistake)",
    "field.missing": "{path}: the field is missing",
    "field.type": "{path}: expected {expected}, found {found}",
    "field.not_finite": "{path}: the value must be a finite number, not {found}",
    "field.choice": "{path}: «{found}» is not one of: {allowed}",
    "field.version": "{path}: the format version must be a whole number from 1, not {found}",
    # settings (RF-23, RF-24)
    "settings.no_analysis": "{path}: at least one analysis must be active",
    # the calculation (RF-12, RF-19 to RF-22, RF-27)
    "compute.failed": "{analysis}: the calculation failed: {reason}",
    "compute.cancelled": "The calculation was cancelled: the results shown are out of date",
    "compute.disabled": "{analysis}: analysis disabled in the project settings",
    # the section of the excavation (spec 002, RF-18 to RF-22, RF-34)
    "section.too_few": "The section needs at least three vertices: it has {count}",
    "section.too_many": "The section has {count} vertices: at most {limit} are allowed",
    "section.no_area": "The section has no area: its vertices are on a line",
    "section.crosses": "The section crosses itself: segments {first} and {second} meet",
    "section.not_point": "{path}: a vertex is two finite numbers, x and y",
    "section.repeated": "{count} repeated vertices were removed",
    "section.many": "The section has {count} vertices: above {limit} the calculation and the drawing may be slow",
    "section.far": "The X and Y of the section differ by more than four orders of magnitude, which may cause "
                   "numerical problems: move it nearer the origin with Move Vertices",
    "section.invalid": "{path}: {reason}",
    "section.none": "There is no section: draw one or use a template",
    "section.no_vertex": "{path}: there is no vertex {number}",
    "section.simplified": "{count} vertices were removed",
    "section.cleaned": "{joined} vertices were joined and {removed} collinear vertices removed",
    "section.circle_min": "The circle was made with {minimum} segments, the fewest allowed",
    "section.depth": "{path}: the floor must be below the centre and above the bottom of the circle (0 < h < R)",
    "section.arc_line": "{path}: the three points of the arc are on a line",
    "section.arc_radius": "{path}: the radius must be at least half the distance between the ends of the arc",
    "section.arc_centre": "{path}: the centre cannot be the start of the arc",
    "dxf.binary": "The file is a binary DXF: save it from the drawing program as a DXF in text (ASCII) form",
    "dxf.not_dxf": "The file is not a DXF",
    "dxf.malformed": "The DXF cannot be read at line {line}",
    "dxf.no_closed": "No set of entities of the drawing forms a closed contour",
    "dxf.choose": "The drawing has {count} closed contours: choose which is the section",
    # the polylines of a drawing as guides (spec 002, RF-38)
    "dxf.no_guides": "The drawing has no polyline to import",
    "dxf.guides_none": "Choose at least one polyline",
    "dxf.no_contour": "{path}: there is no contour {number}",
    "table.line": "Line {line}: write two numbers, x and y, separated by a comma, a semicolon, a tab or spaces",
    "table.empty": "There are no coordinates in the text",
    "field.positive": "{path}: must be greater than 0",
    "field.at_least": "{path}: must be at least {minimum}",
    # the axis of the excavation and the mode of analysis (spec 003)
    "field.between": "{path}: must be from {minimum} to {maximum}",
    "excavation.three": "{path}: three numbers are needed",
    "excavation.shaft_plunge": "{path}: in vertical shaft mode the plunge is 90°: only the trend can be changed",
    "standard.factors": "{path}: a design standard has {count} partial factors",
    "standard.unknown": "{path}: there is no predefined design standard «{found}»",
    "standard.factor": "{path}: a partial factor must be a finite number greater than 0 (that of the "
                       "favourable variable actions may be 0)",
    "standard.name": "{path}: a design standard of the user needs a name that is not that of a predefined one",
    "standard.duplicate": "{path}: two design standards are called «{name}»",
    "standard.not_listed": "{path}: the standard chosen, «{name}», is not among the standards of the project",
    "standard.none": "There is no design standard «{name}»",
    # the ground and truncation surfaces (spec 006, RF-4, RF-5, RF-31)
    "surface.too_few": "The surface needs at least {minimum} vertices: it has {count}",
    "surface.too_many": "The surface has {count} vertices: at most {limit} are allowed",
    "surface.ground_closed": "The ground surface is an open polyline: it cannot be closed",
    "surface.repeated": "{count} repeated vertices of the surface were removed",
    "surface.no_area": "The closed surface has no area: its vertices are on a line",
    "surface.crosses_itself": "The surface crosses itself: segments {first} and {second} meet",
    "surface.crosses_section": "The surface goes into the section: it may touch it, not cut it",
    "surface.below_section": "The ground surface passes below the section: it must be above it",
    "surface.not_around": "The closed truncation surface does not go round the section",
    "surface.ground_closed_dxf": "{path}: the ground surface is an open chain of the drawing, not a closed contour",
    "dxf.one_piece": "{path}: give a closed contour or an open chain, not both",
    "dxf.no_chain": "{path}: there is no open chain {number}",
    "dxf.choose_chain": "The drawing has {count} open chains: choose one",
    "surface.none": "There is no {surface}: add it first",
    "surface.short": "The surface does not span the section from side to side: the wedges that go out past its "
                     "ends are not truncated",
    # what the surfaces and planes do to the wedges (spec 006, RF-15, RF-26, RF-29)
    "boundaries.ground_ignored": "The ground surface does not truncate the wedges: {reason}",
    "boundaries.truncation_ignored": "The truncation surface does not truncate the wedges: {reason}",
    "boundaries.ground_in_shaft": "In a vertical shaft the ground surface does not truncate the wedges: the ground "
                                  "is the plane at the roof end",
    "wedge.truncated_away": "A truncation plane at the face removes it entirely",
    "wedge.cut_failed": "The surfaces could not be cut out of wedge [{number}]: it is given whole",
    "wedge.too_light": "Lighter than the minimum wedge size",
    "wedge.too_sharp": "Apex angle smaller than that of the minimum wedge size",
    "wedge.negligible": "Smaller than a negligible wedge (Input Data, General)",
    # the grid of water pressures (spec 007, RF-10, RF-21)
    "water.points": "{path}: the points of the grid are a list of rows x, y, value",
    "water.point": "{path}: a point of the grid is three finite numbers: x, y and its value",
    "water.too_many": "{path}: the grid has {count} points: at most {limit} are allowed",
    "water.same_place": "{path}: rows {first} and {second} of the grid are at the same place with different values",
    "water.drained_method": "{path}: with the excavation draining, the grid is interpolated by the modified Chugh "
                            "method ({allowed}), not by «{found}»",
    # the pressure of the grid at points of the section (spec 007, RF-27)
    "water.no_grid": "The water pressure grid has no points",
    "water.grid_in_shaft": "In a vertical shaft the water pressure grid is not used: the water is given by depth",
    "table.line_n": "Line {line}: write {count} numbers separated by a comma, a semicolon, a tab or spaces",
    # the water of the wedges (spec 007, RF-7, RF-13, RF-17)
    "water.mode": "The water pressure «{type}» of the joint property «{name}» is for {mode}: its joints have no water",
    "water.no_surface": "The joint property «{name}» takes the ground or the truncation surface as its piezometric "
                        "line, and there is none: its joints have no water",
    "water.surface_ignored": "The joint property «{name}» takes the {surface} as its piezometric line, and it does "
                             "not fit the section: its joints have no water",
    "water.no_plane": "The joint property «{name}» takes the ground plane or the truncation plane at the roof end as "
                      "its phreatic surface, and neither is on: its joints have no water",
    "water.no_length": "The joint property «{name}» measures the depth from the roof end, and the shaft has no "
                       "length: tick Tunnel Length in Input Data; its joints have no water",
    "water.empty_grid": "The joint property «{name}» takes the water pressure grid, which has no points: its joints "
                        "have no water",
    "water.plunge": "The axis plunges {plunge}°: the water pressure is taken in the section as in a horizontal "
                    "tunnel, with the Y of the section as the elevation",
    "water.secondary": "The interpolation method gave no value at {count} of {total} points of the joints: the "
                       "secondary methods were used there",
    # the field stress (spec 008, RF-5, RF-9, RF-12)
    "stress.whole": "{path}: must be a whole number from {minimum} to {maximum}",
    "stress.sigma2_above": "{path}: σ2 cannot be greater than σ1",
    "stress.sigma3_above": "{path}: σ3 cannot be greater than σ2",
    "stress.not_perpendicular": "{path}: the lines of σ1 and σ3 must be perpendicular: they make {angle}°",
    "stress.ratios": "{path}: the minor horizontal stress ratio cannot be greater than the major one",
    # what the field stress does to the wedges (spec 008, RF-7, RF-17, RF-22, RF-23; decision 20)
    "stress.ends": "The field stress does not act on the end wedges: the stress analysis is that of the section, "
                   "as if the excavation were infinitely long",
    "stress.pressure": "The required support pressure is computed without the field stress",
    # spec 008, change of 2026-12-21 (decision 28): with «only stressed», the pressure of the factor of safety given
    "stress.pressure_only": "Only the stressed factor of safety is given: the required support pressure is the larger "
                            "of that without the field stress and that which brings the stressed factor of safety to "
                            "the design one",
    "stress.pressure_stressed": "The required support pressure of wedges {wedges} is that with the field stress: the "
                                "stresses do not clamp a wedge harder as the pressure grows, so the pressure holds "
                                "their push by itself",
    # spec 008, RF-26 (decision 31): the wedges whose joints open so much that their factor of safety may be too high
    "stress.opened": "Wedges with more than {percent} % of their joint area open in tension: {wedges}. Their factor of "
                     "safety with field stress may be too high, because the tension that is released is not passed on "
                     "to the rest of the joints",
    "stress.opened_design": "Wedges to design with the factor of safety without field stress, which is lower: {wedges}",
    # R01-24 (spec 005, decision 27): with a design standard, which of the values shown are characteristic
    "design.values": "Design standard: the wedge weight and the joint water force are characteristic values (the "
                     "calculation takes them ×{weight} and ×{water}); the other forces, the seismic coefficient and the "
                     "required support pressure come from the design values",
    "design.stress": "Where the field stress governs, the normal forces on the joints are those of the stresses, which "
                     "take no partial factor",
    "stress.plunge": "The axis plunges {plunge}°: the depth of the gravitational field stress is taken in the "
                     "section as in a horizontal excavation; its change along the axis is not represented",
    "stress.shaft": "The gravitational field stress does not apply to a vertical shaft, whose section gives no "
                    "depth: the wedges have no field stress",
    "stress.cover": "The ground is nearer the section than its size: the stress analysis, that of an infinite "
                    "medium, does not represent the ground surface",
    "stress.short": "The excavation is less than three times as long as it is wide: the end effects, which are not "
                    "computed, change the stresses around it",
    "stress.segments": "The section has {segments} segments, more than the {elements} elements asked: the stress "
                       "analysis uses one per segment",
    # the stresses through the API (spec 008, RF-24)
    "stress.not_used": "The project does not use the field stress: tick «Use stresses in analysis» in «Field Stress»",
    "stress.not_perimeter": "There is no perimeter wedge [{number}]: the field stress acts only on the perimeter "
                            "wedges",
    "stress.no_section": "There is no section: the stresses around it cannot be computed",
    # the support (spec 009)
    "support.point": "{path}: a point is two finite numbers, x and y",
    "support.parameters": "{path}: a bolt type has six parameters",
    "support.no_bolt_property": "{path}: at least one bolt property is needed",
    "support.no_shotcrete_property": "{path}: at least one shotcrete property is needed",
    "support.property_key": "{path}: each property needs a key of its own",
    "support.unknown_property": "{path}: there is no property «{key}»",
    "support.in_use": "The property «{name}» is used by the support installed: it cannot be deleted",
    "support.overlap": "The pressure overlaps pressure {number} from ({x0}, {y0}) to ({x1}, {y1}): pressures cannot "
                       "overlap",
    "support.no_section": "There is no section: the support is installed on its perimeter",
    "support.no_item": "{path}: there is no {kind} {number}",
    "support.kind": "{path}: «{found}» is not one of: {allowed}",
    "support.no_ends": "The end wedges are not computed: tick «Compute end wedges» in «Project Settings»",
    # the limits of the scaling and the filters (spec 010, RF-4, RF-13, RF-17)
    "scaling.three": "{path}: a limit for each of the three joints of the combination",
    "scaling.wedge_number": "{path}: a wedge is numbered from 1 to 10",
    "filter.codes": "{path}: one value, true or false, for each of the eight joint codes",
    # the display options and the annotations (spec 011, RF-19, RF-21, RF-24, RF-25)
    "views.whole": "{path}: a whole number from {minimum} to {maximum}",
    "annotation.points": "{path}: a {kind} has {count} points",
    "annotation.no_item": "There is no annotation {number}: there are {count}",
    # an image at scale by two points (spec 011, RF-28)
    "image.not_image": "Annotation {number} is not an image",
    "image.not_found": "Image not found: {name}",
    "image.unreadable": "The image cannot be read: {name}",
    "image.two_points": "{path}: two points, each two numbers",
    "image.same_point": "{path}: the two points are the same: they give no scale",
    "image.outside": "{path}: the point is outside the image, of {width} × {height} pixels",
    "annotation.none": "Nothing to change: give the points, the text, the style, the decimals, the image or whether it is "
                       "hidden",
    "views.unknown_option": "{path}: there is no display option «{found}»",
    "spot.outside": "The head of an end spot bolt must stay inside the section: the bolt is back where it was",
    "spot.no_length": "The end of a bolt cannot be at its head: the bolt is back where it was",
    "contour.no_stress": "The stress contours need the field stress used in the analysis («Field Stress...»)",
    "contour.not_perimeter": "Wedge [{number}] is an end wedge: the field stress acts only on the perimeter wedges",
    "contour.no_water": "Wedge [{number}] has no water on its joints",
    "wedge.filtered_mode_sliding_12": "Excluded by the failure mode filter: sliding on joints 1 and 2",
    "wedge.filtered_mode_sliding_13": "Excluded by the failure mode filter: sliding on joints 1 and 3",
    "wedge.filtered_mode_sliding_23": "Excluded by the failure mode filter: sliding on joints 2 and 3",
    "wedge.filtered_mode_sliding_1": "Excluded by the failure mode filter: sliding on joint 1 only",
    "wedge.filtered_mode_sliding_2": "Excluded by the failure mode filter: sliding on joint 2 only",
    "wedge.filtered_mode_sliding_3": "Excluded by the failure mode filter: sliding on joint 3 only",
    "wedge.filtered_mode_stable": "Excluded by the failure mode filter: infinitely stable",
    "wedge.filtered_mode_falling": "Excluded by the failure mode filter: falling",
    "wedge.filtered_mode_lifting": "Excluded by the failure mode filter: lifting",
    "wedge.scale_failed": "Wedge [{number}] could not be scaled: it is given at its largest size",
    "wedge.filtered_code": "Excluded by the joint code filter: code {joint_code}",
    # the wedges (spec 005)
    "wedge.prismatic": "The pyramid of its joints holds the direction of the axis: an infinitely long (prismatic) "
                       "wedge, which is not computed",
    "wedge.no_room": "The pyramid of its joints touches the section at a single point: no wedge forms",
    # R01-03 (spec 005, decision 17): a wedge whose thin parts cannot be measured, and a joint without a face
    "wedge.unmeasurable": "Its parts are too thin to be measured with the precision of the calculation: a numerical "
                          "failure, not a wedge that does not form",
    "wedge.joint_without_face": "Its joint J{joint} has no face on the wedge: it is not a wedge of the three joints",
    "wedge.thin_part": "A very thin part of wedge [{number}] could not be measured and is left out: its lengths and "
                       "traces may be a little longer",
    "wedge.no_end": "No end wedge [{number}] forms: no code has the three edges of its pyramid towards the face",
    # R01-01 (spec 005, decision 14): the search of the face of an end wedge stopped at its limit
    "wedge.end_search_stopped": "End wedge [{number}]: the search of its largest face stopped after {programmes} "
                                "linear programmes without proving it; a wedge up to {percent} % larger in volume "
                                "may fit",
    "wedge.end_search_none": "No end wedge [{number}] was found: the search of its face stopped after {programmes} "
                             "linear programmes",
    "wedge.too_small": "Smaller than 1e-9 m³: too small to be a wedge",
    "wedge.unknown": "There is no wedge {number}: the wedges are {numbers}",
    "wedge.not_computed": "The wedges are not computed for the model in use: compute first",
    # the joints and the combination (spec 004)
    "field.range_below": "{path}: must be at least {minimum} and less than {maximum}",
    "joints.too_few": "{path}: at least three joints are needed: there are {count}",
    "joints.combination": "{path}: the combination is three different joints, numbered from 1 to {count}",
    "joints.property_unknown": "{path}: joints {joints} use the joint property «{key}», which is not among the "
                               "joint properties",
    "joints.no_property": "{path}: at least one joint property is needed",
    "joints.property_key": "{path}: each joint property needs a key of its own",
    "joints.property_name": "{path}: each joint property needs a name of its own",
    "joints.colour": "{path}: a colour is written #rrggbb",
    "joints.parameters": "{path}: this strength model has {count} parameters",
    "joints.parallel": "Joints {first} and {second} are parallel: they form no wedge",
    "joints.no_other_combination": "There are only three joints: there is no other combination",
    "import.kinds": "What can be imported is one or more of: {allowed}",
    # importing the properties of another project (spec 001, RF-38 to RF-41)
    "properties.same_name": "The project already has a property «{name}» with other data: replace it, or add this one "
                            "with another name",
    "properties.several": "The project has {count} properties called «{name}»: this one can only be added with another "
                          "name",
    "properties.repeated": "{path}: the property is chosen twice",
    "properties.used_by_joints": "«{name}» is replaced: {joints} use it and take its new values",
    "properties.used_by_support": "«{name}» is replaced: the support installed that uses it takes its new values",
    "properties.distributions_lost": "«{name}» comes without distributions: those of the property it replaces are lost",
    "properties.water_elevation": "«{name}» gives the water by its elevation, in the coordinates of the project it comes "
                                  "from: check it against this section",
    # importing joints (spec 004, RF-27): the reasons of OGR-CoreBlock 011
    "import.unknown": "{name} is neither a file of joints of the stereonet program nor a table of joints with "
                      "the columns of an orientation",
    "import.version_unknown": "The file is of version {found} of the stereonet program: what is read are the projects "
                              "of versions 7 and 8 and the results file of version 9",
    "import.version_missing": "The file does not say its version of the stereonet program: what is read are the "
                              "projects of versions 7 and 8 and the results file of version 9",
    "import.orientation_format_unknown": "The file gives its orientations as «{found}», a format that is not known",
    "import.archive_unsafe": "The archive has a member whose name is not safe: «{found}»",
    "import.archive_too_large": "The archive is too large to be read",
    "import.archive_damaged": "The file is cut short or damaged and cannot be read («{found}»)",
    "import.no_data": "The archive has no data of joints",
    "import.csv_columns_unknown": "The table has no columns of an orientation (dip and dip direction, strike and "
                                  "dip, or trend and plunge of the pole): its first line is «{found}»",
    "import.set_without_mean": "The set «{name}» has no poles: it has no mean plane",
    "import.set_weight_invalid": "The set «{name}» has no weighted mean plane: some of its poles have no valid weight "
                                 "of Terzaghi",
    "import.set_quantity_zero": "The set «{name}» has no mean plane: the quantity of its poles is 0",
    "import.nothing": "There is nothing to import",
    "import.fisher_stops": "The table goes to Fisher: the distributions of dip and dip direction of the joints already "
                           "there are kept, but stop acting",
    "import.fisher_starts": "The table goes to Fisher: the dispersions of the joints already there start acting",
    "import.too_few": "With what is imported there would be {count} joints: at least three are needed",
    "import.row": "Line {line}: {reason}",
    "import.row_pole": "Pole {line}: {reason}",
    "import.code.orientation_not_numeric": "the orientation is not a number",
    "import.code.quantity_invalid": "the quantity is not a number of 0 or more",
    "import.code.traverse_unknown": "its traverse is not among those of the file",
    "import.code.traverse_not_imported": "the rows of this kind of traverse are not imported",
    "import.code.data_format_unknown": "the data format of its traverse is not known",
    "import.code.orientation_normalized": "the orientation was out of its range and was normalised",
    "import.code.set_id_invalid": "the set is not a whole number from 1: the plane has no set",
    "import.code.set_not_a_name": "the set is not given by a name: the plane has no set",
    "import.code.set_name_ambiguous": "several sets have the name of its set: the plane has no set",
    "import.code.terzaghi_weight_invalid": "the weight of Terzaghi is not a number greater than 0: weighted, its set "
                                           "has no mean plane",
    "import.code.other": "code {code} of OGR-CoreBlock",
    "import.not.extra_columns": "Columns besides those of the orientation, the quantity, the traverse and the set",
    "import.not.filters": "Filters",
    "import.not.borehole_surveys": "Borehole surveys",
    "import.not.oriented_core": "Rows of oriented core",
    "import.not.curved_borehole": "Rows of curved boreholes",
    "import.not.clinorule": "Rows of clinorule",
    "import.not.traverse_type_unknown": "Rows of traverses of a type that is not known",
    "import.not.other_view_states": "View states besides the first",
    "import.not.set_windows": "The windows of the sets",
    "import.not.tools": "Drawing tools",
    "import.not.views": "Views",
    "import.not.report": "The report",
    "import.not.images": "Pictures",
    "import.not.other_files": "Other files of the archive",
    "import.not.set_statistics": "The statistics of the sets: they are calculated here",
    "import.not.user_planes": "User planes",
    "import.not.traverses": "Traverses",
    "import.not.spacing_statistics": "Statistics of spacing",
    "import.not.persistence_statistics": "Statistics of persistence",
    "import.not.other_data": "Other data that are not known",
    "import.not.other": "Something else: {key}",
    # the probabilistic analysis (spec 012): distributions (RF-8, decision 14), settings and calculation
    "distribution.std": "{path}: the standard deviation must be greater than 0",
    "distribution.mean_positive": "{path}: this distribution needs a mean greater than 0, and the value is {mean}",
    "distribution.triangular": "{path}: with these limits the mode of the triangular distribution falls outside them",
    "distribution.beta": "{path}: the standard deviation is too large for a beta distribution between these limits",
    "distribution.empty": "{path}: the distribution has no probability between its limits",
    "distribution.invalid": "{path}: the distribution is not valid ({reason})",
    "distribution.range": "{path}: the limits of the distribution, {low} to {high}, go outside the range of the "
                          "value, {minimum} to {maximum}",
    "distribution.not_acting": "{path}: {reason}",
    "probabilistic.whole": "{path}: must be a whole number from {minimum} to {maximum}",
    "probabilistic.no_variable": "No datum has a distribution: give one at least (Statistics menu)",
    "probabilistic.too_few_for_combinations": "Computing all {count} combinations needs at least {count} samples, "
                                              "one per combination",
    "probabilistic.failed_samples": "{count} samples could not be computed: they count as samples without wedges",
    "probabilistic.wide_fisher": "The Fisher distribution of joint {joint} is very wide (standard deviation "
                                 "{deviation}°): its orientations are nearly random",
    "probabilistic.many_samples": "{count} samples: the calculation may take long and the project file grows large",
    "probabilistic.random_seed": "The seed was taken from the clock: {seed}. Give it as the seed to repeat this "
                                 "calculation",
    "probabilistic.not_computed": "Probabilistic results not computed: Compute (F9) computes them",
    "probabilistic.no_result": "There is no probabilistic result: compute the probabilistic analysis first",
    "probabilistic.deterministic": "The analysis is deterministic: choose Probabilistic in Project Settings",
    "probabilistic.no_sample": "{path}: there is no sample {number}: there are {count}",
    "probabilistic.no_segment": "{path}: there is no segment {number}: there are {count}",
    "probabilistic.no_column": "{path}: there is no input variable «{name}»",
    "probabilistic.no_property": "{path}: there is no {area} property «{key}»",
    "probabilistic.location": "Give one place: segments, or an end wedge",
    "probabilistic.serial": "The calculation could not use several processes ({reason}): it ran in one",
    # spec 012, decision 45 (and spec 013, decision 38): the group of processes
    "processes.memory": "The free memory ({free} GB) allowed {count} of the {asked} processes asked for",
    "processes.lost": "{count} processes of the group were lost ({reason}): their work was done again",
    "processes.alone": "The group of processes could not go on ({reason}): the rest was computed in this process",
    "processes.left_seconds": "Computing in this process only ({reason}): about {seconds} s left",
    "processes.left_minutes": "Computing in this process only ({reason}): about {minutes} min left",
    # spec 012, decision 48 (R01-13, RF-2): the time left while the group computes
    "probabilistic.left_seconds": "About {seconds} s left",
    "probabilistic.left_minutes": "About {minutes} min left",
    # spec 012, correction of 2026-12-12 (decisions 41, 42): the notes of a histogram
    "probabilistic.histogram_range": "The range of the values cannot be divided into intervals: no histogram is drawn",
    "probabilistic.constant_values": "All the values are equal: no distribution is fitted",
    # spec 013: the orientation of the tunnel
    "orientation.whole": "{path}: must be a whole number from {minimum} to {maximum}",
    "orientation.angle": "{path}: must be an angle from {minimum}° to {maximum}°",
    "orientation.empty_range": "{path}: the maximum must be greater than the minimum, {minimum}°",
    "orientation.wide_range": "{path}: the range can span {span}° at most",
    "orientation.no_name": "{path}: a datum of the user needs a name",
    "orientation.name_taken": "{path}: the name «{name}» is already a datum",
    "orientation.shaft_trend": "In a vertical shaft only the trend is swept: the plunge is 90°",
    "orientation.failed_points": "{count} points of the sweep could not be computed: they count as points without "
                                 "wedges",
    "orientation.serial": "The sweep could not use several processes ({reason}): it ran in one",
    "orientation.one_combination": "There are three joints: one combination only",
    "orientation.no_result": "The sweep of orientations has not been computed: compute it in the plot of the axis or "
                             "in the analyzer of orientations",
    "orientation.no_datum": "{path}: there is no datum «{name}»",
    "orientation.unreachable": "In {count} points a wedge cannot reach the design factor of safety with any pressure: "
                               "they have no maximum pressure",
    "orientation.invalid_points": "In {count} points the datum of the user gives no real value (a division by zero, "
                                  "the root of a negative number): they have no value",
    "orientation.not_advised": "With every combination this list is of each combination apart: another combination "
                               "of the same orientation may need more pressure or have a lower factor of safety. The "
                               "plot of the axis with the worst combination gives the orientation that needs least",
    "orientation.cannot_write": "{name} cannot be written: {reason}",
    "expression.empty": "{path}: the expression is empty",
    "expression.syntax": "{path}: the expression is not valid at character {position}: {detail}",
    "expression.name": "{path}: «{name}» is not a datum (character {position})",
    "expression.function": "{path}: «{name}» is not a function of the list (character {position})",
    "expression.not_allowed": "{path}: «{what}» is not allowed in an expression (character {position})",
    "expression.arguments": "{path}: {name} takes {count} arguments",
    # spec 014: the report and the exports
    "export.locked": "{name} cannot be written: another program may have it open. Close it there and export again; "
                     "nothing was lost",
    "export.suffix": "{name}: the file must end in {suffixes}",
    "export.no_wedges": "There are no wedges to export: no valid wedge forms",
    "report.default_fields": "No wedge datum is chosen for the report: the default ones are shown",
    "report.images_by_window": "The images of the views are added by the window when the report is saved",
    "report.image_left_out": "The view «{view}» is left out of the images: {reason}",
    # the API (RF-35)
    "api.no_project": "There is no open project «{project_id}»",
    "api.unsaved": "The project has unsaved changes",
    "api.no_path": "The project has never been saved: give a path",
    "api.nothing_to_undo": "There is nothing to undo",
    "api.nothing_to_redo": "There is nothing to redo",
    "api.no_step": "There is no step {index} in the history",
    "api.unknown_operation": "There is no operation «{name}»",
    # spec 015, RF-3 (decision 7): what a call gives that the operation cannot take, and what it did not expect
    "api.argument_unknown": "{operation} has no argument «{argument}»: it takes {arguments}",
    "api.argument_missing": "{operation} needs the argument «{argument}»",
    "api.internal": "{operation} failed unexpectedly ({kind}): {detail}",
    # spec 015, decision 27: a spreadsheet read
    "sheet.not_xlsx": "The file is not a spreadsheet that can be read ({detail})",
    "sheet.no_sheet": "The spreadsheet has no sheet «{name}»: it has {sheets}",
    # spec 015, RF-17 to RF-23: the automation from a spreadsheet and its log (decisions 23 to 33)
    "automation.unknown_key": "There is no datum «{key}» in the project",
    "automation.no_keys_chosen": "Choose at least one datum that varies",
    "automation.no_key_row": "The sheet has no row of keys: write it from a template of the program",
    "automation.sheet_needs_xlsx": "The results in another sheet need a spreadsheet (.xlsx), not a CSV",
    "automation.no_errors": "No errors found",
    "automation.errors": "Errors found: {count}",
    "automation.empty": "{cell}: empty",
    "automation.not_number": "{cell}: not a number ({text})",
    "automation.out_of_range": "{cell}: out of range: {reason}",
    "automation.no_datum": "{cell}: the project has no datum «{key}»: the column is left out",
    # Revision 01, R01-29 (decisions 53, 54): a value the run would not apply is an error of its cell, and its row is
    # not computed; the datum says what to turn on
    "automation.unused": "{cell}: {title}: the project does not use this datum ({reason}): the row is not computed; "
                         "to use it, {action}",
    "automation.no_datum_value": "{cell}: the project has no datum «{key}»: the row is not computed",
    "automation.no_key": "{cell}: a column without a key: its values are not read",
    "automation.use.length": "tick «Tunnel Length» in «Input Data»",
    "automation.use.seismic": "tick «Seismic Force» in «Input Data»",
    "automation.use.seismic_coefficient": "choose «Sliding direction» or «Trend and plunge» as the direction of "
                                          "«Seismic Force» in «Input Data»",
    "automation.use.seismic_trend_plunge": "choose «Trend and plunge» as the direction of «Seismic Force» in "
                                           "«Input Data»",
    "automation.use.seismic_local": "choose «Local X, Y, Z» as the direction of «Seismic Force» in «Input Data»",
    "automation.use.seismic_north_east_down": "choose «North, East, Down» as the direction of «Seismic Force» in "
                                              "«Input Data»",
    "automation.use.minimum": "tick «Minimum Wedge Size» in «Input Data»",
    "automation.use.joint": "put the joint in the combination in use in «Input Data», or tick «All joint "
                            "combinations»",
    "automation.use.property": "give the property to a joint of the combination in use in «Input Data»",
    "automation.use.property_any": "give the property to a joint in «Input Data»",
    "automation.use.water": "choose «{type}» on the page «Water Pressure» of the property in «Input Data»",
    "automation.use.water_weight": "give a property of the combination in use a water pressure by a water level or "
                                   "by a grid of heads, in «Input Data»",
    "automation.use.continuity": "choose «Persistence» or «Trace Length» on the page «Joint Structure» of the "
                                 "property in «Input Data»",
    "automation.use.stress": "tick «Use stresses in analysis» in «Field Stress»",
    "automation.use.stress_type": "choose «{type}» as the type of field stress in «Field Stress»",
    "automation.use.limit": "tick the limit in «Scale Wedges» («All Wedges»)",
    "automation.use.bolt": "use the property in a bolt pattern or a spot bolt",
    "automation.use.shotcrete": "use the property in a shotcrete layer",
    "automation.use.end_pressure": "tick «Apply a pressure on the ends» in «End Shotcrete and Pressure»",
    "automation.row_skipped": "Row {row}: empty, skipped",
    "automation.no_wedges": "Row {row}: no wedge: {reason}",
    "automation.none": "No combination of joints forms a wedge",
    # spec 015, RF-13 to RF-16: the batch calculation
    "batch.empty": "There is no project in the queue",
    # spec 015, RF-9 to RF-12: the jobs and the window of the MCP server
    "job.unknown": "There is no job «{job_id}»",
    "api.project_needed": "Give the project (project_id): {count} projects are open",
    "bridge.no_window": "The pictures of the views are drawn by the window of OGR InfraBlock: open the program and "
                        "call again",
    "bridge.view_not_shown": "The view «{view}» cannot be shown now: {reason}",
    # spec 015, RF-24 (decision 44): what the MCP server does not write (OGR-CoreBlock C-017, E5)
    "mcp.outside_workdir": "{path} is outside the working folder {workdir}: files are written only inside it",
}

#: the English types a field.type message names
TYPE_NAMES = {dict: "an object", list: "a list", str: "a text", bool: "true or false", int: "a whole number",
              float: "a number"}


#: spec 015, decision 43: the catalogue of the automation of OGR-CoreBlock (C-017), with these templates. It
#: keeps ``MESSAGES`` itself, not a copy, so the dictionary stays the one source of the templates.
CATALOGUE = Messages({})
CATALOGUE.templates = MESSAGES


def said_of(message: Mapping) -> Said:
    """A message the API gave as a dict (``Said.as_dict``) as a message again, to translate it, with the fields that
    are messages themselves (``said``) as messages too and those that are terms (``terms``) as terms (spec 007, RF-22:
    the window translates them; a message written before has none and keeps its words). Spec 015, decision 43: the
    machinery is OGR-CoreBlock's, with this program's catalogue."""

    return _said_of(message, CATALOGUE)


def say(code: str, **fields) -> Said:
    """The message ``code`` of this program with its fields; a code outside the catalogue raises ``KeyError``."""

    return CATALOGUE.say(code, **fields)


class ProjectError(_ProjectError):
    """An error the user must read: carries its :class:`Said` (spec 015, decision 43: OGR-CoreBlock's, so the
    automation of the core lets it go up as it is)."""


class FieldError(ProjectError, _FieldError):
    """A field of a project (in a file or from the API) that is not valid; ``path`` names it
    (``model.settings.analyses.perimeter``)."""

    def __init__(self, code: str, path: str, **fields) -> None:
        _FieldError.__init__(self, say(code, path=path, **fields), path)
