# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""A spreadsheet read with the standard library, and a CSV (spec 015, RF-19, RF-20; decision 27; plan, «Lector .xlsx»).

Office Open XML SpreadsheetML (ECMA-376, Part 1, §18), as the writer of spec 014 (``xlsx.py``) writes it and as the
spreadsheet programs do: the workbook names its sheets and, through its relationships, their parts; a sheet has its
cells by reference (``B7``); a cell is a number, a shared string (``t="s"``, an index into the table of shared
strings), an inline string (``inlineStr``), the text a formula gave (``str``: its value saved), true or false
(``b``) or an error (``e``, kept as its text). A formula is read by the value it saved, never computed.

A CSV is read with its separator found in its first line (a comma, a semicolon or a tab); its cells stay texts
(``number`` reads them, with a decimal comma when the separator is a semicolon).
"""

from __future__ import annotations

import csv
import io
import re
import zipfile
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree

from ogr_infrablock.core.messages import ProjectError, say

Cell = float | str | bool | None

_MAIN = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
_REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
_PACKAGE_REL = "{http://schemas.openxmlformats.org/package/2006/relationships}"
_REFERENCE = re.compile(r"^([A-Z]+)(\d+)$")


def column_index(letters: str) -> int:
    """A → 0, Z → 25, AA → 26."""

    index = 0
    for letter in letters:
        index = index * 26 + ord(letter) - 64
    return index - 1


def _text(element) -> str:
    """Every ``<t>`` under ``element`` (a rich text is several runs), joined."""

    return "".join(t.text or "" for t in element.iter(f"{_MAIN}t"))


def _part(archive: zipfile.ZipFile, name: str):
    return ElementTree.fromstring(archive.read(name))


def _target(base: str, target: str) -> str:
    """The name in the ZIP of a relationship's target, relative to the folder of ``base`` (or absolute)."""

    if target.startswith("/"):
        return target.lstrip("/")
    folder = PurePosixPath(base).parent
    parts: list[str] = []
    for piece in (folder / target).parts:
        if piece == "..":
            if parts:
                parts.pop()
        elif piece != ".":
            parts.append(piece)
    return "/".join(parts)


def _sheet_rows(root, shared: list[str]) -> list[list[Cell]]:
    cells: dict[tuple[int, int], Cell] = {}
    for row_number, row in enumerate(root.iter(f"{_MAIN}row"), start=1):
        row_index = int(row.get("r", row_number)) - 1
        for column_number, cell in enumerate(row.iter(f"{_MAIN}c")):
            reference = _REFERENCE.match(cell.get("r", ""))
            if reference:
                column, row_index = column_index(reference.group(1)), int(reference.group(2)) - 1
            else:
                column = column_number
            kind = cell.get("t", "n")
            value_element = cell.find(f"{_MAIN}v")
            raw = value_element.text if value_element is not None else None
            if kind == "inlineStr":
                inline = cell.find(f"{_MAIN}is")
                value: Cell = _text(inline) if inline is not None else None
            elif raw is None:
                value = None
            elif kind == "s":
                value = shared[int(raw)]
            elif kind in ("str", "e"):
                value = raw
            elif kind == "b":
                value = raw.strip() == "1"
            else:
                try:
                    value = float(raw)
                except ValueError:
                    value = raw
            if value == "":
                value = None
            if value is not None:
                cells[(row_index, column)] = value
    if not cells:
        return []
    rows = max(r for r, _ in cells) + 1
    columns = max(c for _, c in cells) + 1
    return [[cells.get((r, c)) for c in range(columns)] for r in range(rows)]


def read_sheets(data: bytes) -> list[tuple[str, list[list[Cell]]]]:
    """Every sheet of a spreadsheet, in its order: (its name, its rows), the rows as long as the widest."""

    try:
        archive = zipfile.ZipFile(io.BytesIO(data))
        names = set(archive.namelist())
        shared = []
        if "xl/sharedStrings.xml" in names:
            shared = [_text(si) for si in _part(archive, "xl/sharedStrings.xml").iter(f"{_MAIN}si")]
        workbook = _part(archive, "xl/workbook.xml")
        relationships = {}
        if "xl/_rels/workbook.xml.rels" in names:
            for rel in _part(archive, "xl/_rels/workbook.xml.rels").iter(f"{_PACKAGE_REL}Relationship"):
                relationships[rel.get("Id")] = _target("xl/workbook.xml", rel.get("Target", ""))
        sheets = []
        for number, sheet in enumerate(workbook.iter(f"{_MAIN}sheet"), start=1):
            part = relationships.get(sheet.get(f"{_REL}id"), f"xl/worksheets/sheet{number}.xml")
            sheets.append((sheet.get("name", f"Sheet{number}"), _sheet_rows(_part(archive, part), shared)))
        return sheets
    except (zipfile.BadZipFile, KeyError, ElementTree.ParseError, ValueError, IndexError) as error:
        raise ProjectError(say("sheet.not_xlsx", detail=type(error).__name__)) from error


def read_csv(text: str) -> list[list[Cell]]:
    """The rows of a CSV, its cells as texts (None when empty), with the separator of its first line."""

    return [[cell.strip() or None for cell in row]
            for row in csv.reader(io.StringIO(text), delimiter=csv_separator(text))]


def csv_separator(text: str) -> str:
    """The separator of a CSV: the commonest of semicolon, tab and comma in its first line (a comma when none)."""

    first = text.splitlines()[0] if text.strip() else ""
    return max((";", "\t", ","), key=lambda s: (first.count(s), s == ","))


def read_table(path: str | Path, sheet: str | None = None) -> tuple[list[list[Cell]], str]:
    """The rows of the sheet ``sheet`` (by default the first) of a spreadsheet, or of a CSV, by the suffix of
    ``path``; and the decimal separator its numbers use when they are texts («.», or «,» for a CSV with semicolons)."""

    path = Path(path)
    try:
        data = path.read_bytes()
    except OSError as error:
        raise ProjectError(say("file.cannot_read", name=path.name, reason=error.strerror or str(error))) from error
    if path.suffix.lower() == ".xlsx":
        sheets = read_sheets(data)
        if not sheets:
            raise ProjectError(say("sheet.not_xlsx", detail="no sheet"))
        if sheet is None:
            return sheets[0][1], "."
        for name, rows in sheets:
            if name == sheet:
                return rows, "."
        raise ProjectError(say("sheet.no_sheet", name=sheet, sheets=", ".join(n for n, _ in sheets)))
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = data.decode("latin-1")
    return read_csv(text), "," if csv_separator(text) == ";" else "."


def number(cell: Cell, decimal: str = ".") -> float | None:
    """The number a cell holds, or None when it holds none (a word, true or false, nothing). A text is read with
    ``decimal`` as its decimal separator (a thousands separator is not accepted)."""

    if isinstance(cell, bool) or cell is None:
        return None
    if isinstance(cell, (int, float)):
        return float(cell)
    text = str(cell).strip().replace("−", "-")
    if decimal == ",":
        if "." in text:
            return None
        text = text.replace(",", ".")
    try:
        value = float(text)
    except ValueError:
        return None
    return value if value == value and value not in (float("inf"), float("-inf")) else None
