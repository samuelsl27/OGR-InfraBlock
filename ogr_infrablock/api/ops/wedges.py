# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Read the wedges of a project and run the combination analyzer (spec 005, RF-25, RF-27 to RF-32).

``wedges_get`` gives the result of the analysis «wedges» (spec 005, RF-21) for the model in use, computing it
first when it is out of date and ``compute`` is not False; ``wedge_get`` one wedge by its number. The values
are internal units (kN, kPa, m, m², m³, degrees) and the messages English, as every operation. The analyzer
(``combinations_compute``) is not kept with the project (decision 3): it gives its rows and the fingerprint of
the model they belong to. ``table`` writes rows in the units of the project, for the copy and the CSV.
"""

from __future__ import annotations

import csv
import io
import math
from typing import Callable, Sequence

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.api.workspace import ApiError, Workspace
from ogr_infrablock.core.messages import say
from ogr_infrablock.core.project.compute import compute as compute_results
from ogr_infrablock.core.project.document import State
from ogr_infrablock.core.project.fingerprint import combinations_fingerprint, model_fingerprint
from ogr_infrablock.core.wedges import combinations
from ogr_infrablock.core.wedges.analysis import KEY


def wedges_data(workspace: Workspace, project_id: str, compute: bool = True) -> dict:
    """The data of the analysis «wedges» for the model in use (computed now if it is out of date)."""

    document = workspace.get(project_id)
    if document.state_of(KEY) in (State.STALE, State.MISSING) and compute:
        document.store(compute_results(document.project, keys=(KEY,)))
    state = document.state_of(KEY)
    if state is State.FAILED:
        raise ApiError(document.results[KEY].error)
    if state is not State.CURRENT:
        raise ApiError(say("wedge.not_computed"))
    return dict(document.results[KEY].data)


def wedges_get(workspace: Workspace, project_id: str, compute: bool = True) -> dict:
    """RF-25: every wedge of the combination, the codes that form none and why, the support of each segment
    of the section and the critical wedges."""

    return {"project_id": project_id, "units": workspace.get(project_id).project.units,
            "wedges": wedges_data(workspace, project_id, compute)}


def wedge_get(workspace: Workspace, project_id: str, number: int, compute: bool = True) -> dict:
    """RF-25: the data of wedge ``number`` (1 to 10)."""

    data = wedges_data(workspace, project_id, compute)
    for wedge in data["wedges"]:
        if wedge["number"] == number:
            return {"project_id": project_id, "wedge": wedge}
    numbers = ", ".join(str(w["number"]) for w in data["wedges"]) or "—"
    raise ApiError(say("wedge.unknown", number=number, numbers=numbers))


def combinations_compute(workspace: Workspace, project_id: str, sort_by: str = "required_pressure",
                         descending: bool = True, then_by: str | None = "fs", then_descending: bool = False,
                         which: str = "all", cancelled: Callable[[], bool] | None = None,
                         progress: Callable[[int, int], None] | None = None,
                         one_per_combination: bool = False) -> dict:
    """RF-27 to RF-31: the wedges of every combination of three joints, sorted and filtered, the worst of all of them,
    and the fingerprint of the model they were computed for (a later change leaves them out of date: RF-32);
    ``combinations_fingerprint`` does not change with the combination in use. ``one_per_combination``: only the most
    critical wedge of each combination, by ``sort_by`` and then ``then_by``, among those of ``which``."""

    document = workspace.get(project_id)
    project = document.project
    rows = combinations.analyze(project, cancelled or (lambda: False), progress)
    shown = combinations.filter_rows(rows, which)
    if one_per_combination:
        shown = combinations.most_critical(shown, sort_by, then_by)
    shown = combinations.sort_rows(shown, sort_by, descending, then_by, then_descending)
    found = combinations.worst(rows)
    return {"project_id": project_id, "model_fingerprint": model_fingerprint(project),
            "combinations_fingerprint": combinations_fingerprint(project),
            "combinations": len({r.combination for r in rows}), "rows": [r.data() for r in shown],
            "worst": {key: None if row is None else row.data() for key, row in found.items()}}


# ------------------------------------------------------------ the rows in the units of the project (RF-32)

#: the columns of the analyzer: key, English header (a text of the interface), quantity of OGR-CoreBlock 012
COLUMNS: tuple[tuple[str, str, str | None], ...] = (
    ("combination", "Joints", None),
    ("wedge", "Wedge", None),
    ("fs", "Factor of Safety", None),
    ("required_pressure", "Required Pressure", "stress"),
    ("weight", "Weight", "force"),
    ("volume", "Volume", "volume"),
    ("apex_height", "Apex Height", "length"),
    ("mode", "Failure Mode", None),
)


def cell(row: dict, key: str, units: str, words: Callable[[str], str] = lambda text: text) -> str:
    """The text of one cell of a row of the analyzer, in ``units``; ``words`` translates (the window passes
    ``tr``): a stable FS is «Stable», a pressure no support reaches «Unreachable» (RF-14, RF-16)."""

    if key == "combination":
        return "-".join(str(n) for n in row["combination"])
    if key == "wedge":
        return f"{words(row['name'])} [{row['number']}]"
    if key == "mode":
        return mode_words(row["mode"], row["sliding_joints"], words)
    value = row[key]
    if key == "fs":
        return words("Stable") if math.isinf(value) else ("—" if math.isnan(value) else f"{value:.3f}")
    if math.isnan(value):
        return words("Unreachable") if key == "required_pressure" else "—"
    quantity = dict((k, q) for k, _, q in COLUMNS)[key]
    return unit_systems.write(value, quantity, units)


#: the words of a cell that are not a number (texts of the interface)
WORDS = ("Stable", "Unreachable")
#: RF-15: the English of each failure mode (texts of the interface), ``{i}`` and ``{j}`` the joints it slides on
FAILURE_MODES = {"stable": "Unconditionally stable", "falling": "Falling", "lifting": "Lifting",
              "sliding_one": "Sliding on joint {i}", "sliding_two": "Sliding on the intersection of joints {i} and {j}",
              "none": "Not valid"}


def mode_words(mode: str, joints: Sequence[int], words: Callable[[str], str] = lambda text: text) -> str:
    """RF-15: a failure mode in words, with the numbers of the joints it slides on (J1…)."""

    numbers = [f"J{n}" for n in joints] + ["", ""]
    return words(FAILURE_MODES[mode]).format(i=numbers[0], j=numbers[1])


def table(rows: Sequence[dict], units: str, words: Callable[[str], str] = lambda text: text,
          separator: str = "\t") -> str:
    """The rows as text: a header and a line per row, cells in ``units``, separated by a tab (the copy, which
    a spreadsheet pastes) or a comma (CSV, quoted where needed)."""

    out = io.StringIO()
    writer = csv.writer(out, delimiter=separator, lineterminator="\n")
    writer.writerow([words(header) for _, header, _ in COLUMNS])
    for row in rows:
        writer.writerow([cell(row, key, units, words) for key, _, _ in COLUMNS])
    return out.getvalue()

