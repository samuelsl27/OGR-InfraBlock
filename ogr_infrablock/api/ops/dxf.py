# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Read a 2D DXF, import one of its closed contours as the section, and export the section (spec 002,
RF-26 to RF-30, RF-36). Coordinates go and come in metres; ``unit`` is that of the drawing."""

from __future__ import annotations

from pathlib import Path

from ogr_infrablock.api.ops.section import STEPS, put, section_in
from ogr_infrablock.api.workspace import ApiError, Workspace
from ogr_infrablock.core.messages import FieldError, say
from ogr_infrablock.core.section import dxf
from ogr_infrablock.core.section.model import check, section_of

#: the layer of the section in an exported DXF (RF-30; a file format, the same in every language)
SECTION_LAYER = "SECTION"


def _unit(unit: str) -> str:
    if unit not in dxf.UNITS:
        raise FieldError("field.choice", "unit", found=unit, allowed=", ".join(dxf.UNITS))
    return unit


def _contours(path, unit: str, tolerance: float | None):
    drawing = dxf.read_dxf(Path(path), _unit(unit))
    if tolerance is not None and not tolerance > 0:
        raise FieldError("field.positive", "tolerance")
    return drawing, dxf.contours(drawing, tolerance)


def dxf_read(workspace: Workspace, path: str, unit: str = "m", tolerance: float | None = None) -> dict:
    """RF-26–RF-29: what the DXF at ``path`` gives in ``unit``: each closed contour (its vertices, and
    whether it makes a valid section and why not), the chains left open, the gap when nothing closed,
    what was not read, the unit its header proposes and the tolerance used to join ends."""

    drawing, found = _contours(path, unit, tolerance)
    contours = []
    for points in found.closed:
        checked = check(points)
        entry = {"vertices": [[x, y] for x, y in points], "count": len(points), "valid": checked.section is not None}
        if checked.section is None:
            entry["message"] = checked.said.as_dict()
        contours.append(entry)
    result = {"unit": unit, "units_proposed": drawing.units, "tolerance": found.tolerance, "contours": contours,
              "open": [[[x, y] for x, y in chain] for chain in found.open], "skipped": dict(drawing.skipped),
              "gap": None if found.gap is None else {"distance": found.gap.distance, "a": list(found.gap.a),
                                                     "b": list(found.gap.b)}}
    if not found.closed:
        result["message"] = say("dxf.no_closed").as_dict()
    elif len(found.closed) > 1:
        result["message"] = say("dxf.choose", count=len(found.closed)).as_dict()
    return result


def dxf_import(workspace: Workspace, project_id: str, path: str, contour: int | None = None, unit: str = "m",
               tolerance: float | None = None, compute: bool | None = None) -> dict:
    """RF-26–RF-29: the closed contour number ``contour`` (from 1; it may be left out when there is
    only one) of the DXF at ``path`` as the section, in one step «Import DXF»."""

    workspace.get(project_id)
    _, found = _contours(path, unit, tolerance)
    if not found.closed:
        raise ApiError(say("dxf.no_closed"))
    if contour is None:
        if len(found.closed) > 1:
            raise ApiError(say("dxf.choose", count=len(found.closed)))
        contour = 1
    if isinstance(contour, bool) or not isinstance(contour, int) or not 1 <= contour <= len(found.closed):
        raise FieldError("dxf.no_contour", "contour", number=contour)
    points = found.closed[contour - 1]
    checked = check(points)
    section = section_of(points) if checked.section is None else checked.section
    return put(workspace, project_id, STEPS["dxf"], section, compute, checked.notes)


def dxf_export(workspace: Workspace, project_id: str, path: str) -> dict:
    """RF-30: the section in a DXF R12 at ``path``, closed, in the layer «SECTION»."""

    section = section_in(workspace, project_id)
    dxf.save_dxf(Path(path), {SECTION_LAYER: section.vertices})
    return {"project_id": project_id, "path": str(path), "layers": [SECTION_LAYER]}
