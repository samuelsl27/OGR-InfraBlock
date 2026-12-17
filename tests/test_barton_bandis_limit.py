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
