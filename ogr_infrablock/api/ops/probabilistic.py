# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The probabilistic analysis through the API (spec 012, RF-1 to RF-8, RF-10, RF-13, RF-14, RF-16, RF-18 to RF-25,
RF-27; decision 36).

``probabilistic_get`` gives the type of analysis, the part ``probabilistic`` as the file writes it, the variables that
act (or why the calculation would be refused) and the state of the result. ``probabilistic_set`` changes any of them in
one step «Probabilistic settings» (``type``: «deterministic» or «probabilistic»; the variables of the bolt and the
shotcrete properties and of the field stress replace those given; RF-8: a distribution of what does not act, or beyond
the range of its datum, is refused by its path). The distributions of the joints go with ``joints_set``.

The results (``compute`` computes them): ``probability_view`` (each segment and end wedge at a percentile),
``probabilistic_values`` (the values of a datum in a place, or of an input column, with their statistics, histogram,
fit or input density, and cumulative), ``probabilistic_scatter``, ``probabilistic_nearest`` (the sample of a point of a
chart), ``probabilistic_sample`` (the wedges of a sample: the «picked» one), ``probabilistic_model`` (a new
deterministic project with the values of a sample) and ``probabilistic_export`` (CSV in the units of the project).
Values in internal units, but the CSV.
"""

from __future__ import annotations

import csv
import io
import math
from pathlib import Path
from typing import Any, Mapping

import numpy as np

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.api.ops.project import project_summary, recompute
from ogr_infrablock.api.workspace import ApiError, Workspace
from ogr_infrablock.core.messages import FieldError, ProjectError, Term, say
from ogr_infrablock.core.probabilistic import results as summaries
from ogr_infrablock.core.probabilistic.analysis import KEY
from ogr_infrablock.core.probabilistic.model import AREAS, PROBABILISTIC, read_dists, BOLT_KEYS, SHOTCRETE_KEYS, \
    STRESS_KEYS
from ogr_infrablock.core.probabilistic.variables import check_variable, columns_of, deterministic_project, \
    sample_project, variables, why_not
from ogr_infrablock.core.project.document import Document, State
from ogr_infrablock.core.project.sections import SETTINGS

#: the name of the step of this spec (a text of the interface)
STEP = "Probabilistic settings"
#: RF-1: the types of analysis
TYPES = ("deterministic", "probabilistic")
_AREA_KEYS = {"bolts": BOLT_KEYS, "shotcrete": SHOTCRETE_KEYS, "stress": STRESS_KEYS}


def _type_of(project) -> str:
    return "probabilistic" if project.section("settings").analyses.get(KEY) else "deterministic"


def describe(project) -> dict:
    """The type, the part as written and the variables that act ({name, columns, path}); ``problem``, why the
    calculation would be refused (a distribution out of range, none at all)."""

    out: dict[str, Any] = {"type": _type_of(project), "probabilistic": PROBABILISTIC.write(project.section(KEY))}
    try:
        found, correlations = variables(project)
    except FieldError as error:
        out.update(variables=[], columns=[], correlations=[], problem=error.said.as_dict())
        return out
    out["variables"] = [{"name": v.name, "columns": list(v.columns), "path": v.path} for v in found]
    out["columns"] = columns_of(found)
    out["correlations"] = [{"first": c.first, "second": c.second, "coefficient": c.coefficient} for c in correlations]
    out["problem"] = None if found else say("probabilistic.no_variable").as_dict()
    return out


def probabilistic_get(workspace: Workspace, project_id: str) -> dict:
    """The probabilistic analysis: its type, sampling, seed and the random variables of bolts, shotcrete and stress."""

    document = workspace.get(project_id)
    return {"project_id": project_id, "units": document.project.units, **describe(document.project),
            "state": document.state_of(KEY).value}


def _variables_given(data: dict, area: str, given: Any, project) -> None:
    """RF-8: the variables of ``area`` given (they replace those there were), each refused by its path when it does
    not act."""

    where = "probabilistic.variables." + area
    if area == "stress":
        read = read_dists(given, where, STRESS_KEYS)
        for datum, dist in read.items():
            reason = None if dist.fixed else why_not(project, "stress", "", datum)
            if reason is not None:
                raise FieldError("distribution.not_acting", where + "." + datum, reason=Term(reason))
            check_variable(project, "stress", "", datum, dist, where + "." + datum)
    else:
        if not isinstance(given, Mapping):
            read_dists(given, where, ())  # says what is wrong by its path
        for key, dists in given.items():
            read = read_dists(dists, where + "." + key, _AREA_KEYS[area])
            for datum, dist in read.items():
                reason = None if dist.fixed else why_not(project, area, key, datum)
                if reason is not None:
                    raise FieldError("distribution.not_acting", ".".join((where, key, datum)), reason=Term(reason))
                check_variable(project, area, key, datum, dist, ".".join((where, key, datum)))
    data["variables"][area] = given


def probabilistic_set(workspace: Workspace, project_id: str, type: str | None = None, method: str | None = None,
                      samples: int | None = None, seed: int | None = None, random_seed: bool | None = None,
                      location_scaling: bool | None = None, all_combinations: bool | None = None,
                      random_bolt_offset: bool | None = None, bolts: Mapping | None = None,
                      shotcrete: Mapping | None = None, stress: Mapping | None = None,
                      compute: bool | None = None) -> dict:
    """RF-1 to RF-3, RF-6, RF-7, RF-11, RF-12: what is given changed, in one step «Probabilistic settings»."""

    document = workspace.get(project_id)
    project = document.project
    if type is not None:
        if type not in TYPES:
            raise FieldError("field.choice", "type", found=str(type), allowed=", ".join(TYPES))
        analyses = {**project.section("settings").analyses, KEY: type == "probabilistic"}
        project = project.with_section("settings", SETTINGS.read({"analyses": analyses}, "settings"))
    data = PROBABILISTIC.write(project.section(KEY))
    for key, value in (("method", method), ("samples", samples), ("location_scaling", location_scaling),
                       ("all_combinations", all_combinations), ("random_bolt_offset", random_bolt_offset)):
        if value is not None:
            data[key] = value
    if seed is not None:
        data["seed"]["value"] = seed
    if random_seed is not None:
        data["seed"]["random"] = random_seed
    for area, given in zip(AREAS, (bolts, shotcrete, stress)):
        if given is not None:
            _variables_given(data, area, given, project)
    value = PROBABILISTIC.read(data, KEY)
    changed = project.with_section(KEY, value)
    variables(changed)  # RF-8: a distribution beyond the range of its datum is refused by its path
    document.edit(STEP, changed)
    recompute(workspace, project_id, compute)
    return {**project_summary(workspace, project_id), "probabilistic": describe(document.project)}


# ------------------------------------------------------------ the results (RF-10, RF-13, RF-14, RF-16, RF-18 to RF-25)


def result_of(workspace: Workspace, project_id: str) -> dict:
    """The probabilistic result of the model in use, or why there is none."""

    document = workspace.get(project_id)
    state = document.state_of(KEY)
    if state is State.DISABLED:
        raise ApiError(say("probabilistic.deterministic"))
    result = document.results.get(KEY)
    if state is State.FAILED:
        raise ApiError(result.error)
    if state is not State.CURRENT or result is None or result.data is None:
        raise ApiError(say("probabilistic.no_result"))
    return dict(result.data)


def probability_view(workspace: Workspace, project_id: str, datum: str = "pressure", percentile: float = 100.0) -> dict:
    """RF-10, RF-14, RF-16: each segment and each end wedge at ``percentile``: its samples, valid ones, failed ones,
    probabilities and the value of ``datum`` with its sample."""

    result = result_of(workspace, project_id)
    view = summaries.probability_view(result, datum, float(percentile))
    return {"project_id": project_id, "samples": result["samples"], "seed": result["seed"],
            "design_fs": result["design_fs"], **view}


def _place(result: dict, datum: str, segments, end, column):
    """The values, valid and failed flags of a datum in a place, or of an input column (in the samples whose place is
    given, its valid and failed flags; otherwise all valid)."""

    if column is not None:
        values = summaries.input_values(result, column)
        if segments is None and end is None:
            n = len(values)
            return values, np.ones(n, dtype=bool), np.zeros(n, dtype=bool)
        _, valid, failed = summaries.place_values(result, "fs", segments, end)
        return values, valid, failed
    if (segments is None) == (end is None):
        raise FieldError("probabilistic.location", "segments")
    values, valid, failed = summaries.place_values(result, datum, segments, end)
    return values, valid, failed


def probabilistic_values(workspace: Workspace, project_id: str, datum: str = "pressure", segments=None,
                         end: str | None = None, column: str | None = None, bins: int = 30, fit: bool = False,
                         input_distribution: bool = False) -> dict:
    """RF-20 to RF-23: the values of ``datum`` in a place (``segments`` or ``end``), or of the input ``column``, per
    sample (NaN without a value), which samples are valid there and which fail, the statistics with the ones left out,
    the histogram (``bins``) with the failed counts, the best fit (``fit``, a result) or the density of the input
    (``input_distribution``, a scalar input), the cumulative, and ``notes``: why there are no bars (a range that cannot
    be divided into intervals) or no fit (a constant variable; spec 012, decisions 41 and 42)."""

    result = result_of(workspace, project_id)
    values, valid, failed = _place(result, datum, segments, end, column)
    distribution = None
    if column is not None and input_distribution:
        distribution = summaries.column_of(result, column)["distribution"]
    shown = np.where(valid, values, np.nan)
    data = summaries.histogram_data(shown, failed, int(bins) if isinstance(bins, int) and not isinstance(bins, bool)
                                    else bins, fit=fit and column is None, distribution=distribution)
    return {"project_id": project_id, "datum": datum if column is None else column, "values": shown.tolist(),
            "valid": valid.tolist(), "failed": failed.tolist(), **data,
            "cumulative": summaries.cumulative_data(shown)}


def probabilistic_scatter(workspace: Workspace, project_id: str, x: str, y: str, segments=None,
                          end: str | None = None) -> dict:
    """RF-22: two data (each a datum of the place or an input column, by name) of the samples valid in the place, with
    the failed ones, the correlation and the regression line."""

    result = result_of(workspace, project_id)

    def values_of(name: str):
        if name in summaries.PLACE_DATA:
            return _place(result, name, segments, end, None)
        return _place(result, "fs", segments, end, name)

    xs, valid, failed = values_of(x)
    ys, _, _ = values_of(y)
    xs, ys = np.where(valid, xs, np.nan), np.where(valid, ys, np.nan)
    data = summaries.scatter_data(xs, ys)
    data["failed"] = [bool(failed[i]) for i in data["samples"]]
    return {"project_id": project_id, "x_datum": x, "y_datum": y, **data}


def probabilistic_nearest(workspace: Workspace, project_id: str, value: float, datum: str = "pressure",
                          segments=None, end: str | None = None, column: str | None = None, y: str | None = None,
                          y_value: float | None = None, x_scale: float = 1.0, y_scale: float = 1.0) -> dict:
    """RF-18: the sample nearest a point of a chart of ``datum`` (or ``column``) in a place; with ``y``, of a scatter."""

    result = result_of(workspace, project_id)
    values, valid, _ = _place(result, datum, segments, end, column)
    values = np.where(valid, values, np.nan)
    other = None
    if y is not None:
        other, _, _ = _place(result, y, segments, end, None) if y in summaries.PLACE_DATA else \
            _place(result, "fs", segments, end, y)
        other = np.where(valid, other, np.nan)
    sample = summaries.nearest(values, float(value), other, None if y_value is None else float(y_value),
                               float(x_scale), float(y_scale))
    return {"project_id": project_id, "sample": sample}


def _sample_number(result: dict, sample: Any) -> int:
    count = int(result["samples"])
    if isinstance(sample, bool) or not isinstance(sample, (int, np.integer)) or not 0 <= int(sample) < count:
        raise FieldError("probabilistic.no_sample", "sample", number=sample, count=count)
    return int(sample)


def _sample_inputs(result: dict, job: int):
    columns = [c["name"] for c in result["columns"]]
    row = result["inputs"][int(result["subsample"][job])]
    combination = tuple(result["combinations"][int(result["combination"][job])])
    return columns, row, combination


def probabilistic_sample(workspace: Workspace, project_id: str, sample: int, segment: int | None = None,
                         datum: str = "pressure") -> dict:
    """RF-16, RF-18 (decision 25): the wedges of ``sample`` (from 0), computed again from its project as in the
    calculation, with its input values and its combination. ``segment`` (from 1; decision 46): with «location dependent
    scaling», each scaled perimeter wedge is the one of its code placed on that segment that gives the least favourable
    ``datum`` there (pressure, depth, weight: the largest; fs, probability: the least factor of safety), as the
    calculation counted it; left out, the wedges of the deterministic analysis."""

    from ogr_infrablock.core.wedges.compute import LEAST_FAVOURABLE, compute_wedges, wedges_on_segment

    result = result_of(workspace, project_id)
    job = _sample_number(result, sample)
    columns, row, combination = _sample_inputs(result, job)
    project = workspace.get(project_id).project
    count = int(result["segment_count"])
    if segment is not None and (isinstance(segment, bool) or not isinstance(segment, (int, np.integer))
                                or not 1 <= int(segment) <= count):
        raise FieldError("probabilistic.no_segment", "segment", number=segment, count=count)
    if datum not in LEAST_FAVOURABLE:
        raise FieldError("field.choice", "datum", found=datum, allowed=", ".join(LEAST_FAVOURABLE))
    placed = segment is not None and bool(result.get("location_scaling"))
    wedges = compute_wedges(sample_project(project, columns, row, combination), positions=placed)
    if placed:
        wedges = wedges_on_segment(wedges, int(segment), datum)
    return {"project_id": project_id, "sample": job, "inputs": dict(zip(columns, row)),
            "combination": list(combination), "segment": None if segment is None else int(segment),
            "wedges": wedges.data()}


def probabilistic_model(workspace: Workspace, project_id: str, sample: int, compute: bool | None = None) -> dict:
    """RF-19 (decision 26): a new project, deterministic and without distributions, with the values of ``sample``."""

    result = result_of(workspace, project_id)
    job = _sample_number(result, sample)
    columns, row, combination = _sample_inputs(result, job)
    project = workspace.get(project_id).project
    combos = len(result["combinations"]) > 1
    model = deterministic_project(project, columns, row, combination if combos else None)
    new_id = workspace.add(Document(model))
    recompute(workspace, new_id, compute)
    return {**project_summary(workspace, new_id), "from_project": project_id, "sample": job}


# ------------------------------------------------------------ CSV (RF-24, decision 34)


def _written(value: Any, quantity: str | None, units: str) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, (int, np.integer)) and not isinstance(value, bool):
        return str(int(value))
    value = float(value)
    if math.isnan(value):
        return ""
    if math.isinf(value):
        return "inf" if value > 0 else "-inf"
    if quantity is None:
        return repr(value)
    from ogr_coreblock.units import from_internal

    shown = from_internal(np.array([value]), unit_systems.quantity(quantity), unit_systems.system(units))
    return repr(float(np.asarray(shown).reshape(-1)[0]))


def _symbol(quantity: str | None, units: str) -> str:
    if quantity is None:
        return ""
    return " (" + unit_systems.system(units).symbol(unit_systems.quantity(quantity)) + ")"


def export_text(result: dict, what: str, units: str, datum: str = "pressure", percentile: float = 100.0) -> str:
    """RF-24: the CSV of the samples or of the probability view, in the units of the project."""

    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    if what == "samples":
        header, rows = summaries.samples_table(result)
        writer.writerow([key + _symbol(quantity, units) for key, quantity, _ in header])
        quantities = [quantity for _, quantity, _ in header]
        for row in rows:
            writer.writerow([_written(v, q, units) for v, q in zip(row, quantities)])
        return out.getvalue()
    if what != "view":
        raise FieldError("field.choice", "what", found=str(what), allowed="samples, view")
    view = summaries.probability_view(result, datum, float(percentile))
    quantity = {"pressure": "stress", "depth": "length", "weight": "force"}.get(datum)
    writer.writerow(["segment", "samples", "valid", "failed", "probability of failure", "probability of sliding",
                     datum + " at " + repr(float(percentile)) + _symbol(quantity, units)])
    for row in view["segments"]:
        writer.writerow([row["segment"], row["samples"], row["valid"], row["failed"],
                         _written(row["probability_of_failure"], None, units),
                         _written(row["probability_of_sliding"], None, units), _written(row["value"], quantity, units)])
    for end, row in view["ends"].items():
        writer.writerow([end, row["samples"], row["valid"], row["failed"],
                         _written(row["probability_of_failure"], None, units),
                         _written(row["probability_of_sliding"], None, units), _written(row["value"], quantity, units)])
    return out.getvalue()


def probabilistic_export(workspace: Workspace, project_id: str, path: str | Path, what: str = "samples",
                         datum: str = "pressure", percentile: float = 100.0) -> dict:
    """RF-24: write the CSV of ``what`` («samples» or «view») to ``path``; spec 014, RF-16: a spreadsheet with the same
    rows when ``path`` ends in .xlsx."""

    result = result_of(workspace, project_id)
    text = export_text(result, what, workspace.get(project_id).project.units, datum, percentile)
    path = Path(path)
    if path.suffix.lower() == ".xlsx":
        from ogr_infrablock.api.ops.exports import write_out
        from ogr_infrablock.core.report import xlsx

        write_out(path, xlsx.workbook([("Samples" if what == "samples" else "Probability View", xlsx.from_csv(text))]))
        return {"project_id": project_id, "path": str(path), "rows": text.count("\n") - 1}
    try:
        path.write_text(text, encoding="utf-8", newline="")
    except OSError as error:
        raise ProjectError(say("file.cannot_write", name=path.name, reason=error.strerror or str(error))) from None
    return {"project_id": project_id, "path": str(path), "rows": text.count("\n") - 1}
