# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 008, non-functional requirement: the stress analysis of the section with 200 elements and the wedges of the
tutorial of field stress with it take less than 1 s; changing a joint with the analysis of the section already made
(RF-11), less than 400 ms.

As the timing tests of specs 005 to 007, the operations are measured in a Python of its own, as a program that has
just started runs them, after a first one that warms up what is loaded once; the best of three is taken. The
tutorial with 200 elements and 200 sample points of each joint face (the defaults): a new Poisson's ratio makes the
whole analysis of the section again (its matrix too), turning the axis solves it for the field in the new axes, and
changing the dip of a joint only samples its faces again."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

TIMED = ("test_the_stresses_of_the_section_and_the_wedges_take_less_than_1_s_and_a_joint_less_than_400_ms",)
TESTS = Path(__file__).resolve().parent

SCRIPT = """
import sys, time
sys.path.insert(0, {tests!r})
from _reference import STRESS_TUTORIAL_JOINTS, STRESS_TUTORIAL_SECTION
from ogr_infrablock.api.ops import call
from ogr_infrablock.api.workspace import Workspace
workspace = Workspace()
pid = call(workspace, "project_new")["project_id"]
call(workspace, "section_set", project_id=pid, vertices=[list(v) for v in STRESS_TUTORIAL_SECTION])
joints = [{{"dip": dip, "dip_direction": direction, "property": "p1"}} for dip, direction in STRESS_TUTORIAL_JOINTS]
call(workspace, "joints_set", project_id=pid, joints=joints)
call(workspace, "stress_set", project_id=pid, use=True, constant={{"sigma2": 850.0, "sigma3": 750.0}})
analyses, turns, dips = [], [], []
for step in range(4):
    began = time.perf_counter()
    call(workspace, "stress_set", project_id=pid, poisson=0.25 + 0.01 * step)
    analyses.append(time.perf_counter() - began)
    began = time.perf_counter()
    call(workspace, "excavation_set", project_id=pid, trend=120.0 + step)
    turns.append(time.perf_counter() - began)
    joints[0] = {{**joints[0], "dip": 70.0 + (step % 2)}}
    began = time.perf_counter()
    call(workspace, "joints_set", project_id=pid, joints=joints)
    dips.append(time.perf_counter() - began)
wedges = call(workspace, "wedges_get", project_id=pid)["wedges"]
assert wedges["stress"]["acts"] and wedges["stress"]["elements"] == 200, wedges["stress"]
assert any(w["fs_with_stress"] is not None for w in wedges["wedges"])
print(min(analyses[1:]), min(turns[1:]), min(dips[1:]))
"""


def test_the_stresses_of_the_section_and_the_wedges_take_less_than_1_s_and_a_joint_less_than_400_ms():
    done = subprocess.run([sys.executable, "-c", SCRIPT.format(tests=str(TESTS))], capture_output=True, text=True,
                          env=dict(os.environ), timeout=300)
    assert done.returncode == 0, done.stderr
    analysis, turn, dip = (float(v) for v in done.stdout.strip().splitlines()[-1].split())
    assert analysis < 1.0, f"the analysis of the section and the wedges took {analysis * 1000:.0f} ms"
    assert turn < 1.0, f"turning the axis took {turn * 1000:.0f} ms"
    assert dip < 0.4, f"changing a joint took {dip * 1000:.0f} ms"
