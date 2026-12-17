# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The sweep of orientations (spec 013, RF-3 to RF-5, RF-19, RF-21; decisions 3, 10, 16 to 19; plan, «El motor»).

The grid of the settings (``orientation``): trend and plunge, only the trend with the plunge of the axis of the model,
or only the plunge with its trend; in a shaft only the trend, whose plunge is 90 (decision 10). The combinations: every
one of three joints when the box says so and there are more than three, or the one of the model. Each point is the
:func:`~ogr_infrablock.core.wedges.compute.compute_wedges` of the project with that axis and that combination (RF-5:
the deterministic calculation itself), and of each wedge its number keeps the code of its mode and its factor of
safety, required pressure, volume, weight, exposed area and apex height (decision 17). A trend and the same plus 360°
are the same axis: computed once (decision 3); at a plunge of 90° each trend orients the section and is computed.

The points are computed in blocks, here or in a group of processes, as the samples of spec 012 (its decision 16): the
result does not depend on how many processes compute it. Cancel and progress between blocks.

Units of the result: kPa, kN, m, m², m³, degrees.
"""

from __future__ import annotations

import os
import time
from dataclasses import replace
from typing import Callable

import numpy as np
from ogr_coreblock.processes import watch_parent

from ogr_infrablock.core.excavation.model import normalized_trend
from ogr_infrablock.core.joints.combinations import all_combinations
from ogr_infrablock.core.messages import say
from ogr_infrablock.core.orientation.data import NO_WEDGE, VALUES, mode_code
from ogr_infrablock.core.project.compute import CalculationCancelled

#: points per block, and the time below which the points are computed in this process (s) (as spec 012)
BLOCK = 4
INLINE_SECONDS = 2.0
#: decision 19: what the group of processes takes to start (s), for the estimate
POOL_START_SECONDS = 3.0
#: the fewest points a process of the group is given, and the most processes: each takes a second or more to start (it
#: imports numpy, scipy and OGR-CoreBlock) and some 150 MB, so a short sweep is quicker with fewer processes (measured
#: on the development machine, 2026-12-11: 360 points in 9.0 s with 31 processes and 5.8 s with 16) and 31 at once ran
#: out of memory with other programs open
POINTS_PER_WORKER = 24
MAX_WORKERS = 16


def grid(project) -> tuple[str, tuple[float, ...], tuple[float, ...], list]:
    """RF-3, decision 10: the kind of sweep computed, its trends and plunges, and what to say about them."""

    settings = project.section("orientation")
    excavation = project.section("excavation")
    shaft = project.section("analysis").shaft
    axis, notes = settings.axis, []
    if shaft and axis != "trend":
        notes.append(say("orientation.shaft_trend"))
        axis = "trend"
    if axis == "trend_plunge":
        return axis, settings.trend.angles(), settings.plunge.angles(), notes
    if axis == "trend":
        return axis, settings.trend.angles(), (90.0 if shaft else excavation.plunge,), notes
    return axis, (excavation.trend,), settings.plunge.angles(), notes


def combinations_of(project) -> tuple[tuple[int, int, int], ...]:
    """RF-4, decision 31: every combination of three joints with the box and more than three joints, or the model's."""

    joints = project.section("joints")
    if project.section("orientation").all_combinations and joints.count > 3:
        return tuple(tuple(c) for c in all_combinations(joints.count))
    return (tuple(joints.combination),)


def point_project(project, trend: float, plunge: float, combination):
    """RF-5: the project with this axis (the plunge stays in a shaft, whose calculation takes 90°) and combination."""

    excavation = project.section("excavation")
    plunge = excavation.plunge if project.section("analysis").shaft else plunge
    joints = project.section("joints")
    changed = project.with_section("excavation", replace(excavation, trend=normalized_trend(trend), plunge=plunge))
    if tuple(joints.combination) != tuple(combination):
        changed = changed.with_section("joints", replace(joints, combination=tuple(combination)))
    return changed


def extract(wedges, combination) -> tuple[np.ndarray, np.ndarray]:
    """Decision 17: the code of the mode of each wedge number (10,) and its values (6, 10), NaN without a valid wedge."""

    from ogr_coreblock.mechanics import FailureMode

    from ogr_infrablock.core.wedges.compute import MODE_KEYS

    modes = np.full(10, NO_WEDGE, dtype=int)
    values = np.full((len(VALUES), 10), np.nan)
    for wedge in wedges.wedges:
        if not wedge.valid or not 1 <= wedge.number <= 10:
            continue
        slot = wedge.number - 1
        roles = [list(combination).index(j) + 1 for j in wedge.sliding_joints]
        modes[slot] = mode_code(MODE_KEYS.get(FailureMode(wedge.mode), "stable"), roles)
        values[:, slot] = (wedge.fs, wedge.required_pressure, wedge.volume, wedge.weight, wedge.exposed_area,
                           wedge.apex_height)
    return modes, values


def compute_point(project, trend: float, plunge: float, combination):
    """One point of the sweep: (modes, values, failed) — failed when its wedges cannot be computed."""

    from ogr_infrablock.core.wedges.compute import compute_wedges

    try:
        wedges = compute_wedges(point_project(project, trend, plunge, combination))
    except Exception:  # noqa: BLE001  (a point that cannot be computed counts as one without wedges: casos límite)
        return np.full(10, NO_WEDGE, dtype=int), np.full((len(VALUES), 10), np.nan), True
    modes, values = extract(wedges, combination)
    return modes, values, False


# ------------------------------------------------------------ a group of processes (as spec 012, decision 16)

_WORKER: dict = {}


def _start_worker(written: dict, units: str) -> None:
    # Spec 013, change of 2026-12-17 (OGR-CoreBlock 018): first of all, the process ends with the program, however
    # that ends; one that has not installed the watch yet is not watched
    watch_parent()
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    from ogr_infrablock.core.project import compute as _host  # noqa: F401  (registers the analyses)
    from ogr_infrablock.core.project.model import Project
    from ogr_infrablock.core.project.sections import SECTIONS

    _WORKER["project"] = Project(units, {key: SECTIONS[key].read(data, key) for key, data in written.items()})


def _work(block):
    return [(job, *compute_point(_WORKER["project"], trend, plunge, combination))
            for job, trend, plunge, combination in block]


def _in_processes(project, jobs, workers, cancelled, progress, store) -> None:
    import multiprocessing
    from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait

    from ogr_infrablock.core.project.sections import SECTIONS

    written = {key: SECTIONS[key].write(value) for key, value in project.sections.items()}
    blocks = [jobs[i:i + BLOCK] for i in range(0, len(jobs), BLOCK)]
    pool = ProcessPoolExecutor(max_workers=min(workers, len(blocks)), mp_context=multiprocessing.get_context("spawn"),
                               initializer=_start_worker, initargs=(written, project.units))
    done = 0
    finished_well = False
    try:
        pending = {pool.submit(_work, block) for block in blocks}
        while pending:
            if cancelled():
                raise CalculationCancelled()
            finished, pending = wait(pending, timeout=0.2, return_when=FIRST_COMPLETED)
            for future in finished:
                for job, modes, values, failed in future.result():
                    store(job, modes, values, failed)
                    done += 1
                if progress is not None:
                    progress(done, len(jobs))
        finished_well = True
    finally:
        if finished_well:
            pool.shutdown(wait=True)
        else:  # Cancel or an error: no process outlives this one (spec 012, «hallado al implementar (T10)»)
            processes = list(getattr(pool, "_processes", {}).values())
            pool.shutdown(wait=False, cancel_futures=True)
            for process in processes:
                if process.is_alive():
                    process.terminate()
            for process in processes:
                process.join(timeout=2.0)


def _workers(workers: int | None) -> int | None:
    if workers is not None:
        return workers
    from ogr_infrablock.core.probabilistic.engine import _WORKERS

    return _WORKERS.get()


def default_workers(points: int | None = None) -> int:
    """The processes of the group: those of spec 012 (its decision 16), no more than one per
    :data:`POINTS_PER_WORKER` points."""

    from ogr_infrablock.core.probabilistic.engine import default_workers as of_spec_012

    workers = min(of_spec_012(), MAX_WORKERS)
    if points is not None:
        workers = max(2, min(workers, points // POINTS_PER_WORKER))
    return workers


# ------------------------------------------------------------ the sweep


def _key(trend: float, plunge: float, combination) -> tuple:
    return (round(normalized_trend(trend), 9), round(plunge, 9), tuple(combination))


def run(project, cancelled: Callable[[], bool] = lambda: False, progress=None, workers: int | None = None) -> dict:
    """RF-3 to RF-5, RF-19: the result of the sweep of ``project`` (see the module). ``workers``: 1 computes in this
    process; None decides by the time of the first point."""

    axis, trends, plunges, notes = grid(project)
    combinations = combinations_of(project)
    shape = (len(trends), len(plunges), len(combinations))
    modes = np.full(shape + (10,), NO_WEDGE, dtype=int)
    values = np.full((len(VALUES),) + shape + (10,), np.nan)
    failed = np.zeros(shape, dtype=bool)
    # decision 3: a trend and the same plus 360° are one calculation
    first_of: dict[tuple, int] = {}
    points: list[tuple[int, int, int]] = []
    copies: list[tuple[tuple[int, int, int], int]] = []
    jobs = []
    for c, combination in enumerate(combinations):
        for i, trend in enumerate(trends):
            for j, plunge in enumerate(plunges):
                key = _key(trend, plunge, combination)
                if key in first_of:
                    copies.append(((i, j, c), first_of[key]))
                    continue
                first_of[key] = len(points)
                jobs.append((len(points), trend, plunge, combination))
                points.append((i, j, c))
    total = len(jobs)
    stored = np.zeros(total, dtype=bool)

    def store(job, point_modes, point_values, point_failed):
        i, j, c = points[job]
        modes[i, j, c], values[:, i, j, c], failed[i, j, c] = point_modes, point_values, point_failed
        stored[job] = True

    start = time.perf_counter()
    store(jobs[0][0], *compute_point(project, *jobs[0][1:]))
    if progress is not None:
        progress(1, total)
    rest = jobs[1:]
    one = time.perf_counter() - start
    workers = _workers(workers)
    if workers is None:
        workers = 1 if one * len(rest) < INLINE_SECONDS else default_workers(len(rest))
    if rest and workers > 1:
        try:
            _in_processes(project, rest, workers, cancelled,
                          None if progress is None else (lambda done, _all: progress(done + 1, total)), store)
            rest = []
        except CalculationCancelled:
            raise
        except Exception as error:  # noqa: BLE001  (no group of processes: in this one, and said)
            notes.append(say("orientation.serial", reason=type(error).__name__))
            rest = [job for job in rest if not stored[job[0]]]
    for k, (job, trend, plunge, combination) in enumerate(rest):
        if cancelled():
            raise CalculationCancelled()
        store(job, *compute_point(project, trend, plunge, combination))
        if progress is not None:
            progress(total - len(rest) + k + 1, total)
    for (i, j, c), job in copies:
        a, b, d = points[job]
        modes[i, j, c], values[:, i, j, c], failed[i, j, c] = modes[a, b, d], values[:, a, b, d], failed[a, b, d]
    if failed.any():
        notes.append(say("orientation.failed_points", count=int(failed.sum())))
    out = {"axis": axis, "trends": [float(t) for t in trends], "plunges": [float(p) for p in plunges],
           "combinations": [list(c) for c in combinations], "design_fs": float(project.section("analysis").design_fs),
           "mode": modes.tolist(), "failed": failed.tolist(), "notes": [n.as_dict() for n in notes]}
    for k, key in enumerate(VALUES):
        out[key] = values[k].tolist()
    return out


def calculations(project) -> int:
    """RF-21: how many calculations of wedges the sweep makes (orientations × combinations, once each axis)."""

    _axis, trends, plunges, _notes = grid(project)
    combinations = combinations_of(project)
    axes = {_key(t, p, ()) for t in trends for p in plunges}
    return len(axes) * len(combinations)


def estimate(project, workers: int | None = None, one: float | None = None) -> dict:
    """RF-21 (decision 19): the calculations and the seconds they would take: one calculation of the wedges with the
    axis of the model timed (or ``one``, the seconds of one already timed), times the calculations, divided among the
    processes (with their start) when the sweep would use them."""

    from ogr_infrablock.core.wedges.compute import compute_wedges

    count = calculations(project)
    if one is None:
        start = time.perf_counter()
        try:
            compute_wedges(project)
        except Exception:  # noqa: BLE001  (an estimate needs no wedges: the time is what counts)
            pass
        one = time.perf_counter() - start
    serial = one * count
    if workers is None:
        workers = 1 if serial < INLINE_SECONDS else default_workers(count)
    seconds = serial if workers <= 1 else POOL_START_SECONDS + serial / workers
    return {"calculations": count, "seconds": float(seconds), "one": float(one), "workers": int(workers)}
