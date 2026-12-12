# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The operations of the API, one module per area (spec 001, RF-35).

Every operation takes the workspace first and named arguments, and returns a dict that a person or
an agent can read (English messages, internal units, the unit system named). :data:`OPERATIONS` is
their table: the window uses them (its inventory says which one each action uses) and the MCP server
of spec 015 exposes them.
"""

from __future__ import annotations

import inspect
from typing import Callable

from ogr_infrablock.api.ops.automation import automation_run, automation_template, automation_variables
from ogr_infrablock.api.ops.batch import batch_run
from ogr_infrablock.api.ops.boundaries import (
    boundaries_get,
    end_planes_set,
    ground_plane_set,
    surface_check,
    surface_delete,
    surface_move,
    surface_set,
)
from ogr_infrablock.api.ops.compute import compute
from ogr_infrablock.api.ops.dxf import dxf_export, dxf_import, dxf_read
from ogr_infrablock.api.ops.excavation import excavation_get, excavation_set
from ogr_infrablock.api.ops.exports import dxf3d_export, exchange_export, wedges_export, workbook_export
from ogr_infrablock.api.ops.history import history, history_go_to, redo, undo
from ogr_infrablock.api.ops.input_data import input_data_set
from ogr_infrablock.api.ops.joints import (
    joint_orientation_set,
    joints_combination,
    joints_get,
    joints_import,
    joints_import_read,
    joints_set,
)
from ogr_infrablock.api.ops.orientation import (
    orientation_compute,
    orientation_critical,
    orientation_export,
    orientation_get,
    orientation_plot,
    orientation_set,
    orientation_use,
    user_data_check,
)
from ogr_infrablock.api.ops.probabilistic import (
    probabilistic_export,
    probabilistic_get,
    probabilistic_model,
    probabilistic_nearest,
    probabilistic_sample,
    probabilistic_scatter,
    probabilistic_set,
    probabilistic_values,
    probability_view,
)
from ogr_infrablock.api.ops.project import (
    project_close,
    project_list,
    project_new,
    project_open,
    project_save,
    project_summary,
    project_validate,
)
from ogr_infrablock.api.ops.report import report_generate, report_get, report_set
from ogr_infrablock.api.ops.section import (
    section_add_vertex,
    section_check,
    section_cleanup,
    section_delete,
    section_delete_vertices,
    section_get,
    section_move_vertices,
    section_set,
    section_simplify,
    section_template,
)
from ogr_infrablock.api.ops.scaling import filter_get, filter_set, scaling_get, scaling_maximize, scaling_set
from ogr_infrablock.api.ops.settings import settings_get, settings_set
from ogr_infrablock.api.ops.stress import stress_at, stress_get, stress_set, wedge_stress_get
from ogr_infrablock.api.ops.support import (
    end_support_set,
    support_add,
    support_bolts,
    support_delete,
    support_edit,
    support_get,
    support_properties_set,
)
from ogr_infrablock.api.ops.views import (
    annotation_add,
    annotation_delete,
    annotation_edit,
    annotations_shown,
    display_set,
    probability_display_set,
    views_get,
)
from ogr_infrablock.api.ops.water import (
    water_grid_export,
    water_grid_get,
    water_grid_read,
    water_grid_set,
    wedge_water_get,
)
from ogr_infrablock.api.ops.wedges import combinations_compute, wedge_get, wedges_get
from ogr_infrablock.api.workspace import ApiError
from ogr_infrablock.core.messages import ProjectError, say
from ogr_infrablock.core.project.compute import CalculationCancelled

OPERATIONS: dict[str, Callable] = {
    "project_new": project_new,
    "project_open": project_open,
    "project_save": project_save,
    "project_close": project_close,
    "project_list": project_list,
    "project_validate": project_validate,
    "project_summary": project_summary,
    "settings_get": settings_get,
    "settings_set": settings_set,
    "compute": compute,
    "history": history,
    "history_go_to": history_go_to,
    "undo": undo,
    "redo": redo,
    # spec 002: the section of the excavation
    "section_get": section_get,
    "section_set": section_set,
    "section_template": section_template,
    "section_delete": section_delete,
    "section_check": section_check,
    "section_add_vertex": section_add_vertex,
    "section_move_vertices": section_move_vertices,
    "section_delete_vertices": section_delete_vertices,
    "section_simplify": section_simplify,
    "section_cleanup": section_cleanup,
    "dxf_read": dxf_read,
    "dxf_import": dxf_import,
    "dxf_export": dxf_export,
    # spec 003: the axis and the data of the excavation (its settings go with «settings_set»)
    "excavation_get": excavation_get,
    "excavation_set": excavation_set,
    # spec 004: the joints, the combination and the joint properties; «Input Data» in one step
    "joints_get": joints_get,
    "joints_set": joints_set,
    "joints_combination": joints_combination,
    "joints_import_read": joints_import_read,
    "joints_import": joints_import,
    "input_data_set": input_data_set,
    # spec 011: a joint moved on the stereonet
    "joint_orientation_set": joint_orientation_set,
    # spec 005: the wedges and the combination analyzer
    "wedges_get": wedges_get,
    "wedge_get": wedge_get,
    "combinations_compute": combinations_compute,
    # spec 006: the surfaces and planes that bound the wedges (their DXF goes with «dxf_import», «dxf_export»)
    "boundaries_get": boundaries_get,
    "surface_check": surface_check,
    "surface_set": surface_set,
    "surface_move": surface_move,
    "surface_delete": surface_delete,
    "end_planes_set": end_planes_set,
    "ground_plane_set": ground_plane_set,
    # spec 007: the grid of water pressures (the water of each joint property goes with «joints_set»)
    "water_grid_get": water_grid_get,
    "water_grid_set": water_grid_set,
    "water_grid_read": water_grid_read,
    "water_grid_export": water_grid_export,
    # spec 008: the field stress, the stresses at points of the section and on the joint faces of a wedge
    "stress_get": stress_get,
    "stress_set": stress_set,
    "stress_at": stress_at,
    "wedge_stress_get": wedge_stress_get,
    # spec 009: the support, its properties and the bolts that act
    "support_get": support_get,
    "support_properties_set": support_properties_set,
    "support_add": support_add,
    "support_edit": support_edit,
    "support_delete": support_delete,
    "end_support_set": end_support_set,
    "support_bolts": support_bolts,
    # spec 010: the limits of the scaling of the wedges and the filters (the continuity goes with «joints_set»)
    "scaling_get": scaling_get,
    "scaling_set": scaling_set,
    "scaling_maximize": scaling_maximize,
    "filter_get": filter_get,
    "filter_set": filter_set,
    # spec 011: the display options and the annotations; the water pressure on the joint faces of a wedge
    "views_get": views_get,
    "display_set": display_set,
    "annotation_add": annotation_add,
    "annotation_edit": annotation_edit,
    "annotation_delete": annotation_delete,
    "annotations_shown": annotations_shown,
    "wedge_water_get": wedge_water_get,
    # spec 012: the probabilistic analysis (the distributions of the joints go with «joints_set»)
    "probabilistic_get": probabilistic_get,
    "probabilistic_set": probabilistic_set,
    "probability_view": probability_view,
    "probabilistic_values": probabilistic_values,
    "probabilistic_scatter": probabilistic_scatter,
    "probabilistic_nearest": probabilistic_nearest,
    "probabilistic_sample": probabilistic_sample,
    "probabilistic_model": probabilistic_model,
    "probabilistic_export": probabilistic_export,
    "probability_display_set": probability_display_set,
    # spec 013: the orientation of the tunnel (the sweep is computed only by «orientation_compute»)
    "orientation_get": orientation_get,
    "orientation_set": orientation_set,
    "orientation_compute": orientation_compute,
    "user_data_check": user_data_check,
    "orientation_plot": orientation_plot,
    "orientation_critical": orientation_critical,
    "orientation_use": orientation_use,
    "orientation_export": orientation_export,
    # spec 014: the report and the exports (the summary of the project goes with «settings_set»)
    "report_get": report_get,
    "report_set": report_set,
    "report_generate": report_generate,
    "wedges_export": wedges_export,
    "workbook_export": workbook_export,
    "dxf3d_export": dxf3d_export,
    "exchange_export": exchange_export,
    # spec 015: the automation from a spreadsheet and the batch calculation
    "automation_variables": automation_variables,
    "automation_template": automation_template,
    "automation_run": automation_run,
    "batch_run": batch_run,
}


def _check_arguments(name: str, operation: Callable, arguments: dict) -> None:
    """Spec 015, RF-3 (decision 7): an argument the operation does not take, or one it needs and was not given, is
    said by its name before the operation runs."""

    every = list(inspect.signature(operation).parameters.values())[1:]
    variable = (inspect.Parameter.VAR_KEYWORD, inspect.Parameter.VAR_POSITIONAL)
    parameters = [p for p in every if p.kind not in variable]
    names = [p.name for p in parameters]
    open_ended = any(p.kind is inspect.Parameter.VAR_KEYWORD for p in every)  # «display_set(**options)»
    for argument in arguments:
        if argument not in names and not open_ended:
            raise ApiError(say("api.argument_unknown", operation=name, argument=argument,
                               arguments=", ".join(names) or "—"))
    for p in parameters:
        if p.default is inspect.Parameter.empty and p.name not in arguments:
            raise ApiError(say("api.argument_missing", operation=name, argument=p.name))


def call(workspace, name: str, **arguments):
    """Run the operation ``name``: what the MCP server and the window's inventory go through.

    Spec 015, RF-3 (decision 7): never an unhandled exception. A wrong argument is said by its name; an error of the
    project (a value refused by its path, a file that cannot be read…) goes up as it is; anything else becomes
    ``api.internal`` with its type. A cancelled calculation goes up as it is: the caller asked for it."""

    try:
        operation = OPERATIONS[name]
    except KeyError:
        raise ApiError(say("api.unknown_operation", name=name)) from None
    _check_arguments(name, operation, arguments)
    try:
        return operation(workspace, **arguments)
    except (ProjectError, CalculationCancelled):
        raise
    except Exception as error:  # noqa: BLE001  (decision 7: said with its type, never unhandled)
        raise ApiError(say("api.internal", operation=name, kind=type(error).__name__, detail=str(error))) from error
