# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 005, change of 2026-12-17 (decision 13; R01-31 of the Revision 01): the factor of the water pressure of the
design standard multiplies the water of every wedge before its equilibrium, as OGR-CoreBlock 009 (``design_water``)
defines it. It could be written, saved and shown, and it moved no number (rule 7).

Validated against the reference program (rule 1): two variants of the Revision 01 (``data/water_factor_*.ogrib``,
written by this program from them, without results) on the section, the axis (45/0) and the joints (60/030, 60/150,
60/270) of the quick-start tutorial, with a pattern of bolts, shotcrete and an active pressure on the perimeter and a
user standard whose only factor other than 1 is the water pressure, 1.3:

- ``N14`` (``water_factor_constant``), a constant pressure of 4 kPa on every joint and a seismic coefficient of 0.05:
  FS of [3] 10.23998484473202 (12.24 before the change), [6] 1.166211115120206, [8] 2.578327662073595,
  [9] 0.3997118288697974 and [10] 0.609666195982258;
- ``N16`` (``water_factor_elevation``), the water by the elevation 325 m: FS of [3] 0.1134549525704805 (0.146
  before), [6] 0.1098624416735724, [8] 0.2135323722398325, and the required pressure of [1] 0.2490562940046501 MPa
  (0.182 before).
"""

from __future__ import annotations

from pathlib import Path

from _reference import QUICK_START_SECTION, SUPPORT_TUTORIAL_POINTS

from ogr_infrablock.client import Api

DATA = Path(__file__).resolve().parent / "data"
WATER = 13  # the position of the factor of the water pressure (OGR-CoreBlock 009, ``Factor.WATER_PRESSURE``)
REFERENCE_N14 = {3: 10.23998484473202, 6: 1.166211115120206, 8: 2.578327662073595, 9: 0.3997118288697974,
                 10: 0.609666195982258}
REFERENCE_N16 = {3: 0.1134549525704805, 6: 0.1098624416735724, 8: 0.2135323722398325}
REFERENCE_N16_PRESSURE_1 = 249.0562940046501  # kPa


def _factors(water: float = 1.0) -> list[float]:
    factors = [1.0] * 15
    factors[WATER] = water
    return factors


def _case(name: str, factors: list[float] | None) -> dict:
    """The wedges of the case ``name`` of ``data/`` with the user standard of ``factors`` (None: no standard)."""

    api = Api()
    p = api.project_open(path=str(DATA / f"{name}.ogrib"))["project_id"]
    if factors is None:
        api.call("settings_set", project_id=p, design_standard="none")
    else:
        api.call("settings_set", project_id=p, standards=[{"name": "User Defined 1", "factors": factors}],
                 design_standard="User Defined 1")
    return _wedges(api, p)


def _wedges(api: Api, p: str) -> dict:
    return {w["number"]: w for w in api.wedges_get(p)["wedges"]["wedges"] if w["valid"]}


def _n14(factors):
    return _case("water_factor_constant", factors)


def _n16(factors):
    return _case("water_factor_elevation", factors)


def _close(found: dict, reference: dict) -> None:
    for number, fs in reference.items():
        assert abs(found[number]["fs"] - fs) <= 1e-3 * fs, (number, found[number]["fs"], fs)


def test_decision13_a_constant_water_pressure_takes_the_factor_of_the_standard_as_the_reference_program():
    _close(_n14(_factors(1.3)), REFERENCE_N14)


def test_decision13_the_water_by_elevation_takes_it_in_the_factor_of_safety_and_the_required_pressure():
    wedges = _n16(_factors(1.3))
    _close(wedges, REFERENCE_N16)
    pressure = wedges[1]["required_pressure"]
    assert abs(pressure - REFERENCE_N16_PRESSURE_1) <= 1e-3 * REFERENCE_N16_PRESSURE_1, pressure


def test_decision13_without_a_standard_or_with_the_factor_1_nothing_changes():
    without = _n14(None)
    ones = _n14(_factors(1.0))
    assert {n: w["fs"] for n, w in without.items()} == {n: w["fs"] for n, w in ones.items()}
    raised = _n14(_factors(1.3))
    assert raised[3]["fs"] < without[3]["fs"]
    # the water force of each joint shown is the characteristic one (the factor acts in the equilibrium)
    assert [j["water_force"] for j in raised[3]["joints"]] == [j["water_force"] for j in without[3]["joints"]]


def test_rule7_every_factor_the_program_uses_moves_a_result():
    """R01-31, RF-3: each factor of a standard of the user, moved alone, changes the factor of safety or the required
    pressure of a model that uses it: one with water, a seismic force, a joint of Mohr-Coulomb (cohesion, friction and
    waviness), one of the power curve, bolts with their shear and shotcrete. The four the program never uses say so
    here: the favourable permanent actions (OGR-CoreBlock 009 takes the whole weight as unfavourable, decision of its
    spec) and the variable actions, favourable and unfavourable (the program has no variable loads)."""

    start, end = SUPPORT_TUTORIAL_POINTS

    def result(factors):
        api = Api()
        p = api.project_new()["project_id"]
        api.section_set(p, vertices=[list(v) for v in QUICK_START_SECTION])
        water = {"type": "constant", "pressure": 4.0}
        properties = [{"key": "p1", "name": "a", "model": "mohr_coulomb", "parameters": {"mohr_coulomb": [10.0, 35.0, 50.0]},
                       "waviness": 5.0, "water": water},
                      {"key": "p2", "name": "b", "model": "power_curve", "parameters": {"power_curve": [2.0, 0.8, 0.0, 20.0]},
                       "waviness": 5.0, "water": water}]
        api.input_data_set(p, excavation={"trend": 45.0, "seismic": {"on": True, "coefficient": 0.1}},
                           joints={"properties": properties,
                                   "joints": [{"dip": 60.0, "dip_direction": d, "property": key}
                                              for d, key in ((30.0, "p1"), (150.0, "p2"), (270.0, "p1"))]})
        bolts = api.call("support_get", project_id=p)["support"]["bolt_properties"]
        api.call("support_properties_set", project_id=p, bolt_properties=[{**bolts[0], "use_shear": True}])
        api.call("support_add", project_id=p, kind="patterns", item={"length": 5.0, "start": list(start), "end": list(end)})
        api.call("support_add", project_id=p, kind="shotcrete_layers", item={"start": list(start), "end": list(end)})
        api.call("settings_set", project_id=p, standards=[{"name": "Mine", "factors": factors}], design_standard="Mine",
                 design_fs=1.5)
        return [(w["number"], w["fs"], w["required_pressure"]) for w in _wedges(api, p).values()]

    unused = {1, 2, 3}
    base = result([1.0] * 15)
    moved = set()
    for k in range(15):
        factors = [1.0] * 15
        factors[k] = 0.5 if k == 3 else 1.3  # the favourable variable action is 0 in Eurocode 7: a lower one
        if result(factors) != base:
            moved.add(k)
    assert moved == set(range(15)) - unused, sorted(moved)
