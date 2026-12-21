# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Automation from a spreadsheet: the data that vary, the template and the run (spec 015, RF-17 to RF-23; decisions
23 to 34; Revision 01, R01-29: decisions 53 to 58, a value the run would not apply is an error of its row).

A sheet has a row of headers (each datum with its unit), a row of keys (the path of each datum: what the run reads,
so a sheet in Spanish or with its columns moved reads the same) and a row per case: its name, then its values in
the units of the project. Each case is a copy of the active project with its values, computed apart: the project,
its history and its results do not change. The results go to a new file in the folder of results, with the log of
errors and, when asked, each case as a project.
"""

from __future__ import annotations

import itertools
from dataclasses import replace
import math
import re
from pathlib import Path
from typing import Callable, Sequence

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.api.ops.exports import write_out
from ogr_infrablock.api.report import fields as written
from ogr_infrablock.api.workspace import ApiError, Workspace
from ogr_infrablock.core.automation.variables import Variable, apply, owner, parse, variables
from ogr_infrablock.core.messages import FieldError, Said, Term, say, said_of
from ogr_infrablock.core.project import fileformat
from ogr_infrablock.core.project.compute import Cancelled, Progress, compute as compute_results, versions
from ogr_infrablock.core.project.sections import SECTIONS
from ogr_infrablock.core.report import xlsx
from ogr_infrablock.core.report.xlsx_read import number, read_table
from ogr_infrablock.core.wedges.analysis import KEY as WEDGES
from ogr_infrablock.core.wedges.fields import FIELD_KEYS, chosen

Words = Callable[[str], str]
#: decision 59 (R01-28, RF-6): the names of the folder and file of results and of the log of a run, translated
RESULTS_NAME = "{sheet} results"
ERRORS_NAME = "{sheet} errors"
#: RF-19: the data of each wedge the results give unless others are chosen
DEFAULT_FIELDS = ("fs", "required_pressure", "weight", "mode", "apex_height")
#: decision 28: where the results go
OUTPUTS = ("right", "sheet")
#: the words of the sheets (texts of the interface)
SHEET_TEXTS = {"case": "Case", "key": "key", "project": "Project", "cases": "Cases", "results": "Results",
               "joints": "Joints", "not_available": "N/A", "segment": "Segment {number} — Probability of Failure",
               "near": "Near End — Probability of Failure", "far": "Far End — Probability of Failure"}


def _same(text: str) -> str:
    return text


def _given(cell) -> bool:
    """Whether a cell of the sheet holds something (a number, or a text that is not blank)."""

    return cell is not None and (not isinstance(cell, str) or bool(cell.strip()))


def _equal(value: float, project: float | None) -> bool:
    """Whether a value of the sheet is the project's (R01-29, decision 53): to the round trip of the units of the
    template (0.027 MN/m³ read back is 27.000000000000004 kN/m³)."""

    return project is not None and math.isclose(value, project, rel_tol=1e-9, abs_tol=1e-12)


def _variable_data(variable: Variable, units: str, words: Words = _same) -> dict:
    unit = unit_systems.symbol(variable.quantity, units) if variable.quantity else ""
    shown = None if variable.value is None else unit_systems.to_units(variable.value, variable.quantity, units)
    action = variable.action
    return {"key": variable.key, "title": variable.title(words), "group": words(variable.group).format(**variable.names),
            "text": words(variable.text).format(**variable.names), "quantity": variable.quantity,
            "unit": "internal" if variable.internal else unit, "value": variable.value, "value_in_units": shown,
            "used": variable.used, "reason": words(variable.reason) if variable.reason else "",
            "action": action.render(words) if action is not None else "",
            # the English templates and their fields, for a front that translates them (the window)
            "templates": {"group": variable.group, "text": variable.text, "names": dict(variable.names),
                          "action": action.as_dict() if action is not None else None}}


def automation_variables(workspace: Workspace, project_id: str, all_combinations: bool = False) -> dict:
    """RF-17: every datum of the project a spreadsheet can vary: ``key`` (its path, what the template and the run
    take), its title, its quantity and unit in the project («internal» when the core cannot convert it), its value
    (internal units) and in the units of the project, and whether the project uses it now (``reason``: why not;
    ``action``: what to turn on so that it is used). A row of a sheet that gives a datum not used a value other than
    the project's is not computed. ``all_combinations``: as a run with every combination of three joints sees them
    (each joint is used)."""

    project = workspace.get(project_id).project
    every = all_combinations and len(project.section("joints").joints) > 3
    return {"project_id": project_id, "units": project.units,
            "variables": [_variable_data(v, project.units) for v in variables(project, every_combination=every)],
            "fields": list(FIELD_KEYS), "default_fields": list(DEFAULT_FIELDS)}


def _header(variable: Variable, units: str, words: Words) -> str:
    if variable.internal:
        return f"{variable.title(words)} ({words('internal units')})"
    unit = unit_systems.symbol(variable.quantity, units) if variable.quantity else ""
    return f"{variable.title(words)} ({unit})" if unit else variable.title(words)


def _cell_value(variable: Variable, units: str):
    if variable.value is None:
        return None
    return variable.value if variable.internal else unit_systems.to_units(variable.value, variable.quantity, units)


def _suffix(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix not in (".xlsx", ".csv"):
        raise ApiError(say("export.suffix", name=path.name, suffixes=".xlsx, .csv"))
    return suffix


def _write_rows(path: Path, sheets: list[tuple[str, list[list]]]) -> None:
    if _suffix(path) == ".csv":
        import csv
        import io

        out = io.StringIO()
        writer = csv.writer(out, lineterminator="\n")
        for row in sheets[0][1]:
            writer.writerow(["" if c is None else repr(float(c)) if isinstance(c, float) else c for c in row])
        write_out(path, out.getvalue().encode("utf-8"))
    else:
        write_out(path, xlsx.workbook(sheets))


def automation_template(workspace: Workspace, project_id: str, keys: Sequence[str], path: str | Path,
                        tr: Words | None = None) -> dict:
    """RF-18: a sheet (.xlsx or .csv, by the suffix of ``path``) with a column per datum of ``keys`` (as
    ``automation_variables`` names them): the header with its unit (those of the project), the row of keys and the
    case «Project» with the values of the project; the cases go below."""

    words = tr or _same
    project = workspace.get(project_id).project
    found = {v.key: v for v in variables(project)}
    chosen_variables = []
    for key in keys:
        if key not in found:
            raise ApiError(say("automation.unknown_key", key=key))
        chosen_variables.append(found[key])
    if not chosen_variables:
        raise ApiError(say("automation.no_keys_chosen"))
    rows = [[words(SHEET_TEXTS["case"])] + [_header(v, project.units, words) for v in chosen_variables],
            [words(SHEET_TEXTS["key"])] + [v.key for v in chosen_variables],
            [words(SHEET_TEXTS["project"])] + [_cell_value(v, project.units) for v in chosen_variables]]
    _write_rows(Path(path), [(words(SHEET_TEXTS["cases"]), rows)])
    return {"project_id": project_id, "path": str(path), "columns": [v.key for v in chosen_variables]}


# ------------------------------------------------------------ the run (RF-19 to RF-23)


def cell_name(row: int, column: int) -> str:
    """«C5»: the cell of a row and a column, both from 0."""

    return xlsx.column_letters(column) + str(row + 1)


def _is_key(cell) -> bool:
    if not isinstance(cell, str) or not cell.strip():
        return False
    tokens = parse(cell.strip())
    return bool(tokens) and tokens[0] in SECTIONS and len(tokens) > 1


def _key_row(rows: list[list]) -> int:
    for index, row in enumerate(rows[:20]):
        if any(_is_key(cell) for cell in row[1:]):
            return index
    raise ApiError(say("automation.no_key_row"))


def _file_name(text: str) -> str:
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", text).strip(" .") or "case"


def _wedge_columns(rows_results: list[dict], items, words: Words, units: str) -> list[tuple]:
    """(number, item, joint index, header) of every result column: each wedge formed in some case, each datum."""

    names: dict[int, str] = {}
    for result in rows_results:
        for wedge in result.get("wedges", ()):
            if wedge.get("valid"):
                names.setdefault(wedge["number"], wedge["name"])
    columns = []
    for number_ in sorted(names):
        title = f"{words(names[number_])} [{number_}]"
        for item in items:
            if item.per_joint:
                for k in range(3):
                    columns.append((number_, item, k, f"{title} — {written.header_text(item, units, k + 1, words)}"))
            else:
                columns.append((number_, item, None, f"{title} — {written.header_text(item, units, None, words)}"))
    return columns


def automation_run(workspace: Workspace, project_id: str, sheet: str | Path, fields: Sequence[str] | None = None,
                   output: str = "right", save_projects: bool = False, all_combinations: bool = False,
                   results_folder: str | Path | None = None, tr: Words | None = None,
                   cancelled: Cancelled | None = None, progress: Progress | None = None) -> dict:
    """RF-19 to RF-23: each case of ``sheet`` (its row of keys says which datum each column is; the values in the
    units of the project) computed as a copy of the project with its values; the data ``fields`` of each wedge
    (RF-19: FS, required pressure, weight, mode and apex height by default) to the right of the cases
    (``output`` «right») or in a sheet «Results» («sheet»: a spreadsheet only), in «<sheet> results.xlsx» (or .csv)
    in ``results_folder`` (by default «<sheet> results» next to the sheet), with the log «<sheet> errors.txt» (these
    names in the language of ``tr``, decision 59): each
    cell empty, not a number, out of range, of a datum the project does not use with a value other than the
    project's (with what to turn on) or of a key the project does not have (its row is not computed: a value is never
    ignored), and the empty rows skipped and the columns without a key. ``save_projects``: each case as
    «<case> [n].ogrib» there too (RF-21). With the probabilistic analysis each case is a whole one and its
    probability of failure per segment and end wedge is written (RF-22). ``all_combinations``: with more than three
    joints, each case with each combination, a row each (RF-23). The project does not change."""

    words = tr or _same
    cancelled = cancelled or (lambda: False)
    if output not in OUTPUTS:
        raise FieldError("field.choice", "output", found=output, allowed=", ".join(OUTPUTS))
    project = workspace.get(project_id).project
    units = project.units
    sheet = Path(sheet)
    suffix = _suffix(sheet)
    if output == "sheet" and suffix == ".csv":
        raise ApiError(say("automation.sheet_needs_xlsx"))
    keys_of_fields = list(fields) if fields else list(DEFAULT_FIELDS)
    unknown = [k for k in keys_of_fields if k not in FIELD_KEYS]
    if unknown:
        raise FieldError("field.choice", "fields", found=unknown[0], allowed=", ".join(FIELD_KEYS))
    items = chosen(keys_of_fields)
    rows, decimal = read_table(sheet)
    key_row = _key_row(rows)
    # every column of the sheet, also those past the last key (a column without a key at the end)
    width = max(len(row) for row in rows)
    rows = [list(row) + [None] * (width - len(row)) for row in rows]
    data_rows = list(range(key_row + 1, len(rows)))
    joints_count = len(project.section("joints").joints)
    many = all_combinations and joints_count > 3
    # R01-29, decision 56: with every combination each joint is used
    catalogue = {v.key: v for v in variables(project, every_combination=many)}
    errors: list[Said] = []
    notes: list[Said] = []
    columns: list[tuple[int, Variable]] = []
    unknown: list[tuple[int, str]] = []  # columns of a key the project does not have, with some value
    for c, cell in enumerate(rows[key_row]):
        if c == 0:
            continue
        filled = any(_given(rows[r][c]) for r in data_rows)
        if cell is None or not str(cell).strip():
            if filled:  # decision 54: a column without a key is not a datum, but it is not left out in silence
                notes.append(say("automation.no_key", cell=cell_name(key_row, c)))
            continue
        key = str(cell).strip()
        variable = catalogue.get(key)
        if variable is None:
            if filled:  # decision 54: its values would be ignored: each is an error of its row
                unknown.append((c, key))
            else:
                notes.append(say("automation.no_datum", cell=cell_name(key_row, c), key=key))
            continue
        columns.append((c, variable))
    combinations = [tuple(project.section("joints").combination)]
    if many:
        combinations = list(itertools.combinations(range(1, joints_count + 1), 3))
    cases = []  # (row index, name, project or None)
    number_ = 0
    for r in data_rows:
        row = rows[r]
        if all(cell is None for cell in row):
            notes.append(say("automation.row_skipped", row=r + 1))
            continue
        number_ += 1
        name = str(row[0]).strip() if row[0] is not None else str(number_)
        if isinstance(row[0], float) and row[0].is_integer():
            name = str(int(row[0]))
        values, bad = {}, False
        for c, variable in columns:
            cell = row[c]
            if cell is None:
                errors.append(say("automation.empty", cell=cell_name(r, c)))
                bad = True
                continue
            value = number(cell, decimal)
            if value is None:
                errors.append(say("automation.not_number", cell=cell_name(r, c), text=str(cell)))
                bad = True
                continue
            value = value if variable.internal else unit_systems.from_units(value, variable.quantity, units)
            if not variable.used and not _equal(value, variable.value):
                # R01-29, decision 53: a value the project would not use is not computed: it says what to turn on
                errors.append(say("automation.unused", cell=cell_name(r, c), title=variable.title(words),
                                  reason=Term(variable.reason), action=variable.action))
                bad = True
                continue
            values[variable.key] = value
        for c, key in unknown:
            if _given(row[c]):
                errors.append(say("automation.no_datum_value", cell=cell_name(r, c), key=key))
                bad = True
        case_project = None
        if not bad:
            try:
                case_project = apply(project, values)
            except FieldError as error:
                key = owner(error, list(values))
                c = next((c for c, v in columns if v.key == key), columns[0][0] if columns else 0)
                said = error.said
                reason = said.english if words is _same else said.render(words)
                if reason.startswith(f"{error.path}: "):
                    reason = reason[len(error.path) + 2:]
                errors.append(say("automation.out_of_range", cell=cell_name(r, c), reason=reason))
            except KeyError as error:
                errors.append(say("automation.no_datum", cell=cell_name(key_row, 0), key=str(error.args[0])))
        cases.append((r, name, case_project))
    total = sum(1 for _, _, p in cases if p is not None) * len(combinations)
    done = 0
    computed: list[tuple[int, str, tuple | None, dict]] = []  # (row, name, combination, outcome)
    stopped = False
    saved: list[str] = []
    # decision 59 (R01-28, RF-6): the names of what a run writes, in the language of the translator
    results_name = words(RESULTS_NAME).format(sheet=sheet.stem)
    folder = Path(results_folder) if results_folder is not None else sheet.parent / results_name
    for r, name, case_project in cases:
        if case_project is None:
            computed.append((r, name, None, {"error": True}))
            continue
        for combination in combinations:
            if stopped or cancelled():
                stopped = True
                computed.append((r, name, combination if len(combinations) > 1 else None, {"cancelled": True}))
                continue
            one = case_project
            if len(combinations) > 1:
                one = one.with_section("joints", _with_combination(one.section("joints"), combination))
            results = compute_results(one)
            outcome = _outcome(results, words)
            if outcome.get("reason") is not None:
                notes.append(say("automation.no_wedges", row=r + 1, reason=outcome["reason"]))
            computed.append((r, name, combination if len(combinations) > 1 else None, outcome))
            if save_projects:
                tag = f" {'-'.join(map(str, combination))}" if len(combinations) > 1 else ""
                target = folder / f"{_file_name(name)}{tag} [{len(saved) + 1}].ogrib"
                folder.mkdir(parents=True, exist_ok=True)
                fileformat.write_file(target, fileformat.to_bytes(one, results, *versions()))
                saved.append(str(target))
            done += 1
            if progress is not None:
                progress(done, total)
    if stopped:
        notes.append(say("compute.cancelled"))
    wedge_columns = _wedge_columns([o for *_, o in computed], items, words, units)
    probabilistic = any("probability" in o for *_, o in computed)
    segment_count = max((len(o["probability"]["segments"]) for *_, o in computed if "probability" in o), default=0)
    many = len(combinations) > 1
    headers = ([words(SHEET_TEXTS["joints"])] if many else []) + [h for *_, h in wedge_columns]
    if probabilistic:
        headers += [words(SHEET_TEXTS["segment"]).format(number=k + 1) for k in range(segment_count)]
        headers += [words(SHEET_TEXTS["near"]), words(SHEET_TEXTS["far"])]
    not_available = words(SHEET_TEXTS["not_available"])

    def result_cells(combination, outcome) -> list:
        cells = ["-".join(map(str, combination)) if combination else not_available] if many else []
        wedges = {w["number"]: w for w in outcome.get("wedges", ()) if w.get("valid")}
        for number_, item, joint, _header_text in wedge_columns:
            wedge = wedges.get(number_)
            cells.append(not_available if wedge is None else wedge_value(wedge, item, units, joint, words))
        if probabilistic:
            view = outcome.get("probability")
            if view is None:
                cells += [not_available] * (segment_count + 2)
            else:
                cells += [s["probability_of_failure"] for s in view["segments"]]
                cells += [not_available] * (segment_count - len(view["segments"]))
                cells += [view["ends"][end]["probability_of_failure"] for end in ("near", "far")]
        return [_finite(c, not_available) for c in cells]

    input_rows = [list(row) for row in rows]
    header_row = key_row - 1 if key_row > 0 else None
    out_suffix = suffix
    target = folder / (results_name + out_suffix)
    case_rows = {r for r, _, _ in cases}
    if output == "right":
        out_rows = []
        for index, row in enumerate(input_rows):
            if index == header_row:
                out_rows.append(row + headers)
            elif index == key_row:
                out_rows.append(row + [None] * len(headers))
            elif index in case_rows:
                for r, _name, combination, outcome in [c for c in computed if c[0] == index]:
                    out_rows.append(row + result_cells(combination, outcome))
            elif index > key_row:
                continue  # an empty row skipped
            else:
                out_rows.append(row)
        sheets = [(words(SHEET_TEXTS["cases"]), out_rows)]
    else:
        results_rows = [[words(SHEET_TEXTS["case"])] + headers]
        for r, name, combination, outcome in computed:
            results_rows.append([name] + result_cells(combination, outcome))
        sheets = [(words(SHEET_TEXTS["cases"]), input_rows), (words(SHEET_TEXTS["results"]), results_rows)]
    folder.mkdir(parents=True, exist_ok=True)
    _write_rows(target, sheets)
    log_path = folder / (words(ERRORS_NAME).format(sheet=sheet.stem) + ".txt")
    head = say("automation.no_errors") if not errors else say("automation.errors", count=len(errors))
    lines = [m.render(words) for m in [head, *errors, *notes]]
    write_out(log_path, ("\n".join(lines) + "\n").encode("utf-8"))
    return {"project_id": project_id, "sheet": str(sheet), "output": str(target), "log": str(log_path),
            "cases": len(cases), "computed": done, "cancelled": stopped,
            "errors": [e.as_dict() for e in errors], "notes": [n.as_dict() for n in notes], "projects": saved,
            "combinations": [list(c) for c in combinations] if many else None,
            "columns": [v.key for _, v in columns], "results": headers}


def wedge_value(wedge: dict, item, units: str, joint: int | None = None, words: Words = _same):
    """A datum of a wedge as a cell of a sheet: a number with all its figures in the units of the project (a sheet
    computes with it: decision 28), or the words of the list of wedges where it is no number («Stable»,
    «Unreachable», «—», a failure mode)."""

    if item.key == "fs":
        value = float(wedge["fs"])
        return value if math.isfinite(value) else written.fs_text(value, words)
    if item.key == "scale_factor":
        return float(wedge.get("scale_factor", 1.0))
    if item.quantity is None:
        return written.value_text(wedge, item, units, joint, words)
    raw = wedge["joints"][joint][item.key] if item.per_joint else wedge[item.key]
    if raw is None or (isinstance(raw, float) and not math.isfinite(raw)):
        return written.value_text(wedge, item, units, joint, words)
    return unit_systems.to_units(raw, item.quantity, units)


def _finite(value, not_available: str):
    if isinstance(value, float) and not math.isfinite(value):
        return not_available
    return value


def _with_combination(joints, combination):
    return replace(joints, combination=tuple(combination))


def _outcome(results: dict, words: Words) -> dict:
    """The wedges of a case (and its probabilistic view), or why it has none."""

    out: dict = {}
    wedges = results.get(WEDGES)
    if wedges is None or wedges.error is not None:
        reason = wedges.error if wedges is not None else say("wedge.not_computed")
        out["reason"] = reason.render(words)
        out["wedges"] = []
        return out
    out["wedges"] = list(wedges.data["wedges"])
    if not any(w.get("valid") for w in out["wedges"]):
        # decision 28: why, as the list of wedges says it: a note of the calculation (joints parallel…), the reason
        # of a code that forms none, or of a wedge that is not valid
        why = (list(wedges.data.get("notes") or []) + [n["reason"] for n in wedges.data.get("not_formed") or []]
               + [w["reason"] for w in out["wedges"] if w.get("reason")])
        out["reason"] = _said_text(why[0], words) if why else say("automation.none").render(words)
    probabilistic = results.get("probabilistic")
    if probabilistic is not None and probabilistic.error is None and probabilistic.data is not None:
        from ogr_infrablock.core.probabilistic import results as summaries

        out["probability"] = summaries.probability_view(probabilistic.data, "probability")
    return out


def _said_text(message: dict, words: Words) -> str:
    return said_of(message).render(words)

