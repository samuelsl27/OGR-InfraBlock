# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001, RF-2 and RF-3 (licence): rules 9 and 4 of AGENTS.md over every versioned file.

Rule 9: no versioned file names the company of the reference program, its programs or its file
extensions. Rule 4: every Python file and every YAML file of the continuous integration starts with
the two lines of the suite's licence. Both checks are OGR-CoreBlock's (``ogr_coreblock.testing``),
the same in the three Block repositories: the list of rule 9 is kept there only as fingerprints, and
no line is exempt. The two cases on a made-up folder check that this repository uses them as they
are meant to be used.
"""

from __future__ import annotations

import shutil
import tempfile
import tomllib
from pathlib import Path

from _shared import ROOT
from ogr_coreblock.testing import header, rule9


def test_no_versioned_file_names_the_reference_program():
    files, how = rule9.versioned_files(ROOT)
    assert files, f"no file found ({how})"
    problems, _warnings = rule9.violations(ROOT, files, rule9.binary_metadata)
    assert not problems, "\n".join(problems)


def test_a_forbidden_name_is_found_with_its_line():
    folder = Path(tempfile.mkdtemp(prefix="ogr-infrablock-rule9-"))
    try:
        company = rule9.sample()  # a made-up forbidden name, so this file never carries one
        bad = folder / "notes.md"
        bad.write_text("clean line\nas the " + company + " manual says\n", encoding="utf-8")
        good = folder / "fine.md"
        good.write_text("the joint dip and the sliding direction\n", encoding="utf-8")
        problems, _ = rule9.violations(folder, [bad, good], rule9.binary_metadata)
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    assert len(problems) == 1 and problems[0].startswith("notes.md:2:"), problems


def test_every_code_file_starts_with_the_two_licence_lines():
    files, _ = rule9.versioned_files(ROOT)
    problems = header.header_problems(ROOT, files)
    assert not problems, "\n".join(problems)


def test_a_file_without_both_lines_is_named():
    spdx, copyright_ = header.SPDX, header.COPYRIGHT
    folder = Path(tempfile.mkdtemp(prefix="ogr-infrablock-header-"))
    try:
        (folder / ".github" / "workflows").mkdir(parents=True)
        texts = {"good.py": f"{spdx}\n{copyright_}\nx = 1\n", "bare.py": "x = 1\n",
                 "half.py": f"{spdx}\nx = 1\n", ".github/workflows/ci.yml": "name: tests\n",
                 "notes.md": "no header needed\n"}
        for name, text in texts.items():
            (folder / name).write_text(text, encoding="utf-8")
        problems = header.header_problems(folder, sorted(folder / n for n in texts))
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    assert problems == [f".github/workflows/ci.yml: line 1 is not «{spdx}»", f"bare.py: line 1 is not «{spdx}»",
                        f"half.py: line 2 is not «{copyright_}»"], problems


def test_the_packaging_says_the_licence_as_an_spdx_expression():
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert project["license"] == "AGPL-3.0-or-later", project["license"]
    assert "GNU AFFERO GENERAL PUBLIC LICENSE" in (ROOT / "LICENSE").read_text(encoding="utf-8")[:300]
