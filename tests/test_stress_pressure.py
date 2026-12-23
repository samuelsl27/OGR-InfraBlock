# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 008, change of 2026-12-21 (decision 28; R01-22 of the Revision 01): with «Report only the stressed factor of
safety» the required support pressure is the larger of that without the field stress (decision 9) and that which
brings the stressed factor of safety to the design one, with its same forces; a factor of safety below the design one
never shows a required pressure of 0 (RF-2 of the change).

Validated against the reference program (rule 1): it computes the pressure with the field stress the same way (a
uniform pressure normal to the exposed face, as passive support) but leaves the weight and the water out of the
stressed equilibrium (the Revision 01 found it: its factors of safety come out of this program without them). Two
variants of the Revision 01 (``data/stress_pressure_*.ogrib``, written by this program from them, without results), on
the section, axis (45/0) and joints (60/030, 60/150, 60/270) of the quick-start tutorial with a constant field
(σ1 2 MPa vertical, σ2 1.5, σ3 1 MPa towards the East) and the box ticked:

- ``stress_pressure_water``, a constant water pressure on the joints: required pressure of [1] 0.1731921084181831,
  [3] 0.4545646539373064, [6] 0.3939994381067779 and [8] 0.224391345809751 MPa;
- ``stress_pressure_bolts``, no water and a pattern of bolts: [1] 0.1731921084181831, [3] 0.4315217055042151,
  [6] 0.3702044442206281 and [8] 0.2018130129354015 MPa.

With the rock weightless and the joints dry, as the reference computes them, this program gives them within 1.1e-3 (the
precision of its factors of safety); the tolerance is 5e-3.
"""

from __future__ import annotations

import math
from dataclasses import replace
from pathlib import Path

import numpy as np
from _fakes import UNIT_KEYS

from ogr_infrablock.core.project import fileformat
from ogr_infrablock.core.water.model import WaterPressure
from ogr_infrablock.core.wedges.compute import compute_wedges
from ogr_infrablock.core.wedges.stress import stressed_equilibrium

DATA = Path(__file__).resolve().parent / "data"
#: the required pressure (kPa) of the reference with the box ticked, its weight and water left out
REFERENCE = {"stress_pressure_water": {1: 173.1921084181831, 3: 454.5646539373064, 6: 393.9994381067779,
                                       8: 224.391345809751},
             "stress_pressure_bolts": {1: 173.1921084181831, 3: 431.5217055042151, 6: 370.2044442206281,
                                       8: 201.8130129354015}}
CASES = tuple(REFERENCE)


def _project(name: str, **stress):
    project = fileformat.from_bytes((DATA / f"{name}.ogrib").read_bytes(), UNIT_KEYS).project
    if stress:
        project = project.with_section("stress", replace(project.section("stress"), **stress))
    return project


def _weightless(project):
    """What the reference leaves out of the stressed equilibrium: the weight of the wedge and the water."""

    excavation = project.section("excavation")
    project = project.with_section("excavation", replace(excavation, rock_unit_weight=1e-9))
    joints = project.section("joints")
    dry = tuple(replace(p, water=WaterPressure()) for p in joints.properties)
    return project.with_section("joints", replace(joints, properties=dry))


def _perimeter(result) -> dict:
    return {w.number: w for w in result.wedges if w.kind == "perimeter" and w.valid}


# ------------------------------------------------------------ the pressure with the field stress (T1, decision 3)


def _manual_roof():
    """The roof wedge of the example of the theory manual (§9) with its tensor imposed: FS 0.46."""

    from test_wedges_stress import MANUAL_TENSOR, _manual, _roof

    from ogr_infrablock.core.excavation.calculation import equilibrium_arguments
    from ogr_infrablock.core.excavation.frame import axes
    from ogr_infrablock.core.joints.calculation import design_wedge_joints, wedge_joints
    from ogr_infrablock.core.stress.sampling import joint_samples

    project = _manual()
    shape = _roof(project)
    samples = joint_samples(shape.size.joint_polygons, shape.size.polygon_joint, 50)
    design, joints = design_wedge_joints(project), wedge_joints(project)
    load = equilibrium_arguments(project.section("analysis"), project.section("excavation"), axes(0.0, 0.0),
                                 shape.size.volume)

    def run(passive=None, exposed=None, design_fs=None):
        return stressed_equilibrium(
            shape.pyramid.normals[None], shape.size.joint_area[None], [samples],
            [np.broadcast_to(MANUAL_TENSOR, (samples.count, 3, 3))], joints.model, design.params, design.waviness,
            design.strength_factor, np.array([load["weight"]]), np.zeros((1, 3)), passive=passive, exposed=exposed,
            design_fs=design_fs)

    return run, np.asarray(shape.size.exposed, dtype=float)


def test_decision28_the_pressure_with_the_stress_brings_the_stressed_factor_of_safety_to_the_design_one():
    run, exposed = _manual_roof()
    assert run().required_pressure is None  # not asked: nothing new
    for design_fs in (1.0, 1.5):
        found = run(exposed=exposed[None], design_fs=np.array([design_fs]))
        assert abs(found.fs[0] - 0.46) < 0.005 and found.required_pressure.shape == (1,)
        pressure = float(found.required_pressure[0])
        assert pressure > 0.0
        # the full equilibrium with that pressure as passive support: the design factor of safety, and not a bit less
        held = run(passive=-pressure * exposed[None])
        assert abs(held.fs[0] - design_fs) < 1e-9 * design_fs, (design_fs, held.fs[0])
        assert run(passive=-(1.0 - 1e-6) * pressure * exposed[None]).fs[0] < design_fs
    # the factor of safety already reaches it: none
    assert run(exposed=exposed[None], design_fs=np.array([0.3])).required_pressure[0] == 0.0
    # a face whose pressure does not oppose the movement: no pressure reaches it (as OGR-CoreBlock, NaN)
    assert math.isnan(run(exposed=-exposed[None], design_fs=np.array([1.0])).required_pressure[0])


def test_decision28_with_bolts_the_pressure_with_the_stress_adds_to_them():
    run, exposed = _manual_roof()

    def bolts(direction):  # a force against the movement, as a pattern of bolts gives it
        return -150.0 * np.nan_to_num(direction)

    found = run(passive=bolts, exposed=exposed[None], design_fs=np.array([1.2]))
    pressure = float(found.required_pressure[0])
    alone = float(run(exposed=exposed[None], design_fs=np.array([1.2])).required_pressure[0])
    assert 0.0 < pressure < alone

    def both(direction):
        return bolts(direction) - pressure * exposed[None]

    assert abs(run(passive=both).fs[0] - 1.2) < 1e-9


def test_decision28_where_the_falling_factor_of_safety_governs_the_lines_are_those_before_it_governs():
    """A sliding wedge of the tutorial of field stress without stresses nor strength, and a passive force square to its
    direction of sliding: it holds only against falling, so the falling factor of safety governs; the pressure that
    brings it to the design one still comes from the two rising lines (the supported one on A·ŝ, not on |A|)."""

    from _wedge_projects import stress_tutorial
    from ogr_coreblock.mechanics import FsDefinition

    from ogr_infrablock.core.excavation.calculation import equilibrium_arguments
    from ogr_infrablock.core.excavation.frame import axes
    from ogr_infrablock.core.joints.calculation import design_wedge_joints, wedge_joints
    from ogr_infrablock.core.stress.sampling import joint_samples
    from ogr_infrablock.core.wedges.compute import _perimeter_shapes

    project = stress_tutorial()
    excavation = project.section("excavation")
    frame = axes(excavation.trend, excavation.plunge)
    joints, design = wedge_joints(project), design_wedge_joints(project)
    shapes, _, _ = _perimeter_shapes(np.asarray(project.section("section").vertices, dtype=float), frame,
                                     joints.normals, joints.numbers)
    shape = next(s for s in shapes if s.number == 4)  # lower right: it slides on J1
    samples = joint_samples(shape.size.joint_polygons, shape.size.polygon_joint, 50)
    weight = equilibrium_arguments(project.section("analysis"), excavation, frame, shape.size.volume)["weight"]
    exposed = np.asarray(shape.size.exposed, dtype=float)[None]

    def run(passive=None, **asked):
        return stressed_equilibrium(shape.pyramid.normals[None], shape.size.joint_area[None], [samples],
                                    [np.zeros((samples.count, 3, 3))], joints.model, design.params, design.waviness,
                                    design.strength_factor, np.array([weight]), np.zeros((1, 3)), passive=passive,
                                    **asked)

    free = run()
    slide = np.asarray(free.direction[0], dtype=float)
    down = np.asarray(free.force[0], dtype=float) / np.linalg.norm(free.force[0])
    square = down - (down @ slide) * slide  # against falling, nothing along the sliding
    force = -0.4 * weight * square / np.linalg.norm(square)
    found = run(passive=force[None], exposed=exposed, design_fs=np.array([1.0]))
    assert found.governing[0] == int(FsDefinition.FALLING) and 0.0 < found.fs[0] < 1.0
    pressure = float(found.required_pressure[0])
    assert abs(run(passive=force[None] - pressure * exposed).fs[0] - 1.0) < 1e-9
    assert run(passive=force[None] - (1.0 - 1e-6) * pressure * exposed).fs[0] < 1.0


# ------------------------------------------------------------ the pressure given (T2, decisions 1, 2 and 5)


def test_decision28_rf1_ticked_the_pressure_with_the_stress_is_that_of_the_reference_program_on_the_same_inputs():
    for name in CASES:
        wedges = _perimeter(compute_wedges(_weightless(_project(name))))
        for number, expected in REFERENCE[name].items():
            found = wedges[number].required_pressure
            assert abs(found - expected) <= 5e-3 * expected, (name, number, found, expected)


def test_decision28_rf1_rf2_ticked_the_larger_of_the_two_and_the_factor_of_safety_given_reaches_the_design_one():
    for name in CASES:
        only = _perimeter(compute_wedges(_project(name)))
        default = _perimeter(compute_wedges(_project(name, stressed_only=False)))
        stressed_governs = []
        for number, wedge in only.items():
            without = default[number].required_pressure
            assert wedge.required_pressure >= without, (name, number)
            if wedge.fs < 1.0:
                assert wedge.required_pressure > 0.0, (name, number, wedge.fs)
            if wedge.required_pressure > without * (1.0 + 1e-9):
                stressed_governs.append(number)
                # that pressure as a passive support on the whole perimeter (not a boundary of the field): the stressed
                # factor of safety given is the design one
                held = _perimeter(compute_wedges(_with_pressure(_project(name), wedge.required_pressure)))
                assert abs(held[number].fs - 1.0) < 1e-6, (name, number, held[number].fs)
        # the wedges that are stable without the stress and fail with them need a pressure (they had none)
        assert 1 in stressed_governs and default[1].required_pressure == 0.0 and only[1].fs < 1.0, name
    assert 3 in stressed_governs  # with the bolts, [3] holds without the stress (FS 2.38) and not with them (0.56)


def _with_pressure(project, magnitude: float):
    from ogr_infrablock.core.support.model import Pressure

    support = project.section("support")
    project = project.with_section("support", replace(support, pressures=support.pressures + (
        Pressure(magnitude, active=False, whole=True),)))
    return project.with_section("stress", replace(project.section("stress"), pressures_as_boundary=False))


def test_decision28_rf2_unticked_the_pressure_is_that_without_the_stress_as_before():
    from _wedge_projects import stress_tutorial

    for project in [_project(name, stressed_only=False) for name in CASES] + [stress_tutorial()]:
        plain = {w.number: w for w in compute_wedges(replace_use(project, False)).wedges if w.valid}
        for wedge in compute_wedges(project).wedges:
            if wedge.valid:
                assert wedge.required_pressure == plain[wedge.number].required_pressure, wedge.number
                if wedge.fs < 1.0:
                    assert wedge.required_pressure > 0.0, wedge.number


def replace_use(project, use: bool):
    return project.with_section("stress", replace(project.section("stress"), use=use))


def test_decision28_rf2_the_tutorial_of_field_stress_ticked():
    from _wedge_projects import stress_tutorial

    for wedge in compute_wedges(stress_tutorial(stressed_only=True)).wedges:
        if wedge.valid and wedge.fs < 1.0:
            assert wedge.required_pressure > 0.0 or math.isnan(wedge.required_pressure), wedge.number


def test_decision28_the_notes_say_which_pressure_is_given():
    from ogr_infrablock.i18n import words

    only = compute_wedges(_project("stress_pressure_water"))
    codes = {note.code: note for note in only.notes}
    assert "stress.pressure" not in codes and "stress.pressure_only" in codes
    stressed = codes["stress.pressure_stressed"]
    assert stressed.fields["wedges"] == "1, 3, 6, 8", stressed.fields
    default = compute_wedges(_project("stress_pressure_water", stressed_only=False))
    codes = [note.code for note in default.notes]
    assert "stress.pressure" in codes and "stress.pressure_only" not in codes and "stress.pressure_stressed" not in codes
    # the tutorial of field stress ticked: its two wedges below 1, lower right [4] (0.729, governed by the stresses also
    # unticked) and lower left [5] (0.744), take the pressure with the stress (119 and 108 kPa, against 10 and 0.2 kPa
    # without); the roof [8] (1.166) keeps that without them (24 kPa)
    from _wedge_projects import stress_tutorial

    tutorial = compute_wedges(stress_tutorial(stressed_only=True))
    said = {n.code: n for n in tutorial.notes}
    assert "stress.pressure_only" in said and said["stress.pressure_stressed"].fields["wedges"] == "4, 5"
    unticked = compute_wedges(stress_tutorial())
    assert tutorial.wedge(8).required_pressure == unticked.wedge(8).required_pressure > 0.0
    assert tutorial.wedge(4).required_pressure > 10.0 * unticked.wedge(4).required_pressure
    spanish = words("es")
    for code in ("stress.pressure_only", "stress.pressure_stressed"):
        template = next(n for n in only.notes if n.code == code).template
        assert spanish(template) != template, code


# ------------------------------------------------------------ the results kept before (T3, decision 6)


def _fingerprint_before(key: str, project) -> str:
    """The fingerprint of the result ``key`` as the program stamped it before 2026-12-21: the stress part without the
    revision of the pressure with «only stressed»."""

    from ogr_infrablock.core.project.compute import result_fingerprint
    from ogr_infrablock.core.stress.model import OPENED_JOINTS, StressPart

    def before(self, value):  # with the revision of decision 29, which is not the one looked at here
        return {**value.acting(), **({"opened": OPENED_JOINTS} if value.use else {})}

    saved = StressPart.fingerprint_data
    try:
        StressPart.fingerprint_data = before
        return result_fingerprint(key, project)
    finally:
        StressPart.fingerprint_data = saved


def test_decision28_rf3_results_kept_before_with_only_the_stressed_factor_of_safety_are_out_of_date():
    import ogr_infrablock.core.orientation.analysis  # noqa: F401  (registers the sweep)
    import ogr_infrablock.core.probabilistic.analysis  # noqa: F401  (registers the probabilistic analysis)
    from ogr_infrablock.core.project.compute import compute, result_fingerprint
    from ogr_infrablock.core.project.document import Document, State
    from ogr_infrablock.core.stress.model import STRESS, STRESSED_PRESSURE
    from ogr_infrablock.core.wedges.analysis import KEY

    project = _project("stress_pressure_water")
    assert STRESS.fingerprint_data(project.section("stress"))["pressure"] == STRESSED_PRESSURE
    result = compute(project, (KEY,))[KEY]
    assert Document(project, results={KEY: result}).state_of(KEY) is State.CURRENT
    kept = Document(project, results={KEY: type(result)(_fingerprint_before(KEY, project), result.program,
                                                         result.ogr_coreblock, result.data)})
    assert kept.state_of(KEY) is State.STALE
    for key in ("probabilistic", "orientation"):
        assert result_fingerprint(key, project) != _fingerprint_before(key, project), key
    # unticked, or the stress not used: the fingerprint of before
    for same in (_project("stress_pressure_water", stressed_only=False),
                 _project("stress_pressure_water", use=False)):
        assert "pressure" not in STRESS.fingerprint_data(same.section("stress"))
        for key in (KEY, "probabilistic", "orientation"):
            assert result_fingerprint(key, same) == _fingerprint_before(key, same), key


# ------------------------------------------------------------ the API says what the box does (T4, decision 7)


def test_decision28_rf4_the_catalogue_of_the_api_says_what_only_stressed_does():
    from ogr_infrablock.api.catalog import PARAMETERS

    text = PARAMETERS["stressed_only"]
    assert "factor of safety with the field stress" in text and "required pressure" in text
    assert "support (faster)" not in text
