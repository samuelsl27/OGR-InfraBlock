# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Read and change the field stress, and read the stresses at points of the section and on the joint faces of a
wedge (spec 008, RF-24; decision 26 of the spec; plan, «API»).

The field stress is the part ``stress`` of the model: whether it is used, the type of field, the data of the
constant field (σ1, σ2, σ3 in kPa, compression positive, and the trend and plunge of σ1 and σ3) and of the
gravitational one (the elevation of the ground in m, the trend of the major horizontal stress, its ratios), Poisson's
ratio, the number of boundary elements, of sample points of each joint face and whether only the factor of safety
with stresses is given. ``stress_set`` changes any of them in one step «Field stress» and recomputes as every
operation does; a field that is not one is refused by the path of what fails and the project does not change.
Stresses in kPa, compression positive; points in m.
"""

from __future__ import annotations

from typing import Any, Sequence

import numpy as np
from ogr_coreblock.orientation import line_from_vector

from ogr_infrablock.api.ops.project import project_summary, recompute
from ogr_infrablock.api.workspace import ApiError, Workspace
from ogr_infrablock.core.messages import say
from ogr_infrablock.core.stress.field import stress_context, to_global
from ogr_infrablock.core.stress.model import STRESS
from ogr_infrablock.core.wedges.stress import wedge_face_stresses

#: the name of the step of this spec (a text of the interface)
STEP = "Field stress"


def describe(project) -> dict:
    """What the API says of the field stress: the part «stress» as the file writes it."""

    return {"stress": STRESS.write(project.section("stress"))}


def stress_get(workspace: Workspace, project_id: str) -> dict:
    """The field stress: whether it is used, constant or gravitational, its values (kPa, degrees) and settings."""

    return {"project_id": project_id, **describe(workspace.get(project_id).project)}


def stress_set(workspace: Workspace, project_id: str, use: bool | None = None, type: str | None = None,
               constant: dict | None = None, gravitational: dict | None = None, poisson: float | None = None,
               elements: int | None = None, sample_points: int | None = None, stressed_only: bool | None = None,
               pressures_as_boundary: bool | None = None, compute: bool | None = None) -> dict:
    """RF-2 to RF-6, RF-9, RF-16: change any datum of the field stress in one step «Field stress»; ``constant`` and
    ``gravitational`` change the fields they name and keep the others."""

    document = workspace.get(project_id)
    data = STRESS.write(document.project.section("stress"))
    for key, value in (("use", use), ("type", type), ("poisson", poisson), ("elements", elements),
                       ("sample_points", sample_points), ("stressed_only", stressed_only),
                       ("pressures_as_boundary", pressures_as_boundary)):
        if value is not None:
            data[key] = value
    for key, value in (("constant", constant), ("gravitational", gravitational)):
        if value is not None:
            data[key] = {**data[key], **dict(value)} if isinstance(value, dict) else value
    value = STRESS.read(data, "stress")
    document.edit(STEP, document.project.with_section("stress", value))
    recompute(workspace, project_id, compute)
    return {**project_summary(workspace, project_id), **describe(document.project)}


def _acting(workspace: Workspace, project_id: str):
    project = workspace.get(project_id).project
    if project.section("section") is None:
        raise ApiError(say("stress.no_section"))
    context = stress_context(project)
    if not context.acts:
        raise ApiError(context.reason or say("stress.not_used"))
    return project, context


def _principal(tensor: np.ndarray) -> list[dict[str, float]]:
    """σ1, σ2, σ3 of a global tensor with the trend and plunge of their lines (plunge downwards, 0 to 90°)."""

    values, vectors = np.linalg.eigh(tensor)
    out = []
    for k in (2, 1, 0):
        vector = vectors[:, k] * (-1.0 if vectors[2, k] > 0.0 else 1.0)
        line = line_from_vector(vector)
        out.append({"value": float(values[k]), "trend": float(np.asarray(line.trend).reshape(-1)[0]),
                    "plunge": float(np.asarray(line.plunge).reshape(-1)[0])})
    return out


def stress_at(workspace: Workspace, project_id: str, points: Sequence[Sequence[float]]) -> dict:
    """RF-24: the stresses at points ``[x, y]`` of the section (m): the tensor in the local axes (x, y in the
    section, z along the axis) and in the global ones (East, North, up), and the principal stresses with the trend
    and plunge of their lines; None for a point inside the excavation."""

    _, context = _acting(workspace, project_id)
    xy = np.asarray(points, dtype=float).reshape(-1, 2)
    local = context.local(xy)
    world = to_global(context.frame, local)
    out: list[Any] = []
    for row in range(len(xy)):
        if not np.isfinite(local[row]).all():
            out.append(None)
            continue
        out.append({"point": xy[row].tolist(), "local": local[row].tolist(), "global": world[row].tolist(),
                    "principal": _principal(world[row])})
    return {"project_id": project_id, "elements": context.elements, "stresses": out}


def wedge_stress_get(workspace: Workspace, project_id: str, number: int) -> dict:
    """RF-24: the triangles of the face of each joint of the perimeter wedge ``number`` (their vertices, centroids
    and areas, global, m and m²) with the normal and shear stress on its joint, σ1, σ3 and σx, σy, τxy in the plane
    of the section (kPa, compression positive): what the views of spec 011 draw."""

    project, context = _acting(workspace, project_id)
    faces = wedge_face_stresses(project, int(number), context)
    if faces is None:
        raise ApiError(say("stress.not_perimeter", number=number))
    return {"project_id": project_id, "number": int(number), "joints": faces}
