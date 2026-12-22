# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 004, RF-1–RF-5, RF-7, RF-8, RF-32: the part ``joints`` of the project model.

The defaults of the table «Proyecto por defecto» of spec 001, each bad value refused by its path (the
ranges of the parameters are those of OGR-CoreBlock 005), the dip direction normalised, and a
fingerprint that holds only what acts: the three joints of the combination with the strength of their
chosen model."""

from __future__ import annotations

import copy

from ogr_coreblock.strength import MODELS, StrengthModel

from ogr_infrablock.core.joints.model import (
    DEFAULT_COLOUR,
    JOINTS,
    MODEL_KEYS,
    Joint,
    JointProperty,
    Joints,
)
from ogr_infrablock.core.messages import FieldError


def _refused(data) -> FieldError:
    try:
        JOINTS.read(data, "joints")
    except FieldError as error:
        return error
    raise AssertionError("the value was accepted")


def _data() -> dict:
    return JOINTS.write(JOINTS.default())


def _four() -> dict:
    data = _data()
    # spec 012: a joint carries its distributions (none here)
    data["joints"].append(copy.deepcopy(data["joints"][0]) | {"dip": 70.0, "dip_direction": 10.0, "property": "p1"})
    data["properties"].append(copy.deepcopy(data["properties"][0]) | {"key": "p2", "name": "Smooth"})
    return data


def test_the_defaults_are_those_of_the_default_project_of_spec_001():
    joints = JOINTS.default()
    assert [(j.dip, j.dip_direction, j.property) for j in joints.joints] == \
        [(45.0, 180.0, "p1"), (45.0, 60.0, "p1"), (45.0, 300.0, "p1")]
    assert joints.combination == (1, 2, 3)
    (first,) = joints.properties
    assert (first.key, first.name, first.colour, first.model) == ("p1", "Joint Property 1", DEFAULT_COLOUR,
                                                                  "mohr_coulomb")
    assert first.parameters["mohr_coulomb"] == (100.0, 35.0, 0.0) and first.waviness == 0.0
    # the other models keep the defaults of OGR-CoreBlock 005, for when the user changes the model
    for model, key in MODEL_KEYS.items():
        if key != "mohr_coulomb":
            assert first.parameters[key] == tuple(p.default for p in MODELS[model].parameters)


def test_the_default_colour_is_the_first_of_the_palette_of_the_core():
    from ogr_coreblock.ui.colours import BLOCK_PALETTE

    assert DEFAULT_COLOUR == BLOCK_PALETTE[0]


def test_writing_and_reading_give_the_same_values():
    data = _four()
    data["combination"] = [4, 1, 3]
    data["properties"][1]["model"] = "barton_bandis"
    data["properties"][1]["waviness"] = 5.0
    data["joints"][1]["property"] = "p2"
    joints = JOINTS.read(data, "joints")
    assert JOINTS.write(joints) == data
    assert joints.combination == (4, 1, 3)
    assert joints.property_of(joints.joints[1]).model == "barton_bandis"
    assert [j.dip for j in joints.chosen()] == [70.0, 45.0, 45.0]


def test_the_dip_direction_is_kept_normalised():
    data = _data()
    data["joints"][0]["dip_direction"] = 360.0
    data["joints"][1]["dip_direction"] = -10.0
    data["joints"][2]["dip_direction"] = 725.0
    assert [j.dip_direction for j in JOINTS.read(data, "joints").joints] == [0.0, 350.0, 5.0]


def test_a_bad_orientation_is_refused_by_its_path():
    data = _data()
    data["joints"][1]["dip"] = 95.0
    error = _refused(data)
    assert (error.path, error.said.code) == ("joints.joints[1].dip", "field.between")
    data["joints"][1]["dip"] = "45"
    assert _refused(data).said.code == "field.type"
    data["joints"][1]["dip"] = 45.0
    data["joints"][2]["dip_direction"] = float("nan")
    assert _refused(data).path == "joints.joints[2].dip_direction"
    data["joints"][2] = {"dip": 45.0, "dip_direction": 300.0}
    assert _refused(data).path == "joints.joints[2].property"


def test_fewer_than_three_joints_and_a_bad_combination_are_refused():
    data = _data()
    data["joints"].pop()
    error = _refused(data)
    assert (error.path, error.said.code, error.said.fields["count"]) == ("joints.joints", "joints.too_few", 2)
    for combination in ([1, 1, 2], [1, 2, 4], [0, 1, 2], [1, 2], [1, 2, 3.5], "1-2-3"):
        data = _data()
        data["combination"] = combination
        error = _refused(data)
        assert error.path.startswith("joints.combination"), combination


def test_a_joint_with_a_property_that_is_not_there_names_the_joints_that_use_it():
    data = _four()
    data["joints"][1]["property"] = "p2"
    data["joints"][3]["property"] = "p2"
    del data["properties"][1]
    error = _refused(data)
    assert (error.path, error.said.code) == ("joints.joints[1].property", "joints.property_unknown")
    assert error.said.fields["joints"] == "2, 4" and error.said.fields["key"] == "p2"


def test_the_properties_are_checked_by_their_path():
    cases = [
        (lambda d: d.update(properties=[]), "joints.properties", "joints.no_property"),
        (lambda d: d["properties"][1].update(key="p1"), "joints.properties[1].key", "joints.property_key"),
        (lambda d: d["properties"][1].update(key=" "), "joints.properties[1].key", "joints.property_key"),
        (lambda d: d["properties"][1].update(name="Joint Property 1"), "joints.properties[1].name",
         "joints.property_name"),
        (lambda d: d["properties"][1].update(name="  "), "joints.properties[1].name", "joints.property_name"),
        (lambda d: d["properties"][1].update(colour="red"), "joints.properties[1].colour", "joints.colour"),
        (lambda d: d["properties"][1].update(model="linear"), "joints.properties[1].model", "field.choice"),
        (lambda d: d["properties"][1]["parameters"].update(mohr_coulomb=[1.0, 2.0]),
         "joints.properties[1].parameters.mohr_coulomb", "joints.parameters"),
        (lambda d: d["properties"][1]["parameters"].pop("power_curve"),
         "joints.properties[1].parameters.power_curve", "field.missing"),
        (lambda d: d["properties"][1]["parameters"]["mohr_coulomb"].__setitem__(1, 90.0),
         "joints.properties[1].parameters.mohr_coulomb[1]", "field.range_below"),
        (lambda d: d["properties"][1]["parameters"]["mohr_coulomb"].__setitem__(0, -1.0),
         "joints.properties[1].parameters.mohr_coulomb[0]", "field.at_least"),
        (lambda d: d["properties"][1]["parameters"]["barton_bandis"].__setitem__(1, 0.0),
         "joints.properties[1].parameters.barton_bandis[1]", "field.positive"),
        (lambda d: d["properties"][1].update(waviness=90.0), "joints.properties[1].waviness", "field.range_below"),
    ]
    for change, path, code in cases:
        data = _four()
        change(data)
        error = _refused(data)
        assert (error.path, error.said.code) == (path, code), (path, error.path, error.said.code)


def test_a_parameter_of_a_model_not_chosen_is_checked_too():
    # it is kept, and the user can choose its model later: it must be a value the core takes
    data = _data()
    data["properties"][0]["parameters"]["power_curve"][1] = 0.0
    assert _refused(data).path == "joints.properties[0].parameters.power_curve[1]"


def test_the_fingerprint_holds_only_the_joints_of_the_combination_with_their_strength():
    base = _four()
    fingerprint = JOINTS.fingerprint_data(JOINTS.read(base, "joints"))
    same = []
    for change in (
        lambda d: d["joints"][3].update(dip=10.0),  # a joint out of the combination
        lambda d: d["properties"][0].update(name="Rough", colour="#123456"),
        lambda d: d["properties"][0]["parameters"]["barton_bandis"].__setitem__(0, 5.0),  # a model not chosen
        lambda d: d["properties"][1].update(waviness=3.0),  # a property no joint uses
    ):
        data = copy.deepcopy(base)
        change(data)
        same.append(JOINTS.fingerprint_data(JOINTS.read(data, "joints")) == fingerprint)
    assert all(same), same
    # the key of a property is not a datum of the calculation either
    data = copy.deepcopy(base)
    data["properties"][0]["key"] = "rough"
    for joint in data["joints"]:
        joint["property"] = "rough"
    assert JOINTS.fingerprint_data(JOINTS.read(data, "joints")) == fingerprint
    changed = []
    for change in (
        lambda d: d.update(combination=[2, 1, 3]),
        lambda d: d.update(combination=[1, 2, 4]),
        lambda d: d["joints"][0].update(dip=50.0),
        lambda d: d["properties"][0]["parameters"]["mohr_coulomb"].__setitem__(1, 30.0),
        lambda d: d["properties"][0].update(model="barton_bandis"),
        lambda d: d["properties"][0].update(waviness=2.0),
        lambda d: d["joints"][1].update(property="p2") or d["properties"][1].update(waviness=4.0),
    ):
        data = copy.deepcopy(base)
        change(data)
        changed.append(JOINTS.fingerprint_data(JOINTS.read(data, "joints")) != fingerprint)
    assert all(changed), changed


def test_the_values_of_a_property_are_those_of_its_model_in_the_order_of_the_core():
    prop = JointProperty("p", "P", DEFAULT_COLOUR, "power_curve",
                         {"mohr_coulomb": (0.0, 30.0, 0.0), "barton_bandis": (10.0, 1e4, 25.0),
                          "power_curve": (0.5, 0.8, 1.0, 2.0)}, 4.0)
    assert prop.strength_model == StrengthModel.POWER_CURVE
    assert list(prop.values()) == [0.5, 0.8, 1.0, 2.0]
    mohr = JointProperty("q", "Q", DEFAULT_COLOUR, "mohr_coulomb", prop.parameters, 0.0)
    assert list(mohr.values()) == [0.0, 30.0, 0.0, 0.0]


def test_the_value_is_immutable_and_compares_by_value():
    a, b = JOINTS.default(), JOINTS.default()
    assert a == b and a is not b
    assert Joints((Joint(45.0, 180.0, "p1"),) * 3, (1, 2, 3), a.properties) != a
    try:
        a.combination = (3, 2, 1)
    except AttributeError:
        pass
    else:
        raise AssertionError("the value changed")


# ------------------------------------------------------------ T2: version 4 of the format (RF-32)

import json
from pathlib import Path

from _fakes import UNIT_KEYS, analyses

from ogr_infrablock.core.project import fileformat
from ogr_infrablock.core.project.model import default_project
from ogr_infrablock.core.project.sections import SECTIONS

DATA = Path(__file__).resolve().parent / "data"


def test_the_part_follows_the_excavation_and_a_new_project_has_its_defaults():
    assert list(SECTIONS)[:5] == ["settings", "section", "analysis", "excavation", "joints"]
    assert SECTIONS["joints"].since == 4 and fileformat.CURRENT_VERSION >= 6
    assert default_project("metric_kpa").section("joints") == JOINTS.default()


def test_the_sample_of_version_4_opens_with_its_joints_and_saves_as_the_current_version():
    # spec 005 raised the format to version 5 (the analysis «wedges») spec 006 to 6 and spec 007 to 7: the joints of version 4 stay,
    # with «none» as their water
    data = (DATA / "format_v4.ogrib").read_bytes()
    loaded = fileformat.from_bytes(data, UNIT_KEYS)
    assert loaded.converted_from == 4 and loaded.project.section("joints") == JOINTS.default()
    current = (DATA / "format_v17.ogrib").read_bytes()
    assert fileformat.to_bytes(loaded.project, loaded.results, "0.0.0", "0.0.0") == current
    assert b'"format_version": 4' in data


def test_files_of_versions_1_2_and_3_open_with_the_default_joints():
    with analyses():
        for version in (1, 2, 3):
            loaded = fileformat.from_bytes((DATA / f"format_v{version}.ogrib").read_bytes(), UNIT_KEYS)
            assert loaded.converted_from == version
            assert loaded.project.section("joints") == JOINTS.default()


def test_a_project_with_its_joints_changed_goes_and_comes_back_and_a_bad_one_is_refused_by_its_path():
    data = _four()
    data["combination"] = [4, 2, 1]
    data["properties"][1]["model"] = "power_curve"
    data["joints"][3]["property"] = "p2"
    project = default_project("metric_kpa").with_section("joints", JOINTS.read(data, "joints"))
    written = fileformat.to_bytes(project, {}, "0.0.0", "0.0.0")
    assert fileformat.from_bytes(written, UNIT_KEYS).project == project
    document = json.loads(written)
    document["model"]["joints"]["combination"] = [4, 4, 1]
    try:
        fileformat.from_bytes(json.dumps(document).encode("utf-8"), UNIT_KEYS)
    except FieldError as error:
        assert error.path == "model.joints.combination"
    else:
        raise AssertionError("a combination with a joint twice was accepted")
