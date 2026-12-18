# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Specs 012 and 013, change of 2026-12-17 (OGR-CoreBlock 018, ``watch_parent``): the processes of the groups of the
probabilistic analysis and of the sweep of orientations end with the program, however it ends. The watch itself is
tested by OGR-CoreBlock; here, that each initializer installs it first, before reading the project (a process that
has not installed it is not watched)."""

from __future__ import annotations

import os

from ogr_infrablock.core.orientation import engine as orientation_engine
from ogr_infrablock.core.probabilistic import engine as probabilistic_engine


class _Installed(Exception):
    pass


def _first_call(engine, *arguments) -> None:
    """``engine._start_worker(*arguments)`` with a watch that stops it: the watch was called, and before the
    worker read anything (its project, its threads of OpenMP)."""

    original = engine.watch_parent
    worker_before = dict(engine._WORKER)
    threads_before = os.environ.get("OMP_NUM_THREADS")
    seen = {}

    def watch() -> None:
        seen["worker"] = dict(engine._WORKER)
        seen["threads"] = os.environ.get("OMP_NUM_THREADS")
        raise _Installed()

    engine.watch_parent = watch
    try:
        engine._start_worker(*arguments)
    except _Installed:
        pass
    else:
        raise AssertionError("the initializer did not call watch_parent")
    finally:
        engine.watch_parent = original
    assert seen["worker"] == worker_before
    assert seen["threads"] == threads_before
    assert engine._WORKER == worker_before


def test_the_probabilistic_processes_install_the_watch_of_the_program_first():
    _first_call(probabilistic_engine, {"not": "read"}, "SI", [], 1, False)


def test_the_processes_of_the_sweep_of_orientations_install_the_watch_of_the_program_first():
    _first_call(orientation_engine, {"not": "read"}, "SI")


def test_the_watch_is_the_one_of_ogr_coreblock():
    from ogr_coreblock.processes import watch_parent

    assert probabilistic_engine.watch_parent is watch_parent
    assert orientation_engine.watch_parent is watch_parent


def test_the_processes_of_the_group_install_the_watch_first_before_their_threads_and_their_pipe():
    """Spec 012, decision 45: the process of the group (``core.processes._serve``) calls the watch before it limits its
    threads of BLAS, says anything through its pipe or imports the engine."""

    from ogr_infrablock.core import processes

    class Pipe:
        used = False

        def send(self, _message):
            Pipe.used = True

        def recv(self):
            Pipe.used = True

    seen = {}

    def watch() -> None:
        seen["threads"] = {key: os.environ.get(key) for key in processes.BLAS_THREADS}
        raise _Installed()

    before = {key: os.environ.get(key) for key in processes.BLAS_THREADS}
    original = processes.watch_parent
    processes.watch_parent = watch
    try:
        processes._serve(Pipe(), "not.imported:start", "not.imported:work")
    except _Installed:
        pass
    else:
        raise AssertionError("the process of the group did not call watch_parent")
    finally:
        processes.watch_parent = original
    assert seen["threads"] == before and not Pipe.used
    from ogr_coreblock.processes import watch_parent

    assert processes.watch_parent is watch_parent
