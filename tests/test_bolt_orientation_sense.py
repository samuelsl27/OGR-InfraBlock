# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 009, change (3) of 2026-12-21 (decisions 40 to 42; R01-19 of the Revision 01): the sense of the angles of a
bolt, as the dialogs draw it and their data tips say it (RF-34, RF-35).

This program gives a bolt from its head on the boundary (or the face) into the rock (decisions 6 and 7): local trend
clockwise seen from +Y, from the direction of the axis (−Z) to +X; local plunge positive towards −Y; the out-of-plane
angle positive towards +Z (towards whoever looks at the section, the near end); at the far end the mirror of the near
one in Z. The reference program gives one line for the bolt, from the rock to the opening, and its out-of-plane angle
with the other sign (decision 40). Validated against it (rule 1):

- its tutorial of intersecting tunnels (a shaft) keeps, by each spot bolt, its head, its point in the rock and a trend
  and a plunge: in the four bolts not vertical in the section, they are those of the line from the rock to the head;
- three variants of the Revision 01 on its tutorial of perimeter support (the quick-start tutorial, trend 45, a pattern
  of mechanically anchored bolts of 0.1 MN, 5 m long, at 2 × 2 m, between the vertices (277.5, 306) and (264.5, 303),
  the cosine efficiency): ``W01``, trend 90 and plunge 0 there, 270 and 0 here; ``W03``, trend 300 and plunge −60
  there, 120 and 60 here; ``W12``, normal to the boundary with the out-of-plane angle −20 there, 20 here.
"""

from __future__ import annotations

import math

import numpy as np
from _reference import SUPPORT_TUTORIAL_POINTS
from _wedge_projects import quick_start

from ogr_infrablock.core.excavation.frame import axes
from ogr_infrablock.core.support import layout
from ogr_infrablock.core.support.model import BoltProperty, Orientation, Pattern, Support
from ogr_infrablock.core.wedges.compute import compute_wedges

START, END = SUPPORT_TUTORIAL_POINTS
#: the factors of safety of the reference program, [3], [6] and [8]
W01 = {3: 1.05931639781969, 6: 0.5650508107705219, 8: 0.0}
W03 = {3: 1.05931639781969, 6: 0.2101383127305998, 8: 0.0}
W12 = {3: 2.554128975029226, 6: 0.4653865641861468, 8: 0.632133697363689}
#: its tutorial of intersecting tunnels: the head, the point in the rock (local x, y) and the trend and the plunge kept
#: by its four spot bolts that are not vertical in the section
SHAFT_SPOT_BOLTS = (
    ((47.999999998, 53.4882885992543), (46.0, 53.4882885992543), 90.0, 0.0),
    ((47.999999998, 52.7315648870294), (46.0, 52.7315648870294), 90.0, 0.0),
    ((58.6110000017376, 48.9280000009904), (60.3485824331556, 49.9183571517332), 270.0, 29.6815264876663),
    ((78.000000002, 52.6306683920661), (80.0, 52.6306683920661), 270.0, 0.0),
)


def opposite(trend: float, plunge: float) -> tuple[float, float]:
    """A trend and a plunge from the rock to the opening, at the perimeter or the near end, as this program takes them:
    trend + 180 and the plunge with its sign changed (decision 40)."""

    return (trend + 180.0) % 360.0, -plunge


def _fs(orientation: Orientation | None = None, out_of_plane: float = 0.0) -> dict[int, float]:
    pattern = Pattern(length=5.0, in_plane_spacing=2.0, out_of_plane_spacing=2.0, start=START, end=END,
                      out_of_plane_angle=out_of_plane,
                      **({"orientation": orientation} if orientation is not None else {}))
    project = quick_start().with_section("support", Support(bolt_properties=(BoltProperty(),), patterns=(pattern,)))
    result = compute_wedges(project)
    return {number: result.wedge(number).fs for number in (3, 6, 8)}


def _close(found: dict, reference: dict) -> bool:
    return all(abs(found[n] - fs) <= 1e-4 * max(fs, 1e-12) + (1e-12 if fs == 0.0 else 0.0)
               for n, fs in reference.items())


# ------------------------------------------------------------ the convention, closed form (decision 40)


def test_decision40_trend_and_plunge_go_from_the_head_into_the_rock():
    # trend 0 along the axis (−Z, to the far end), 90 to +X; plunge positive towards −Y (downwards in a tunnel)
    assert np.allclose(layout.local_direction(0.0, 0.0), (0.0, 0.0, -1.0))
    assert np.allclose(layout.local_direction(90.0, 0.0), (1.0, 0.0, 0.0))
    assert np.allclose(layout.local_direction(270.0, 0.0), (-1.0, 0.0, 0.0))
    assert np.allclose(layout.local_direction(0.0, 90.0), (0.0, -1.0, 0.0))
    assert np.allclose(layout.local_direction(0.0, -90.0), (0.0, 1.0, 0.0))
    # the out-of-plane angle tilts towards +Z, towards whoever looks at the section and the near end
    tilted = layout.tilted((0.0, 1.0), 20.0)
    assert tilted[2] > 0.0 and abs(math.degrees(math.asin(tilted[2])) - 20.0) < 1e-12
    # the far end is the mirror of the near one: the same sideways and up-down tilt, into its own rock
    orientation = Orientation("trend_plunge", trend=200.0, plunge=-20.0)
    near, far = layout.end_direction(orientation, "near"), layout.end_direction(orientation, "far")
    assert np.allclose(near[:2], far[:2]) and near[2] > 0.0 > far[2] and abs(near[2] + far[2]) < 1e-15
    assert np.allclose(layout.end_direction(Orientation("trend_plunge", trend=180.0), "near"), (0.0, 0.0, 1.0))
    assert np.allclose(layout.end_direction(Orientation("trend_plunge", trend=180.0), "far"), (0.0, 0.0, -1.0))


def test_decision40_in_a_horizontal_tunnel_the_trend_of_the_axis_plus_the_local_one_is_that_of_the_bolt():
    # what the data tip of the trend says (decision 6 of the spec): global x East, y North, z up
    for axis_trend in (0.0, 45.0, 130.0):
        frame = axes(axis_trend, 0.0)
        for trend, plunge in ((0.0, 0.0), (90.0, 30.0), (250.0, -40.0)):
            g = layout.local_direction(trend, plunge) @ frame
            assert abs((math.degrees(math.atan2(g[0], g[1])) - axis_trend - trend + 540.0) % 360.0 - 180.0) < 1e-9
            assert abs(math.degrees(-math.asin(g[2])) - plunge) < 1e-9


def test_decision40_the_spot_bolts_of_the_reference_keep_the_line_from_the_rock_to_the_head():
    for head, rock, trend, plunge in SHAFT_SPOT_BOLTS:
        bolt = np.array([rock[0] - head[0], rock[1] - head[1], 0.0])
        bolt /= np.linalg.norm(bolt)
        assert np.allclose(layout.local_direction(*opposite(trend, plunge)), bolt, atol=1e-6), (head, trend, plunge)
        # taken as they are written, they point out of the rock
        assert float(np.dot(layout.local_direction(trend, plunge), bolt)) < -0.999


# ------------------------------------------------------------ the factors of safety of the reference (rule 1)


def test_decision40_a_trend_and_plunge_of_the_reference_give_its_factors_of_safety_once_turned():
    for (trend, plunge), reference in (((90.0, 0.0), W01), ((300.0, -60.0), W03)):
        here = Orientation("trend_plunge", *opposite(trend, plunge))
        assert _close(_fs(here), reference), (trend, plunge, _fs(here))
        # as they are written, the bolts are others and so are the factors of safety
        assert not _close(_fs(Orientation("trend_plunge", trend=trend, plunge=plunge)), reference)


def test_decision40_the_out_of_plane_angle_of_the_reference_gives_its_factors_of_safety_with_its_sign_changed():
    assert _close(_fs(out_of_plane=20.0), W12), _fs(out_of_plane=20.0)
    assert not _close(_fs(out_of_plane=-20.0), W12)


def test_decision42_the_agents_read_the_sense_of_the_angles_in_the_guide_of_the_server():
    from ogr_infrablock.mcp_server.guide import GUIDE, INSTRUCTIONS

    assert "Bolts (support_add) point from their head into the rock" in INSTRUCTIONS
    assert "out_of_plane_angle positive towards +Z" in INSTRUCTIONS
    assert "180 - trend and the same plunge at the far end" in GUIDE
    assert "tilts the first three out of the section towards +z when positive" in GUIDE
