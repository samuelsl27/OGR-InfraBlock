# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 009, RF-16, RF-20 to RF-24, RF-26, RF-29, RF-30: the support on the wedges, against the example of §7 of the
theory manual of the reference program, its tutorial of perimeter support (its pictures), the required pressure of its
quick-start tutorial and closed forms (rule 1)."""

from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
from _reference import (
    MANUAL_SUPPORT,
    MANUAL_SUPPORT_JOINTS,
    MANUAL_SUPPORT_SECTION,
    QUICK_START_WEDGES,
    SUPPORT_TUTORIAL,
    SUPPORT_TUTORIAL_BOLT,
    SUPPORT_TUTORIAL_POINTS,
)
from _wedge_projects import MEGA, joint_property, project_with, quick_start, with_boundaries
from ogr_coreblock.support import BOLT_TYPES, BoltType, EfficiencyMethod

from ogr_infrablock.core.support.model import (
    BoltProperty,
    EndPattern,
    EndPressure,
    EndSpotBolt,
    Orientation,
    Pattern,
    Pressure,
    ShotcreteLayer,
    ShotcreteProperty,
    SpotBolt,
    Support,
)
from ogr_infrablock.core.wedges.compute import compute_wedges, perimeter_shapes

START, END = SUPPORT_TUTORIAL_POINTS
#: the roof wedge of the example of the theory manual (code 011, the «ULL» of the manual)
ROOF = 4
SWELLEX = BoltProperty(kind=BoltType.SWELLEX)


def _with(project, **support):
    return project.with_section("support", Support(**support))


def _fs(project) -> dict[int, float]:
    return {w.number: w.fs for w in compute_wedges(project).wedges}


def _pattern(spacing=(1.5, 2.5), **changes) -> Pattern:
    values = {"length": 5.0, "in_plane_spacing": spacing[0], "out_of_plane_spacing": spacing[1], "start": START,
              "end": END, **changes}
    return Pattern(**values)


def _manual(**analysis):
    return project_with(MANUAL_SUPPORT_SECTION, [(d, dd, "p1") for d, dd in MANUAL_SUPPORT_JOINTS], **analysis)


def _manual_roof_spot(project, length=5.0) -> SpotBolt:
    """A vertical spot bolt through the centre of the exposed face of the roof wedge (the manual: «placed vertically
    through the center of the wedge»)."""

    from ogr_coreblock.geometry import block

    from ogr_infrablock.core.excavation.frame import axes

    frame = axes(0.0, 0.0)
    roof = next(s for s in perimeter_shapes(project) if s.number == ROOF)
    result = block(roof.solid.normals[None], roof.solid.ds[None], roof.solid.layout)
    local = result.vertices[0][~np.isnan(result.vertices[0]).any(axis=-1)] @ frame.T
    face = local[np.abs(local[:, 1] - 3.0) < 1e-9]
    x, _, z = face.mean(axis=0)
    return SpotBolt(length=length, orientation=Orientation("angle_x", angle=90.0), offset=float(z), point=(float(x), 3.0))


# ------------------------------------------------------------ T5: the reference (RF-21, RF-26, RF-30)


def test_rf30_the_example_of_the_theory_manual_a_bolt_through_the_roof_wedge_gives_0_933():
    project = _manual()
    roof = compute_wedges(project).wedge(ROOF)
    # the manual: 3.375 m³ and, unsupported, 0.700 (sliding on J1)
    assert abs(roof.volume - MANUAL_SUPPORT["volume"]) < 1e-9 and abs(roof.fs - 0.700) < 5e-4
    supported = _with(project, spot_bolts=(_manual_roof_spot(project),))
    result = compute_wedges(supported)
    roof = result.wedge(ROOF)
    assert abs(roof.fs - MANUAL_SUPPORT["fs"]) < 5e-4, roof.fs
    # RF-26: its factor of safety without support beside it (B11)
    assert roof.supported and abs(roof.fs_unsupported - 0.700) < 5e-4
    bolt = next(b for b in result.bolts if b["wedge"] == ROOF)
    assert abs(bolt["efficiency"] - MANUAL_SUPPORT["efficiency"]) < 1e-4
    assert abs(bolt["force"] - 100.0 * MANUAL_SUPPORT["efficiency"]) < 0.01 and bolt["source"] == "spot"


def test_rf30_the_tutorial_of_perimeter_support_gives_its_twelve_factors_of_safety():
    project = quick_start()
    cases = {
        "mechanical 1.5 x 2.5": _with(project, patterns=(_pattern(),)),
        "mechanical 2 x 2": _with(project, patterns=(_pattern((2.0, 2.0)),)),
        "swellex 2 x 2, shotcrete 1 MPa": _with(project, bolt_properties=(SWELLEX,), patterns=(_pattern((2.0, 2.0)),),
                                                shotcrete_layers=(ShotcreteLayer(start=START, end=END),)),
        "swellex 2 x 2, shotcrete 0.5 MPa": _with(
            project, bolt_properties=(SWELLEX,), shotcrete_properties=(ShotcreteProperty(strength=500.0),),
            patterns=(_pattern((2.0, 2.0)),), shotcrete_layers=(ShotcreteLayer(start=START, end=END),)),
    }
    for name, case in cases.items():
        fs = _fs(case)
        for number, expected in SUPPORT_TUTORIAL[name].items():
            assert abs(fs[number] - expected) < 5e-4, (name, number, fs[number], expected)
    # RF-26: the factor of safety without support is the one of the quick-start tutorial
    wedges = compute_wedges(cases["mechanical 1.5 x 2.5"])
    for number in (3, 6, 8):
        assert abs(wedges.wedge(number).fs_unsupported - QUICK_START_WEDGES[number]["fs"]) < 5e-4
    # the floor wedge is stable and no bolt crosses it: no support on it
    assert not wedges.wedge(1).supported and wedges.wedge(1).fs_unsupported is None


def test_rf25_the_bolt_of_the_picture_of_the_tutorial_is_found_with_its_data():
    result = compute_wedges(_with(quick_start(), patterns=(_pattern(),)))
    expected = SUPPORT_TUTORIAL_BOLT
    found = [b for b in result.bolts if abs(b["inside"] - expected["inside"]) < 0.005
             and abs(b["efficiency"] - expected["efficiency"]) < 1e-4]
    assert found, "no bolt like the one of the picture"
    bolt = found[0]
    assert bolt["wedge"] == 8 and bolt["failure"] == expected["failure"]
    assert abs(bolt["anchored"] - expected["anchored"]) < 0.005 and abs(bolt["force"] / MEGA - expected["force"]) < 5e-4
    assert abs(bolt["inside"] + bolt["anchored"] - bolt["length"]) < 1e-9 and bolt["length"] == 5.0
    # every bolt given acts: it has anchorage, a mode and a force
    assert all(b["anchored"] > 0.0 and b["failure"] != "none" for b in result.bolts)


def test_rf26_the_required_pressure_is_what_is_left_and_the_reference_pressure_brings_the_design_fs():
    project = quick_start()
    # the required pressure of the reference, passive on the whole perimeter, brings the wedge to its design FS (1)
    for number in (8, 6):
        pressure = QUICK_START_WEDGES[number]["pressure"] * MEGA
        wedge = compute_wedges(_with(project, pressures=(Pressure(pressure, whole=True),))).wedge(number)
        assert abs(wedge.fs - 1.0) < 1e-6, (number, wedge.fs)
        assert wedge.required_pressure < 1e-6
    # with bolts, the pressure still required is less than without them (the reference, Tutorial 09)
    bolted = compute_wedges(_with(project, patterns=(_pattern(),))).wedge(8)
    assert 0.0 < bolted.required_pressure < QUICK_START_WEDGES[8]["pressure"] * MEGA


def test_decision_29_a_pressure_on_a_falling_wedge_passive_and_active():
    # the quick-start tutorial: its roof wedge falls (FS 0)
    project = quick_start()
    roof = compute_wedges(project).wedge(8)
    shape = next(s for s in perimeter_shapes(project) if s.number == 8)
    # the exposed face pushed with p lifts p·|Σ a n|z: the pressure that lifts the weight of the wedge
    holding = roof.weight / float(-shape.size.exposed[2])
    for share in (0.5, 0.9, 1.5):
        # passive: the falling factor of safety of §6.2 of the manual, (−P·ŝ₀) / |A| = p·|Σ a n|z / W
        passive = compute_wedges(_with(project, pressures=(Pressure(share * holding, whole=True),))).wedge(8)
        assert abs(passive.fs - share) < 1e-9
    # active: it takes from the driving force and adds no resistance: half of it leaves the wedge falling (FS 0);
    # twice holds it (stable)
    half = compute_wedges(_with(project, pressures=(Pressure(0.5 * holding, active=True, whole=True),))).wedge(8)
    twice = compute_wedges(_with(project, pressures=(Pressure(2.0 * holding, active=True, whole=True),))).wedge(8)
    assert half.fs == 0.0 and math.isinf(twice.fs)


# ------------------------------------------------------------ T4: the loads (RF-20 to RF-24)


def test_rf24_a_layer_on_part_of_the_face_carries_its_part_of_the_area():
    from ogr_infrablock.core.excavation.frame import axes
    from ogr_infrablock.core.wedges.support import free_faces, support_context, wedge_loads

    project = _manual()
    # the whole roof covered: weight γ·t·A of its exposed face; half of it: half the weight
    whole = _with(project, shotcrete_layers=(ShotcreteLayer(start=(1.5, 3.0), end=(-1.5, 3.0)),))
    half = _with(project, shotcrete_layers=(ShotcreteLayer(start=(0.0, 3.0), end=(-1.5, 3.0)),))
    frame = axes(0.0, 0.0)
    roof = next(s for s in perimeter_shapes(project) if s.number == ROOF)
    weights = []
    for case in (whole, half):
        loads = wedge_loads(support_context(case), roof, frame)
        weights.append(-loads.active[2])
    area = roof.size.exposed_area
    assert abs(weights[0] - 26.0 * 0.1 * area) < 1e-9
    # the roof wedge is symmetric about x = 0 (its joints 45/060 and 45/300 on the sides)
    assert abs(weights[1] - 0.5 * weights[0]) < 1e-9
    # the face is cut into polygons in arc length and z whose joint edges are the traces of the joints
    context = support_context(whole)
    from ogr_coreblock.geometry import block

    faces = free_faces(context, roof.solid, frame, block(roof.solid.normals[None], roof.solid.ds[None],
                                                          roof.solid.layout))
    trace = sum(float(np.linalg.norm(np.roll(f.points, -1, axis=0) - f.points, axis=1)[f.joint].sum()) for f in faces)
    assert abs(trace - sum(roof.size.trace)) < 1e-9


def test_rf20_a_pressure_on_part_of_the_perimeter_pushes_on_the_part_it_covers():
    from ogr_infrablock.core.excavation.frame import axes
    from ogr_infrablock.core.wedges.support import support_context, wedge_loads

    project = _manual()
    frame = axes(0.0, 0.0)
    roof = next(s for s in perimeter_shapes(project) if s.number == ROOF)

    def passive(pressure):
        loads = wedge_loads(support_context(_with(project, pressures=(pressure,))), roof, frame)
        return None if loads is None else loads.passive

    full = passive(Pressure(10.0, start=(1.5, 3.0), end=(-1.5, 3.0)))
    half = passive(Pressure(10.0, start=(0.0, 3.0), end=(-1.5, 3.0)))
    # the roof is flat: p·A upwards, A its exposed area (the theory manual, §2.2.1)
    assert np.allclose(full, -10.0 * roof.size.exposed, atol=1e-9) and full[2] > 0.0
    assert np.allclose(half, 0.5 * full, atol=1e-9)
    # active, the same force goes to the active ones
    loads = wedge_loads(support_context(_with(project, pressures=(Pressure(10.0, True, True),))), roof, frame)
    assert np.allclose(loads.active, full, atol=1e-9) and np.allclose(loads.passive, 0.0)
    # a pressure on the walls only does not touch the roof wedge
    assert passive(Pressure(10.0, start=(-1.5, 3.0), end=(1.5, 3.0))) is None


def test_rf22_a_bolt_shorter_than_the_wedge_or_beside_it_does_nothing():
    project = _manual()
    plain = compute_wedges(project).wedge(ROOF).fs
    short = _with(project, spot_bolts=(_manual_roof_spot(project, length=0.5),))
    roof = compute_wedges(short).wedge(ROOF)
    assert roof.fs == plain and not roof.supported and compute_wedges(short).bolts == ()
    beside = _with(project, spot_bolts=(replace(_manual_roof_spot(project), offset=50.0),))
    assert compute_wedges(beside).wedge(ROOF).fs == plain


def test_decision_12_each_wedge_takes_every_bolt_that_crosses_it_whatever_the_others():
    project = quick_start()
    roof_only = compute_wedges(_with(project, patterns=(_pattern(start=(277.5, 317.0), end=(264.5, 317.0)),)))
    # a second pattern on the walls crosses the lower wedges: the bolts of the roof are not shared out
    both = compute_wedges(_with(project, patterns=(_pattern(start=(277.5, 317.0), end=(264.5, 317.0)),
                                                   _pattern(start=(264.5, 317.0), end=(277.5, 317.0)))))
    assert both.wedge(8).fs == roof_only.wedge(8).fs
    roof_bolts = {(b["position"], b["row"]) for b in roof_only.bolts if b["wedge"] == 8}
    assert roof_bolts == {(b["position"], b["row"]) for b in both.bolts if b["wedge"] == 8 and b["item"] == 0}


def test_rf23_the_truncation_surface_lets_the_bolts_through_and_the_ground_surface_ends_them():
    from ogr_infrablock.core.section.boundaries import Surface

    project = _manual()
    spot = _manual_roof_spot(project)
    free = compute_wedges(_with(project, spot_bolts=(spot,))).wedge(ROOF).fs
    # a truncation surface above the roof that cuts the roof wedge: the bolt goes through it
    truncation = Surface(((-5.0, 3.5), (5.0, 3.5)))
    cut = with_boundaries(project, truncation=truncation)
    bolted = compute_wedges(_with(cut, spot_bolts=(spot,)))
    roof = bolted.wedge(ROOF)
    assert "truncation_surface" in roof.truncated_by and roof.supported and roof.fs > roof.fs_unsupported
    # it leaves the wedge by the face of the cut, 0.5 m above the roof, and is anchored beyond it
    bolt = bolted.bolts[0]
    assert abs(bolt["inside"] - 0.5) < 1e-9 and abs(bolt["anchored"] - 4.5) < 1e-9
    # the ground surface at the same place ends the bolt: no anchorage beyond the wedge, no effect
    ground = with_boundaries(project, ground=truncation)
    ended = compute_wedges(_with(ground, spot_bolts=(spot,)))
    assert "ground_surface" in ended.wedge(ROOF).truncated_by and not ended.wedge(ROOF).supported
    # with the ground higher than where the bolt leaves the wedge, it is anchored up to the ground only
    higher = compute_wedges(_with(with_boundaries(project, ground=Surface(((-5.0, 4.0), (5.0, 4.0)))),
                                  spot_bolts=(spot,)))
    assert abs(higher.bolts[0]["length"] - 1.0) < 1e-9 and higher.bolts[0]["anchored"] < 0.2
    assert free > compute_wedges(project).wedge(ROOF).fs


def test_rf16_the_end_support_acts_on_the_end_wedges_only():
    project = quick_start(end_wedges=True)
    before = _fs(project)
    pressed = _fs(_with(project, end_pressure=EndPressure(True, 50.0)))
    assert pressed[9] > before[9] and pressed[10] > before[10]
    assert all(pressed[n] == before[n] for n in (1, 3, 6, 8))
    layered = _fs(_with(project, end_shotcrete=("shotcrete1",)))
    assert layered[9] > before[9] and layered[10] > before[10]
    # an end pattern on the near end only (the tutorial of intersecting tunnels: «Near End Only»)
    near = compute_wedges(_with(project, end_patterns=(EndPattern(length=6.0, horizontal_spacing=1.0,
                                                                   vertical_spacing=1.0, ends="near",
                                                                   point=(270.0, 310.0)),)))
    assert near.wedge(9).fs > before[9] and near.wedge(10).fs == before[10]
    assert {b["wedge"] for b in near.bolts} == {9} and all(b["source"] == "end_pattern" for b in near.bolts)
    spot = compute_wedges(_with(project, end_spot_bolts=(EndSpotBolt("far", length=6.0, point=(270.0, 310.0)),)))
    assert {b["wedge"] for b in spot.bolts} <= {10}
    # perimeter support never touches an end wedge
    perimeter = _fs(_with(project, pressures=(Pressure(200.0, whole=True),)))
    assert perimeter[9] == before[9] and perimeter[10] == before[10]


def test_rf23_the_ground_plane_of_a_shaft_ends_the_bolts_of_the_roof():
    from ogr_infrablock.core.section.boundaries import EndPlane

    project = quick_start(end_wedges=True, mode="shaft")
    pattern = EndPattern(length=10.0, horizontal_spacing=1.0, vertical_spacing=1.0, ends="near", point=(270.0, 310.0))
    long_bolts = compute_wedges(_with(project, end_patterns=(pattern,)))
    plane = with_boundaries(project, ground_plane=EndPlane(True, 0.5))
    short = compute_wedges(_with(plane, end_patterns=(pattern,)))
    assert any(b["wedge"] == 9 for b in long_bolts.bolts)
    # 0.5 m of rock above the roof face: the bolts end there, and the roof wedge they would cross is cut there too
    assert all(b["length"] <= 0.5 + 1e-9 for b in short.bolts)


def test_rf30_with_water_the_dry_case_carries_the_support_too():
    from ogr_infrablock.core.water.model import WaterPressure

    project = quick_start()
    joints = project.section("joints")
    wet = replace(joints, properties=tuple(replace(p, water=WaterPressure("constant", pressure=20.0))
                                           for p in joints.properties))
    wet_project = project.with_section("joints", wet)
    plain = compute_wedges(_with(wet_project, patterns=(_pattern(),)))
    dry = compute_wedges(_with(project, patterns=(_pattern(),)))
    for number in (3, 6, 8):
        assert plain.wedge(number).fs != dry.wedge(number).fs
        assert plain.wedge(number).fs_unsupported == compute_wedges(wet_project).wedge(number).fs


def test_rf21_the_design_standard_divides_the_bolts_and_the_shotcrete():
    from ogr_coreblock.design import STANDARDS

    project = quick_start()
    supported = _with(project, patterns=(_pattern(),), shotcrete_layers=(ShotcreteLayer(start=START, end=END),))
    plain = _fs(supported)
    options = project.section("analysis")
    standard = STANDARDS["ec7_da1_c2"] if "ec7_da1_c2" in STANDARDS else next(v for k, v in STANDARDS.items()
                                                                               if k != "none")
    designed = supported.with_section("analysis", replace(options, standard=standard))
    assert _fs(designed)[8] < plain[8]


def test_rule_7_every_datum_of_the_support_moves_a_factor_of_safety():
    project = quick_start()
    base = _with(project, patterns=(_pattern(),))
    reference = _fs(base)

    def moves(case) -> bool:
        return any(abs(a - b) > 1e-9 for a, b in zip(_fs(case).values(), reference.values()))

    assert moves(_with(project, patterns=(_pattern(length=3.0),)))
    assert moves(_with(project, patterns=(_pattern(offset=0.7),)))
    assert moves(_with(project, patterns=(_pattern(out_of_plane_angle=20.0),)))
    assert moves(_with(project, patterns=(_pattern(orientation=Orientation("angle_x", angle=100.0)),)))
    assert moves(_with(project, patterns=(_pattern(orientation=Orientation("trend_plunge", 90.0, -30.0)),)))
    assert moves(_with(project, patterns=(_pattern(orientation=Orientation("drilling_point", point=(271.0, 312.0))),)))
    for prop in (BoltProperty(kind=BoltType.GROUTED), BoltProperty(use_efficiency=False),
                 BoltProperty(method=EfficiencyMethod.LINEAR), BoltProperty(use_shear=True)):
        assert moves(_with(project, bolt_properties=(prop,), patterns=(_pattern(),))), prop
    params = list(BoltProperty().parameters)
    params[list(BoltType).index(BoltType.MECHANICAL)] = (50.0, 100.0, 100.0, 0.0, None, 10.0)
    assert moves(_with(project, bolt_properties=(BoltProperty(parameters=tuple(params)),), patterns=(_pattern(),)))
    layer = (ShotcreteLayer(start=START, end=END),)
    with_layer = _fs(_with(project, shotcrete_layers=layer))
    for prop in (ShotcreteProperty(thickness=0.2), ShotcreteProperty(unit_weight=60.0)):
        assert _fs(_with(project, shotcrete_properties=(prop,), shotcrete_layers=layer)) != with_layer
    assert BOLT_TYPES  # the types of OGR-CoreBlock 008


# ------------------------------------------------------------ T6: the field stress (RF-29, RF-30)


def test_rf30_with_the_field_stress_the_support_adds_its_supported_factor_of_safety():
    from _wedge_projects import stress_tutorial

    project = stress_tutorial()
    plain = compute_wedges(project)
    pattern = Pattern(length=4.0, start=(51.0, 51.0), end=(44.0, 56.0))
    supported = compute_wedges(_with(project, patterns=(pattern,)))
    raised = [n for n in (1, 4, 5, 8) if supported.wedge(n).supported]
    assert raised
    for number in raised:
        before, after = plain.wedge(number), supported.wedge(number)
        # the factor of safety with stresses can only rise with passive support (decision 19), and the one
        # without support is the one of spec 008
        assert after.fs_with_stress >= before.fs_with_stress - 1e-12
        assert after.fs_unsupported == before.fs and after.fs >= before.fs - 1e-12
    assert any(supported.wedge(n).fs_with_stress > plain.wedge(n).fs_with_stress + 1e-6 for n in raised)


def test_rf29_the_pressures_as_boundary_conditions_move_the_stresses_only_when_there_are_pressures():
    from _wedge_projects import stress_tutorial

    from ogr_infrablock.core.stress.field import stress_context

    project = stress_tutorial()
    point = [[47.5, 58.5]]
    free = stress_context(project).local(point)
    unticked = project.with_section("stress", replace(project.section("stress"), pressures_as_boundary=False))
    # without pressures, the box moves nothing (rule 7 asks that it moves something with them)
    assert np.array_equal(stress_context(unticked).local(point), free)
    pressed = _with(project, pressures=(Pressure(500.0, whole=True),))
    with_box = stress_context(pressed).local(point)
    without_box = stress_context(pressed.with_section("stress", replace(pressed.section("stress"),
                                                                        pressures_as_boundary=False))).local(point)
    assert np.array_equal(without_box, free) and not np.allclose(with_box, free)
    # pushed outwards, the rock above the roof is compressed vertically
    assert with_box[0, 1, 1] > free[0, 1, 1]
