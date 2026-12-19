# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 005, change of 2026-12-17 (decision 12; R01-17 of the Revision 01): the angle of Barton-Bandis,
JRC·log₁₀(JCS/σn) + φr, is limited to 70° (Barton and Choubey 1977; Hoek 2007, ch. 4) whenever it goes beyond, not
only from 90° on, and the data of a wedge say on which of its joints the limit cut.

Validated against the reference program (rule 1): two variants of the Revision 01 on the section, the axis (45/0)
and the joints (60/030, 60/150, 60/270) of the quick-start tutorial, every joint of Barton-Bandis:

- ``V02`` (JRC 16, JCS 150 MPa, φr 32°): wedges [3] and [10] with FS 4.79638980755539 and 4.796389807555017 (13.76
  and 12.81 before the change); [6] and [9], whose angle is beyond 90°, 1.586256827714519 and 1.586256827714521;
- ``W32`` (JRC 10, JCS 200 MPa, φr 30°): wedge [9] 1.586256827714521 (1.658 before), [3], [6] and [10]
  4.139263612944518, 1.584089186177765 and 4.088622527597279 (the limit does not act on them).

Decision 15 (2026-12-19, R01-17 completed): the limit with the field stress (spec 008), triangle by triangle, checked
against a closed form (a hydrostatic tensor) and in the tutorial of field stress with the rough joints of ``V02``.
"""

from __future__ import annotations

import numpy as np
from _reference import QUICK_START_SECTION
from ogr_coreblock.strength import StrengthModel, shear_strength

from ogr_infrablock.client import Api
from ogr_infrablock.core.joints.calculation import BARTON_BANDIS_MAX_ANGLE

V02 = {"barton_bandis": [16.0, 150000.0, 32.0]}
W32 = {"barton_bandis": [10.0, 200000.0, 30.0]}
REFERENCE_V02 = {3: 4.79638980755539, 6: 1.586256827714519, 9: 1.586256827714521, 10: 4.796389807555017}
REFERENCE_W32 = {3: 4.139263612944518, 6: 1.584089186177765, 9: 1.586256827714521, 10: 4.088622527597279}


def _wedges(parameters) -> dict:
    api = Api()
    p = api.project_new()["project_id"]
    api.section_set(p, vertices=[list(v) for v in QUICK_START_SECTION])
    properties = [{"key": key, "name": key, "model": "barton_bandis", "parameters": parameters}
                  for key in ("p1", "p2")]
    api.input_data_set(p, excavation={"trend": 45.0},
                       joints={"properties": properties,
                               "joints": [{"dip": 60.0, "dip_direction": d, "property": key}
                                          for d, key in ((30.0, "p1"), (150.0, "p2"), (270.0, "p2"))]})
    return {w["number"]: w for w in api.wedges_get(p)["wedges"]["wedges"] if w["valid"]}


def _close(found: dict, reference: dict) -> None:
    for number, fs in reference.items():
        assert abs(found[number]["fs"] - fs) <= 1e-4 * fs, (number, found[number]["fs"], fs)


def test_decision12_a_rough_joint_at_a_low_stress_is_limited_to_70_degrees_as_the_reference_program():
    wedges = _wedges(V02)
    _close(wedges, REFERENCE_V02)
    # the resisting force of a wedge limited on its two faces is ΣN·tan 70°
    for number in (3, 10):
        joints = wedges[number]["joints"]
        assert wedges[number]["angle_limited"]
        for joint in joints:
            if joint["number"] in wedges[number]["angle_limited"] and joint["normal_force"] > 0.0:
                assert abs(joint["shear_strength"]) <= joint["normal_force"] * np.tan(np.radians(70.0)) * (1 + 1e-9)


def test_decision12_with_less_rough_joints_only_the_wedges_beyond_70_degrees_change():
    wedges = _wedges(W32)
    _close(wedges, REFERENCE_W32)
    assert wedges[9]["angle_limited"] == [1]
    assert all(not wedges[n]["angle_limited"] for n in (3, 6, 10))


def test_decision12_the_strength_is_continuous_and_never_decreases_from_no_stress_to_jcs():
    # the property of the change: with the limit at every angle beyond 70°, no jump at 90° (57 σn at 89°, 2.7 σn at
    # 91° without it)
    jcs = 150000.0
    sigma = np.geomspace(1e-3, jcs, 20001)
    n = len(sigma)
    tau = shear_strength(np.full(n, int(StrengthModel.BARTON_BANDIS)), np.tile([16.0, jcs, 32.0, 0.0], (n, 1)),
                         np.zeros(n), sigma, max_angle=BARTON_BANDIS_MAX_ANGLE).tau
    assert np.all(np.diff(tau) >= -1e-9 * tau[1:])
    assert np.all(tau <= sigma * np.tan(np.radians(70.0)) * (1 + 1e-12))
    ratio = tau / sigma
    assert np.max(np.abs(np.diff(ratio))) < 0.01


def test_decision12_a_wedge_with_no_joint_beyond_70_degrees_says_nothing():
    wedges = _wedges({"barton_bandis": [5.0, 20000.0, 30.0]})
    assert wedges and all(w["angle_limited"] == [] for w in wedges.values())


def test_decision12_the_panel_the_table_of_the_wedges_and_the_editor_say_the_limit():
    from _gui import program, qapp
    from ogr_ui.i18n import set_language

    with program() as app:
        window = app.new_project()
        window.resize(1366, 768)
        window.show()
        window.run("section_set", vertices=[list(v) for v in QUICK_START_SECTION], compute=False)
        window.run("excavation_set", trend=45.0, compute=False)
        window.run("joints_set", compute=False,
                   properties=[{"key": "p1", "name": "rough", "model": "barton_bandis", "parameters": V02}],
                   joints=[{"dip": 60.0, "dip_direction": d, "property": "p1"} for d in (30.0, 150.0, 270.0)])
        window.recompute()
        qapp().processEvents()
        texts = [window.wedges_panel.list.item(i).text() for i in range(window.wedges_panel.list.count())]
        assert any("Barton-Bandis angle limited to 70° on J1, J3" in t for t in texts), texts
        window.actions_by_key["wedge_info"].trigger()
        table = window.wedge_info_window.table
        labels = [table.verticalHeaderItem(r).text() for r in range(table.rowCount())]
        row = labels.index("Barton-Bandis Angle")
        cells = [table.item(row, c).text() for c in range(table.columnCount())]
        assert "Limited to 70° on J1, J3" in cells and "—" in cells
        window.wedge_info_window.close()
        set_language("es")
        window.refresh()
        texts = [window.wedges_panel.list.item(i).text() for i in range(window.wedges_panel.list.count())]
        assert any("Ángulo de Barton-Bandis limitado a 70° en J1, J3" in t for t in texts), texts
        set_language("en")
        window.actions_by_key["input_data"].trigger()
        qapp().processEvents()
        assert window.input_dialog.properties_editor.max_angle() == BARTON_BANDIS_MAX_ANGLE
        window.input_dialog.close()


# ------------------------------------------------------------ decision 15: the limit with the field stress (spec 008)

ROUGH = (16.0, 150000.0, 32.0)  # JRC, JCS (kPa), φr (degrees): V02


def _rough(project):
    """``project`` with its first property of Barton-Bandis with the rough joints of ``V02``."""

    from dataclasses import replace

    joints = project.section("joints")
    first = joints.properties[0]
    rough = replace(first, model="barton_bandis", parameters={**dict(first.parameters), "barton_bandis": ROUGH})
    return project.with_section("joints", replace(joints, properties=(rough,) + tuple(joints.properties[1:])))


def _hydrostatic(pressure):
    """The roof wedge of the example of field stress of the theory manual (spec 008) with rough joints of Barton-Bandis
    and the hydrostatic tensor p·I (kPa) on its three faces: its joint areas, the cosines (3,) between its direction of
    sliding and each joint plane (J = S·A·cos θ, OGR-CoreBlock 006) and ``stressed_equilibrium``."""

    from _reference import MANUAL_STRESS_JOINTS, MANUAL_STRESS_SECTION
    from _wedge_projects import joint_property, project_with

    from ogr_infrablock.core.excavation.calculation import equilibrium_arguments
    from ogr_infrablock.core.excavation.frame import axes
    from ogr_infrablock.core.joints.calculation import design_wedge_joints, wedge_joints
    from ogr_infrablock.core.stress.sampling import joint_samples
    from ogr_infrablock.core.wedges.compute import _perimeter_shapes
    from ogr_infrablock.core.wedges.stress import stressed_equilibrium

    project = _rough(project_with(MANUAL_STRESS_SECTION, [(d, dd, "p1") for d, dd in MANUAL_STRESS_JOINTS],
                                  properties=(joint_property("p1", 0.0, 30.0),), trend=0.0))
    frame = axes(0.0, 0.0)
    joints = wedge_joints(project)
    section = np.asarray(project.section("section").vertices, dtype=float)
    shapes, _, _ = _perimeter_shapes(section, frame, joints.normals, joints.numbers)
    shape = max(shapes, key=lambda s: s.size.volume if s.pyramid.code == 7 else -1.0)
    samples = joint_samples(shape.size.joint_polygons, shape.size.polygon_joint, 50)
    design = design_wedge_joints(project)
    load = equilibrium_arguments(project.section("analysis"), project.section("excavation"), frame, shape.size.volume)
    tensor = np.broadcast_to(pressure * np.eye(3), (samples.count, 3, 3))
    result = stressed_equilibrium(shape.pyramid.normals[None], shape.size.joint_area[None], [samples], [tensor],
                                  joints.model, design.params, design.waviness, design.strength_factor,
                                  np.array([load["weight"]]), np.zeros((1, 3)))
    normals = np.asarray(shape.pyramid.normals, dtype=float)
    normals = normals / np.linalg.norm(normals, axis=1, keepdims=True)
    sine = normals @ np.asarray(result.direction[0], dtype=float)
    return np.asarray(shape.size.joint_area, dtype=float), np.sqrt(1.0 - sine ** 2), result


def test_decision15_with_the_field_stress_each_triangle_is_limited_to_70_degrees_closed_form():
    # a hydrostatic tensor p·I gives σn = p on every triangle of every joint, so the strength of each joint is
    # S = p·A·tan(min(φr + JRC·log₁₀(JCS/p), 70°)) (Barton and Choubey 1977; Hoek 2007, ch. 4), and its shear resistance
    # J = S·cos θ, θ between the direction of sliding and the joint plane (OGR-CoreBlock 006)
    jrc, jcs, residual = ROUGH
    for pressure, limited in ((200.0, True), (2000.0, False)):
        raw = residual + jrc * np.log10(jcs / pressure)  # 78.0° and 62.0°
        assert (raw > 70.0) == limited and abs(raw - (78.0 if limited else 62.0)) < 0.05
        area, cos, result = _hydrostatic(pressure)
        assert bool(result.valid[0]) and np.isfinite(result.fs[0])
        assert np.allclose(result.normal_force[0], pressure * area, rtol=1e-12)
        expected = pressure * area * np.tan(np.radians(min(raw, 70.0))) * cos
        assert np.allclose(result.shear_resistance[0], expected, rtol=1e-9, atol=1e-9), (pressure, expected)
        assert np.any(expected > 1.0)  # it slides: some joint resists
        assert list(result.angle_limited[0]) == [limited] * 3
    # the limit moves the number: with 78.0° the joints would resist tan 78.0° / tan 70° = 1.71 times as much
    area, cos, result = _hydrostatic(200.0)
    unlimited = 200.0 * area * np.tan(np.radians(residual + jrc * np.log10(jcs / 200.0))) * cos
    assert result.shear_resistance[0].sum() < 0.6 * unlimited.sum()


def test_decision15_a_wedge_governed_by_the_field_stress_says_the_joints_of_that_calculation():
    from _wedge_projects import stress_tutorial

    from ogr_infrablock.core.project.compute import compute

    def marks(**changes):
        wedges = [w for w in compute(_rough(stress_tutorial(**changes)))["wedges"].data["wedges"] if w["valid"]]
        for wedge in wedges:
            # τ ≤ σn·tan 70° on every triangle, so the strength of each joint is at most N·tan 70° (without the limit,
            # J1 of [4] with the field stress only would resist 3.64 N)
            for joint in wedge["joints"]:
                assert joint["shear_strength"] <= joint["normal_force"] * np.tan(np.radians(70.0)) * (1 + 1e-9) + 1e-9
        return {w["number"]: (w["stress_governs"], w["angle_limited"]) for w in wedges}

    without, larger, only = marks(use=False), marks(), marks(stressed_only=True)
    # without field stress: σn from the equilibrium of the wedge
    assert without[4] == (False, [1]) and without[8] == (False, []) and without[5] == (False, [2, 3])
    # with it, where it governs, the joints whose angle was limited on some triangle of the field stress
    assert larger[4] == (True, [1, 2]) and larger[8] == (True, [1, 3])
    assert larger[5] == without[5]  # it does not govern: the marks of the calculation without it
    assert only[5] == (True, [1, 2]) and only[1] == (True, [1, 2, 3])
    # no field stress on the end wedges (spec 008, RF-17): their marks do not change
    assert larger[9] == without[9] == only[9] and larger[10] == without[10] == only[10]
