# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The table of coordinates as text (spec 002, RF-6, RF-7; plan, «Tabla de coordenadas»).

Each line is a vertex, x and y, separated by a comma, a semicolon, a tab or spaces (the separators
of the reference program's coordinate table, and the semicolon of a spreadsheet in Spanish). With a
semicolon or a tab a comma inside a number is its decimal mark. A first line that is not two numbers
is a header; any other line that is not is refused with its number. Numbers are read as they are
written: the window converts from the unit of the project.
"""

from __future__ import annotations

import re

from ogr_infrablock.core.messages import ProjectError, say

#: a number as it may be written: a sign, figures with one point, an exponent
_NUMBER = re.compile(r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?")


class TableError(ProjectError):
    """A text that cannot be read as a table, and the line where (from 1; None for an empty one)."""

    def __init__(self, said, line: int | None = None) -> None:
        super().__init__(said)
        self.line = line


def _cells(line: str) -> tuple[list[str], bool]:
    """The cells of a line and whether a comma in them is a decimal mark."""

    for separator in (";", "\t"):
        if separator in line:
            return [cell.strip() for cell in line.split(separator)], True
    if "," in line:
        return [cell.strip() for cell in line.split(",")], False
    return line.split(), False


def _number(cell: str, comma: bool) -> float:
    if comma and "," in cell and "." not in cell:
        cell = cell.replace(",", ".")
    if not _NUMBER.fullmatch(cell):
        raise ValueError(cell)
    return float(cell)


def read_table(text: str) -> list[tuple[float, float]]:
    """The vertices of ``text``, in the unit it is written in. A line that is not two numbers raises
    :class:`TableError` with its number, unless it is the first (a header); no vertex at all raises
    it too."""

    points: list[tuple[float, float]] = []
    first = True
    for number, line in enumerate(str(text).splitlines(), 1):
        if not line.strip():
            continue
        cells, comma = _cells(line)
        try:
            if len(cells) != 2:
                raise ValueError(line)
            points.append((_number(cells[0], comma), _number(cells[1], comma)))
        except ValueError:
            if not first:
                raise TableError(say("table.line", line=number), number) from None
            if len(cells) == 2 and not any(_NUMBER.fullmatch(c.replace(",", ".")) for c in cells):
                first = False  # a header of two words
                continue
            raise TableError(say("table.line", line=number), number) from None
        first = False
    if not points:
        raise TableError(say("table.empty"))
    return points


def write_table(points, symbol: str) -> str:
    """The text of a table: a header with the unit (``X (m),Y (m)``), then x and y with a comma
    between them and a decimal point, each number as it is stored (it reads back the same)."""

    lines = [f"X ({symbol}),Y ({symbol})"]
    lines += [f"{float(x)!r},{float(y)!r}" for x, y in points]
    return "\n".join(lines) + "\n"
