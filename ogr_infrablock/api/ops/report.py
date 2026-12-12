# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The report of a project (spec 014, RF-1 to RF-9; decisions 4, 7 to 9, 12, 15).

``report_get`` gives what the report shows (the part ``report``), the headings, data and views there are, and which
headings are not used by the project; ``report_set`` changes what it shows in one step «Report settings» (no wedge
depends on it: the results stay current); ``report_generate`` writes the report in HTML or in text, in English as
every operation (the window passes its translator: decision 4), and saves it when a path is given. PDF and printing
are the window's (they need Qt: decision 15).
"""

from __future__ import annotations

from pathlib import Path
from typing import Callable, Sequence

from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.core.messages import FieldError
from ogr_infrablock.core.report.model import HEADINGS, IMAGE_VIEWS, REPORT
from ogr_infrablock.core.wedges.fields import DEFAULT_FIELDS, FIELDS

#: the name of the step of «report_set» (a text of the interface)
STEP = "Report settings"
#: decision 14: the formats ``report_generate`` writes
FORMATS = ("html", "text")


def report_get(workspace: Workspace, project_id: str) -> dict:
    """RF-4, RF-7: what the report shows, what it can show, and the headings the project does not use (RF-3)."""

    from ogr_infrablock.api.report.content import unused_headings

    project = workspace.get(project_id).project
    return {"project_id": project_id, "report": REPORT.write(project.section("report")),
            "headings": list(HEADINGS), "default_fields": list(DEFAULT_FIELDS),
            "fields": [{"key": f.key, "text": f.text, "quantity": f.quantity, "per_joint": f.per_joint} for f in FIELDS],
            "images": list(IMAGE_VIEWS), "unused": list(unused_headings(workspace, project_id))}


def report_set(workspace: Workspace, project_id: str, headings: Sequence[str] | None = None,
               fields: Sequence[str] | None = None, images: Sequence[str] | None = None) -> dict:
    """RF-4, RF-7: the headings shown, the data of the table of the wedges and the views drawn that are given, in one
    step «Report settings»; a key that does not exist is refused by its path and nothing changes."""

    document = workspace.get(project_id)
    project = document.project
    data = REPORT.write(project.section("report"))
    for key, value in (("headings", headings), ("fields", fields), ("images", images)):
        if value is not None:
            data[key] = list(value) if isinstance(value, (list, tuple)) else value
    project = project.with_section("report", REPORT.read(data, "report"))
    document.edit(STEP, project)
    return report_get(workspace, project_id)


def report_generate(workspace: Workspace, project_id: str, format: str = "html", path: str | Path | None = None,
                    compute: bool = True, tr: Callable[[str], str] | None = None, dark: bool = False,
                    **options) -> dict:
    """RF-1 to RF-9: the report of the project in ``format`` («html» or «text»), in English unless the window gives
    its translator ``tr``; written to ``path`` when one is given (atomically: decision 24). ``compute``: a result out
    of date is computed first, as ``wedges_get`` does (decision 25). ``options`` go to the builder (the window gives
    the colours of the wedges, the sample picked and the images); ``dark``: the HTML in the colours of a dark theme,
    for the view of the report on the screen (decision 13: what is saved is always light)."""

    from ogr_infrablock.api.report.content import build_report
    from ogr_infrablock.api.report.document import to_html, to_text

    if format not in FORMATS:
        raise FieldError("field.choice", "format", found=str(format), allowed=", ".join(FORMATS))
    report = build_report(workspace, project_id, compute=compute, tr=tr or (lambda text: text), **options)
    text = to_html(report, dark=dark) if format == "html" else to_text(report)
    out = {"project_id": project_id, "format": format, "headings": [h.key for h in report.headings],
           "unused": list(report.unused), "notes": list(report.notes)}
    if path is not None:
        from ogr_infrablock.api.ops.exports import write_out

        write_out(Path(path), text.encode("utf-8"))
        out["path"] = str(path)
    else:
        out["text"] = text
    return out
