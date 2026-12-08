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


def _bad_line(number: int, columns: int) -> TableError:
    said = say("table.line", line=number) if columns == 2 else say("table.line_n", line=number, count=columns)
    return TableError(said, number)


def read_table(text: str, columns: int = 2) -> list[tuple[float, ...]]:
    """The rows of ``text``, in the unit they are written in: the vertices (x, y) of a section or a surface, or
    with ``columns`` = 3 the points x, y, value of the grid of water pressures (spec 007, RF-11). A line that is
    not that many numbers raises :class:`TableError` with its number, unless it is the first (a header); no row at
    all raises it too."""

    points: list[tuple[float, ...]] = []
    first = True
    for number, line in enumerate(str(text).splitlines(), 1):
        if not line.strip():
            continue
        cells, comma = _cells(line)
        try:
            if len(cells) != columns:
                raise ValueError(line)
            points.append(tuple(_number(cell, comma) for cell in cells))
        except ValueError:
            if not first:
                raise _bad_line(number, columns) from None
            if len(cells) == columns and not any(_NUMBER.fullmatch(c.replace(",", ".")) for c in cells):
                first = False  # a header of words
                continue
            raise _bad_line(number, columns) from None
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


def write_rows(rows, headers) -> str:
    """The text of a table of any number of columns (spec 007, RF-11: the grid of water pressures): a header
    line with ``headers`` separated by commas, then each row with a comma between its numbers and a decimal
    point, each number as it is stored (it reads back the same with :func:`read_table`)."""

    lines = [",".join(headers)]
    lines += [",".join(repr(float(v)) for v in row) for row in rows]
    return "\n".join(lines) + "\n"
