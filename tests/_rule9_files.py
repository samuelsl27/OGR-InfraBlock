# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 014, decision 31: the files a project writes (the report, the exports) name no program of the reference (rule
9), checked with the check of OGR-CoreBlock on a temporary folder, which must also find its made-up name planted."""

from __future__ import annotations

from pathlib import Path

from ogr_coreblock.testing import rule9


def problems(folder: Path) -> list[str]:
    """The names of rule 9 found in the files of ``folder`` (their text and, binary ones, their metadata); the check
    is shown to work by planting its made-up name in a copy."""

    folder = Path(folder)
    files = sorted(p for p in folder.rglob("*") if p.is_file())
    found, _warnings = rule9.violations(folder, files, rule9.binary_metadata)
    planted = folder / "planted.txt"
    planted.write_text("x " + rule9.sample() + " y", encoding="utf-8")
    caught, _ = rule9.violations(folder, [planted], rule9.binary_metadata)
    planted.unlink()
    assert caught, "the check of rule 9 did not find its own made-up name"
    return found
