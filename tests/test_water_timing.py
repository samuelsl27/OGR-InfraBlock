# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 007, non-functional requirement: with a water pressure grid of 1000 points and the local thin plate spline,
recomputing the wedges after an edit stays below 400 ms.

As the timing tests of specs 005 and 006, the operation is measured in a Python of its own, as a program that has
just started runs it, after a first one that warms up what is loaded once; the best of three is taken. The grid is
a field of total heads of 40 × 25 points over the default circle of 5 m, which every joint property takes: every
wedge, perimeter and end, carries the interpolated water. Two edits are measured: the axis turned (the grid is
interpolated again on other wedges) and the grid changed (its interpolation is built again)."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

TIMED = ("test_with_a_grid_of_1000_points_an_edit_recomputes_the_wedges_in_less_than_400_ms",)
TESTS = Path(__file__).resolve().parent

SCRIPT = """
import math, sys, time
sys.path.insert(0, {tests!r})
from ogr_infrablock.api.ops import call
from ogr_infrablock.api.workspace import Workspace
workspace = Workspace()
pid = call(workspace, "project_new")["project_id"]
points = [[-20 + 40 * i / 39, -20 + 40 * j / 24, 30 + 0.2 * (-20 + 40 * i / 39) + math.sin(j / 4)]
          for i in range(40) for j in range(25)]
call(workspace, "water_grid_set", project_id=pid, points=points, kind="total_head", method="local_thin_plate_spline")
prop = call(workspace, "joints_get", project_id=pid)["joints"]["properties"][0]
call(workspace, "joints_set", project_id=pid, properties=[{{**prop, "water": {{"type": "grid"}}}}])
turns, grids = [], []
for step in range(4):
    began = time.perf_counter()
    call(workspace, "excavation_set", project_id=pid, trend=10.0 if step % 2 == 0 else 0.0)
    turns.append(time.perf_counter() - began)
    began = time.perf_counter()
    call(workspace, "water_grid_set", project_id=pid,
         points=[[x, y, v + (0.5 if step % 2 == 0 else 0.0)] for x, y, v in points])
    grids.append(time.perf_counter() - began)
wedges = call(workspace, "wedges_get", project_id=pid)["wedges"]
wet = [w["number"] for w in wedges["wedges"] if w["valid"] and all(j["water_force"] > 0 for j in w["joints"])]
assert len(wet) == len([w for w in wedges["wedges"] if w["valid"]]) > 0, wedges["notes"]
print(min(turns[1:]), min(grids[1:]))
"""


def test_with_a_grid_of_1000_points_an_edit_recomputes_the_wedges_in_less_than_400_ms():
    done = subprocess.run([sys.executable, "-c", SCRIPT.format(tests=str(TESTS))], capture_output=True, text=True,
                          env=dict(os.environ), timeout=300)
    assert done.returncode == 0, done.stderr
    turn, grid = (float(v) for v in done.stdout.strip().splitlines()[-1].split())
    assert turn < 0.4, f"turning the axis took {turn * 1000:.0f} ms"
    assert grid < 0.4, f"changing the grid took {grid * 1000:.0f} ms"
