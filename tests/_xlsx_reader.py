# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 014, decision 34: a spreadsheet read back for the tests with ``zipfile`` and ``xml.etree``, by the names and
relationships of ECMA-376 (Part 1, §18), independent of the writer: the workbook gives the sheets and their parts, each
sheet its cells (inline strings, shared strings, numbers), and whether a cell is bold (its style's font)."""

from __future__ import annotations

import io
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree

M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
P = "{http://schemas.openxmlformats.org/package/2006/relationships}"


def _column(reference: str) -> int:
    letters = re.match(r"[A-Z]+", reference).group(0)
    index = 0
    for letter in letters:
        index = index * 26 + ord(letter) - 64
    return index - 1


def read(source) -> dict[str, dict]:
    """{sheet name: {"rows": [[value…]…], "bold": {(row, column)…}}}, values as float, str or None."""

    data = source if isinstance(source, bytes) else Path(source).read_bytes()
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        assert archive.testzip() is None
        names = archive.namelist()
        assert "[Content_Types].xml" in names and "_rels/.rels" in names
        workbook = ElementTree.fromstring(archive.read("xl/workbook.xml"))
        relations = ElementTree.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
        targets = {r.get("Id"): r.get("Target") for r in relations.iter(P + "Relationship")}
        shared = []
        if "xl/sharedStrings.xml" in names:
            for item in ElementTree.fromstring(archive.read("xl/sharedStrings.xml")).iter(M + "si"):
                shared.append("".join(t.text or "" for t in item.iter(M + "t")))
        bold_styles = set()
        if "xl/styles.xml" in names:
            styles = ElementTree.fromstring(archive.read("xl/styles.xml"))
            fonts = [f.find(M + "b") is not None for f in styles.find(M + "fonts")]
            for index, xf in enumerate(styles.find(M + "cellXfs")):
                if fonts[int(xf.get("fontId", "0"))]:
                    bold_styles.add(index)
        out = {}
        for sheet in workbook.iter(M + "sheet"):
            part = "xl/" + targets[sheet.get(R + "id")]
            root = ElementTree.fromstring(archive.read(part))
            rows, bold = [], set()
            for row in root.iter(M + "row"):
                r = int(row.get("r")) - 1
                while len(rows) <= r:
                    rows.append([])
                for cell in row.iter(M + "c"):
                    c = _column(cell.get("r"))
                    kind = cell.get("t")
                    if kind == "inlineStr":
                        value = "".join(t.text or "" for t in cell.iter(M + "t"))
                    elif kind == "s":
                        value = shared[int(cell.find(M + "v").text)]
                    else:
                        value = float(cell.find(M + "v").text)
                    while len(rows[r]) <= c:
                        rows[r].append(None)
                    rows[r][c] = value
                    if int(cell.get("s", "0")) in bold_styles:
                        bold.add((r, c))
            out[sheet.get("name")] = {"rows": rows, "bold": bold}
        return out
