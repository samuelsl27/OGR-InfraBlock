# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 006, non-functional requirement: adding or moving a surface of 100 vertices on a section of 40 recomputes
the wedges in less than 400 ms.

As the timing tests of spec 005 (``test_wedges_timing.py``), the operation is measured in a Python of its own, as
a program that has just started runs it, after a first one that warms up what is loaded once; the best of three
is taken. The surface is a wavy ground of 100 vertices just above the default circle of 5 m, which cuts its roof
wedge, and a closed truncation surface of 100 vertices round it, which cuts the others: every perimeter wedge is
cut."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

TIMED = ("test_moving_a_surface_of_100_vertices_recomputes_the_wedges_in_less_than_400_ms",)
TESTS = Path(__file__).resolve().parent

SCRIPT = """
import math, sys, time
sys.path.insert(0, {tests!r})
from ogr_infrablock.api.ops import call
from ogr_infrablock.api.workspace import Workspace
workspace = Workspace()
pid = call(workspace, "project_new")["project_id"]
ground = [(-15 + 30 * k / 99, 5.45 + 0.1 * math.sin(k / 3)) for k in range(100)]
ring = [(5.5 * math.cos(2 * math.pi * k / 100), 5.5 * math.sin(2 * math.pi * k / 100)) for k in range(100)]
call(workspace, "surface_set", project_id=pid, kind="truncation", vertices=ring, closed=True)
call(workspace, "surface_set", project_id=pid, kind="ground", vertices=ground)
times = []
for step in range(4):
    began = time.perf_counter()
    call(workspace, "surface_move", project_id=pid, kind="ground", dx=0.0, dy=0.05 if step % 2 == 0 else -0.05)
    times.append(time.perf_counter() - began)
wedges = call(workspace, "wedges_get", project_id=pid)["wedges"]["wedges"]
cut = [w["number"] for w in wedges if w["kind"] == "perimeter" and w["truncated_by"]]
perimeter = [w["number"] for w in wedges if w["kind"] == "perimeter"]
assert cut == perimeter, (cut, perimeter)
print(min(times[1:]))
"""


def test_moving_a_surface_of_100_vertices_recomputes_the_wedges_in_less_than_400_ms():
    done = subprocess.run([sys.executable, "-c", SCRIPT.format(tests=str(TESTS))], capture_output=True, text=True,
                          env=dict(os.environ), timeout=120)
    assert done.returncode == 0, done.stderr
    seconds = float(done.stdout.strip().splitlines()[-1])
    assert seconds < 0.4, f"the move took {seconds * 1000:.0f} ms"
