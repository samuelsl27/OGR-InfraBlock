# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 011, decision 60 (R01-08, RF-3): the force diagrams of the bolts and their intersections with the wedges,
without a window.

Against the help of the reference program («Bolt Force Diagrams»: a mechanically anchored bolt is «simply a horizontal
line»; «If the bolt failure mode is Shear … a constant (shear) support force») and its tutorial of perimeter support
(the swellex bolt of 0.1 MN, plate 0.05 MN and bond 0.12 MN/m, 5 m long, shows «the three possible failure modes —
Stripping, Tensile, Pullout»): in closed form, stripping P + B·x up to x = (T − P)/B, the tensile T, and pullout
B·(L − x) from x = L − T/B."""

from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
from _reference import SUPPORT_TUTORIAL_POINTS
from _wedge_projects import quick_start
from ogr_coreblock.support import BoltType

from ogr_infrablock.core.support.model import BoltProperty, Pattern, Support
from ogr_infrablock.core.views.diagrams import CROSS, HEIGHT, bolt_diagrams, intersection_marks, square_to
from ogr_infrablock.core.views.scene import build_scene
from ogr_infrablock.core.wedges.compute import compute_wedges

START, END = SUPPORT_TUTORIAL_POINTS


def _scene(prop: BoltProperty):
    pattern = Pattern(length=5.0, start=START, end=END, property=prop.key)
    project = quick_start().with_section("support", Support(bolt_properties=(prop,), patterns=(pattern,)))
    return project, build_scene(project, compute_wedges(project).data())


def test_decision60_a_mechanically_anchored_bolt_is_a_horizontal_line_as_high_as_a_fifth_of_the_bolt():
    project, scene = _scene(BoltProperty())
    acting = [b for b in scene.bolts if b.wedge is not None]
    diagrams = bolt_diagrams(project, acting, scene.frame)
    assert len(diagrams) == len(acting) > 0
    for diagram in diagrams:
        heights = np.linalg.norm(diagram.points - diagram.base, axis=1)
        assert np.allclose(heights, HEIGHT * 5.0, rtol=1e-9)  # the only property: its capacity is the largest
        assert np.allclose(diagram.capacity, 100.0) and len(set(diagram.modes)) == 1
        # the diagram stands on the bolt: its base runs from the head to the end
        assert np.allclose(diagram.base[0], diagram.bolt.start)
        assert np.linalg.norm(diagram.base[-1] - diagram.bolt.stop) < 1e-5
        starts, ends, modes = diagram.segments()
        assert len(starts) == len(ends) == len(modes) == len(diagram.points) + 1


def test_decision60_the_swellex_of_the_tutorial_strips_then_breaks_then_pulls_out():
    project, scene = _scene(BoltProperty(kind=BoltType.SWELLEX))
    bolt = next(b for b in scene.bolts if b.wedge is not None)
    diagram, = bolt_diagrams(project, [bolt], scene.frame)
    order = [m for k, m in enumerate(diagram.modes) if k == 0 or m != diagram.modes[k - 1]]
    assert order == ["stripping", "tensile", "pullout"]
    # its capacity at each point is the closed form min(P + B·x, T, B·(L − x)) with T 100 kN, P 50 kN, B 120 kN/m
    x = np.linalg.norm(diagram.base - diagram.base[0], axis=1)
    expected = np.minimum(np.minimum(50.0 + 120.0 * x, 100.0), 120.0 * (5.0 - x))
    assert np.allclose(diagram.capacity, expected, rtol=1e-6, atol=1e-6)
    heights = np.linalg.norm(diagram.points - diagram.base, axis=1)
    assert np.allclose(heights, diagram.capacity / 100.0 * HEIGHT * 5.0, rtol=1e-9, atol=1e-12)
    # where the modes change: x = (T − P)/B = 0.417 m and x = L − T/B = 4.167 m, within a step of the samples
    step = 5.0 / (len(x) - 1)
    first = x[diagram.modes.index("tensile")]
    last = x[diagram.modes.index("pullout")]
    assert abs(first - 50.0 / 120.0) <= step and abs(last - (5.0 - 100.0 / 120.0)) <= step


def test_decision60_a_bolt_that_acts_by_shear_is_constant_and_one_by_compression_keeps_its_diagram_in_its_colour():
    project, scene = _scene(BoltProperty())
    bolt = next(b for b in scene.bolts if b.wedge is not None)
    sheared = replace(bolt, failure="shear", force=40.0)
    pushed = replace(bolt, failure="compression", force=0.0)
    other = replace(bolt, wedge=None, failure=None)
    shear, compression, free = bolt_diagrams(project, [sheared, pushed, other], scene.frame)
    assert np.allclose(shear.capacity, 40.0) and set(shear.modes) == {"shear"}
    assert np.allclose(compression.capacity, 100.0) and set(compression.modes) == {"compression"}
    assert set(free.modes) != {"compression"}
    # the scale is that of the largest capacity drawn: 100 kN is a fifth of the bolt, 40 kN two fifths of that
    assert math.isclose(np.linalg.norm(shear.points[3] - shear.base[3]), 0.4 * HEIGHT * 5.0, rel_tol=1e-9)


def test_decision60_the_diagram_rises_square_to_the_bolt_in_its_plane_with_the_axis():
    frame = np.eye(3)
    up = square_to([1.0, 0.0, 1.0], frame)
    assert math.isclose(float(up @ [1.0, 0.0, 1.0]), 0.0, abs_tol=1e-12)
    assert abs(up[1]) < 1e-12 and up[2] > 0.0  # in the plane of the bolt and Z, towards +Z
    along = square_to([0.0, 0.0, 1.0], frame)  # a bolt along the axis: the plane with the local X
    assert np.allclose(along, [1.0, 0.0, 0.0])


def test_decision60_the_cross_of_an_intersection_is_where_the_bolt_leaves_its_wedge():
    project, scene = _scene(BoltProperty())
    acting = [b for b in scene.bolts if b.wedge is not None]
    others = [b for b in scene.bolts if b.wedge is None]
    marks = intersection_marks(acting + others, scene.frame)
    assert len(marks) == len(acting)
    for bolt, point, starts, ends in marks:
        direction = (bolt.stop - bolt.start) / np.linalg.norm(bolt.stop - bolt.start)
        assert np.allclose(point, bolt.start + bolt.inside * direction)
        assert np.allclose(0.5 * (starts + ends), point)
        assert np.allclose(np.linalg.norm(ends - starts, axis=1), CROSS * np.linalg.norm(bolt.stop - bolt.start))
