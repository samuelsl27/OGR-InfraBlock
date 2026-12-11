# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The analysis «orientation» of the project (spec 013, RF-19; decision 16; plan, «Análisis a demanda»): registered in
the host of the calculation **on demand** (no box in «Project Settings», never computed by «Compute» nor after a change:
the analyzer and the plot of the axis ask for it), long (in the background with Cancel) and stamped with its own
fingerprint: that of the model without the axis (the sweep changes it, and moving the axis from the plot leaves its
result current) and, with every combination, with every joint instead of those of the combination; and the grid of the
sweep (kind, ranges, intervals, the box of every combination) with the angle the axis of the model fixes in a sweep of
one angle. The selection, the datum, the combining, the data of the user and the trace are read from the result."""

from __future__ import annotations

from ogr_infrablock.core.project.compute import Analysis, register
from ogr_infrablock.core.project.fingerprint import _digest
from ogr_infrablock.core.project.sections import SECTIONS

KEY = "orientation"


def fingerprint(project) -> str:
    """Decision 16: what the result of the sweep depends on."""

    from ogr_infrablock.core.orientation.engine import grid
    from ogr_infrablock.core.orientation.model import write_range

    data = {key: SECTIONS[key].fingerprint_data(value) for key, value in project.sections.items()}
    excavation = dict(data["excavation"])
    excavation.pop("trend", None)
    excavation.pop("plunge", None)
    data["excavation"] = excavation
    settings = project.section(KEY)
    if settings.all_combinations:
        joints = SECTIONS["joints"].write(project.section("joints"))
        joints.pop("combination", None)
        data["joints"] = joints
    axis, trends, plunges, _notes = grid(project)
    data[KEY] = {"axis": axis, "trend": write_range(settings.trend), "plunge": write_range(settings.plunge),
                 "all_combinations": settings.all_combinations,
                 "fixed": list(trends) if axis == "plunge" else (list(plunges) if axis == "trend" else None)}
    return _digest(data)


def _compute(project, cancelled, progress) -> dict:
    from ogr_infrablock.core.orientation.engine import run

    return run(project, cancelled, progress)


#: «Tunnel Orientation» is a text of the interface (the window translates it)
ORIENTATION_ANALYSIS = Analysis(KEY, "Tunnel Orientation", _compute, may_be_long=True, default_on=False,
                                fingerprint=fingerprint, on_demand=True)
register(ORIENTATION_ANALYSIS)
