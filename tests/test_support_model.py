# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 009, RF-31, RF-32 (and the data of RF-5, RF-12, RF-13, RF-15 to RF-18, RF-29): the support as a part of the
model, its defaults, its reading by the path of what fails, its fingerprint and the format 9."""

from __future__ import annotations

import math
from dataclasses import replace
from pathlib import Path

from _fakes import UNIT_KEYS
from ogr_coreblock.support import BOLT_TYPES, BoltType, EfficiencyMethod

from ogr_infrablock.core.messages import FieldError
from ogr_infrablock.core.project import fileformat
from ogr_infrablock.core.project.fingerprint import model_fingerprint
from ogr_infrablock.core.project.model import default_project
from ogr_infrablock.core.stress.model import FieldStress
from ogr_infrablock.core.support.model import (
    SUPPORT,
    BoltProperty,
    EndPattern,
    EndPressure,
    EndSpotBolt,
    Orientation,
    Pattern,
    Pressure,
    ShotcreteLayer,
    ShotcreteProperty,
    SpotBolt,
    Support,
)

DATA = Path(__file__).resolve().parent / "data"


def _refused(data, path_start: str) -> FieldError:
    try:
        SUPPORT.read(data, "support")
    except FieldError as error:
        assert error.path.startswith(path_start), error.path
        return error
    raise AssertionError("accepted")


def _full() -> Support:
    return Support(
        (BoltProperty(), BoltProperty("b2", "Cable", "#123456", BoltType.CABLE, use_shear=True,
                                      method=EfficiencyMethod.LINEAR)),
        (ShotcreteProperty(), ShotcreteProperty("s2", "Thin", "#654321", 0.05, 500.0, 24.0)),
        patterns=(Pattern(start=(1.0, 2.0), end=(3.0, 4.0), orientation=Orientation("drilling_point", point=(0.5, 1.5))),),
        spot_bolts=(SpotBolt("b2", 3.0, Orientation("trend_plunge", 30.0, 20.0), 10.0, 0.7, (1.0, 1.0)),),
        shotcrete_layers=(ShotcreteLayer("s2", (1.0, 0.0), (0.0, 1.0)),),
        pressures=(Pressure(250.0, True, False, (0.0, 0.0), (1.0, 0.0)), Pressure(whole=True)),
        end_patterns=(EndPattern(horizontal_spacing=1.3, vertical_spacing=1.2, ends="near", point=(48.0, 70.0)),),
        end_spot_bolts=(EndSpotBolt("far", "b2", 4.0, Orientation("trend_plunge", 10.0, 5.0), (2.0, 3.0)),),
        end_shotcrete=("shotcrete1", "s2"), end_pressure=EndPressure(True, 150.0, True))


def test_rf31_the_default_support_has_one_property_of_each_and_nothing_installed():
    value = SUPPORT.default()
    assert len(value.bolt_properties) == 1 and len(value.shotcrete_properties) == 1
    bolt = value.bolt_properties[0]
    # the default of the reference program: a mechanically anchored bolt of 0.1 MN (Tutorials 03 and 09)
    assert bolt.kind == BoltType.MECHANICAL and list(bolt.values()) == [100.0, 100.0, 100.0, 0.0, math.inf, 10.0]
    assert bolt.efficiency_method == EfficiencyMethod.COSINE and not bolt.use_shear
    # every type keeps its own defaults (OGR-CoreBlock 008)
    for kind in BoltType:
        row = replace(bolt, kind=kind).values()
        assert list(row) == list(BOLT_TYPES[kind].defaults)
    shotcrete = value.shotcrete_properties[0]
    assert (shotcrete.thickness, shotcrete.strength, shotcrete.unit_weight) == (0.1, 1000.0, 26.0)
    assert not value.installed() and value.end_pressure == EndPressure()


def test_rf32_every_kind_of_support_goes_and_comes_back():
    value = _full()
    written = SUPPORT.write(value)
    assert SUPPORT.read(written, "support") == value
    assert written["bolt_properties"][0]["parameters"]["mechanically_anchored"][4] is None
    assert value.installed() and value.perimeter_installed() and value.end_installed()
    assert value.used_bolts() == {"bolt1", "b2"} and value.used_shotcrete() == {"shotcrete1", "s2"}
    assert value.without_installed() == Support(value.bolt_properties, value.shotcrete_properties)


def test_a_wrong_datum_is_refused_by_its_path():
    good = SUPPORT.write(_full())

    def changed(edit):
        data = SUPPORT.write(_full())
        edit(data)
        return data

    assert good
    _refused(changed(lambda d: d["patterns"][0].update(length=0.0)), "support.patterns[0].length")
    _refused(changed(lambda d: d["patterns"][0].update(in_plane_spacing=-1.0)), "support.patterns[0].in_plane_spacing")
    _refused(changed(lambda d: d["patterns"][0]["orientation"].update(kind="sideways")),
             "support.patterns[0].orientation.kind")
    # a spot bolt has no radial orientation (RF-12), an end bolt only normal or trend and plunge (RF-13, RF-15)
    _refused(changed(lambda d: d["spot_bolts"][0]["orientation"].update(kind="drilling_point")),
             "support.spot_bolts[0].orientation.kind")
    _refused(changed(lambda d: d["end_patterns"][0]["orientation"].update(kind="angle_x")),
             "support.end_patterns[0].orientation.kind")
    _refused(changed(lambda d: d["end_patterns"][0].update(ends="middle")), "support.end_patterns[0].ends")
    _refused(changed(lambda d: d["pressures"][0].update(magnitude=0.0)), "support.pressures[0].magnitude")
    _refused(changed(lambda d: d["spot_bolts"][0].update(point=[1.0])), "support.spot_bolts[0].point")
    _refused(changed(lambda d: d["bolt_properties"][1]["parameters"]["cable_bolt"].pop()),
             "support.bolt_properties[1].parameters.cable_bolt")
    _refused(changed(lambda d: d["bolt_properties"][1].update(colour="blue")), "support.bolt_properties[1].colour")
    # RF-31: every item uses a property that exists; keys of their own; one property of each at least
    error = _refused(changed(lambda d: d["patterns"][0].update(property="nothing")), "support.patterns[0].property")
    assert error.said.code == "support.unknown_property"
    _refused(changed(lambda d: d["end_shotcrete"].append("nothing")), "support.end_shotcrete[2]")
    _refused(changed(lambda d: d["bolt_properties"][1].update(key="bolt1")), "support.bolt_properties[1]")
    _refused(changed(lambda d: d.update(shotcrete_properties=[])), "support.shotcrete_properties")
    _refused(changed(lambda d: d.update(extra=1)), "support.extra")


def test_names_and_colours_are_out_of_the_fingerprint_and_every_datum_in():
    project = default_project("metric_kpa")
    base = model_fingerprint(project)
    named = Support((replace(BoltProperty(), name="Other", colour="#000000"),),
                    (replace(ShotcreteProperty(), name="Other", colour="#000000"),))
    assert model_fingerprint(project.with_section("support", named)) == base
    for changed in (Support((replace(BoltProperty(), kind=BoltType.SWELLEX),)),
                    Support(shotcrete_properties=(replace(ShotcreteProperty(), strength=500.0),)),
                    Support(patterns=(Pattern(),)), Support(end_pressure=EndPressure(True))):
        assert model_fingerprint(project.with_section("support", changed)) != base


def test_rf32_the_sample_of_version_9_opens_and_version_8_opens_without_support():
    # spec 010 raised the format to version 10: the sample of version 9 opens converted and saves as the current one
    sample = (DATA / "format_v9.ogrib").read_bytes()
    loaded = fileformat.from_bytes(sample, UNIT_KEYS)
    assert loaded.converted_from == 9 and loaded.project.section("support") == Support()
    current = (DATA / "format_v12.ogrib").read_bytes()
    assert fileformat.to_bytes(loaded.project, loaded.results, "0.0.0", "0.0.0") == current
    assert b'"format_version": 9' in sample
    old = fileformat.from_bytes((DATA / "format_v8.ogrib").read_bytes(), UNIT_KEYS)
    assert old.converted_from == 8 and old.project.section("support") == Support()
    # RF-29: the pressures act as boundary conditions by default, as in the reference program
    assert old.project.section("stress") == FieldStress() and FieldStress().pressures_as_boundary


def test_a_project_with_support_goes_and_comes_back():
    project = default_project("metric_kpa").with_section("support", _full())
    loaded = fileformat.from_bytes(fileformat.to_bytes(project, {}, "0.0.0", "0.0.0"), UNIT_KEYS)
    assert loaded.project == project
