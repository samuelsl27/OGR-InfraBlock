# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The parts ``summary`` and ``report`` of the project model (spec 014, RF-4, RF-7, RF-15; decisions 6, 7, 9, 12, 30;
plan, «Partes summary y report»).

``summary``: the summary of the project that heads the report, free text the user writes in «Project Settings»::

    {"title": "", "author": "", "company": "", "date": "", "comments": ""}

``report``: what the report shows, kept with the project so that whoever opens the file gets the same report::

    {"headings": ["summary", ..., "images"], "fields": ["fs", "weight", "required_pressure", "mode"], "images": []}

``headings``: the headings shown (written in their own order, :data:`HEADINGS`); ``fields``: the data of the table
of the wedges (``core/wedges/fields.py``; an empty list means the default ones, decision 9); ``images``: the views of
the selector drawn into the report by the window (decision 12).

Both are out of the fingerprint of the model: no wedge depends on them.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ogr_infrablock.core.messages import TYPE_NAMES, FieldError, Term
from ogr_infrablock.core.project.sections import _type_name, expect_object, expect_text
from ogr_infrablock.core.wedges.fields import DEFAULT_FIELDS, FIELD_KEYS

#: decision 7: the headings of the report, in their order (RF-2)
HEADINGS: tuple[str, ...] = ("summary", "general", "seismic", "section", "joints", "properties", "water", "stress",
                             "scaling", "bolts", "shotcrete", "support", "wedges", "probabilistic", "images")
#: decision 12: the views of the selector (spec 011, its keys) that can be drawn into the report
IMAGE_VIEWS: tuple[str, ...] = ("section", "stereonet", "wedges3d", "multi", "ends", "front_perspective", "perimeter",
                                "end", "axis_plot", "probability")
#: RF-15: the fields of the summary, in the order of its page
SUMMARY_KEYS: tuple[str, ...] = ("title", "author", "company", "date", "comments")


@dataclass(frozen=True)
class Summary:
    """RF-15: what the user writes of the project (free text; the date as the user writes it, decision 6)."""

    title: str = ""
    author: str = ""
    company: str = ""
    date: str = ""
    comments: str = ""


class SummaryPart:
    """The part ``summary`` of the model (version 14 of the format)."""

    key = "summary"
    since = 14

    def default(self) -> Summary:
        return Summary()

    def read(self, data: Any, path: str) -> Summary:
        data = expect_object(data, path, SUMMARY_KEYS)
        return Summary(**{key: expect_text(data[key], f"{path}.{key}") for key in SUMMARY_KEYS})

    def write(self, value: Summary) -> dict:
        return {key: getattr(value, key) for key in SUMMARY_KEYS}

    def fingerprint_data(self, value: Summary) -> None:
        return None  # no wedge depends on it


@dataclass(frozen=True)
class ReportSettings:
    """RF-4, RF-7: the headings shown, the data of the table of the wedges and the views drawn, each in its order."""

    headings: tuple[str, ...] = HEADINGS
    fields: tuple[str, ...] = DEFAULT_FIELDS
    images: tuple[str, ...] = ()


def _keys(data: Any, path: str, allowed: tuple[str, ...]) -> tuple[str, ...]:
    """A list of keys of ``allowed``, each once, put in the order of ``allowed``; an unknown one refused by its path."""

    if not isinstance(data, list):
        raise FieldError("field.type", path, expected=Term(TYPE_NAMES[list]), found=_type_name(data))
    seen = []
    for index, item in enumerate(data):
        key = expect_text(item, f"{path}[{index}]")
        if key not in allowed:
            raise FieldError("field.choice", f"{path}[{index}]", found=key, allowed=", ".join(allowed))
        if key not in seen:
            seen.append(key)
    return tuple(k for k in allowed if k in seen)


def read_report(data: Any, path: str) -> ReportSettings:
    data = expect_object(data, path, ("headings", "fields", "images"))
    return ReportSettings(_keys(data["headings"], f"{path}.headings", HEADINGS),
                          _keys(data["fields"], f"{path}.fields", FIELD_KEYS),
                          _keys(data["images"], f"{path}.images", IMAGE_VIEWS))


class ReportPart:
    """The part ``report`` of the model (version 14 of the format)."""

    key = "report"
    since = 14

    def default(self) -> ReportSettings:
        return ReportSettings()

    def read(self, data: Any, path: str) -> ReportSettings:
        return read_report(data, path)

    def write(self, value: ReportSettings) -> dict:
        return {"headings": list(value.headings), "fields": list(value.fields), "images": list(value.images)}

    def fingerprint_data(self, value: ReportSettings) -> None:
        return None  # no wedge depends on it


SUMMARY = SummaryPart()
REPORT = ReportPart()
