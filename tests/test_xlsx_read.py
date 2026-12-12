# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 015, decision 27: a spreadsheet and a CSV read with the standard library."""

from __future__ import annotations

import io
import shutil
import tempfile
import zipfile
from pathlib import Path

from _reference import private_examples

from ogr_infrablock.core.messages import ProjectError
from ogr_infrablock.core.report import xlsx
from ogr_infrablock.core.report.xlsx_read import column_index, number, read_sheets, read_table

_M = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def _as_a_spreadsheet_program_writes_it() -> bytes:
    """Shared strings (one of them rich text), a formula with its value saved, true, an error, a cell left out and a
    sheet whose part is not named after its number: what a spreadsheet program writes and the writer of spec 014
    does not."""

    files = {
        "[Content_Types].xml": "<Types xmlns='http://schemas.openxmlformats.org/package/2006/content-types'/>",
        "xl/workbook.xml": f"<workbook xmlns='{_M}' xmlns:r='{_R}'><sheets><sheet name='Notes' sheetId='1' "
                           f"r:id='rId2'/><sheet name='Cases' sheetId='2' r:id='rId1'/></sheets></workbook>",
        "xl/_rels/workbook.xml.rels": "<Relationships xmlns='http://schemas.openxmlformats.org/package/2006/"
                                      "relationships'><Relationship Id='rId1' Type='x' Target='worksheets/data.xml'/>"
                                      "<Relationship Id='rId2' Type='x' Target='/xl/worksheets/notes.xml'/>"
                                      "</Relationships>",
        "xl/sharedStrings.xml": f"<sst xmlns='{_M}'><si><t>Trend (°)</t></si><si><r><t>Tunnel </t></r><r><t>A</t>"
                                f"</r></si></sst>",
        "xl/worksheets/notes.xml": f"<worksheet xmlns='{_M}'><sheetData><row r='1'><c r='A1' t='inlineStr'><is>"
                                   f"<t>read me</t></is></c></row></sheetData></worksheet>",
        "xl/worksheets/data.xml": f"<worksheet xmlns='{_M}'><sheetData>"
                                  f"<row r='1'><c r='B1' t='s'><v>0</v></c></row>"
                                  f"<row r='3'><c r='A3' t='s'><v>1</v></c><c r='B3'><f>10*2</f><v>20</v></c>"
                                  f"<c r='C3' t='b'><v>1</v></c><c r='D3' t='e'><v>#DIV/0!</v></c>"
                                  f"<c r='E3' t='str'><f>\"x\"</f><v>x</v></c><c r='AA3'><v>1.5E-3</v></c></row>"
                                  f"</sheetData></worksheet>",
    }
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as archive:
        for name, text in files.items():
            archive.writestr(name, text)
    return out.getvalue()


def test_decision27_the_cells_of_a_spreadsheet_program_are_read_by_their_kind():
    assert column_index("A") == 0 and column_index("Z") == 25 and column_index("AA") == 26
    sheets = read_sheets(_as_a_spreadsheet_program_writes_it())
    assert [name for name, _ in sheets] == ["Notes", "Cases"]
    rows = sheets[1][1]
    assert len(rows) == 3 and all(len(r) == 27 for r in rows)
    assert rows[0][1] == "Trend (°)" and rows[1] == [None] * 27
    assert rows[2][:5] == ["Tunnel A", 20.0, True, "#DIV/0!", "x"] and rows[2][26] == 0.0015


def test_decision27_what_the_writer_of_spec_014_writes_reads_back_the_same():
    tables = [("Cases", [["Case", "Trend (°)"], ["key", "excavation.trend"], ["Project", 45.0], ["", 1e-7]]),
              ("Results", [["Case", "FS"], ["Project", "Stable"]])]
    sheets = read_sheets(xlsx.workbook(tables))
    assert [name for name, _ in sheets] == ["Cases", "Results"]
    assert sheets[0][1] == [["Case", "Trend (°)"], ["key", "excavation.trend"], ["Project", 45.0], [None, 1e-7]]


def test_decision27_a_csv_by_its_separator_and_its_decimal_comma():
    folder = Path(tempfile.mkdtemp(prefix="ogr-infrablock-sheet-"))
    try:
        (folder / "comma.csv").write_text("Case,Trend (°)\nA,45.5\n,\n", encoding="utf-8")
        (folder / "semicolon.csv").write_text("﻿Case;Trend (°)\nA;45,5\n", encoding="utf-8")
        (folder / "tab.csv").write_text("Case\tTrend (°)\nA\t-1e2\n", encoding="utf-8")
        rows, decimal = read_table(folder / "comma.csv")
        assert rows == [["Case", "Trend (°)"], ["A", "45.5"], [None, None]] and decimal == "."
        rows, decimal = read_table(folder / "semicolon.csv")
        assert rows[0][0] == "Case" and decimal == "," and number(rows[1][1], decimal) == 45.5
        rows, decimal = read_table(folder / "tab.csv")
        assert number(rows[1][1], decimal) == -100.0
        (folder / "broken.xlsx").write_bytes(b"not a zip")
        for path, code in ((folder / "broken.xlsx", "sheet.not_xlsx"), (folder / "none.csv", "file.cannot_read")):
            try:
                read_table(path)
            except ProjectError as error:
                assert error.said.code == code
            else:
                raise AssertionError(path)
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    assert number("abc") is None and number(True) is None and number(None) is None and number("1,5", ",") == 1.5
    assert number("1.5", ",") is None and number("nan") is None and number("−2") == -2.0 and number(3) == 3.0


def test_decision27_the_input_sheet_of_the_reference_automation_tutorial_is_read():
    found = private_examples("Tutorial 13 Automate Compute - Deterministic Analysis/*_inputs.xlsx")
    if not found:
        return  # the private references are not here (the continuous integration)
    rows, _ = read_table(found[0], sheet="GENERAL")
    assert rows[3][:3] == ["Tunnel ID", "Trend", "Plunge"]
    assert rows[4][:3] == ["Tunnel A", 0.0, 20.0] and rows[5][:3] == ["Tunnel B", 45.0, 20.0]
    assert abs(rows[4][5] - 0.026) < 1e-12
