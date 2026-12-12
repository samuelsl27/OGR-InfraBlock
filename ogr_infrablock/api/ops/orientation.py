# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The orientation of the tunnel through the API (spec 013, RF-1 to RF-21; decision 29).

``orientation_get`` gives the settings of the sweep as the file writes them, the data there are (those of the program
and those of the user), how many orientations, combinations and calculations, the estimate of the time when asked and
the state of the result. ``orientation_set`` changes the settings in one step «Tunnel orientation settings» (a bad value
is refused by its path). ``orientation_compute`` computes the sweep (it is never computed by «compute»: decision 16),
with progress, Cancel and processes. ``user_data_check`` checks an expression and a name, for the dialog to validate as
the user writes.

The results: ``orientation_plot`` (the grid of a datum, with the combination of each value, the axis of the model and the
least and largest values), ``orientation_critical`` (the critical list of the analyzer), ``orientation_use`` (an
orientation and a combination put in the model in one step «Use orientation») and ``orientation_export`` (the list or
the grid to CSV in the units of the project). Values in internal units, but the CSV.
"""

from __future__ import annotations

import csv
import io
import math
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

import numpy as np

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.api.ops.project import project_summary, recompute
from ogr_infrablock.api.workspace import ApiError, Workspace
from ogr_infrablock.core.messages import FieldError, ProjectError, say
from ogr_infrablock.core.orientation import data as sweep_data
from ogr_infrablock.core.orientation.analysis import KEY
from ogr_infrablock.core.orientation.engine import calculations, combinations_of, estimate, grid
from ogr_infrablock.core.orientation.model import ORIENTATION
from ogr_infrablock.core.project.compute import Cancelled, Progress, compute as compute_results
from ogr_infrablock.core.project.document import State
from ogr_infrablock.core.project.sections import expect_object

#: the steps of this spec (texts of the interface)
STEPS = {"settings": "Tunnel orientation settings", "use": "Use orientation"}
#: RF-6: the critical values
CRITICAL = ("minimum", "maximum")
#: decision 13: the searches the reference program advises against with every combination (datum, critical value)
NOT_ADVISED = {("max_pressure", "minimum"), ("min_fs", "maximum")}


def datum_text(datum: str, design_fs: float) -> str:
    """The English name of a datum of the program, with the design factor of safety where it has one (B5); a datum of
    the user is its name."""

    if datum in sweep_data.BY_KEY:
        return sweep_data.BY_KEY[datum].text.format(fs=f"{design_fs:.3f}")
    return datum


def data_list(project) -> list[dict]:
    """RF-1, RF-17: the data of the program then those of the user, as the drop-downs list them."""

    design = float(project.section("analysis").design_fs)
    out = [{"key": d.key, "text": d.text, "fs": f"{design:.3f}", "quantity": d.quantity, "integer": d.integer,
            "user": False} for d in sweep_data.DATA]
    out += [{"key": d.name, "text": d.name, "fs": None, "quantity": None, "integer": False, "user": True,
             "expression": d.expression} for d in project.section(KEY).user_data]
    return out


def _combinations_reason(project) -> Any:
    """Decision 31: with three joints there is one combination (the box changes nothing)."""

    count = project.section("joints").count
    return None if count > 3 else say("orientation.one_combination").as_dict()


def describe(project, with_estimate: bool = False, one: float | None = None) -> dict:
    axis, trends, plunges, notes = grid(project)
    combinations = combinations_of(project)
    out = {"orientation": ORIENTATION.write(project.section(KEY)), "axis": axis, "trends": len(trends),
           "plunges": len(plunges), "combinations": len(combinations), "calculations": calculations(project),
           "data": data_list(project), "notes": [n.as_dict() for n in notes],
           "shaft": project.section("analysis").shaft, "combinations_reason": _combinations_reason(project)}
    if with_estimate:
        out["estimate"] = estimate(project, one=one)
    return out


def orientation_get(workspace: Workspace, project_id: str, estimate: bool = False, settings: Mapping | None = None,
                    one: float | None = None) -> dict:
    """The settings, the data, the size of the sweep (and its estimate with ``estimate``: ``one``, the seconds of one
    calculation already timed, saves timing it again) and the state of the result. With ``settings`` (as
    ``orientation_set`` takes them), what those would give, without changing the project (a dialog that estimates as
    the user writes)."""

    document = workspace.get(project_id)
    project = document.project
    if settings is not None:
        project = project.with_section(KEY, _settings_value(project, **settings))
    return {"project_id": project_id, "units": project.units, **describe(project, estimate, one),
            "state": document.state_of(KEY).value}


def _settings_value(project, axis=None, trend=None, plunge=None, wedges=None, all_combinations=None, combine=None,
                    user_data=None, trace=None):
    """The part with what is given changed (a bad value is refused by its path)."""

    data = ORIENTATION.write(project.section(KEY))
    for key, value in (("axis", axis), ("wedges", wedges), ("all_combinations", all_combinations),
                       ("combine", combine)):
        if value is not None:
            data[key] = value
    for key, value in (("trend", trend), ("plunge", plunge)):
        if value is not None:
            if not isinstance(value, Mapping):
                expect_object(value, f"{KEY}.{key}", ())  # says what it is by its path
            data[key] = {**data[key], **value}
    if user_data is not None:
        data["user_data"] = [dict(d) for d in user_data]
    if trace is not None:
        data["trace"] = [dict(p) for p in trace]
    return ORIENTATION.read(data, KEY)


def orientation_set(workspace: Workspace, project_id: str, axis: str | None = None, trend: Mapping | None = None,
                    plunge: Mapping | None = None, wedges: str | int | None = None,
                    all_combinations: bool | None = None, combine: str | None = None,
                    user_data: Sequence[Mapping] | None = None, trace: Sequence[Mapping] | None = None) -> dict:
    """RF-3, RF-4, RF-17, RF-18: what is given changed, in one step «Tunnel orientation settings» (``trend`` and
    ``plunge`` are partial: ``{"intervals": 18}``; ``user_data`` and ``trace`` replace the lists)."""

    document = workspace.get(project_id)
    value = _settings_value(document.project, axis, trend, plunge, wedges, all_combinations, combine, user_data, trace)
    if value == document.project.section(KEY):
        return {**project_summary(workspace, project_id), "orientation": describe(document.project)}
    document.edit(STEPS["settings"], document.project.with_section(KEY, value))
    return {**project_summary(workspace, project_id), "orientation": describe(document.project)}


def orientation_compute(workspace: Workspace, project_id: str, cancelled: Cancelled | None = None,
                        progress: Progress | None = None, workers: int | None = None) -> dict:
    """RF-19: the sweep computed and kept with the project (a cancelled one raises and keeps the previous result)."""

    from ogr_infrablock.core.probabilistic.engine import workers_for

    document = workspace.get(project_id)
    with workers_for(workers):
        document.store(compute_results(document.project, keys=(KEY,), cancelled=cancelled or (lambda: False),
                                       progress=progress))
    if document.state_of(KEY) is State.FAILED:
        raise ProjectError(document.results[KEY].error)
    return {**project_summary(workspace, project_id), "orientation": {"state": document.state_of(KEY).value}}


def user_data_check(workspace: Workspace, project_id: str, expression: str, datum: str | None = None,
                    previous: str | None = None) -> dict:
    """Decision 15: whether ``expression`` (and the name ``datum``, when given: not a datum of the program nor another
    datum of the user than ``previous``) would be accepted; ``error`` says why not, by its field."""

    document = workspace.get(project_id)
    from ogr_infrablock.core.orientation.expression import compile_expression

    try:
        if datum is not None:
            others = [d for d in document.project.section(KEY).user_data if d.name != previous]
            listed = [{"name": d.name, "expression": d.expression} for d in others]
            from ogr_infrablock.core.orientation.model import read_user_data

            read_user_data(listed + [{"name": datum, "expression": expression}], "user_data")
        compiled = compile_expression(expression, "expression")
    except FieldError as error:
        return {"valid": False, "error": error.said.as_dict(), "path": error.path, "names": []}
    return {"valid": True, "error": None, "path": None, "names": list(compiled.names)}


# ------------------------------------------------------------ the results (RF-6 to RF-9, RF-11 to RF-16, RF-20)


def result_of(workspace: Workspace, project_id: str) -> tuple[Any, dict, str]:
    """The project, the result of the sweep (current or out of date: RF-9) and its state; without one, why."""

    document = workspace.get(project_id)
    state = document.state_of(KEY)
    if state is State.MISSING or KEY not in document.results:
        raise ApiError(say("orientation.no_result"))
    if state is State.FAILED:
        raise ProjectError(document.results[KEY].error)
    return document.project, document.results[KEY].data, state.value


def _datum(project, datum: str | None) -> str:
    datum = datum or sweep_data.DEFAULT_DATUM
    if datum not in sweep_data.BY_KEY and project.section(KEY).user_datum(datum) is None:
        raise FieldError("orientation.no_datum", "datum", name=str(datum))
    return datum


def _selection(project, wedges) -> str | int:
    if wedges is None:
        return project.section(KEY).wedges
    from ogr_infrablock.core.orientation.model import read_wedges

    return read_wedges(wedges, "wedges")


def _values(project, result, datum: str, wedges) -> tuple[np.ndarray, int]:
    return sweep_data.datum_values(result, datum, _selection(project, wedges), project.section(KEY).user_data)


def _place(result, i: int, j: int, value: float, combination: int | None) -> dict:
    return {"trend": float(result["trends"][i]), "plunge": float(result["plunges"][j]), "value": float(value),
            "combination": None if combination is None or combination < 0 else int(combination)}


def _axis(project) -> dict:
    from ogr_infrablock.core.excavation.model import axis_of

    trend, plunge = axis_of(project)
    return {"trend": float(trend), "plunge": float(plunge)}


def orientation_plot(workspace: Workspace, project_id: str, datum: str | None = None, wedges: str | int | None = None,
                     combine: str | None = None) -> dict:
    """RF-11 to RF-16, RF-4: the datum (RF-16: the largest pressure by default) in every orientation (T × P) taken among
    the combinations as ``combine`` says (the settings' by default; decision 11), the combination of each value, the
    axis of the model, the least and the largest values with their orientation, and what to say."""

    project, result, state = result_of(workspace, project_id)
    datum = _datum(project, datum)
    how = combine or project.section(KEY).combine
    if how not in ("worst", "best", "mean"):
        raise FieldError("field.choice", "combine", found=str(how), allowed="worst, best, mean")
    values, invalid = _values(project, result, datum, wedges)
    combined, which = sweep_data.combine(values, how, sweep_data.worst_is_least(datum))
    known = ~np.isnan(combined)
    out: dict[str, Any] = {
        "project_id": project_id, "units": project.units, "state": state, "datum": datum,
        "text": datum_text(datum, float(result["design_fs"])),
        "quantity": sweep_data.BY_KEY[datum].quantity if datum in sweep_data.BY_KEY else None,
        "integer": sweep_data.is_integer(datum), "worst_is_least": sweep_data.worst_is_least(datum),
        "axis": result["axis"], "trends": list(result["trends"]), "plunges": list(result["plunges"]),
        "combinations": [list(c) for c in result["combinations"]], "combine": how,
        "values": combined.tolist(), "combination": which.tolist(), "current": _axis(project),
        "minimum": None, "maximum": None, "invalid": invalid, "unreachable": 0,
        "notes": list(result.get("notes", []))}
    finite = known & np.isfinite(combined)
    if finite.any() or known.any():
        pool = finite if finite.any() else known
        masked_low = np.where(pool, combined, np.inf)
        masked_high = np.where(pool, combined, -np.inf)
        i, j = np.unravel_index(int(np.argmin(masked_low)), combined.shape)
        out["minimum"] = _place(result, i, j, combined[i, j], which[i, j])
        i, j = np.unravel_index(int(np.argmax(masked_high)), combined.shape)
        out["maximum"] = _place(result, i, j, combined[i, j], which[i, j])
    if datum == "max_pressure":
        arrays = sweep_data.arrays(result)
        numbers = [n - 1 for n in sweep_data.selection_numbers(_selection(project, wedges))]
        unreachable = ((arrays["mode"][..., numbers] != sweep_data.NO_WEDGE)
                       & np.isnan(arrays["pressure"][..., numbers])).any(axis=-1)
        out["unreachable"] = int(unreachable.sum())
        if out["unreachable"]:
            out["notes"].append(say("orientation.unreachable", count=out["unreachable"]).as_dict())
    if invalid:
        out["notes"].append(say("orientation.invalid_points", count=invalid).as_dict())
    return out


def orientation_critical(workspace: Workspace, project_id: str, datum: str | None = None, critical: str = "minimum",
                         following: int = 10, wedges: str | int | None = None) -> dict:
    """RF-6, RF-7, RF-20 (decisions 12, 13): every combination and orientation with the critical value of the datum,
    then the ``following`` ones by value; and the note of a search the reference advises against."""

    project, result, state = result_of(workspace, project_id)
    datum = _datum(project, datum)
    if critical not in CRITICAL:
        raise FieldError("field.choice", "critical", found=str(critical), allowed=", ".join(CRITICAL))
    if isinstance(following, bool) or not isinstance(following, int) or not 0 <= following <= 1000:
        raise FieldError("orientation.whole", "following", minimum="0", maximum="1000")
    values, invalid = _values(project, result, datum, wedges)
    rows, value = sweep_data.critical_rows(values, critical, following)
    combinations = result["combinations"]
    out_rows = [{"combination": c + 1, "joints": list(combinations[c]), "trend": float(result["trends"][i]),
                 "plunge": float(result["plunges"][j]), "value": v, "critical": tie} for i, j, c, v, tie in rows]
    every = len(combinations) > 1
    note = say("orientation.not_advised").as_dict() if every and (datum, critical) in NOT_ADVISED else None
    return {"project_id": project_id, "units": project.units, "state": state, "datum": datum,
            "text": datum_text(datum, float(result["design_fs"])),
            "quantity": sweep_data.BY_KEY[datum].quantity if datum in sweep_data.BY_KEY else None,
            "critical": critical, "critical_value": value, "rows": out_rows, "note": note, "invalid": invalid}


def orientation_use(workspace: Workspace, project_id: str, trend: float, plunge: float | None = None,
                    combination: Sequence[int] | None = None, compute: bool | None = None) -> dict:
    """RF-8: the orientation (and the combination, when given) in the model in one step «Use orientation» (in a shaft
    the plunge stays: its calculation takes 90°)."""

    from ogr_infrablock.api.ops.excavation import describe as describe_excavation
    from ogr_infrablock.api.ops.excavation import excavation_value
    from ogr_infrablock.api.ops.joints import joints_value

    document = workspace.get(project_id)
    project = document.project
    shaft = project.section("analysis").shaft
    excavation, _step = excavation_value(project, trend=trend,
                                         plunge=None if shaft or plunge is None else plunge)
    changed = project.with_section("excavation", excavation)
    if combination is not None:
        changed = changed.with_section("joints", joints_value(project.section("joints"), combination=combination))
    document.edit(STEPS["use"], changed)
    recompute(workspace, project_id, compute)
    return {**project_summary(workspace, project_id), "excavation": describe_excavation(document.project),
            "combination": list(document.project.section("joints").combination)}


# ------------------------------------------------------------ export (RF-7)


def shown(value: float, quantity: str | None, units: str) -> float:
    """An internal value in the units of the project (a number, for the plot and the CSV)."""

    if quantity is None or not math.isfinite(value):
        return value
    from ogr_coreblock.units import from_internal

    return float(from_internal(value, unit_systems.quantity(quantity), unit_systems.system(units)))


def unit_symbol(quantity: str | None, units: str) -> str:
    return "" if quantity is None else unit_systems.system(units).symbol(unit_systems.quantity(quantity))


def value_cell(value: float, datum: str, quantity: str | None, units: str,
               words: Callable[[str], str] = lambda text: text) -> str:
    """A value of a datum written for a list: «—» without value, «Stable» for an infinite factor of safety, a count as a
    whole number, the rest in the units of the project with their symbol."""

    if value is None or (isinstance(value, float) and math.isnan(value)):
        return "—"
    if math.isinf(value):
        return words("Stable") if datum == "min_fs" else ("∞" if value > 0 else "−∞")
    if sweep_data.is_integer(datum):
        return str(int(round(value)))
    if quantity is None:
        return f"{value:.3f}"
    return unit_systems.write(value, quantity, units)


#: the columns of the critical list (English, texts of the interface)
LIST_COLUMNS = ("Combination", "Joints", "Tunnel Trend", "Tunnel Plunge")


def critical_table(found: dict, words: Callable[[str], str] = lambda text: text, separator: str = "\t") -> str:
    """The critical list as text: a header and a line per row (a tab: the copy; a comma: the CSV), values in the
    units of the project."""

    out = io.StringIO()
    writer = csv.writer(out, delimiter=separator, lineterminator="\n")
    units, datum, quantity = found["units"], found["datum"], found["quantity"]
    symbol = unit_symbol(quantity, units)
    title = words(found["text"]) if found["datum"] in sweep_data.BY_KEY else found["text"]
    writer.writerow([words(c) for c in LIST_COLUMNS] + [f"{title} ({symbol})" if symbol else title])
    for row in found["rows"]:
        value = row["value"]
        if quantity is None or not math.isfinite(value):
            cell = value_cell(value, datum, None, units, words)
        else:
            cell = f"{shown(value, quantity, units):.6g}"
        writer.writerow([row["combination"], ", ".join(str(n) for n in row["joints"]), f"{row['trend']:.2f}",
                         f"{row['plunge']:.2f}", cell])
    return out.getvalue()


def grid_table(plot: dict, words: Callable[[str], str] = lambda text: text, separator: str = ",") -> str:
    """The grid of the plot as text: trend, plunge, value (in the units of the project) and the combination."""

    out = io.StringIO()
    writer = csv.writer(out, delimiter=separator, lineterminator="\n")
    units, quantity = plot["units"], plot["quantity"]
    symbol = unit_symbol(quantity, units)
    title = words(plot["text"]) if plot["datum"] in sweep_data.BY_KEY else plot["text"]
    writer.writerow([words("Tunnel Trend"), words("Tunnel Plunge"), f"{title} ({symbol})" if symbol else title,
                     words("Joints")])
    for i, trend in enumerate(plot["trends"]):
        for j, plunge in enumerate(plot["plunges"]):
            value = plot["values"][i][j]
            which = plot["combination"][i][j]
            joints = ", ".join(str(n) for n in plot["combinations"][which]) if which >= 0 else ""
            cell = "" if math.isnan(value) else (
                str(value) if not math.isfinite(value) else f"{shown(value, quantity, units):.6g}")
            writer.writerow([f"{trend:.2f}", f"{plunge:.2f}", cell, joints])
    return out.getvalue()


def orientation_export(workspace: Workspace, project_id: str, path: str | Path, what: str = "list",
                       datum: str | None = None, critical: str = "minimum", following: int = 10,
                       wedges: str | int | None = None, combine: str | None = None) -> dict:
    """RF-7 (decision 27): the critical list (``what`` «list») or the grid of the plot («grid») to a CSV file in the
    units of the project; spec 014, RF-16: a spreadsheet with the same rows when ``path`` ends in .xlsx."""

    if what == "list":
        text = critical_table(orientation_critical(workspace, project_id, datum, critical, following, wedges),
                              separator=",")
    elif what == "grid":
        text = grid_table(orientation_plot(workspace, project_id, datum, wedges, combine))
    else:
        raise FieldError("field.choice", "what", found=str(what), allowed="list, grid")
    if Path(path).suffix.lower() == ".xlsx":  # spec 014, RF-16: a spreadsheet with the same rows
        from ogr_infrablock.api.ops.exports import write_out
        from ogr_infrablock.core.report import xlsx

        sheet = "Critical Orientations" if what == "list" else "Tunnel Axis Plot"
        write_out(Path(path), xlsx.workbook([(sheet, xlsx.from_csv(text))]))
        return {"project_id": project_id, "path": str(path), "lines": text.count("\n")}
    try:
        Path(path).write_text(text, encoding="utf-8")
    except OSError as error:
        raise ApiError(say("orientation.cannot_write", name=Path(path).name,
                           reason=error.strerror or str(error))) from error
    return {"project_id": project_id, "path": str(path), "lines": text.count("\n")}
