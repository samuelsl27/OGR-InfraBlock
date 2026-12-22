# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What «Analysis → Input Data...» puts in the project when it is accepted: the data of the excavation of
spec 003 and the joints of spec 004, in one step «Input data» (spec 003, RF-25; spec 004, RF-31, RF-33).

A value that is not valid is refused by its path (``excavation.plunge``, ``joints.combination``) and the
project does not change: nothing is put until everything has been read.
"""

from __future__ import annotations

from typing import Any, Mapping

from ogr_infrablock.api.ops import excavation as excavation_ops
from ogr_infrablock.api.ops import joints as joints_ops
from ogr_infrablock.api.ops.project import project_summary, recompute
from ogr_infrablock.api.workspace import Workspace


def input_data_set(workspace: Workspace, project_id: str, excavation: Mapping[str, Any] | None = None,
                   joints: Mapping[str, Any] | None = None, design_fs: float | None = None,
                   compute: bool | None = None) -> dict:
    """RF-31: ``excavation`` takes what ``excavation_set`` takes (``trend``, ``plunge``, ``length_on``,
    ``length``, ``rock_unit_weight``, ``water_unit_weight``, ``seismic``, ``minimum_size``) and ``joints``
    what ``joints_set`` takes (``joints``, ``combination``, ``properties``); both in one step «Input data». Spec 003,
    decision 21 (R01-11): ``design_fs``, the design factor of safety (> 0, the datum of ``settings_set``), in the same
    step."""

    document = workspace.get(project_id)
    project = document.project
    if design_fs is not None:
        from ogr_infrablock.api.ops.settings import analysis_data
        from ogr_infrablock.core.excavation.model import ANALYSIS

        data = analysis_data(ANALYSIS.write(project.section("analysis")), None, None, design_fs, None, None)
        project = project.with_section("analysis", ANALYSIS.read(data, "analysis"))
    if excavation:
        value, _ = excavation_ops.excavation_value(project, **dict(excavation))
        project = project.with_section("excavation", value)
    if joints:
        project = project.with_section("joints", joints_ops.joints_value(project.section("joints"), **dict(joints)))
    document.edit(excavation_ops.STEPS["input_data"], project)
    recompute(workspace, project_id, compute)
    return {**project_summary(workspace, project_id), "excavation": excavation_ops.describe(document.project),
            "joints": joints_ops.describe(document.project)}
