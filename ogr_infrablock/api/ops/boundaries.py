# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Read, check, put, move and delete the ground and the truncation surface, and set the planes that bound
the wedges (spec 006, RF-8, RF-9, RF-14, RF-17, RF-24, RF-28; plan, «API»).

A surface is given by its ``kind``, «ground» or «truncation», and its vertices ``[x, y]`` in metres. Every
edit is one named step of the history (English texts of the interface) and recomputes as every operation
does. A surface that is not valid with the section of the project raises
:class:`~ogr_infrablock.core.section.boundaries.SurfaceError` with its reason and the points to mark, and the
project does not change. Distances in metres.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Any, Sequence

from ogr_infrablock.api.ops.project import project_summary, recompute
from ogr_infrablock.api.workspace import ApiError, Workspace
from ogr_infrablock.core.messages import FieldError, Said, Term, say
from ogr_infrablock.core.section.boundaries import (
    BOUNDARIES,
    GROUND,
    KINDS,
    Surface,
    check_surface,
    surface_of,
)

#: the names of the steps of this spec, by what they do (texts of the interface)
STEPS: dict[str, str] = {
    "add_ground": "Add ground surface",
    "change_ground": "Change ground surface",
    "move_ground": "Move ground surface",
    "delete_ground": "Delete ground surface",
    "add_truncation": "Add truncation surface",
    "change_truncation": "Change truncation surface",
    "move_truncation": "Move truncation surface",
    "delete_truncation": "Delete truncation surface",
    "end_planes": "End truncation planes",
    "ground_plane": "End ground plane",
}
#: what each kind of surface is called in a message (texts of the interface)
SURFACE_NAMES: dict[str, str] = {GROUND: "ground surface", "truncation": "truncation surface"}


def _kind(kind: Any) -> str:
    if kind not in KINDS:
        raise FieldError("field.choice", "kind", found=str(kind), allowed=", ".join(KINDS))
    return kind


def _section_vertices(project):
    section = project.section("section")
    return None if section is None else section.vertices


def describe(project) -> dict:
    """What the API says of the surfaces and planes: the part «boundaries» as the file writes it."""

    return BOUNDARIES.write(project.section("boundaries"))


def boundaries_get(workspace: Workspace, project_id: str) -> dict:
    """The ground and truncation surfaces and the end and ground planes that bound the wedges."""

    return {"project_id": project_id, **describe(workspace.get(project_id).project)}


def surface_check(workspace: Workspace, project_id: str, kind: str, vertices: Any, closed: bool = False) -> dict:
    """RF-4, RF-5, RF-31: whether ``vertices`` make a surface of ``kind`` with the section of the project,
    without changing it: the vertices and the notes, or the reason and the points to mark."""

    project = workspace.get(project_id).project
    checked = check_surface(_kind(kind), vertices, closed, _section_vertices(project))
    result: dict[str, Any] = {"valid": checked.surface is not None, "notes": [n.as_dict() for n in checked.notes],
                              "crossings": [[x, y] for x, y in checked.crossings]}
    if checked.surface is None:
        result["message"] = checked.said.as_dict()
    else:
        result["vertices"] = [[x, y] for x, y in checked.surface.vertices]
    return result


def put_surface(workspace: Workspace, project_id: str, kind: str, surface: Surface | None, step: str,
                compute: bool | None, notes: Sequence[Said] = ()) -> dict:
    """Put ``surface`` (None: none) as the surface of ``kind``, in the step ``step``, and recompute."""

    document = workspace.get(project_id)
    boundaries = document.project.section("boundaries")
    before = boundaries.surface(kind)
    changed = replace(boundaries, **{kind: surface})
    document.edit(step, document.project.with_section("boundaries", changed))
    recompute(workspace, project_id, compute)
    return {**project_summary(workspace, project_id), "boundaries": describe(document.project),
            "notes": [n.as_dict() for n in notes], "replaced": before is not None and surface is not None}


def _checked(project, kind: str, vertices: Any, closed: bool):
    checked = check_surface(kind, vertices, closed, _section_vertices(project))
    if checked.surface is None:
        surface_of(kind, vertices, closed, _section_vertices(project))  # raises with the reason and the points
    return checked


def surface_set(workspace: Workspace, project_id: str, kind: str, vertices: Any, closed: bool = False,
                compute: bool | None = None) -> dict:
    """RF-1, RF-8, RF-9: put the surface of ``kind`` the vertices give (open, or ``closed`` for a truncation
    surface), replacing the one there was, in one step «Add …» or «Change …» when there was one."""

    document = workspace.get(project_id)
    kind = _kind(kind)
    checked = _checked(document.project, kind, vertices, closed)
    there = document.project.section("boundaries").surface(kind) is not None
    step = STEPS[("change_" if there else "add_") + kind]
    return put_surface(workspace, project_id, kind, checked.surface, step, compute, checked.notes)


def _surface_in(project, kind: str) -> Surface:
    surface = project.section("boundaries").surface(kind)
    if surface is None:
        raise ApiError(say("surface.none", surface=Term(SURFACE_NAMES[kind])))
    return surface


def surface_move(workspace: Workspace, project_id: str, kind: str, dx: float, dy: float,
                 compute: bool | None = None) -> dict:
    """RF-24: the surface of ``kind`` moved by (dx, dy) metres, in one step «Move …»; refused, with its reason,
    if it no longer fits the section."""

    document = workspace.get(project_id)
    kind = _kind(kind)
    surface = _surface_in(document.project, kind).moved(float(dx), float(dy))
    checked = _checked(document.project, kind, surface.vertices, surface.closed)
    return put_surface(workspace, project_id, kind, checked.surface, STEPS["move_" + kind], compute, checked.notes)


def surface_delete(workspace: Workspace, project_id: str, kind: str, compute: bool | None = None) -> dict:
    """RF-24: the project without the surface of ``kind``, in one step «Delete …»."""

    document = workspace.get(project_id)
    kind = _kind(kind)
    _surface_in(document.project, kind)
    return put_surface(workspace, project_id, kind, None, STEPS["delete_" + kind], compute)


def _planes(workspace: Workspace, project_id: str, changes: dict, step: str, compute: bool | None) -> dict:
    """The planes of ``changes`` ({"near_end_plane": {"on": …}}) changed, read by their path, in one step."""

    document = workspace.get(project_id)
    written = describe(document.project)
    for key, values in changes.items():
        written[key] = {**written[key], **{k: v for k, v in values.items() if v is not None}}
    boundaries = BOUNDARIES.read(written, "boundaries")
    document.edit(step, document.project.with_section("boundaries", boundaries))
    recompute(workspace, project_id, compute)
    return {**project_summary(workspace, project_id), "boundaries": describe(document.project)}


def end_planes_set(workspace: Workspace, project_id: str, near: bool | None = None, near_distance: float | None = None,
                   far: bool | None = None, far_distance: float | None = None, compute: bool | None = None) -> dict:
    """RF-14: the truncation planes of the near and the far end, on or off and their distance from the face
    (metres, 0 or more); what is not given stays. One step «End truncation planes»."""

    return _planes(workspace, project_id, {"near_end_plane": {"on": near, "distance": near_distance},
                                           "far_end_plane": {"on": far, "distance": far_distance}},
                   STEPS["end_planes"], compute)


def ground_plane_set(workspace: Workspace, project_id: str, on: bool | None = None, distance: float | None = None,
                     compute: bool | None = None) -> dict:
    """RF-17: the ground plane at the roof of a vertical shaft, on or off and its distance from the roof face
    (metres, 0 or more). It acts only in a shaft (spec 003). One step «End ground plane»."""

    return _planes(workspace, project_id, {"ground_plane": {"on": on, "distance": distance}}, STEPS["ground_plane"],
                   compute)
