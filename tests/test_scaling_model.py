# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 010, RF-1, RF-4, RF-12, RF-13, RF-17: the continuity of a joint property, the limits of the scaling and the
filters as parts of the model, their reading by the path of what fails, their fingerprint and the format 10."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from _fakes import UNIT_KEYS

from ogr_infrablock.core.joints.model import JOINTS, Continuity, default_joints, default_property
from ogr_infrablock.core.messages import FieldError
from ogr_infrablock.core.project import fileformat
from ogr_infrablock.core.project.fingerprint import model_fingerprint
from ogr_infrablock.core.project.model import default_project
from ogr_infrablock.core.project.sections import SECTIONS
from ogr_infrablock.core.wedges.options import (
    FILTER,
    MODES,
    SCALING,
    Limit,
    ScaleLimits,
    Scaling,
    WedgeFilter,
)

DATA = Path(__file__).resolve().parent / "data"


def _refused(part, data, path_start: str) -> FieldError:
    try:
        part.read(data, part.key)
    except FieldError as error:
        assert error.path.startswith(path_start), error.path
        return error
    raise AssertionError("accepted")


# ------------------------------------------------------------ RF-1: the continuity of a joint property


def test_rf1_a_property_is_infinitely_continuous_by_default_with_5_m_kept_for_when_it_is_not():
    prop = default_property()
    assert prop.continuity == Continuity() and prop.continuity.kind == "infinite" and prop.continuity.value == 5.0
    assert prop.continuity.limit() is None
    assert Continuity("persistence", 3.0).limit() == ("persistence", 3.0)
    assert Continuity("trace_length", 2.5).limit() == ("trace_length", 2.5)


def test_rf1_the_continuity_is_written_with_the_property_and_a_bad_one_is_refused_by_its_path():
    joints = replace(default_joints(), properties=(replace(default_property(), continuity=Continuity("trace_length",
                                                                                                     3.0)),))
    data = JOINTS.write(joints)
    assert data["properties"][0]["continuity"] == {"type": "trace_length", "value": 3.0}
    assert JOINTS.read(data, "joints") == joints
    bad = JOINTS.write(joints)
    bad["properties"][0]["continuity"]["type"] = "finite"
    _refused(JOINTS, bad, "joints.properties[0].continuity.type")
    bad = JOINTS.write(joints)
    bad["properties"][0]["continuity"]["value"] = 0.0
    error = _refused(JOINTS, bad, "joints.properties[0].continuity.value")
    assert error.said.code == "field.positive"


def test_rf1_only_a_finite_continuity_is_in_the_fingerprint():
    project = default_project("metric_kpa")
    base = model_fingerprint(project)

    def with_continuity(continuity):
        joints = project.section("joints")
        prop = replace(joints.properties[0], continuity=continuity)
        return model_fingerprint(project.with_section("joints", replace(joints, properties=(prop,))))

    assert with_continuity(Continuity("infinite", 9.0)) == base  # the value of an infinite one does nothing
    persistence = with_continuity(Continuity("persistence", 9.0))
    assert persistence != base and persistence != with_continuity(Continuity("trace_length", 9.0))
    assert persistence != with_continuity(Continuity("persistence", 8.0))


# ------------------------------------------------------------ RF-4: the limits of the scaling


def _limits(**changes) -> ScaleLimits:
    return replace(ScaleLimits(), **changes)


def test_rf4_a_new_project_limits_nothing_and_the_part_follows_the_support():
    project = default_project("metric_kpa")
    assert project.section("scaling") == Scaling() and not Scaling().any_on()
    assert project.section("filter") == WedgeFilter()
    keys = list(SECTIONS)
    assert keys.index("scaling") == keys.index("support") + 1 and keys.index("filter") == keys.index("scaling") + 1
    assert SECTIONS["scaling"].since == 10 and SECTIONS["filter"].since == 10


def test_rf4_the_limits_of_all_wedges_and_of_each_go_and_come_back_with_the_values_not_ticked():
    scaling = Scaling(_limits(trace=(Limit(True, 4.0), Limit(True, 2.8), Limit())),
                      {8: _limits(trace=(Limit(), Limit(True, 2.0), Limit(False, 7.0)), volume=Limit(False, 3.0)),
                       9: _limits(apex_height=Limit(True, 1.5))})
    data = SCALING.write(scaling)
    assert data["all"]["trace"][0] == {"on": True, "value": 4.0}
    assert data["all"]["volume"] == {"on": False, "value": None}
    assert set(data["wedges"]) == {"8", "9"}
    assert data["wedges"]["8"]["volume"] == {"on": False, "value": 3.0}  # remembered though not ticked
    assert SCALING.read(data, "scaling") == scaling
    assert scaling.limits_of(8).trace[1] == Limit(True, 2.0) and scaling.limits_of(3) == ScaleLimits()
    assert scaling.any_on()


def test_rf4_a_wedge_without_limits_is_not_written():
    scaling = Scaling(wedges={4: ScaleLimits()})
    assert SCALING.write(scaling)["wedges"] == {}
    assert SCALING.read(SCALING.write(scaling), "scaling") == Scaling()


def test_rf4_a_bad_limit_is_refused_by_its_path():
    data = SCALING.write(Scaling())
    data["all"]["volume"] = {"on": True, "value": None}
    error = _refused(SCALING, data, "scaling.all.volume.value")
    assert error.said.code == "field.positive"
    data = SCALING.write(Scaling())
    data["all"]["trace"][2] = {"on": False, "value": -1.0}
    _refused(SCALING, data, "scaling.all.trace[2].value")
    data = SCALING.write(Scaling())
    data["all"]["trace"] = data["all"]["trace"][:2]
    _refused(SCALING, data, "scaling.all.trace")
    data = SCALING.write(Scaling())
    data["wedges"]["11"] = SCALING.write(Scaling())["all"]
    error = _refused(SCALING, data, "scaling.wedges.11")
    assert error.said.code == "scaling.wedge_number"
    data = SCALING.write(Scaling())
    data["all"]["mass"] = {"on": False, "value": None}
    _refused(SCALING, data, "scaling.all.mass")


def test_rf4_only_the_limits_ticked_are_in_the_fingerprint():
    project = default_project("metric_kpa")
    base = model_fingerprint(project)
    remembered = Scaling(_limits(volume=Limit(False, 3.0)), {8: _limits(weight=Limit(False, 1.0))})
    assert model_fingerprint(project.with_section("scaling", remembered)) == base
    for changed in (Scaling(_limits(volume=Limit(True, 3.0))), Scaling(wedges={8: _limits(volume=Limit(True, 3.0))}),
                    Scaling(wedges={7: _limits(volume=Limit(True, 3.0))})):
        assert model_fingerprint(project.with_section("scaling", changed)) != base
    assert (model_fingerprint(project.with_section("scaling", Scaling(_limits(volume=Limit(True, 3.0)))))
            != model_fingerprint(project.with_section("scaling", Scaling(_limits(volume=Limit(True, 2.0))))))


def test_rf9_cleared_unticks_every_limit_and_keeps_the_values():
    scaling = Scaling(_limits(trace=(Limit(True, 4.0), Limit(), Limit())), {8: _limits(volume=Limit(True, 3.0))})
    cleared = scaling.cleared()
    assert not cleared.any_on()
    assert cleared.all.trace[0] == Limit(False, 4.0) and cleared.limits_of(8).volume == Limit(False, 3.0)


# ------------------------------------------------------------ RF-12, RF-13: the filters


def test_rf12_rf13_the_filters_allow_everything_by_default_and_go_and_come_back():
    default = WedgeFilter()
    assert not default.modes_on and not default.codes_on
    assert all(default.allows_mode(mode) for mode in MODES) and all(default.allows_code(c) for c in range(8))
    changed = WedgeFilter(True, {**dict(default.modes), "falling": False}, True, (True,) * 7 + (False,))
    data = FILTER.write(changed)
    assert data["modes"]["apply"] and data["modes"]["falling"] is False and data["codes"]["allow"][7] is False
    assert FILTER.read(data, "filter") == changed
    assert not changed.allows_mode("falling") and changed.allows_mode("lifting") and not changed.allows_code(7)
    # not applied, a filter allows everything
    off = replace(changed, modes_on=False, codes_on=False)
    assert off.allows_mode("falling") and off.allows_code(7)


def test_rf12_rf13_a_bad_filter_is_refused_by_its_path():
    data = FILTER.write(WedgeFilter())
    data["codes"]["allow"] = [True] * 7
    _refused(FILTER, data, "filter.codes.allow")
    data = FILTER.write(WedgeFilter())
    data["modes"]["sliding_12"] = "yes"
    _refused(FILTER, data, "filter.modes.sliding_12")
    data = FILTER.write(WedgeFilter())
    del data["modes"]["stable"]
    _refused(FILTER, data, "filter.modes.stable")


def test_rf12_rf13_a_filter_not_applied_is_out_of_the_fingerprint():
    project = default_project("metric_kpa")
    base = model_fingerprint(project)
    unticked = WedgeFilter(False, {**dict(WedgeFilter().modes), "falling": False}, False, (False,) * 8)
    assert model_fingerprint(project.with_section("filter", unticked)) == base
    assert model_fingerprint(project.with_section("filter", replace(unticked, modes_on=True))) != base
    assert model_fingerprint(project.with_section("filter", replace(unticked, codes_on=True))) != base
    # applied but allowing everything: it changes nothing either
    assert model_fingerprint(project.with_section("filter", WedgeFilter(True, codes_on=True))) == base


# ------------------------------------------------------------ RF-17: the format 10


def test_rf17_the_sample_of_version_10_opens_and_version_9_opens_unscaled_and_unfiltered():
    # spec 011 raised the format to version 11 (the display options and the annotations): the sample of version 10
    # opens converted, with its limits and filters, and is saved as the current one
    sample = (DATA / "format_v10.ogrib").read_bytes()
    loaded = fileformat.from_bytes(sample, UNIT_KEYS)
    assert loaded.converted_from == 10 and b'"format_version": 10' in sample
    assert loaded.project.section("scaling") == Scaling() and loaded.project.section("filter") == WedgeFilter()
    assert fileformat.to_bytes(loaded.project, loaded.results, "0.0.0", "0.0.0") == (DATA / "format_v17.ogrib").read_bytes()
    old = fileformat.from_bytes((DATA / "format_v9.ogrib").read_bytes(), UNIT_KEYS)
    assert old.converted_from == 9
    assert old.project.section("scaling") == Scaling() and old.project.section("filter") == WedgeFilter()
    assert all(p.continuity == Continuity() for p in old.project.section("joints").properties)


def test_rf17_a_project_scaled_and_filtered_goes_and_comes_back():
    joints = replace(default_joints(), properties=(replace(default_property(),
                                                           continuity=Continuity("persistence", 4.0)),))
    project = (default_project("metric_kpa").with_section("joints", joints)
               .with_section("scaling", Scaling(_limits(z_length=Limit(True, 6.0)), {10: _limits(weight=Limit(True, 9.0))}))
               .with_section("filter", WedgeFilter(True, {**dict(WedgeFilter().modes), "stable": False})))
    loaded = fileformat.from_bytes(fileformat.to_bytes(project, {}, "0.0.0", "0.0.0"), UNIT_KEYS)
    assert loaded.project == project
