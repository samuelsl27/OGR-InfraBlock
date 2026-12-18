# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Faults of the processes of the group, made on purpose for ``test_processes.py`` (spec 012, decision 45). Not a test
itself. The processes of the group import this module by name: ``tests`` is on the path the parent hands them.

A fault «once» happens in the first process that reaches it: the first to create the file named by :data:`MARK` in its
environment (which the processes inherit). Without :data:`MARK` it happens every time."""

from __future__ import annotations

import os
import threading
import time

from ogr_infrablock.core.orientation import engine as orientation_engine
from ogr_infrablock.core.probabilistic import engine as probabilistic_engine

MARK = "OGR_INFRABLOCK_TEST_FAULT"


def _once() -> bool:
    path = os.environ.get(MARK)
    if not path:
        return True
    try:
        os.close(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
    except FileExistsError:
        return False
    return True


def start_fails(*_arguments) -> None:
    """No process starts: its start raises, as a ``MemoryError`` while importing would."""

    raise MemoryError("made on purpose: the paging file is too small")


def start_dies_once(*arguments) -> None:
    """One process dies while it starts; the others start as always."""

    if _once():
        os._exit(3)
    probabilistic_engine._start_worker(*arguments)


def work_dies_once(block):
    """One process dies halfway, with its block."""

    if _once():
        os._exit(3)
    return probabilistic_engine._work(block)


def work_hangs_once(block):
    """One process hangs with its block, for ever as far as the test is concerned."""

    if _once():
        time.sleep(3600.0)
    return probabilistic_engine._work(block)


def sweep_work_dies_once(block):
    """One process of the sweep of orientations dies halfway."""

    if _once():
        os._exit(3)
    return orientation_engine._work(block)


def nothing(*_arguments) -> None:
    """A start that reads nothing."""


def lingers(*_arguments) -> None:
    """A start that leaves a thread that never ends: the process does not end when it is told to."""

    threading.Thread(target=time.sleep, args=(3600.0,), daemon=False).start()


def environment(block):
    """The threads of BLAS this process sees, and the block back."""

    from ogr_infrablock.core.processes import BLAS_THREADS

    return [(item, {key: os.environ.get(key) for key in BLAS_THREADS}) for item in block]
