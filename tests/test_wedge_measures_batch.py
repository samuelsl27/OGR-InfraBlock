# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 012, decision 48 (R01-13 of the Revision 01): fewer calls to the core per sample, with the same result.

The wedges of one layout are measured in one call to ``geometry.block`` (``solid.measures_many``): each comes out as
:func:`~ogr_infrablock.core.wedges.solid.measures` gives it alone — the same shapes, the same decisions, its numbers
but for the rounding (the core's sums change their last figure with the size of the batch: decision 48, 1). Checked
against the wedges measured one by one, which is what the validated specs 005, 006, 009 and 010 compare with the
reference (rule 1: the external check stays theirs)."""

from __future__ import annotations

import math
from contextlib import contextmanager
from dataclasses import fields

import numpy as np
from _wedge_projects import cavern, ground_tutorial, scaling_tutorial, spike_sample, tail_project
from test_scaling_positions import _persistence, _roof_bolts

from ogr_infrablock.core.wedges import compute, scaling, solid
from ogr_infrablock.core.wedges.compute import compute_wedges
from ogr_infrablock.core.wedges.solid import Measures, Solid, measures, measures_many

RTOL = 1e-9
ATOL = 1e-12


@contextmanager
def _collected():
    """The solids every ``measures`` of the wedges measures while inside, with their frames."""

    found: list = []
    original, together = solid.measures, solid.measures_many

    def collect(value, frame):
        found.append((value, np.asarray(frame, dtype=float)))
        return original(value, frame)

    def collect_many(values, frame):
        found.extend((value, np.asarray(frame, dtype=float)) for value in values)
        return together(values, frame)

    modules = (solid, scaling, compute)
    saved = [(m.measures, getattr(m, "measures_many", None)) for m in modules]
    for m in modules:
        m.measures = collect
        if hasattr(m, "measures_many"):
            m.measures_many = collect_many
    try:
        yield found
    finally:
        for m, (before, many) in zip(modules, saved):
            m.measures = before
            if many is not None:
                m.measures_many = many


@contextmanager
def _counted():
    """How many calls to ``geometry.block`` the measures make while inside."""

    count = {"calls": 0}
    original = solid.block

    def counting(*args, **kwargs):
        count["calls"] += 1
        return original(*args, **kwargs)

    solid.block = counting
    try:
        yield count
    finally:
        solid.block = original


def _projects():
    return [_roof_bolts(_persistence(scaling_tutorial(0), 1.5)), _persistence(scaling_tutorial(0), 3.0),
            scaling_tutorial(4), ground_tutorial(((25.0, 58.2), (70.0, 58.2))), cavern(), tail_project(60.0, (1, 2, 3))]


def _solids():
    with _collected() as found:
        for project in _projects():
            compute_wedges(project, positions=True)
    return found


def _close(a, b, where: str) -> None:
    if isinstance(a, Solid) or isinstance(b, Solid):
        assert type(a) is type(b), where
        for f in fields(Solid):
            _close(getattr(a, f.name), getattr(b, f.name), where + "." + f.name)
        return
    if isinstance(a, np.ndarray) or isinstance(b, np.ndarray):
        a, b = np.asarray(a), np.asarray(b)
        assert a.shape == b.shape and a.dtype.kind == b.dtype.kind, (where, a.shape, b.shape)
        if a.dtype.kind == "f":
            assert np.allclose(a, b, rtol=RTOL, atol=ATOL, equal_nan=True), where
        else:
            assert np.array_equal(a, b), where
        return
    if isinstance(a, (tuple, list)):
        assert type(a) is type(b) and len(a) == len(b), where
        for i, (x, y) in enumerate(zip(a, b)):
            _close(x, y, f"{where}[{i}]")
        return
    if isinstance(a, dict):
        assert isinstance(b, dict) and set(a) == set(b), where
        for key in a:
            _close(a[key], b[key], f"{where}[{key}]")
        return
    if isinstance(a, float) and isinstance(b, float):
        assert (math.isnan(a) and math.isnan(b)) or math.isclose(a, b, rel_tol=RTOL, abs_tol=ATOL), (where, a, b)
        return
    assert a == b, (where, a, b)


def _same(a: Measures, b: Measures, where: str) -> None:
    for f in fields(Measures):
        if f.name != "core":
            _close(getattr(a, f.name), getattr(b, f.name), where + "." + f.name)


def test_decision48_the_wedges_measured_together_are_those_measured_one_by_one():
    found = _solids()
    assert len(found) > 300
    by_frame: dict[bytes, tuple] = {}
    for value, frame in found:
        by_frame.setdefault(frame.tobytes(), (frame, []))[1].append(value)
    together_cases = 0
    for frame, values in by_frame.values():
        many = measures_many(values, frame)
        for i, (value, batch) in enumerate(zip(values, many)):
            _same(measures(value, frame), batch, f"wedge {i}")
            assert batch.core is not None
        layouts = {(v.layout.kinds, v.layout.parts, v.tol) for v in values}
        together_cases += len(values) - len(layouts)
    assert together_cases > 200  # most wedges share their layout with others


def test_decision48_one_call_to_the_core_per_layout_when_every_wedge_is_measured_whole():
    found = _solids()
    frame = found[0][1]
    values = [v for v, f in found if np.array_equal(f, frame)]
    whole = [v for v, m in zip(values, (measures(v, frame) for v in values)) if not m.failed and m.dropped == 0.0
             and m.solid is v]
    layouts = {(v.layout.kinds, v.layout.parts, v.tol) for v in whole}
    assert len(whole) > len(layouts) > 1
    with _counted() as count:
        measures_many(whole, frame)
    assert count["calls"] == len(layouts)


def test_decision48_a_wedge_with_a_part_that_fails_is_settled_as_when_measured_alone():
    """Spec 005, decision 17 (R01-03): measured again with the fine tolerance, or without a thin part. Since
    OGR-CoreBlock v0.1.23 the tails are measured with the default tolerance (the change of 2026-12-21 of that decision):
    the wedges that still need it are the spike of sample 936 (a thin part left out) and the cavern with the trace of
    its third joint limited (the fine tolerance alone)."""

    from ogr_infrablock.core.wedges.options import Limit, ScaleLimits, Scaling

    limited = Scaling(ScaleLimits(trace=(Limit(), Limit(), Limit(True, 2.0))))
    with _collected() as found:
        compute_wedges(spike_sample())
        compute_wedges(cavern().with_section("scaling", limited))
    settled = [(v, f) for v, f in found if measures(v, f).solid is not v]
    kinds = {measures(v, f).dropped > 0.0 for v, f in settled}
    assert kinds == {True, False}, kinds  # one without a thin part, one with the fine tolerance only
    assert all(measures(v, f).solid.tol == solid.FINE_TOL for v, f in settled)
    for value, frame in settled:
        twin = [value, value]
        for batch in measures_many(twin, frame):
            _same(measures(value, frame), batch, "settled")


def test_decision48_the_support_reads_the_block_the_wedge_was_measured_with():
    """``wedge_loads`` takes the block of the measures instead of computing it again: the same loads, the bolts that act
    and their forces (bit for bit where the wedge was measured alone, but for the rounding of a batch elsewhere)."""

    from dataclasses import replace

    from ogr_infrablock.core.wedges import support

    calls: list = []
    original = compute.wedge_loads

    def keep(context, shape, frame):
        calls.append((context, shape, frame))
        return original(context, shape, frame)

    compute.wedge_loads = keep
    try:
        compute_wedges(_roof_bolts(_persistence(scaling_tutorial(0), 1.5)), positions=True)
    finally:
        compute.wedge_loads = original
    acting = 0
    with _counted_support() as count:
        for context, shape, frame in calls:
            assert shape.size.solid is shape.solid and shape.size.core is not None
            support.wedge_loads(context, shape, frame)
    assert count["calls"] == 0  # every wedge of the support was measured as it is
    for context, shape, frame in calls:
        read = support.wedge_loads(context, shape, frame)
        again = support.wedge_loads(context, replace(shape, size=replace(shape.size, core=None)), frame)
        assert (read is None) == (again is None)
        if read is None:
            continue
        acting += 1
        assert np.allclose(read.active, again.active, rtol=RTOL, atol=ATOL)
        assert np.allclose(read.passive, again.passive, rtol=RTOL, atol=ATOL)
        assert (read.bolts is None) == (again.bolts is None)
        if read.bolts is not None:
            assert read.bolts.count == again.bolts.count
            assert np.allclose(read.bolts.anchored, again.bolts.anchored, rtol=RTOL, atol=ATOL)
    assert acting > 20


@contextmanager
def _counted_support():
    """How many calls to ``geometry.block`` the support makes while inside."""

    from ogr_infrablock.core.wedges import support

    count = {"calls": 0}
    original = support.block

    def counting(*args, **kwargs):
        count["calls"] += 1
        return original(*args, **kwargs)

    support.block = counting
    try:
        yield count
    finally:
        support.block = original


#: decision 48: the calls to ``geometry.block`` one sample of these projects made before this change (counted on
#: 2026-12-20 on the code before it, ``compute_wedges(positions=True)``: those of the measures, the search and the support)
CALLS_BEFORE = {"bolts": 727, "bare": 463}


def test_decision48_a_sample_makes_a_fifth_fewer_calls_to_the_core_at_least():
    """RF-1 of R01-13, measured without the clock (the clock depends on the load of the machine): a sample of the scaling
    tutorial with location dependent scaling, with and without bolts, as the probabilistic analysis computes it."""

    from ogr_infrablock.core.wedges import support

    modules = (solid, scaling, support)
    saved = [m.block for m in modules]
    count = {"calls": 0}

    def counting(original):
        def call(*args, **kwargs):
            count["calls"] += 1
            return original(*args, **kwargs)
        return call

    for m, original in zip(modules, saved):
        m.block = counting(original)
    try:
        for name, project in (("bolts", _roof_bolts(_persistence(scaling_tutorial(0), 1.5))),
                              ("bare", _persistence(scaling_tutorial(0), 3.0))):
            count["calls"] = 0
            compute_wedges(project, positions=True, faces=False)
            assert count["calls"] <= 0.8 * CALLS_BEFORE[name], (name, count["calls"])
    finally:
        for m, original in zip(modules, saved):
            m.block = original
