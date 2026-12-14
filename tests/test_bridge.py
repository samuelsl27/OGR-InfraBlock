# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 015, RF-9, RF-10 (decisions 14, 15, 48): the channel between the window of the program and the MCP server.

The channel itself (its key, its discovery file, a window that ended badly) is OGR-CoreBlock's and its tests are
there (C-017); here, what this program gives it: its window, its history and its pictures."""

from __future__ import annotations

import threading

from ogr_coreblock.automation.bridge import Router, find_window

from ogr_infrablock.api.program import PROGRAM
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.core.messages import ProjectError


# ------------------------------------------------------------ the window of the program (T13)


def _through(function):
    """``function`` in a thread, as the MCP server calls, while the window runs its events; its result."""

    import time

    from _gui import qapp

    box: dict = {}

    def run():
        try:
            box["result"] = function()
        except BaseException as error:  # noqa: BLE001
            box["error"] = error

    thread = threading.Thread(target=run)
    thread.start()
    application, deadline = qapp(), time.monotonic() + 60
    while thread.is_alive() and time.monotonic() < deadline:
        application.processEvents()
        time.sleep(0.002)
    thread.join(1)
    if "error" in box:
        raise box["error"]
    return box["result"]


def test_rf9_rf5_rf12_the_calls_act_on_the_window_its_history_undoes_them_and_it_draws_a_view():
    from _gui import program
    from _reference import QUICK_START_SECTION

    from ogr_infrablock.gui.agent_bridge import agent_bridge

    with program() as app:
        channel = agent_bridge(app)
        channel.start()
        try:
            router = Router(PROGRAM, Workspace())
            pid = _through(lambda: router.call("project_new"))["project_id"]
            assert [w.project_id for w in app.windows()] == [pid]  # RF-9: in its window
            window = app.windows()[0]
            _through(lambda: router.call("section_set", project_id=pid,
                                         vertices=[list(v) for v in QUICK_START_SECTION]))
            _through(lambda: router.call("excavation_set", project_id=pid, trend=45.0))
            assert window.document.history.steps()[-2:] == ["Add section", "Tunnel axis"]
            assert window.actions_by_key["undo"].text() == "Undo: Tunnel axis"  # the window shows it
            window.do_undo()  # RF-5, B9: the user undoes what the agent did
            assert window.document.project.section("excavation").trend == 0.0
            # two clients at once: in order, none lost (decision 15)
            answers = []
            threads = [threading.Thread(target=lambda: answers.append(router.call("project_list")))
                       for _ in range(3)]
            for thread in threads:
                thread.start()
            _through(lambda: [thread.join(30) for thread in threads])
            assert len(answers) == 3 and all(a["projects"][0]["project_id"] == pid for a in answers)
            # RF-12: a picture of a view drawn by the window, which comes back to its view
            before = window.current_view
            client = find_window(PROGRAM)
            picture = _through(lambda: client.call("view_image", view="stereonet", project_id=pid))
            assert picture["png"].startswith(b"\x89PNG") and picture["width"] > 0 and window.current_view == before
            try:
                _through(lambda: client.call("view_image", view="probability", project_id=pid))
            except ProjectError as error:
                assert error.said.code == "bridge.view_not_shown"
            else:
                raise AssertionError("a probability view without a probabilistic result")
            # a long one with the window's task, and the project closed with its window
            done = _through(lambda: router.call("compute", project_id=pid, everything=True))
            assert done["results"]["wedges"]["state"] == "current"
            _through(lambda: router.call("project_close", project_id=pid, discard=True))
            assert app.windows() == [] and pid not in app.workspace.documents
        finally:
            channel.close()
    assert find_window(PROGRAM) is None
