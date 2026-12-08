# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 002, T8 (RF-6, RF-7): the table of coordinates as text (``core.section.coordinates``).

Text copied from a spreadsheet or saved by another program: a comma, a semicolon, a tab or spaces
between x and y; with a semicolon or a tab a comma may be the decimal mark; a first line of words is
a header; a line that cannot be read is named."""

from __future__ import annotations

from ogr_infrablock.core.section.coordinates import TableError, read_table, write_table


def test_the_four_separators_are_read():
    assert read_table("1.5,2.5\n3,4\n") == [(1.5, 2.5), (3.0, 4.0)]
    assert read_table("1.5;2.5\n3;4") == [(1.5, 2.5), (3.0, 4.0)]
    assert read_table("1.5\t2.5\r\n3\t4") == [(1.5, 2.5), (3.0, 4.0)]
    assert read_table("  1.5   2.5\n3 4  \n\n") == [(1.5, 2.5), (3.0, 4.0)]


def test_a_decimal_comma_is_read_with_a_semicolon_or_a_tab():
    assert read_table("1,5;2,5") == [(1.5, 2.5)]
    assert read_table("264,5\t303") == [(264.5, 303.0)]


def test_a_first_line_of_words_is_a_header():
    assert read_table("X (m),Y (m)\n264.5,303\n") == [(264.5, 303.0)]


def test_a_line_that_cannot_be_read_is_named():
    for text, line in (("1,2\n3,x\n", 2), ("1,2\n3\n", 2), ("1,2,3\n", 1), ("x,y\n1,2\nfoo,bar", 3)):
        try:
            read_table(text)
        except TableError as error:
            assert error.line == line, (text, error.line)
            assert error.said.english.startswith(f"Line {line}:")
        else:
            raise AssertionError(text)
    try:
        read_table("X,Y\n\n")
    except TableError as error:
        assert error.said.code == "table.empty"
    else:
        raise AssertionError("an empty table was read")


def test_written_tables_have_the_unit_in_the_header_and_come_back_the_same():
    points = [(264.5, 303.0), (277.5, 306.0), (276.636607108267, 317.876177967748)]
    text = write_table(points, "m")
    assert text.splitlines()[0] == "X (m),Y (m)"
    assert read_table(text) == points
    # in feet: the window divides by 0.3048 to write and multiplies to read; the metres are the same
    feet = write_table([(x / 0.3048, y / 0.3048) for x, y in points], "ft")
    back = [(x * 0.3048, y * 0.3048) for x, y in read_table(feet)]
    assert all(abs(a - b) < 1e-12 for p, q in zip(back, points) for a, b in zip(p, q))


def test_spec_007_rf11_a_table_of_three_columns_is_read_and_written_the_same_way():
    from ogr_infrablock.core.section.coordinates import write_rows

    assert read_table("x;y;valor\n1,5;2;30\n3\t4\t5", columns=3) == [(1.5, 2.0, 30.0), (3.0, 4.0, 5.0)]
    assert read_table("1 2 3\n4 5 6", columns=3) == [(1.0, 2.0, 3.0), (4.0, 5.0, 6.0)]
    try:
        read_table("1,2,3\n4,5\n", columns=3)
    except TableError as error:
        assert error.line == 2 and error.said.english == \
            "Line 2: write 3 numbers separated by a comma, a semicolon, a tab or spaces"
    else:
        raise AssertionError("a row of two numbers was read as three")
    rows = [(0.1, 2.0, 98.1), (264.5, 303.0, 1e-3)]
    text = write_rows(rows, ("X (m)", "Y (m)", "Pore pressure (kPa)"))
    assert text.splitlines()[0] == "X (m),Y (m),Pore pressure (kPa)"
    assert read_table(text, columns=3) == rows
