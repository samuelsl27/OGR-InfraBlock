# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 014: the spreadsheet written with the standard library (RF-10, RF-11, RF-16; decisions 17, 18, 34)."""

from __future__ import annotations

import math

from _xlsx_reader import read

from ogr_infrablock.core.report.xlsx import column_letters, from_csv, number_or_text, sheet_name, workbook


def test_rf10_numbers_are_numbers_texts_are_texts_and_the_header_is_bold():
    data = workbook([("Wedges", [["Wedge", "Wedge Weight (kN)", "Failure Mode"],
                                 ["Roof [8]", 1056.99, "Falling"], ["Floor [1]", 2403.64, None],
                                 ["Near End [9]", 3, "  spaces & <tags>  "]])])
    got = read(data)
    assert list(got) == ["Wedges"]
    rows = got["Wedges"]["rows"]
    assert rows[0] == ["Wedge", "Wedge Weight (kN)", "Failure Mode"]
    assert rows[1] == ["Roof [8]", 1056.99, "Falling"] and rows[2] == ["Floor [1]", 2403.64]
    assert rows[3] == ["Near End [9]", 3.0, "  spaces & <tags>  "]
    assert got["Wedges"]["bold"] == {(0, 0), (0, 1), (0, 2)}
    # the same tables, the same bytes
    assert workbook([("Wedges", [["a", 1.0]])]) == workbook([("Wedges", [["a", 1.0]])])


def test_rf11_several_sheets_with_names_a_spreadsheet_accepts():
    assert sheet_name("Roof [8]") == "Roof (8)" and sheet_name("a/b:c*d?e\\f") == "a-b-c-d-e-f"
    assert sheet_name("x" * 40) == "x" * 31 and sheet_name("Wedges", ["wedges"]) == "Wedges (2)"
    assert sheet_name("") == "Sheet"
    data = workbook([("Summary", [["Title", "Cavern"]]), ("Roof [8]", [["FS", 0.0]]), ("Roof [8]", [["FS", 1.0]])])
    assert list(read(data)) == ["Summary", "Roof (8)", "Roof (8) (2)"]
    assert [column_letters(i) for i in (0, 25, 26, 27, 701, 702)] == ["A", "Z", "AA", "AB", "ZZ", "AAA"]


def test_rf16_a_csv_becomes_a_sheet_with_its_numbers():
    rows = from_csv('segment,probability of failure,note\n1,0.08,"a, b"\nnear,nan,\n')
    assert rows == [["segment", "probability of failure", "note"], [1, 0.08, "a, b"], ["near", "nan", None]]
    assert number_or_text("1.059") == 1.059 and number_or_text("Stable") == "Stable" and number_or_text("") is None
    assert number_or_text("inf") == "inf" and number_or_text("12") == 12
    got = read(workbook([("Samples", rows)]))["Samples"]["rows"]
    assert got[1] == [1.0, 0.08, "a, b"] and got[2] == ["near", "nan"]
    assert not any(isinstance(v, float) and math.isnan(v) for row in got for v in row)
