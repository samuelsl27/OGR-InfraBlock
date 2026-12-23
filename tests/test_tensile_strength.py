# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 004, RF-35, decision 16 (R01-23): what a joint that opens gives, and what the editor says of it.

On a joint the wedge leaves only its tensile strength acts, σt·A·sin θ with θ the angle between the movement and the
joint (Mohr-Coulomb; d of the power curve): the shear strength, cohesion included, needs contact. Checked here in closed
form on the wedges of the quick-start tutorial of the reference program, whose areas are those of ``_reference.py``.
With the field stress the three joints resist in shear too, and what opens resists nothing (spec 008, RF-13, RF-14)."""

from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
from _gui import program, qapp
from _wedge_projects import quick_start

from ogr_infrablock.core.wedges.compute import compute_wedges


def _with(model: str, parameters: tuple, **stress):
    """The quick-start tutorial with this strength in its three joints."""

    project = quick_start()
    joints = project.section("joints")
    properties = tuple(replace(p, model=model, parameters={**p.parameters, model: parameters})
                       for p in joints.properties)
    project = project.with_section("joints", replace(joints, properties=properties))
    return project.with_section("stress", replace(project.section("stress"), **stress)) if stress else project


def _tension(wedge, strength: float) -> float:
    """Σ σt·A·sin θ (kN) of the joints the wedge leaves: n̂·ŝ > 0, n̂ towards the wedge."""

    total = 0.0
    for joint in wedge.joints:
        dip, direction = math.radians(joint.dip), math.radians(joint.dip_direction)
        upwards = np.array([math.sin(dip) * math.sin(direction), math.sin(dip) * math.cos(direction), math.cos(dip)])
        across = float(upwards @ np.asarray(wedge.direction))  # its size: the wedge may be on either side
        total += strength * joint.area * abs(across) if joint.number not in wedge.sliding_joints else 0.0
    return total


def test_decision16_a_falling_wedge_is_held_by_the_tensile_strength_alone():
    for model, bare, cohesive in (("mohr_coulomb", (0.0, 35.0, 10.0), (50.0, 35.0, 10.0)),
                                  ("power_curve", (0.7, 0.8, 0.0, 10.0), (3.0, 0.8, 50.0, 10.0))):
        roof = compute_wedges(_with(model, bare)).wedge(8)
        assert roof.direction[2] == -1.0 and not roof.sliding_joints
        expected = _tension(roof, 10.0)  # three joints at 60°: 10 kPa · ΣA · cos 60°
        assert abs(expected - 10.0 * sum(j.area for j in roof.joints) * 0.5) < 1e-9
        assert abs(roof.resisting_force - expected) < 1e-9 * expected
        assert abs(roof.fs - expected / roof.weight) < 1e-9
        # neither the cohesion nor the curve adds anything: no joint is in contact
        assert compute_wedges(_with(model, cohesive)).wedge(8).fs == roof.fs


def test_decision16_a_sliding_wedge_has_no_cohesion_on_the_joints_it_leaves():
    wedges = compute_wedges(_with("mohr_coulomb", (4.0, 20.0, 3.0))).wedges
    sliding = [w for w in wedges if w.valid and w.sliding_joints]
    assert {len(w.sliding_joints) for w in sliding} == {1, 2}
    for wedge in sliding:
        shear = 0.0
        for joint in wedge.joints:
            if joint.number in wedge.sliding_joints:
                shear += 4.0 * joint.area + joint.normal_force * math.tan(math.radians(20.0))
            else:
                assert joint.shear_strength == 0.0
        expected = shear + _tension(wedge, 3.0)
        assert abs(wedge.resisting_force - expected) < 1e-9 * expected, wedge.number


def test_decision16_with_the_field_stress_the_joints_the_wedge_leaves_resist_in_shear_too():
    given = dict(use=True, stressed_only=True)
    low, high = (compute_wedges(_with("mohr_coulomb", (c, 35.0, 10.0), **given)).wedge(8) for c in (0.0, 50.0))
    assert low.stress_governs and high.stress_governs and not low.sliding_joints
    assert all(j.shear_strength > 0.0 for j in low.joints)
    assert high.fs > low.fs


def _properties(app):
    window = app.new_project()
    window.resize(1100, 700)
    window.actions_by_key["joint_properties"].trigger()
    qapp().processEvents()
    return window.input_dialog


def test_decision16_the_editor_says_under_the_tensile_strength_what_a_joint_that_opens_gives():
    from ogr_coreblock.strength import StrengthModel
    from ogr_ui.i18n import set_language

    texts = {
        "en": (("a joint that opens only the tensile strength acts, not the cohesion",
                "the part in more tension than this strength resists nothing"),
               ("d also acts as the tensile strength", "not c or the curve",
                "the part in more tension than d resists nothing")),
        "es": (("una junta que se abre solo actúa la resistencia a tracción, no la cohesión",
                "la parte con más tracción que esta resistencia no resiste nada"),
               ("d actúa además como resistencia a tracción", "no c ni la curva",
                "la parte con más tracción que d no resiste nada")),
    }
    for language, (mohr, power) in texts.items():
        with program() as app:
            set_language(language)
            dialog = _properties(app)
            editor, notes = dialog.properties_editor, dialog.tension_notes
            for model, said in ((StrengthModel.MOHR_COULOMB, mohr), (StrengthModel.POWER_CURVE, power),
                                (StrengthModel.BARTON_BANDIS, None)):
                editor.model_combo.setCurrentIndex(editor.model_combo.findData(model))
                qapp().processEvents()
                shown = [note for note in notes.values() if note.isVisible()]
                if said is None:  # Barton-Bandis has no tensile strength
                    assert not shown
                    continue
                box = editor.parameter_boxes(model)[-1]
                assert shown == [notes[model]] and all(text in notes[model].text() for text in said), notes[model].text()
                box.set_internal(25.0)  # typing does not take it away, and it is right under its box
                qapp().processEvents()
                assert notes[model].isVisible() and notes[model].y() >= box.geometry().bottom()
                assert notes[model].height() >= notes[model].heightForWidth(notes[model].width())  # nothing cut
            dialog.reject()
