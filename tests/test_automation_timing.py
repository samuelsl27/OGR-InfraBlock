# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 015, non-functional requirement (decision 34): a sheet of 100 deterministic cases without field stress (the
Tutorial 01, its axis from 0° to 99°) is computed and written in less than 30 s.

A timing test of the runner of OGR-CoreBlock: measured in a Python of its own, as the program that has just started
does it (as the timing tests of spec 005)."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

TIMED = ("test_a_sheet_of_100_deterministic_cases_takes_less_than_30_s",)
TESTS = Path(__file__).resolve().parent

SCRIPT = """
import shutil, sys, tempfile, time
from pathlib import Path
sys.path.insert(0, {tests!r})
from _wedge_projects import quick_start
from ogr_infrablock.api.ops import call
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.core.project.document import Document
from ogr_infrablock.core.report import xlsx
workspace = Workspace(auto_compute=False)
pid = workspace.add(Document(quick_start()))
folder = Path(tempfile.mkdtemp())
try:
    rows = [["Case", "Trend"], ["key", "excavation.trend"]] + [[str(k), float(k)] for k in range(100)]
    (folder / "cases.xlsx").write_bytes(xlsx.workbook([("Cases", rows)]))
    began = time.perf_counter()
    done = call(workspace, "automation_run", project_id=pid, sheet=str(folder / "cases.xlsx"))
    seconds = time.perf_counter() - began
    assert done["computed"] == 100 and not done["errors"], done
finally:
    shutil.rmtree(folder, ignore_errors=True)
print(seconds)
"""


def test_a_sheet_of_100_deterministic_cases_takes_less_than_30_s():
    done = subprocess.run([sys.executable, "-c", SCRIPT.format(tests=str(TESTS))], capture_output=True, text=True,
                          env={**os.environ, "PYTHONPATH": str(TESTS.parent)}, timeout=300)
    assert done.returncode == 0, done.stderr
    seconds = float(done.stdout.strip().splitlines()[-1])
    assert seconds < 30.0, f"the 100 cases took {seconds:.1f} s"
