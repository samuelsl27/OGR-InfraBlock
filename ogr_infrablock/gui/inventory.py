# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What each action of the window does through the API (spec 001, RF-35; plan, «La API es un
espacio de trabajo…»).

Everything the window does to a project, the API does: the window calls these operations instead of
editing the model itself, and the MCP server of spec 015 exposes them. An action that touches no
project says why it belongs to the interface only. A test checks that every action is here, that
every operation named exists and that no reason is empty.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Entry:
    """``operations``: the operations of the API the action uses (``api.ops.OPERATIONS``), or none
    and ``interface_only`` saying why."""

    operations: tuple[str, ...] = ()
    interface_only: str = ""


INVENTORY: dict[str, Entry] = {
    "new": Entry(("project_new",)),
    "open": Entry(("project_open",)),
    "open_location": Entry(interface_only="shows the folder of the file in the system's file explorer"),
    "save": Entry(("project_save",)),
    "save_as": Entry(("project_save",)),
    "close": Entry(("project_close",)),
    "import_dxf": Entry(("dxf_read", "dxf_import", "surface_check")),
    "export_dxf": Entry(("dxf_export",)),
    "preferences": Entry(interface_only="the language and the theme belong to the user, not to a project"),
    "exit": Entry(("project_close",)),
    "undo": Entry(("undo",)),
    "redo": Entry(("redo",)),
    "history": Entry(("history", "history_go_to")),
    "find_command": Entry(interface_only="finds and runs the window's own commands: what each does is its own entry"),
    "zoom_all": Entry(interface_only="moves the view, not the project"),
    "view_limits": Entry(interface_only="moves the view, not the project"),
    "grid": Entry(interface_only="the grid is a preference of the user, not of a project"),
    "grid_options": Entry(interface_only="the grid is a preference of the user, not of a project"),
    "snap": Entry(interface_only="helps to place a point with the mouse; the API takes coordinates"),
    "ortho": Entry(interface_only="helps to place a point with the mouse; the API takes coordinates"),
    "osnap": Entry(interface_only="helps to place a point with the mouse; the API takes coordinates"),
    "show_toolbar": Entry(interface_only="shows or hides a part of the window"),
    "show_status_bar": Entry(interface_only="shows or hides a part of the window"),
    "show_axis_panel": Entry(interface_only="shows or hides a part of the window; the panel edits with excavation_set"),
    "show_wedges_panel": Entry(interface_only="shows or hides a part of the window; wedges_get gives what it shows"),
    "filter_wedge_info": Entry(interface_only="the data shown of each wedge are a preference of the user"),
    "water_grid_values": Entry(interface_only="the values written in the view are a preference of the user; "
                                              "water_grid_get gives them"),
    "water_grid": Entry(("water_grid_set",)),
    "field_stress": Entry(("stress_get", "stress_set")),
    # spec 010: the scaling of the wedges and the filters
    "scale_wedges": Entry(("scaling_get", "scaling_set", "scaling_maximize")),
    "failure_mode_filter": Entry(("filter_get", "filter_set")),
    # spec 009: the support
    "opening_section_view": Entry(interface_only="changes what the view shows, not the project"),
    # spec 011: the views
    "stereonet_view": Entry(("joint_orientation_set",)),
    "wedge_view_3d": Entry(interface_only="changes what the view shows; wedges_get gives the faces it draws"),
    "multi_perspective": Entry(interface_only="changes what the view shows; wedges_get gives the faces it draws"),
    "end_wedges_view": Entry(interface_only="changes what the view shows; wedges_get gives the faces it draws"),
    "front_perspective": Entry(interface_only="changes what the view shows; wedges_get gives the faces it draws"),
    "show_view_panel": Entry(interface_only="shows or hides a part of the window"),
    "previous_view": Entry(interface_only="moves the view, not the project"),
    "four_views": Entry(interface_only="changes what the view shows, not the project"),
    "view_perspective": Entry(interface_only="moves the view, not the project"),
    "view_plan": Entry(interface_only="moves the view, not the project"),
    "view_front": Entry(interface_only="moves the view, not the project"),
    "view_side": Entry(interface_only="moves the view, not the project"),
    "reset_rotation": Entry(interface_only="moves the view, not the project"),
    "north_up": Entry(interface_only="moves the view, not the project"),
    "reset_translation": Entry(interface_only="moves the wedges drawn, not the project"),
    "show_all_wedges": Entry(interface_only="changes what the view shows, not the project"),
    "animation": Entry(interface_only="moves the wedges drawn and the view, not the project"),
    "length_angles": Entry(interface_only="measures what is drawn; wedges_get gives the faces measured"),
    "contour_options": Entry(("wedge_stress_get", "wedge_water_get")),
    "display_options": Entry(("display_set",)),
    "grayscale": Entry(("display_set",)),
    "data_tips_max": Entry(interface_only="how much a data tip says is a preference of the user"),
    "data_tips_min": Entry(interface_only="how much a data tip says is a preference of the user"),
    "data_tips_none": Entry(interface_only="how much a data tip says is a preference of the user"),
    "perimeter_designer": Entry(interface_only="changes what the view shows; wedges_get gives the wedges it draws"),
    "end_designer": Entry(interface_only="changes what the view shows; wedges_get gives the wedges it draws"),
    "end_near": Entry(interface_only="changes what the view shows, not the project"),
    "end_far": Entry(interface_only="changes what the view shows, not the project"),
    "end_both": Entry(interface_only="changes what the view shows, not the project"),
    "bolts_crossing": Entry(interface_only="the bolts drawn are a preference of the user; support_bolts gives them"),
    "bolts_all": Entry(interface_only="the bolts drawn are a preference of the user; support_bolts gives them"),
    "bolts_none": Entry(interface_only="the bolts drawn are a preference of the user; support_bolts gives them"),
    "bolt_properties": Entry(("support_get", "support_properties_set")),
    "shotcrete_properties": Entry(("support_get", "support_properties_set")),
    "add_bolt_pattern": Entry(("support_add",)),
    "add_spot_bolt": Entry(("support_add",)),
    "add_shotcrete_layer": Entry(("support_add",)),
    "add_pressure": Entry(("support_add",)),
    "add_end_bolt_pattern": Entry(("support_add",)),
    "add_end_spot_bolt": Entry(("support_add",)),
    "end_shotcrete_pressure": Entry(("end_support_set",)),
    "edit_support": Entry(("support_edit",)),
    "delete_support": Entry(("support_delete",)),
    "reverse_direction": Entry(interface_only="an option of a command, before anything reaches the project"),
    "bolt_info": Entry(("support_bolts",)),
    "filter_bolt_info": Entry(interface_only="the columns shown are a preference of the user"),
    "wedge_info": Entry(("wedges_get",)),
    "compute": Entry(("compute",)),
    "auto_compute": Entry(interface_only="a preference of the user: each operation of the API takes «compute»"),
    "project_settings": Entry(("settings_get", "settings_set")),
    "input_data": Entry(("excavation_get", "joints_get", "input_data_set")),
    "add_section": Entry(("section_set",)),
    "section_template": Entry(("section_template",)),
    "delete_section": Entry(("section_delete",)),
    "draw_undo": Entry(interface_only="an option of a drawing command, before anything reaches the project"),
    "draw_close": Entry(("section_set", "surface_set")),
    "draw_table": Entry(("section_set", "surface_set")),
    "draw_circle": Entry(("section_set", "surface_set")),
    "draw_arc": Entry(interface_only="an option of a drawing command: the arc becomes vertices of the section drawn"),
    "add_vertices": Entry(("section_add_vertex",)),
    "move_vertices": Entry(("section_move_vertices",)),
    "delete_vertices": Entry(("section_delete_vertices",)),
    "simplify": Entry(("section_simplify",)),
    "cleanup": Entry(("section_cleanup",)),
    "add_ground_surface": Entry(("surface_set",)),
    "edit_ground_surface": Entry(("surface_set",)),
    "move_ground_surface": Entry(("surface_move",)),
    "delete_ground_surface": Entry(("surface_delete",)),
    "add_truncation_surface": Entry(("surface_set",)),
    "edit_truncation_surface": Entry(("surface_set",)),
    "move_truncation_surface": Entry(("surface_move",)),
    "delete_truncation_surface": Entry(("surface_delete",)),
    "end_truncation_planes": Entry(("end_planes_set",)),
    "end_ground_plane": Entry(("ground_plane_set",)),
    "finish_command": Entry(interface_only="ends a drawing command; each of its edits was its own step"),
    "cancel_command": Entry(interface_only="stops a drawing command; what it put in the project is undone with Undo"),
    "joint_orientations": Entry(("excavation_get", "joints_get", "input_data_set")),
    "joint_properties": Entry(("excavation_get", "joints_get", "input_data_set")),
    "import_joints": Entry(("joints_import_read", "joints_import")),
    "previous_combination": Entry(("joints_combination",)),
    "next_combination": Entry(("joints_combination",)),
    "combination_analyzer": Entry(("combinations_compute", "joints_combination")),
    # spec 011: the annotations
    **{key: Entry(("annotation_add",)) for key in ("tool_text", "tool_line", "tool_arrow", "tool_pencil",
                                                   "tool_polyline", "tool_polygon", "tool_rectangle", "tool_circle",
                                                   "tool_image", "tool_dimension_length", "tool_dimension_x",
                                                   "tool_dimension_y", "tool_dimension_angle", "tool_axes",
                                                   "copy_annotation")},
    "format_annotation": Entry(("annotation_edit",)),
    "hide_annotation": Entry(("annotation_edit",)),
    "relink_image": Entry(("annotation_edit",)),
    "delete_annotation": Entry(("annotation_delete",)),
    "show_all_annotations": Entry(("annotations_shown",)),
    "hide_all_annotations": Entry(("annotations_shown",)),
    "export_image": Entry(interface_only="a picture of what the window shows; wedges_get and views_get give the data"),
    "copy_view": Entry(interface_only="a picture of what the window shows; wedges_get and views_get give the data"),
    "new_view_window": Entry(interface_only="another window showing the same project; it changes nothing"),
    "move_spot_bolts": Entry(("support_edit",)),
    "about": Entry(interface_only="a dialog with the versions; the API has them in the package"),
}
