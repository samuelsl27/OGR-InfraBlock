# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 003, RF-2, RF-3, RF-8: the axes of the excavation and the points of the section in the global
axes (x East, y North, z up).

Validated against the theory manual of the reference program (§7: a tunnel of trend North and plunge
0 has x East, y up, z South), its help («Tunnel Axis Orientation»: in a ramp or a shaft the Y axis of
the section is the trend) and the formula of RF-2 written out in a ramp of 15°."""

from __future__ import annotations

import math

import numpy as np

from ogr_infrablock.core.excavation.frame import axes, project_axes, to_global
from ogr_infrablock.core.excavation.model import AnalysisOptions, Excavation
from ogr_infrablock.core.project.model import default_project

TOL = 1e-12


def _close(a, b) -> bool:
    return np.allclose(np.asarray(a, dtype=float), np.asarray(b, dtype=float), rtol=0.0, atol=TOL)


def test_a_tunnel_of_trend_north_has_x_east_y_up_and_z_south():
    x, y, z = axes(0.0, 0.0)
    assert _close(x, [1, 0, 0]) and _close(y, [0, 0, 1]) and _close(z, [0, -1, 0])
    # right-handed (decision of the owner of 2026-12-06): X × Y = Z
    assert _close(np.cross(x, y), z)


def test_in_a_ramp_and_in_a_shaft_y_leans_towards_the_trend():
    t, p = 45.0, 15.0
    st, ct, sp, cp = (math.sin(math.radians(t)), math.cos(math.radians(t)), math.sin(math.radians(p)),
                      math.cos(math.radians(p)))
    x, y, z = axes(t, p)
    assert _close(x, [ct, -st, 0]) and _close(y, [sp * st, sp * ct, cp]) and _close(z, [-cp * st, -cp * ct, sp])
    x, y, z = axes(30.0, 90.0)
    assert _close(y, [math.sin(math.radians(30)), math.cos(math.radians(30)), 0])  # horizontal, towards 30°
    assert _close(z, [0, 0, 1])  # towards the viewer, who looks down the shaft


def test_a_point_of_the_section_goes_to_x_X_plus_y_Y_plus_z_Z():
    frame = axes(45.0, 15.0)
    point = to_global(frame, [(2.0, 3.0, -4.0), (0.0, 0.0, 0.0)])
    assert _close(point[0], 2.0 * frame[0] + 3.0 * frame[1] - 4.0 * frame[2]) and _close(point[1], [0, 0, 0])
    # with plunge 0 the elevation of a point of the section is its y (RF-3)
    assert math.isclose(to_global(axes(123.0, 0.0), [(7.0, 312.5)])[0][2], 312.5, rel_tol=0, abs_tol=1e-12)


def test_the_axes_of_a_project_in_shaft_mode_plunge_90():
    project = default_project("metric_kpa").with_section("excavation", Excavation(trend=30.0, plunge=15.0))
    assert _close(project_axes(project), axes(30.0, 15.0))
    shaft = project.with_section("analysis", AnalysisOptions(mode="shaft"))
    assert _close(project_axes(shaft), axes(30.0, 90.0))
