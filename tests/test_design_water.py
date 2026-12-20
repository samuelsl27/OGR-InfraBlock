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

Change of 2026-12-20 (decision 16; R01-31 completed): the same values of ``N14`` through the sweep of orientations, the
probabilistic analysis and the automation; the field stress, a factor below 1 and a drained boundary by an exact
equivalence (the factor γw with the water u is the factor 1 with γw·u); and the results kept before the change, out of
date when the factor of the water is not 1 (``WATER_DESIGN`` in the fingerprint).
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


# ------------------------------------------------------------ R01-31 completed (decision 16 of spec 005, 2026-12-20)
# Every analysis computes its wedges with ``compute_wedges``, and so with the design water; these tests check it end to
# end against the reference values of ``N14`` (rule 1), so that a path of its own (a faster probabilistic, say) cannot
# drop the factor without a test turning red.

BEFORE_N14 = {9: 0.43793706535318, 10: 0.6564502383813365}  # the factor of the water left at 1 (before 2026-12-17)
#: the probabilistic with the pressure of the water of J1 almost fixed: each sample is the deterministic model
ALMOST_FIXED = {"kind": "normal", "std": 1e-6, "relative_minimum": 3e-6, "relative_maximum": 3e-6}


def _n14_workspace(water: float = 1.3):
    from ogr_infrablock.api.ops import call
    from ogr_infrablock.api.workspace import Workspace

    workspace = Workspace()
    pid = call(workspace, "project_open", path=str(DATA / "water_factor_constant.ogrib"))["project_id"]
    call(workspace, "settings_set", project_id=pid, standards=[{"name": "User Defined 1", "factors": _factors(water)}],
         design_standard="User Defined 1")
    return workspace, pid


def _near(value: float, reference: float, tolerance: float = 1e-3) -> bool:
    return abs(value - reference) <= tolerance * abs(reference)


def test_decision16_the_sweep_of_orientations_takes_the_factor_as_the_reference_program():
    from ogr_infrablock.api.ops import call

    found = {}
    for water in (1.3, 1.0):
        workspace, pid = _n14_workspace(water)
        call(workspace, "orientation_set", project_id=pid, trend={"minimum": 0.0, "maximum": 90.0, "intervals": 2},
             plunge={"minimum": 0.0, "maximum": 20.0, "intervals": 2})
        call(workspace, "orientation_compute", project_id=pid, workers=1)
        plot = call(workspace, "orientation_plot", project_id=pid, datum="min_fs")
        assert plot["current"] == {"trend": 45.0, "plunge": 0.0}
        i, j = plot["trends"].index(45.0), plot["plunges"].index(0.0)
        values = plot["values"]
        # the grid is (trend, plunge) or (plunge, trend): the value of the axis of the model either way
        found[water] = values[i][j] if len(values) == len(plot["trends"]) else values[j][i]
    # the least factor of safety on the axis of the model: the end wedge [9]
    assert _near(found[1.3], REFERENCE_N14[9]), found
    assert _near(found[1.0], BEFORE_N14[9]) and not _near(found[1.0], REFERENCE_N14[9]), found


def test_decision16_each_sample_of_the_probabilistic_takes_the_factor_as_the_reference_program():
    from _reference import QUICK_START_SECTION as SECTION

    from ogr_infrablock.api.ops import call

    workspace, pid = _n14_workspace()
    properties = call(workspace, "joints_get", project_id=pid)["joints"]["properties"]
    properties[0] = {**properties[0], "distributions": {"water_pressure": ALMOST_FIXED}}
    call(workspace, "joints_set", project_id=pid, properties=properties)
    call(workspace, "probabilistic_set", project_id=pid, type="probabilistic", samples=6)
    call(workspace, "compute", project_id=pid, workers=1)
    ends = sorted(min(call(workspace, "probabilistic_values", project_id=pid, datum="fs", end=end)["values"])
                  for end in ("near", "far"))
    highest = sorted(max(call(workspace, "probabilistic_values", project_id=pid, datum="fs", end=end)["values"])
                     for end in ("near", "far"))
    for low, high, reference in zip(ends, highest, sorted((REFERENCE_N14[9], REFERENCE_N14[10]))):
        assert _near(low, reference) and _near(high, reference), (low, high, reference)
    perimeter = call(workspace, "probabilistic_values", project_id=pid, datum="fs",
                     segments=list(range(1, len(SECTION) + 1)))["values"]
    least = min(REFERENCE_N14[n] for n in (3, 6, 8))
    assert all(_near(v, least) for v in perimeter), (perimeter, least)


def test_decision16_the_automation_takes_the_factor_as_the_reference_program():
    import shutil
    import tempfile

    from _xlsx_reader import read as read_xlsx

    from ogr_infrablock.api.ops import call
    from ogr_infrablock.core.report import xlsx

    workspace, pid = _n14_workspace()
    folder = Path(tempfile.mkdtemp(prefix="ogr-infrablock-design-water-"))
    try:
        sheet = folder / "cases.xlsx"
        call(workspace, "automation_template", project_id=pid, keys=["excavation.trend"], path=str(sheet))
        rows = read_xlsx(sheet)["Cases"]["rows"] + [["Axis 45", 45.0]]
        sheet.write_bytes(xlsx.workbook([("Cases", rows)]))
        done = call(workspace, "automation_run", project_id=pid, sheet=str(sheet), fields=["fs"])
        assert not done["errors"] and done["computed"] == 2, done
        rows = read_xlsx(Path(done["output"]))["Cases"]["rows"]
        header, case = rows[0], next(r for r in rows if r[0] == "Axis 45")
        for number, fs in REFERENCE_N14.items():
            column = next(i for i, text in enumerate(header) if f"[{number}] — Factor of Safety" in str(text))
            assert _near(case[column], fs), (number, case[column], fs)
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def _stressed_with_water(water, factor: float, water_unit_weight: float | None = None):
    """The tutorial of field stress (its field used) with ``water`` on its property, the user standard whose factor of
    the water is ``factor`` and, if given, that unit weight of the water (kN/m³)."""

    from dataclasses import replace

    from _wedge_projects import stress_tutorial
    from ogr_coreblock.design import DesignStandard

    project = stress_tutorial()
    joints = project.section("joints")
    project = project.with_section("joints", replace(joints, properties=tuple(replace(p, water=water)
                                                                            for p in joints.properties)))
    if water_unit_weight is not None:
        project = project.with_section("excavation", replace(project.section("excavation"),
                                                             water_unit_weight=water_unit_weight))
    standard = DesignStandard("Mine", tuple(_factors(factor)))
    return project.with_section("analysis", replace(project.section("analysis"), standard=standard,
                                                    standards=(standard,)))


def _results(project) -> dict:
    from ogr_infrablock.core.project.compute import compute

    return {w["number"]: w for w in compute(project, keys=("wedges",))["wedges"].data["wedges"] if w["valid"]}


def _same(a: dict, b: dict) -> None:
    """The same wedges with the same results to 1e-9, but for the water force of each joint shown."""

    assert a.keys() == b.keys(), (a.keys(), b.keys())
    for number in a:
        for key in ("fs", "required_pressure", "fs_with_stress", "fs_without_stress", "resisting_force",
                    "driving_force"):
            x, y = a[number][key], b[number][key]
            if x is None or y is None:
                assert x is y, (number, key, x, y)
            elif x != y:  # infinite ones are equal
                assert abs(x - y) <= 1e-9 * max(1.0, abs(x), abs(y)), (number, key, x, y)
        for key in ("mode", "stress_governs", "water_raises_fs", "sliding_joints"):
            assert a[number][key] == b[number][key], (number, key, a[number][key], b[number][key])
        for j, k in zip(a[number]["joints"], b[number]["joints"]):
            for key in ("normal_force", "shear_strength"):
                assert abs(j[key] - k[key]) <= 1e-9 * max(1.0, abs(j[key])), (number, key, j[key], k[key])


def test_decision16_with_the_field_stress_the_factor_is_the_water_times_it_also_below_1_and_on_a_drained_boundary():
    """With a constant water the force on each joint is u·A·n (spec 007), so the results with the factor γw and the
    pressure u are those with the factor 1 and the pressure γw·u; with the water by elevation, the pressure is
    γ·(h − y) (and the drained boundary scales it by d/D), so γw and γ go together. Exact, whatever the code of the
    factor does; with the field stress governing in some wedges (spec 008)."""

    from ogr_infrablock.core.water.model import WaterPressure

    pressure = 5.0  # kPa
    for factor in (1.3, 0.7):
        designed = _results(_stressed_with_water(WaterPressure("constant", pressure=pressure), factor))
        same = _results(_stressed_with_water(WaterPressure("constant", pressure=factor * pressure), 1.0))
        _same(designed, same)
        assert any(w["stress_governs"] for w in designed.values())
        # the water force of each joint shown is the characteristic one
        for number, wedge in designed.items():
            for j, k in zip(wedge["joints"], same[number]["joints"]):
                assert abs(j["water_force"] * factor - k["water_force"]) <= 1e-9 * abs(k["water_force"])
        # and the factor moves the factors of safety the field stress gives (rule 7)
        plain = _results(_stressed_with_water(WaterPressure("constant", pressure=pressure), 1.0))
        moved = [n for n, w in designed.items() if w["stress_governs"] and abs(w["fs"] - plain[n]["fs"]) > 1e-6]
        assert moved, factor
    # the water by elevation with a drained boundary (zero pressure on the boundary of the opening)
    drained = WaterPressure("elevation", elevation=62.0, zero_on_boundary=True)
    gamma = 9.81
    designed = _results(_stressed_with_water(drained, 1.3, water_unit_weight=gamma))
    _same(designed, _results(_stressed_with_water(drained, 1.0, water_unit_weight=1.3 * gamma)))
    assert designed != _results(_stressed_with_water(drained, 1.0, water_unit_weight=gamma))


def _fingerprint_before(key: str, project) -> str:
    """The fingerprint of the result ``key`` as the program stamped it before 2026-12-20: the analysis part without the
    revision of the design water."""

    from ogr_infrablock.core.excavation.model import AnalysisPart
    from ogr_infrablock.core.project.compute import result_fingerprint

    def before(self, value):
        return {"mode": value.mode, "end_wedges": value.end_wedges, "design_fs": value.design_fs,
                "factors": list(value.standard.factors)}

    saved = AnalysisPart.fingerprint_data
    try:
        AnalysisPart.fingerprint_data = before
        return result_fingerprint(key, project)
    finally:
        AnalysisPart.fingerprint_data = saved


def test_decision16_rf4_results_kept_before_with_a_factor_of_the_water_other_than_1_are_out_of_date():
    from dataclasses import replace

    from ogr_coreblock.design import STANDARDS

    import ogr_infrablock.core.orientation.analysis  # noqa: F401  (registers the sweep)
    import ogr_infrablock.core.probabilistic.analysis  # noqa: F401  (registers the probabilistic analysis)
    from ogr_infrablock.core.excavation.model import ANALYSIS, WATER_DESIGN
    from ogr_infrablock.core.project.compute import compute, result_fingerprint
    from ogr_infrablock.core.project.document import Document, State
    from ogr_infrablock.core.water.model import WaterPressure
    from ogr_infrablock.core.wedges.analysis import KEY

    project = _stressed_with_water(WaterPressure("constant", pressure=5.0), 1.3)
    assert ANALYSIS.fingerprint_data(project.section("analysis"))["water_design"] == WATER_DESIGN
    result = compute(project, (KEY,))[KEY]
    assert Document(project, results={KEY: result}).state_of(KEY) is State.CURRENT
    # the same result as a file of before the change keeps it: another fingerprint, so out of date
    kept = Document(project, results={KEY: type(result)(_fingerprint_before(KEY, project), result.program,
                                                         result.ogr_coreblock, result.data)})
    assert kept.state_of(KEY) is State.STALE
    # the probabilistic analysis and the sweep of orientations read it too
    for key in ("probabilistic", "orientation"):
        assert result_fingerprint(key, project) != _fingerprint_before(key, project), key
    # without a standard, with a predefined one (all with the factor of the water 1) or with the factor 1: as before
    options = project.section("analysis")
    for standard in (*STANDARDS.values(), replace(options.standard, factors=tuple(_factors(1.0)))):
        same = project.with_section("analysis", replace(options, standard=standard,
                                                        standards=() if standard.predefined else (standard,)))
        assert "water_design" not in ANALYSIS.fingerprint_data(same.section("analysis")), standard.name
        for key in (KEY, "probabilistic", "orientation"):
            assert result_fingerprint(key, same) == _fingerprint_before(key, same), (standard.name, key)
