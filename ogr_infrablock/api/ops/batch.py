# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The batch calculation: a queue of projects, each computed and written (spec 015, RF-13 to RF-16; decisions 18 to
22).

Each project is opened in a workspace of the batch (never in those of the window: the file does not change and
nothing is saved), its active analyses are computed (the probabilistic one too; the sweep of orientations is a tool
on demand and does not enter) and its workbook (spec 014, RF-11) goes to a folder with its name next to it. A summary
gives a row per project. A project that does not open or fails is noted with its reason and the batch goes on.
"""

from __future__ import annotations

import csv
import io
import math
from pathlib import Path
from typing import Callable, Sequence

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.api.ops.compute import compute as compute_op
from ogr_infrablock.api.ops.exports import workbook_export, write_out
from ogr_infrablock.api.ops.project import project_close, project_open
from ogr_infrablock.api.workspace import ApiError, Workspace
from ogr_infrablock.core.messages import ProjectError, Said, said_of, say
from ogr_infrablock.core.project.compute import CalculationCancelled, Cancelled, Progress
from ogr_infrablock.core.project.document import State
from ogr_infrablock.core.report import xlsx

Words = Callable[[str], str]
#: decision 19: the states of a project of the batch (texts of the interface)
STATES = {"computed": "Computed", "failed": "Calculation failed", "not_opened": "Not opened", "not_computed": "Not computed"}
#: decision 19: the columns of the summary (texts of the interface)
COLUMNS = ("Project", "Project File", "State", "Minimum Factor of Safety", "Wedge of the Minimum FS",
           "Maximum Required Pressure", "Unit of Pressure", "Wedge of the Maximum Pressure",
           "Maximum Probability of Failure", "Warnings", "Workbook")
#: decision 19: the summary written when none is named, next to the first project; decision 59 (R01-28, RF-6): its
#: name in the language of the translator («resumen del lote.xlsx»), this one in English
SUMMARY_STEM = "batch summary"
SUMMARY_NAME = SUMMARY_STEM + ".xlsx"


def summary_name(words: Words | None = None) -> str:
    """Decision 59: the name of the summary written when none is named, through ``words``."""

    return (words or _same)(SUMMARY_STEM) + ".xlsx"


def _same(text: str) -> str:
    return text


def queue(paths: Sequence[str | Path]) -> list[Path]:
    """RF-13: the projects of ``paths``: a file as it is, a folder by its .ogrib files (not those of its folders),
    in the order given and each once."""

    out: list[Path] = []
    for item in paths:
        path = Path(item)
        found = sorted(p for p in path.glob("*.ogrib") if p.is_file()) if path.is_dir() else [path]
        for p in found:
            if p not in out:
                out.append(p)
    return out


def _text(message, words: Words) -> str:
    said = message if isinstance(message, Said) else said_of(message)
    return said.render(words)


def _summary_of(workspace: Workspace, project_id: str, words: Words) -> dict:
    """RF-15: the least factor of safety and the largest required pressure among the valid wedges, with their wedge,
    the largest probability of failure (probabilistic), and the notes and failures of the analyses."""

    from ogr_infrablock.api.report.fields import wedge_title

    document = workspace.get(project_id)
    units = document.project.units
    row = {"min_fs": None, "min_fs_wedge": None, "max_pressure": None, "max_pressure_wedge": None,
           "pressure_unit": unit_systems.symbol("stress", units), "probability_of_failure": None, "warnings": []}
    failed = False
    for key, state in document.states().items():
        if state is State.FAILED:
            row["warnings"].append(_text(document.results[key].error, words))
            failed = failed or key == "wedges"
    wedges_result = document.results.get("wedges")
    if wedges_result is not None and wedges_result.error is None and document.state_of("wedges") is State.CURRENT:
        data = wedges_result.data
        valid = [w for w in data["wedges"] if w.get("valid")]
        if valid:
            weakest = min(valid, key=lambda w: w["fs"])
            row["min_fs"], row["min_fs_wedge"] = float(weakest["fs"]), wedge_title(weakest, words)
            loaded = [w for w in valid if math.isfinite(w["required_pressure"])]
            if loaded:
                heaviest = max(loaded, key=lambda w: w["required_pressure"])
                row["max_pressure"] = unit_systems.to_units(heaviest["required_pressure"], "stress", units)
                row["max_pressure_wedge"] = wedge_title(heaviest, words)
        # the notes of a design standard (spec 005, decision 27) are of the weight and the forces, not in the summary
        row["warnings"] += [_text(n, words) for n in data.get("notes") or [] if not n["code"].startswith("design.")]
    probabilistic = document.results.get("probabilistic")
    if probabilistic is not None and probabilistic.error is None and document.state_of("probabilistic") is State.CURRENT:
        from ogr_infrablock.core.probabilistic.results import probability_view

        view = probability_view(probabilistic.data, "probability")
        values = [s["probability_of_failure"] for s in view["segments"]]
        values += [view["ends"][e]["probability_of_failure"] for e in ("near", "far")]
        values = [v for v in values if math.isfinite(v)]
        row["probability_of_failure"] = max(values) if values else None
    return {**row, "failed": failed}


def _cells(entry: dict, words: Words) -> list:
    fs = entry.get("min_fs")
    fs_cell = None if fs is None else fs if math.isfinite(fs) else words("Stable")
    return [entry["name"], entry["path"], words(STATES[entry["state"]]), fs_cell, entry.get("min_fs_wedge"),
            entry.get("max_pressure"), entry.get("pressure_unit"), entry.get("max_pressure_wedge"),
            entry.get("probability_of_failure"), "; ".join(entry.get("warnings") or [entry.get("reason") or ""]).strip(),
            entry.get("workbook")]


def _write_summary(path: Path, entries: list[dict], words: Words) -> None:
    header = [words(c) for c in COLUMNS]
    rows = [_cells(e, words) for e in entries]
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix.lower() == ".csv":
        out = io.StringIO()
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(header)
        writer.writerows([["" if c is None else repr(c) if isinstance(c, float) else c for c in row] for row in rows])
        write_out(path, out.getvalue().encode("utf-8"))
    elif path.suffix.lower() == ".xlsx":
        write_out(path, xlsx.workbook([(words("Batch Compute"), [header] + rows)]))
    else:
        raise ApiError(say("export.suffix", name=path.name, suffixes=".xlsx, .csv"))


def batch_run(workspace: Workspace, paths: Sequence[str], summary_path: str | None = None, tr: Words | None = None,
              cancelled: Cancelled | None = None, progress: Progress | None = None) -> dict:
    """RF-13 to RF-16: every project of ``paths`` (.ogrib files, or folders whose .ogrib files are taken) opened
    apart, computed (its active analyses, the probabilistic one too) and its workbook written to
    «<folder of the project>/<name>/<name>.xlsx», without changing the project; the summary (.xlsx or .csv, by
    default «batch summary.xlsx» next to the first project): a row per project with its state, the least factor of
    safety and the largest required pressure (in the units of the project) with their wedges, the largest probability
    of failure and the warnings. A project that does not open or fails is noted with its reason and the batch goes on;
    a cancelled batch leaves the rest «Not computed» and writes the summary."""

    words = tr or _same
    cancelled = cancelled or (lambda: False)
    files = queue(paths)
    if not files:
        raise ApiError(say("batch.empty"))
    summary = Path(summary_path) if summary_path else files[0].parent / summary_name(words)
    if summary.suffix.lower() not in (".xlsx", ".csv"):
        raise ApiError(say("export.suffix", name=summary.name, suffixes=".xlsx, .csv"))
    own = Workspace(auto_compute=False)
    entries: list[dict] = []
    stopped = False
    for index, path in enumerate(files):
        entry = {"name": path.stem, "path": str(path), "state": "not_computed", "workbook": None, "reason": None,
                 "warnings": []}
        entries.append(entry)
        if stopped or cancelled():
            stopped = True
            continue
        try:
            opened = project_open(own, path, compute=False)
        except ProjectError as error:
            entry.update(state="not_opened", reason=_text(error.said, words))
            if progress is not None:
                progress(index + 1, len(files))
            continue
        project_id = opened["project_id"]
        try:
            compute_op(own, project_id, everything=True, cancelled=cancelled)
        except CalculationCancelled:
            stopped = True
            project_close(own, project_id, discard=True)
            continue
        found = _summary_of(own, project_id, words)
        entry.update({k: v for k, v in found.items() if k != "failed"})
        entry["state"] = "failed" if found["failed"] else "computed"
        try:
            target = path.parent / path.stem / f"{path.stem}.xlsx"
            target.parent.mkdir(parents=True, exist_ok=True)
            entry["workbook"] = workbook_export(own, project_id, target, compute=False, tr=tr)["path"]
        except (ProjectError, OSError) as error:
            reason = _text(error.said, words) if isinstance(error, ProjectError) else str(error)
            entry["warnings"].append(reason)
            entry["state"] = "failed"
        project_close(own, project_id, discard=True)
        if progress is not None:
            progress(index + 1, len(files))
    _write_summary(summary, entries, words)
    return {"summary": str(summary), "cancelled": stopped,
            "projects": [{**e, "state_text": words(STATES[e["state"]])} for e in entries]}
