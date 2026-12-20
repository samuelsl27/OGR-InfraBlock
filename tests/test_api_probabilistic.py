# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 012, RF-1 to RF-8, RF-10, RF-13 to RF-27: the probabilistic analysis through the API, without a window, on the
tutorial of the probabilistic analysis of the reference program (``_wedge_projects.probabilistic_tutorial``) built by
operations. Every edit is one named step that undoes; a refused one leaves the project as it was."""

from __future__ import annotations

import csv
import math
from functools import lru_cache
from pathlib import Path

from _reference import QUICK_START_SECTION

from ogr_infrablock.api.ops import OPERATIONS, call
from ogr_infrablock.api.workspace import ApiError, Workspace
from ogr_infrablock.core.messages import FieldError

NAMES = ("probabilistic_get", "probabilistic_set", "probability_view", "probabilistic_values", "probabilistic_scatter",
         "probabilistic_nearest", "probabilistic_sample", "probabilistic_model", "probabilistic_export")
NORMAL = {"kind": "normal", "std": 5.0, "relative_minimum": 15.0, "relative_maximum": 15.0}


def _tutorial(samples: int = 24):
    workspace = Workspace()
    pid = call(workspace, "project_new")["project_id"]
    call(workspace, "section_set", project_id=pid, vertices=[list(v) for v in QUICK_START_SECTION])
    call(workspace, "joints_set", project_id=pid,
         joints=[{"dip": 45.0, "dip_direction": d, "property": "p1", "dispersion": s}
                 for d, s in ((180.0, 7.0), (60.0, 7.0), (300.0, 10.0))],
         properties=[{"key": "p1", "name": "Joint Property 1", "parameters": {"mohr_coulomb": [100.0, 35.0, 0.0]},
                      "distributions": {"friction_angle": NORMAL}}],
         statistics={"method": "fisher", "fisher_option": "std"})
    call(workspace, "probabilistic_set", project_id=pid, type="probabilistic", samples=samples)
    return workspace, pid


@lru_cache(maxsize=1)
def _computed():
    workspace, pid = _tutorial()
    call(workspace, "compute", project_id=pid, workers=1)
    return workspace, pid


def _refused(call_, code: str, path: str | None = None):
    try:
        call_()
    except (FieldError, ApiError) as error:
        assert error.said.code == code, error.said.code
        if path is not None:
            assert error.path == path, error.path
        return error
    raise AssertionError(f"not refused: {code}")


def test_the_operations_are_in_the_table():
    for name in NAMES:
        assert name in OPERATIONS, name


def test_rf1_rf2_rf4_rf5_the_settings_and_the_variables_in_one_step_each():
    workspace, pid = _tutorial()
    got = call(workspace, "probabilistic_get", project_id=pid)
    assert got["type"] == "probabilistic" and got["state"] == "missing" and got["problem"] is None
    assert got["probabilistic"]["samples"] == 24 and got["probabilistic"]["seed"] == {"random": False, "value": 10116}
    assert [v["name"] for v in got["variables"]] == ["J1", "J2", "J3", "property:p1:friction_angle"]
    history = call(workspace, "history", project_id=pid)["steps"]
    assert history[-1] == "Probabilistic settings"
    done = call(workspace, "probabilistic_set", project_id=pid, method="monte_carlo", random_seed=True, seed=7,
                all_combinations=False, location_scaling=False)
    assert done["probabilistic"]["probabilistic"]["method"] == "monte_carlo"
    assert done["probabilistic"]["probabilistic"]["seed"] == {"random": True, "value": 7}
    call(workspace, "undo", project_id=pid)
    assert call(workspace, "probabilistic_get", project_id=pid)["probabilistic"]["method"] == "latin_hypercube"
    call(workspace, "probabilistic_set", project_id=pid, type="deterministic")
    assert call(workspace, "probabilistic_get", project_id=pid)["type"] == "deterministic"
    _refused(lambda: call(workspace, "probabilistic_set", project_id=pid, type="random"), "field.choice", "type")
    _refused(lambda: call(workspace, "probabilistic_set", project_id=pid, samples=0), "probabilistic.whole",
             "probabilistic.samples")


def test_rf6_rf8_variables_of_what_does_not_act_or_beyond_the_range_are_refused_by_their_path():
    workspace, pid = _tutorial()
    steps = len(call(workspace, "history", project_id=pid)["steps"])
    _refused(lambda: call(workspace, "probabilistic_set", project_id=pid, stress={"sigma1": NORMAL}),
             "distribution.not_acting", "probabilistic.variables.stress.sigma1")
    _refused(lambda: call(workspace, "probabilistic_set", project_id=pid,
                          bolts={"bolt1": {"bond_strength": NORMAL}}),
             "distribution.not_acting", "probabilistic.variables.bolts.bolt1.bond_strength")
    _refused(lambda: call(workspace, "probabilistic_set", project_id=pid, bolts={"nobolt": {"tensile_capacity": NORMAL}}),
             "distribution.not_acting")
    wide = {"kind": "normal", "std": 50.0, "relative_minimum": 150.0, "relative_maximum": 150.0}
    _refused(lambda: call(workspace, "probabilistic_set", project_id=pid, bolts={"bolt1": {"tensile_capacity": wide}}),
             "distribution.range", "probabilistic.variables.bolts.bolt1.tensile_capacity")
    assert len(call(workspace, "history", project_id=pid)["steps"]) == steps  # nothing changed
    call(workspace, "probabilistic_set", project_id=pid, bolts={"bolt1": {"tensile_capacity": NORMAL}})
    assert call(workspace, "probabilistic_get", project_id=pid)["probabilistic"]["variables"]["bolts"] == {
        "bolt1": {"tensile_capacity": NORMAL}}
    # a distribution of a joint beyond the range of its datum, through joints_set (RF-8)
    _refused(lambda: call(workspace, "joints_set", project_id=pid, properties=[
        {"key": "p1", "name": "Joint Property 1", "parameters": {"mohr_coulomb": [100.0, 10.0, 0.0]},
         "distributions": {"friction_angle": NORMAL}}]),
        "distribution.range", "joints.properties[0].distributions.friction_angle")


def test_rf9_compute_is_not_automatic_for_the_probabilistic_and_its_summary_has_no_samples():
    workspace, pid = _tutorial(samples=3)
    summary = call(workspace, "project_summary", project_id=pid)
    assert summary["results"]["wedges"]["state"] == "current"  # the workspace computes the quick ones
    assert summary["results"]["probabilistic"]["state"] == "missing" and "probabilistic" in summary["out_of_date"]
    _refused(lambda: call(workspace, "probability_view", project_id=pid), "probabilistic.no_result")
    done = call(workspace, "compute", project_id=pid, workers=1)
    entry = done["results"]["probabilistic"]
    assert entry["state"] == "current" and entry["summary"] == {"samples": 3, "seed": 10116,
                                                                 "method": "latin_hypercube"}
    assert "data" not in entry
    call(workspace, "probabilistic_set", project_id=pid, type="deterministic")
    _refused(lambda: call(workspace, "probability_view", project_id=pid), "probabilistic.deterministic")


def test_rf10_rf14_rf16_the_probability_view_through_the_api():
    workspace, pid = _computed()
    view = call(workspace, "probability_view", project_id=pid, datum="pressure", percentile=95.0)
    assert view["samples"] == 24 and view["seed"] == 10116 and len(view["segments"]) == 17
    crown = view["segments"][8]
    assert crown["valid"] == 24 and crown["failed"] == 24 and crown["probability_of_failure"] == 1.0
    assert crown["value"] > 0.0 and 0 <= crown["sample"] < 24
    assert view["ends"]["near"]["probability_of_failure"] == 0.0
    _refused(lambda: call(workspace, "probability_view", project_id=pid, datum="volume"), "field.choice", "datum")


def test_rf20_rf21_rf22_values_histogram_fit_input_distribution_and_scatter():
    workspace, pid = _computed()
    data = call(workspace, "probabilistic_values", project_id=pid, datum="pressure", segments=[9], bins=10, fit=True)
    assert len(data["values"]) == 24 and sum(data["counts"]) == 24 and data["fit"]["kind"] in (
        "normal", "uniform", "triangular", "beta", "exponential", "lognormal", "gamma")
    assert data["statistics"]["finite_count"] == 24 and len(data["cumulative"]["values"]) == 24
    phi = call(workspace, "probabilistic_values", project_id=pid, column="property:p1:friction_angle", bins=6,
               input_distribution=True)
    assert len(phi["curve"]) == 6 and phi["fit"] is None and all(20.0 <= v <= 50.0 for v in phi["values"])
    fisher = call(workspace, "probabilistic_values", project_id=pid, column="J1.dip", input_distribution=True)
    assert fisher["curve"] == []  # decision 29: a Fisher orientation has no input distribution of its dip
    scatter = call(workspace, "probabilistic_scatter", project_id=pid, x="property:p1:friction_angle", y="fs",
                   segments=[2])
    assert len(scatter["x"]) == len(scatter["y"]) == len(scatter["failed"]) and not math.isnan(scatter["beta"])
    _refused(lambda: call(workspace, "probabilistic_values", project_id=pid, datum="fs"), "probabilistic.location")


def test_rf18_rf19_the_nearest_sample_its_wedges_and_its_deterministic_model():
    workspace, pid = _computed()
    data = call(workspace, "probabilistic_values", project_id=pid, datum="pressure", segments=[9])
    target = max(data["values"])
    sample = call(workspace, "probabilistic_nearest", project_id=pid, value=target, datum="pressure",
                  segments=[9])["sample"]
    assert data["values"][sample] == target
    picked = call(workspace, "probabilistic_sample", project_id=pid, sample=sample)
    roof = next(w for w in picked["wedges"]["wedges"] if w["number"] == 8)
    assert math.isclose(roof["required_pressure"], target) and picked["combination"] == [1, 2, 3]
    assert set(picked["inputs"]) == {"J1.dip", "J1.dip_direction", "J2.dip", "J2.dip_direction", "J3.dip",
                                     "J3.dip_direction", "property:p1:friction_angle"}
    _refused(lambda: call(workspace, "probabilistic_sample", project_id=pid, sample=24), "probabilistic.no_sample")
    model = call(workspace, "probabilistic_model", project_id=pid, sample=sample)
    assert model["project_id"] != pid and model["analyses"]["probabilistic"] is False
    joints = call(workspace, "joints_get", project_id=model["project_id"])["joints"]
    assert joints["joints"][0]["dip"] == picked["inputs"]["J1.dip"] and joints["joints"][0]["dispersion"] is None
    wedges = call(workspace, "wedges_get", project_id=model["project_id"])["wedges"]["wedges"]
    assert math.isclose(next(w for w in wedges if w["number"] == 8)["required_pressure"], target)
    call(workspace, "project_close", project_id=model["project_id"], discard=True)


def test_decision46_the_wedges_of_a_sample_on_a_segment_are_those_placed_on_it():
    """RF-4 of the change of 2026-12-18: with «location dependent scaling», the wedges of a sample picked on a segment
    have each scaled wedge at the position that gives the datum there; the data of the segment are theirs."""

    workspace, pid = _tutorial(samples=2)
    props = call(workspace, "joints_get", project_id=pid)["joints"]["properties"]
    props[0]["continuity"] = {"type": "persistence", "value": 6.0}
    call(workspace, "joints_set", project_id=pid, properties=props)
    call(workspace, "compute", project_id=pid, workers=1)
    # segment 15, one the roof wedge of the deterministic analysis does not rest on (14 until decision 31 of spec 010
    # made that wedge the largest, which rests on 9 to 14)
    plain = call(workspace, "probabilistic_sample", project_id=pid, sample=0)
    placed = call(workspace, "probabilistic_sample", project_id=pid, sample=0, segment=15)
    assert plain["segment"] is None and placed["segment"] == 15
    roof = {w["number"]: w for w in plain["wedges"]["wedges"]}[8]
    shown = {w["number"]: w for w in placed["wedges"]["wedges"]}[8]
    assert roof["scale_factor"] < 1.0 and 15 not in roof["segments"] and 15 in shown["segments"]
    # decision 46 (14): the wedges shown give the datum of the segment, the least favourable of its positions
    pressure = call(workspace, "probabilistic_values", project_id=pid, datum="pressure", segments=[15])["values"][0]
    assert math.isclose(placed["wedges"]["segments"][14]["required_pressure"], pressure)
    weight = call(workspace, "probabilistic_values", project_id=pid, datum="weight", segments=[15])["values"][0]
    heaviest = call(workspace, "probabilistic_sample", project_id=pid, sample=0, segment=15, datum="weight")
    assert math.isclose(heaviest["wedges"]["segments"][14]["weight"], weight)
    _refused(lambda: call(workspace, "probabilistic_sample", project_id=pid, sample=0, segment=15, datum="volume"),
             "field.choice", "datum")
    _refused(lambda: call(workspace, "probabilistic_sample", project_id=pid, sample=0, segment=18),
             "probabilistic.no_segment", "segment")
    # unticked, the segment shows the wedges of the deterministic analysis, as the calculation counted them
    call(workspace, "probabilistic_set", project_id=pid, location_scaling=False)
    call(workspace, "compute", project_id=pid, workers=1)
    again = call(workspace, "probabilistic_sample", project_id=pid, sample=0, segment=14)
    assert again["wedges"] == call(workspace, "probabilistic_sample", project_id=pid, sample=0)["wedges"]


def test_rf24_the_samples_and_the_view_exported_to_csv_in_the_units_of_the_project():
    from _gui import folder

    workspace, pid = _computed()
    with folder() as where:
        done = call(workspace, "probabilistic_export", project_id=pid, path=str(Path(where) / "samples.csv"))
        assert done["rows"] == 24
        with open(Path(where) / "samples.csv", encoding="utf-8") as handle:
            rows = list(csv.reader(handle))
        assert rows[0][:2] == ["sample", "J1.dip"] and "segment 9 pressure (kPa)" in rows[0]
        assert len(rows) == 25 and rows[1][0] == "1"
        call(workspace, "probabilistic_export", project_id=pid, path=str(Path(where) / "view.csv"), what="view",
             datum="pressure", percentile=100.0)
        with open(Path(where) / "view.csv", encoding="utf-8") as handle:
            view = list(csv.reader(handle))
        assert view[0][-1] == "pressure at 100.0 (kPa)" and len(view) == 1 + 17 + 2 and view[-1][0] == "far"


def test_rf4_importing_sets_brings_their_fisher_k_and_the_table_turns_to_k():
    """Decision 8: with «fisher», each set imported takes the K of Fisher of its poles (OGR-CoreBlock 011,
    ``set_statistics``) and the deviations already there become their K, (81/σ)² (Butler 1992)."""

    from _joint_files import archive, data_text, folder, views_text, write

    workspace, pid = _tutorial()
    rows = [["40.0", "250.0", "1"], ["42.0", "252.0", "1"], ["41.0", "249.0", "1"], ["70.0", "10.0", "2"],
            ["71.0", "12.0", "2"], ["69.0", "11.0", "2"]]
    with folder() as where:
        path = write(where, "survey.zzz", archive([
            ("a", data_text(rows, columns=("Dip", "Dip Direction", "Set"))),
            ("b", views_text(sets=((1, "Bedding"), (2, "Joint set B"))))]))
        read = call(workspace, "joints_import_read", path=str(path))
        call(workspace, "joints_import", project_id=pid, path=str(path), kinds=["sets"], fisher=True)
    joints = call(workspace, "joints_get", project_id=pid)["joints"]
    assert joints["statistics"] == {"method": "fisher", "fisher_option": "k"}
    assert [j["dispersion"] for j in joints["joints"][3:]] == [s["k"] for s in read["sets"]]
    assert math.isclose(joints["joints"][0]["dispersion"], (81.0 / 7.0) ** 2)
    assert all(s["k"] > 0 for s in read["sets"])


def test_decision47_appending_with_k_to_a_table_of_dip_and_dip_direction_says_what_stops_acting():
    """Spec 012, decision 47 (4): the table goes to Fisher with K, the distributions of dip and dip direction of the
    joints already there are kept, and the answer says they stop acting; without a K imported, nothing changes."""

    from _joint_files import archive, data_text, folder, views_text, write

    workspace, pid = _tutorial()
    call(workspace, "joints_set", project_id=pid, statistics={"method": "dip_dip_direction", "fisher_option": "std"},
         joints=[{"dip": 45.0, "dip_direction": d, "property": "p1", "dip_stats": NORMAL} for d in (180.0, 60.0, 300.0)])
    rows = [["40.0", "250.0", "1"], ["42.0", "252.0", "1"], ["41.0", "249.0", "1"], ["20.0", "100.0", ""]]
    with folder() as where:
        path = write(where, "survey.zzz", archive([
            ("a", data_text(rows, columns=("Dip", "Dip Direction", "Set"))), ("b", views_text(sets=((1, "Bedding"),)))]))
        planes = call(workspace, "joints_import", project_id=pid, path=str(path), kinds=["planes"], fisher=True)
        assert planes["notes"] == []
        assert call(workspace, "joints_get", project_id=pid)["joints"]["statistics"]["method"] == "dip_dip_direction"
        done = call(workspace, "joints_import", project_id=pid, path=str(path), kinds=["sets"], fisher=True)
    assert [n["code"] for n in done["notes"]] == ["import.fisher_stops"]
    joints = call(workspace, "joints_get", project_id=pid)["joints"]
    assert joints["statistics"] == {"method": "fisher", "fisher_option": "k"}
    assert joints["joints"][0]["dip_stats"]["kind"] == "normal", "kept, though it does not act"
    assert joints["joints"][-1]["dispersion"] > 0.0


def test_spec014_rf16_the_samples_and_the_view_to_a_spreadsheet_with_the_rows_of_the_csv():
    from _gui import folder
    from _xlsx_reader import read

    workspace, pid = _computed()
    with folder() as where:
        for what in ("samples", "view"):
            call(workspace, "probabilistic_export", project_id=pid, path=str(Path(where) / f"{what}.csv"), what=what)
            done = call(workspace, "probabilistic_export", project_id=pid, path=str(Path(where) / f"{what}.xlsx"),
                        what=what)
            with open(Path(where) / f"{what}.csv", encoding="utf-8") as handle:
                rows = list(csv.reader(handle))
            (name, sheet), = read(Path(where) / f"{what}.xlsx").items()
            assert name == ("Samples" if what == "samples" else "Probability View")
            assert done["rows"] == len(rows) - 1 and sheet["rows"][0] == rows[0]
            for text_row, sheet_row in zip(rows[1:], sheet["rows"][1:]):
                for text, value in zip(text_row, sheet_row + [None] * len(text_row)):
                    assert (value is None and text == "") or (value == float(text) if isinstance(value, float)
                                                              else value == text), (text, value)
