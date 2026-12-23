# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Read, put, replace and delete the section of the excavation, from a list of vertices or a template,
and check vertices without a project (spec 002, RF-11, RF-15, RF-18–RF-22, RF-31, RF-34, RF-36).

Every edit is one named step of the history (the names are English texts of the interface, as the
one of spec 001) and recomputes as every operation does. A section that is not valid raises
:class:`~ogr_infrablock.core.section.model.SectionError` with its reason and its crossings, and the
project does not change. Vertices go and come in metres, ``[x, y]``.
"""

from __future__ import annotations

from typing import Any, Sequence

from ogr_infrablock.api.ops.project import project_summary, recompute
from ogr_infrablock.api.workspace import ApiError, Workspace
from ogr_infrablock.core.messages import Said, say
from ogr_infrablock.core.section import templates
from ogr_infrablock.core.section.model import Section, check, section_of

#: the names of the steps of this spec, by what they do (texts of the interface)
STEPS: dict[str, str] = {
    "set": "Add section",
    "template": "Section template",
    "delete": "Delete section",
    "add_vertex": "Add vertex",
    "move": "Move vertices",
    "delete_vertices": "Delete vertices",
    "simplify": "Simplify boundary",
    "cleanup": "Geometry cleanup",
    "dxf": "Import DXF",
    "dxf_guides": "Import DXF guides",
}


def describe(section: Section | None) -> dict | None:
    """What the API says of a section: its vertices in order (vertex n is the n-th, RF-22), how
    many, its area and its perimeter."""

    if section is None:
        return None
    return {"vertices": [[x, y] for x, y in section.vertices], "count": section.count, "area": section.area,
            "perimeter": section.perimeter}


def _notes(notes: Sequence[Said]) -> list[dict]:
    return [note.as_dict() for note in notes]


def section_in(workspace: Workspace, project_id: str) -> Section:
    """The section of the project, or :class:`ApiError` when it has none (RF-33)."""

    section = workspace.get(project_id).project.section("section")
    if section is None:
        raise ApiError(say("section.none"))
    return section


def put(workspace: Workspace, project_id: str, step: str, section: Section | None, compute: bool | None,
        notes: Sequence[Said] = ()) -> dict:
    """Put ``section`` in the project as the step ``step`` and recompute; the summary, the section
    and the notes."""

    document = workspace.get(project_id)
    before = document.project.section("section")
    document.edit(step, document.project.with_section("section", section))
    recompute(workspace, project_id, compute)
    return {**project_summary(workspace, project_id), "section": describe(section), "notes": _notes(notes),
            "replaced": before is not None and section is not None and before != section}


def section_get(workspace: Workspace, project_id: str) -> dict:
    """The section of the excavation: its vertices (x, y in metres, local axes), area and checks."""

    return {"project_id": project_id, "section": describe(workspace.get(project_id).project.section("section"))}


def section_check(workspace: Workspace, vertices: Any) -> dict:
    """Whether ``vertices`` make a section, without touching any project: the canonical vertices and
    the notes, or the reason and the points where it crosses itself (RF-18–RF-22, RF-34)."""

    checked = check(vertices)
    result: dict[str, Any] = {"valid": checked.section is not None, "notes": _notes(checked.notes),
                              "crossings": [[x, y] for x, y in checked.crossings]}
    if checked.section is not None:
        result["vertices"] = describe(checked.section)["vertices"]
    else:
        result["message"] = checked.said.as_dict()
    return result


def section_set(workspace: Workspace, project_id: str, vertices: Any, compute: bool | None = None) -> dict:
    """RF-3–RF-7, RF-11: put the section ``vertices`` give, replacing the one there was, in one step
    «Add section»."""

    checked = check(vertices)
    section = section_of(vertices) if checked.section is None else checked.section
    return put(workspace, project_id, STEPS["set"], section, compute, checked.notes)


def section_template(workspace: Workspace, project_id: str, kind: str, centre: Sequence[float] | None = None,
                     radius: float | None = None, depth: float | None = None, width: float | None = None,
                     wall: float | None = None, segments: int | None = None, compute: bool | None = None) -> dict:
    """RF-31: the template ``kind`` (circular, horseshoe, d_shaped) with its dimensions, in one step
    «Section template»."""

    section = templates.template(kind, centre=tuple(centre) if centre is not None else None, radius=radius,
                                 depth=depth, width=width, wall=wall, segments=segments)
    return put(workspace, project_id, STEPS["template"], section, compute)


def section_delete(workspace: Workspace, project_id: str, compute: bool | None = None) -> dict:
    """RF-15: the project without a section, in one step «Delete section», and without the support installed on it
    (spec 009, RF-28, decision 22: its properties stay)."""

    section_in(workspace, project_id)
    document = workspace.get(project_id)
    support = document.project.section("support")
    document.edit(STEPS["delete"], document.project.with_section("section", None)
                  .with_section("support", support.without_installed()))
    recompute(workspace, project_id, compute)
    return {**project_summary(workspace, project_id), "section": describe(None), "notes": [], "replaced": False}


# ------------------------------------------------------------ vertices (T10: RF-12–RF-14, RF-16, RF-17)


def _numbers(section: Section, numbers: Sequence[int]) -> list[int]:
    """The vertex numbers (from 1, RF-22) as indices, or :class:`FieldError` naming one that is not."""

    from ogr_infrablock.core.messages import FieldError

    indices = []
    for number in numbers:
        if isinstance(number, bool) or not isinstance(number, int) or not 1 <= number <= section.count:
            raise FieldError("section.no_vertex", "vertices", number=number)
        indices.append(number - 1)
    return sorted(set(indices))


def section_add_vertex(workspace: Workspace, project_id: str, x: float, y: float,
                       compute: bool | None = None) -> dict:
    """RF-12: the point (x, y) projected on the nearest segment and put there as a vertex, in one step
    «Add vertex». ``vertex`` is its number in the new section."""

    from ogr_infrablock.core.section.geometry import nearest_segment

    section = section_in(workspace, project_id)
    k, point = nearest_segment(section.vertices, (float(x), float(y)))
    vertices = list(section.vertices[:k + 1]) + [point] + list(section.vertices[k + 1:])
    new = section_of(vertices)
    result = put(workspace, project_id, STEPS["add_vertex"], new, compute)
    result["vertex"] = new.vertices.index(point) + 1
    return result


def section_move_vertices(workspace: Workspace, project_id: str, vertices: Sequence[int], dx: float, dy: float,
                          compute: bool | None = None) -> dict:
    """RF-13: the vertices numbered ``vertices`` (from 1) moved by (dx, dy), in one step «Move vertices»."""

    section = section_in(workspace, project_id)
    chosen = set(_numbers(section, vertices))
    moved = [(x + float(dx), y + float(dy)) if i in chosen else (x, y) for i, (x, y) in enumerate(section.vertices)]
    checked = check(moved)
    return put(workspace, project_id, STEPS["move"], section_of(moved) if checked.section is None
               else checked.section, compute, checked.notes)


def section_delete_vertices(workspace: Workspace, project_id: str, vertices: Sequence[int],
                            compute: bool | None = None) -> dict:
    """RF-14: the section without the vertices numbered ``vertices``, in one step «Delete vertices»."""

    section = section_in(workspace, project_id)
    chosen = set(_numbers(section, vertices))
    left = [p for i, p in enumerate(section.vertices) if i not in chosen]
    return put(workspace, project_id, STEPS["delete_vertices"], section_of(left), compute)


def section_simplify(workspace: Workspace, project_id: str, tolerance: float | None = None,
                     compute: bool | None = None) -> dict:
    """RF-16: «Simplify Boundary» with ``tolerance`` (metres; by default 1e-4 of the diagonal), in one
    step when it removes any vertex. ``removed``: how many."""

    from ogr_infrablock.core.section.geometry import default_tolerance, simplify

    section = section_in(workspace, project_id)
    tol = default_tolerance(section.vertices) if tolerance is None else _tolerance(tolerance)
    kept, removed = simplify(section.vertices, tol)
    result = put(workspace, project_id, STEPS["simplify"], section_of(kept), compute)
    return {**result, "removed": removed, "tolerance": tol, "message": say("section.simplified", count=removed).as_dict()}


def section_cleanup(workspace: Workspace, project_id: str, tolerance: float | None = None,
                    compute: bool | None = None) -> dict:
    """RF-17: «Geometry Cleanup» with ``tolerance`` (metres; by default 1e-4 of the diagonal), in one
    step when it changes anything. ``joined`` and ``removed``: how many vertices."""

    from ogr_infrablock.core.section.geometry import cleanup, default_tolerance

    section = section_in(workspace, project_id)
    tol = default_tolerance(section.vertices) if tolerance is None else _tolerance(tolerance)
    kept, joined, removed = cleanup(section.vertices, tol)
    result = put(workspace, project_id, STEPS["cleanup"], section_of(kept), compute)
    return {**result, "joined": joined, "removed": removed, "tolerance": tol,
            "message": say("section.cleaned", joined=joined, removed=removed).as_dict()}


def _tolerance(value: Any) -> float:
    import math

    from ogr_infrablock.core.messages import FieldError

    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise FieldError("field.positive", "tolerance")
    return float(value)
