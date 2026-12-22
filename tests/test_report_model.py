# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 014: the parts ``summary`` and ``report`` of the model and the format 14 (RF-4, RF-7, RF-15; decisions 6, 7,
9, 12, 30)."""

from __future__ import annotations

import json
from pathlib import Path

from _fakes import UNIT_KEYS

from ogr_infrablock.core.messages import FieldError
from ogr_infrablock.core.project import fileformat
from ogr_infrablock.core.project.fingerprint import model_fingerprint
from ogr_infrablock.core.project.model import default_project
from ogr_infrablock.core.project.sections import SECTIONS
from ogr_infrablock.core.report.model import HEADINGS, REPORT, SUMMARY, ReportSettings, Summary
from ogr_infrablock.core.wedges.fields import DEFAULT_FIELDS

DATA = Path(__file__).resolve().parent / "data"


def _refused(part, data) -> str:
    try:
        part.read(data, "model.x")
    except FieldError as error:
        return error.path
    raise AssertionError(f"accepted {data!r}")


def test_rf15_rf4_the_parts_are_registered_with_their_defaults():
    assert SECTIONS["summary"] is SUMMARY and SECTIONS["report"] is REPORT and SUMMARY.since == REPORT.since == 14
    project = default_project("metric_kpa")
    assert project.section("summary") == Summary("", "", "", "", "")
    settings = project.section("report")
    assert settings.headings == HEADINGS and settings.fields == DEFAULT_FIELDS and settings.images == ()
    assert HEADINGS[0] == "summary" and HEADINGS[-1] == "images" and len(HEADINGS) == 15


def test_the_parts_are_read_and_written_and_bad_values_refused_by_their_path():
    summary = Summary("Cavern 3", "S. S.", "UPCT", "2026-12-11", "Line one\nLine two")
    assert SUMMARY.read(SUMMARY.write(summary), "x") == summary
    assert _refused(SUMMARY, {**SUMMARY.write(summary), "title": 3}) == "model.x.title"
    assert _refused(SUMMARY, {**SUMMARY.write(summary), "client": ""}) == "model.x.client"
    # the keys of a list are put in their order and each kept once
    read = REPORT.read({"headings": ["wedges", "summary", "wedges"], "fields": ["mode", "fs"],
                        "images": ["wedges3d", "section"]}, "x")
    assert read == ReportSettings(("summary", "wedges"), ("fs", "mode"), ("section", "wedges3d"))
    assert REPORT.read(REPORT.write(read), "x") == read
    assert _refused(REPORT, {"headings": ["nowhere"], "fields": [], "images": []}) == "model.x.headings[0]"
    assert _refused(REPORT, {"headings": [], "fields": ["fs", "colour"], "images": []}) == "model.x.fields[1]"
    assert _refused(REPORT, {"headings": [], "fields": [], "images": ["report"]}) == "model.x.images[0]"
    assert _refused(REPORT, {"headings": {}, "fields": [], "images": []}) == "model.x.headings"
    # decision 9: an empty list of fields is kept (the report then uses the default ones and says so)
    assert REPORT.read({"headings": [], "fields": [], "images": []}, "x").fields == ()


def test_the_parts_leave_the_fingerprint_of_the_model_as_it_was():
    project = default_project("metric_kpa")
    changed = project.with_section("summary", Summary(title="Other")).with_section(
        "report", ReportSettings(("wedges",), ("fs",), ("section",)))
    assert model_fingerprint(changed) == model_fingerprint(project)


def test_rf4_rf15_a_file_of_version_13_opens_with_the_default_parts():
    loaded = fileformat.from_bytes((DATA / "format_v13.ogrib").read_bytes(), UNIT_KEYS)
    assert loaded.converted_from == 13 and fileformat.CURRENT_VERSION >= 14  # R01-04 raised it to 15 (spec 003, decision 20)
    assert loaded.project.section("summary") == Summary() and loaded.project.section("report") == ReportSettings()
    again = fileformat.to_bytes(loaded.project, loaded.results, "0.0.0", "0.0.0")
    assert again == (DATA / "format_v17.ogrib").read_bytes()
    document = json.loads(again)
    assert list(document["model"])[-2:] == ["summary", "report"]
