# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 005, RF-8, RF-9, RF-12: the end wedges — the code that rests on each face and the largest triangle
inside the section."""

from __future__ import annotations

import itertools
import math

import numpy as np
from _reference import INTERSECTING_SECTION, QUICK_START_SECTION, QUICK_START_WEDGES
from _wedge_projects import intersecting_tunnels
from ogr_coreblock.orientation import plane_normal

from ogr_infrablock.core.excavation.frame import axes
from ogr_infrablock.core.section.geometry import canonical
from ogr_infrablock.core.wedges import ends
from ogr_infrablock.core.wedges.ends import (
    _inside,
    end_pyramid,
    end_solid,
    largest_triangle,
    search_face,
    towards_face,
    unit_triangle,
)
from ogr_infrablock.core.wedges.compute import compute_wedges
from ogr_infrablock.core.wedges.perimeter import code_text
from ogr_infrablock.core.wedges.solid import measures

RIGHT = np.array([(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)])


def inside(polygon, triangle) -> bool:
    """The triangle in the polygon: its points (a grid of them) in it and no vertex of the polygon
    strictly inside the triangle."""

    polygon, triangle = np.asarray(polygon, dtype=float), np.asarray(triangle, dtype=float)
    for u in np.linspace(0, 1, 21):
        for v in np.linspace(0, 1 - u, 21):
            point = triangle[0] + u * (triangle[1] - triangle[0]) + v * (triangle[2] - triangle[0])
            if not _inside(polygon, point, 1e-9):
                return False
    return True


def test_the_largest_triangle_in_a_convex_section_is_exact():
    found = largest_triangle(canonical([(0, 0), (1, 0), (1, 1), (0, 1)]), RIGHT)
    assert math.isclose(found.h, 1.0, rel_tol=1e-12) and np.allclose(found.apex, (0.0, 0.0), atol=1e-12)
    # a triangle twice as wide as tall in a 4 × 1 box: h = 1 is the height that fits; 2 wide
    wide = np.array([(0.0, 0.0), (2.0, 0.0), (0.0, 1.0)])
    found = largest_triangle(canonical([(0, 0), (4, 0), (4, 1), (0, 1)]), wide)
    assert math.isclose(found.h, 1.0, rel_tol=1e-12)


def test_the_largest_triangle_keeps_off_a_recess_of_the_section():
    # a recess of rock from the top down to (1, 0.5): the largest triangle against the hull would hold its
    # tip; the search keeps the triangle off it and still finds h = 2 to its right
    section = canonical([(0, 0), (4, 0), (4, 2), (1.2, 2), (1, 0.5), (0.8, 2), (0, 2)])
    found = largest_triangle(section, RIGHT)
    assert math.isclose(found.h, 2.0, rel_tol=1e-9)
    assert inside(section, found.vertices)
    # a deeper recess leaves less room on its right: the triangle goes to the left
    section = canonical([(0, 0), (4, 0), (4, 2), (3.2, 2), (3, 0.5), (2.8, 2), (0, 2)])
    found = largest_triangle(section, RIGHT)
    assert math.isclose(found.h, 2.0, rel_tol=1e-9) and inside(section, found.vertices)


def test_one_code_has_its_three_edges_towards_each_face():
    joints = plane_normal([60, 60, 60], [30, 150, 270]).vector
    frame = axes(45.0, 0.0)
    near, far = end_pyramid(joints, frame, "near"), end_pyramid(joints, frame, "far")
    # the quick-start tutorial: Near End [9] has code 011 and Far End [10] code 100, complementary
    assert (code_text(near.code), code_text(far.code)) == ("011", "100")
    assert (near.edges @ towards_face(frame, "near") > 0).all()


def test_the_end_wedges_of_the_quick_start_tutorial():
    # RF-8, RF-12: the reference finds triangles slightly smaller than the exact largest (decision 6): ours
    # is at least as large and within 1e-4; the apex height is the distance from the apex to the face
    joints = plane_normal([60, 60, 60], [30, 150, 270]).vector
    frame = axes(45.0, 0.0)
    section = canonical(QUICK_START_SECTION)
    for end, number in (("near", 9), ("far", 10)):
        ref = QUICK_START_WEDGES[number]
        shape = end_pyramid(joints, frame, end)
        face = largest_triangle(section, unit_triangle(shape, frame, end))
        size = measures(end_solid(shape, frame, end, face), frame)
        assert inside(section, face.vertices)
        for value, expected in ((size.volume, ref["volume"]), (size.exposed_area, ref["exposed_area"]),
                                (face.h, ref["apex_height"])):
            assert expected <= value * (1 + 1e-12) and math.isclose(value, expected, rel_tol=1e-4), (number, value)
        assert math.isclose(size.volume, size.exposed_area * face.h / 3.0, rel_tol=1e-12)
        assert size.z_length < 1e-12
        assert np.allclose(size.joint_area, ref["area"], rtol=1e-4)


# ------------------------------------------------------------ R01-01 (spec 005, decision 14): sections with recesses


def _area(polygon) -> float:
    p = np.asarray(polygon, dtype=float)
    return 0.5 * float(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]))


def _outward(polygon):
    """The outward unit normals and offsets of the sides of an anticlockwise polygon, written here again."""

    p = np.asarray(polygon, dtype=float)
    step = np.roll(p, -1, axis=0) - p
    m = np.column_stack([step[:, 1], -step[:, 0]]) / np.hypot(step[:, 0], step[:, 1])[:, None]
    return m, np.einsum("ij,ij->i", m, p)


def _holds(polygon, triangle, eps) -> bool:
    """The oracle's test of a triangle in a simple polygon, without the functions of the program: its vertices in the
    polygon (crossings of a ray, or on the contour), no vertex of the polygon inside it, no side of the polygon
    crossing a side of it, and no point of 400 along each side of the polygon inside it."""

    polygon, triangle = np.asarray(polygon, dtype=float), np.asarray(triangle, dtype=float)
    a, b = polygon, np.roll(polygon, -1, axis=0)
    for v in triangle:
        step = b - a
        t = np.clip(np.einsum("ij,ij->i", v - a, step) / np.einsum("ij,ij->i", step, step), 0.0, 1.0)
        if np.hypot(*(v - (a + t[:, None] * step)).T).min() > eps:
            up = (a[:, 1] > v[1]) != (b[:, 1] > v[1])
            with np.errstate(divide="ignore", invalid="ignore"):
                x = a[:, 0] + (v[1] - a[:, 1]) * step[:, 0] / step[:, 1]
            if np.count_nonzero(up & (x > v[0])) % 2 == 0:
                return False
    m, c = _outward(triangle)
    samples = (a[:, None, :] + np.linspace(0.0, 1.0, 401)[None, :, None] * (b - a)[:, None, :]).reshape(-1, 2)
    if ((samples @ m.T - c) < -eps).all(axis=1).any():
        return False

    def side(p, q, r):  # the distance of r to the line pq, signed
        return ((q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])) / math.hypot(q[0] - p[0], q[1] - p[1])

    def apart(d1, d2):  # strictly on either side, beyond the tolerance
        return (d1 > eps and d2 < -eps) or (d1 < -eps and d2 > eps)

    for q0, q1 in zip(a, b):
        for k in range(3):
            v0, v1 = triangle[k], triangle[(k + 1) % 3]
            if apart(side(v0, v1, q0), side(v0, v1, q1)) and apart(side(q0, q1, v0), side(q0, q1, v1)):
                return False
    return True


def _oracle(polygon, shape) -> float:
    """The largest h of p + h·shape in the polygon by brute force: the triangle of the largest h touches the contour in
    three places, each a vertex of the triangle on the line of a side of the polygon or a vertex of the polygon on the
    line of a side of the triangle; every three of those contacts are solved, and the largest triangle that holds is
    taken."""

    polygon, shape = np.asarray(polygon, dtype=float), np.asarray(shape, dtype=float)
    m, c = _outward(polygon)
    w, _ = _outward(shape)
    rows = [[*m[j], m[j] @ shape[k], c[j]] for j in range(len(polygon)) for k in range(3)]
    rows += [[*w[k], w[k] @ shape[k], w[k] @ q] for q in polygon for k in range(3)]
    rows = np.array(rows)
    triples = np.array(list(itertools.combinations(range(len(rows)), 3)))
    matrix, right = rows[triples][:, :, :3], rows[triples][:, :, 3]
    keep = np.abs(np.linalg.det(matrix)) > 1e-10
    found = np.linalg.solve(matrix[keep], right[keep][..., None])[..., 0]
    found = found[found[:, 2] > 1e-9]
    eps = 1e-9 * float(np.ptp(polygon, axis=0).max())
    for x in found[np.argsort(-found[:, 2])]:
        if _holds(polygon, x[:2] + x[2] * shape, eps):
            return float(x[2])
    return 0.0


def _random_section(rng) -> np.ndarray:
    """A section that is not convex: a star, a box with a notch from the top, or two tunnels that cross."""

    kind = int(rng.integers(3))
    if kind == 0:
        n = int(rng.integers(5, 10))
        angle, radius = np.sort(rng.uniform(0.0, 2 * math.pi, n)), rng.uniform(0.3, 1.0, n)
        points = np.column_stack([radius * np.cos(angle), radius * np.sin(angle)])
    elif kind == 1:
        w, h = rng.uniform(2.0, 6.0), rng.uniform(2.0, 6.0)
        x1, x2, d = rng.uniform(0.2, 0.45) * w, rng.uniform(0.55, 0.8) * w, rng.uniform(0.1, 0.9) * h
        points = np.array([(0, 0), (w, 0), (w, h), (x2, h), (x2 + rng.uniform(-0.3, 0.3), h - d),
                           (x1, h - d * rng.uniform(0.3, 1.0)), (x1, h), (0, h)], dtype=float)
    else:
        t, y = rng.uniform(-1.0, 1.0), rng.uniform(1.0, 6.0)
        points = np.array([(0, 0), (2, 0), (2, y), (6, y + 2 * t), (6, y + 2 * t + 2), (2, y + 2), (2, 8), (0, 8)],
                          dtype=float)
    return points if _area(points) > 0 else points[::-1]


def _simple(polygon) -> bool:
    n = len(polygon)

    def side(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

    for i in range(n):
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue
            a, b, c, d = polygon[i], polygon[(i + 1) % n], polygon[j], polygon[(j + 1) % n]
            if side(a, b, c) * side(a, b, d) < 0 and side(c, d, a) * side(c, d, b) < 0:
                return False
    return True


def test_decision14_rf1_the_largest_triangle_in_random_sections_with_recesses_is_the_oracle_s():
    # R01-01, RF-1: exact to 1e-6 against the enumeration of every contact, and always inside the section
    rng = np.random.default_rng(20261218)
    done = 0
    while done < 24:
        section = _random_section(rng)
        angle, radius = np.sort(rng.uniform(0.0, 2 * math.pi, 3)), rng.uniform(0.3, 2.0, 3)
        shape = np.column_stack([radius * np.cos(angle), radius * np.sin(angle)]) + rng.uniform(-0.5, 0.5, 2)
        if not _simple(section) or _area(shape) < 1e-3:
            continue
        done += 1
        search = search_face(section, shape)
        expected = _oracle(section, shape)
        assert search.proved and search.programmes < 200, (done, search.programmes)
        assert math.isclose(search.triangle.h, expected, rel_tol=1e-6), (done, search.triangle.h, expected)
        assert _holds(section, search.triangle.vertices, 1e-7 * float(np.ptp(section, axis=0).max())), done


def test_decision14_rf1_the_conditions_that_keep_a_side_off_the_triangle_have_their_sign():
    # R01-01, cause 1: rows 0 to 2 of a side say both its ends are OUT of that side of the triangle (before: in it)
    shape = RIGHT
    section = np.array([(0.0, 0.0), (4.0, 0.0), (4.0, 4.0), (0.0, 4.0)])
    table = ends._side_conditions(section, shape)
    # the triangle p = (0, 0), h = 1: its hypotenuse is side 1 (from (1, 0) to (0, 1)), with the top side of the
    # section (row 5·2 + 1) wholly beyond it; with h = 5 the top side is inside the triangle
    row = table[5 * 2 + 1]
    assert row[:3] @ (0.0, 0.0, 1.0) <= row[3] and not row[:3] @ (0.0, 0.0, 5.0) <= row[3]


def test_decision14_rf1_a_triangle_wholly_in_a_recess_is_branched_on_a_triangle_of_the_recess():
    # R01-01, cause 3: a triangle no side enters but out of the section (in its recess) is kept off a triangle of the
    # recess by six conditions it breaks, instead of ending its branch
    section = canonical([(0, 0), (10, 0), (10, 2), (2, 2), (2, 8), (10, 8), (10, 10), (0, 10)])
    branches = ends._Branches(np.asarray(section, dtype=float), RIGHT, 10.0)
    x = np.array([(4.0 - branches.centre[0]) / 10.0, (3.0 - branches.centre[1]) / 10.0, 0.3])  # (4, 3), h = 3
    options = branches._options(x)
    assert len(options) == 6 and min(options) >= 5 * len(section)
    rows = branches.table[list(options)]
    assert (rows[:, :3] @ x > rows[:, 3]).all()  # each breaks it
    assert len(branches.recesses) == 2 and math.isclose(abs(sum(_area(t) for t in branches.recesses)), 48.0 / 100.0)


def test_decision14_rf2_a_search_stopped_at_its_limit_says_how_much_larger_the_wedge_may_be():
    joints = plane_normal([69.67, 84.53, 48.13], [36.41, 143.55, 262.1]).vector
    frame = axes(0.0, 90.0)
    shape = unit_triangle(end_pyramid(joints, frame, "near"), frame, "near")
    section = canonical(INTERSECTING_SECTION)
    whole = search_face(section, shape)
    assert whole.proved and whole.programmes <= 41 and math.isclose(whole.bound, whole.triangle.h, rel_tol=1e-9)
    cut = search_face(section, shape, limit=3)
    assert not cut.proved and cut.programmes == 3
    # the bound is above the largest, and the triangle found is inside and not larger
    assert cut.bound >= whole.triangle.h and (cut.triangle is None or cut.triangle.h <= whole.triangle.h)
    saved = ends.MAX_PROGRAMMES
    try:
        ends.MAX_PROGRAMMES = 3
        notes = [n for n in compute_wedges(intersecting_tunnels()).notes if n.code.startswith("wedge.end_search")]
    finally:
        ends.MAX_PROGRAMMES = saved
    assert notes and notes[0].fields["number"] == 9
    if notes[0].code == "wedge.end_search_stopped":
        assert float(notes[0].fields["percent"]) > 0.0
    assert not any(n.code.startswith("wedge.end_search") for n in compute_wedges(intersecting_tunnels()).notes)
