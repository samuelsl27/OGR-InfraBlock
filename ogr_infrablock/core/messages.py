# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What the calculation layer says, as English templates with fields (spec 001, plan «El núcleo no
escribe textos»).

The core knows no language (principle 5 of Block). A message is a code, its English template and
its fields. The API returns it in English; the window translates the template with ``tr()`` (the
template is the key) and the fields of type :class:`Term`. The test of texts reads this catalogue,
so every template has its Spanish (rule 2).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Mapping


class Term(str):
    """A field that is itself a text of the interface (an analysis name, a step name): the window
    translates it too; the API writes it as it is."""


#: code → English template. Fields are written ``{name}``.
MESSAGES: dict[str, str] = {
    # reading a project file (RF-8, RF-9)
    "file.not_json": "The file is not valid JSON: {detail}",
    "file.not_text": "The file is not UTF-8 text",
    "file.not_project": "The file is not an OGR InfraBlock project",
    "file.newer": "The file is of format version {found}, later than this program's {current}: open it "
                  "with a later OGR InfraBlock",
    "file.no_conversion": "There is no conversion from format version {found}",
    "file.converted": "Converted from format {old} to {new}; it will be saved in {new}",
    "file.cannot_read": "{name} cannot be opened: {reason}",
    "file.cannot_write": "{name} cannot be saved: {reason}",
    "file.changed_on_disk": "{name} has changed on disk since it was opened or saved",
    "field.unknown": "{path}: this version does not know this field (a later version of the format, or a "
                     "mistake)",
    "field.missing": "{path}: the field is missing",
    "field.type": "{path}: expected {expected}, found {found}",
    "field.not_finite": "{path}: the value must be a finite number, not {found}",
    "field.choice": "{path}: «{found}» is not one of: {allowed}",
    "field.version": "{path}: the format version must be a whole number from 1, not {found}",
    # settings (RF-23, RF-24)
    "settings.no_analysis": "{path}: at least one analysis must be active",
    # the calculation (RF-12, RF-19 to RF-22, RF-27)
    "compute.failed": "{analysis}: the calculation failed: {reason}",
    "compute.cancelled": "The calculation was cancelled: the results shown are out of date",
    "compute.disabled": "{analysis}: analysis disabled in the project settings",
    # the section of the excavation (spec 002, RF-18 to RF-22, RF-34)
    "section.too_few": "The section needs at least three vertices: it has {count}",
    "section.too_many": "The section has {count} vertices: at most {limit} are allowed",
    "section.no_area": "The section has no area: its vertices are on a line",
    "section.crosses": "The section crosses itself: segments {first} and {second} meet",
    "section.not_point": "{path}: a vertex is two finite numbers, x and y",
    "section.repeated": "{count} repeated vertices were removed",
    "section.many": "The section has {count} vertices: above {limit} the calculation and the drawing may be slow",
    "section.far": "The X and Y of the section differ by more than four orders of magnitude, which may cause "
                   "numerical problems: move it nearer the origin with Move Vertices",
    "section.invalid": "{path}: {reason}",
    "section.none": "There is no section: draw one or use a template",
    "section.no_vertex": "{path}: there is no vertex {number}",
    "section.simplified": "{count} vertices were removed",
    "section.cleaned": "{joined} vertices were joined and {removed} collinear vertices removed",
    "section.circle_min": "The circle was made with {minimum} segments, the fewest allowed",
    "section.depth": "{path}: the floor must be below the centre and above the bottom of the circle (0 < h < R)",
    "section.arc_line": "{path}: the three points of the arc are on a line",
    "section.arc_radius": "{path}: the radius must be at least half the distance between the ends of the arc",
    "section.arc_centre": "{path}: the centre cannot be the start of the arc",
    "dxf.binary": "The file is a binary DXF: save it from the drawing program as a DXF in text (ASCII) form",
    "dxf.not_dxf": "The file is not a DXF",
    "dxf.malformed": "The DXF cannot be read at line {line}",
    "dxf.no_closed": "No set of entities of the drawing forms a closed contour",
    "dxf.choose": "The drawing has {count} closed contours: choose which is the section",
    "dxf.no_contour": "{path}: there is no contour {number}",
    "table.line": "Line {line}: write two numbers, x and y, separated by a comma, a semicolon, a tab or spaces",
    "table.empty": "There are no coordinates in the text",
    "field.positive": "{path}: must be greater than 0",
    "field.at_least": "{path}: must be at least {minimum}",
    # the axis of the excavation and the mode of analysis (spec 003)
    "field.between": "{path}: must be from {minimum} to {maximum}",
    "excavation.three": "{path}: three numbers are needed",
    "excavation.shaft_plunge": "{path}: in vertical shaft mode the plunge is 90°: only the trend can be changed",
    "standard.factors": "{path}: a design standard has {count} partial factors",
    "standard.unknown": "{path}: there is no predefined design standard «{found}»",
    "standard.factor": "{path}: a partial factor must be a finite number greater than 0 (that of the "
                       "favourable variable actions may be 0)",
    "standard.name": "{path}: a design standard of the user needs a name that is not that of a predefined one",
    "standard.duplicate": "{path}: two design standards are called «{name}»",
    "standard.not_listed": "{path}: the standard chosen, «{name}», is not among the standards of the project",
    "standard.none": "There is no design standard «{name}»",
    "wedge.too_light": "Lighter than the minimum wedge size",
    "wedge.too_sharp": "Apex angle smaller than that of the minimum wedge size",
    # the API (RF-35)
    "api.no_project": "There is no open project «{project_id}»",
    "api.unsaved": "The project has unsaved changes",
    "api.no_path": "The project has never been saved: give a path",
    "api.nothing_to_undo": "There is nothing to undo",
    "api.nothing_to_redo": "There is nothing to redo",
    "api.no_step": "There is no step {index} in the history",
    "api.unknown_operation": "There is no operation «{name}»",
}

#: the English types a field.type message names
TYPE_NAMES = {dict: "an object", list: "a list", str: "a text", bool: "true or false", int: "a whole number",
              float: "a number"}


@dataclass(frozen=True)
class Said:
    """A message: its code and its fields. ``english`` writes it. A field that is itself a message
    (the reason a section in a file is refused, spec 002) is written in the same language."""

    code: str
    fields: Mapping[str, object] = field(default_factory=dict)

    @property
    def template(self) -> str:
        return MESSAGES[self.code]

    @property
    def english(self) -> str:
        return self.render(lambda text: text)

    def render(self, translate: Callable[[str], str]) -> str:
        """The message with ``translate`` applied to its template and to its :class:`Term` fields."""

        values = {k: translate(v) if isinstance(v, Term) else v.render(translate) if isinstance(v, Said) else v
                  for k, v in self.fields.items()}
        return translate(self.template).format(**values)

    def as_dict(self) -> dict:
        return {"code": self.code, "message": self.english,
                "fields": {k: v.english if isinstance(v, Said) else str(v) for k, v in self.fields.items()}}


def say(code: str, **fields) -> Said:
    if code not in MESSAGES:
        raise KeyError(f"no message «{code}» in the catalogue")
    return Said(code, dict(fields))


class ProjectError(Exception):
    """An error the user must read: carries its :class:`Said`."""

    def __init__(self, said: Said) -> None:
        super().__init__(said.english)
        self.said = said


class FieldError(ProjectError):
    """A field of a project (in a file or from the API) that is not valid; ``path`` names it
    (``model.settings.analyses.perimeter``)."""

    def __init__(self, code: str, path: str, **fields) -> None:
        super().__init__(say(code, path=path, **fields))
        self.path = path
