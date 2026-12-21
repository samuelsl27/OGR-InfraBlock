# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 012, decision 45, and spec 013, decision 38 (R01-30 of the Revision 01): the group of processes of the long
calculations cannot stop for ever. One thread of BLAS in each process and not in this one (RF-1); only the processes
the memory allows (RF-2); a process that does not start, dies, hangs or dies before it reads its start gives its work
back, and with none left this process goes on and says so (RF-3, RF-5); Cancel within 5 s, also while the processes are
created (RF-4); processes that do not end are ended (RF-6); creating a process never waits for it (RF-7).

Validation (external): every fault ends with the result of one process, bit for bit (spec 012, decision 16)."""

from __future__ import annotations

import multiprocessing
import os
import tempfile
import threading
import time
from contextlib import contextmanager
from dataclasses import replace
from multiprocessing import reduction, spawn
from pathlib import Path

import _process_faults as faults
import numpy as np
from _wedge_projects import quick_start, sliding_square, with_probabilistic

from ogr_infrablock.core import processes
from ogr_infrablock.core.messages import Term
from ogr_infrablock.core.orientation import engine as sweep
from ogr_infrablock.core.orientation.model import Range
from ogr_infrablock.core.probabilistic import engine
from ogr_infrablock.core.probabilistic.model import Dist
from ogr_infrablock.core.project.compute import CalculationCancelled, notices_to

GROUP = "ogr-infrablock-group"
CREATOR = "ogr-infrablock-group-creator"


@contextmanager
def _patched(owner, **values):
    """Attributes of ``owner`` changed while it lasts, and put back (rule 5)."""

    old = {key: getattr(owner, key) for key in values}
    for key, value in values.items():
        setattr(owner, key, value)
    try:
        yield
    finally:
        for key, value in old.items():
            setattr(owner, key, value)


@contextmanager
def _once():
    """A fault «once» (``_process_faults``): its mark in the environment the processes inherit, and both put back."""

    with tempfile.TemporaryDirectory() as folder:
        before = os.environ.get(faults.MARK)
        os.environ[faults.MARK] = str(Path(folder) / "done")
        try:
            yield
        finally:
            if before is None:
                os.environ.pop(faults.MARK, None)
            else:
                os.environ[faults.MARK] = before


@contextmanager
def _dying_start(large: bool = False):
    """Every process of the group dies while it imports the main module, before it reads its process object: what a
    ``MemoryError`` did in R01-30. ``large``: the process object no longer fits in the pipe (as the project made it)."""

    original = spawn.get_preparation_data

    with tempfile.TemporaryDirectory() as folder:
        script = Path(folder) / "dies_while_it_starts.py"
        script.write_text("import os\nos._exit(3)\n", encoding="ascii")

        def dying(name):
            data = original(name)
            data.pop("init_main_from_name", None)
            data["init_main_from_path"] = str(script)
            return data

        with _patched(spawn, get_preparation_data=dying):
            if large:
                with _patched(processes, name_of=lambda function: "x:" + "y" * 20000):
                    yield
            else:
                yield


def _phi_only(samples: int = 24):
    """The square with φ normal 35°/5° within ±15° and nothing else random (as ``test_probabilistic_engine``)."""

    project = sliding_square()
    joints = project.section("joints")
    prop = replace(joints.properties[0], distributions={"friction_angle": Dist("normal", 5.0, 15.0, 15.0)})
    return with_probabilistic(project.with_section("joints", replace(joints, properties=(prop,))), samples=samples)


def _same(a, b) -> bool:
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    return a.shape == b.shape and bool(np.all((a == b) | (np.isnan(a) & np.isnan(b))))


def _same_result(one: dict, other: dict) -> bool:
    return other["inputs"] == one["inputs"] and all(
        _same(one["segments"][key], other["segments"][key]) for key in engine.SEGMENT_DATA) and all(
        _same(one["ends"][end][key], other["ends"][end][key]) for end in engine.ENDS for key in engine.END_DATA)


def _codes(result) -> list[str]:
    return [note["code"] for note in result["notes"]]


def _none_left() -> bool:
    """No process of the group alive and no thread creating them."""

    alive = [p for p in multiprocessing.active_children() if p.name == GROUP]
    return not alive and not any(t.name == CREATOR for t in threading.enumerate())


_SERIAL: dict = {}


def _serial() -> dict:
    if "result" not in _SERIAL:
        _SERIAL["result"] = engine.run(_phi_only(), workers=1)
    return _SERIAL["result"]


# ------------------------------------------------------------ memory and threads (RF-1, RF-2, RF-7)


def test_rf2_the_processes_that_fit_in_the_free_memory():
    gib = 2**30
    assert processes.workers_that_fit(31, 100 * gib) == 31
    # 10 GiB: 2 GiB kept (20 %), 8 GiB / 300 MiB = 27
    assert processes.workers_that_fit(31, 10 * gib) == 27
    # 1.4 GiB free, as in R01-30: 1 GiB kept, room for one process: no group
    assert processes.workers_that_fit(31, int(1.4 * gib)) == 1
    assert processes.workers_that_fit(31, gib // 2) == 0
    with _patched(processes, available_memory=lambda: None):
        assert processes.workers_that_fit(7) == 7  # not known: no limit
    free = processes.available_memory()
    assert free is None or free > 0


def test_rf1_the_threads_of_blas_are_limited_while_the_processes_are_created_and_given_back():
    keys = tuple(processes.BLAS_THREADS)
    before = {key: os.environ.get(key) for key in keys}
    os.environ["OMP_NUM_THREADS"] = "7"
    try:
        with processes.one_blas_thread():
            with processes.one_blas_thread():  # two calculations at once
                assert all(os.environ[key] == "1" for key in keys)
            assert all(os.environ[key] == "1" for key in keys)
        assert os.environ["OMP_NUM_THREADS"] == "7"
        assert all(os.environ.get(key) == before[key] for key in keys if key != "OMP_NUM_THREADS")
    finally:
        for key, value in before.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


def test_rf1_rf7_the_processes_see_one_thread_and_creating_one_never_waits_for_it():
    """What is written to a process when it is created fits in the pipe of its start (4096 bytes on Windows): the
    parent never waits for the process to read it. The project written would not have fitted (5068 bytes here)."""

    from ogr_infrablock.core.project.sections import SECTIONS

    project = _phi_only()
    written = {key: SECTIONS[key].write(value) for key, value in project.sections.items()}
    assert len(reduction.ForkingPickler.dumps((written, project.units, [], 4, True))) > 4096

    sizes: list[list[int]] = []
    original = reduction.dump

    def measured(obj, file, protocol=None):
        data = bytes(reduction.ForkingPickler.dumps(obj, protocol))
        if type(obj).__name__ == "dict":
            sizes.append([])
        sizes[-1].append(len(data))
        file.write(data)

    before = {key: os.environ.get(key) for key in processes.BLAS_THREADS}
    seen = {}
    with _patched(reduction, dump=measured):
        group = processes.run_group(faults.nothing, (written,), faults.environment, [[1, 2], [3], [4, 5]], 2,
                                    lambda index, answer: seen.update(answer))
    assert 1 <= group.opened <= 2 and group.left == [] and group.lost == 0
    assert len(sizes) == group.opened and all(len(each) == 2 and sum(each) < 4096 for each in sizes), sizes
    assert sorted(seen) == [1, 2, 3, 4, 5]
    assert all(threads == processes.BLAS_THREADS for threads in seen.values())
    assert {key: os.environ.get(key) for key in processes.BLAS_THREADS} == before  # RF-1: not left in this one
    assert _none_left()


# ------------------------------------------------------------ the faults (RF-3, RF-5)


def test_rf3_a_process_that_does_not_start_gives_its_work_to_the_others():
    with _once(), _patched(engine, _start_worker=faults.start_dies_once):
        result = engine.run(_phi_only(), workers=3)
    assert _same_result(_serial(), result)
    assert "processes.lost" in _codes(result) and "processes.alone" not in _codes(result)
    lost = next(n for n in result["notes"] if n["code"] == "processes.lost")
    assert lost["fields"] == {"count": "1", "reason": processes.REASON_TERMS["start"]}
    assert _none_left()


def test_rf3_rf5_when_no_process_starts_this_one_computes_and_says_so_with_the_time_left():
    told = []
    with _patched(engine, _start_worker=faults.start_fails), notices_to(told.append):
        result = engine.run(_phi_only(), workers=3)
    assert _same_result(_serial(), result)
    alone = next(n for n in result["notes"] if n["code"] == "processes.alone")
    assert alone["fields"]["reason"] == processes.REASON_TERMS["start"]
    assert told[0].code in ("processes.left_seconds", "processes.left_minutes") and told[-1] is None
    assert told[0].fields["reason"] == Term("a process did not start")
    assert _none_left()


def test_rf3_a_process_that_dies_halfway_gives_its_block_to_the_others():
    with _once(), _patched(engine, _work=faults.work_dies_once):
        result = engine.run(_phi_only(), workers=3)
    assert _same_result(_serial(), result)
    lost = next(n for n in result["notes"] if n["code"] == "processes.lost")
    assert lost["fields"]["reason"] == processes.REASON_TERMS["stopped"]
    assert _none_left()


def test_rf3_a_process_that_hangs_is_given_up_after_its_time_and_the_calculation_ends():
    started = time.perf_counter()
    with _once(), _patched(engine, _work=faults.work_hangs_once), _patched(processes, BLOCK_SECONDS=3.0,
                                                                           BLOCK_TIMES=1.0):
        result = engine.run(_phi_only(), workers=3)
    assert time.perf_counter() - started < 60.0
    assert _same_result(_serial(), result)
    lost = next(n for n in result["notes"] if n["code"] == "processes.lost")
    assert lost["fields"]["reason"] == processes.REASON_TERMS["late"]
    assert _none_left()


def test_rf3_rf7_processes_that_die_before_reading_their_start_do_not_stop_the_calculation():
    """R01-30 itself: every process dies while it imports, before it reads what it is sent. Its process object is
    small, so creating it does not wait: the processes are lost and this one computes."""

    started = time.perf_counter()
    with _dying_start():
        result = engine.run(_phi_only(), workers=3)
    assert time.perf_counter() - started < 60.0
    assert _same_result(_serial(), result)
    alone = next(n for n in result["notes"] if n["code"] == "processes.alone")
    assert alone["fields"]["reason"] == processes.REASON_TERMS["start"]
    assert _none_left()


def test_rf3_a_creation_that_does_not_end_is_given_up_and_its_thread_woken():
    """The fault of R01-30 as it was: a process object larger than the pipe, and a process that dies before reading
    it. The creation waits for ever; it is given up after its time, its thread is woken, and this one computes."""

    before = {key: os.environ.get(key) for key in processes.BLAS_THREADS}
    started = time.perf_counter()
    with _dying_start(large=True), _patched(processes, CREATE_SECONDS=1.0):
        result = engine.run(_phi_only(), workers=3)
    assert time.perf_counter() - started < 60.0
    assert _same_result(_serial(), result)
    alone = next(n for n in result["notes"] if n["code"] == "processes.alone")
    assert alone["fields"]["reason"] == processes.REASON_TERMS["create"]
    assert _none_left()
    assert {key: os.environ.get(key) for key in processes.BLAS_THREADS} == before


def test_rf4_cancel_stops_within_5_s_while_a_creation_does_not_end():
    seen: list = []
    clock = {}

    def cancelled() -> bool:
        clock.setdefault("start", time.perf_counter())
        return time.perf_counter() - clock["start"] > 1.0

    with _dying_start(large=True):
        try:
            engine.run(_phi_only(), workers=3, cancelled=cancelled, progress=lambda done, total: seen.append(done))
        except CalculationCancelled:
            pass
        else:
            raise AssertionError("not cancelled")
    assert time.perf_counter() - clock["start"] < 5.0
    assert _none_left()


def test_rf2_with_no_room_for_a_group_this_process_computes_and_says_why():
    told = []
    with _patched(processes, available_memory=lambda: int(1.4 * 2**30)), notices_to(told.append):
        result = engine.run(_phi_only(), workers=3)
    assert _same_result(_serial(), result)
    alone = next(n for n in result["notes"] if n["code"] == "processes.alone")
    assert alone["fields"]["reason"] == processes.REASON_TERMS["memory"]
    assert told[0].fields["reason"] == Term("not enough free memory") and told[-1] is None
    assert _none_left()


def test_rf2_the_memory_opens_fewer_processes_than_asked_and_says_so():
    with _patched(processes, available_memory=lambda: 2 * 2**30):  # 1 GiB kept, room for 3
        group = processes.run_group(faults.nothing, (), faults.environment, [[1], [2], [3], [4], [5], [6]], 5,
                                    lambda index, answer: None)
    assert group.fitted == 3 and 1 <= group.opened <= 3 and group.asked == 5 and group.left == []
    notes = processes.notes_of(group)
    assert [n.code for n in notes] == ["processes.memory"]
    assert notes[0].fields == {"free": "2.0", "count": 3, "asked": 5}
    assert _none_left()


def test_rf6_processes_that_do_not_end_are_ended_and_the_result_is_kept():
    seen = {}
    with _patched(processes, CLOSE_SECONDS=0.5):
        group = processes.run_group(faults.lingers, (), faults.environment, [[1], [2], [3]], 2,
                                    lambda index, answer: seen.update(answer))
    assert sorted(seen) == [1, 2, 3] and group.left == [] and group.lost == 0
    assert _none_left()


def test_rf3_a_process_of_the_sweep_that_dies_does_not_change_the_result():
    project = quick_start()
    settings = project.section("orientation")
    project = project.with_section("orientation", replace(settings, trend=Range(0.0, 90.0, 5),
                                                          plunge=Range(0.0, 30.0, 3)))
    one = sweep.run(project, workers=1)
    with _once(), _patched(sweep, _work=faults.sweep_work_dies_once):
        several = sweep.run(project, workers=3)
    for key in ("mode", "failed") + sweep.VALUES:
        assert _same(one[key], several[key]), key
    assert "processes.lost" in _codes(several)
    assert _none_left()


def test_rf5_the_time_left_is_told_at_most_every_second_in_seconds_or_minutes():
    told = []
    with notices_to(told.append):
        alone = processes.Alone("memory", 10, 30.0)
        for _ in range(10):
            alone.step()
        alone.end()
    assert told[0].code == "processes.left_minutes" and told[0].fields["minutes"] == 5
    assert len(told) == 2 and told[-1] is None  # the steps were quicker than a second
    told.clear()
    with notices_to(told.append):
        processes.Alone("late", 3, 2.0).end()
    assert told[0].code == "processes.left_seconds" and told[0].fields["seconds"] == 6
    assert told[0].fields["reason"] == Term("a process did not answer in time")


def test_decision48_the_time_left_while_the_group_computes():
    """Spec 012, decision 48 (RF-2 of R01-13): nothing until two blocks are back (the first sets the origin: the start of
    the processes does not count), then the items left by what those since the first took, at most every second, in
    seconds or minutes; and nothing more at the end."""

    now = [100.0]
    told = []
    with notices_to(told.append):
        left = processes.Remaining(100, clock=lambda: now[0])
        left.step(4)  # the first block, after the start: nothing yet
        assert told == []
        now[0] += 2.0
        left.step(8)  # 4 items in 2 s: 92 left, 46 s
        now[0] += 0.5
        left.step(12)  # within the second: not told again
        now[0] += 0.6
        left.step(16)  # 12 items in 3.1 s: 84 left
        left.end()
    assert [t.code for t in told[:2]] == ["probabilistic.left_seconds"] * 2 and told[2] is None and len(told) == 3
    assert told[0].fields["seconds"] == 46 and told[1].fields["seconds"] == round(3.1 / 12 * 84)
    told.clear()
    with notices_to(told.append):
        left = processes.Remaining(10_000, clock=lambda: now[0])
        left.step(1)
        now[0] += 10.0
        left.step(2)
        left.end()
    assert told[0].code == "probabilistic.left_minutes" and told[0].fields["minutes"] == round(10.0 * 9998 / 60.0)
    told.clear()
    with notices_to(told.append):
        left = processes.Remaining(10)
        left.step(5)
        left.end()  # never told: nothing to take away
    assert told == []
