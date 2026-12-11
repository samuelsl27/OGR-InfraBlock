# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 012, RF-2 to RF-8, RF-26: the distribution of a datum, the part ``probabilistic``, the distributions of the
joints and their properties, and the format 12."""

from __future__ import annotations

import math

from ogr_infrablock.core.messages import FieldError
from ogr_infrablock.core.probabilistic.model import (
    PROBABILISTIC,
    Dist,
    Probabilistic,
    check_dist,
    read_dist,
    write_dist,
)


def _refused(call, code: str, path: str | None = None) -> FieldError:
    try:
        call()
    except FieldError as error:
        assert error.said.code == code, error.said.code
        if path is not None:
            assert error.path == path, error.path
        return error
    raise AssertionError(f"not refused: expected {code}")


# ------------------------------------------------------------ a distribution


def test_rf8_a_distribution_is_read_written_and_its_mean_is_the_datum():
    data = {"kind": "normal", "std": 5.0, "relative_minimum": 15.0, "relative_maximum": 15.0}
    dist = read_dist(data, "d")
    assert dist == Dist("normal", 5.0, 15.0, 15.0) and write_dist(dist) == data
    assert dist.params(35.0) == (35.0, 5.0, 15.0, 15.0) and dist.limits(35.0) == (20.0, 50.0)
    assert not dist.fixed and Dist().fixed and Dist("normal", 5.0, 0.0, 0.0).fixed
    assert Dist("normal", 5.0, 0.0, 0.0).limits(35.0) == (35.0, 35.0)
    _refused(lambda: read_dist({**data, "kind": "weibull"}, "d"), "field.choice", "d.kind")
    _refused(lambda: read_dist({**data, "std": -1.0}, "d"), "field.at_least", "d.std")
    _refused(lambda: read_dist({**data, "relative_maximum": math.nan}, "d"), "field.not_finite",
             "d.relative_maximum")
    _refused(lambda: read_dist({"kind": "normal"}, "d"), "field.missing", "d.std")


def test_rf8_a_distribution_out_of_the_range_of_its_datum_or_undefined_is_refused():
    friction = Dist("normal", 5.0, 15.0, 15.0)
    check_dist(friction, 35.0, "phi", 0.0, 90.0)  # 20° to 50°: inside
    error = _refused(lambda: check_dist(friction, 10.0, "phi", 0.0, 90.0), "distribution.range", "phi")
    assert error.said.english == "phi: the limits of the distribution, -5 to 25, go outside the range of the value, 0 to 90"
    _refused(lambda: check_dist(Dist("normal", 0.0, 1.0, 1.0), 35.0, "phi"), "distribution.std")
    _refused(lambda: check_dist(Dist("lognormal", 1.0, 1.0, 1.0), -2.0, "x"), "distribution.mean_positive")
    _refused(lambda: check_dist(Dist("triangular", 0.0, 1.0, 9.0), 1.0, "x"), "distribution.triangular")
    # the exclusive limit of a range: a dispersion must stay > 0
    _refused(lambda: check_dist(Dist("uniform", 0.0, 3.0, 1.0), 3.0, "k", 0.0, math.inf, include_minimum=False),
             "distribution.range")
    check_dist(Dist("none", 0.0, 99.0, 99.0), 1.0, "x", 0.0, 2.0)  # «none» is its mean: no limits


# ------------------------------------------------------------ the part


def test_rf2_rf3_the_part_has_the_defaults_of_the_reference_and_reads_back():
    value = PROBABILISTIC.default()
    assert (value.method, value.samples, value.random_seed, value.seed) == ("latin_hypercube", 10000, False, 10116)
    assert value.location_scaling and not value.all_combinations and not value.random_bolt_offset
    written = PROBABILISTIC.write(value)
    assert PROBABILISTIC.read(written, "probabilistic") == value
    assert PROBABILISTIC.fingerprint_data(value) is None  # decision 33: out of the model's fingerprint
    changed = Probabilistic("monte_carlo", 500, True, 7, False, True, True,
                            bolts={"bolt1": {"tensile_capacity": Dist("normal", 10.0, 30.0, 30.0)}},
                            shotcrete={"shotcrete1": {"thickness": Dist("uniform", 0.0, 0.02, 0.02)}},
                            stress={"sigma1": Dist("normal", 100.0, 300.0, 300.0)})
    again = PROBABILISTIC.read(PROBABILISTIC.write(changed), "probabilistic")
    assert again == changed and again.bolts["bolt1"]["tensile_capacity"].std == 10.0


def test_rf26_a_bad_value_of_the_part_is_refused_by_its_path():
    good = PROBABILISTIC.write(PROBABILISTIC.default())
    _refused(lambda: PROBABILISTIC.read({**good, "samples": 0}, "p"), "probabilistic.whole", "p.samples")
    _refused(lambda: PROBABILISTIC.read({**good, "samples": 100001}, "p"), "probabilistic.whole", "p.samples")
    _refused(lambda: PROBABILISTIC.read({**good, "samples": 2.5}, "p"), "probabilistic.whole", "p.samples")
    _refused(lambda: PROBABILISTIC.read({**good, "method": "sobol"}, "p"), "field.choice", "p.method")
    _refused(lambda: PROBABILISTIC.read({**good, "seed": {"random": False, "value": -1}}, "p"), "probabilistic.whole",
             "p.seed.value")
    bad = {**good, "variables": {"bolts": {"bolt1": {"length": write_dist(Dist())}}, "shotcrete": {}, "stress": {}}}
    _refused(lambda: PROBABILISTIC.read(bad, "p"), "field.unknown", "p.variables.bolts.bolt1.length")
    bad = {**good, "variables": {"bolts": {}, "shotcrete": {}, "stress": {"young": write_dist(Dist())}}}
    _refused(lambda: PROBABILISTIC.read(bad, "p"), "field.unknown", "p.variables.stress.young")


# ------------------------------------------------------------ the joints (RF-4, RF-5, decisions 6, 7, 9, 10)


def _joints_data() -> dict:
    from ogr_infrablock.core.joints.model import JOINTS

    return JOINTS.write(JOINTS.default())


def test_rf4_rf5_the_joints_keep_their_distributions_and_the_table_its_statistics():
    from ogr_infrablock.core.joints.model import JOINTS

    data = _joints_data()
    assert data["statistics"] == {"method": "none", "fisher_option": "std"}
    assert data["joints"][0]["dispersion"] is None and data["joints"][0]["dip_stats"]["kind"] == "none"
    assert data["properties"][0]["distributions"] == {} and not data["properties"][0]["correlate"]
    assert data["properties"][0]["correlation"] == -0.5
    data["statistics"] = {"method": "fisher", "fisher_option": "std"}
    data["joints"][0]["dispersion"] = 7.0
    data["joints"][1]["dip_stats"] = write_dist(Dist("normal", 3.0, 9.0, 9.0))
    data["properties"][0]["distributions"] = {"friction_angle": write_dist(Dist("normal", 5.0, 15.0, 15.0)),
                                              "jrc": write_dist(Dist("normal", 2.0, 4.0, 4.0))}
    data["properties"][0]["correlate"] = True
    joints = JOINTS.read(data, "joints")
    assert JOINTS.write(joints) == data
    assert joints.statistics == "fisher" and joints.joints[0].dispersion == 7.0
    prop = joints.properties[0]
    assert prop.distributions["friction_angle"].relative_minimum == 15.0 and prop.correlate
    # decision 9: the datum of a distribution is the parameter of the model chosen; another model's does not act
    assert prop.datum("friction_angle") == 35.0 and prop.datum("cohesion") == 100.0 and prop.datum("jrc") is None
    assert prop.datum("waviness_angle") == 0.0 and prop.datum("water_pressure") is None
    assert prop.datum("continuity_value") is None


def test_rf8_a_distribution_of_a_joint_beyond_the_range_of_its_datum_is_refused_by_its_path():
    from ogr_infrablock.core.joints.model import JOINTS

    data = _joints_data()
    data["properties"][0]["distributions"] = {"friction_angle": write_dist(Dist("normal", 5.0, 40.0, 15.0))}
    _refused(lambda: JOINTS.read(data, "joints"), "distribution.range", "joints.properties[0].distributions.friction_angle")
    data = _joints_data()
    data["joints"][0]["dip_stats"] = write_dist(Dist("normal", 5.0, 15.0, 50.0))  # 45 + 50 = 95°
    _refused(lambda: JOINTS.read(data, "joints"), "distribution.range", "joints.joints[0].dip_stats")
    data = _joints_data()
    data["joints"][0]["dispersion"] = 0.0
    _refused(lambda: JOINTS.read(data, "joints"), "field.positive", "joints.joints[0].dispersion")
    data = _joints_data()
    data["properties"][0]["correlation"] = -1.5
    _refused(lambda: JOINTS.read(data, "joints"), "field.between", "joints.properties[0].correlation")
    data = _joints_data()
    data["statistics"]["method"] = "kent"
    _refused(lambda: JOINTS.read(data, "joints"), "field.choice", "joints.statistics.method")
    data = _joints_data()
    data["properties"][0]["distributions"] = {"spacing": write_dist(Dist())}
    _refused(lambda: JOINTS.read(data, "joints"), "field.unknown", "joints.properties[0].distributions.spacing")


def test_decision_33_the_distributions_are_out_of_the_model_fingerprint_and_in_that_of_the_analysis():
    from dataclasses import replace

    from ogr_infrablock.core.probabilistic.analysis import fingerprint
    from ogr_infrablock.core.project.fingerprint import model_fingerprint
    from ogr_infrablock.core.project.model import default_project

    project = default_project("metric_kpa")
    joints = project.section("joints")
    first = replace(joints.joints[0], dispersion=7.0)
    changed = project.with_section("joints", replace(joints, joints=(first,) + joints.joints[1:], statistics="fisher"))
    assert model_fingerprint(changed) == model_fingerprint(project)
    assert fingerprint(changed) != fingerprint(project)
    samples = project.with_section("probabilistic", replace(project.section("probabilistic"), samples=1000))
    assert model_fingerprint(samples) == model_fingerprint(project) and fingerprint(samples) != fingerprint(project)
    # a change of the model changes both
    moved = project.with_section("excavation", replace(project.section("excavation"), trend=10.0))
    assert model_fingerprint(moved) != model_fingerprint(project) and fingerprint(moved) != fingerprint(project)


# ------------------------------------------------------------ the format 12 (RF-26, decision 32)


def test_rf26_a_file_of_version_11_opens_deterministic_without_variables():
    from pathlib import Path

    from _fakes import UNIT_KEYS

    from ogr_infrablock.core.project import fileformat
    from ogr_infrablock.core.project.model import default_project
    from ogr_infrablock.core.views.model import ProbabilityDisplay

    data = Path(__file__).resolve().parent / "data"
    loaded = fileformat.from_bytes((data / "format_v11.ogrib").read_bytes(), UNIT_KEYS)
    project = loaded.project
    assert loaded.converted_from == 11 and fileformat.CURRENT_VERSION >= 12  # spec 013 raised it to 13
    assert project.section("settings").analyses["probabilistic"] is False
    assert project.section("probabilistic") == Probabilistic()
    joints = project.section("joints")
    assert joints.statistics == "none" and all(j.dispersion is None and j.dip_stats.fixed for j in joints.joints)
    assert all(not p.distributions and not p.correlate for p in joints.properties)
    assert project.section("views").probability == ProbabilityDisplay()
    # a new project too: deterministic by default (RF-1)
    assert default_project("metric_kpa").section("settings").analyses["probabilistic"] is False
