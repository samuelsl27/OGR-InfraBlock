# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 005, RF-21: the analysis «wedges» registered in the host of the calculation, and version 5 of the
file."""

from __future__ import annotations

import math
from pathlib import Path

from _fakes import UNIT_KEYS
from _wedge_projects import quick_start

from ogr_infrablock.core.project import fileformat
from ogr_infrablock.core.project.compute import ANALYSES, compute
from ogr_infrablock.core.project.document import Document, State
from ogr_infrablock.core.project.model import default_project

DATA = Path(__file__).resolve().parent / "data"


def test_the_wedges_are_an_analysis_active_by_default_and_quick():
    # spec 012 registers the probabilistic analysis after it, unticked (its decision 2); spec 013 the sweep of
    # orientations, on demand, without a box (its decision 16)
    assert list(ANALYSES) == ["wedges", "probabilistic", "orientation"]
    assert ANALYSES["wedges"].name == "Wedges" and not ANALYSES["wedges"].may_be_long
    project = default_project("metric_kpa")
    assert dict(project.section("settings").analyses) == {"wedges": True, "probabilistic": False}
    results = compute(project)
    data = results["wedges"].data
    assert results["wedges"].error is None and data["combination"] == [1, 2, 3]
    # the default project (a circle of 5 m, the default joints): six perimeter wedges and two end ones
    assert [w["number"] for w in data["wedges"] if w["kind"] == "perimeter"].__len__() == 6
    assert [w["number"] for w in data["wedges"] if w["kind"] == "end"] == [9, 10]


def test_a_result_is_saved_with_the_project_and_read_back():
    project = quick_start()
    document = Document(project)
    document.store(compute(project))
    data = fileformat.to_bytes(project, document.results, "0.0.0", "0.0.0")
    assert '"fs": "inf"' in data.decode("utf-8")  # the stable floor wedge
    loaded = fileformat.from_bytes(data, UNIT_KEYS)
    again = Document(loaded.project, results=loaded.results)
    assert again.state_of("wedges") is State.CURRENT
    floor = loaded.results["wedges"].data["wedges"][0]
    assert floor["number"] == 1 and floor["fs"] == math.inf


def test_the_sample_of_version_5_opens_and_version_4_opens_with_the_wedges_active():
    # spec 006 raised the format to version 6 and spec 007 to 7: the sample of version 5 opens converted, as the
    # current one
    sample = fileformat.from_bytes((DATA / "format_v5.ogrib").read_bytes(), UNIT_KEYS)
    # spec 012: the probabilistic analysis is registered unticked
    assert sample.converted_from == 5 and dict(sample.project.section("settings").analyses) == {"wedges": True,
                                                                                                 "probabilistic": False}
    current = (DATA / "format_v13.ogrib").read_bytes()
    assert fileformat.to_bytes(sample.project, sample.results, "0.0.0", "0.0.0") == current
    old = fileformat.from_bytes((DATA / "format_v4.ogrib").read_bytes(), UNIT_KEYS)
    assert old.converted_from == 4 and dict(old.project.section("settings").analyses) == {"wedges": True,
                                                                                           "probabilistic": False}
