# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 014, non-functional requirement (decision 35): the whole report of the Tutorial 01 (every heading and every
datum of the wedges, with the two calculations of what can only raise the factor of safety, RF-5) is written in less
than 2 s, from a project whose wedges are computed.

A timing test of the runner of OGR-CoreBlock: measured in a Python of its own, as the program that has just started
writes it (as the timing tests of spec 005); the best of three after a first report that loads what is loaded once."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

TIMED = ("test_the_report_of_the_tutorial_01_takes_less_than_2_s",)
TESTS = Path(__file__).resolve().parent

SCRIPT = """
import sys, time
sys.path.insert(0, {tests!r})
from _wedge_projects import quick_start
from ogr_infrablock.api.ops import call
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.core.project.document import Document
from ogr_infrablock.core.wedges.fields import FIELDS
workspace = Workspace()
pid = workspace.add(Document(quick_start()))
call(workspace, "report_set", project_id=pid, fields=[f.key for f in FIELDS])
call(workspace, "wedges_get", project_id=pid)
call(workspace, "report_generate", project_id=pid)
times = []
for _ in range(3):
    began = time.perf_counter()
    text = call(workspace, "report_generate", project_id=pid)["text"]
    times.append(time.perf_counter() - began)
assert "FS without cohesion" in text and "Roof [8]" in text
print(min(times))
"""


def test_the_report_of_the_tutorial_01_takes_less_than_2_s():
    done = subprocess.run([sys.executable, "-c", SCRIPT.format(tests=str(TESTS))], capture_output=True, text=True,
                          env={**os.environ, "PYTHONPATH": str(TESTS.parent)}, timeout=120)
    assert done.returncode == 0, done.stderr
    seconds = float(done.stdout.strip().splitlines()[-1])
    assert seconds < 2.0, f"the report took {seconds:.3f} s"
