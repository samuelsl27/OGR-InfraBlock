# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 007, T2: the interpolation of the grid of water pressures (``core.water.interpolation``) — RF-12, RF-13.

Validated against closed solutions (rule 1): a linear field is reproduced by every method that reproduces it
(non-functional requirement); the thin plate spline through the corners of the unit square has a closed form
(decision 3 of the spec); Chugh's mean of four planes and Shepard's weighted mean are done by hand."""

from __future__ import annotations

import math

import numpy as np

from ogr_infrablock.core.water.interpolation import Interpolator, interpolator
from ogr_infrablock.core.water.model import METHODS, PressureGrid

#: a scattered grid of 40 points in a box 20 × 16 m (a fixed pattern, not random: no seed to keep)
_K = np.arange(40)
SCATTER = np.column_stack([(_K * 7.3) % 20.0, (_K * 3.7 + (_K % 5) * 1.1) % 16.0])


def _linear(xy):
    return 50.0 + 2.5 * xy[:, 0] - 4.0 * xy[:, 1]


#: points well inside the convex hull of SCATTER
INSIDE = np.array([[8.0, 7.0], [10.5, 8.2], [6.3, 9.9], [12.0, 5.5], [9.1, 11.2]])


def test_every_method_but_two_reproduces_a_linear_field_inside_the_hull():
    for method in METHODS:
        if method in ("inverse_distance", "linear_by_elevation"):
            continue
        got = Interpolator(SCATTER, _linear(SCATTER), method).at(INSIDE)
        assert np.allclose(got.values, _linear(INSIDE), rtol=0, atol=1e-9), (method, got.values - _linear(INSIDE))
        assert not got.secondary.any(), method


def test_the_thin_plate_spline_through_the_corners_of_a_square_is_its_closed_form():
    # decision 3: values (0, 0, 1, 0) at (0, 0), (1, 0), (1, 1), (0, 1): weights c·(1, −1, 1, −1) with
    # c = 1/(4 ln 2) and the plane −1/4 + x/2 + y/2
    corners = np.array([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]])
    values = np.array([0.0, 0.0, 1.0, 0.0])
    c = 1.0 / (4.0 * math.log(2.0))
    closed = c * (0.0625 * math.log(0.125) + 0.5625 * math.log(1.125) - 0.625 * math.log(0.625))
    for method in ("thin_plate_spline", "local_thin_plate_spline"):  # fewer than 11 points: the global one
        spline = Interpolator(corners, values, method)
        assert abs(spline.at([[0.25, 0.25]]).values[0] - closed) < 1e-12
        assert abs(spline.at([[0.5, 0.5]]).values[0] - 0.25) < 1e-12  # the weights cancel at the centre
        assert np.allclose(spline.at(corners).values, values, atol=1e-12)  # through every point


def test_the_local_spline_uses_the_ten_nearest_points():
    # a field that is linear near the point and different far from it: with more than ten points the local
    # spline only sees the near ones and reproduces the near plane
    near = np.array([[x, y] for x in (0.0, 1.0, 2.0, 3.0) for y in (0.0, 1.0, 2.0)])
    far = np.array([[40.0 + x, 40.0 + y] for x in (0.0, 5.0) for y in (0.0, 5.0)])
    points = np.vstack([near, far])
    values = np.concatenate([10.0 + near[:, 0] + near[:, 1], 1000.0 + far[:, 0] ** 2])
    got = Interpolator(points, values, "local_thin_plate_spline").at([[1.5, 1.0]])
    assert abs(got.values[0] - 12.5) < 1e-9


def test_inverse_distance_is_the_weighted_mean_and_exact_at_the_points():
    points = np.array([[0.0, 0.0], [4.0, 0.0], [0.0, 3.0]])
    values = np.array([10.0, 20.0, 40.0])
    got = Interpolator(points, values, "inverse_distance").at([[1.0, 1.0], [4.0, 0.0]]).values
    d2 = np.array([2.0, 10.0, 5.0])
    assert abs(got[0] - (values / d2).sum() / (1.0 / d2).sum()) < 1e-12
    assert got[1] == 20.0


def test_linear_by_elevation_uses_only_y_and_the_extremes_beyond_them():
    points = np.array([[0.0, 0.0], [50.0, 10.0], [-3.0, 10.0], [7.0, 20.0]])
    values = np.array([100.0, 60.0, 80.0, 0.0])  # two at y = 10: their mean, 70
    got = Interpolator(points, values, "linear_by_elevation").at([[123.0, 5.0], [0.0, 15.0], [0.0, -4.0],
                                                                  [0.0, 30.0]]).values
    assert np.allclose(got, [85.0, 35.0, 100.0, 0.0], atol=1e-12)
    # a field of y alone is reproduced anywhere
    field = Interpolator(SCATTER, 30.0 - 2.0 * SCATTER[:, 1], "linear_by_elevation").at(INSIDE).values
    assert np.allclose(field, 30.0 - 2.0 * INSIDE[:, 1], atol=1e-9)


def test_chugh_is_the_mean_of_the_four_planes_and_the_modified_one_of_those_that_hold_the_point():
    # one point in each quadrant of (0, 0): I (2, 1), II (−1, 3), III (−2, −1), IV (1, −2)
    points = np.array([[2.0, 1.0], [-1.0, 3.0], [-2.0, -1.0], [1.0, -2.0], [30.0, 30.0]])
    values = np.array([5.0, 9.0, 2.0, 4.0, 500.0])

    def plane(i, j, k):
        a = np.array([[*points[n], 1.0] for n in (i, j, k)])
        coefficients = np.linalg.solve(a, values[[i, j, k]])
        return coefficients[2]  # its value at (0, 0)

    by_hand = [plane(0, 1, 2), plane(0, 1, 3), plane(0, 2, 3), plane(1, 2, 3)]
    got = Interpolator(points, values, "chugh").at([[0.0, 0.0]])
    assert abs(got.values[0] - np.mean(by_hand)) < 1e-12 and not got.secondary[0]

    def holds(i, j, k):
        a, b, c = points[i], points[j], points[k]
        def cross(u, v):
            return u[0] * v[1] - u[1] * v[0]

        sign = [cross(b - a, -a), cross(c - b, -b), cross(a - c, -c)]
        return all(s >= 0 for s in sign) or all(s <= 0 for s in sign)

    triples = ((0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3))
    kept = [v for v, t in zip(by_hand, triples) if holds(*t)]
    assert 0 < len(kept) < 4
    modified = Interpolator(points, values, "modified_chugh").at([[0.0, 0.0]])
    assert abs(modified.values[0] - np.mean(kept)) < 1e-12


def test_rf13_out_of_reach_the_secondary_methods_give_the_value_and_say_so():
    # out of the hull: Delaunay and Chugh give none, the local spline gives it
    far = np.array([[60.0, 60.0], [-30.0, 8.0]])
    for method in ("delaunay", "chugh", "modified_chugh"):
        got = Interpolator(SCATTER, _linear(SCATTER), method).at(np.vstack([INSIDE, far]))
        assert list(got.secondary) == [False] * len(INSIDE) + [True, True], method
        assert np.allclose(got.values[-2:], _linear(far), atol=1e-6)  # the spline of a linear field
    # a single point: no spline can be formed, the inverse distance gives its value everywhere
    one = Interpolator([[1.0, 2.0]], [33.0], "delaunay").at([[5.0, 5.0], [1.0, 2.0]])
    assert list(one.values) == [33.0, 33.0] and one.secondary.all()
    # points on a line: the same
    line = Interpolator([[0.0, 0.0], [1.0, 1.0], [2.0, 2.0]], [1.0, 2.0, 3.0], "thin_plate_spline")
    got = line.at([[1.0, 1.0], [5.0, 0.0]])
    assert got.values[0] == 2.0 and got.secondary.all()


def test_a_point_not_asked_gets_nothing_and_an_empty_grid_gives_nothing():
    got = Interpolator(SCATTER, _linear(SCATTER), "delaunay").at([[np.nan, np.nan], [8.0, 7.0]])
    assert math.isnan(got.values[0]) and not got.secondary[0] and abs(got.values[1] - _linear(INSIDE[:1])[0]) < 1e-9
    empty = Interpolator(np.zeros((0, 2)), np.zeros(0), "chugh").at([[1.0, 1.0]])
    assert math.isnan(empty.values[0])


def test_the_interpolator_of_a_grid_is_built_once():
    grid = PressureGrid("pore_pressure", "chugh", ((0.0, 0.0, 1.0), (1.0, 0.0, 2.0), (0.0, 1.0, 3.0)))
    assert interpolator(grid) is interpolator(PressureGrid("total_head", "chugh", grid.points))
    assert interpolator(grid) is not interpolator(PressureGrid("pore_pressure", "delaunay", grid.points))
