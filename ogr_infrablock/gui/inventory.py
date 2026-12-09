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
    "about": Entry(interface_only="a dialog with the versions; the API has them in the package"),
}
