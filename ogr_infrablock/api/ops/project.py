# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""New, open, save, close, validate and summarise a project (spec 001, RF-5, RF-8 to RF-13, RF-15,
RF-35)."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import Any, Callable, Mapping

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.api.workspace import ApiError, Workspace
from ogr_infrablock.core.joints.model import DEFAULT_PROPERTY_NAME
from ogr_infrablock.core.messages import ProjectError, Term, say
from ogr_infrablock.core.project import fileformat
from ogr_infrablock.core.project.compute import ANALYSES, compute as compute_results, versions
from ogr_infrablock.core.project.document import Document, State
from ogr_infrablock.core.project.model import default_project
from ogr_infrablock.core.support.model import BoltProperty, ShotcreteProperty


def project_summary(workspace: Workspace, project_id: str) -> dict:
    """What a project is now: its file, whether it changed, its units, its analyses and the state of
    each result, and what undo and redo would do."""

    document = workspace.get(project_id)
    project = document.project
    states = document.states()
    results = {}
    for key, state in states.items():
        entry: dict[str, Any] = {"name": ANALYSES[key].name, "state": state.value}
        result = document.results.get(key)
        if state is State.FAILED:
            entry["message"] = result.error.english
        elif state is State.DISABLED:
            entry["message"] = say("compute.disabled", analysis=Term(ANALYSES[key].name)).english
        if result is not None and result.data is not None and state is State.CURRENT:
            if ANALYSES[key].may_be_long:  # spec 012: its samples are asked for apart (probabilistic_get, …)
                entry["summary"] = {k: result.data[k] for k in ("samples", "seed", "method") if k in result.data}
                if key == "orientation":  # spec 013: its points are asked for apart (orientation_plot, …)
                    entry["summary"] = {"axis": result.data["axis"], "trends": len(result.data["trends"]),
                                        "plunges": len(result.data["plunges"]),
                                        "combinations": len(result.data["combinations"])}
            else:
                entry["data"] = dict(result.data)
        results[key] = entry
    history = document.history
    return {
        "project_id": project_id,
        "path": str(document.path) if document.path else None,
        "modified": document.modified,
        "units": project.units,
        "units_label": unit_systems.label(project.units),
        "analyses": dict(project.section("settings").analyses),
        "results": results,
        "out_of_date": list(document.out_of_date()),
        "undo": history.undo_name(),
        "redo": history.redo_name(),
    }


def project_list(workspace: Workspace) -> dict:
    """Spec 015, RF-1: the open projects: their id, file, whether they changed since saved and their units."""

    return {"projects": [{"project_id": project_id, "path": str(document.path) if document.path else None,
                          "modified": document.modified, "units": document.project.units}
                         for project_id, document in workspace.documents.items()]}


def recompute(workspace: Workspace, project_id: str, wanted: bool | None) -> None:
    """After a change: compute what is out of date when asked, or when the workspace computes
    automatically (RF-19, RF-20); the long analyses only with the operation «compute» (spec 012, decision 17)."""

    document = workspace.get(project_id)
    # spec 012, decision 17: a long analysis (the probabilistic one) is computed only by «compute»
    quick = tuple(k for k in document.out_of_date() if not ANALYSES[k].may_be_long)
    if (workspace.auto_compute if wanted is None else wanted) and quick:
        document.store(compute_results(document.project, keys=quick))


def _check_defaults(defaults: Mapping[str, Any] | None) -> Mapping[str, Any] | None:
    """User defaults with a unit system this version does not know lose it (not trusted)."""

    if defaults and defaults.get("units") not in unit_systems.UNIT_KEYS:
        return {k: v for k, v in defaults.items() if k != "units"}
    return defaults


def project_new(workspace: Workspace, defaults: Mapping[str, Any] | None = None,
                compute: bool | None = None, tr: Callable[[str], str] | None = None) -> dict:
    """RF-5: the default project (with the settings the user made the default, RF-26)."""

    # spec 001, decision 57 (R01-28, RF-6): with a translator ``tr`` (the window's), the properties the project starts
    # with are named in its language («Propiedad de junta 1»), as the common editors name those added later; without
    # it, as always (the description of the tool is the docstring: it stays as the frozen contract has it)
    project = named_in(default_project(unit_systems.DEFAULT_UNITS, _check_defaults(defaults)), tr)
    project_id = workspace.add(Document(project))
    recompute(workspace, project_id, compute)
    return project_summary(workspace, project_id)


#: decision 57 (R01-28): the names the properties of a new project have, the keys of their translation
DEFAULT_NAMES = (DEFAULT_PROPERTY_NAME, BoltProperty.name, ShotcreteProperty.name)


def named_in(project, tr: Callable[[str], str] | None):
    """Decision 57: ``project`` with the default names of its joint, bolt and shotcrete properties through ``tr``; a
    name that is not a default one is left as it is (a user's names are never translated)."""

    if tr is None:
        return project

    def renamed(items):
        return tuple(replace(item, name=tr(item.name)) if item.name in DEFAULT_NAMES else item for item in items)

    joints, support = project.section("joints"), project.section("support")
    project = project.with_section("joints", replace(joints, properties=renamed(joints.properties)))
    return project.with_section("support", replace(support, bolt_properties=renamed(support.bolt_properties),
                                                   shotcrete_properties=renamed(support.shotcrete_properties)))


def project_open(workspace: Workspace, path: str | Path, compute: bool | None = None) -> dict:
    """RF-8, RF-9, RF-12, RF-13: open a file; one already open is not opened twice."""

    path = Path(path)
    already = workspace.find(path)
    if already is not None:
        return {**project_summary(workspace, already), "already_open": True}
    data = fileformat.read_file(path)
    loaded = fileformat.from_bytes(data, unit_systems.UNIT_KEYS)
    document = Document(loaded.project, path, loaded.results, fileformat.digest(data), loaded.window)
    project_id = workspace.add(document)
    recompute(workspace, project_id, compute)
    summary = {**project_summary(workspace, project_id), "already_open": False}
    if loaded.converted_from is not None:
        summary["converted"] = say("file.converted", old=loaded.converted_from,
                                   new=fileformat.CURRENT_VERSION).as_dict()
    return summary


def project_save(workspace: Workspace, project_id: str, path: str | Path | None = None,
                 overwrite: bool = False) -> dict:
    """RF-6, RF-10, RF-11: save atomically; a file changed on disk since it was read or written is
    not overwritten unless asked."""

    document = workspace.get(project_id)
    target = Path(path) if path is not None else document.path
    if target is None:
        raise ApiError(say("api.no_path"))
    same = document.path is not None and target.resolve() == document.path.resolve()
    if same and not overwrite and fileformat.changed_on_disk(target, document.disk_digest):
        raise ApiError(say("file.changed_on_disk", name=target.name))
    data = fileformat.to_bytes(document.project, document.results, *versions(), document.window)
    document.mark_saved(target, fileformat.write_file(target, data))
    return project_summary(workspace, project_id)


def project_close(workspace: Workspace, project_id: str, discard: bool = False) -> dict:
    """RF-15: a project with unsaved changes is closed only when they are discarded."""

    document = workspace.get(project_id)
    if document.modified and not discard:
        raise ApiError(say("api.unsaved"))
    workspace.remove(project_id)
    return {"project_id": project_id, "closed": True}


def project_validate(workspace: Workspace, path: str | Path) -> dict:
    """Whether a file would open, and why not, without opening it."""

    try:
        loaded = fileformat.from_bytes(fileformat.read_file(Path(path)), unit_systems.UNIT_KEYS)
    except ProjectError as error:
        return {"valid": False, "error": error.said.as_dict(), "path": getattr(error, "path", None)}
    return {"valid": True, "converted_from": loaded.converted_from, "written_by": dict(loaded.written_by)}
