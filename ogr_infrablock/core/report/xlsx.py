# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""A spreadsheet of tables written with the standard library (spec 014, RF-10, RF-11, RF-16; decision 17; plan, «Hoja
de cálculo propia»).

Office Open XML SpreadsheetML (ECMA-376, Part 1, §18): a ZIP of the content types, the relationships, the workbook,
its styles (normal, and bold for the header) and one worksheet per table. Numbers are written as numbers and texts as
inline strings (no table of shared strings, which is optional in the standard). The bytes depend only on the tables
(the entries of the ZIP carry a fixed date), so the same tables give the same file.
"""

from __future__ import annotations

import io
import math
import re
import zipfile
from typing import Iterable, Sequence
from xml.sax.saxutils import escape

Cell = str | int | float | None

_MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
_PACKAGE_REL = "http://schemas.openxmlformats.org/package/2006/relationships"
#: what a sheet name cannot hold (ECMA-376 and the spreadsheet programs): replaced, the brackets by parentheses
_NOT_IN_NAME = re.compile(r"[:*?/\\]")
#: characters XML 1.0 does not allow (the controls but tab, line feed and carriage return)
_NOT_XML = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f]")
#: the date of every entry of the ZIP: the same tables, the same bytes
_DATE = (1980, 1, 1, 0, 0, 0)


def sheet_name(name: str, taken: Iterable[str] = ()) -> str:
    """``name`` as a sheet can be called (decision 18): without ``:*?/\\``, the brackets as parentheses, at most 31
    characters, not empty and not one already ``taken`` (case aside: « (2)», « (3)»… added)."""

    text = _NOT_IN_NAME.sub("-", str(name)).replace("[", "(").replace("]", ")").strip().strip("'") or "Sheet"
    text = text[:31]
    used = {t.lower() for t in taken}
    candidate, number = text, 2
    while candidate.lower() in used:
        suffix = f" ({number})"
        candidate = text[: 31 - len(suffix)] + suffix
        number += 1
    return candidate


def column_letters(index: int) -> str:
    """The letters of column ``index`` (0 → A, 25 → Z, 26 → AA)."""

    letters = ""
    index += 1
    while index:
        index, rest = divmod(index - 1, 26)
        letters = chr(65 + rest) + letters
    return letters


def _cell(reference: str, value: Cell, style: int) -> str:
    s = f' s="{style}"' if style else ""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return ""
    if isinstance(value, bool):
        value = str(value)
    if isinstance(value, (int, float)) and math.isfinite(value):
        return f'<c r="{reference}"{s}><v>{repr(float(value)) if isinstance(value, float) else value}</v></c>'
    text = _NOT_XML.sub("", str(value) if not isinstance(value, float) else ("∞" if value > 0 else "−∞"))
    space = ' xml:space="preserve"' if text != text.strip() or "\n" in text else ""
    return f'<c r="{reference}" t="inlineStr"{s}><is><t{space}>{escape(text)}</t></is></c>'


def _sheet(rows: Sequence[Sequence[Cell]], header: bool) -> str:
    out = [f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<worksheet xmlns="{_MAIN}">']
    if header and rows:
        out.append('<sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft"'
                   ' state="frozen"/></sheetView></sheetViews>')
    out.append("<sheetData>")
    for r, row in enumerate(rows, start=1):
        cells = "".join(_cell(f"{column_letters(c)}{r}", value, 1 if header and r == 1 else 0)
                        for c, value in enumerate(row))
        out.append(f'<row r="{r}">{cells}</row>')
    out.append("</sheetData></worksheet>")
    return "".join(out)


def workbook(sheets: Sequence[tuple[str, Sequence[Sequence[Cell]]]], header: bool = True) -> bytes:
    """The spreadsheet of ``sheets`` ((name, rows) each; a row, a sequence of numbers, texts or None), the first row of
    each in bold and kept in view when ``header``. The names are made valid with :func:`sheet_name`."""

    names: list[str] = []
    for name, _rows in sheets:
        names.append(sheet_name(name, names))
    count = len(sheets)
    types = "".join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/'
                    f'vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' for i in range(1, count + 1))
    files = {
        "[Content_Types].xml":
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Types xmlns="http://schemas.openxmlformats.org/'
            'package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.'
            'relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/'
            'workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
            '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.'
            f'spreadsheetml.styles+xml"/>{types}</Types>',
        "_rels/.rels":
            f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="{_PACKAGE_REL}">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/'
            'officeDocument" Target="xl/workbook.xml"/></Relationships>',
        "xl/workbook.xml":
            f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<workbook xmlns="{_MAIN}" xmlns:r="{_REL}">'
            "<sheets>" + "".join(f'<sheet name="{escape(n, {chr(34): "&quot;"})}" sheetId="{i}" r:id="rId{i}"/>'
                                 for i, n in enumerate(names, start=1)) + "</sheets></workbook>",
        "xl/_rels/workbook.xml.rels":
            f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="{_PACKAGE_REL}">'
            + "".join(f'<Relationship Id="rId{i}" Type="{_REL}/worksheet" Target="worksheets/sheet{i}.xml"/>'
                      for i in range(1, count + 1))
            + f'<Relationship Id="rId{count + 1}" Type="{_REL}/styles" Target="styles.xml"/></Relationships>',
        "xl/styles.xml":
            f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<styleSheet xmlns="{_MAIN}">'
            '<fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/>'
            '<name val="Calibri"/></font></fonts><fills count="2"><fill><patternFill patternType="none"/></fill>'
            '<fill><patternFill patternType="gray125"/></fill></fills><borders count="1"><border><left/><right/><top/>'
            '<bottom/><diagonal/></border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" '
            'borderId="0"/></cellStyleXfs><cellXfs count="2"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" '
            'xfId="0"/><xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/></cellXfs>'
            '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>',
    }
    for i, (_name, rows) in enumerate(sheets, start=1):
        files[f"xl/worksheets/sheet{i}.xml"] = _sheet(rows, header)
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, text in files.items():
            info = zipfile.ZipInfo(name, _DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, text.encode("utf-8"))
    return out.getvalue()


def number_or_text(text: str) -> Cell:
    """A cell of a CSV as a spreadsheet keeps it: a number where the text is one (so the spreadsheet computes with it),
    the text otherwise; an empty one, nothing."""

    if text == "":
        return None
    try:
        value = float(text)
    except ValueError:
        return text
    if not math.isfinite(value) or text.strip().lower() in ("nan", "inf", "-inf", "infinity", "-infinity"):
        return text
    return int(value) if re.fullmatch(r"-?\d+", text.strip()) else value


def from_csv(text: str) -> list[list[Cell]]:
    """The rows of a CSV text (commas, quoted where needed) with each cell as :func:`number_or_text` keeps it."""

    import csv

    return [[number_or_text(cell) for cell in row] for row in csv.reader(io.StringIO(text))]
