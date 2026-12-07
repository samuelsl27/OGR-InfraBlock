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
    # validating a file without opening it and the summary are for the API and the MCP server
    assert set(OPERATIONS) - used == {"project_validate", "project_summary"}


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
