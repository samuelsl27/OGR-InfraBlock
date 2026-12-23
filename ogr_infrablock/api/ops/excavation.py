# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Read and change the axis and the data of the excavation (spec 003, RF-4, RF-6, RF-8, RF-26).

A change of the trend or the plunge alone is one step «Tunnel axis» (the panel of the axis); any other
is one step «Input data» (the dialog). Every change recomputes as every operation does. A value that is
not valid is refused by its path (``excavation.seismic.coefficient``) and the project does not change.
Values in internal units: degrees, metres, kN, kN/m³.
"""

from __future__ import annotations

from typing import Any, Mapping

from ogr_infrablock.api.ops.project import project_summary, recompute
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.core.excavation.frame import project_axes
from ogr_infrablock.core.excavation.model import EXCAVATION, axis_of
from ogr_infrablock.core.messages import FieldError

#: the names of the steps of this spec (texts of the interface)
STEPS: dict[str, str] = {"axis": "Tunnel axis", "input_data": "Input data"}


def describe(project) -> dict:
    """What the API says of the excavation: its data as the file writes them, the mode, the axis the
    calculation uses and its local axes X, Y, Z in the global axes (x East, y North, z up)."""

    trend, plunge = axis_of(project)
    x, y, z = (list(map(float, row)) for row in project_axes(project))
    return {**EXCAVATION.write(project.section("excavation")), "mode": project.section("analysis").mode,
            "axis": {"trend": trend, "plunge": plunge}, "axes": {"x": x, "y": y, "z": z}}


def excavation_get(workspace: Workspace, project_id: str) -> dict:
    """The axis (trend, plunge in degrees), length, unit weights (kN/m³), seismic force, minimum size and the volume of
    a negligible wedge (m³)."""

    return {"project_id": project_id, **describe(workspace.get(project_id).project)}


def excavation_value(project, trend: float | None = None, plunge: float | None = None,
                     length_on: bool | None = None, length: float | None = None,
                     rock_unit_weight: float | None = None, water_unit_weight: float | None = None,
                     seismic: Mapping[str, Any] | None = None,
                     minimum_size: Mapping[str, Any] | None = None,
                     negligible_volume: float | None = None) -> tuple[Any, str]:
    """The data of the excavation of ``project`` with what is given changed, and the name of the step it
    makes: «Tunnel axis» for the trend or the plunge alone, «Input data» otherwise. A value that is not
    valid is refused by its path; in a vertical shaft the plunge cannot change (RF-8). Also what
    ``input_data_set`` takes (spec 004). ``negligible_volume`` (m³): below it a wedge is not valid (decision 20)."""

    current = project.section("excavation")
    if plunge is not None and project.section("analysis").shaft and plunge != current.plunge:
        raise FieldError("excavation.shaft_plunge", "excavation.plunge")
    data = EXCAVATION.write(current)
    for key, value in (("trend", trend), ("plunge", plunge), ("negligible_volume", negligible_volume)):
        if value is not None:
            data[key] = value
    for group, key, value in (("length", "on", length_on), ("length", "value", length),
                              ("unit_weight", "rock", rock_unit_weight), ("unit_weight", "water", water_unit_weight)):
        if value is not None:
            data[group][key] = value
    for group, changes in (("seismic", seismic), ("minimum_size", minimum_size)):
        if changes is not None:
            data[group] = {**data[group], **{k: list(v) if isinstance(v, tuple) else v for k, v in changes.items()}}
    excavation = EXCAVATION.read(data, "excavation")
    others = (length_on, length, rock_unit_weight, water_unit_weight, seismic, minimum_size, negligible_volume)
    return excavation, STEPS["input_data"] if any(v is not None for v in others) else STEPS["axis"]


def excavation_set(workspace: Workspace, project_id: str, trend: float | None = None, plunge: float | None = None,
                   length_on: bool | None = None, length: float | None = None,
                   rock_unit_weight: float | None = None, water_unit_weight: float | None = None,
                   seismic: Mapping[str, Any] | None = None, minimum_size: Mapping[str, Any] | None = None,
                   negligible_volume: float | None = None, compute: bool | None = None) -> dict:
    """RF-4, RF-26: change what is given, in one step. ``seismic`` and ``minimum_size`` are partial
    (``{"on": True, "coefficient": 0.1}``). In a vertical shaft the plunge cannot change (RF-8). ``negligible_volume``
    (m³, 1e-4 by default): a wedge of less volume is not valid, with the minimum size on or off (decision 20). The
    ``apex_angle`` of ``minimum_size`` is compared with that of each wedge: one with a smaller angle is not valid, even
    if it is large or unstable (decision 23)."""

    document = workspace.get(project_id)
    project = document.project
    excavation, step = excavation_value(project, trend, plunge, length_on, length, rock_unit_weight,
                                        water_unit_weight, seismic, minimum_size, negligible_volume)
    document.edit(step, project.with_section("excavation", excavation))
    recompute(workspace, project_id, compute)
    return {**project_summary(workspace, project_id), "excavation": describe(document.project)}
