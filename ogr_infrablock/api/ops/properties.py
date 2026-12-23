# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Import the joint, bolt and shotcrete properties of another project (spec 001, RF-38 to RF-41).

``properties_import_read`` says what the other file has and how it stands against the project; ``properties_import``
brings what is chosen, with its distributions, in one step «Import properties». The rules are those of
:mod:`ogr_infrablock.core.project.properties`. The window reads the file once (:func:`source_of`, :func:`listed`) and
imports with the operation.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping, Sequence

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.api.ops.project import project_summary, recompute
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.core.messages import FieldError
from ogr_infrablock.core.probabilistic.model import write_dist
from ogr_infrablock.core.project import properties as core
from ogr_infrablock.core.project.properties import Choice

#: the name of the step of the history (a text of the interface)
STEP = "Import properties"
#: how a property of the file stands against the project
NEW, SAME, TAKEN = "new", "same", "taken"


def source_of(path: str | Path):
    """The project saved at ``path`` and the version it was converted from."""

    return core.read_source(path, unit_systems.UNIT_KEYS)


def listed(project, source) -> list[dict]:
    """The properties of ``source``, each as the file writes it, with its distributions and how it stands against
    ``project``: ``new``, ``same`` (the project has it already) or ``taken`` (the project has another of its name)."""

    out = []
    for kind in core.KINDS:
        mine = core.properties_of(project, kind)
        for prop in core.properties_of(source, kind):
            state = NEW if not core.namesakes(mine, prop.name) else SAME if core.is_same(project, source, kind, prop) \
                else TAKEN
            distributions = core.distributions_of(source, kind, prop)
            out.append({"kind": kind, "key": prop.key, "name": prop.name, "state": state,
                        "new_name": prop.name if state == NEW else core.free_name(mine, prop.name),
                        "distributions": {k: write_dist(d) for k, d in distributions.items()},
                        "data": core.written(kind, prop)})
    return out


def unsaved(workspace: Workspace, path: str | Path) -> bool:
    """Whether the file is open with changes not saved, which an import does not see."""

    project_id = workspace.find(Path(path))
    return project_id is not None and workspace.get(project_id).modified


def properties_import_read(workspace: Workspace, project_id: str, path: str | Path) -> dict:
    """The joint, bolt and shotcrete properties another project file (.ogrib) has, without changing anything: each with
    its kind (joints, bolts, shotcrete), key, name, data in internal units and distributions, and its state against
    the project: new, same (the project has it already) or taken (it has another one of that name: properties_import
    then needs if_same_name). unsaved: the file is open with changes not saved, which are not read."""

    source, converted = source_of(path)
    return {"project_id": project_id, "path": str(path), "units": source.units, "converted_from": converted,
            "unsaved": unsaved(workspace, path),
            "properties": listed(workspace.get(project_id).project, source)}


def _choices(source, chosen, if_same_name: str | None) -> list[Choice]:
    if if_same_name is not None and if_same_name not in core.ANSWERS:
        raise FieldError("field.choice", "if_same_name", found=str(if_same_name), allowed=", ".join(core.ANSWERS))
    if chosen is None:
        return [Choice(kind, p.key, if_same_name) for kind in core.KINDS for p in core.properties_of(source, kind)]
    from ogr_infrablock.core.project.sections import expect_object

    out = []
    for index, item in enumerate(chosen):
        data = expect_object(dict(item) if isinstance(item, Mapping) else item, "chosen[" + str(index) + "]",
                             ("kind", "key"), ("if_same_name",))
        out.append(Choice(data["kind"], data["key"], data.get("if_same_name", if_same_name)))
    return out


def properties_import(workspace: Workspace, project_id: str, path: str | Path,
                      chosen: Sequence[Mapping[str, Any]] | None = None, if_same_name: str | None = None,
                      compute: bool | None = None) -> dict:
    """Import joint, bolt and shotcrete properties of another project file (.ogrib), with their distributions, in one
    step «Import properties». Left out, chosen is all of them. A property whose name the project has with other data
    needs if_same_name: replace (what uses it takes the new values) or add (with another name); without it nothing is
    imported. imported says how each one ended (added, renamed, replaced, unchanged) with its key in the project, and
    notes what to check (what a replaced property changes, a water pressure this project cannot give)."""

    document = workspace.get(project_id)
    source, _ = source_of(path)
    project, done, notes = core.import_properties(document.project, source, _choices(source, chosen, if_same_name))
    document.edit(STEP, project)
    recompute(workspace, project_id, compute)
    return {**project_summary(workspace, project_id),
            "imported": [{"kind": d.kind, "source_key": d.source_key, "key": d.key, "name": d.name, "how": d.how}
                         for d in done],
            "notes": [n.as_dict() for n in notes]}
