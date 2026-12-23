# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Read a 2D DXF, import one of its closed contours as the section, and export the section (spec 002,
RF-26 to RF-30, RF-36); import a polyline as the ground or the truncation surface and export them in their
layers (spec 006, RF-24, RF-30); its polylines as drawing guides (RF-38). Coordinates go and come in metres; ``unit`` is that of the drawing."""

from __future__ import annotations

from pathlib import Path

from ogr_infrablock.api.ops.project import project_summary
from ogr_infrablock.api.ops.section import STEPS, put, section_in
from ogr_infrablock.api.workspace import ApiError, Workspace
from ogr_infrablock.core.messages import FieldError, say
from ogr_infrablock.core.section import dxf
from ogr_infrablock.core.section.boundaries import GROUND, TRUNCATION
from ogr_infrablock.core.section.model import check, section_of

#: the layer of the section in an exported DXF (RF-30; a file format, the same in every language)
SECTION_LAYER = "SECTION"
#: the layers of the surfaces (spec 006, RF-24)
SURFACE_LAYERS = {GROUND: "GROUND_SURFACE", TRUNCATION: "TRUNCATION_SURFACE"}
#: what an import may be (spec 006, RF-30)
TARGETS = ("section", GROUND, TRUNCATION)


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

    # spec 006, decision 19 (R01-09, RF-6): also the layers of each contour and polyline and the target they propose
    # (``target_proposed``, None when they say none or several); importing still takes its target as given. Said here
    # and not in the docstring, which is the description of the tool of the MCP server (spec 015, decision 47)

    drawing, found = _contours(path, unit, tolerance)
    contours = []
    for index, points in enumerate(found.closed):
        checked = check(points)
        entry = {"vertices": [[x, y] for x, y in points], "count": len(points), "valid": checked.section is not None,
                 "layers": list(found.closed_layers[index])}
        if checked.section is None:
            entry["message"] = checked.said.as_dict()
        contours.append(entry)
    result = {"unit": unit, "units_proposed": drawing.units, "tolerance": found.tolerance, "contours": contours,
              "open": [[[x, y] for x, y in chain] for chain in found.open], "skipped": dict(drawing.skipped),
              "gap": None if found.gap is None else {"distance": found.gap.distance, "a": list(found.gap.a),
                                                     "b": list(found.gap.b)},
              # spec 006, decision 19 (R01-09, RF-6): the layers of each open polyline and the target they propose
              "open_layers": [list(layers) for layers in found.open_layers],
              "target_proposed": dxf.proposed_target(found)}
    if not found.closed:
        result["message"] = say("dxf.no_closed").as_dict()
    elif len(found.closed) > 1:
        result["message"] = say("dxf.choose", count=len(found.closed)).as_dict()
    return result


def _number(value, count: int, path: str, code: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= count:
        raise FieldError(code, path, number=value)
    return value


def _surface_import(workspace: Workspace, project_id: str, found, target: str, contour: int | None,
                    chain: int | None, compute: bool | None) -> dict:
    """Spec 006, RF-30: the open chain number ``chain`` (or, for a truncation surface, the closed contour
    ``contour``) as the surface ``target``, checked as when it is drawn, in one step «Import DXF»."""

    from ogr_infrablock.api.ops.boundaries import _checked, put_surface

    if contour is not None and chain is not None:
        raise FieldError("dxf.one_piece", "chain")
    if contour is not None:
        if target == GROUND:
            raise FieldError("surface.ground_closed_dxf", "contour")
        points, closed = found.closed[_number(contour, len(found.closed), "contour", "dxf.no_contour") - 1], True
    else:
        if chain is None:
            if len(found.open) != 1:
                raise ApiError(say("dxf.choose_chain", count=len(found.open)))
            chain = 1
        points, closed = found.open[_number(chain, len(found.open), "chain", "dxf.no_chain") - 1], False
    project = workspace.get(project_id).project
    checked = _checked(project, target, points, closed)
    return put_surface(workspace, project_id, target, checked.surface, STEPS["dxf"], compute, checked.notes)


def dxf_import(workspace: Workspace, project_id: str, path: str, contour: int | None = None, unit: str = "m",
               tolerance: float | None = None, compute: bool | None = None, target: str = "section",
               chain: int | None = None) -> dict:
    """RF-26–RF-29: the closed contour number ``contour`` (from 1; it may be left out when there is
    only one) of the DXF at ``path`` as the section, in one step «Import DXF». Spec 006, RF-30: with
    ``target`` «ground» or «truncation», the open chain number ``chain`` (from 1; it may be left out when
    there is only one) or, for a truncation surface, a closed ``contour``, as that surface."""

    workspace.get(project_id)
    if target not in TARGETS:
        raise FieldError("field.choice", "target", found=str(target), allowed=", ".join(TARGETS))
    _, found = _contours(path, unit, tolerance)
    if target != "section":
        return _surface_import(workspace, project_id, found, target, contour, chain, compute)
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


#: spec 002, decision 35 (R01-35): how a guide is drawn: thin and gray, legible on both themes and apart from the section
GUIDE_STYLE = {"colour": "#808080", "width": 1.0}


def _chosen(numbers, count: int, path: str, code: str) -> list[int]:
    if not isinstance(numbers, (list, tuple)):
        raise FieldError(code, path, number=numbers)
    return [_number(value, count, f"{path}[{k}]", code) - 1 for k, value in enumerate(numbers)]


def dxf_guides(workspace: Workspace, project_id: str, path: str, contours: list[int] | None = None,
               chains: list[int] | None = None, unit: str = "m", tolerance: float | None = None) -> dict:
    """RF-38: the polylines of the DXF at ``path`` as drawing guides: annotations of the view of the section that
    points snap to and no analysis uses, in one step «Import DXF guides»; ``contours`` and ``chains`` are the numbers
    (from 1) of the closed contours and open chains of dxf_read to take, all of them when neither is given."""

    from dataclasses import replace

    from ogr_infrablock.core.views.model import Annotation, Style

    document = workspace.get(project_id)
    _, found = _contours(path, unit, tolerance)
    if not found.closed and not found.open:
        raise ApiError(say("dxf.no_guides"))
    if contours is None and chains is None:
        contours, chains = range(1, len(found.closed) + 1), range(1, len(found.open) + 1)
        contours, chains = list(contours), list(chains)
    closed = _chosen(contours or [], len(found.closed), "contours", "dxf.no_contour")
    opened = _chosen(chains or [], len(found.open), "chains", "dxf.no_chain")
    if not closed and not opened:
        raise ApiError(say("dxf.guides_none"))
    style = Style(**GUIDE_STYLE)
    guides = tuple(Annotation("polygon", found.closed[k], style=style) for k in dict.fromkeys(closed))
    guides += tuple(Annotation("polyline", found.open[k], style=style) for k in dict.fromkeys(opened))
    views = document.project.section("views")
    document.edit(STEPS["dxf_guides"], document.project.with_section(
        "views", replace(views, annotations=views.annotations + guides)))
    first = len(views.annotations) + 1
    return {**project_summary(workspace, project_id), "count": len(guides),
            "numbers": list(range(first, first + len(guides)))}


def dxf_export(workspace: Workspace, project_id: str, path: str) -> dict:
    """RF-30: the section in a DXF R12 at ``path``, closed, in the layer «SECTION»; spec 006, RF-24: and the
    surfaces there are, in the layers «GROUND_SURFACE» (open) and «TRUNCATION_SURFACE» (open or closed)."""

    section = section_in(workspace, project_id)
    boundaries = workspace.get(project_id).project.section("boundaries")
    layers = {SECTION_LAYER: section.vertices}
    open_layers = []
    for kind in (GROUND, TRUNCATION):
        surface = boundaries.surface(kind)
        if surface is not None:
            layers[SURFACE_LAYERS[kind]] = surface.vertices
            if not surface.closed:
                open_layers.append(SURFACE_LAYERS[kind])
    dxf.save_dxf(Path(path), layers, open_layers)
    return {"project_id": project_id, "path": str(path), "layers": list(layers)}
