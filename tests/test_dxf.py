# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 002: the 2D DXF of the section (``core.section.dxf``), our own reader and writer (the owner's
decision of 2026-12-08), without Qt.

T11 (RF-27): each entity read from a DXF written here with known coordinates. T12 (RF-28 to RF-30):
contours, the gap, the writer and the round trip, and the drawings of the reference program's
tutorials (its quick-start section transcribed as numbers; its tutorial 04 read from the private
references when they are there)."""

from __future__ import annotations

import math
import tempfile
import unittest
from pathlib import Path

from ogr_infrablock.core.section import dxf
from ogr_infrablock.core.section.dxf import DxfError


def _dxf(*entities: str, header: str = "") -> str:
    """A DXF with ``entities`` (each a text of group code / value lines) and an optional header."""

    head = f"0\nSECTION\n2\nHEADER\n{header}0\nENDSEC\n" if header else ""
    return head + "0\nSECTION\n2\nENTITIES\n" + "".join(entities) + "0\nENDSEC\n0\nEOF\n"


def _pairs(*pairs) -> str:
    return "".join(f"{code}\n{value}\n" for code, value in pairs)


def _lw(points, closed=False, bulges=None, extrusion=None) -> str:
    pairs = [(0, "LWPOLYLINE"), (8, "0"), (90, len(points)), (70, 1 if closed else 0)]
    if extrusion:
        pairs += [(210, extrusion[0]), (220, extrusion[1]), (230, extrusion[2])]
    for i, (x, y) in enumerate(points):
        pairs += [(10, x), (20, y)]
        if bulges and bulges[i]:
            pairs.append((42, bulges[i]))
    return _pairs(*pairs)


def _old(points, closed=False, z=None, bulges=None) -> str:
    flags = (1 if closed else 0) | (8 if z is not None else 0)
    text = _pairs((0, "POLYLINE"), (8, "EXCAVATIONS"), (66, 1), (70, flags))
    for i, (x, y) in enumerate(points):
        pairs = [(0, "VERTEX"), (8, "EXCAVATIONS"), (10, x), (20, y), (30, z[i] if z is not None else 0.0)]
        if bulges and bulges[i]:
            pairs.append((42, bulges[i]))
        text += _pairs(*pairs)
    return text + _pairs((0, "SEQEND"))


def _line(a, b) -> str:
    return _pairs((0, "LINE"), (8, "0"), (10, a[0]), (20, a[1]), (30, 0.0), (11, b[0]), (21, b[1]), (31, 0.0))


def _close(a, b, tol=1e-12):
    return all(abs(p - q) <= tol for p, q in zip(a, b))


# ------------------------------------------------------------ T11: entities (RF-27)


def test_a_light_polyline_is_read_with_its_closed_flag():
    drawing = dxf.read_text(_dxf(_lw([(0, 0), (4, 0), (4, 3)], closed=True)))
    (piece,) = drawing.pieces
    assert piece.closed and piece.points == ((0.0, 0.0), (4.0, 0.0), (4.0, 3.0))
    assert drawing.skipped == {}


def test_an_old_polyline_with_its_vertices_and_a_3d_one_of_constant_height_are_read():
    drawing = dxf.read_text(_dxf(_old([(264.5, 303), (273, 303), (273, 306)], closed=True),
                                 _old([(0, 0), (1, 0), (1, 1)], z=[5.0, 5.0, 5.0])))
    assert [p.points for p in drawing.pieces] == [((264.5, 303.0), (273.0, 303.0), (273.0, 306.0)),
                                                  ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0))]
    assert [p.closed for p in drawing.pieces] == [True, False]
    tilted = dxf.read_text(_dxf(_old([(0, 0), (1, 0), (1, 1)], z=[0.0, 1.0, 2.0])))
    assert tilted.pieces == () and tilted.skipped == {"POLYLINE (not in the XY plane)": 1}


def test_a_bulge_is_an_arc_through_the_ends_with_the_density_of_a_circle_of_40():
    # bulge 1 = a half circle anticlockwise from (1, 0) to (-1, 0): over the top, radius 1
    drawing = dxf.read_text(_dxf(_lw([(1, 0), (-1, 0)], bulges=[1.0, 0.0])))
    points = drawing.pieces[0].points
    assert len(points) == 21 and points[0] == (1.0, 0.0) and points[-1] == (-1.0, 0.0)
    assert all(abs(math.hypot(x, y) - 1.0) < 1e-12 for x, y in points)
    assert all(y >= -1e-15 for _, y in points)
    # a negative bulge turns clockwise: under
    under = dxf.read_text(_dxf(_old([(1, 0), (-1, 0)], bulges=[-1.0, 0.0]))).pieces[0].points
    assert all(y <= 1e-15 for _, y in under)


def test_lines_arcs_and_circles_are_read():
    arc = _pairs((0, "ARC"), (8, "0"), (10, 2.0), (20, 3.0), (30, 0.0), (40, 2.0), (50, 0.0), (51, 90.0))
    circle = _pairs((0, "CIRCLE"), (8, "0"), (10, -1.0), (20, 1.0), (30, 0.0), (40, 0.5))
    drawing = dxf.read_text(_dxf(_line((0, 0), (3, 4)), arc, circle))
    line, quarter, round_ = drawing.pieces
    assert line.points == ((0.0, 0.0), (3.0, 4.0)) and not line.closed
    assert len(quarter.points) == 11 and _close(quarter.points[0], (4.0, 3.0)) and _close(quarter.points[-1], (2.0, 5.0))
    assert round_.closed and len(round_.points) == 40
    assert all(abs(math.hypot(x + 1.0, y - 1.0) - 0.5) < 1e-12 for x, y in round_.points)


def test_an_entity_seen_from_below_is_mirrored_and_one_out_of_the_plane_is_not_read():
    mirrored = dxf.read_text(_dxf(_lw([(1, 0), (2, 0), (2, 1)], extrusion=(0, 0, -1)))).pieces[0].points
    assert mirrored == ((-1.0, 0.0), (-2.0, 0.0), (-2.0, 1.0))
    leaning = dxf.read_text(_dxf(_lw([(1, 0), (2, 0), (2, 1)], extrusion=(1, 0, 0))))
    assert leaning.pieces == () and leaning.skipped == {"LWPOLYLINE (not in the XY plane)": 1}


def test_what_is_not_read_is_counted_by_its_kind():
    text = _pairs((0, "TEXT"), (8, "0"), (10, 0), (20, 0), (1, "hello"))
    insert = _pairs((0, "INSERT"), (8, "0"), (2, "BLOCK1"), (10, 0), (20, 0))
    drawing = dxf.read_text(_dxf(text, insert, insert, _line((0, 0), (1, 0))))
    assert drawing.skipped == {"TEXT": 1, "INSERT": 2} and len(drawing.pieces) == 1


def test_the_unit_of_the_drawing_scales_the_coordinates_and_the_header_proposes_it():
    text = _dxf(_lw([(0, 0), (100, 0), (100, 50)], closed=True), header=_pairs((9, "$INSUNITS"), (70, 5)))
    assert dxf.read_text(text).units == "cm"
    assert dxf.read_text(text, unit="cm").pieces[0].points == ((0.0, 0.0), (1.0, 0.0), (1.0, 0.5))
    feet = dxf.read_text(text, unit="ft").pieces[0].points
    assert _close(feet[1], (30.48, 0.0))
    assert dxf.UNITS == {"m": 1.0, "cm": 0.01, "mm": 0.001, "ft": 0.3048, "in": 0.0254}
    assert dxf.read_text(_dxf(_line((0, 0), (1, 0)))).units is None


def test_a_binary_file_or_one_that_is_not_a_dxf_is_refused_saying_why():
    for data, code in ((b"Binary DXF\r\n\x1a\x00\x00\x00", "dxf.binary"), (b"hello world\n", "dxf.not_dxf"),
                       (b"0\nSECTION\n2\nENTITIES\n0\nLINE\n10\nabc\n", "dxf.malformed")):
        try:
            dxf.read_bytes(data)
        except DxfError as error:
            assert error.said.code == code, (data, error.said.code)
        else:
            raise AssertionError(data)


# ------------------------------------------------------------ T12: contours, the gap, writing (RF-28 to RF-30)

from _reference import QUICK_START_SECTION, private_examples  # noqa: E402

from ogr_infrablock.core.section.model import check  # noqa: E402


def test_pieces_whose_ends_meet_are_joined_into_a_closed_contour():
    # four lines of a square, one of them reversed and one end off by less than the tolerance
    drawing = dxf.read_text(_dxf(_line((0, 0), (10, 0)), _line((10, 10), (10, 0)), _line((10, 10), (0, 10)),
                                 _line((0, 10), (0, 1e-5))))
    found = dxf.contours(drawing)
    assert len(found.closed) == 1 and found.open == () and found.gap is None
    assert check(found.closed[0]).section.vertices == ((0.0, 0.0), (10.0, 0.0), (10.0, 10.0), (0.0, 10.0))
    assert found.tolerance == 1e-4 * math.hypot(10, 10)


def test_an_open_polyline_whose_first_point_is_its_last_is_a_closed_contour():
    found = dxf.contours(dxf.read_text(_dxf(_old([(0, 0), (4, 0), (4, 3), (0, 0)]))))
    assert found.closed == (((0.0, 0.0), (4.0, 0.0), (4.0, 3.0)),)


def test_several_closed_contours_are_all_given_for_the_user_to_choose():
    drawing = dxf.read_text(_dxf(_lw([(0, 0), (4, 0), (4, 3)], closed=True),
                                 _lw([(10, 0), (14, 0), (14, 3), (10, 3)], closed=True)))
    assert len(dxf.contours(drawing).closed) == 2


def test_with_no_closed_contour_the_gap_of_the_longest_chain_is_given():
    drawing = dxf.read_text(_dxf(_line((0, 0), (10, 0)), _line((10, 0), (10, 10)), _line((10, 10), (0, 10.5)),
                                 _line((50, 50), (51, 50))))
    found = dxf.contours(drawing)
    assert found.closed == () and len(found.open) == 2
    assert abs(found.gap.distance - 10.5) < 1e-12
    assert {found.gap.a, found.gap.b} == {(0.0, 0.0), (0.0, 10.5)}


def test_a_larger_tolerance_closes_a_gap_a_smaller_one_does_not():
    drawing = dxf.read_text(_dxf(_line((0, 0), (10, 0)), _line((10, 0), (10, 10)), _line((10, 10), (0, 10)),
                                 _line((0, 10), (0.01, 0))))
    assert dxf.contours(drawing).closed == ()
    assert len(dxf.contours(drawing, tolerance=0.02).closed) == 1


def test_a_written_dxf_is_r12_with_the_section_closed_in_its_layer_and_reads_back_the_same():
    text = dxf.write_dxf({"SECTION": QUICK_START_SECTION})
    assert "AC1009" in text and "\nSECTION\n" in text and "LWPOLYLINE" not in text
    drawing = dxf.read_text(text)
    (piece,) = drawing.pieces
    assert piece.closed and piece.layer == "SECTION" and drawing.units == "m"
    assert all(_close(p, q, 1e-9) for p, q in zip(piece.points, QUICK_START_SECTION))
    assert len(piece.points) == len(QUICK_START_SECTION)


def test_the_quick_start_section_comes_back_from_a_dxf_with_its_17_vertices_from_its_first():
    # RNF: the reference program's quick-start section, written to a DXF as separate lines in the
    # order of a drawing, read and joined, gives its vertices anticlockwise from (264.5, 303)
    points = QUICK_START_SECTION
    lines = [_line(points[i], points[(i + 1) % len(points)]) for i in range(len(points))]
    found = dxf.contours(dxf.read_text(_dxf(*lines[5:], *lines[:5])))
    section = check(found.closed[0]).section
    assert section.count == 17 and section.vertices[0] == (264.5, 303.0)
    assert all(_close(p, q, 1e-9) for p, q in zip(section.vertices, points))


def test_the_drawing_of_the_reference_programs_tutorial_04_gives_one_closed_contour():
    files = private_examples("Tutorial 04*.dxf")
    if not files:
        raise unittest.SkipTest("the private references (../Referencias/) are not next to the repository")
    found = dxf.contours(dxf.read_dxf(files[0]))
    assert len(found.closed) == 1 and check(found.closed[0]).section is not None


def test_a_dxf_file_is_written_and_read_from_the_disk():
    folder = Path(tempfile.mkdtemp(prefix="ogr-infrablock-dxf-ñ "))
    path = folder / "sección.dxf"
    dxf.save_dxf(path, {"SECTION": QUICK_START_SECTION})
    assert dxf.read_dxf(path).pieces[0].points[0] == (264.5, 303.0)
