# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 015, RF-1 to RF-3, RF-5 (decisions 5 to 7, 11): the operations of the API, their errors and their catalogue."""

from __future__ import annotations

import inspect
import shutil
import tempfile
from contextlib import contextmanager
from pathlib import Path

from _wedge_projects import quick_start
from ogr_coreblock.automation.calls import error_info

from ogr_infrablock.api.catalog import DESTRUCTIVE, EXAMPLES, FILES, KINDS, LONG
from ogr_infrablock.api.ops import OPERATIONS, call
from ogr_infrablock.api.workspace import ApiError, Workspace
from ogr_infrablock.core.messages import ProjectError
from ogr_infrablock.core.project.compute import CalculationCancelled
from ogr_infrablock.core.project.document import Document
from ogr_infrablock.core.project.fingerprint import document_fingerprint


def _error(name: str, workspace: Workspace, **arguments) -> ProjectError:
    try:
        call(workspace, name, **arguments)
    except ProjectError as error:
        return error
    raise AssertionError("no error")


@contextmanager
def _operation(name: str, function):
    """An operation of the table replaced for the test, given back after (rule 5)."""

    before = OPERATIONS.get(name)
    OPERATIONS[name] = function
    try:
        yield
    finally:
        if before is None:
            del OPERATIONS[name]
        else:
            OPERATIONS[name] = before


def test_rf1_every_operation_says_what_it_does():
    missing = [name for name, function in OPERATIONS.items() if not (function.__doc__ or "").strip()]
    assert not missing, missing
    assert {"project_list"} <= set(OPERATIONS)


def test_rf1_the_open_projects_are_listed():
    workspace = Workspace(auto_compute=False)
    first = call(workspace, "project_new")["project_id"]
    second = call(workspace, "project_new")["project_id"]
    call(workspace, "excavation_set", project_id=second, trend=30.0)
    listed = call(workspace, "project_list")["projects"]
    assert [p["project_id"] for p in listed] == [first, second]
    assert [p["modified"] for p in listed] == [False, True]
    assert all(p["path"] is None and p["units"] == "metric_kpa" for p in listed)


def test_rf3_an_argument_that_is_not_there_or_is_missing_is_named():
    workspace = Workspace(auto_compute=False)
    project = call(workspace, "project_new")["project_id"]
    unknown = _error("excavation_set", workspace, project_id=project, trnd=30.0)
    assert unknown.said.code == "api.argument_unknown"
    info = error_info(unknown)
    assert info["field"] == "trnd" and "trend" in info["message"]
    missing = _error("joint_orientation_set", workspace, project_id=project, number=1, dip=40.0)
    assert missing.said.code == "api.argument_missing" and error_info(missing)["field"] == "dip_direction"
    assert workspace.get(project).history.steps() == []  # nothing ran


def test_rf3_a_value_refused_gives_its_field_its_value_and_why():
    workspace = Workspace(auto_compute=False)
    project = call(workspace, "project_new")["project_id"]
    refused = _error("settings_set", workspace, project_id=project, units="imperial_furlongs")
    info = error_info(refused)
    assert info["code"] == "field.choice" and info["field"] == "units" and info["value"] == "imperial_furlongs"
    assert info["reason"].startswith("«imperial_furlongs» is not one of") and not info["reason"].startswith("units")
    typed = error_info(_error("excavation_set", workspace, project_id=project, trend="north"))
    assert typed["field"] == "excavation.trend" and typed["code"] == "field.type"
    assert workspace.get(project).history.steps() == []  # the project did not change (the same rules as the window)


def test_rf3_an_unexpected_failure_is_said_with_its_type_and_a_cancellation_goes_up():
    def broken(workspace, project_id: str) -> dict:
        """Divides by zero."""
        return {"x": 1 / 0}

    def cancelled(workspace, project_id: str) -> dict:
        """Cancelled."""
        raise CalculationCancelled()

    workspace = Workspace(auto_compute=False)
    project = call(workspace, "project_new")["project_id"]
    with _operation("broken_test", broken):
        error = _error("broken_test", workspace, project_id=project)
    assert isinstance(error, ApiError) and error.said.code == "api.internal"
    assert error.said.fields["kind"] == "ZeroDivisionError" and "broken_test" in error_info(error)["message"]
    with _operation("cancelled_test", cancelled):
        try:
            call(workspace, "cancelled_test", project_id=project)
        except CalculationCancelled:
            pass
        else:
            raise AssertionError("the cancellation did not go up")


# ------------------------------------------------------------ the catalogue (decision 6)


def _filled(value, folder: Path, other: str | None):
    if isinstance(value, str):
        return value.replace("{folder}", folder.as_posix()).replace("{other}", other or "")
    if isinstance(value, dict):
        return {k: _filled(v, folder, other) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_filled(v, folder, other) for v in value]
    return value


def walk(folder: Path, check=None) -> dict[str, list]:
    """Every example of the catalogue, in order, on the quick-start tutorial; ``check(name, kind, before, after,
    result)`` after each one. The results by operation."""

    for name, text in FILES.items():
        (folder / name).write_text(text, encoding="utf-8")
    workspace = Workspace(auto_compute=False)
    main = workspace.add(Document(quick_start()))
    other = None
    results: dict[str, list] = {}
    for name, example in EXAMPLES:
        arguments = _filled(dict(example), folder, other)
        takes = "project_id" in inspect.signature(OPERATIONS[name]).parameters
        if takes:
            arguments.setdefault("project_id", main)
        target = arguments.get("project_id", main)

        def state():
            document = workspace.documents.get(target)
            return None if document is None else (document_fingerprint(document.project),
                                                  len(document.history.steps()), document.history.index)

        before = state()
        try:
            result = call(workspace, name, **arguments)
        except ProjectError as error:
            raise AssertionError(f"the example of {name} {example} fails: {error}") from error
        if name == "project_new" and other is None:
            other = result["project_id"]
        results.setdefault(name, []).append(result)
        if check is not None:
            check(name, KINDS[name], before, state(), result)
    return results


def test_decision6_every_operation_has_its_kind_and_an_example_and_every_example_works_rf5():
    assert set(KINDS) == set(OPERATIONS), set(KINDS) ^ set(OPERATIONS)
    assert set(KINDS.values()) <= {"read", "edit", "history", "compute", "file", "project"}
    assert {name for name, _ in EXAMPLES} == set(OPERATIONS)
    assert set(DESTRUCTIVE) <= set(OPERATIONS) and set(LONG) <= set(OPERATIONS)
    unchanged = []

    def check(name, kind, before, after, result):
        assert isinstance(result, dict), name
        if kind == "read" or kind == "file" or kind == "compute":
            assert before == after, f"{name} ({kind}) changed the project"
        if kind == "edit":
            # RF-5: a change is one step of the history; no change, no step
            if before[0] == after[0]:
                unchanged.append(name)
                assert after[1] == before[1], name
            else:
                assert after[1] == before[1] + 1 and after[2] == after[1], f"{name}: {before[1:]} → {after[1:]}"
        if kind == "file":
            written = result.get("path") or result.get("output") or result.get("summary")
            assert written and Path(written).is_file(), name

    folder = Path(tempfile.mkdtemp(prefix="ogr-infrablock-catalog-"))
    try:
        walk(folder, check)
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    # the cleanups may find nothing to do; every other example of an edit changes its project
    assert set(unchanged) <= {"section_simplify", "section_cleanup"}, unchanged
