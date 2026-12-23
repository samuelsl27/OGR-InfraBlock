# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001, RF-38 to RF-41 (decisions 68 to 71; R01-34): the properties of another project, without a window.

The number is checked outside the program: the cases of the support tutorial of the reference, whose factors of safety
it publishes, with the properties brought from a project in MPa into one in kPa."""

from __future__ import annotations

import shutil
import tempfile
from contextlib import contextmanager
from pathlib import Path

from _reference import QUICK_START_SECTION, SUPPORT_TUTORIAL, SUPPORT_TUTORIAL_POINTS

from ogr_infrablock.api.ops import call
from ogr_infrablock.api.ops.properties import STEP
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.core.messages import ProjectError

DATA = Path(__file__).parent / "data"
ROUGH = {"key": "rough", "name": "Rough", "model": "mohr_coulomb", "parameters": {"mohr_coulomb": [10.0, 35.0, 0.0]}}
SMOOTH = {"key": "smooth", "name": "Smooth", "model": "mohr_coulomb", "parameters": {"mohr_coulomb": [0.0, 20.0, 0.0]}}
JOINTS = [{"dip": 60.0, "dip_direction": 30.0, "property": "rough"},
          {"dip": 60.0, "dip_direction": 150.0, "property": "smooth"},
          {"dip": 60.0, "dip_direction": 270.0, "property": "smooth"}]
NORMAL = {"kind": "normal", "std": 2.0, "relative_minimum": 5.0, "relative_maximum": 5.0}


@contextmanager
def _folder():
    path = Path(tempfile.mkdtemp(prefix="ogr-infrablock-properties-"))
    try:
        yield path
    finally:
        shutil.rmtree(path, ignore_errors=True)


def _new(workspace, *properties):
    pid = call(workspace, "project_new")["project_id"]
    if properties:
        call(workspace, "joints_set", project_id=pid, properties=list(properties),
             joints=[{**j, "property": properties[0]["key"]} for j in JOINTS])
    return pid


def _saved(folder, workspace, pid, name="source.ogrib"):
    path = str(folder / name)
    call(workspace, "project_save", project_id=pid, path=path)
    return path


def _joints(workspace, pid):
    return call(workspace, "joints_get", project_id=pid)["joints"]


def _support(workspace, pid):
    return call(workspace, "support_get", project_id=pid)["support"]


def _variables(workspace, pid):
    return call(workspace, "probabilistic_get", project_id=pid)["probabilistic"]["variables"]


def _refused(workspace, pid, code, **arguments) -> ProjectError:
    before, steps = _joints(workspace, pid), len(call(workspace, "history", project_id=pid)["steps"])
    try:
        call(workspace, "properties_import", project_id=pid, **arguments)
    except ProjectError as error:
        assert error.said.code == code, error.said
        assert _joints(workspace, pid) == before
        assert len(call(workspace, "history", project_id=pid)["steps"]) == steps
        return error
    raise AssertionError(f"accepted {arguments}")


def _codes(done) -> list[str]:
    return [note["code"] for note in done["notes"]]


def test_rf38_the_properties_of_the_file_are_listed_against_the_project_without_changing_it():
    with _folder() as folder:
        workspace = Workspace()
        source = _new(workspace, ROUGH, SMOOTH)
        path = _saved(folder, workspace, source)
        pid = _new(workspace, ROUGH, {**SMOOTH, "key": "other", "parameters": {"mohr_coulomb": [0.0, 25.0, 0.0]}})
        before = call(workspace, "history", project_id=pid)
        read = call(workspace, "properties_import_read", project_id=pid, path=path)
        states = {(p["kind"], p["name"]): p["state"] for p in read["properties"]}
        assert states == {("joints", "Rough"): "same", ("joints", "Smooth"): "taken",
                          ("bolts", "Bolt Property 1"): "same", ("shotcrete", "Shotcrete Property 1"): "same"}
        assert next(p for p in read["properties"] if p["name"] == "Smooth")["new_name"] == "Smooth (2)"
        assert read["unsaved"] is False and read["converted_from"] is None
        assert call(workspace, "history", project_id=pid) == before
        # the file has changes not saved in its own window: said, not read
        call(workspace, "joints_set", project_id=source, properties=[{**ROUGH, "name": "Changed"}, SMOOTH])
        read = call(workspace, "properties_import_read", project_id=pid, path=path)
        assert read["unsaved"] is True and read["properties"][0]["name"] == "Rough"


def test_rf39_a_name_taken_is_asked_replaced_in_its_place_or_added_with_another_name():
    with _folder() as folder:
        workspace = Workspace()
        path = _saved(folder, workspace, _new(workspace, {**ROUGH, "key": "x"}))
        mine = {**ROUGH, "parameters": {"mohr_coulomb": [1.0, 20.0, 0.0]}}
        pid = _new(workspace, mine, SMOOTH)
        chosen = [{"kind": "joints", "key": "x"}]
        error = _refused(workspace, pid, "properties.same_name", path=path, chosen=chosen)
        assert error.said.fields["name"] == "Rough"
        # with another name: nothing that was there changes
        before = _joints(workspace, pid)
        done = call(workspace, "properties_import", project_id=pid, path=path, chosen=chosen, if_same_name="add")
        assert done["undo"] == STEP and done["notes"] == []
        assert done["imported"] == [{"kind": "joints", "source_key": "x", "key": "x", "name": "Rough (2)",
                                     "how": "renamed"}]
        after = _joints(workspace, pid)
        assert after["joints"] == before["joints"] and after["properties"][:2] == before["properties"]
        call(workspace, "undo", project_id=pid)
        assert _joints(workspace, pid) == before
        # replaced: its key, its place and the joints that use it stay; they take the new values, and it is said
        done = call(workspace, "properties_import", project_id=pid, path=path,
                    chosen=[{**chosen[0], "if_same_name": "replace"}])
        assert done["imported"][0]["how"] == "replaced" and done["imported"][0]["key"] == "rough"
        assert _codes(done) == ["properties.used_by_joints"]
        assert "J1" in done["notes"][0]["fields"]["joints"]
        after = _joints(workspace, pid)
        assert [p["key"] for p in after["properties"]] == ["rough", "smooth"]
        assert after["properties"][0]["parameters"]["mohr_coulomb"] == [10.0, 35.0, 0.0]
        assert after["joints"] == before["joints"]
        # and now that they are equal, nothing is asked and nothing is repeated
        done = call(workspace, "properties_import", project_id=pid, path=path, chosen=chosen)
        assert done["imported"][0]["how"] == "unchanged" and len(_joints(workspace, pid)["properties"]) == 2


def test_rf39_two_properties_of_one_name_never_cover_each_other():
    with _folder() as folder:
        workspace = Workspace()
        bolts = [{**_support(workspace, _new(workspace))["bolt_properties"][0], "key": key, "name": "Same",
                  "use_shear": key == "a"} for key in "ab"]
        source = _new(workspace)
        call(workspace, "support_properties_set", project_id=source, bolt_properties=bolts)
        path = _saved(folder, workspace, source)
        chosen = [{"kind": "bolts", "key": key} for key in "ab"]
        pid = _new(workspace)
        done = call(workspace, "properties_import", project_id=pid, path=path, chosen=chosen)
        assert [d["name"] for d in done["imported"]] == ["Same", "Same (2)"]
        # the project has two of that name: which one to replace is not known
        many = _new(workspace)
        call(workspace, "support_properties_set", project_id=many, bolt_properties=[
            {**b, "use_efficiency": False} for b in bolts])
        _refused(workspace, many, "properties.several", path=path, chosen=chosen[:1], if_same_name="replace")


def test_rf40_the_distributions_go_with_their_property():
    with _folder() as folder:
        workspace = Workspace()
        source = _new(workspace, {**ROUGH, "distributions": {"friction_angle": NORMAL}})
        call(workspace, "probabilistic_set", project_id=source, bolts={"bolt1": {"tensile_capacity": NORMAL}},
             shotcrete={"shotcrete1": {"strength": NORMAL}})
        path = _saved(folder, workspace, source)
        pid = _new(workspace, ROUGH)
        read = call(workspace, "properties_import_read", project_id=pid, path=path)["properties"]
        # equal but for the distributions: they are not the same property
        assert [p["state"] for p in read] == ["taken"] * 3
        assert [list(p["distributions"]) for p in read] == [["friction_angle"], ["tensile_capacity"], ["strength"]]
        call(workspace, "properties_import", project_id=pid, path=path, if_same_name="add")
        assert list(_joints(workspace, pid)["properties"][1]["distributions"]) == ["friction_angle"]
        variables = _variables(workspace, pid)
        (bolt, dists), = variables["bolts"].items()
        assert bolt != "bolt1" and dists == {"tensile_capacity": NORMAL}
        (_, dists), = variables["shotcrete"].items()
        assert dists == {"strength": NORMAL}
        # replacing one with distributions by one without: they go, and it is said
        plain = _saved(folder, workspace, _new(workspace, {**ROUGH, "waviness": 3.0}), "plain.ogrib")
        done = call(workspace, "properties_import", project_id=source, path=plain, if_same_name="replace")
        assert _codes(done).count("properties.distributions_lost") == 3
        assert _variables(workspace, source)["bolts"] == {} and _variables(workspace, source)["shotcrete"] == {}
        assert _joints(workspace, source)["properties"][0]["distributions"] == {}


def test_rf40_the_water_this_project_cannot_give_is_said():
    with _folder() as folder:
        workspace = Workspace()
        props = [{**ROUGH, "key": "g", "name": "Grid", "water": {"type": "grid"}},
                 {**ROUGH, "key": "e", "name": "Elevation", "water": {"type": "elevation", "elevation": 12.0}}]
        try:
            path = _saved(folder, workspace, _new(workspace, *props))
        except ProjectError as error:
            raise AssertionError(error.said) from error
        pid = _new(workspace, ROUGH)
        done = call(workspace, "properties_import", project_id=pid, path=path,
                    chosen=[{"kind": "joints", "key": "g"}, {"kind": "joints", "key": "e"}])
        assert len(done["notes"]) == 2, done["notes"]
        assert _codes(done)[1] == "properties.water_elevation" and _codes(done)[0].startswith("water.")


def test_rf41_what_is_chosen_wrong_is_refused_by_its_path():
    with _folder() as folder:
        workspace = Workspace()
        path = _saved(folder, workspace, _new(workspace, ROUGH))
        pid = _new(workspace, SMOOTH)
        for chosen, code, where in (([{"kind": "rocks", "key": "a"}], "field.choice", "chosen[0].kind"),
                                    ([{"kind": "joints", "key": "a"}], "field.choice", "chosen[0].key"),
                                    ([{"kind": "joints", "key": "rough"}] * 2, "properties.repeated", "chosen[1]"),
                                    ([{"kind": "joints", "key": "rough", "if_same_name": "skip"}], "field.choice",
                                     "chosen[0].if_same_name"), ([], "import.nothing", None)):
            error = _refused(workspace, pid, code, path=path, chosen=chosen)
            assert where is None or error.said.fields["path"] == where
        _refused(workspace, pid, "field.choice", path=path, if_same_name="skip")


def test_rf38_the_files_of_every_earlier_version_are_read():
    workspace = Workspace()
    pid = _new(workspace, ROUGH)
    for version in range(1, 18):
        read = call(workspace, "properties_import_read", project_id=pid, path=str(DATA / f"format_v{version}.ogrib"))
        assert read["converted_from"] == (version if version < 17 else None)
        assert {p["kind"] for p in read["properties"]} == {"joints", "bolts", "shotcrete"}, version


def test_rf40_the_factors_of_safety_of_the_reference_with_properties_brought_from_mpa_to_kpa():
    """The case of the support tutorial with swellex and a shotcrete of 0.5 MPa: its properties saved in a project in
    MPa and imported into one in kPa, and the other way round, whose other data are then completed."""

    expected = SUPPORT_TUTORIAL["swellex 2 x 2, shotcrete 0.5 MPa"]
    start, end = (list(p) for p in SUPPORT_TUTORIAL_POINTS)
    with _folder() as folder:
        for one, other in (("metric_mpa", "metric_kpa"), ("metric_kpa", "metric_mpa")):
            workspace = Workspace()
            source = _new(workspace, ROUGH, SMOOTH)
            call(workspace, "settings_set", project_id=source, units=one)
            support = _support(workspace, source)
            call(workspace, "support_properties_set", project_id=source,
                 bolt_properties=[{**support["bolt_properties"][0], "name": "Swellex", "type": "swellex"}],
                 shotcrete_properties=[{**support["shotcrete_properties"][0], "name": "Thin", "strength": 500.0}])
            path = _saved(folder, workspace, source, one + ".ogrib")
            pid = call(workspace, "project_new")["project_id"]
            call(workspace, "settings_set", project_id=pid, units=other)
            done = call(workspace, "properties_import", project_id=pid, path=path)
            keys = {d["name"]: d["key"] for d in done["imported"]}
            assert all(d["how"] == "added" for d in done["imported"])
            call(workspace, "section_set", project_id=pid, vertices=[list(v) for v in QUICK_START_SECTION])
            call(workspace, "excavation_set", project_id=pid, trend=45.0, plunge=0.0)
            call(workspace, "joints_set", project_id=pid, combination=[1, 2, 3], joints=[
                {**j, "property": keys["Rough" if j["property"] == "rough" else "Smooth"]} for j in JOINTS])
            call(workspace, "support_add", project_id=pid, kind="patterns", item={
                "length": 5.0, "start": start, "end": end, "in_plane_spacing": 2.0, "out_of_plane_spacing": 2.0,
                "property": keys["Swellex"]})
            call(workspace, "support_add", project_id=pid, kind="shotcrete_layers", item={
                "start": start, "end": end, "property": keys["Thin"]})
            fs = {w["number"]: w["fs"] for w in call(workspace, "wedges_get", project_id=pid)["wedges"]["wedges"]}
            for number, value in expected.items():
                assert abs(fs[number] - value) < 5e-4, (one, number, fs[number], value)
