# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 005, non-functional requirement (decision 2, as corrected by the owner on 2026-12-08): the perimeter and
end wedges of a circular section of 200 vertices are computed in less than 600 ms, and those of one of 40 (a
circle as the templates draw it) in less than 100 ms. Almost all the time is ``geometry.block`` of OGR-CoreBlock,
which computes the convex parts one by one: 100 ms with 200 vertices come with the improvement asked of it.

Timing tests of the runner of OGR-CoreBlock: they run at the end and on their own. The calculation is measured
in a Python of its own, as a program that has just started computes it: in the process that has run the whole
suite the same calculation takes up to twice as long (measured on 2026-12-08, serial and parallel, whatever
test ran before), which is the state the suite leaves, not the cost of the calculation. A first calculation
warms up what is loaded once (SciPy's linear programming, NumPy); then the best of three is taken."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

TIMED = ("test_the_wedges_of_a_section_of_200_vertices_take_less_than_600_ms",
         "test_the_wedges_of_a_section_of_40_vertices_take_less_than_100_ms",
         "test_decision14_the_wedges_of_two_intersecting_tunnels_take_less_than_400_ms")
TESTS = Path(__file__).resolve().parent

#: what the Python of its own runs: the default joints on a circle of 5 m, and the best of three in seconds
SCRIPT = """
import math, sys, time
sys.path.insert(0, {tests!r})
from _wedge_projects import project_with
from ogr_infrablock.core.wedges.compute import compute_wedges
n = {vertices}
circle = [(5 * math.cos(2 * math.pi * k / n), 5 * math.sin(2 * math.pi * k / n)) for k in range(n)]
project = project_with(circle, [(45, 180, "p1"), (45, 60, "p1"), (45, 300, "p1")])
compute_wedges(project)
times = []
for _ in range(3):
    began = time.perf_counter()
    wedges = compute_wedges(project)
    times.append(time.perf_counter() - began)
assert len(wedges.wedges) == 8
print(min(times))
"""


#: R01-01 (spec 005, decision 14): the example of two intersecting tunnels, whose end wedges need the branch and
#: bound past the convex hull (21 and 41 linear programmes); before the change its search stopped at 64 programmes
#: of HiGHS each, and 1024 took 0.7 s
RECESSES = """
import sys, time
sys.path.insert(0, {tests!r})
from _wedge_projects import intersecting_tunnels
from ogr_infrablock.core.wedges.compute import compute_wedges
project = intersecting_tunnels()
compute_wedges(project)
times = []
for _ in range(3):
    began = time.perf_counter()
    wedges = compute_wedges(project)
    times.append(time.perf_counter() - began)
assert {{9, 10}} <= {{w.number for w in wedges.wedges}}
print(min(times))
"""


def _seconds(vertices: int, script: str = SCRIPT) -> float:
    done = subprocess.run([sys.executable, "-c", script.format(tests=str(TESTS), vertices=vertices)],
                          capture_output=True, text=True, env=dict(os.environ), timeout=120)
    assert done.returncode == 0, done.stderr
    return float(done.stdout.strip().splitlines()[-1])


def test_the_wedges_of_a_section_of_200_vertices_take_less_than_600_ms():
    seconds = _seconds(200)
    assert seconds < 0.6, f"the wedges took {seconds * 1000:.0f} ms"


def test_the_wedges_of_a_section_of_40_vertices_take_less_than_100_ms():
    seconds = _seconds(40)
    assert seconds < 0.1, f"the wedges took {seconds * 1000:.0f} ms"


def test_decision14_the_wedges_of_two_intersecting_tunnels_take_less_than_400_ms():
    seconds = _seconds(0, RECESSES)
    assert seconds < 0.4, f"the wedges took {seconds * 1000:.0f} ms"
