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
    "preferences": Entry(interface_only="the language and the theme belong to the user, not to a project"),
    "exit": Entry(("project_close",)),
    "undo": Entry(("undo",)),
    "redo": Entry(("redo",)),
    "history": Entry(("history", "history_go_to")),
    "find_command": Entry(interface_only="finds and runs the window's own commands: what each does is its own entry"),
    "show_toolbar": Entry(interface_only="shows or hides a part of the window"),
    "show_status_bar": Entry(interface_only="shows or hides a part of the window"),
    "compute": Entry(("compute",)),
    "auto_compute": Entry(interface_only="a preference of the user: each operation of the API takes «compute»"),
    "project_settings": Entry(("settings_get", "settings_set")),
    "about": Entry(interface_only="a dialog with the versions; the API has them in the package"),
}
