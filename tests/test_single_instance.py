# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001, RF-14: a file launched with the program already open goes to that program.

The channel is a local one of the operating system (``QLocalServer``: a named pipe on Windows), named
here after a fresh id so that a program open on the machine is never reached. The client runs in a
thread with Qt's blocking calls while this thread turns the event loop of the server."""

from __future__ import annotations

import threading
import time
import uuid
from pathlib import Path

from _gui import qapp
from PySide6.QtNetwork import QLocalServer

from ogr_infrablock.gui import single_instance


def _name() -> str:
    return f"ogr-infrablock-test-{uuid.uuid4().hex[:12]}"


def _forward_in_a_thread(paths, name, timeout_ms=single_instance.TIMEOUT_MS):
    outcome = {}

    def run():
        began = time.monotonic()
        outcome["taken"] = single_instance.forward(paths, name=name, timeout_ms=timeout_ms)
        outcome["seconds"] = time.monotonic() - began

    thread = threading.Thread(target=run)
    thread.start()
    while thread.is_alive():
        qapp().processEvents()
        thread.join(0.01)
    qapp().processEvents()
    return outcome


def test_the_open_program_takes_the_files_of_a_later_one():
    qapp()
    name, opened = _name(), []
    server = single_instance.Server(opened.append, name=name)
    try:
        assert server.listen()
        outcome = _forward_in_a_thread(["a.ogrib", "dir ñ/b.ogrib"], name)
    finally:
        server.close()
    assert outcome["taken"] is True
    assert opened == [[str(Path("a.ogrib").resolve()), str(Path("dir ñ/b.ogrib").resolve())]]


def test_no_files_ask_the_open_program_for_a_new_project():
    qapp()
    name, opened = _name(), []
    server = single_instance.Server(opened.append, name=name)
    try:
        server.listen()
        assert _forward_in_a_thread([], name)["taken"] is True
    finally:
        server.close()
    assert opened == [[]]


def test_a_program_that_does_not_answer_lets_the_new_one_open_the_file_itself():
    qapp()
    name = _name()
    mute = QLocalServer()  # it accepts the connection and never answers
    try:
        assert mute.listen(name)
        outcome = _forward_in_a_thread(["c.ogrib"], name)
    finally:
        mute.close()
    assert outcome["taken"] is False and outcome["seconds"] < 2.5, outcome


def test_with_no_program_open_the_new_one_goes_on_at_once():
    qapp()
    outcome = _forward_in_a_thread(["d.ogrib"], _name())
    assert outcome["taken"] is False and outcome["seconds"] < 2.5, outcome


def test_the_channel_is_named_after_the_user_and_is_not_a_port():
    one, other = single_instance.server_name("ana"), single_instance.server_name("luis")
    assert one != other and one.startswith("ogr-infrablock-") and "ana" not in one
    source = Path(single_instance.__file__).read_text(encoding="utf-8")
    assert "QTcpServer" not in source and "QTcpSocket" not in source and "socket.socket" not in source
