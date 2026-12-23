# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 015, change of 2026-12-14 (decisions 41 to 52; RF-24 to RF-27): the automation of OGR-CoreBlock (C-017) with
this program's messages, catalogue, tools and window."""

from __future__ import annotations

from ogr_coreblock.automation.messages import check_messages

from ogr_infrablock.core.messages import CATALOGUE, MESSAGES, FieldError, ProjectError, say


def test_decision43_the_catalogue_has_every_code_the_core_says_with_the_fields_it_gives():
    assert check_messages(CATALOGUE) == []
    assert CATALOGUE.templates is MESSAGES  # one source of the templates
    # our errors are the core's, so its automation lets them go up as they are
    from ogr_coreblock.automation import messages as core

    error = FieldError("field.between", "excavation.trend", minimum=0, maximum=360)
    assert isinstance(error, ProjectError) and isinstance(error, core.FieldError)
    assert isinstance(error, core.ProjectError)
    assert error.path == "excavation.trend" and error.said.english == "excavation.trend: must be from 0 to 360"
    assert say("mcp.outside_workdir", path="a", workdir="b").english == \
        "a is outside the working folder b: files are written only inside it"


def test_decision44_46_the_program_lacks_nothing_and_every_path_is_read_or_written():
    import inspect

    from ogr_coreblock.automation.program import program_problems

    from ogr_infrablock.api import catalog
    from ogr_infrablock.api.ops import OPERATIONS
    from ogr_infrablock.api.program import PROGRAM

    assert program_problems(PROGRAM) == []
    assert PROGRAM.operations is OPERATIONS and PROGRAM.catalog is catalog.CATALOG
    # every parameter that names a file or a folder is declared, read or written, and none is both
    path_like = ("path", "paths", "sheet", "summary_path", "results_folder")
    for name, operation in OPERATIONS.items():
        named = [p for p in inspect.signature(operation).parameters if p in path_like]
        read, written = catalog.READ_PATHS.get(name, ()), catalog.WRITE_PATHS.get(name, ())
        assert sorted(named) == sorted((*read, *written)), (name, named, read, written)
        assert not set(read) & set(written), name
    # decision 44: an operation of kind «file» declares what it writes, and reads no path that it might write
    for name, kind in catalog.KINDS.items():
        if kind == "file":
            assert name in catalog.WRITE_PATHS and name not in catalog.READ_PATHS, name
    assert catalog.WRITE_PATHS["batch_run"] == ("paths", "summary_path")  # it writes next to each project
    assert catalog.WRITE_PATHS["automation_run"] == ("sheet", "results_folder")  # next to the sheet by default
    assert catalog.READ_PATHS["project_open"] == ("path",) and catalog.WRITES_ORIGIN == ("project_save",)


# ------------------------------------------------------------ the MCP server (RF-24, RF-25, decision 47)


def test_rf24_the_mcp_server_reads_anywhere_and_writes_only_inside_its_working_folder():
    import shutil
    import tempfile
    from pathlib import Path

    from test_mcp_server import _call, _server, _session

    top = Path(tempfile.mkdtemp(prefix="ogr-infrablock-rf24-")).resolve()
    work, outside = top / "work", top / "outside"
    work.mkdir()
    outside.mkdir()
    try:
        server = _server(workdir=work)

        async def script(client):
            pid = (await _call(client, "project_new"))["project_id"]
            refused = await _call(client, "project_save", {"path": str(outside / "x.ogrib")})
            assert refused["error"].startswith(f"[mcp.outside_workdir] {outside / 'x.ogrib'} is outside the working "
                                               f"folder {work}"), refused
            escaped = await _call(client, "project_save", {"path": "../escape.ogrib"})
            assert escaped["error"].startswith("[mcp.outside_workdir] ../escape.ogrib"), escaped
            exported = await _call(client, "wedges_export", {"path": str(outside / "wedges.csv")})
            assert exported["error"].startswith("[mcp.outside_workdir]"), exported
            batch = await _call(client, "batch_run", {"paths": [str(outside)]})
            assert batch["error"].startswith("[mcp.outside_workdir]"), batch
            saved = await _call(client, "project_save", {"path": "in.ogrib"})
            assert Path(saved["path"]) == work / "in.ogrib"
            # read anywhere: a project outside opens; saved without a path, it would be written outside
            shutil.copy(work / "in.ogrib", outside / "other.ogrib")
            opened = (await _call(client, "project_open", {"path": str(outside / "other.ogrib")}))["project_id"]
            again = await _call(client, "project_save", {"project_id": opened})
            assert again["error"].startswith("[mcp.outside_workdir]"), again
            inside = await _call(client, "project_save", {"project_id": pid})
            assert "error" not in inside, inside
            return True

        assert _session(server, script)
        assert sorted(p.name for p in outside.iterdir()) == ["other.ogrib"]  # nothing written outside
        assert not (top / "escape.ogrib").exists()
    finally:
        shutil.rmtree(top, ignore_errors=True)


def test_decision47_rf25_the_tools_are_those_of_before_but_closed_world_and_four_texts():
    import json

    from _shared import ROOT
    from ogr_coreblock.automation.mcp.contract import contract
    from test_mcp_server import _server

    saved = json.loads((ROOT / "tests" / "data" / "mcp_contract.json").read_text(encoding="utf-8"))
    now = contract(_server())
    assert now["resources"] == saved["resources"]
    before = {tool["name"]: tool for tool in saved["tools"]}
    after = {tool["name"]: tool for tool in now["tools"]}
    assert set(after) == set(before) | ADDED and len(after) == 113
    retold = {"server_info", "job_get", "job_cancel", "job_list"}
    # spec 007, decision 29 (2026-12-21, R01-20): «water_at», a tool of reading of the pressure of the grid
    assert after["water_at"]["annotations"]["readOnlyHint"] is True
    assert after["water_at"]["description"].startswith("RF-27: the water pressure (kPa) the grid puts at points")
    assert after["properties_import_read"]["annotations"]["readOnlyHint"] is True
    assert after["properties_import"]["annotations"]["readOnlyHint"] is False
    for name, tool in after.items():
        if name in ADDED:
            continue
        schema = _as_before(name, tool["inputSchema"], before[name]["inputSchema"])
        assert schema == before[name]["inputSchema"], name
        # RF-25 (decision 45): every tool says it is of a closed world; nothing else of its hints changes
        assert tool["annotations"] == {**before[name]["annotations"], "openWorldHint": False}, name
        if name in retold:
            assert tool["description"] != before[name]["description"] and "RF-" not in tool["description"], name
        elif name in LATER:
            assert tool["description"] != before[name]["description"], name
        else:
            assert tool["description"] == before[name]["description"], name
    assert "files are written only inside it" in after["server_info"]["description"]


#: the tools a later change of a spec altered on purpose after the adoption: spec 012, decision 46 (2026-12-18), the
#: segment and the datum of «probabilistic_sample» and the text of «location_scaling» of «probabilistic_set»; spec 015,
#: decision 58 (2026-12-20, R01-29), the texts of «automation_run» and «automation_variables» (a value the project
#: does not use is an error of its row) and «all_combinations» of «automation_variables»; spec 012, decision 47
#: (2026-12-20, R01-33), the text of «joints_import» (the table goes to Fisher only with a K brought, and its notes);
#: spec 012, decision 49 (2026-12-21, R01-25), the text of «random_bolt_offset» of «probabilistic_set»; spec 008,
#: decision 28 (2026-12-21, R01-22), the text of «stressed_only» of «stress_set»; spec 003, decision 20 (2026-12-21,
#: R01-04), «negligible_volume» of «excavation_set» and the texts of «excavation_get» and «excavation_set»; spec 007,
#: decision 24 (2026-12-21, R01-20), «drained» of «water_grid_set» and its text; spec 003, decision 21 (2026-12-22, R01-11),
#: «design_fs» of «input_data_set» and its text; spec 005, decision 23 (2026-12-23, R01-12), «one_per_combination» of
#: «combinations_compute» and its text
LATER = {"probabilistic_sample", "automation_run", "automation_variables", "joints_import", "excavation_get",
         "excavation_set", "water_grid_set", "input_data_set", "combinations_compute"}
#: the tools a later change added: spec 007, decision 29 (2026-12-21, R01-20); spec 001, RF-41
#: (2026-12-23, R01-34), the properties of another project; specs 002, RF-38, and 011, RF-28 (2026-12-23, R01-35), tracing
ADDED = {"water_at", "properties_import_read", "properties_import", "dxf_guides", "image_scale"}


def _as_before(name: str, schema: dict, before: dict) -> dict:
    """The schema of a tool without what a later change added on purpose (checked here), to compare with the one saved
    at the adoption."""

    properties = dict(schema["properties"])
    if name == "probabilistic_sample":
        added = properties.pop("segment")
        assert added["anyOf"] == [{"type": "integer"}, {"type": "null"}] and added["default"] is None, added
        added = properties.pop("datum")
        assert added["type"] == "string" and added["default"] == "pressure", added
    if name == "automation_variables":
        added = properties.pop("all_combinations")
        assert added["type"] == "boolean" and added["default"] is False, added
    if name == "probabilistic_set":
        told = dict(properties["location_scaling"])
        assert told.pop("description").startswith("Ticked, each segment takes the least favourable")
        properties["location_scaling"] = {**told, "description": before["properties"]["location_scaling"]["description"]}
        # spec 012, decision 49 (2026-12-21, R01-25): what the random offset leaves untested when unticked
        told = dict(properties["random_bolt_offset"])
        assert told.pop("description").startswith("Ticked, each sample offsets every perimeter pattern along the tunnel")
        properties["random_bolt_offset"] = {**told,
                                            "description": before["properties"]["random_bolt_offset"]["description"]}
    if name == "excavation_set":
        # spec 003, decision 20 (2026-12-21, R01-04): the volume of a negligible wedge
        added = properties.pop("negligible_volume")
        assert added["anyOf"] == [{"type": "number"}, {"type": "null"}] and added["default"] is None, added
        assert added["description"].startswith("Volume in m3 below which a wedge is negligible"), added
    if name == "water_grid_set":
        # spec 007, decision 24 (2026-12-21, R01-20): whether the excavation drains
        added = properties.pop("drained")
        assert added["anyOf"] == [{"type": "boolean"}, {"type": "null"}] and added["default"] is None, added
        assert added["description"].startswith("water_grid_set: the excavation drains"), added
    if name == "input_data_set":
        # spec 003, decision 21 (2026-12-22, R01-11): the design factor of safety, in the step of «Input Data»
        added = properties.pop("design_fs")
        assert added["anyOf"] == [{"type": "number"}, {"type": "null"}] and added["default"] is None, added
    if name == "combinations_compute":
        # spec 005, decision 23 (2026-12-23, R01-12): only the most critical wedge of each combination
        added = properties.pop("one_per_combination")
        assert added["type"] == "boolean" and added["default"] is False, added
    if name == "stress_set":
        # spec 008, decision 28 (2026-12-21, R01-22): what «only stressed» does (the text before described another option)
        told = dict(properties["stressed_only"])
        assert told.pop("description").startswith("Give the factor of safety with the field stress even where it is lower")
        properties["stressed_only"] = {**told, "description": before["properties"]["stressed_only"]["description"]}
    return {**schema, "properties": properties}


# ------------------------------------------------------------ the window (RF-26, RF-27, decision 48)


def _events(seconds: float) -> None:
    """The window runs its events for ``seconds`` (the channel's answers come through them)."""

    import time

    from _gui import qapp

    application, end = qapp(), time.monotonic() + seconds
    while time.monotonic() < end:
        application.processEvents()
        time.sleep(0.002)


def test_rf26_rf27_while_the_user_computes_the_agent_waits_and_its_cancel_never_stops_the_user():
    import threading
    from types import SimpleNamespace

    from _gui import program
    from ogr_coreblock.automation.bridge import Router, find_window
    from test_bridge import _through

    from ogr_infrablock.api.program import PROGRAM
    from ogr_infrablock.api.workspace import Workspace
    from ogr_infrablock.gui.agent_bridge import agent_bridge

    with program() as app:
        channel = agent_bridge(app)
        channel.start()
        try:
            router = Router(PROGRAM, Workspace())
            pid = _through(lambda: router.call("project_new"))["project_id"]
            window = app.windows()[0]
            trend = lambda: window.document.project.section("excavation").trend  # noqa: E731
            user = SimpleNamespace(stop=threading.Event())
            window.task_worker = user  # the user computes (OGR-GUI puts it while a task of the window runs)
            try:
                box: dict = {}

                def agent(value):
                    try:
                        box[value] = router.call("excavation_set", project_id=pid, trend=value)
                    except BaseException as error:  # noqa: BLE001
                        box[value] = error

                first = threading.Thread(target=agent, args=(45.0,))
                first.start()
                _events(0.5)
                assert first.is_alive() and trend() == 0.0  # RF-27: it waits, it does not run inside the calculation
                find_window(PROGRAM).cancel(pid)  # the agent's cancel
                first.join(10)
                assert getattr(box[45.0], "said", None) is not None and box[45.0].said.code == "compute.cancelled"
                assert not user.stop.is_set() and trend() == 0.0  # RF-26: the user's calculation goes on
                second = threading.Thread(target=agent, args=(30.0,))
                second.start()
                _events(0.3)
                assert second.is_alive()
                window.task_worker = None  # the user's calculation ends: the agent's call runs
                _through(lambda: second.join(10))
                assert box[30.0]["project_id"] == pid and trend() == 30.0
            finally:
                window.task_worker = None
        finally:
            channel.close()
