# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What a point typed in the X,Y entry means (spec 002, decision 30; Revision 01, R01-09, RF-1), without Qt.

OGR-GUI's reader (:func:`ogr_ui.point_entry.read_point`, its spec 006) takes two numbers separated by one comma, the
decimal mark always the point. The owner decided on 2026-12-21 that a space separates them too, as the tutorials of
the reference program write them («264.5 303»): here two numbers with blanks between them and no comma are written
with a comma and handed to that reader, which reads the numbers and refuses everything else with its own rules. So
«264.5 303», «264.5, 303» and «264.5,303» are the same point, «@13 0» is relative, and a semicolon («1.5;2.5»), a
decimal comma («264,5 303»: the comma separates «264» from «5 303») and one or three numbers are still refused.

A local copy, asked of OGR-GUI (``Promps/``), to be removed when it comes in a tag of OGR-CoreBlock.
"""

from __future__ import annotations

from ogr_ui import point_entry as shared

PointEntryError = shared.PointEntryError
#: OGR-GUI's reason for a text that is not a point; the window says :data:`WRITE_A_POINT` in its place
SHARED_WRITE_A_POINT = shared.WRITE_A_POINT
#: what the window says instead (a key of ``tr()``, written as a literal where it is shown)
WRITE_A_POINT = "Write a point as x, y or x y with a decimal point (1.5, 2.5 or 1.5 2.5), @dx, dy or @distance<angle."


def with_comma(text: str) -> str:
    """``text`` with a comma between its two numbers when blanks alone separate them («264.5 303» →
    «264.5, 303»; «@13 0» → «@13, 0»); any other text as it is."""

    stripped = (text or "").strip()
    relative = stripped.startswith("@")
    body = stripped[1:].strip() if relative else stripped
    if "," in body or "<" in body:
        return text
    parts = body.split()
    if len(parts) != 2:
        return text
    return ("@" if relative else "") + f"{parts[0]}, {parts[1]}"


def read_point(text: str, reference=None) -> tuple[float, float]:
    """The absolute point ``text`` means, as :func:`ogr_ui.point_entry.read_point` with a space as a separator too.
    Raises :class:`PointEntryError` with OGR-GUI's reason."""

    return shared.read_point(with_comma(text), reference)


__all__ = ["PointEntryError", "SHARED_WRITE_A_POINT", "WRITE_A_POINT", "read_point", "with_comma"]
