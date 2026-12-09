# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 008, T2: the stresses around the section by boundary elements in complete plane strain (``core.stress.bem``),
without Qt — RF-8, RF-9, RF-11.

Validated against closed solutions (rule 1): Kirsch (1898) for a circular hole under any in-plane field (Jaeger,
Cook and Zimmerman 2007, §8.4) and the anti-plane solution of the circular hole under a shear along the axis,
u = (1/G)(r + a²/r)(τx cos θ + τy sin θ), which is harmonic and leaves the boundary free of traction (substitute
it to check). Compression positive, kPa; a circle of radius 1 m as a regular polygon of N sides, one element each.
"""

from __future__ import annotations

import math

import numpy as np

from ogr_infrablock.core.stress import bem

#: the initial field in the axes of the section, compression positive (kPa): in-plane, anti-plane and along the axis
FIELD = np.array([[10.0, 4.0, 3.0],
                  [4.0, 20.0, -2.0],
                  [3.0, -2.0, 15.0]])


def _circle(n: int, radius: float = 1.0, clockwise: bool = False):
    angles = 2.0 * math.pi * np.arange(n) / n
    points = np.column_stack([radius * np.cos(angles), radius * np.sin(angles)])
    return points[::-1] if clockwise else points


def _kirsch(field, a, r, theta):
    """Kirsch's solution in polar components for the in-plane field (σxx, σyy, τxy), compression positive."""

    s = (field[0, 0] + field[1, 1]) / 2.0
    d = (field[0, 0] - field[1, 1]) / 2.0
    t = field[0, 1]
    c2, s2 = np.cos(2.0 * theta), np.sin(2.0 * theta)
    q = a * a / (r * r)
    rr = s * (1.0 - q) + (1.0 - 4.0 * q + 3.0 * q * q) * (d * c2 + t * s2)
    tt = s * (1.0 + q) - (1.0 + 3.0 * q * q) * (d * c2 + t * s2)
    rt = (1.0 + 2.0 * q - 3.0 * q * q) * (-d * s2 + t * c2)
    return rr, tt, rt


def _antiplane(field, a, r, theta):
    """The anti-plane solution: σrz and σθz for the shears (σxz, σyz) of the field."""

    tx, ty = field[0, 2], field[1, 2]
    q = a * a / (r * r)
    return ((tx * np.cos(theta) + ty * np.sin(theta)) * (1.0 - q),
            (-tx * np.sin(theta) + ty * np.cos(theta)) * (1.0 + q))


def _polar(tensors, theta):
    c, s = np.cos(theta), np.sin(theta)
    xx, yy, xy = tensors[:, 0, 0], tensors[:, 1, 1], tensors[:, 0, 1]
    rr = xx * c * c + yy * s * s + 2.0 * xy * s * c
    tt = xx * s * s + yy * c * c - 2.0 * xy * s * c
    rt = (yy - xx) * s * c + xy * (c * c - s * s)
    rz = tensors[:, 0, 2] * c + tensors[:, 1, 2] * s
    tz = -tensors[:, 0, 2] * s + tensors[:, 1, 2] * c
    return rr, tt, rt, rz, tz


def _errors(n: int, radius_ratio: float, poisson: float = 0.25, clockwise: bool = False) -> dict:
    """The largest error of each component around the circle at r = ``radius_ratio``, as a fraction of the
    largest in-plane (or anti-plane) stress of the exact solution."""

    solution = bem.solve(bem.boundary(_circle(n, clockwise=clockwise), n, poisson), bem.constant_field(FIELD))
    theta = np.linspace(0.0, 2.0 * math.pi, 181)[:-1] + 0.0123
    r = radius_ratio
    tensors = solution.at(np.column_stack([r * np.cos(theta), r * np.sin(theta)]))
    rr, tt, rt, rz, tz = _polar(tensors, theta)
    krr, ktt, krt = _kirsch(FIELD, 1.0, r, theta)
    arz, atz = _antiplane(FIELD, 1.0, r, theta)
    plane = np.abs(_kirsch(FIELD, 1.0, 1.0, theta)[1]).max()
    anti = np.abs(_antiplane(FIELD, 1.0, 1.0, theta)[1]).max()
    zz = FIELD[2, 2] + poisson * ((krr + ktt) - (FIELD[0, 0] + FIELD[1, 1]))
    return {"rr": np.abs(rr - krr).max() / plane, "tt": np.abs(tt - ktt).max() / plane,
            "rt": np.abs(rt - krt).max() / plane, "rz": np.abs(rz - arz).max() / anti,
            "tz": np.abs(tz - atz).max() / anti, "zz": np.abs(tensors[:, 2, 2] - zz).max() / plane}


# ------------------------------------------------------------ against the closed solutions (RF-8)


def test_rf8_kirsch_and_the_antiplane_solution_within_2_percent_from_1_01_radii_with_200_elements():
    for ratio in (1.01, 1.1, 1.5, 3.0):
        errors = _errors(200, ratio)
        assert max(errors.values()) < 0.02, (ratio, errors)


def test_rf8_on_the_boundary_within_5_percent_at_the_centre_of_each_element():
    n = 200
    solution = bem.solve(bem.boundary(_circle(n), n, 0.25), bem.constant_field(FIELD))
    tensors = solution.on_boundary()
    centres = solution.elements.centres
    theta = np.arctan2(centres[:, 1], centres[:, 0])
    r = np.hypot(centres[:, 0], centres[:, 1])
    rr, tt, rt, rz, tz = _polar(tensors, theta)
    _, ktt, _ = _kirsch(FIELD, r, r, theta)  # the circle through the centres of the elements
    _, atz = _antiplane(FIELD, r, r, theta)
    assert np.abs(tt - ktt).max() / np.abs(ktt).max() < 0.05
    assert np.abs(tz - atz).max() / np.abs(atz).max() < 0.05
    # and the boundary is free of traction
    assert np.abs(rr).max() / np.abs(ktt).max() < 1e-9 and np.abs(rt).max() / np.abs(ktt).max() < 1e-9
    assert np.abs(rz).max() / np.abs(atz).max() < 1e-9


def test_rf8_plane_strain_along_the_axis_with_poissons_ratio():
    for poisson in (0.0, 0.4):
        errors = _errors(200, 1.1, poisson)
        assert errors["zz"] < 0.02, (poisson, errors)
    # ν moves σzz (rule 7), and only σzz in the plane of the section (Michell: the in-plane stresses of a traction
    # problem do not depend on the elastic constants; the elements leave a difference of 1e-5 of the field)
    point = np.array([[1.2, 0.3]])
    one = bem.solve(bem.boundary(_circle(100), 100, 0.0), bem.constant_field(FIELD)).at(point)[0]
    two = bem.solve(bem.boundary(_circle(100), 100, 0.4), bem.constant_field(FIELD)).at(point)[0]
    assert abs(one[2, 2] - two[2, 2]) > 0.5
    assert np.allclose(one[:2, :], two[:2, :], rtol=0.0, atol=1e-3)


def test_the_error_falls_with_100_200_and_400_elements():
    at = [_errors(n, 1.05) for n in (100, 200, 400)]
    for key in ("tt", "rr", "tz"):
        assert at[0][key] > at[1][key] > at[2][key], (key, at)
    assert at[2]["tt"] < 0.005


def test_a_section_run_clockwise_gives_the_same():
    one, two = _errors(120, 1.1), _errors(120, 1.1, clockwise=True)
    for key in one:
        assert abs(one[key] - two[key]) < 1e-9


# ------------------------------------------------------------ the elements (RF-9)


def test_rf9_the_elements_are_shared_by_length_with_at_least_one_per_segment():
    rectangle = [(0.0, 0.0), (6.0, 0.0), (6.0, 2.0), (0.0, 2.0)]
    elements = bem.discretize(rectangle, 80)
    assert elements.count == 80 and elements.segments == 4
    lengths = 2.0 * elements.half
    assert np.allclose(lengths, 0.2)
    many = bem.discretize(_circle(300), 200)
    assert many.count == 300 and many.segments == 300
    # the normals point out of the rock, into the excavation
    centre = np.array([3.0, 1.0])
    assert ((centre - elements.centres) * elements.normal).sum(axis=1).min() > 0.0


def test_no_stress_inside_the_excavation():
    solution = bem.solve(bem.boundary(_circle(60), 60, 0.25), bem.constant_field(FIELD))
    tensors = solution.at([[0.0, 0.0], [0.5, 0.2], [2.0, 0.0]])
    assert np.isnan(tensors[:2]).all() and np.isfinite(tensors[2]).all()


def test_far_from_the_excavation_the_stresses_are_those_of_the_field():
    solution = bem.solve(bem.boundary(_circle(100), 100, 0.25), bem.constant_field(FIELD))
    assert np.allclose(solution.at([[300.0, -200.0]])[0], FIELD, atol=1e-3)


def test_a_field_that_changes_with_the_point_leaves_the_boundary_free_of_traction():
    def gravity(points):
        depth = 50.0 - points[:, 1]
        out = np.zeros((len(points), 3, 3))
        out[:, 1, 1] = 27.0 * depth
        out[:, 0, 0] = out[:, 2, 2] = 0.5 * 27.0 * depth
        return out

    solution = bem.solve(bem.boundary(_circle(100), 100, 0.25), gravity)
    tensors = solution.on_boundary()
    traction = np.einsum("nij,nj->ni", tensors[:, :2, :2], solution.elements.normal)
    assert np.abs(traction).max() < 1e-9 * 27.0 * 50.0


# ------------------------------------------------------------ the caches (RF-11)


def test_rf11_the_boundary_is_factorised_once_and_a_field_solved_once():
    vertices = _circle(64, 2.0)
    before = bem.counts()
    first = bem.boundary(vertices, 64, 0.3)
    again = bem.boundary([tuple(v) for v in vertices], 64, 0.3)
    assert first is again and bem.counts()["factorised"] == before["factorised"] + 1
    one = bem.solve(first, bem.constant_field(FIELD), key=("constant", FIELD.tobytes()))
    two = bem.solve(first, bem.constant_field(FIELD), key=("constant", FIELD.tobytes()))
    assert one is two and bem.counts()["solved"] == before["solved"] + 1
    # another number of elements or another ν: another boundary
    assert bem.boundary(vertices, 64, 0.25) is not first and bem.boundary(vertices, 32, 0.3) is not first


# ------------------------------------------------------------ spec 009, RF-29: the support pressure on the boundary


def test_spec009_rf29_a_pressure_in_the_hole_gives_lames_solution():
    # a circular hole without field pushed from inside with p: σr = p·a²/r², σθ = −p·a²/r² (Lamé; Jaeger, Cook and
    # Zimmerman 2007), compression positive; and the field superposes (the problem is linear)
    p = 100.0
    boundary = bem.boundary(_circle(200), 200, 0.25)
    solution = bem.solve(boundary, bem.constant_field(np.zeros((3, 3))), pressure=np.full(200, p))
    for r in (1.02, 1.5, 3.0):
        theta = np.linspace(0.0, 2.0 * math.pi, 13)[:-1]
        points = np.column_stack([r * np.cos(theta), r * np.sin(theta)])
        stress = solution.at(points)
        c, s = np.cos(theta), np.sin(theta)
        radial = c * c * stress[:, 0, 0] + 2 * s * c * stress[:, 0, 1] + s * s * stress[:, 1, 1]
        hoop = s * s * stress[:, 0, 0] - 2 * s * c * stress[:, 0, 1] + c * c * stress[:, 1, 1]
        expected = p / (r * r)
        assert np.allclose(radial, expected, rtol=0.02, atol=0.02 * p), (r, radial)
        assert np.allclose(hoop, -expected, rtol=0.02, atol=0.02 * p), (r, hoop)
    with_field = bem.solve(boundary, bem.constant_field(FIELD), pressure=np.full(200, p)).at([[1.5, 0.3]])
    alone = bem.solve(boundary, bem.constant_field(FIELD)).at([[1.5, 0.3]])
    assert np.allclose(with_field - alone, solution.at([[1.5, 0.3]]), atol=1e-9)
    # no pressure is the free boundary, and the same solution is kept
    assert bem.solve(boundary, bem.constant_field(FIELD), ("f",), np.zeros(200)) is \
        bem.solve(boundary, bem.constant_field(FIELD), ("f",))
