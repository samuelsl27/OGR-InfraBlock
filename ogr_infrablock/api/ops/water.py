# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Read and change the grid of water pressures, read one from a text file and export it (spec 007, RF-10, RF-11,
RF-20, RF-21; plan, «API»).

The grid is the part ``water`` of the model: the kind of its values (``pore_pressure`` in kPa, ``total_head`` or
``pressure_head`` in m), the method of interpolation and its points ``[x, y, value]`` (x, y in m). ``water_grid_set``
is one step «Water pressure grid» and recomputes as every operation does; two points at the same place with
different values are refused by their rows and the project does not change. The water of each joint property goes
with the joints (``joints_set``, ``input_data_set``: the key ``water`` of a property).
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import Sequence

from ogr_infrablock.api.ops.project import project_summary, recompute
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.core.messages import ProjectError, say
from ogr_infrablock.core.section.coordinates import read_table, write_rows
from ogr_infrablock.core.water.model import KIND_QUANTITIES, WATER, grid_of

#: the name of the step of this spec (a text of the interface)
STEP = "Water pressure grid"
#: the header of the value of each kind in an exported file, with its internal unit
VALUE_HEADERS = {"pore_pressure": "Pore pressure (kPa)", "total_head": "Total head (m)",
                 "pressure_head": "Pressure head (m)"}


def describe(project) -> dict:
    """What the API says of the grid: the part «water» as the file writes it, with how many points it has and
    the quantity of its values (OGR-CoreBlock 012)."""

    written = WATER.write(project.section("water"))
    grid = written["grid"]
    return {**written, "count": len(grid["points"]), "quantity": KIND_QUANTITIES[grid["kind"]]}


def water_grid_get(workspace: Workspace, project_id: str) -> dict:
    """The grid of water pressures: its kind, method of interpolation and points (x, y, value)."""

    return {"project_id": project_id, **describe(workspace.get(project_id).project)}


def water_grid_set(workspace: Workspace, project_id: str, points: Sequence[Sequence[float]] | None = None,
                   kind: str | None = None, method: str | None = None, compute: bool | None = None) -> dict:
    """RF-10, RF-21: change the points, the kind of value or the method of the grid, any of them, in one step
    «Water pressure grid». A point that repeats another with its value is left out; two at the same place with
    different values are refused."""

    document = workspace.get(project_id)
    current = document.project.section("water").grid
    grid = grid_of(current.kind if kind is None else kind, current.method if method is None else method,
                   [list(p) for p in current.points] if points is None else points)
    document.edit(STEP, document.project.with_section("water", replace(document.project.section("water"),
                                                                       grid=grid)))
    recompute(workspace, project_id, compute)
    return {**project_summary(workspace, project_id), **describe(document.project)}


def water_grid_read(workspace: Workspace, path: str | Path) -> dict:
    """RF-11: the rows «x y value» of a text file separated by commas, semicolons, tabs or spaces (a first line of
    words is a header), as they are written, without touching any project; a line that cannot be read is named."""

    try:
        text = Path(path).read_text(encoding="utf-8-sig", errors="replace")
    except OSError as exc:
        raise ProjectError(say("file.cannot_read", name=Path(path).name, reason=exc.strerror or str(exc))) from exc
    rows = read_table(text, columns=3)
    return {"path": str(path), "points": [list(row) for row in rows], "count": len(rows)}


def water_grid_export(workspace: Workspace, project_id: str, path: str | Path) -> dict:
    """RF-11: the grid in a text file: a header with the units, then «x,y,value» in internal units."""

    grid = workspace.get(project_id).project.section("water").grid
    text = write_rows(grid.points, ("X (m)", "Y (m)", VALUE_HEADERS[grid.kind]))
    try:
        Path(path).write_text(text, encoding="utf-8")
    except OSError as exc:
        raise ProjectError(say("file.cannot_write", name=Path(path).name, reason=exc.strerror or str(exc))) from exc
    return {"path": str(path), "count": grid.count}


def wedge_water_get(workspace: Workspace, project_id: str, number: int) -> dict:
    """Spec 011, RF-17, RF-24: the triangles of the face of each joint of wedge ``number`` (their vertices, centroids
    and areas, global, m and m², where the calculation puts the wedge) with the water pressure at their centroids
    (kPa) and whether its joint has water: what the views draw as contours."""

    from ogr_infrablock.api.workspace import ApiError
    from ogr_infrablock.core.wedges.water import wedge_face_pressures

    faces = wedge_face_pressures(workspace.get(project_id).project, int(number))
    if faces is None:
        raise ApiError(say("wedge.unknown", number=number, numbers="—"))
    return {"project_id": project_id, "number": int(number), "joints": faces}
