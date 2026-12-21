# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The group of processes of the long calculations: the samples of the probabilistic analysis (spec 012, decisions 16
and 45) and the points of the sweep of orientations (spec 013, decisions 18 and 38).

Change of 2026-12-18 (spec 012, decision 45). The group of ``concurrent.futures`` that both engines used stopped for
ever when the machine ran short of memory, and nothing woke it: not Cancel, not killing its processes. With «spawn» on
Windows the parent writes the start of each process through an anonymous pipe of 4096 bytes; the process reads the
first part, imports the main module and only then reads the second, the process object; and the parent keeps the
reading end of that pipe open (CPython, bpo-33929). The process object carried the project written (5068 bytes in the
smallest tutorial of the tests, 5518 in the base file of the tutorial of the automation, tens of kilobytes with a
section of hundreds of vertices), more than the pipe and what the process reads before importing can take, so a
process that died while importing (``MemoryError``) left the parent writing to nobody, inside ``submit`` and with the
group's own lock held. Each process also reserved room for one thread of BLAS
per thread of the machine (1.56 GB each, 48 GB with 31 processes), because ``OMP_NUM_THREADS`` was set in it after
NumPy had been imported: it was the program itself that used up the memory.

Here, therefore (RF-1 to RF-7 are those of the review item R01-30, written into decision 45 of spec 012):

- the process object carries only its pipe and the names of two functions: what is written when a process is created
  fits in the pipe (measured by the tests), so creating one never waits for it; the project goes through the process's
  own pipe once it says it can read it, and the process imports the engine after :func:`watch_parent` (RF-7);
- the threads of BLAS are limited in the environment while the processes are created, which they inherit, and given
  back after (RF-1): this process has loaded its BLAS already and does not read the environment again;
- only the processes that fit in the free memory are opened, and it is looked at again before each one (RF-2);
- the processes are created by a thread of their own, which is given up when one creation does not end (RF-3, RF-4);
- each process has its own block and its own clock: one that does not start, stops or does not give its block back in
  time is ended and its block goes back to the others; a block lost twice is left for this process; with no process
  left, the rest is left for this process, which says so while it computes (:class:`Alone`; RF-3, RF-5);
- Cancel is read every :data:`POLL_SECONDS`, also while the processes are being created (RF-4); at the end every
  process is told to stop and the one still alive after :data:`CLOSE_SECONDS` is ended (RF-6).

The blocks come back to their place by their number, so the result does not depend on how many processes compute it
(spec 012, decision 16). This module imports only the standard library and OGR-CoreBlock's ``processes`` at the top:
a process of the group imports it before anything else.
"""

from __future__ import annotations

import collections
import contextlib
import importlib
import multiprocessing
import os
import sys
import threading
import time
from dataclasses import dataclass, field
from multiprocessing import connection, reduction
from typing import Callable, Sequence

from ogr_coreblock.processes import watch_parent

#: the environment a process of the group starts with: one thread of BLAS (as ``BLAS_THREADS`` of OGR FEM2D). It must be
#: there before the process imports NumPy, so it is in this process's environment while the processes are created
BLAS_THREADS = {"OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"}
#: what a process of the group is counted to need: measured with one thread of BLAS, ~0.1 GB committed and 0.15 GB in
#: use with the tutorials (R01-30, decision 5), with room for a large project
PROCESS_BYTES = 300 * 2**20
#: the free memory always left to the rest of the machine: this much, and this share of what is free
RESERVE_BYTES = 2**30
RESERVE_SHARE = 0.2
#: decision 4: what is reasonable (s) for a process to say it is ready, for one creation of a process, and for a block
#: (at least this, and this many times what it is expected to take)
START_SECONDS = 90.0
CREATE_SECONDS = 30.0
BLOCK_SECONDS = 30.0
BLOCK_TIMES = 20.0
#: what the processes are given to end after the last block (s), how often Cancel is read (s), how often the time left
#: is told (s)
CLOSE_SECONDS = 2.0
POLL_SECONDS = 0.2
NOTICE_SECONDS = 1.0
#: at the end, a creation still running after this long (s) is woken rather than left to end (one takes ~0.05 s)
WAKE_SECONDS = 0.5
#: a block lost with its process this many times is computed in this process
TRIES = 2

#: why a process was lost or the group could not go on (texts of the interface: the window translates them)
REASON_TERMS = {
    "memory": "not enough free memory",
    "start": "a process did not start",
    "stopped": "a process stopped",
    "late": "a process did not answer in time",
    "create": "the processes could not be created",
}


# ------------------------------------------------------------ memory and threads (RF-1, RF-2)


def available_memory() -> int | None:
    """The free memory of the machine in bytes (decision 5): on Windows the smaller of the physical memory and of the
    commit charge still free (``GlobalMemoryStatusEx``; the commit charge is what ran out in R01-30), on Linux
    ``MemAvailable``; None where it is not known."""

    try:
        if sys.platform == "win32":
            import ctypes
            from ctypes import wintypes

            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [("dwLength", wintypes.DWORD), ("dwMemoryLoad", wintypes.DWORD),
                            ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]

            status = MEMORYSTATUSEX()
            status.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            call = ctypes.WinDLL("kernel32").GlobalMemoryStatusEx
            call.argtypes = [ctypes.POINTER(MEMORYSTATUSEX)]
            call.restype = wintypes.BOOL
            if not call(ctypes.byref(status)):
                return None
            return int(min(status.ullAvailPhys, status.ullAvailPageFile))
        if sys.platform.startswith("linux"):
            with open("/proc/meminfo", encoding="ascii") as meminfo:
                for line in meminfo:
                    if line.startswith("MemAvailable:"):
                        return int(line.split()[1]) * 1024
    except (OSError, ValueError, AttributeError):
        return None
    return None


def workers_that_fit(asked: int, free: int | None = None) -> int:
    """RF-2, decision 5: of ``asked`` processes, those that fit in ``free`` bytes (the machine's, when None) leaving
    :data:`RESERVE_BYTES` or :data:`RESERVE_SHARE` of it, whichever is more, at :data:`PROCESS_BYTES` each; ``asked``
    when the free memory is not known."""

    free = available_memory() if free is None else free
    if free is None:
        return asked
    room = free - max(RESERVE_BYTES, RESERVE_SHARE * free)
    return max(0, min(asked, int(room // PROCESS_BYTES)))


_blas_lock = threading.Lock()
_blas_users = 0
_blas_saved: dict[str, str | None] = {}


@contextlib.contextmanager
def one_blas_thread():
    """RF-1, decision 6: :data:`BLAS_THREADS` in this process's environment while it lasts (the processes created
    inside inherit it), and the environment as it was when the last one inside leaves (two calculations may create
    processes at once)."""

    global _blas_users
    with _blas_lock:
        if _blas_users == 0:
            _blas_saved.clear()
            _blas_saved.update({key: os.environ.get(key) for key in BLAS_THREADS})
            os.environ.update(BLAS_THREADS)
        _blas_users += 1
    try:
        yield
    finally:
        with _blas_lock:
            _blas_users -= 1
            if _blas_users == 0:
                for key, value in _blas_saved.items():
                    if value is None:
                        os.environ.pop(key, None)
                    else:
                        os.environ[key] = value


# ------------------------------------------------------------ a process of the group


def name_of(function: Callable) -> str:
    """«module:name» of a function of a module, as a process of the group finds it again."""

    return f"{function.__module__}:{function.__qualname__}"


def _named(name: str) -> Callable:
    module, _, qualname = name.partition(":")
    value = importlib.import_module(module)
    for part in qualname.split("."):
        value = getattr(value, part)
    return value


def _serve(conn, initializer: str, work: str) -> None:
    """A process of the group: it watches its parent and limits its threads of BLAS first, says «hello», reads its
    arguments, starts with ``initializer(*arguments)`` and says «ready» (or «failed» and why); then it computes
    ``work(block)`` for each block it is given until it is given None or its pipe closes."""

    watch_parent()
    os.environ.update(BLAS_THREADS)
    try:
        conn.send(("hello",))
        _kind, arguments = conn.recv()
        _named(initializer)(*arguments)
        compute = _named(work)
    except BaseException as error:  # noqa: BLE001  (it says why it could not start, and ends)
        with contextlib.suppress(Exception):
            conn.send(("failed", f"{type(error).__name__}: {error}"))
        return
    conn.send(("ready",))
    while True:
        try:
            message = conn.recv()
        except (EOFError, OSError):
            return
        if message is None:
            return
        index, block = message
        try:
            answer = ("done", index, compute(block))
        except Exception as error:  # noqa: BLE001  (the block is computed again by the parent)
            answer = ("error", index, f"{type(error).__name__}: {error}")
        conn.send(answer)


@dataclass(eq=False)
class _Worker:
    process: object
    conn: object
    #: starting (until it says it is ready), idle, busy (with ``block``) or lost
    state: str = "starting"
    since: float = field(default_factory=time.monotonic)
    block: int | None = None


def _wake(native_id: int) -> None:
    """Wake the thread ``native_id`` from a write that does not end (Windows: ``CancelSynchronousIo``; the write fails
    with ``OSError``). Elsewhere nothing: the pipe of a process that died breaks, and the write fails by itself."""

    if sys.platform != "win32":
        return
    import ctypes

    kernel32 = ctypes.WinDLL("kernel32")
    kernel32.OpenThread.restype = ctypes.c_void_p
    kernel32.OpenThread.argtypes = [ctypes.c_uint32, ctypes.c_int, ctypes.c_uint32]
    kernel32.CancelSynchronousIo.argtypes = [ctypes.c_void_p]
    kernel32.CloseHandle.argtypes = [ctypes.c_void_p]
    handle = kernel32.OpenThread(0x0001, False, native_id)  # THREAD_TERMINATE: what CancelSynchronousIo needs
    if handle:
        kernel32.CancelSynchronousIo(handle)
        kernel32.CloseHandle(handle)


class _Creator:
    """The thread that creates the processes, one after another, with one thread of BLAS in the environment and the
    memory looked at before each (RF-1 to RF-3). ``since`` is when the creation running started (None: none runs)."""

    def __init__(self, context, names: tuple[str, str], count: int) -> None:
        self.context, self.names, self.count = context, names, count
        self.made: collections.deque = collections.deque()
        self.stop = threading.Event()
        self.since: float | None = None
        self.native: int | None = None
        self.reason: str | None = None
        self.made_any = False
        self.thread = threading.Thread(target=self._run, name="ogr-infrablock-group-creator", daemon=True)

    def start(self) -> None:
        self.thread.start()

    def _run(self) -> None:
        self.native = threading.get_native_id()
        with one_blas_thread():
            for _ in range(self.count):
                if self.stop.is_set():
                    return
                if self.made_any and workers_that_fit(1) < 1:
                    self.reason = "memory"
                    return
                parent, child = self.context.Pipe()
                process = self.context.Process(target=_serve, args=(child, *self.names), daemon=True,
                                               name="ogr-infrablock-group")
                self.since = time.monotonic()
                try:
                    process.start()
                except BaseException:  # noqa: BLE001  (no more processes: those made go on)
                    self.reason = self.reason or "create"
                    child.close()
                    parent.close()
                    return
                finally:
                    self.since = None
                child.close()
                if self.stop.is_set():  # given up meanwhile: nobody will take it
                    process.terminate()
                    process.join(1.0)
                    parent.close()
                    return
                self.made.append(_Worker(process, parent))
                self.made_any = True

    def stuck(self, limit: float) -> bool:
        since = self.since
        return since is not None and time.monotonic() - since > limit

    def over(self) -> bool:
        return self.stop.is_set() or not self.thread.is_alive()

    def abandon(self, wake_after: float = 0.0) -> None:
        """Create no more processes, and wake the creation running if it has run for more than ``wake_after`` seconds
        (decision 9; a creation that ends by itself is left to end)."""

        self.stop.set()
        if self.stuck(wake_after) and self.native is not None:
            _wake(self.native)


def _end_all(workers: Sequence[_Worker], graceful: bool) -> None:
    """RF-4, RF-6: told to stop and given :data:`CLOSE_SECONDS` (``graceful``), and then ended, those still alive."""

    live = [w for w in workers if w.state != "lost"]
    if graceful:
        for worker in live:
            with contextlib.suppress(OSError, ValueError):
                worker.conn.send(None)
        deadline = time.monotonic() + CLOSE_SECONDS
        for worker in live:
            worker.process.join(max(0.0, deadline - time.monotonic()))
    for worker in live:
        if worker.process.is_alive():
            worker.process.terminate()
    deadline = time.monotonic() + CLOSE_SECONDS
    for worker in live:
        worker.process.join(max(0.0, deadline - time.monotonic()))
        with contextlib.suppress(OSError):
            worker.conn.close()
        worker.state = "lost"


# ------------------------------------------------------------ the group


@dataclass
class Group:
    """What the group did. ``left``: the numbers of the blocks for this process, in order; ``opened``: the processes
    created; ``lost`` and ``reason``: the processes lost and the key of :data:`REASON_TERMS` of the first; ``alone``:
    why no process was left with blocks still to compute (None: it computed them all); ``fitted``: the processes the
    memory allowed when fewer than ``asked``; ``free``: the free memory (bytes) when it was looked at."""

    left: list = field(default_factory=list)
    opened: int = 0
    lost: int = 0
    reason: str | None = None
    alone: str | None = None
    fitted: int | None = None
    asked: int = 0
    free: int | None = None


def block_seconds(each: float, block: int) -> float:
    """Decision 4: how long a block of ``block`` items taking ``each`` seconds may take before its process is given
    up."""

    return max(BLOCK_SECONDS, BLOCK_TIMES * block * each)


def run_group(initializer: Callable, arguments: tuple, work: Callable, blocks: Sequence, workers: int,
              receive: Callable[[int, object], None], cancelled: Callable[[], bool] = lambda: False,
              limit: float = BLOCK_SECONDS) -> Group:
    """``work(blocks[i])`` for every block in at most ``workers`` processes, each started with
    ``initializer(*arguments)`` (functions of a module: the processes import them by name); ``receive(i, answer)`` as
    each block comes back. ``limit``: the seconds a block may take (:func:`block_seconds`). Raises
    ``CalculationCancelled`` when ``cancelled()`` becomes true; whatever ``receive`` raises goes up too. In both cases,
    and at the end, no process is left (RF-4, RF-6). See the module."""

    from ogr_infrablock.core.project.compute import CalculationCancelled

    asked = min(workers, len(blocks))
    if asked < 2:  # one block: no group is worth its start
        return Group(left=list(range(len(blocks))), asked=asked)
    free = available_memory()
    fitted = workers_that_fit(asked, free)
    group = Group(asked=asked, free=free, fitted=fitted if fitted < asked else None)
    if fitted < 2:  # RF-2: no room for a group
        group.left, group.alone = list(range(len(blocks))), "memory"
        return group
    creator = _Creator(multiprocessing.get_context("spawn"), (name_of(initializer), name_of(work)), fitted)
    hello = bytes(reduction.ForkingPickler.dumps(("init", tuple(arguments))))
    queue = collections.deque(range(len(blocks)))
    tries = [0] * len(blocks)
    here: list[int] = []
    workers_: list[_Worker] = []

    def lose(worker: _Worker, why: str) -> None:
        if worker.state == "lost":
            return
        _end_all([worker], graceful=False)
        group.lost += 1
        group.reason = group.reason or why
        if worker.block is not None:
            index = worker.block
            tries[index] += 1
            if tries[index] >= TRIES:
                here.append(index)
            else:
                queue.appendleft(index)
        worker.block = None

    def listen(worker: _Worker) -> None:
        try:
            while worker.state != "lost" and worker.conn.poll():
                message = worker.conn.recv()
                kind = message[0]
                if kind == "hello":
                    worker.conn.send_bytes(hello)
                elif kind == "ready":
                    worker.state = "idle"
                elif kind == "failed":
                    lose(worker, "start")
                elif kind == "done":
                    worker.state, worker.block = "idle", None
                    receive(message[1], message[2])
                elif kind == "error":
                    worker.state, worker.block = "idle", None
                    here.append(message[1])
        except (EOFError, OSError):
            lose(worker, "start" if worker.state == "starting" else "stopped")

    finished_well = False
    creator.start()
    try:
        while queue or any(w.state == "busy" for w in workers_):
            if cancelled():
                raise CalculationCancelled()
            while creator.made:
                workers_.append(creator.made.popleft())
                group.opened += 1
            if creator.stuck(CREATE_SECONDS):  # RF-3: a creation that does not end is given up
                creator.abandon()
                creator.reason = creator.reason or "create"
            live = [w for w in workers_ if w.state != "lost"]
            if not live:
                if creator.over() and not creator.made:
                    group.alone = group.reason or creator.reason or "create"
                    break
                creator.thread.join(POLL_SECONDS)
                continue
            connection.wait([w.conn for w in live] + [w.process.sentinel for w in live], POLL_SECONDS)
            for worker in live:
                listen(worker)
            now = time.monotonic()
            for worker in live:
                if worker.state == "lost":
                    continue
                if worker.process.exitcode is not None:
                    lose(worker, "start" if worker.state == "starting" else "stopped")
                elif worker.state == "starting" and now - worker.since > START_SECONDS:
                    lose(worker, "start")
                elif worker.state == "busy" and now - worker.since > limit:
                    lose(worker, "late")
            for worker in live:
                if worker.state != "idle" or not queue:
                    continue
                index = queue.popleft()
                try:
                    worker.conn.send((index, blocks[index]))
                except (OSError, ValueError):
                    queue.appendleft(index)
                    lose(worker, "stopped")
                    continue
                worker.state, worker.block, worker.since = "busy", index, time.monotonic()
        group.left = sorted(set(here) | set(queue))
        finished_well = True
    finally:
        # no more processes; a creation that does not end by itself is woken, as often as it takes (the pipe may be
        # written again as it closes)
        creator.abandon(wake_after=WAKE_SECONDS)
        deadline = time.monotonic() + CLOSE_SECONDS
        while creator.thread.is_alive() and time.monotonic() < deadline:
            creator.thread.join(0.1)
            creator.abandon(wake_after=WAKE_SECONDS)
        workers_.extend(creator.made)
        creator.made.clear()
        _end_all(workers_, graceful=finished_well)
    return group


# ------------------------------------------------------------ this process alone (RF-5)


class Alone:
    """RF-5, decision 7: while this process computes ``count`` items alone because of ``reason`` (a key of
    :data:`REASON_TERMS`), the window is told so with the time left — at first ``each`` seconds per item, then what
    each took here — at most every :data:`NOTICE_SECONDS`; and told nothing more at the end."""

    def __init__(self, reason: str, count: int, each: float) -> None:
        self.reason, self.count, self.each = reason, count, each
        self.done = 0
        self.start = time.monotonic()
        self.told = self.start
        self._tell(count * each)

    def _tell(self, seconds: float) -> None:
        from ogr_infrablock.core.messages import Term, say
        from ogr_infrablock.core.project.compute import notice

        reason = Term(REASON_TERMS[self.reason])
        if seconds < 90.0:
            notice(say("processes.left_seconds", reason=reason, seconds=max(1, round(seconds))))
        else:
            notice(say("processes.left_minutes", reason=reason, minutes=round(seconds / 60.0)))

    def step(self) -> None:
        """One more item computed."""

        self.done += 1
        now = time.monotonic()
        if now - self.told < NOTICE_SECONDS or self.done >= self.count:
            return
        self.told = now
        self._tell((now - self.start) / self.done * (self.count - self.done))

    def end(self) -> None:
        from ogr_infrablock.core.project.compute import notice

        notice(None)


class Remaining:
    """Spec 012, decision 48 (R01-13, RF-2): while the group computes ``total`` items, the window is told the time left —
    the items still to compute by what those done since the first block took (the start of the processes does not count),
    from the second block on, at most every :data:`NOTICE_SECONDS`; and nothing more at the end (:meth:`end`)."""

    def __init__(self, total: int, clock: Callable[[], float] = time.monotonic) -> None:
        self.total, self.clock = total, clock
        self.origin: tuple[float, int] | None = None
        self.told: float | None = None

    def step(self, done: int) -> None:
        """A block came back; ``done`` items are computed."""

        from ogr_infrablock.core.messages import say
        from ogr_infrablock.core.project.compute import notice

        now = self.clock()
        if self.origin is None:
            self.origin = (now, done)
            return
        since, first = self.origin
        if done <= first or done >= self.total or (self.told is not None and now - self.told < NOTICE_SECONDS):
            return
        self.told = now
        seconds = (now - since) / (done - first) * (self.total - done)
        if seconds < 90.0:
            notice(say("probabilistic.left_seconds", seconds=max(1, round(seconds))))
        else:
            notice(say("probabilistic.left_minutes", minutes=round(seconds / 60.0)))

    def end(self) -> None:
        from ogr_infrablock.core.project.compute import notice

        if self.told is not None:
            notice(None)


def notes_of(group: Group) -> list:
    """Decision 8: what the result says of the group: fewer processes for the memory, processes lost, and this process
    alone."""

    from ogr_infrablock.core.messages import Term, say

    notes = []
    if group.fitted is not None and group.fitted >= 2:
        free = (group.free or 0) / 2**30
        notes.append(say("processes.memory", free=f"{free:.1f}", count=group.fitted, asked=group.asked))
    if group.lost:
        notes.append(say("processes.lost", count=group.lost, reason=Term(REASON_TERMS[group.reason or "stopped"])))
    if group.alone is not None:
        notes.append(say("processes.alone", reason=Term(REASON_TERMS[group.alone])))
    return notes
