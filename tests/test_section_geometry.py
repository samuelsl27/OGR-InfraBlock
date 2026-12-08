# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 002: the plane geometry of the section (``core.section.geometry``), without Qt.

T1 (RF-1, RF-2, RF-20, RF-22, non-functional validation): measures relative to the centre and the
canonical form. The reference is the closed form of the regular polygon inscribed in a circle,
area ½·n·r²·sin(2π/n) and perimeter 2·n·r·sin(π/n), and, far from the origin, the exact area of
the points as stored (rational arithmetic).
"""

from __future__ import annotations

import math
from fractions import Fraction

from ogr_infrablock.core.section import geometry as g


def _regular(n: int, r: float, cx: float = 0.0, cy: float = 0.0):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def _exact_area(points) -> Fraction:
    """The shoelace formula in rational arithmetic: the exact area of the floats as stored."""

    total = Fraction(0)
    for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
        total += Fraction(x1) * Fraction(y2) - Fraction(x2) * Fraction(y1)
    return total / 2


def _rel(a: float, b: float) -> float:
    return abs(a - b) / abs(b)


# ------------------------------------------------------------ T1: measures (RNF)


def test_the_regular_polygon_of_40_sides_has_the_area_and_perimeter_of_its_closed_form():
    n, r = 40, 5.0
    points = _regular(n, r)
    assert _rel(g.area(points), 0.5 * n * r * r * math.sin(2 * math.pi / n)) < 1e-12
    assert _rel(g.perimeter(points), 2 * n * r * math.sin(math.pi / n)) < 1e-12
    assert g.signed_area(points) > 0  # anticlockwise
    assert g.signed_area(points[::-1]) < 0


def test_far_from_the_origin_the_measures_keep_their_precision():
    # UTM coordinates: the naive shoelace loses six figures here; relative to the centre it does not
    points = _regular(40, 5.0, 600_000.0, 4_000_000.0)
    assert _rel(g.area(points), float(_exact_area(points))) < 1e-12
    assert _rel(g.perimeter(points), 2 * 40 * 5.0 * math.sin(math.pi / 40)) < 1e-9
    cx, cy = g.centroid(points)
    assert abs(cx - 600_000.0) < 1e-8 and abs(cy - 4_000_000.0) < 1e-8


def test_the_box_the_diagonal_and_the_centroid_of_an_l_shape():
    # an L of two unit squares: centroid by the composite-area formula
    points = [(0, 0), (2, 0), (2, 1), (1, 1), (1, 2), (0, 2)]
    assert g.bounds(points) == (0.0, 0.0, 2.0, 2.0)
    assert g.diagonal(points) == math.hypot(2, 2)
    assert g.area(points) == 3.0
    cx, cy = g.centroid(points)
    assert abs(cx - 5 / 6) < 1e-15 and abs(cy - 5 / 6) < 1e-15


# ------------------------------------------------------------ T1: canonical form (RF-20, RF-22)


def test_a_clockwise_square_is_turned_round_and_starts_at_its_least_x_then_least_y():
    clockwise = [(1, 1), (1, 0), (0, 0), (0, 1)]
    assert g.canonical(clockwise) == ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))


def test_the_first_vertex_is_the_least_x_and_among_equal_x_the_least_y():
    # two vertices at the least x: the lower one first (RF-22)
    points = [(3, 5), (0, 4), (0, 1), (3, 0)]
    first = g.canonical(points)[0]
    assert first == (0.0, 1.0)
    assert g.signed_area(g.canonical(points)) > 0


def test_the_canonical_form_keeps_the_coordinates_as_given():
    # RF-2: nothing is moved, only the order changes
    points = [(264.5, 303.0), (273.0, 303.0), (273.0, 306.0), (277.5, 306.0), (277.5, 317.0), (271.0, 320.0),
              (264.5, 317.0)]
    assert sorted(g.canonical(points[::-1])) == sorted((float(x), float(y)) for x, y in points)
    assert g.canonical(points) == tuple((float(x), float(y)) for x, y in points)


def test_segments_are_numbered_from_the_first_vertex():
    square = g.canonical([(0, 0), (1, 0), (1, 1), (0, 1)])
    assert g.segments(square) == (((0.0, 0.0), (1.0, 0.0)), ((1.0, 0.0), (1.0, 1.0)), ((1.0, 1.0), (0.0, 1.0)),
                                  ((0.0, 1.0), (0.0, 0.0)))


# ------------------------------------------------------------ T2: crossings and contacts (RF-19)


def test_a_bow_tie_crosses_where_its_diagonals_meet():
    # (0,0) (2,2) (2,0) (0,2): segments 0 (0,0)-(2,2) and 2 (2,0)-(0,2) cross at (1, 1)
    found = g.crossings([(0, 0), (2, 2), (2, 0), (0, 2)])
    assert [(i, j) for i, j, _ in found] == [(0, 2)]
    (x, y) = found[0][2]
    assert abs(x - 1.0) < 1e-15 and abs(y - 1.0) < 1e-15


def test_a_crossing_far_from_the_origin_is_found_at_its_place():
    cx, cy = 600_000.0, 4_000_000.0
    found = g.crossings([(cx, cy), (cx + 2, cy + 2), (cx + 2, cy), (cx, cy + 2)])
    (x, y) = found[0][2]
    assert abs(x - (cx + 1)) < 1e-9 and abs(y - (cy + 1)) < 1e-9


def test_a_figure_eight_that_touches_at_a_vertex_is_a_contact():
    # two triangles that share the vertex (1, 1) without crossing: segments 1 and 4 touch there
    eight = [(0, 0), (2, 0), (1, 1), (2, 2), (0, 2), (1, 1)]
    found = g.crossings(eight)
    assert found, "a polygon that touches itself is refused as one that crosses (spec 002, casos límite)"
    assert all(abs(x - 1.0) < 1e-12 and abs(y - 1.0) < 1e-12 for _, _, (x, y) in found)


def test_a_vertex_on_another_segment_is_a_contact():
    # the vertex (1, 0) of the notch lies on the bottom segment
    touching = [(0, 0), (2, 0), (2, 2), (1, 0.0), (0, 2)]
    found = g.crossings(touching)
    assert found and all(abs(x - 1.0) < 1e-12 and abs(y) < 1e-12 for _, _, (x, y) in found)


def test_a_segment_that_turns_back_on_the_previous_one_is_a_crossing():
    # a spike: (2, 0) -> (1, 0) goes back over (0, 0) -> (2, 0)
    spike = [(0, 0), (2, 0), (1, 0), (1, 2)]
    found = g.crossings(spike)
    assert found and found[0][:2] == (0, 1)


def test_valid_polygons_have_no_crossings():
    assert g.crossings(_regular(400, 5.0)) == []
    assert g.crossings(_regular(400, 5.0, 600_000.0, 4_000_000.0)) == []
    # a non-convex section: the box with a stepped floor of the quick-start tutorial
    assert g.crossings([(264.5, 303), (273, 303), (273, 306), (277.5, 306), (277.5, 317), (271, 320),
                        (264.5, 317)]) == []
    assert g.crossings([(0, 0), (1, 0), (0, 1)]) == []


# ------------------------------------------------------------ T7: simplify, clean up, project (RF-12, RF-16, RF-17)


def test_the_default_tolerance_is_a_ten_thousandth_of_the_diagonal():
    # the owner's decision of 2026-12-08
    assert g.default_tolerance([(0, 0), (30, 0), (30, 40), (0, 40)]) == 50 * 1e-4


def test_simplify_keeps_a_circle_with_the_default_tolerance_and_thins_it_with_a_larger_one():
    circle = _regular(40, 5.0)
    kept, removed = g.simplify(circle, g.default_tolerance(circle))
    assert removed == 0 and kept == circle
    # each vertex of the 40-gon is 5·(1 − cos 9°) = 0.0616 from the line of its neighbours
    kept, removed = g.simplify(circle, 0.1)
    assert removed > 0 and len(kept) == 40 - removed
    n = len(kept)
    for i in range(n):
        (ax, ay), (px, py), (bx, by) = kept[i - 1], kept[i], kept[(i + 1) % n]
        assert abs((bx - ax) * (py - ay) - (by - ay) * (px - ax)) / math.hypot(bx - ax, by - ay) >= 0.1


def test_simplify_removes_the_vertices_nearer_the_line_of_their_neighbours_than_the_tolerance():
    points = [(0, 0), (1, 0), (2, 0), (2, 2), (1, 2.0005), (0, 2)]
    kept, removed = g.simplify(points, 0.01)
    assert removed == 2 and kept == [(0.0, 0.0), (2.0, 0.0), (2.0, 2.0), (0.0, 2.0)]
    # never fewer than three
    kept, removed = g.simplify([(0, 0), (1, 0), (1, 1e-6), (0, 1e-6)], 1.0)
    assert len(kept) == 3 and removed == 1


def test_clean_up_joins_near_vertices_in_their_middle_and_removes_the_collinear_ones():
    points = [(0, 0), (5, 0), (10, 0), (10.0004, 0.0004), (10, 5.0001), (10, 10), (0, 10)]
    kept, joined, removed = g.cleanup(points, g.default_tolerance(points))
    assert joined == 1 and removed == 2
    assert kept == [(0.0, 0.0), (10.0002, 0.0002), (10.0, 10.0), (0.0, 10.0)]


def test_a_point_is_projected_on_the_nearest_segment():
    square = [(0, 0), (1, 0), (1, 1), (0, 1)]
    assert g.nearest_segment(square, (0.5, -0.2)) == (0, (0.5, 0.0))
    assert g.nearest_segment(square, (1.3, 0.25)) == (1, (1.0, 0.25))
    assert g.nearest_segment(square, (-0.1, 0.5)) == (3, (0.0, 0.5))
    # beyond the end of a segment: its end
    assert g.nearest_segment(square, (2.0, -1.0))[1] == (1.0, 0.0)
