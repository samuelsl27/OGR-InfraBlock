# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 005, decision 19, and spec 003, decision 20 (R01-04 of the review): a wedge of less volume than the negligible
one of the model (1e-4 m³ by default) is not valid, ticked or not the minimum wedge size, and says why; the reference
program leaves out the same wedges and keeps the others (rule 1); the volume moves the number (rule 7), so that a model at
laboratory scale keeps its wedges; it is a datum of the model (format 15), of the API, the automation, the report and the
dialog «Input Data»."""

from __future__ import annotations

import json
import math
from dataclasses import replace
from pathlib import Path

from _fakes import UNIT_KEYS
from _reference import NEGLIGIBLE_KEPT, NEGLIGIBLE_LEAST_KEPT, NEGLIGIBLE_LEFT_OUT, QUICK_START_SECTION
from _wedge_projects import joint_property, project_with, quick_start, tail_project

from ogr_infrablock.core.excavation.model import EXCAVATION, NEGLIGIBLE_VOLUME, ExcavationPart, MinimumSize
from ogr_infrablock.core.messages import FieldError
from ogr_infrablock.core.wedges.compute import MIN_VOLUME, compute_wedges
from ogr_infrablock.core.wedges.options import Limit, ScaleLimits, Scaling
from ogr_infrablock.i18n import words

DATA = Path(__file__).resolve().parent / "data"


def _with(project, **changes):
    """``project`` with these data of the excavation changed."""

    return project.with_section("excavation", replace(project.section("excavation"), **changes))


# ------------------------------------------------------------ the reference program (rule 1)


def test_decision19_the_wedges_the_reference_leaves_out_are_negligible_and_those_it_gives_stay():
    # its least wedge of all its results is just above 1e-4 m³: the default
    assert NEGLIGIBLE_VOLUME == 1e-4 < NEGLIGIBLE_LEAST_KEPT < 1.001e-4
    for trend, combination, number in NEGLIGIBLE_LEFT_OUT:
        wedge = compute_wedges(tail_project(trend, combination)).wedge(number)
        assert wedge is not None and not wedge.valid, (trend, combination, number)
        assert MIN_VOLUME < wedge.volume < NEGLIGIBLE_VOLUME, (trend, combination, number, wedge.volume)
        assert wedge.reason.code == "wedge.negligible" and math.isnan(wedge.fs)
    for (trend, combination, number), volume in NEGLIGIBLE_KEPT.items():
        wedge = compute_wedges(tail_project(trend, combination)).wedge(number)
        assert wedge.valid and math.isclose(wedge.volume, volume, rel_tol=1e-6), (trend, combination, number)


def test_decision19_the_reason_comes_first_and_says_where_to_change_it():
    project = _with(tail_project(88.0, (1, 2, 5)), minimum_size=MinimumSize(True, 1e6, 80.0))
    wedge = compute_wedges(project).wedge(8)  # 2.9e-7 m³, and lighter and sharper than the minimum size
    assert wedge.reason.code == "wedge.negligible"
    assert wedge.reason.english == "Smaller than a negligible wedge (Input Data, General)"
    assert words("es")(wedge.reason.template) == "Menor que una cuña despreciable (Datos de entrada, General)"


# ------------------------------------------------------------ the volume moves the number (rule 7)


def test_rule7_the_negligible_volume_moves_the_number():
    project = tail_project(88.0, (1, 2, 5))
    before = compute_wedges(project)
    after = compute_wedges(_with(project, negligible_volume=1e-7))
    assert not before.wedge(8).valid and after.wedge(8).valid and after.wedge(8).fs >= 0.0
    assert not before.wedge(6).valid and after.wedge(6).valid  # 5.1e-5 m³
    # a wedge the reference keeps (2.17e-4 m³) is left out when the volume is raised above it
    kept = tail_project(88.0, (3, 4, 5))
    assert compute_wedges(kept).wedge(2).valid
    assert compute_wedges(_with(kept, negligible_volume=3e-4)).wedge(2).reason.code == "wedge.negligible"
    # with 0 only what cannot be measured is too small (1e-9 m³)
    assert compute_wedges(_with(project, negligible_volume=0.0)).wedge(8).valid


def test_rf2_the_minimum_size_adds_to_the_negligible_volume():
    kept = tail_project(88.0, (3, 4, 5))  # [2]: 2.17e-4 m³, 5.76e-3 kN
    assert compute_wedges(kept).wedge(2).valid
    light = compute_wedges(_with(kept, minimum_size=MinimumSize(True, 0.01, 0.0))).wedge(2)
    assert light.reason.code == "wedge.too_light"
    assert compute_wedges(_with(kept, minimum_size=MinimumSize(False, 0.01, 0.0))).wedge(2).valid


def test_decision19_a_model_at_laboratory_scale_keeps_its_wedges_with_the_volume_lowered():
    joints = [(60, 30, "p1"), (60, 150, "p1"), (60, 270, "p1")]
    full = compute_wedges(project_with(QUICK_START_SECTION, joints, trend=45.0))
    small = project_with(tuple((x / 100.0, y / 100.0) for x, y in QUICK_START_SECTION), joints, trend=45.0)
    assert full.wedges and all(w.valid for w in full.wedges)
    # 1:100, every wedge a millionth of the volume: all below 1e-4 m³
    assert not any(w.valid for w in compute_wedges(small).wedges)
    assert {w.reason.code for w in compute_wedges(small).wedges} == {"wedge.negligible"}
    lowered = compute_wedges(_with(small, negligible_volume=1e-10))
    assert [w.number for w in lowered.wedges] == [w.number for w in full.wedges]
    for big, tiny in zip(full.wedges, lowered.wedges):
        assert tiny.valid and math.isclose(tiny.volume, big.volume * 1e-6, rel_tol=1e-6), big.number
        assert tiny.mode == big.mode and math.isclose(tiny.fs, big.fs, rel_tol=1e-6, abs_tol=1e-9), big.number


def test_decision19_a_wedge_scaled_below_it_is_negligible_until_it_is_lowered():
    limits = Scaling(ScaleLimits(volume=Limit(True, 5e-5)))
    project = quick_start().with_section("scaling", limits)
    scaled = [w for w in compute_wedges(project).wedges if w.scale_factor < 1.0]
    assert scaled and all(w.reason.code == "wedge.negligible" for w in scaled)
    lowered = compute_wedges(_with(project, negligible_volume=1e-6))
    for wedge in lowered.wedges:
        if wedge.scale_factor < 1.0:
            assert wedge.valid and math.isclose(wedge.volume, 5e-5, rel_tol=1e-3), wedge.number


# ------------------------------------------------------------ the datum and the format (decision 20)


def test_decision20_the_datum_is_written_read_refused_below_0_and_in_the_fingerprint():
    data = EXCAVATION.write(EXCAVATION.default())
    assert data["negligible_volume"] == NEGLIGIBLE_VOLUME
    data["negligible_volume"] = 2e-6
    assert EXCAVATION.read(data, "model.excavation").negligible_volume == 2e-6
    data["negligible_volume"] = -1e-6
    try:
        EXCAVATION.read(data, "model.excavation")
    except FieldError as error:
        assert error.path == "model.excavation.negligible_volume" and error.said.code == "field.at_least"
    else:
        raise AssertionError("a negative volume was taken")
    base = EXCAVATION.default()
    assert EXCAVATION.fingerprint_data(base)["negligible_volume"] == NEGLIGIBLE_VOLUME
    assert EXCAVATION.fingerprint_data(replace(base, negligible_volume=1e-6)) != EXCAVATION.fingerprint_data(base)


def _fingerprint_before(key: str, project) -> str:
    """The fingerprint of the result ``key`` as the program stamped it before R01-04: the excavation without the volume."""

    from ogr_infrablock.core.project.compute import result_fingerprint

    saved = ExcavationPart.fingerprint_data

    def before(self, value):
        data = dict(saved(self, value))
        data.pop("negligible_volume")
        return data

    try:
        ExcavationPart.fingerprint_data = before
        return result_fingerprint(key, project)
    finally:
        ExcavationPart.fingerprint_data = saved


def test_decision20_a_file_of_version_14_opens_with_1e_4_and_its_results_out_of_date():
    import ogr_infrablock.core.orientation.analysis  # noqa: F401  (registers the sweep)
    import ogr_infrablock.core.probabilistic.analysis  # noqa: F401  (registers the probabilistic analysis)
    from ogr_infrablock.core.project import fileformat
    from ogr_infrablock.core.project.compute import compute, result_fingerprint
    from ogr_infrablock.core.project.document import Document, State
    from ogr_infrablock.core.wedges.analysis import KEY

    project = tail_project(88.0, (1, 2, 5))
    result = compute(project, (KEY,))[KEY]
    # the file as the program wrote it before: version 14, no volume, the result stamped without it
    document = json.loads(fileformat.to_bytes(project, {KEY: result}, "0.0.0", "0.0.0"))
    document["format_version"] = 14
    del document["model"]["excavation"]["negligible_volume"]
    document["results"][KEY]["model_fingerprint"] = _fingerprint_before(KEY, project)
    loaded = fileformat.from_bytes(json.dumps(document).encode("utf-8"), UNIT_KEYS)
    assert loaded.converted_from == 14 and fileformat.CURRENT_VERSION == 17  # R01-11 raised it to 17 (spec 001, decision 63)
    assert loaded.project.section("excavation").negligible_volume == NEGLIGIBLE_VOLUME
    assert loaded.project == project
    assert Document(loaded.project, results=dict(loaded.results)).state_of(KEY) is State.STALE
    for key in ("probabilistic", "orientation"):
        assert result_fingerprint(key, project) != _fingerprint_before(key, project), key
    # the sample of version 14 is saved as that of the current version (16 since R01-20), with the volume
    again = fileformat.to_bytes(fileformat.from_bytes((DATA / "format_v14.ogrib").read_bytes(), UNIT_KEYS).project, {},
                                "0.0.0", "0.0.0")
    assert again == (DATA / "format_v17.ogrib").read_bytes()
    assert b'"negligible_volume": 0.0001' in again and b'"negligible_volume"' not in (DATA / "format_v14.ogrib").read_bytes()


# ------------------------------------------------------------ the API, the automation and the report (decision 20)


def test_decision20_the_api_changes_it_in_one_step_and_recomputes():
    from ogr_infrablock.api.ops import call
    from ogr_infrablock.api.workspace import Workspace
    from ogr_infrablock.core.project.document import Document

    workspace = Workspace()
    pid = workspace.add(Document(tail_project(88.0, (1, 2, 5))))
    assert call(workspace, "excavation_get", project_id=pid)["negligible_volume"] == NEGLIGIBLE_VOLUME
    assert not call(workspace, "wedge_get", project_id=pid, number=8)["wedge"]["valid"]
    out = call(workspace, "excavation_set", project_id=pid, negligible_volume=1e-7)
    assert out["excavation"]["negligible_volume"] == 1e-7
    assert call(workspace, "wedge_get", project_id=pid, number=8)["wedge"]["valid"]
    assert workspace.get(pid).history.steps() == ["Input data"]
    try:
        call(workspace, "excavation_set", project_id=pid, negligible_volume=-1.0)
    except Exception as error:  # noqa: BLE001  (the API error carries the path)
        assert "excavation.negligible_volume" in str(error)
    else:
        raise AssertionError("a negative volume was taken")
    assert workspace.get(pid).project.section("excavation").negligible_volume == 1e-7


def test_decision20_the_automation_varies_it_and_it_always_counts():
    from ogr_infrablock.core.automation.variables import apply, variables

    project = quick_start()
    found = {v.key: v for v in variables(project)}["excavation.negligible_volume"]
    assert (found.quantity, found.value, found.used) == ("volume", NEGLIGIBLE_VOLUME, True)
    assert found.title() == "Tunnel — Negligible Wedge Volume"
    assert found.title(words("es")) == "Túnel — Volumen de cuña despreciable"
    assert apply(project, {"excavation.negligible_volume": 3e-6}).section("excavation").negligible_volume == 3e-6


def test_decision20_the_report_says_it_in_the_units_of_the_project():
    from ogr_infrablock.api.report.content import build_report
    from ogr_infrablock.api.report.document import Pairs
    from ogr_infrablock.api.workspace import Workspace
    from ogr_infrablock.core.project.document import Document

    def general(project, language="en"):
        workspace = Workspace()
        pid = workspace.add(Document(project))
        report = build_report(workspace, pid, tr=words(language))
        out = {}
        for block in report.heading("general").blocks:
            if isinstance(block, Pairs):
                out.update(dict(block.rows))
        return out

    assert general(quick_start())["Negligible Wedges"] == "Smaller than 0.000100 m³"
    assert general(quick_start().with_units("imperial_tons"))["Negligible Wedges"] == "Smaller than 0.00353 ft³"
    assert general(quick_start(), "es")["Cuñas despreciables"] == "Menores que 0.000100 m³"
