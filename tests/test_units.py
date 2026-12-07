# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001, RF-25: the unit system of the project moves the number written, never the value kept.

External reference: the exact definitions of OGR-CoreBlock 012 (NIST SP 811, appendix B):
1 ft = 0.3048 m, so a 5 m radius is 16.4042 ft; 1 lbf/ft³ = 0.1570874638462 kN/m³, so the rock's
27 kN/m³ is 171.880 lbs/ft³; 1 MPa = 1000 kPa, so the default cohesion of 100 kPa is the 0.1 MPa of
the reference program. Tolerance: the exact text with the default decimals (2).
"""

from __future__ import annotations

from _fakes import CALLS, PERIMETER, analyses

from ogr_infrablock.api import units
from ogr_infrablock.api.ops import call
from ogr_infrablock.api.workspace import Workspace


def test_a_value_is_written_in_the_system_of_the_project():
    assert units.write(5.0, "length", "metric_kpa") == "5.00 m"
    assert units.write(5.0, "length", "imperial_psf") == "16.40 ft"
    assert units.write(27.0, "unit_weight", "imperial_psf") == "171.88 lbs/ft³"
    assert units.write(100.0, "stress", "metric_mpa") == "0.10 MPa"
    assert units.label("metric_kpa") == "Metric, stress as kPa"
    assert units.UNIT_KEYS[1] == units.DEFAULT_UNITS == "metric_kpa" and len(units.UNIT_KEYS) == 6


def test_changing_the_system_keeps_every_internal_value_is_undone_and_leaves_results_current():
    with analyses(PERIMETER):
        workspace = Workspace()
        pid = call(workspace, "project_new")["project_id"]
        before = workspace.get(pid).project
        changed = call(workspace, "settings_set", project_id=pid, units="imperial_psf")
        after = workspace.get(pid).project
        assert after.sections == before.sections and after.units == "imperial_psf"
        assert changed["modified"] and changed["out_of_date"] == [] and CALLS == ["perimeter"]
        assert call(workspace, "undo", project_id=pid)["units"] == "metric_kpa"
