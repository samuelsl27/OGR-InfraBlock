# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Read and change the support, and read the bolts that act (spec 009, RF-19, RF-28, RF-31, RF-33; plan, «API»).

The support is the part ``support`` of the model: the bolt and shotcrete properties and what is installed, of six
kinds (``patterns``, ``spot_bolts``, ``shotcrete_layers``, ``pressures`` on the perimeter; ``end_patterns``,
``end_spot_bolts`` at the ends) plus the shotcrete layers and the pressure of the ends. An item is a dict as the file
writes it (``support_get`` shows them); one given to ``support_add`` or ``support_edit`` changes only the fields it
names. Items are numbered from 1 within their kind. Every edit is one named step of the history and recomputes as
every operation does; what is not valid is refused by the path of what fails and the project does not change.
Units: kN, kN/m, kPa, m, kN/m³, degrees.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Any, Sequence

from ogr_infrablock.api.ops.project import project_summary, recompute
from ogr_infrablock.api.ops.wedges import wedges_data
from ogr_infrablock.api.workspace import ApiError, Workspace
from ogr_infrablock.core.messages import FieldError, Term, say
from ogr_infrablock.core.support import layout
from ogr_infrablock.core.support.model import (
    KINDS,
    SUPPORT,
    EndPattern,
    EndSpotBolt,
    Pattern,
    Pressure,
    ShotcreteLayer,
    SpotBolt,
    check_properties,
    read_bolt_property,
    read_end_pressure,
    read_item,
    read_shotcrete_property,
    write_item,
)

#: the names of the steps of this spec, by what they do (texts of the interface)
STEPS: dict[str, str] = {
    "properties": "Support properties",
    "patterns": "Add bolt pattern",
    "spot_bolts": "Add spot bolt",
    "shotcrete_layers": "Add shotcrete layer",
    "pressures": "Add pressure",
    "end_patterns": "Add end bolt pattern",
    "end_spot_bolts": "Add end spot bolt",
    "edit_patterns": "Edit bolt pattern",
    "edit_spot_bolts": "Edit spot bolt",
    "edit_shotcrete_layers": "Edit shotcrete layer",
    "edit_pressures": "Edit pressure",
    "edit_end_patterns": "Edit end bolt pattern",
    "edit_end_spot_bolts": "Edit end spot bolt",
    "end": "End support",
    "delete": "Delete support",
}
#: what each kind of item is called in a message (texts of the interface)
ITEM_NAMES: dict[str, str] = {"patterns": "bolt pattern", "spot_bolts": "spot bolt", "shotcrete_layers": "shotcrete layer",
                              "pressures": "pressure", "end_patterns": "end bolt pattern",
                              "end_spot_bolts": "end spot bolt"}
#: the item each kind starts from (RF-5, RF-12, RF-13, RF-15, RF-17, RF-18)
DEFAULTS = {"patterns": Pattern(), "spot_bolts": SpotBolt(), "shotcrete_layers": ShotcreteLayer(),
            "pressures": Pressure(), "end_patterns": EndPattern(), "end_spot_bolts": EndSpotBolt()}


def _kind(kind: Any, path: str = "kind") -> str:
    if kind not in KINDS:
        raise FieldError("support.kind", path, found=str(kind), allowed=", ".join(KINDS))
    return kind


def max_apex_heights(workspace: Workspace, project_id: str) -> dict:
    """RF-9: the largest apex height of the valid perimeter wedges and of the end wedges (m), None without them."""

    try:
        data = wedges_data(workspace, project_id, True)
    except ApiError:
        return {"perimeter": None, "end": None}
    out = {}
    for kind in ("perimeter", "end"):
        heights = [w["apex_height"] for w in data["wedges"] if w["kind"] == kind and w["valid"]]
        out[kind] = max(heights) if heights else None
    return out


def describe(project) -> dict:
    """What the API says of the support: the part «support» as the file writes it."""

    return {"support": SUPPORT.write(project.section("support"))}


def support_get(workspace: Workspace, project_id: str) -> dict:
    """The support: bolt and shotcrete properties, patterns, spot bolts, layers and pressures of perimeter and ends."""

    return {"project_id": project_id, **describe(workspace.get(project_id).project),
            "max_apex_height": max_apex_heights(workspace, project_id)}


def _put(workspace: Workspace, project_id: str, step: str, value, compute: bool | None) -> dict:
    document = workspace.get(project_id)
    check_properties(value)
    document.edit(step, document.project.with_section("support", value))
    recompute(workspace, project_id, compute)
    return {**project_summary(workspace, project_id), **describe(document.project)}


def support_properties_set(workspace: Workspace, project_id: str, bolt_properties: Sequence[dict] | None = None,
                           shotcrete_properties: Sequence[dict] | None = None, compute: bool | None = None) -> dict:
    """RF-31: the bolt and the shotcrete properties, each list whole, in one step «Support properties»; a property
    that the support installed uses cannot go (its name is said)."""

    value = workspace.get(project_id).project.section("support")
    if bolt_properties is not None:
        bolts = tuple(read_bolt_property(item, f"bolt_properties[{i}]") for i, item in enumerate(bolt_properties))
        _keep_used(value.used_bolts(), {p.key for p in bolts}, value.bolt_properties)
        value = replace(value, bolt_properties=bolts)
    if shotcrete_properties is not None:
        shotcretes = tuple(read_shotcrete_property(item, f"shotcrete_properties[{i}]")
                           for i, item in enumerate(shotcrete_properties))
        _keep_used(value.used_shotcrete(), {p.key for p in shotcretes}, value.shotcrete_properties)
        value = replace(value, shotcrete_properties=shotcretes)
    return _put(workspace, project_id, STEPS["properties"], value, compute)


def _keep_used(used: set[str], kept: set[str], before) -> None:
    for prop in before:
        if prop.key in used and prop.key not in kept:
            raise ApiError(say("support.in_use", name=prop.name))


def _section(workspace: Workspace, project_id: str):
    section = workspace.get(project_id).project.section("section")
    if section is None:
        raise ApiError(say("support.no_section"))
    return section


def _overlaps(section, pressures, index: int) -> None:
    """RF-19: the pressure ``index`` may not overlap another; the error says with which and where."""

    contour = layout.Contour(section.vertices)
    mine = layout.stretch_of(contour, pressures[index])
    for other, pressure in enumerate(pressures):
        if other == index:
            continue
        found = layout.overlap(contour, mine, layout.stretch_of(contour, pressure))
        if found:
            a, b = found[0]
            (x0, y0), (x1, y1) = contour.at(a)[0], contour.at(b)[0]
            error = ApiError(say("support.overlap", number=other + 1, x0=f"{x0:.3f}", y0=f"{y0:.3f}",
                                 x1=f"{x1:.3f}", y1=f"{y1:.3f}"))
            error.stretch = contour.path(a, b - a)
            raise error


def _item(kind: str, base, changes: dict | None, path: str):
    data = write_item(base)
    for key, value in (changes or {}).items():
        if key == "orientation" and isinstance(value, dict):
            data[key] = {**data[key], **value}
        else:
            data[key] = value
    return read_item(kind, data, path)


def support_add(workspace: Workspace, project_id: str, kind: str, item: dict | None = None,
                compute: bool | None = None) -> dict:
    """RF-5, RF-10, RF-12, RF-13, RF-15, RF-17, RF-18: one item of ``kind`` from its defaults and the fields
    ``item`` gives, in one step; ``number``, its number within its kind."""

    kind = _kind(kind)
    _section(workspace, project_id)
    value = workspace.get(project_id).project.section("support")
    new = _item(kind, DEFAULTS[kind], item, "item")
    items = value.items(kind) + (new,)
    if kind == "pressures":
        _overlaps(_section(workspace, project_id), items, len(items) - 1)
    result = _put(workspace, project_id, STEPS[kind], value.with_items(kind, items), compute)
    return {**result, "number": len(items)}


def _number(value, kind: str, number: Any, path: str) -> int:
    count = len(value.items(kind))
    if isinstance(number, bool) or not isinstance(number, int) or not 1 <= number <= count:
        raise FieldError("support.no_item", path, kind=Term(ITEM_NAMES[kind]), number=number)
    return number - 1


def support_edit(workspace: Workspace, project_id: str, kind: str, number: int, item: dict,
                 compute: bool | None = None) -> dict:
    """RF-28: change the fields ``item`` gives of item ``number`` of ``kind``, in one step."""

    kind = _kind(kind)
    value = workspace.get(project_id).project.section("support")
    index = _number(value, kind, number, "number")
    items = list(value.items(kind))
    items[index] = _item(kind, items[index], item, "item")
    if kind == "pressures":
        _overlaps(_section(workspace, project_id), items, index)
    return _put(workspace, project_id, STEPS["edit_" + kind], value.with_items(kind, items), compute)


def support_delete(workspace: Workspace, project_id: str, items: Sequence[Sequence[Any]],
                   compute: bool | None = None) -> dict:
    """RF-28: the items ``[[kind, number], …]`` deleted in one step «Delete support» (Undo brings them back)."""

    value = workspace.get(project_id).project.section("support")
    gone: dict[str, set[int]] = {}
    for i, pair in enumerate(items):
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise FieldError("support.kind", f"items[{i}]", found=str(pair), allowed=", ".join(KINDS))
        kind = _kind(pair[0], f"items[{i}][0]")
        gone.setdefault(kind, set()).add(_number(value, kind, pair[1], f"items[{i}][1]"))
    for kind, indices in gone.items():
        value = value.with_items(kind, [item for k, item in enumerate(value.items(kind)) if k not in indices])
    return _put(workspace, project_id, STEPS["delete"], value, compute)


def end_support_set(workspace: Workspace, project_id: str, shotcrete: Sequence[str] | None = None,
                    pressure: dict | None = None, compute: bool | None = None) -> dict:
    """RF-16: the shotcrete layers of the ends (the keys of their properties, in order) and their pressure
    (``applied``, ``magnitude`` kPa, ``active``; the fields given), in one step «End support»."""

    value = workspace.get(project_id).project.section("support")
    if shotcrete is not None:
        value = replace(value, end_shotcrete=tuple(str(key) for key in shotcrete))
    if pressure is not None:
        current = {"applied": value.end_pressure.applied, "magnitude": value.end_pressure.magnitude,
                   "active": value.end_pressure.active}
        value = replace(value, end_pressure=read_end_pressure({**current, **dict(pressure)}, "pressure"))
    return _put(workspace, project_id, STEPS["end"], value, compute)


def support_bolts(workspace: Workspace, project_id: str, number: int | None = None, compute: bool = True) -> dict:
    """RF-25: the bolts that act on the wedges (or on wedge ``number``): wedge, source and its item, position and
    row, property, length, Lw, La, failure mode, efficiency and force; their head and end in the local axes."""

    data = wedges_data(workspace, project_id, compute)
    bolts = [dict(b) for b in data.get("bolts", []) if number is None or b["wedge"] == number]
    return {"project_id": project_id, "bolts": bolts}


__all__ = ["STEPS", "ITEM_NAMES", "support_get", "support_properties_set", "support_add", "support_edit",
           "support_delete", "end_support_set", "support_bolts"]
