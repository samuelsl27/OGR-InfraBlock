# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 010, non-functional requirement (decision 24 of the spec; 600 ms until decision 31, R01-36 of the review, made
the search of a wedge on a curved face find the largest): the wedges of the quick-start tutorial scaled by the trace
of J1 (its four perimeter wedges on curved or stepped faces and its two end wedges) are computed in less than 1000
ms, and scaling the four wedges of the square tunnel of the theory manual (two on flat faces, two end ones,
homothetic) adds less than 10 ms each.

Timing tests of the runner of OGR-CoreBlock, measured in a Python of their own as ``test_wedges_timing.py`` does: a
first calculation warms up, then the best of three."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

TIMED = ("test_the_quick_start_tutorial_scaled_by_a_trace_takes_less_than_1000_ms",
         "test_a_homothetic_wedge_adds_less_than_10_ms")
TESTS = Path(__file__).resolve().parent

SCRIPT = """
import sys, time
sys.path.insert(0, {tests!r})
from _reference import MANUAL_SUPPORT_JOINTS, MANUAL_SUPPORT_SECTION
from _wedge_projects import project_with, quick_start
from ogr_infrablock.core.wedges.compute import compute_wedges
from ogr_infrablock.core.wedges.options import Limit, ScaleLimits, Scaling

def best(project):
    compute_wedges(project)
    times = []
    for _ in range(3):
        began = time.perf_counter()
        wedges = compute_wedges(project)
        times.append(time.perf_counter() - began)
    return min(times), wedges

case = {case!r}
if case == "quick_start":
    project = quick_start().with_section("scaling", Scaling(ScaleLimits(trace=(Limit(True, 5.0), Limit(), Limit()))))
    seconds, wedges = best(project)
    assert all(w.scale_factor < 1.0 for w in wedges.wedges)
    print(seconds)
else:
    plain = project_with(MANUAL_SUPPORT_SECTION, [(d, dd, "p1") for d, dd in MANUAL_SUPPORT_JOINTS])
    scaled = plain.with_section("scaling", Scaling(ScaleLimits(volume=Limit(True, 0.1))))
    before, _ = best(plain)
    after, wedges = best(scaled)
    count = sum(1 for w in wedges.wedges if w.scale_factor < 1.0)
    assert count == 4, count
    print((after - before) / count)
"""


def _seconds(case: str) -> float:
    done = subprocess.run([sys.executable, "-c", SCRIPT.format(tests=str(TESTS), case=case)], capture_output=True,
                          text=True, env=dict(os.environ), timeout=120)
    assert done.returncode == 0, done.stderr
    return float(done.stdout.strip().splitlines()[-1])


def test_the_quick_start_tutorial_scaled_by_a_trace_takes_less_than_1000_ms():
    seconds = _seconds("quick_start")
    assert seconds < 1.0, f"the wedges took {seconds * 1000:.0f} ms"


def test_a_homothetic_wedge_adds_less_than_10_ms():
    seconds = _seconds("homothetic")
    assert seconds < 0.01, f"each wedge added {seconds * 1000:.1f} ms"
