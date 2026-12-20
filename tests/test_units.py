# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001, RF-25: the unit system of the project moves the number written, never the value kept.

External reference: the exact definitions of OGR-CoreBlock 012 (NIST SP 811, appendix B):
1 ft = 0.3048 m, so a 5 m radius is 16.4042 ft; 1 lbf/ft³ = 0.1570874638462 kN/m³, so the rock's
27 kN/m³ is 171.880 lbs/ft³; 1 MPa = 1000 kPa, so the default cohesion of 100 kPa is the 0.1 MPa of
the reference program. Tolerance: the exact text with the decimals of each unit (decision 54).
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
    assert units.write(100.0, "stress", "metric_mpa") == "0.10000 MPa"  # decision 54: five decimals in MPa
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


# ------------------------------------------------------------ decision 54 (Revisión 01, R01-05): decimals by unit

#: decision 54: the decimals of each system where they are not those of the core (force, weight, force per length,
#: stress, unit weight); every other quantity, and every quantity of the kPa and psf systems, keeps the core's
_MORE = {
    "metric_mpa": {"force": 5, "weight": 5, "force_per_length": 5, "stress": 5, "unit_weight": 5},
    "metric_tonnes": {"force": 3, "weight": 3, "force_per_length": 3, "stress": 3, "unit_weight": 3},
    "imperial_tons": {"force": 3, "weight": 3, "force_per_length": 4, "stress": 4, "unit_weight": 5},
    "imperial_ksf": {"force": 3, "weight": 3, "force_per_length": 4, "stress": 4, "unit_weight": 5},
}


def test_decision54_each_system_has_the_decimals_of_its_units():
    from ogr_coreblock.units import DEFAULT_DECIMALS, Quantity
    from ogr_coreblock.units.systems import QUANTITIES

    for key in units.UNIT_KEYS:
        chosen = units.decimals_of(key)
        for quantity in Quantity:
            name = QUANTITIES[quantity].key
            expected = _MORE.get(key, {}).get(name, DEFAULT_DECIMALS.of(quantity))
            assert chosen.of(quantity) == expected, (key, name, chosen.of(quantity), expected)
    assert units.decimals_of("metric_kpa") == DEFAULT_DECIMALS


def test_decision54_a_unit_never_shows_less_than_the_internal_one_with_its_decimals():
    # the rule: 10^-d of the unit of the user is no more than 10^-d0 of the internal unit (0.01 kPa, 0.01 kN…),
    # with the exact factors of the core (NIST SP 811)
    from ogr_coreblock.units import DEFAULT_DECIMALS, Quantity, to_internal

    for key in units.UNIT_KEYS:
        chosen = units.decimals_of(key)
        for quantity in Quantity:
            step = float(to_internal(10.0 ** -chosen.of(quantity), quantity, units.system(key)))
            assert step <= 10.0 ** -DEFAULT_DECIMALS.of(quantity) * (1 + 1e-9) or \
                chosen.of(quantity) == DEFAULT_DECIMALS.of(quantity), (key, quantity)
            assert chosen.of(quantity) >= DEFAULT_DECIMALS.of(quantity)


def test_decision54_the_pressures_of_the_quick_start_tutorial_read_with_three_figures_in_mpa():
    # rule 1: the required pressures the reference publishes for the quick-start tutorial (its sheet of results)
    from _reference import QUICK_START_WEDGES

    kpa = {n: QUICK_START_WEDGES[n]["pressure"] * 1000.0 for n in (6, 8, 9, 10)}
    assert [units.write(kpa[n], "stress", "metric_mpa") for n in (8, 9, 10, 6)] == \
        ["0.03182 MPa", "0.00498 MPa", "0.00547 MPa", "0.02595 MPa"]
    # in kPa, nothing changes
    assert [units.write(kpa[n], "stress", "metric_kpa") for n in (8, 9, 10, 6)] == \
        ["31.82 kPa", "4.98 kPa", "5.47 kPa", "25.95 kPa"]
    # the weight of the roof wedge and the unit weight of the rock: 1.0569913 MN and 0.027 MN/m³
    weight = QUICK_START_WEDGES[8]["weight"] * 1000.0
    assert units.write(weight, "weight", "metric_mpa") == "1.05699 MN"
    assert units.write(27.0, "unit_weight", "metric_mpa") == "0.02700 MN/m³"
    assert units.write(weight, "weight", "metric_kpa") == "1056.99 kN"
    # the number of a CSV cell, the same
    assert units.number(kpa[9], "stress", "metric_mpa") == "0.00498"


def test_decision54_tonnes_have_the_three_decimals_of_the_reference_and_imperial_four_in_stress():
    # the reference writes «1.469 tonnes/m2», «10.721 tonnes», «2.600 t/m3» (the cavern example)
    assert units.write(14.4, "stress", "metric_tonnes").startswith("1.468 ")
    assert units.write(26.0 * 9.80665 / 10.0, "unit_weight", "metric_tonnes") == "2.600 tonnes/m³"
    assert units.write(12.7, "stress", "imperial_tons") == "0.1326 tons/ft²"
    assert units.write(12.7, "stress", "imperial_ksf") == "0.2652 ksf"
    assert units.write(12.7, "stress", "imperial_psf") == "265.25 psf"


def test_decision54_a_true_zero_has_the_decimals_of_its_unit_and_a_false_one_three_figures():
    assert units.write(0.0, "stress", "metric_mpa") == "0.00000 MPa"
    assert units.write(-0.0, "stress", "metric_mpa") == "0.00000 MPa"
    assert units.write(0.0, "stress", "metric_kpa") == "0.00 kPa"
    # 1 Pa: not zero, three significant figures (C-012, RF-15)
    assert units.write(0.001, "stress", "metric_mpa") == "0.00000100 MPa"
    # decimals given are still the ones used
    assert units.write(31.82, "stress", "metric_mpa", 2) == "0.03 MPa"
