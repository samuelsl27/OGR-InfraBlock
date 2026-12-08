# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 005, RF-1, RF-10 to RF-12: the perimeter wedge as a block of OGR-CoreBlock and its measures, against
the theory manual of the reference program, closed forms and its quick-start tutorial."""

from __future__ import annotations

import math

import numpy as np
from _reference import QUICK_START_SECTION, QUICK_START_WEDGES
from ogr_coreblock.orientation import plane_normal

from ogr_infrablock.core.excavation.frame import axes
from ogr_infrablock.core.section.geometry import canonical
from ogr_infrablock.core.wedges.perimeter import apex_height, plane_cone, pyramid, region
from ogr_infrablock.core.wedges.solid import measures, perimeter_solid


def wedge(section, joints, code, trend=0.0, plunge=0.0):
    frame = axes(trend, plunge)
    normals = plane_normal([d for d, _ in joints], [a for _, a in joints]).vector
    shape = pyramid(normals, code)
    where = region(canonical(section), plane_cone(shape, frame))
    return where, measures(perimeter_solid(where, shape, frame), frame)


def test_the_roof_wedge_of_the_example_of_the_theory_manual():
    # its §7: a 3 × 3 m square tunnel, axis north and horizontal, joints 45/000, 45/060 and 45/300: the roof
    # wedge of code 011 has 3.375 m³ and each joint face 5.5114 m²
    where, size = wedge([(-1.5, 0), (1.5, 0), (1.5, 3), (-1.5, 3)], [(45, 0), (45, 60), (45, 300)], 0b011)
    assert math.isclose(size.volume, 3.375, rel_tol=1e-4)
    assert np.allclose(size.joint_area, 5.5114, rtol=1e-4)
    assert where.segments == (3,) and set(size.segment_area) == {3}


def test_the_roof_wedge_of_the_stress_example_of_the_theory_manual():
    # its §9, without stresses: a 5 × 5 m square, joints 45/180, 45/060, 45/300: 5.208 m³ and 5.103 m² each
    _, size = wedge([(-2.5, 0), (2.5, 0), (2.5, 5), (-2.5, 5)], [(45, 180), (45, 60), (45, 300)], 0b111)
    assert math.isclose(size.volume, 5.208, rel_tol=1e-3)
    assert np.allclose(size.joint_area, 5.103, rtol=1e-3)


def test_under_a_flat_roof_the_roof_wedge_is_a_pyramid_on_its_exposed_face():
    # V = A·h/3, and with three joints of the same dip β 120° apart its base is equilateral and h = r·tan β
    section = [(-2.5, 0), (2.5, 0), (2.5, 5), (-2.5, 5)]
    for dip in (40.0, 45.0, 60.0):
        where, size = wedge(section, [(dip, 180), (dip, 60), (dip, 300)], 0b111)
        h = apex_height(canonical(section), where.apex)
        assert math.isclose(size.volume, size.exposed_area * h / 3.0, rel_tol=1e-12)
        side = 5.0  # the triangle spans the width of the roof
        assert math.isclose(size.exposed_area, math.sqrt(3.0) / 4.0 * side * side, rel_tol=1e-12)
        assert math.isclose(h, side / (2.0 * math.sqrt(3.0)) * math.tan(math.radians(dip)), rel_tol=1e-12)
        assert math.isclose(size.z_length, side * math.sqrt(3.0) / 2.0, rel_tol=1e-12)


def test_the_perimeter_wedges_of_the_quick_start_tutorial():
    # the batch results of the reference program, with all their figures: wedges 1 (floor, with the step),
    # 3, 6 and 8 (roof, on the arch)
    joints = [(60, 30), (60, 150), (60, 270)]
    for number in (1, 3, 6, 8):
        ref = QUICK_START_WEDGES[number]
        where, size = wedge(QUICK_START_SECTION, joints, number - 1, trend=45.0)
        assert math.isclose(size.volume, ref["volume"], rel_tol=1e-9), number
        assert math.isclose(size.exposed_area, ref["exposed_area"], rel_tol=1e-9), number
        assert math.isclose(size.z_length, ref["z_length"], rel_tol=1e-9), number
        assert math.isclose(apex_height(canonical(QUICK_START_SECTION), where.apex), ref["apex_height"],
                            rel_tol=1e-9), number
        assert np.allclose(size.joint_area, ref["area"], rtol=1e-9), number
        assert np.allclose(size.persistence, ref["persistence"], rtol=1e-9), number
        assert np.allclose(size.trace, ref["trace"], rtol=1e-9), number
        assert math.isclose(sum(size.segment_area.values()), size.exposed_area, rel_tol=1e-12)
