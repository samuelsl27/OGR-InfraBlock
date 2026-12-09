# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 009, RF-5 to RF-8, RF-10, RF-12, RF-13, RF-15, RF-17 to RF-19, RF-23, RF-28: where the support is in the
excavation (``core.support.layout``), against closed forms: a straight segment, a circle, a square."""

from __future__ import annotations

import math

import numpy as np
from _reference import QUICK_START_SECTION

from ogr_infrablock.core.excavation.frame import axes
from ogr_infrablock.core.support.layout import (
    Contour,
    end_direction,
    end_grid,
    ground_cut,
    local_direction,
    overlap,
    pattern_positions,
    pressure_at,
    rows,
    spot_position,
    stretch_of,
)
from ogr_infrablock.core.support.model import EndPattern, Orientation, Pattern, Pressure, SpotBolt

SQUARE = ((0.0, 0.0), (10.0, 0.0), (10.0, 10.0), (0.0, 10.0))


def _circle(radius: float, sides: int = 200):
    return tuple((radius * math.cos(2 * math.pi * k / sides), radius * math.sin(2 * math.pi * k / sides))
                 for k in range(sides))


def test_rf7_on_a_straight_stretch_of_length_l_a_pattern_has_floor_l_over_s_plus_one_bolts():
    contour = Contour(SQUARE)
    for length, spacing in ((10.0, 1.5), (10.0, 2.5), (7.3, 2.0), (1.0, 2.0)):
        pattern = Pattern(in_plane_spacing=spacing, start=(0.0, 0.0), end=(length, 0.0))
        positions = pattern_positions(contour, pattern)
        assert len(positions) == math.floor(length / spacing) + 1
        # it starts exactly at its start and keeps its spacing along the segment
        assert positions[0].xy == (0.0, 0.0)
        assert all(abs(p.xy[0] - k * spacing) < 1e-12 and p.xy[1] == 0.0 for k, p in enumerate(positions))
        # normal to the floor, into the rock: downwards; one at the corner takes the wall that follows (decision 5)
        assert all(np.allclose(p.direction, (0.0, -1.0, 0.0) if p.xy[0] < 10.0 else (1.0, 0.0, 0.0))
                   for p in positions)


def test_rf7_the_spacing_is_measured_along_the_segments_anticlockwise_and_a_vertex_takes_the_next_segment():
    contour = Contour(SQUARE)
    # from the middle of the floor round the corner (10, 0) and up the right wall
    positions = pattern_positions(contour, Pattern(in_plane_spacing=2.5, start=(5.0, 0.0), end=(10.0, 6.0)))
    assert [p.xy for p in positions] == [(5.0, 0.0), (7.5, 0.0), (10.0, 0.0), (10.0, 2.5), (10.0, 5.0)]
    # the bolt at the corner takes the normal of the wall that follows (decision 5)
    assert np.allclose(positions[2].direction, (1.0, 0.0, 0.0)) and positions[2].segment == 1
    # the points the other way round go the long way, anticlockwise (RF-11)
    longer = pattern_positions(contour, Pattern(in_plane_spacing=2.5, start=(10.0, 6.0), end=(5.0, 0.0)))
    assert len(longer) == math.floor((40.0 - 11.0) / 2.5) + 1


def test_rf7_a_pattern_whose_start_is_its_end_goes_round_the_whole_perimeter_once():
    contour = Contour(SQUARE)
    positions = pattern_positions(contour, Pattern(in_plane_spacing=2.5, start=(0.0, 0.0), end=(0.0, 0.0)))
    assert len(positions) == 16 and positions[-1].xy == (0.0, 2.5)


def test_rf5_a_point_off_the_perimeter_is_taken_at_its_nearest_point():
    contour = Contour(SQUARE)
    assert contour.nearest((5.0, -3.0)) == (5.0, 0.0) and contour.nearest((12.0, 4.0)) == (10.0, 4.0)
    assert contour.nearest((4.0, 5.0)) == (0.0, 5.0)


def test_rf6_a_radial_pattern_from_the_centre_of_a_circle_is_normal_to_the_contour():
    radius = 3.0
    contour = Contour(_circle(radius))
    pattern = Pattern(orientation=Orientation("drilling_point", point=(0.0, 0.0)), in_plane_spacing=0.7,
                      start=(radius, 0.0), end=(radius, 0.0))
    positions = pattern_positions(contour, pattern)
    assert len(positions) > 20
    for p in positions:
        radial = np.array(p.xy) / np.linalg.norm(p.xy)
        assert np.allclose(p.direction[:2], radial, atol=1e-12) and p.direction[2] == 0.0
    # the normal of a 200-sided polygon differs from the radius by less than half the angle of a side
    normal = pattern_positions(contour, Pattern(in_plane_spacing=0.7, start=(radius, 0.0), end=(radius, 0.0)))
    for p in normal:
        radial = np.array(p.xy) / np.linalg.norm(p.xy)
        assert math.degrees(math.acos(min(1.0, float(np.dot(p.direction[:2], radial))))) <= 180.0 / 200 + 1e-9


def test_rf6_the_angle_with_x_and_the_out_of_plane_angle():
    contour = Contour(SQUARE)
    tilted = Pattern(orientation=Orientation("angle_x", angle=60.0), out_of_plane_angle=30.0, start=(0.0, 10.0),
                     end=(0.0, 10.0))
    d = np.array(pattern_positions(contour, tilted)[0].direction)
    c = math.cos(math.radians(30.0))
    assert np.allclose(d, (c * math.cos(math.radians(60.0)), c * math.sin(math.radians(60.0)), 0.5), atol=1e-12)
    assert abs(np.linalg.norm(d) - 1.0) < 1e-12


def test_decision_6_local_trend_and_plunge_are_the_global_ones_less_the_trend_of_the_axis():
    for axis_trend in (0.0, 45.0, 290.0):
        frame = axes(axis_trend, 0.0)
        for trend, plunge in ((0.0, 0.0), (90.0, 30.0), (200.0, -45.0)):
            local = local_direction(trend, plunge)
            world = local @ frame
            t = math.radians(axis_trend + trend)
            p = math.radians(plunge)
            assert np.allclose(world, (math.cos(p) * math.sin(t), math.cos(p) * math.cos(t), -math.sin(p)),
                               atol=1e-12)
    # trend 0, plunge 0 points along the axis, away from whoever looks at the section (−Z)
    assert np.allclose(local_direction(0.0, 0.0), (0.0, 0.0, -1.0))


def test_rf8_the_rows_are_offset_plus_whole_multiples_of_the_spacing():
    assert list(rows(0.0, 2.5, -6.0, 6.0)) == [-2, -1, 0, 1, 2]
    assert list(rows(1.0, 2.0, -3.0, 3.0)) == [-2, -1, 0, 1]
    # an offset beyond the spacing gives the same rows as its remainder (decision 8)
    zs = 7.5 + rows(7.5, 2.0, -5.0, 5.0) * 2.0
    assert list(zs) == list(1.5 + rows(1.5, 2.0, -5.0, 5.0) * 2.0)


def test_rf12_a_spot_bolt_is_on_the_perimeter_and_normal_by_default():
    contour = Contour(SQUARE)
    bolt = spot_position(contour, SpotBolt(point=(3.0, 11.0)))
    assert bolt.xy == (3.0, 10.0) and np.allclose(bolt.direction, (0.0, 1.0, 0.0))
    turned = spot_position(contour, SpotBolt(point=(3.0, 11.0), orientation=Orientation("trend_plunge", 180.0, -60.0)))
    assert np.allclose(turned.direction, local_direction(180.0, -60.0))


def test_rf15_the_grid_of_an_end_pattern_is_inside_the_section_through_its_point():
    grid = end_grid(SQUARE, EndPattern(horizontal_spacing=2.0, vertical_spacing=3.0, point=(1.0, 1.0)))
    xs = sorted({p[0] for _, _, p in grid})
    ys = sorted({p[1] for _, _, p in grid})
    assert xs == [1.0, 3.0, 5.0, 7.0, 9.0] and ys == [1.0, 4.0, 7.0]
    assert len(grid) == 15
    # in a shape with a recess, the points of the recess are left out (the quick-start section has a step)
    grid = end_grid(QUICK_START_SECTION, EndPattern(horizontal_spacing=1.0, vertical_spacing=1.0, point=(270.0, 310.0)))
    assert all(not (273.0 < x < 277.5 and y < 306.0) for _, _, (x, y) in grid)


def test_rf13_rf15_the_direction_of_an_end_bolt_goes_into_the_rock_of_its_end():
    assert np.allclose(end_direction(Orientation(), "near"), (0.0, 0.0, 1.0))
    assert np.allclose(end_direction(Orientation(), "far"), (0.0, 0.0, -1.0))
    near = end_direction(Orientation("trend_plunge", 160.0, 20.0), "near")
    far = end_direction(Orientation("trend_plunge", 160.0, 20.0), "far")
    assert near[2] > 0.0 and np.allclose(far, near * (1.0, 1.0, -1.0))


def test_rf17_rf19_stretches_and_their_overlaps():
    contour = Contour(SQUARE)
    whole = stretch_of(contour, Pressure(whole=True))
    floor = stretch_of(contour, Pressure(start=(2.0, 0.0), end=(8.0, 0.0)))
    wall = stretch_of(contour, Pressure(start=(10.0, 1.0), end=(10.0, 9.0)))
    assert floor == (2.0, 6.0) and whole == (0.0, 40.0)
    assert overlap(contour, floor, wall) == []
    assert overlap(contour, whole, floor) == [(2.0, 8.0)]
    # one that passes the first vertex is split in two
    round_corner = stretch_of(contour, Pressure(start=(0.0, 5.0), end=(3.0, 0.0)))
    assert overlap(contour, round_corner, floor) == [(2.0, 3.0)]
    # ends that touch are no overlap
    assert overlap(contour, floor, stretch_of(contour, Pressure(start=(8.0, 0.0), end=(10.0, 3.0)))) == []
    path = contour.path(*round_corner)
    assert path == [(0.0, 5.0), (0.0, 0.0), (3.0, 0.0)]


def test_rf29_the_pressure_at_points_of_the_perimeter():
    contour = Contour(SQUARE)
    pressures = (Pressure(100.0, start=(2.0, 0.0), end=(8.0, 0.0)), Pressure(40.0, start=(10.0, 0.0), end=(10.0, 10.0)))
    assert list(pressure_at(contour, pressures, [(5.0, 0.0), (10.0, 5.0), (5.0, 10.0)])) == [100.0, 40.0, 0.0]


def test_rf23_the_ground_surface_cuts_a_bolt_where_its_projection_meets_it():
    ground = ((-5.0, 12.0), (15.0, 12.0))
    # a vertical bolt from the roof at y = 10: 2 m to the ground
    assert abs(ground_cut((5.0, 10.0, 0.0), (0.0, 1.0, 0.0), 5.0, ground) - 2.0) < 1e-12
    # tilted 60° out of the plane: its length to the ground is 2 / cos 60°
    d = (0.0, math.cos(math.radians(60.0)), math.sin(math.radians(60.0)))
    assert abs(ground_cut((5.0, 10.0, 0.0), d, 5.0, ground) - 4.0) < 1e-12
    # one that does not reach it, or goes away from it, keeps its length
    assert ground_cut((5.0, 10.0, 0.0), (0.0, 1.0, 0.0), 1.5, ground) == 1.5
    assert ground_cut((5.0, 0.0, 0.0), (0.0, -1.0, 0.0), 3.0, ground) == 3.0
    assert ground_cut((5.0, 10.0, 0.0), (0.0, 1.0, 0.0), 5.0, None) == 5.0
