# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The engine of the probabilistic analysis (spec 012, RF-9 to RF-13, RF-26; plan, «El motor» and «El resultado»).

The samples of the variables of the project are drawn with OGR-CoreBlock 010 (``Sampling.draw``: Monte Carlo or Latin
Hypercube, the fixed seed or one from the clock, the correlation of c and φ). Each sample is a project with its values
in its data (``variables.sample_project``), and its wedges are those of ``compute_wedges``, as the deterministic ones
(decision 15). Of each, per segment of the section: the largest required pressure, apex height and weight and the least
factor of safety of the valid perimeter wedges that rest on it (decision 21), NaN when none rests on it; and of each end
wedge, its factor of safety, pressure, apex height and weight, NaN when it is not valid. A scaled perimeter wedge counts,
with «location dependent scaling», as the largest wedge of its code scaled to the limits that rests on each segment
(decision 46, the change of 2026-12-18, which replaces decision 20: ``compute_wedges(positions=True)``); without it, the
scaled wedge of the deterministic analysis counts on every segment of the largest wedge.

With every combination (RF-11, decision 19), N // C samples of the variables are drawn and every combination computes
all of them with its three joints; a sample carries its combination and its subsample.

The samples are computed in blocks, in this process or in a group of processes (decision 16): the samples are drawn
here and every block comes back to its place, so the result does not depend on how many processes compute it. Cancel
and progress are read between blocks (RF-9). The group is that of ``core.processes`` (decision 45, the change of
2026-12-18): it cannot stop for ever, uses one thread of BLAS per process, opens only the processes the memory allows,
and a process lost gives its work back to the others; this process alone says so while it computes. Decision 48 (R01-13 of
the review): a block has about a second of samples (1 to 4), the window is told the time left while the group computes
(``processes.Remaining``), and the wedges of a sample are computed without the faces of the views.

Units of the result: kPa (pressure), m (apex height), kN (weight); factors of safety without unit (∞: stable).
"""

from __future__ import annotations

import contextvars
import math
import os
import time
from contextlib import contextmanager
from typing import Callable

import numpy as np
from ogr_coreblock.processes import watch_parent

from ogr_infrablock.core.messages import FieldError, say
from ogr_infrablock.core.processes import Alone, notes_of
from ogr_infrablock.core.probabilistic.model import WARN_SAMPLES
from ogr_infrablock.core.probabilistic.variables import (
    columns_of,
    combinations_in_use,
    refuse_empty,
    sample_project,
    sampling_plan,
    warnings_of,
)
from ogr_infrablock.core.project.compute import CalculationCancelled

#: the data of a segment and of an end wedge in a sample, in their order
SEGMENT_DATA = ("pressure", "depth", "weight", "fs")
END_DATA = ("fs", "pressure", "depth", "weight")
ENDS = ("near", "far")
#: decision 16: samples per block (the most: decision 48), and the time below which the samples are computed in this
#: process (s)
BLOCK = 4
INLINE_SECONDS = 2.0
#: decision 48 (R01-13): the seconds of work a block of the group is made of, by what the first sample took here: with
#: samples of seconds, blocks of 4 leave most processes idle while the last ones end
BLOCK_SECONDS_TARGET = 1.0
#: the most processes of the group
MAX_WORKERS = 31
#: the processes asked for by the caller of the host (the API's «compute»: ``workers``), None to decide
_WORKERS: contextvars.ContextVar = contextvars.ContextVar("probabilistic_workers", default=None)


@contextmanager
def workers_for(workers: int | None):
    """The processes of the probabilistic calculations run inside (decision 16; None: decided by the engine)."""

    token = _WORKERS.set(workers)
    try:
        yield
    finally:
        _WORKERS.reset(token)


def _extract(wedge_set, count: int, location_scaling: bool) -> tuple[np.ndarray, np.ndarray]:
    """Decisions 21, 46: the data of each segment (count × 4) and of each end wedge (2 × 4) of one sample. With
    ``location_scaling``, a wedge with wedges placed on segments (``positions``) counts by them, each on the segments
    where it is the largest (``placed_on``)."""

    segments = np.full((count, len(SEGMENT_DATA)), np.nan)
    ends = np.full((len(ENDS), len(END_DATA)), np.nan)
    placed = {w.number for w in wedge_set.positions} if location_scaling else set()
    rows = [(w, w.segments if location_scaling or not w.extent_segments else w.extent_segments)
            for w in wedge_set.wedges if w.number not in placed]
    rows += [(w, w.placed_on) for w in wedge_set.positions] if location_scaling else []
    for wedge, on in rows:
        if not wedge.valid:
            continue
        if wedge.kind == "end":
            ends[ENDS.index(wedge.end)] = (wedge.fs, wedge.required_pressure, wedge.apex_height, wedge.weight)
            continue
        for segment in on:
            row = segments[segment - 1]
            if math.isfinite(wedge.required_pressure):
                row[0] = wedge.required_pressure if math.isnan(row[0]) else max(row[0], wedge.required_pressure)
            row[1] = wedge.apex_height if math.isnan(row[1]) else max(row[1], wedge.apex_height)
            row[2] = wedge.weight if math.isnan(row[2]) else max(row[2], wedge.weight)
            row[3] = wedge.fs if math.isnan(row[3]) else min(row[3], wedge.fs)
    return segments, ends


def compute_sample(project, columns, values, combination, count: int, location_scaling: bool):
    """The data of one sample: (segments, ends, failed) — failed when its wedges cannot be computed."""

    from ogr_infrablock.core.wedges.compute import compute_wedges

    try:
        # decision 48 (R01-13): without the faces of the views, which the result does not keep
        wedges = compute_wedges(sample_project(project, columns, values, combination), positions=location_scaling,
                                faces=False)
    except Exception:  # noqa: BLE001  (a sample that cannot be computed counts as one without wedges: casos límite)
        return (np.full((count, len(SEGMENT_DATA)), np.nan), np.full((len(ENDS), len(END_DATA)), np.nan), True)
    segments, ends = _extract(wedges, count, location_scaling)
    return segments, ends, False


# ------------------------------------------------------------ a group of processes (decisions 16 and 45)

_WORKER: dict = {}


def _start_worker(written: dict, units: str, columns, count: int, location_scaling: bool) -> None:
    """The project of the group's process, read once from its written form (decision 16). Decision 45: it comes
    through the process's own pipe once it has started (``core.processes``), and its threads of BLAS are limited
    before it starts."""

    # Change of 2026-12-17 (OGR-CoreBlock 018): first of all, the process ends with the program, however that ends;
    # one that has not installed the watch yet is not watched (the group installs it before this, too)
    watch_parent()
    from ogr_infrablock.core.project import compute as _host  # noqa: F401  (registers the analyses)
    from ogr_infrablock.core.project.model import Project
    from ogr_infrablock.core.project.sections import SECTIONS

    _WORKER.update(project=Project(units, {key: SECTIONS[key].read(data, key) for key, data in written.items()}),
                   columns=columns, count=count, location_scaling=location_scaling)


def _work(block):
    """The samples of a block: [(job, segments, ends, failed)]."""

    w = _WORKER
    return [(job, *compute_sample(w["project"], w["columns"], values, combination, w["count"], w["location_scaling"]))
            for job, values, combination in block]


def block_size(each: float) -> int:
    """Decision 48: the samples of a block of the group, those of about :data:`BLOCK_SECONDS_TARGET` taking ``each``
    seconds, between 1 and :data:`BLOCK`."""

    if not (math.isfinite(each) and each > 0.0):
        return BLOCK
    return max(1, min(BLOCK, int(BLOCK_SECONDS_TARGET / each)))


def default_workers() -> int:
    return max(1, min((os.cpu_count() or 2) - 1, MAX_WORKERS))


def _in_processes(project, columns, jobs, count, location_scaling, workers, cancelled, progress, store, each):
    """Decision 45: the jobs in the group of ``core.processes``; the group's report (its blocks left for this
    process among them)."""

    from ogr_infrablock.core.processes import Remaining, block_seconds, run_group
    from ogr_infrablock.core.project.sections import SECTIONS

    written = {key: SECTIONS[key].write(value) for key, value in project.sections.items()}
    size = block_size(each)
    blocks = [jobs[i:i + size] for i in range(0, len(jobs), size)]
    done = 0
    left = Remaining(len(jobs))  # decision 48 (RF-2 of R01-13): the time left, in the window's progress dialog

    def receive(_index, answers) -> None:
        nonlocal done
        for job, segments, ends, failed in answers:
            store(job, segments, ends, failed)
            done += 1
        if progress is not None:
            progress(done, len(jobs))
        left.step(done)

    try:
        group = run_group(_start_worker, (written, project.units, list(columns), count, location_scaling), _work,
                          blocks, workers, receive, cancelled, block_seconds(each, size))
    finally:
        left.end()
    group.left = [job for index in group.left for job in blocks[index]]
    return group


# ------------------------------------------------------------ the analysis


def run(project, cancelled: Callable[[], bool] = lambda: False, progress=None, workers: int | None = None) -> dict:
    """RF-9 to RF-13: the probabilistic result of ``project`` (see the module). ``workers``: 1 computes in this
    process; None decides by the time of the first sample (decision 16)."""

    settings = project.section("probabilistic")
    seed = None if settings.random_seed else settings.seed
    plan, found = sampling_plan(project, seed)
    refuse_empty(found)
    combinations = combinations_in_use(project)
    per_combination = settings.samples // len(combinations)
    if per_combination < 1:
        raise FieldError("probabilistic.too_few_for_combinations", "probabilistic.samples", count=len(combinations))
    drawn = plan.draw(per_combination)
    bad = [i for i, ok in enumerate(drawn.valid) if not ok]
    if bad:  # a distribution OGR-CoreBlock could not sample (checked already: a guard)
        variable = next(v for v in found if drawn.names[bad[0]] in v.columns)
        raise FieldError("distribution.invalid", variable.path, reason=str(int(drawn.code[bad[0]])))
    values = np.asarray(drawn.values, dtype=float)
    columns = tuple(drawn.names)
    count = len(project.section("section").vertices) if project.section("section") is not None else 0
    jobs = [(c * per_combination + i, values[i], combination) for c, combination in enumerate(combinations)
            for i in range(per_combination)]
    total = len(jobs)
    segments = np.full((total, count, len(SEGMENT_DATA)), np.nan)
    ends = np.full((total, len(ENDS), len(END_DATA)), np.nan)
    failed = np.zeros(total, dtype=bool)
    stored = np.zeros(total, dtype=bool)

    def store(job, seg, end, bad_sample):
        segments[job], ends[job], failed[job], stored[job] = seg, end, bad_sample, True

    location = settings.location_scaling
    notes = warnings_of(project, found)
    start = time.perf_counter()
    first = jobs[0]
    store(first[0], *compute_sample(project, columns, first[1], first[2], count, location))
    if progress is not None:
        progress(1, total)
    rest = jobs[1:]
    one = time.perf_counter() - start
    if workers is None:
        workers = _WORKERS.get()
    if workers is None:
        workers = 1 if one * len(rest) < INLINE_SECONDS else default_workers()
    alone = None
    if rest and workers > 1:
        try:
            group = _in_processes(project, columns, rest, count, location, workers, cancelled,
                                  None if progress is None else (lambda done, _all: progress(done + 1, total)), store,
                                  one)
        except CalculationCancelled:
            raise
        except Exception as error:  # noqa: BLE001  (no group of processes: in this one, and said; plan, «Riesgos»)
            notes.append(say("probabilistic.serial", reason=type(error).__name__))
            alone = "create"
            rest = [job for job in rest if not stored[job[0]]]
        else:
            notes.extend(notes_of(group))
            alone = group.alone
            rest = group.left
    # decision 45: this process alone says so, with the time left, in the window's progress dialog
    told = Alone(alone, len(rest), one) if alone is not None and rest else None
    try:
        for job, row, combination in rest:
            if cancelled():
                raise CalculationCancelled()
            store(job, *compute_sample(project, columns, row, combination, count, location))
            if progress is not None:
                progress(int(stored.sum()), total)
            if told is not None:
                told.step()
    finally:
        if told is not None:
            told.end()
    if failed.any():
        notes.append(say("probabilistic.failed_samples", count=int(failed.sum())))
    if total > WARN_SAMPLES:
        notes.append(say("probabilistic.many_samples", count=total))
    if seed is None:
        notes.append(say("probabilistic.random_seed", seed=int(drawn.seed)))
    return {"seed": int(drawn.seed), "method": settings.method, "samples": total, "per_combination": per_combination,
            "columns": columns_of(found), "inputs": values.tolist(),
            "combinations": [list(c) for c in combinations],
            "combination": [c for c in range(len(combinations)) for _ in range(per_combination)],
            "subsample": [i for _ in combinations for i in range(per_combination)],
            "segment_count": count,
            "segments": {key: segments[:, :, k].tolist() for k, key in enumerate(SEGMENT_DATA)},
            "ends": {end: {key: ends[:, e, k].tolist() for k, key in enumerate(END_DATA)} for e, end in enumerate(ENDS)},
            "failed": failed.tolist(), "design_fs": float(project.section("analysis").design_fs),
            "location_scaling": location, "notes": [n.as_dict() for n in notes]}
