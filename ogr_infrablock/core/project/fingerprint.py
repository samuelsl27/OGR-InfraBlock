# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The two fingerprints of a project (spec 001, RF-12, RF-15, RF-19; plan, «Dos huellas»).

- **Of the model**: what a result depends on. Without the unit system, names, colours or display
  (each section leaves out its own). A result whose fingerprint differs is out of date.
- **Of the document**: everything that is saved but the results. «Modified» is this one differing
  from the one saved, so undoing back to the saved state leaves the project unmodified (as OGR FEM2D
  and OGR Data; decision 30).

SHA-256 of the canonical JSON: keys sorted, no spaces, no NaN.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import replace
from typing import Any

from ogr_infrablock.core.project.sections import SECTIONS


def _digest(value: Any) -> str:
    text = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def model_fingerprint(project) -> str:
    return _digest({key: SECTIONS[key].fingerprint_data(value) for key, value in project.sections.items()})


def combinations_fingerprint(project) -> str:
    """What the list of the combination analyzer depends on (spec 005, decision 22): the model with **every** joint
    and without the combination in use. :func:`model_fingerprint` has only the three joints of the combination, so
    choosing another one left the list out of date, and a change of a joint out of it did not."""

    data = {key: SECTIONS[key].fingerprint_data(value) for key, value in project.sections.items() if key != "joints"}
    joints = project.section("joints")
    count = joints.count
    # threes that go over every joint, the last one with joints already seen if ``count`` is not a multiple of three
    threes = [tuple(min(start, count - 2) + k for k in range(3)) for start in range(1, count + 1, 3)]
    data["joints"] = [count, [SECTIONS["joints"].fingerprint_data(replace(joints, combination=c)) for c in threes]]
    return _digest(data)


def document_fingerprint(project) -> str:
    return _digest({"units": project.units,
                    "model": {key: SECTIONS[key].write(value) for key, value in project.sections.items()}})
