# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 005, RF-25, RF-27 to RF-32: the wedges and the combination analyzer through the API."""

from __future__ import annotations

import math

from _wedge_projects import COMBINATIONS_JOINTS

from ogr_infrablock.api.ops import call
from ogr_infrablock.api.ops.wedges import table
from ogr_infrablock.api.workspace import ApiError, Workspace


def test_the_wedges_of_the_default_project_and_one_by_its_number():
    workspace = Workspace(auto_compute=False)
    project_id = call(workspace, "project_new")["project_id"]
    # not computed yet: wedges_get computes them
    data = call(workspace, "wedges_get", project_id=project_id)["wedges"]
    assert [w["number"] for w in data["wedges"]][-2:] == [9, 10] and len(data["not_formed"]) == 2
    roof = call(workspace, "wedge_get", project_id=project_id, number=data["wedges"][-3]["number"])["wedge"]
    assert roof["volume"] > 0 and roof["kind"] == "perimeter"
    # the summary of the project gives the same data, now current
    summary = call(workspace, "project_summary", project_id=project_id)
    assert summary["results"]["wedges"]["state"] == "current"
    try:
        call(workspace, "wedge_get", project_id=project_id, number=11)
    except ApiError as error:
        assert error.said.code == "wedge.unknown" and "the wedges are" in error.said.english
    else:
        raise AssertionError("a wedge that is not there was given")


def test_without_computing_an_out_of_date_result_is_refused():
    workspace = Workspace(auto_compute=False)
    project_id = call(workspace, "project_new")["project_id"]
    try:
        call(workspace, "wedges_get", project_id=project_id, compute=False)
    except ApiError as error:
        assert error.said.code == "wedge.not_computed"
    else:
        raise AssertionError("an out-of-date result was given")


def test_the_combination_analyzer_through_the_api():
    workspace = Workspace(auto_compute=False)
    project_id = call(workspace, "project_new")["project_id"]
    call(workspace, "joints_set", project_id=project_id,
         joints=[{"dip": d, "dip_direction": a} for d, a, _ in COMBINATIONS_JOINTS])
    steps = []
    found = call(workspace, "combinations_compute", project_id=project_id, sort_by="fs", descending=False,
                 then_by=None, which="end", progress=lambda done, total: steps.append(done))
    assert found["combinations"] == 10 and steps[-1] == 10
    assert {row["kind"] for row in found["rows"]} == {"end"}
    fs = [row["fs"] for row in found["rows"] if row["valid"]]
    assert fs == sorted(fs)
    # the worst is that of every row, not only of those shown
    assert found["worst"]["min_fs"]["fs"] <= min(fs)
    # the rows in the units of the project, as the copy and the CSV write them
    text = table(found["rows"][:2], "metric_mpa")
    header, first = text.splitlines()[:2]
    assert header.split("\t")[0] == "Joints" and first.split("\t")[1].endswith("]")
    assert "MPa" in first or "—" in first or "Unreachable" in first
    stable = dict(found["rows"][0], fs=math.inf)
    assert table([stable], "metric_kpa").splitlines()[1].split("\t")[2] == "Stable"
