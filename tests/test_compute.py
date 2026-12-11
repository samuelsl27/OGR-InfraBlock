# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001, RF-12, RF-19, RF-21, RF-22, RF-27: the host of the calculation, with analyses that
exist only in the tests."""

from __future__ import annotations

from dataclasses import replace

from _fakes import BROKEN, CALLS, LONG, END, PERIMETER, analyses

from ogr_infrablock.core.project.compute import CalculationCancelled, compute, versions
from ogr_infrablock.core.project.document import Document, State
from ogr_infrablock.core.project.model import default_project
from ogr_infrablock.core.project.sections import Settings


def test_only_the_active_analyses_are_computed():
    with analyses(PERIMETER, END):
        project = default_project("metric_kpa").with_section("settings", Settings({"perimeter": False, "end": True}))
        results = compute(project)
        assert list(results) == ["end"] and CALLS == ["end"]
        document = Document(project)
        document.store(results)
        assert document.states() == {"perimeter": State.DISABLED, "end": State.CURRENT}


def test_a_failing_analysis_keeps_its_error_and_the_others_go_on():
    with analyses(PERIMETER, BROKEN, END):
        results = compute(default_project("metric_kpa"))
        assert CALLS == ["perimeter", "broken", "end"]
        assert results["broken"].error.code == "compute.failed"
        assert results["broken"].error.english == "Broken: the calculation failed: the block is empty"
        assert results["perimeter"].data["fs"] == 1.25 and results["end"].error is None
        document = Document(default_project("metric_kpa"))
        document.store(results)
        assert document.state_of("broken") is State.FAILED


def test_a_result_of_another_model_or_other_versions_is_out_of_date():
    with analyses(PERIMETER, END):
        project = default_project("metric_kpa")
        document = Document(project)
        assert document.out_of_date() == ("perimeter", "end")  # never computed
        document.store(compute(project))
        assert document.out_of_date() == ()
        document.edit("Project settings", project.with_section("settings", Settings({"perimeter": True, "end": False})))
        # the settings are part of the model: the perimeter's result belongs to the model before
        assert document.states() == {"perimeter": State.STALE, "end": State.DISABLED}
        document.history.undo()
        program, core = versions()
        document.results["perimeter"] = replace(document.results["perimeter"], program=program + "-older")
        document.results["end"] = replace(document.results["end"], ogr_coreblock=core + "-older")
        assert document.states() == {"perimeter": State.STALE, "end": State.STALE}
        # the unit system is out of the model's fingerprint: changing it leaves results current
        document.store(compute(document.project))
        document.edit("Project settings", document.project.with_units("imperial_psf"))
        assert document.out_of_date() == ()


def test_a_cancelled_calculation_raises_and_the_previous_result_stays_out_of_date():
    with analyses(LONG, PERIMETER):
        project = default_project("metric_kpa")
        document = Document(project)
        document.store(compute(project))
        document.edit("Project settings", project.with_section("settings", Settings({"long": True, "perimeter": False})))
        asked = []

        def cancelled():
            asked.append(1)
            return len(asked) > 5

        try:
            compute(document.project, cancelled=cancelled)
        except CalculationCancelled:
            pass
        else:
            raise AssertionError("the calculation was not cancelled")
        assert document.results["long"].data == {"fs": 2.0}
        assert document.state_of("long") is State.STALE


def test_an_analysis_may_be_off_by_default_and_have_a_fingerprint_of_its_own():
    """Spec 012, RF-1 (decision 2): an analysis registered unticked; decision 33: its own fingerprint, so that what
    only it reads (here the units, out of the model's) leaves the others current."""

    from ogr_infrablock.core.project.compute import Analysis, result_fingerprint
    from ogr_infrablock.core.project.fingerprint import model_fingerprint

    def own(project):
        return model_fingerprint(project) + project.units

    extra = Analysis("extra", "Extra", lambda project, cancelled, progress: {"fs": 3.0}, default_on=False,
                     fingerprint=own)
    with analyses(PERIMETER, extra):
        project = default_project("metric_kpa")
        assert dict(project.section("settings").analyses) == {"perimeter": True, "extra": False}
        project = project.with_section("settings", Settings({"perimeter": True, "extra": True}))
        results = compute(project)
        assert results["extra"].model_fingerprint == own(project) == result_fingerprint("extra", project)
        assert results["perimeter"].model_fingerprint == model_fingerprint(project)
        document = Document(project)
        document.store(results)
        assert document.out_of_date() == ()
        document.edit("Project settings", project.with_units("imperial_psf"))
        assert document.states() == {"perimeter": State.CURRENT, "extra": State.STALE}


def test_an_analysis_on_demand_has_no_box_and_is_computed_only_when_named():
    """Spec 013, RF-19 (decision 16): the sweep of orientations is an analysis of the host whose result is kept with its
    state, but it has no box in the settings, «Compute» never takes it (it is not out of date for it) and it is computed
    only when a caller names it."""

    from ogr_infrablock.core.project.compute import Analysis, boxed_analyses

    sweep = Analysis("sweep", "Sweep", _fakes_counting("sweep"), may_be_long=True, on_demand=True)
    with analyses(PERIMETER, sweep):
        project = default_project("metric_kpa")
        assert boxed_analyses() == ("perimeter",)
        assert dict(project.section("settings").analyses) == {"perimeter": True}
        results = compute(project)
        assert list(results) == ["perimeter"] and CALLS == ["perimeter"]
        document = Document(project)
        document.store(results)
        assert document.state_of("sweep") is State.MISSING
        assert document.out_of_date() == ()
        document.store(compute(project, keys=("sweep",)))
        assert CALLS == ["perimeter", "sweep"]
        assert document.state_of("sweep") is State.CURRENT
        document.edit("Project settings", project.with_section("settings", Settings({"perimeter": False})))
        # off: the boxed one is disabled; the one on demand is out of date (the model changed), never disabled
        assert document.state_of("perimeter") is State.DISABLED
        assert document.state_of("sweep") is State.STALE
        assert document.out_of_date() == ()


def _fakes_counting(key: str):
    def run(project, cancelled, progress):
        CALLS.append(key)
        return {"key": key}
    return run
