# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001, non-functional requirement: from the start to the window with the default project in
less than 5 s on the development PC.

A timing test (runner of OGR-CoreBlock, C-001 RF-29 to RF-31): it runs at the end and on its own, so
the other tests do not slow it down. A fresh process, off screen, quits as soon as its first window
is shown and says how long it took (``OGR_INFRABLOCK_QUIT_AFTER_SHOW``, for the tests only)."""

from __future__ import annotations

import os
import subprocess
import sys
import time

TIMED = ("test_the_program_shows_its_first_window_in_less_than_5_s",)
LIMIT_S = 5.0


def test_the_program_shows_its_first_window_in_less_than_5_s():
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen", OGR_INFRABLOCK_QUIT_AFTER_SHOW="1",
               PYTHONIOENCODING="utf-8")
    began = time.perf_counter()
    done = subprocess.run([sys.executable, "-m", "ogr_infrablock"], capture_output=True, text=True,
                          encoding="utf-8", env=env, timeout=60)
    wall = time.perf_counter() - began
    assert done.returncode == 0, done.stdout + done.stderr
    shown = [line for line in done.stdout.splitlines() if line.startswith("shown after ")]
    assert shown, done.stdout + done.stderr
    seconds = float(shown[0].split()[2])
    assert seconds < LIMIT_S, f"the first window took {seconds:.2f} s (whole process {wall:.2f} s)"
