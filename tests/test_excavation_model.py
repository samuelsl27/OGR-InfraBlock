# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 003, RF-1, RF-6–RF-8, RF-12, RF-14, RF-16–RF-20, RF-23, RF-27: the parts ``analysis`` and
``excavation`` of the project model.

The defaults of the table «Proyecto por defecto» of spec 001, each bad value refused by its path,
the trend normalised, the design standard by its key or the user's, and a fingerprint that does not
change with a datum that does not act."""

from __future__ import annotations

import json
from pathlib import Path

from _fakes import UNIT_KEYS, analyses
from ogr_coreblock.design import STANDARDS

from ogr_infrablock.core.excavation.model import ANALYSIS, EXCAVATION, AnalysisOptions, Excavation, axis_of
from ogr_infrablock.core.messages import FieldError
from ogr_infrablock.core.project import fileformat
from ogr_infrablock.core.project.model import Project, default_project
from ogr_infrablock.core.project.sections import SECTIONS
from ogr_infrablock.core.section.templates import default_section


def _refused(part, data) -> FieldError:
    try:
        part.read(data, f"model.{part.key}")
    except FieldError as error:
        return error
    raise AssertionError("the value was accepted")


def _with(part, path: str, value):
    data = part.write(part.default())
    *parents, last = path.split(".")
    target = data
    for key in parents:
        target = target[int(key)] if isinstance(target, list) else target[key]
    if isinstance(target, list):
        target[int(last)] = value
    else:
        target[last] = value
    return data


def test_the_defaults_are_those_of_the_default_project_of_spec_001():
    options, excavation = ANALYSIS.default(), EXCAVATION.default()
    assert (options.mode, options.end_wedges, options.design_fs) == ("tunnel", True, 1.0)
    assert options.standard == STANDARDS["none"] and options.standards == ()
    assert (excavation.trend, excavation.plunge) == (0.0, 0.0)
    assert (excavation.length_on, excavation.length) == (False, 50.0)
    assert (excavation.rock_unit_weight, excavation.water_unit_weight) == (27.0, 9.81)
    assert not excavation.seismic.on and excavation.seismic.direction == "sliding"
    assert excavation.seismic.coefficient == 0.0
    assert (excavation.minimum_size.on, excavation.minimum_size.weight, excavation.minimum_size.apex_angle) == \
        (False, 1.0, 0.0)


def test_writing_and_reading_give_the_same_values():
    mine = STANDARDS["eurocode_7_da2"].derive("Mine", weight_density=1.1)
    options = AnalysisOptions("shaft", False, 1.5, mine, (mine,))
    assert ANALYSIS.read(ANALYSIS.write(options), "model.analysis") == options
    excavation = EXCAVATION.read(_with(EXCAVATION, "seismic.direction", "local"), "model.excavation")
    assert EXCAVATION.read(EXCAVATION.write(excavation), "model.excavation") == excavation


def test_the_trend_is_normalised_and_a_plunge_out_of_0_to_90_is_refused_by_its_path():
    assert EXCAVATION.read(_with(EXCAVATION, "trend", -10.0), "model.excavation").trend == 350.0
    assert EXCAVATION.read(_with(EXCAVATION, "trend", 725.0), "model.excavation").trend == 5.0
    error = _refused(EXCAVATION, _with(EXCAVATION, "plunge", 95.0))
    assert error.path == "model.excavation.plunge" and error.said.code == "field.between"
    assert "from 0 to 90" in error.said.english
    assert _refused(EXCAVATION, _with(EXCAVATION, "plunge", -1.0)).path == "model.excavation.plunge"


def test_each_bad_value_is_refused_by_its_path():
    cases = {
        "length.value": (0.0, "field.positive"),
        "unit_weight.rock": (-27.0, "field.positive"),
        "unit_weight.water": (0.0, "field.positive"),
        "seismic.coefficient": (-0.1, "field.at_least"),
        "seismic.direction": ("east", "field.choice"),
        "seismic.plunge": (91.0, "field.between"),
        "seismic.local.1": ("up", "field.type"),
        "minimum_size.weight": (-1.0, "field.at_least"),
        "minimum_size.apex_angle": (90.5, "field.between"),
        "length.on": ("yes", "field.type"),
    }
    for path, (value, code) in cases.items():
        error = _refused(EXCAVATION, _with(EXCAVATION, path, value))
        where = "model.excavation." + path.replace(".1", "[1]")
        assert (error.path, error.said.code) == (where, code), (path, error.path, error.said.code)
    assert _refused(ANALYSIS, _with(ANALYSIS, "mode", "cavern")).path == "model.analysis.mode"
    assert _refused(ANALYSIS, _with(ANALYSIS, "design_fs", 0.0)).said.code == "field.positive"
    assert _refused(ANALYSIS, _with(ANALYSIS, "end_wedges", 1)).said.code == "field.type"


def test_the_design_standard_is_read_by_its_key_or_as_one_of_the_users():
    data = _with(ANALYSIS, "design_standard.name", "eurocode_8")
    error = _refused(ANALYSIS, data)
    assert error.path == "model.analysis.design_standard.name" and error.said.code == "standard.unknown"
    data = _with(ANALYSIS, "design_standard.factors.6", 0.0)
    assert _refused(ANALYSIS, data).path == "model.analysis.design_standard.factors[6]"
    data = ANALYSIS.write(AnalysisOptions(standard=STANDARDS["eurocode_7_da1_c2"]))
    assert ANALYSIS.read(data, "model.analysis").standard == STANDARDS["eurocode_7_da1_c2"]
    mine = STANDARDS["none"].derive("Mine")
    data = ANALYSIS.write(AnalysisOptions(standard=mine, standards=(mine,)))
    data["design_standard"]["factors"][0] = 1.2
    assert _refused(ANALYSIS, data).said.code == "standard.not_listed"
    data = ANALYSIS.write(AnalysisOptions(standards=(mine, mine)))
    error = _refused(ANALYSIS, data)
    assert error.said.code == "standard.duplicate" and error.path == "model.analysis.standards[1].name"
    data = ANALYSIS.write(AnalysisOptions(standards=(mine,)))
    data["standards"][0]["name"] = " "
    assert _refused(ANALYSIS, data).said.code == "standard.name"


def test_the_fingerprint_leaves_out_what_does_not_act():
    base = EXCAVATION.default()
    same = EXCAVATION.fingerprint_data(base)
    for path, value in (("length.value", 30.0), ("seismic.coefficient", 0.2), ("seismic.direction", "local"),
                        ("minimum_size.weight", 5.0)):
        changed = EXCAVATION.read(_with(EXCAVATION, path, value), "model.excavation")
        assert EXCAVATION.fingerprint_data(changed) == same, path
    on = EXCAVATION.read(_with(EXCAVATION, "seismic.on", True), "model.excavation")
    assert EXCAVATION.fingerprint_data(on) == same  # a coefficient 0 is no seismic force (RF-19)
    data = _with(EXCAVATION, "seismic.on", True)
    data["seismic"]["coefficient"] = 0.1
    assert EXCAVATION.fingerprint_data(EXCAVATION.read(data, "model.excavation")) != same
    mine = STANDARDS["none"].derive("Mine")
    options = AnalysisOptions()
    assert ANALYSIS.fingerprint_data(AnalysisOptions(standards=(mine,))) == ANALYSIS.fingerprint_data(options)
    renamed = AnalysisOptions(standard=mine, standards=(mine,))
    assert ANALYSIS.fingerprint_data(renamed) == ANALYSIS.fingerprint_data(options)  # the same factors
    assert ANALYSIS.fingerprint_data(AnalysisOptions(design_fs=1.5)) != ANALYSIS.fingerprint_data(options)


def test_the_axis_of_a_shaft_plunges_90_and_keeps_the_plunge_of_the_tunnel():
    project = Project("metric_kpa", {"analysis": AnalysisOptions(), "excavation": Excavation(trend=30.0, plunge=15.0)})
    assert axis_of(project) == (30.0, 15.0)
    shaft = project.with_section("analysis", AnalysisOptions(mode="shaft"))
    assert axis_of(shaft) == (30.0, 90.0)
    assert shaft.section("excavation").plunge == 15.0


# ------------------------------------------------------------ T2: version 3 of the format (RF-27)

DATA = Path(__file__).resolve().parent / "data"


def test_the_two_parts_follow_the_section_and_a_new_project_has_their_defaults():
    assert list(SECTIONS)[:4] == ["settings", "section", "analysis", "excavation"]
    assert SECTIONS["analysis"].since == SECTIONS["excavation"].since == 3
    project = default_project("metric_kpa")
    assert project.section("analysis") == AnalysisOptions() and project.section("excavation") == Excavation()


def test_the_sample_of_version_3_opens_and_saves_as_the_sample_of_the_current_version():
    # spec 004 raised the format to version 4 (the joints), spec 005 to version 5 (the analysis «wedges») and
    # spec 006 to version 6 (the surfaces and planes) and spec 007 to version 7 (the water):
    # the sample of version 3 keeps its parts and is saved in the current version with the default joints
    data = (DATA / "format_v3.ogrib").read_bytes()
    loaded = fileformat.from_bytes(data, UNIT_KEYS)
    assert loaded.converted_from == 3 and loaded.project.section("section") == default_section()
    assert loaded.project.section("excavation") == Excavation()
    again = fileformat.to_bytes(loaded.project, loaded.results, "0.0.0", "0.0.0")
    assert again == (DATA / "format_v18.ogrib").read_bytes()
    assert b'"format_version": 3' in data


def test_files_of_versions_1_and_2_open_with_the_defaults_of_spec_003():
    with analyses():
        for version in (1, 2):
            loaded = fileformat.from_bytes((DATA / f"format_v{version}.ogrib").read_bytes(), UNIT_KEYS)
            assert loaded.converted_from == version
            assert loaded.project.section("analysis") == AnalysisOptions()
            assert loaded.project.section("excavation") == Excavation()


def test_a_project_with_every_datum_changed_goes_and_comes_back():
    mine = STANDARDS["eurocode_7_da1_c1"].derive("Tunnel standard", seismic_coefficient=1.2)
    excavation = EXCAVATION.read(_with(EXCAVATION, "seismic.direction", "north_east_down"), "x")
    project = default_project("metric_mpa").with_section("analysis", AnalysisOptions("shaft", False, 1.3, mine, (mine,)))
    project = project.with_section("excavation", excavation)
    data = fileformat.to_bytes(project, {}, "0.0.0", "0.0.0")
    assert fileformat.from_bytes(data, UNIT_KEYS).project == project
    document = json.loads(data)
    document["model"]["excavation"]["plunge"] = 120.0
    try:
        fileformat.from_bytes(json.dumps(document).encode("utf-8"), UNIT_KEYS)
    except FieldError as error:
        assert error.path == "model.excavation.plunge"
    else:
        raise AssertionError("a plunge of 120° was accepted")
    assert b'"format_version": 18' in data  # R01-04 raised it to 15 (decision 20), R01-20 to 16, R01-11 to 17
