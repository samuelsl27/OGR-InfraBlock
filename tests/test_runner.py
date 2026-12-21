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
#: the version of the core this repository pins (pyproject.toml)
PINNED = _runner.CONFIG["pinned"]["ogr_coreblock"]


def _core_tree() -> Path | None:
    """A tree of OGR-CoreBlock: the one this process uses (``--dev-core``), or else the clone beside
    this repository in the Block folder (``../../CoreBlock/OGR-CoreBlock``), if there is one."""

    import ogr_coreblock

    used = Path(ogr_coreblock.__file__).resolve().parent.parent
    beside = ROOT.parent.parent / "CoreBlock" / "OGR-CoreBlock"
    for tree in (used, beside):
        if (tree / ".git").exists() and (tree / "ogr_coreblock" / "testing" / "runner.py").is_file():
            return tree
    return None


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
    # the pin is read from pyproject.toml, not written twice; this line moves with it, on purpose
    assert _runner.CONFIG["pinned"] == {"ogr_coreblock": "0.1.24"}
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
    assert f"pinned {PINNED}" in lines[notes[0]] and "not evidence of a version" in lines[notes[0]]


def test_with_the_pinned_core_installed_it_runs_with_no_dev_core_note():
    # The run that counts as evidence of a version (task T32): the core of the environment, no
    # PYTHONPATH, no --dev-core.
    from importlib.metadata import version

    if version("ogr-coreblock") != PINNED:
        raise unittest.SkipTest("the environment has not the pinned core installed")
    done = _on_one_test(["--serial"], pythonpath=None)
    assert done.returncode == 0, done.stdout + done.stderr
    lines = done.stdout.splitlines()
    assert lines[0].startswith(f"tree: {ROOT}"), done.stdout
    assert lines[1].startswith(f"shared: ogr_coreblock {PINNED}"), done.stdout
    assert not any("DEV CORE" in line for line in lines), done.stdout
    assert any("Passed: 1" in line for line in lines), done.stdout


def test_without_dev_core_a_core_that_is_not_the_pinned_one_is_refused():
    # A copy of the core this process uses, saying another version, before it on PYTHONPATH.
    import ogr_coreblock

    folder = Path(tempfile.mkdtemp(prefix="ogr-infrablock-othercore-"))
    try:
        copy = folder / "ogr_coreblock"
        shutil.copytree(Path(ogr_coreblock.__file__).resolve().parent, copy,
                        ignore=shutil.ignore_patterns("__pycache__"))
        init = copy / "__init__.py"
        text = init.read_text(encoding="utf-8")
        init.write_text(text.replace(f'__version__ = "{ogr_coreblock.__version__}"', '__version__ = "9.9.9"'),
                        encoding="utf-8")
        assert runner.declared_version(copy) == "9.9.9"
        done = _on_one_test(["--serial"], pythonpath=str(folder))
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    assert done.returncode == runner.REFUSED, done.stdout + done.stderr
    assert "Not run" in done.stdout and f"is 9.9.9, but this repository pins {PINNED}" in done.stdout, done.stdout
    assert "test_passes" not in done.stdout


def test_a_core_without_the_runner_is_refused_and_says_how_to_go_on():
    # A core older than ogr_coreblock.testing, or none: the wrapper must not pass in silence. A
    # made-up ogr_coreblock without ``testing`` stands before the installed one on PYTHONPATH.
    folder = Path(tempfile.mkdtemp(prefix="ogr-infrablock-oldcore-"))
    try:
        (folder / "ogr_coreblock").mkdir()
        (folder / "ogr_coreblock" / "__init__.py").write_text('__version__ = "0.0.1"\n', encoding="utf-8")
        done = _on_one_test([], pythonpath=str(folder))
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    assert done.returncode == runner.REFUSED, done.stdout + done.stderr
    assert "ogr_coreblock.testing" in done.stderr and "--dev-core" in done.stderr, done.stderr
    assert "test_passes" not in done.stdout
