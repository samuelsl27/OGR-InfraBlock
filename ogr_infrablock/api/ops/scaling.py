# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Read and change the limits of the scaling of the wedges and the filters of modes and codes (spec 010, RF-3 to
RF-5, RF-9, RF-12, RF-13, RF-17; plan, «API»).

``scaling_get`` gives the limits (the part ``scaling`` as the file writes it), the current values of the measures
(RF-5: for all the wedges, the largest among the wedges formed and which has it; for each wedge, its own) and, per
wedge, its scaling parameter and what scaled it. ``scaling_set`` changes the limits of all the wedges (``target``
«all») or of one (its number) in one step «Scale wedges»: only the measures named change (``trace`` and
``persistence`` are three items, None for one that stays). ``scaling_maximize`` unticks them all in one step
«Maximize wedges» (RF-9). ``filter_get`` and ``filter_set`` read and change the filters in one step «Failure mode
filter». The continuity of a joint goes with its property (``joints_set``). Values in internal units (m, m², m³,
kN); a bad one is refused by its path and the project does not change.
"""

from __future__ import annotations

from typing import Any, Mapping

from ogr_infrablock.api.ops.project import project_summary, recompute
from ogr_infrablock.api.ops.wedges import wedges_data
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.core.messages import FieldError
from ogr_infrablock.core.wedges.options import BLOCK_MEASURES, FILTER, JOINT_MEASURES, MODES, SCALING

#: the names of the steps of this spec (texts of the interface)
STEPS: dict[str, str] = {"scale": "Scale wedges", "maximize": "Maximize wedges", "filter": "Failure mode filter"}


def _measures(wedge: dict) -> dict:
    """RF-5: the measures of a wedge the limits act on, as the result gives them (the length along the axis, None
    for an end wedge)."""

    joints = wedge["joints"]
    return {"trace": [j["trace"] for j in joints], "persistence": [j["persistence"] for j in joints],
            "volume": wedge["volume"], "weight": wedge["weight"], "exposed_area": wedge["exposed_area"],
            "apex_height": wedge["apex_height"],
            "z_length": wedge["z_length"] if wedge["kind"] == "perimeter" else None}


def _largest(wedges: list[dict], read) -> dict | None:
    """The largest value of ``read`` among ``wedges`` and the number of the wedge that has it (the first on a tie)."""

    best = None
    for wedge in wedges:
        value = read(wedge)
        if value is None or value != value:  # none, or NaN (a wedge that is not valid has no measures)
            continue
        if best is None or value > best["value"]:
            best = {"value": value, "wedge": wedge["number"]}
    return best


def current_values(data: dict) -> dict:
    """RF-5: the current values of all the wedges and of each, from the result «wedges» ``data``."""

    wedges = data["wedges"]
    each = {str(w["number"]): _measures(w) for w in wedges}
    everyone: dict[str, Any] = {}
    for key in JOINT_MEASURES:
        everyone[key] = [_largest(wedges, lambda w, k=k, key=key: _measures(w)[key][k]) for k in range(3)]
    for key in BLOCK_MEASURES:
        everyone[key] = _largest(wedges, lambda w, key=key: _measures(w)[key])
    return {"all": everyone, "wedges": each}


def describe(project) -> dict:
    return {"scaling": SCALING.write(project.section("scaling"))}


def scaling_get(workspace: Workspace, project_id: str, compute: bool = True) -> dict:
    """RF-3 to RF-5, RF-8: the limits, the current values and, per wedge, its factor and what scaled it."""

    document = workspace.get(project_id)
    data = wedges_data(workspace, project_id, compute)
    wedges = [{"number": w["number"], "name": w["name"], "kind": w["kind"],
               "scale_factor": w.get("scale_factor", 1.0), "scaled_by": w.get("scaled_by")} for w in data["wedges"]]
    return {"project_id": project_id, "units": document.project.units, **describe(document.project),
            "current": current_values(data), "wedges": wedges}


def _merged(current: dict, limits: Mapping[str, Any] | None) -> dict:
    """The written limits ``current`` with those given in ``limits`` replaced (a measure not named stays; an item of
    ``trace`` or ``persistence`` given as None stays)."""

    out = {key: (list(value) if isinstance(value, list) else value) for key, value in current.items()}
    for key, value in dict(limits or {}).items():
        if key in JOINT_MEASURES and isinstance(value, list) and len(value) == 3:
            out[key] = [old if new is None else ({**old, **new} if isinstance(new, Mapping) else new)
                        for old, new in zip(out[key], value)]
        elif isinstance(value, Mapping) and isinstance(out.get(key), dict):
            out[key] = {**out[key], **value}
        else:
            out[key] = value
    return out


def scaling_set(workspace: Workspace, project_id: str, target: Any = "all", limits: Mapping[str, Any] | None = None,
                targets: Mapping[Any, Mapping[str, Any]] | None = None, compute: bool | None = None) -> dict:
    """RF-4, RF-6: the limits of all the wedges (``target`` «all») or of wedge ``target`` (1 to 10), in one step
    «Scale wedges». ``limits``: ``{"volume": {"on": true, "value": 3.0}, "trace": [null, {"on": true, "value": 2.0},
    null], …}``. ``targets`` gives the limits of several targets at once (``{"all": {…}, "8": {…}}``), in the same
    step: what «Apply» of the dialog sends."""

    document = workspace.get(project_id)
    data = SCALING.write(document.project.section("scaling"))
    wanted = dict(targets or {})
    if limits is not None or not wanted:
        wanted[target] = limits
    for where, given in wanted.items():
        if where == "all":
            data["all"] = _merged(data["all"], given)
        else:
            key = str(where)
            base = data["wedges"].get(key) or SCALING.write(SCALING.default())["all"]
            data["wedges"][key] = _merged(base, given)
    value = SCALING.read(data, "scaling")
    document.edit(STEPS["scale"], document.project.with_section("scaling", value))
    recompute(workspace, project_id, compute)
    return {**project_summary(workspace, project_id), **describe(document.project)}


def scaling_maximize(workspace: Workspace, project_id: str, compute: bool | None = None) -> dict:
    """RF-9: every limit of «Scale Wedges» unticked (of all the wedges and of each; the values kept), in one step
    «Maximize wedges». The continuity of the joints and the length of the tunnel stay."""

    document = workspace.get(project_id)
    value = document.project.section("scaling").cleared()
    document.edit(STEPS["maximize"], document.project.with_section("scaling", value))
    recompute(workspace, project_id, compute)
    return {**project_summary(workspace, project_id), **describe(document.project)}


def filter_get(workspace: Workspace, project_id: str) -> dict:
    """The failure mode filter and the joint code filter of the wedges."""

    return {"project_id": project_id, "filter": FILTER.write(workspace.get(project_id).project.section("filter"))}


def filter_set(workspace: Workspace, project_id: str, modes_on: bool | None = None,
               modes: Mapping[str, bool] | None = None, codes_on: bool | None = None, codes: Any = None,
               compute: bool | None = None) -> dict:
    """RF-12, RF-13: whether each filter is applied, the modes it allows (those named change: :data:`MODES`) and the
    eight codes it allows, in one step «Failure mode filter»."""

    document = workspace.get(project_id)
    data = FILTER.write(document.project.section("filter"))
    if modes_on is not None:
        data["modes"]["apply"] = modes_on
    for key, allowed in dict(modes or {}).items():
        if key not in MODES:
            raise FieldError("field.unknown", "filter.modes." + str(key))
        data["modes"][key] = allowed
    if codes_on is not None:
        data["codes"]["apply"] = codes_on
    if codes is not None:
        data["codes"]["allow"] = codes
    value = FILTER.read(data, "filter")
    document.edit(STEPS["filter"], document.project.with_section("filter", value))
    recompute(workspace, project_id, compute)
    return {**project_summary(workspace, project_id), "filter": FILTER.write(value)}

