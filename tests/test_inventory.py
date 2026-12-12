# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001, RF-35: what the window does, the API does.

Every action of the window is in the inventory, with the operations of the API it uses or the reason
it belongs to the interface only; and the same edit made by the window and by the API leaves the same
document."""

from __future__ import annotations

from _fakes import END, PERIMETER, analyses
from _gui import program

from ogr_infrablock.api.ops import OPERATIONS, call
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.core.project.fingerprint import document_fingerprint
from ogr_infrablock.gui.actions import ACTION_KEYS
from ogr_infrablock.gui.inventory import INVENTORY


def test_every_action_is_in_the_inventory_and_nothing_else():
    assert sorted(INVENTORY) == sorted(ACTION_KEYS)


def test_every_operation_named_exists_and_every_reason_is_said():
    for key, entry in INVENTORY.items():
        assert bool(entry.operations) != bool(entry.interface_only.strip()), key
        for name in entry.operations:
            assert name in OPERATIONS, f"{key}: no operation «{name}»"


def test_every_operation_is_used_by_some_action_or_is_for_agents():
    used = {name for entry in INVENTORY.values() for name in entry.operations}
    # validating a file without opening it, the summary, reading the section and checking vertices
    # without a project (spec 002) are for the API and the MCP server: the window has the document
    # spec 004: joints_set is for agents (the window puts its joints with input_data_set, in one step with the
    # rest of «Input Data»); excavation_set is the panel of the axis's (spec 003), which is not an action;
    # spec 005: wedge_get, one wedge by its number, is for agents (the window shows them all); spec 006:
    # boundaries_get too (the window reads the document); spec 007: water_grid_get too, and reading and exporting a
    # grid as a file in internal units (the dialog of the grid reads and writes its table in the units of the
    # project, as the table of coordinates does); spec 008: the stresses at points (the views of spec 011 draw those on
    # the faces of a wedge: «contours»); spec 011: views_get (the window reads the document); spec 013: «Go to
    # Minimum/Maximum» of the plot of the axis put the axis with excavation_set, so it is an action's now; spec 015:
    # the list of the open projects (the window has its menu «Window»)
    assert set(OPERATIONS) - used == {"project_validate", "project_summary", "project_list", "section_get", "section_check",
                                      "joints_set", "wedge_get", "boundaries_get",
                                      "water_grid_get", "water_grid_read", "water_grid_export", "stress_at",
                                      "views_get"}


def test_the_same_edit_by_the_window_and_by_the_api_leaves_the_same_document():
    with analyses(PERIMETER, END):
        with program() as app:
            window = app.new_project()
            window.apply_settings({"units": "imperial_ksf", "analyses": {"perimeter": True, "end": False}})
            by_window = window.document
            workspace = Workspace()
            pid = call(workspace, "project_new")["project_id"]
            call(workspace, "settings_set", project_id=pid, units="imperial_ksf",
                 analyses={"perimeter": True, "end": False})
            by_api = workspace.get(pid)
            assert document_fingerprint(by_window.project) == document_fingerprint(by_api.project)
            assert by_window.history.steps() == by_api.history.steps() == ["Project settings"]
            assert by_window.states() == by_api.states()


def test_a_section_drawn_by_the_window_and_put_by_the_api_leave_the_same_document():
    # spec 002, RF-36
    vertices = [(0.0, 0.0), (6.0, 0.0), (6.0, 4.0), (3.0, 6.0), (0.0, 4.0)]
    with program() as app:
        window = app.new_project()
        window.actions_by_key["add_section"].trigger()
        for x, y in vertices:
            window.view.picked.emit(x, y)
        window.actions_by_key["draw_close"].trigger()
        window.actions_by_key["section_template"].trigger()
        window.template_dialog.accept()
        by_window = window.document
        workspace = Workspace()
        pid = call(workspace, "project_new")["project_id"]
        call(workspace, "section_set", project_id=pid, vertices=[list(p) for p in vertices])
        call(workspace, "section_template", project_id=pid, kind="circular")
        by_api = workspace.get(pid)
        assert by_window.history.steps() == by_api.history.steps() == ["Add section", "Section template"]
        for step in (2, 1):
            by_window.history.go_to(step)
            by_api.history.go_to(step)
            assert document_fingerprint(by_window.project) == document_fingerprint(by_api.project)
