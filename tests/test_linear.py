# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 005, decision 28: the linear programmes are solved in one thread that never ends, so that computing in
threads that end neither closes nor blocks the process."""

from __future__ import annotations

import re
import subprocess
import sys
import threading

from _shared import ROOT

#: the calls of HiGHS from threads that end: 11 processes of 20 crashed or hung with 20 of them before decision 28
_ENDING_THREADS = """
import threading
from ogr_infrablock.core.wedges.ends import search_face
found = []
def solve():
    found.append(search_face([(0, 0), (4, 0), (4, 4), (0, 4)], [(-1, -1), (1, -1), (0, 1)]).bound)
for _ in range(60):
    thread = threading.Thread(target=solve)
    thread.start()
    thread.join()
assert len(found) == 60 and len(set(found)) == 1, found
"""


def _solve():
    from ogr_infrablock.core.linear import linprog

    # the largest h with |x| + h <= 1 and |y| + h <= 1 is 1, at the origin
    return linprog([0.0, 0.0, -1.0], A_ub=[[1, 0, 1], [-1, 0, 1], [0, 1, 1], [0, -1, 1]], b_ub=[1.0] * 4,
                   bounds=[(None, None), (None, None), (0.0, None)], method="highs")


def test_decision28_wedges_computed_in_threads_that_end_neither_close_nor_block_the_process():
    # several processes at once: each one failed about half of the times
    runs = [subprocess.Popen([sys.executable, "-c", _ENDING_THREADS], cwd=ROOT, stdout=subprocess.DEVNULL,
                             stderr=subprocess.PIPE, text=True) for _ in range(4)]
    try:
        for run in runs:
            _out, errors = run.communicate(timeout=60)
            assert run.returncode == 0, (hex(run.returncode & 0xFFFFFFFF), errors)
    finally:
        for run in runs:
            if run.poll() is None:
                run.kill()
                run.communicate()


def test_decision28_every_programme_is_solved_in_the_same_thread_with_its_result_and_its_errors():
    from ogr_infrablock.core import linear

    found = []
    threads = [threading.Thread(target=lambda: found.append(_solve())) for _ in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(30.0)
    assert len(found) == 8 and all(f.status == 0 and abs(f.x[2] - 1.0) < 1e-9 for f in found)
    assert len([t for t in threading.enumerate() if t.name == linear.THREAD_NAME]) == 1
    try:
        linear.linprog([1.0], A_ub=[[1.0, 2.0]], b_ub=[1.0], method="highs")
    except ValueError:
        pass
    else:
        raise AssertionError("an error of the programme must reach whoever asked for it")
    assert _solve().status == 0  # and the thread goes on


def test_decision28_no_other_module_calls_the_solver_of_scipy():
    direct = re.compile(r"\boptimize\.(?:linprog|milp)\(|from scipy\.optimize import[^\n]*\b(?:linprog|milp)\b")
    calls = [path.relative_to(ROOT).as_posix() for path in (ROOT / "ogr_infrablock").rglob("*.py")
             if direct.search(path.read_text(encoding="utf-8"))]
    assert calls == ["ogr_infrablock/core/linear.py"], calls
