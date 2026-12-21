# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 009, change of 2026-12-19 (decisions 32 and 33; R01-18 of the Revision 01): the efficiency of a bolt.

- Decision 32: the «Linear» efficiency is f / (f + g), f = −b̂ · ŝ, g = |(b̂ × ẑ) · ŝ|, and the help of the reference
  program writes ẑ = (0, 0, 1) in the axes of the excavation, whose z is the axis of the tunnel: ẑ is the axis of the
  excavation (the vertical only in a shaft), passed to OGR-CoreBlock 008 (``bolt_forces(..., axis=)``, v0.1.15).
- Decision 33: a bolt that the wedge shortens (−b̂ · ŝ < 0) and whose efficiency is used gives nothing and fails by
  compression with the three methods, whatever joint it leaves by (OGR-CoreBlock 008, RF-23); without the efficiency
  it gives its whole tension when it leaves by a joint that opens (modes A and C), and nothing, failing by
  compression, when it leaves by the joint the wedge slides on (mode F; OGR-CoreBlock 008, RF-11 and RF-15, v0.1.24:
  the change of 2026-12-21 of decision 33).

Validated against the reference program (rule 1): two variants of the Revision 01 on its tutorial of perimeter
support (the quick-start tutorial, trend 45, with a pattern of mechanically anchored bolts of 0.1 MN, 5 m long, at
2 × 2 m, between the vertices (277.5, 306) and (264.5, 303), without shotcrete):

- ``W08``: normal to the boundary, «Linear» efficiency: FS 2.012048175380153 [3], 0.4732336217010253 [6] and
  0.6204468167100616 [8] (2.484, 0.790 and 0.736 with the vertical as ẑ);
- ``W11``: bolts of trend 60 and plunge −30 in the convention of the reference program (from the rock to the
  opening), trend 240 and plunge 30 here (R01-19), the binary efficiency of its first version: FS 1.05931639781969
  [3], 0.2101383127305998 [6] and 0 [8] (0.253 on [6] before, the bolts that get shorter counted whole). ``W10`` is
  the same with the «Linear» one and the reference gives the same three factors of safety.
"""

from __future__ import annotations

import math

import numpy as np
from _wedge_projects import quick_start
from _reference import SUPPORT_TUTORIAL_POINTS
from ogr_coreblock.support import EfficiencyMethod

from ogr_infrablock.core.excavation.frame import project_axes
from ogr_infrablock.core.support.model import BoltProperty, Orientation, Pattern, Support
from ogr_infrablock.core.wedges.compute import compute_wedges, perimeter_shapes

START, END = SUPPORT_TUTORIAL_POINTS
W08 = {3: 2.012048175380153, 6: 0.4732336217010253, 8: 0.6204468167100616}
W11 = {3: 1.05931639781969, 6: 0.2101383127305998, 8: 0.0}
#: the bolts of ``W10`` and ``W11`` here: trend + 180 and the plunge with its sign changed (R01-19)
W11_ORIENTATION = Orientation("trend_plunge", trend=240.0, plunge=30.0)


def _supported(prop: BoltProperty, orientation: Orientation | None = None, project=None):
    pattern = Pattern(length=5.0, in_plane_spacing=2.0, out_of_plane_spacing=2.0, start=START, end=END,
                      **({"orientation": orientation} if orientation is not None else {}))
    project = project if project is not None else quick_start()
    return project.with_section("support", Support(bolt_properties=(prop,), patterns=(pattern,)))


def _close(result, reference: dict) -> None:
    for number, fs in reference.items():
        found = result.wedge(number).fs
        assert abs(found - fs) <= 1e-4 * max(fs, 1e-12) + (1e-12 if fs == 0.0 else 0.0), (number, found, fs)


def _efficiency(direction, movement, axis) -> float:
    """f / (f + g), f = −b̂ · ŝ, g = |(b̂ × ẑ) · ŝ| (the help of the reference program, «Linear Tension/Shear»)."""

    f = -float(np.dot(direction, movement))
    g = abs(float(np.dot(np.cross(direction, axis), movement)))
    return f / (f + g) if f + g > 0.0 else 0.0


# ------------------------------------------------------------ decision 32: the axis of «Linear» (RF-21)


def test_decision32_the_linear_efficiency_takes_the_axis_of_the_tunnel_as_the_reference_program():
    result = compute_wedges(_supported(BoltProperty(method=EfficiencyMethod.LINEAR)))
    _close(result, W08)


def test_decision32_each_bolt_has_the_linear_efficiency_of_its_formula_with_the_axis_of_the_tunnel():
    # closed form, bolt by bolt: the efficiency given is f / (f + g) with ẑ the local Z (the axis, trend 45), not the
    # vertical; the wedges [6] and [8] move, so their bolts say how much of their tension acts
    project = _supported(BoltProperty(method=EfficiencyMethod.LINEAR))
    result = compute_wedges(project)
    frame = project_axes(project)
    axis = frame[2]
    assert abs(axis[2]) < 1e-12 and abs(axis[0] - axis[1]) < 1e-12  # horizontal, along trend 45 (or 225)
    checked = moved = 0
    for bolt in result.bolts:
        wedge = result.wedge(bolt["wedge"])
        if wedge.direction is None:
            continue
        direction = (np.array(bolt["end"]) - np.array(bolt["head"])) @ frame
        direction /= np.linalg.norm(direction)
        movement = np.array(wedge.direction, dtype=float)
        expected = _efficiency(direction, movement, axis)
        assert abs(bolt["efficiency"] - expected) < 1e-9, (bolt["wedge"], bolt["efficiency"], expected)
        vertical = _efficiency(direction, movement, np.array([0.0, 0.0, 1.0]))
        moved += abs(vertical - expected) > 1e-3
        checked += 1
    assert checked >= 4 and moved >= 1, (checked, moved)


def test_decision32_in_a_shaft_the_axis_is_the_vertical():
    # the axis of a vertical shaft is the vertical: ẑ = (0, 0, 1), what OGR-CoreBlock took before for every bolt
    from ogr_infrablock.core.wedges.support import support_context, wedge_loads

    project = _supported(BoltProperty(method=EfficiencyMethod.LINEAR), project=quick_start(mode="shaft"))
    context = support_context(project)
    frame = project_axes(project)
    sets = [loads.bolts for shape in perimeter_shapes(project)
            if (loads := wedge_loads(context, shape, frame)) is not None and loads.bolts is not None]
    assert sets
    for bolts in sets:
        assert np.allclose(bolts.axis, [0.0, 0.0, 1.0], atol=1e-12)
    tunnel = _supported(BoltProperty(method=EfficiencyMethod.LINEAR))
    context = support_context(tunnel)
    frame = project_axes(tunnel)
    for shape in perimeter_shapes(tunnel):
        loads = wedge_loads(context, shape, frame)
        if loads is not None and loads.bolts is not None:
            assert np.allclose(loads.bolts.axis, frame[2], atol=1e-12)
            assert abs(np.linalg.norm(loads.bolts.axis) - 1.0) < 1e-12


def test_decision32_rule_7_the_method_moves_the_factor_of_safety():
    # the three methods give three factors of safety on every supported wedge of the tutorial (the axis itself is
    # checked by the two tests above, red with ẑ vertical)
    found = [compute_wedges(_supported(BoltProperty(method=method)))
             for method in (EfficiencyMethod.COSINE, EfficiencyMethod.LINEAR, EfficiencyMethod.BINARY)]
    for number in (3, 6):
        values = [result.wedge(number).fs for result in found]
        assert min(abs(a - b) for i, a in enumerate(values) for b in values[i + 1:]) > 1e-3, (number, values)


# ------------------------------------------------------------ decision 33: a bolt that gets shorter


def test_decision33_a_bolt_that_gets_shorter_gives_nothing_with_the_binary_efficiency_as_the_reference_program():
    result = compute_wedges(_supported(BoltProperty(method=EfficiencyMethod.BINARY), W11_ORIENTATION))
    _close(result, W11)
    shorter = [b for b in result.bolts if b["wedge"] == 6 and b["failure"] == "compression"]
    assert shorter, "no bolt of [6] fails by compression"
    assert all(b["force"] == 0.0 and b["efficiency"] == 0.0 for b in shorter)


def test_decision33_with_the_linear_efficiency_the_same_as_the_reference_program():
    result = compute_wedges(_supported(BoltProperty(method=EfficiencyMethod.LINEAR), W11_ORIENTATION))
    _close(result, W11)
    assert any(b["wedge"] == 6 and b["failure"] == "compression" for b in result.bolts)


def test_decision33_without_the_efficiency_a_bolt_in_mode_f_gives_nothing_and_the_others_their_whole_tension():
    # the change of 2026-12-21 (OGR-CoreBlock v0.1.24, decided by the owner on 2026-12-20): without the efficiency, a
    # bolt the wedge shortens leaving by the joint it slides on (mode F) gives 0 kN and fails by compression; one that
    # leaves by a joint that opens (A or C) still gives its whole tension. On [6] of W11, 12 of the 17 bolts are in F and
    # 5 give their 100 kN, which the binary efficiency leaves at 0, so the factor of safety of [6] stays above the
    # binary one, the reference's (0.2533 against 0.2101; 0.3568 with v0.1.19, every bolt whole; there is no case of
    # the reference without the efficiency to check the 0.2533 against, rule 1); rule 7: the box «use the efficiency»
    # moves the number
    binary = compute_wedges(_supported(BoltProperty(method=EfficiencyMethod.BINARY), W11_ORIENTATION))
    whole = compute_wedges(_supported(BoltProperty(use_efficiency=False), W11_ORIENTATION))
    assert whole.wedge(6).fs > binary.wedge(6).fs + 1e-3
    bolts = [b for b in whole.bolts if b["wedge"] == 6]
    shortened = [b for b in bolts if b["failure"] == "compression"]
    pulling = [b for b in bolts if b["failure"] != "compression"]
    assert len(bolts) == 17 and len(shortened) == 12 and len(pulling) == 5
    assert all(b["force"] == 0.0 for b in shortened)
    assert all(math.isclose(b["force"], 100.0) for b in pulling)
