# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 015, RF-6 to RF-12 (decisions 12, 13, 16, 17): the MCP server, driven through the SDK's client in memory (the
protocol, the schemas and the validation crossed without a process), and its command."""

from __future__ import annotations

import asyncio
import inspect
import json
import logging
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from _reference import QUICK_START_SECTION
from _shared import ROOT

from ogr_coreblock.automation.bridge import Router

from ogr_infrablock.api import catalog
from ogr_infrablock.api.ops import OPERATIONS
from ogr_infrablock.api.program import PROGRAM
from ogr_infrablock.api.workspace import Workspace

OWN_TOOLS = {"server_info", "language_set", "job_get", "job_cancel", "job_list", "view_image"}


def _server(workdir=None, language="en"):
    from ogr_infrablock.mcp_server.server import build_server

    root = logging.getLogger()
    handlers, level = list(root.handlers), root.level
    server = build_server(Router(PROGRAM, Workspace(auto_compute=False), window=False), workdir=workdir,
                          language=language)
    root.handlers[:], root.level = handlers, level  # building a server may configure the log (rule 5)
    return server


def _session(server, script):
    """Run ``script(client)`` (a coroutine function) on a client in memory of ``server``."""

    from mcp import Client

    async def main():
        async with Client(server) as client:
            return await script(client)

    return asyncio.run(main())


async def _call(client, name, arguments=None):
    result = await client.call_tool(name, arguments or {})
    text = result.content[0].text if result.content and hasattr(result.content[0], "text") else ""
    if result.is_error:
        # the SDK writes «Error executing tool <name>: » before the message of the tool
        return {"error": text.split(": ", 1)[1] if text.startswith("Error executing tool") else text}
    try:
        return json.loads(text)
    except ValueError:
        return {"text": text, "content": result.content}


def test_rf8_every_operation_has_its_tool_and_every_parameter_its_description_and_the_units_rf6():
    server = _server()

    async def script(client):
        return (await client.list_tools()).tools

    tools = {t.name: t for t in _session(server, script)}
    assert set(tools) == set(OPERATIONS) | OWN_TOOLS
    for name in OPERATIONS:
        tool = tools[name]
        assert "Values in internal units: kN, kPa, m, kN/m3, degrees." in tool.description, name
        assert "Example: " in tool.description, name
        properties = tool.input_schema.get("properties", {})
        expected = {p.name for p in list(inspect.signature(OPERATIONS[name]).parameters.values())[1:]
                    if p.name not in catalog.HIDDEN and p.kind is not inspect.Parameter.VAR_KEYWORD}
        if name in ("display_set", "probability_display_set"):
            expected |= {"options"}
        if name in ("annotation_add", "annotation_edit"):
            expected |= {"fields"}
        assert set(properties) == expected, (name, set(properties) ^ expected)
        for key, schema in properties.items():
            assert schema.get("description", "").strip() not in ("", f"«{key}»."), (name, key)
        assert "project_id" not in tool.input_schema.get("required", []), name
        read_only = catalog.KINDS[name] == "read"
        assert bool(tool.annotations.read_only_hint) == read_only, name
    assert tools["project_close"].annotations.destructive_hint
    for name in OWN_TOOLS:
        assert tools[name].description


def test_rf8_rf10_rf3_the_tools_work_and_say_where_they_act_and_their_errors_with_field_and_value():
    folder = Path(tempfile.mkdtemp(prefix="ogr-infrablock-mcp-"))
    try:
        server = _server(workdir=folder)

        async def script(client):
            info = await _call(client, "server_info")
            assert info["calls_go_to"] == "server" and info["window"] is None
            assert info["workdir"] == str(folder.resolve())  # RF-10: resolved
            assert info["tools"] == len(OPERATIONS) + len(OWN_TOOLS) and info["open_projects"] == []
            new = await _call(client, "project_new")
            await _call(client, "section_set", {"vertices": [list(v) for v in QUICK_START_SECTION]})
            await _call(client, "input_data_set", {"excavation": {"trend": 45.0}, "joints": {"joints": [
                {"dip": 60.0, "dip_direction": d, "property": "p1"} for d in (30.0, 150.0, 270.0)]}})
            floor = await _call(client, "wedge_get", {"number": 1})
            assert floor["wedge"]["fs"] == "inf"  # JSON has no infinity: an infinitely stable wedge
            refused = await _call(client, "joint_orientation_set", {"number": 1, "dip": 95.0, "dip_direction": 30.0})
            assert refused["error"].startswith("[field.between] joints.joints[0].dip: must be from 0 to 90")
            assert refused["error"].endswith("; field: joints.joints[0].dip")
            saved = await _call(client, "project_save", {"path": "tunnel.ogrib"})
            assert Path(saved["path"]) == folder.resolve() / "tunnel.ogrib"  # RF-10: the working folder resolved
            assert (folder / "tunnel.ogrib").is_file()
            await _call(client, "project_new")
            both = await _call(client, "wedges_get")
            assert both["error"].startswith("[api.project_needed]")
            await _call(client, "language_set", {"language": "es"})
            spanish = await _call(client, "joint_orientation_set", {"project_id": new["project_id"], "number": 1,
                                                                    "dip": 95.0, "dip_direction": 30.0})
            assert "debe estar entre 0 y 90" in spanish["error"] or "de 0 a 90" in spanish["error"], spanish
            picture = await _call(client, "view_image", {"view": "section"})
            assert picture["error"].startswith("[bridge.no_window] Las imágenes de las vistas las dibuja la ventana")
            guide = await client.read_resource("ogr-infrablock://guide")
            assert "Units" in guide.contents[0].text
            undo = await _call(client, "undo", {"project_id": new["project_id"]})
            assert undo["redo"] == "Datos de entrada" or undo["redo"] == "Input data"
            return True

        assert _session(server, script)
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def test_rf11_a_long_calculation_is_a_job_with_its_state_progress_and_a_cancel_that_stops():
    server = _server()
    server.state.jobs.wait_seconds = 0.0  # every long call answers its job at once

    async def script(client):
        new = await _call(client, "project_new")
        pid = new["project_id"]
        started = await _call(client, "compute", {"project_id": pid, "everything": True})
        assert started["state"] == "running" and started["job_id"] == "j1"
        for _ in range(200):
            state = await _call(client, "job_get", {"job_id": "j1"})
            if state["state"] != "running":
                break
            time.sleep(0.02)
        assert state["state"] == "done" and state["result"]["results"]["wedges"]["state"] == "current"
        # a probabilistic analysis of many samples, cancelled: it stops and the results stay as they were
        await _call(client, "settings_set", {"project_id": pid, "analyses": {"probabilistic": True}})
        await _call(client, "joints_set", {"project_id": pid, "properties": [
            {"key": "p1", "name": "Joint Property 1", "parameters": {"mohr_coulomb": [100.0, 35.0, 0.0]},
             "distributions": {"friction_angle": {"kind": "normal", "std": 5.0, "relative_minimum": 15.0,
                                                  "relative_maximum": 15.0}}}]})
        await _call(client, "probabilistic_set", {"project_id": pid, "samples": 100000})
        long = await _call(client, "compute", {"project_id": pid, "workers": 1})
        cancelled = await _call(client, "job_cancel", {"job_id": long["job_id"]})
        assert cancelled["state"] == "cancelled", cancelled
        listed = await _call(client, "job_list")
        assert [j["state"] for j in listed["jobs"]] == ["done", "cancelled"]
        summary = await _call(client, "project_summary", {"project_id": pid})
        assert summary["results"]["probabilistic"]["state"] == "missing"
        missing = await _call(client, "job_get", {"job_id": "j9"})
        assert missing["error"].startswith("[job.unknown]")
        return True

    assert _session(server, script)


def test_decision12_the_command_says_its_version_and_without_the_sdk_how_to_install_it():
    env = {**os.environ, "PYTHONPATH": str(ROOT)}
    done = subprocess.run([sys.executable, "-m", "ogr_infrablock.mcp_server", "--version"], capture_output=True,
                          text=True, timeout=60, env=env)
    assert done.returncode == 0 and done.stdout == "" and done.stderr.startswith("ogr-infrablock-mcp ")
    bad = subprocess.run([sys.executable, "-m", "ogr_infrablock.mcp_server", "--workdir", str(ROOT / "nowhere")],
                         capture_output=True, text=True, timeout=60, env=env)
    assert bad.returncode == 2 and "is not a folder" in bad.stderr and bad.stdout == ""
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert 'ogr-infrablock-mcp = "ogr_infrablock.mcp_server.cli:main"' in pyproject


def test_rf9_rf12_with_a_window_the_tools_act_on_it_and_a_view_comes_as_a_picture():
    import dataclasses

    from ogr_coreblock.automation.bridge import BridgeServer

    from ogr_infrablock.api.ops import call
    from ogr_infrablock.mcp_server.server import build_server

    window_projects = Workspace(auto_compute=False)

    def handler(request):
        if request.get("op") == "view_image":
            return {"png": b"\x89PNG\r\n\x1a\nfake", "width": 3, "height": 2, "project_id": "p1", "view": "section"}
        return call(window_projects, request["op"], **request["kwargs"])

    channel = BridgeServer(dataclasses.replace(PROGRAM, version="9.9"), handler)
    channel.start()
    try:
        root = logging.getLogger()
        handlers, level = list(root.handlers), root.level
        server = build_server(workdir=None)  # it finds the window by itself
        root.handlers[:], root.level = handlers, level

        async def script(client):
            info = await _call(client, "server_info")
            assert info["calls_go_to"] == "window" and info["window"]["version"] == "9.9"
            new = await _call(client, "project_new")
            assert new["project_id"] in window_projects.documents
            result = await client.call_tool("view_image", {"view": "section"})
            assert not result.is_error and result.content[0].type == "image"
            assert result.content[0].mime_type == "image/png"
            return True

        assert _session(server, script)
    finally:
        channel.close()
