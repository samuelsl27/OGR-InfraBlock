# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 015, RF-4 and the non-functional requirement of validation: the Tutorial 01 gives the same wedges through the
API, the window, the MCP server and the batch."""

from __future__ import annotations

import asyncio
import json
import logging
from pathlib import Path

from _gui import folder, program
from _wedge_projects import quick_start
from _xlsx_reader import read as read_xlsx

from ogr_coreblock.automation.bridge import Router

from ogr_infrablock.api.ops import call
from ogr_infrablock.api.program import PROGRAM
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.core.project import fileformat
from ogr_infrablock.core.project.compute import versions


def _mcp_wedges(path: Path) -> dict:
    from mcp import Client

    from ogr_infrablock.mcp_server.server import build_server

    root = logging.getLogger()
    handlers, level = list(root.handlers), root.level
    server = build_server(Router(PROGRAM, Workspace(auto_compute=False), window=False))
    root.handlers[:], root.level = handlers, level

    async def main():
        async with Client(server) as client:
            await client.call_tool("project_open", {"path": str(path)})
            result = await client.call_tool("wedges_get", {})
            return json.loads(result.content[0].text)

    return asyncio.run(main())


def test_rf4_rnf_the_tutorial_01_gives_the_same_wedges_by_the_api_the_window_the_mcp_server_and_the_batch():
    from ogr_coreblock.automation.mcp.server import json_safe

    with folder() as where:
        path = where / "quick start.ogrib"
        fileformat.write_file(path, fileformat.to_bytes(quick_start(), {}, *versions()))
        workspace = Workspace(auto_compute=False)
        pid = call(workspace, "project_open", path=str(path))["project_id"]
        by_api = call(workspace, "wedges_get", project_id=pid)["wedges"]
        assert [w["number"] for w in by_api["wedges"] if w["valid"]] == [1, 3, 6, 8, 9, 10]
        with program() as app:
            window = app.open_paths([path])[0]
            window.recompute()
            by_window = window.document.results["wedges"].data
        assert by_window == by_api
        by_mcp = _mcp_wedges(path)["wedges"]
        assert by_mcp == json.loads(json.dumps(json_safe(by_api)))
        done = call(Workspace(), "batch_run", paths=[str(path)])
        by_batch = read_xlsx(Path(done["projects"][0]["workbook"]))
        call(workspace, "workbook_export", project_id=pid, path=str(where / "by api.xlsx"))
        by_export = read_xlsx(where / "by api.xlsx")
        assert by_batch == by_export and "Roof (8)" in by_batch
