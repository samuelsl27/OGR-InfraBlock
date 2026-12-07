# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001, RF-1: the test runner is OGR-CoreBlock's (``ogr_coreblock.testing.runner``), through a
thin wrapper that says what this repository is.

The wrapper is run in a process of its own on a folder with one passing test, so the suite does not
run itself. The variable a ``--dev-core`` run leaves for the processes it starts is taken out, so
each case measures what the wrapper does on its own."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import _runner
from ogr_coreblock.testing import runner

TESTS = Path(__file__).resolve().parent
ROOT = TESTS.parent
WRAPPER = TESTS / "_runner.py"


def _core_tree() -> Path | None:
    """The OGR-CoreBlock tree this process uses, if it is a tree (``--dev-core``)."""

    import ogr_coreblock

    tree = Path(ogr_coreblock.__file__).resolve().parent.parent
    return tree if (tree / ".git").exists() else None


def _run(args: list[str], pythonpath: str | None) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", runner.DEV_CORE_VARIABLE)}
    if pythonpath is not None:
        env["PYTHONPATH"] = pythonpath
    env["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run([sys.executable, str(WRAPPER), *args], capture_output=True, text=True,
                          encoding="utf-8", env=env, timeout=120)


def _one_test_folder() -> Path:
    folder = Path(tempfile.mkdtemp(prefix="ogr-infrablock-runner-"))
    (folder / "test_one.py").write_text("def test_passes():\n    assert True\n", encoding="utf-8")
    return folder


def _on_one_test(args: list[str], pythonpath: str | None) -> subprocess.CompletedProcess:
    folder = _one_test_folder()
    try:
        return _run([*args, "--tests", str(folder)], pythonpath)
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def test_the_wrapper_says_what_this_repository_is():
    assert _runner.CONFIG["own"] == ("ogr_infrablock",)
    assert _runner.CONFIG["shared"] == ("ogr_coreblock",)
    # the pin is read from pyproject.toml, not written twice
    assert _runner.CONFIG["pinned"] == {"ogr_coreblock": "0.1.0"}
    assert _runner.CONFIG["label"] == "ogr-infrablock"


def test_with_dev_core_it_runs_and_says_so_before_the_first_test_and_after_the_totals():
    tree = _core_tree()
    if tree is None:
        raise unittest.SkipTest("not run against an OGR-CoreBlock tree (--dev-core)")
    done = _on_one_test(["--dev-core", "--serial"], pythonpath=str(tree))
    assert done.returncode == 0, done.stdout + done.stderr
    lines = done.stdout.splitlines()
    assert lines[0].startswith(f"tree: {ROOT}"), done.stdout
    assert any(line.startswith("shared: ogr_coreblock") and str(tree) in line for line in lines), done.stdout
    notes = [i for i, line in enumerate(lines) if line.startswith("DEV CORE")]
    first_test = next(i for i, line in enumerate(lines) if "test_passes" in line)
    totals = [i for i, line in enumerate(lines) if "Passed: 1" in line]
    assert len(notes) == 2 and totals, done.stdout
    assert notes[0] < first_test < totals[0] < notes[1], done.stdout
    assert "pinned 0.1.0" in lines[notes[0]] and "not evidence of a version" in lines[notes[0]]


def test_without_dev_core_a_core_that_is_not_the_pinned_one_is_refused():
    tree = _core_tree()
    if tree is None:
        raise unittest.SkipTest("not run against an OGR-CoreBlock tree (--dev-core)")
    import ogr_coreblock

    if ogr_coreblock.__version__ == "0.1.0":
        raise unittest.SkipTest("the core's tree already says 0.1.0, the pinned version")
    done = _on_one_test(["--serial"], pythonpath=str(tree))
    assert done.returncode == runner.REFUSED, done.stdout + done.stderr
    assert "Not run" in done.stdout and "pins 0.1.0" in done.stdout, done.stdout
    assert "test_passes" not in done.stdout


def test_without_the_core_it_is_refused_and_says_how_to_go_on():
    # Without PYTHONPATH the program sees only the installed core: none until v0.1.0 is pinned
    # (installed with --no-deps). The wrapper must not pass in silence.
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    has_it = subprocess.run([sys.executable, "-c", "import ogr_coreblock.testing.runner"],
                            capture_output=True, env=env, timeout=60).returncode == 0
    if has_it:
        raise unittest.SkipTest("the installed core has ogr_coreblock.testing (task T32)")
    done = _on_one_test([], pythonpath=None)
    assert done.returncode == runner.REFUSED, done.stdout + done.stderr
    assert "--dev-core" in done.stderr and "test_passes" not in done.stdout
