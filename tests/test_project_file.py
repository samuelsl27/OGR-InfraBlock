# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001, RF-6 to RF-11: the ``.ogrib`` file.

Round trip byte for byte, the sample of each format version, non-finite results, the refusals by
the path of the field, the conversion of an older version, the atomic save and a file changed on
disk."""

from __future__ import annotations

import json
import math
import os
import shutil
import stat
import tempfile
from pathlib import Path

from _fakes import END, UNIT_KEYS, PERIMETER, analyses

from ogr_infrablock.core.messages import FieldError, ProjectError
from ogr_infrablock.core.project import fileformat
from ogr_infrablock.core.project.compute import compute
from ogr_infrablock.core.project.model import default_project
from ogr_infrablock.core.project.sections import Settings

DATA = Path(__file__).resolve().parent / "data"


def _refused(data: bytes) -> ProjectError:
    try:
        fileformat.from_bytes(data, UNIT_KEYS)
    except ProjectError as error:
        return error
    raise AssertionError("the file was accepted")


def _file(**changes) -> bytes:
    with analyses(PERIMETER, END):
        document = json.loads(fileformat.to_bytes(default_project("metric_kpa"), {}, "0.1.0", "0.1.0"))
    for path, value in changes.items():
        *parents, last = path.split("__")
        target = document
        for key in parents:
            target = target[key]
        if value is _DELETE:
            del target[last]
        else:
            target[last] = value
    return json.dumps(document).encode("utf-8")


_DELETE = object()


# ------------------------------------------------------------ T5: version 1 (RF-6, RF-7)


def test_the_sample_of_version_1_still_opens_and_saves_in_the_current_version():
    # spec 002 raised the format to version 2 (the section), spec 003 to version 3 (the analysis and the
    # excavation), spec 004 to version 4 (the joints), spec 005 to version 5 (the analysis «wedges», which
    # this program registers), spec 006 to version 6 (the surfaces and planes) and spec 007 to version 7 (the
    # water), spec 008 to version 8 (the field stress), spec 009 to version 9 (the support), spec 010 to version 10
    # (the continuity, the scaling and the filters), spec 011 to version 11 (the display options and the annotations), spec
    # 012 to version 12 (the probabilistic analysis), spec 013 to version 13 (the sweep of orientations) and spec 014 to
    # version 14 (the summary of the project and the settings of the report):
    # version 1 is
    # converted, and
    # the sample of the current version goes and comes back byte for byte (test_stress_model.py)
    data = (DATA / "format_v1.ogrib").read_bytes()
    loaded = fileformat.from_bytes(data, UNIT_KEYS)
    assert loaded.converted_from == 1 and loaded.project.units == "metric_kpa"
    assert dict(loaded.written_by) == {"program": "0.0.0", "ogr_coreblock": "0.0.0"}
    again = fileformat.to_bytes(loaded.project, loaded.results, "0.0.0", "0.0.0")
    assert again == (DATA / "format_v16.ogrib").read_bytes()


def test_a_project_with_results_goes_and_comes_back_byte_for_byte():
    with analyses(PERIMETER, END):
        project = default_project("imperial_psf").with_section("settings", Settings({"perimeter": True, "end": False}))
        results = compute(project)
        first = fileformat.to_bytes(project, results, "0.1.0", "0.1.0")
        loaded = fileformat.from_bytes(first, UNIT_KEYS)
        assert loaded.project == project
        assert fileformat.to_bytes(loaded.project, loaded.results, "0.1.0", "0.1.0") == first
        assert first.endswith(b"}\n") and first.startswith(b'{\n  "format": "ogrib",\n  "format_version": 16,')


def test_an_infinite_result_is_written_as_text_and_read_back_as_the_number():
    with analyses(PERIMETER):
        project = default_project("metric_kpa")
        first = fileformat.to_bytes(project, compute(project), "0.1.0", "0.1.0")
        assert '"stable": "inf"' in first.decode("utf-8")

        def strict(name):
            raise AssertionError(f"{name} in the file: not strict JSON")

        json.loads(first.decode("utf-8"), parse_constant=strict)
        data = fileformat.from_bytes(first, UNIT_KEYS).results["perimeter"].data
    assert data["stable"] == math.inf and data["fs"] == 1.25


def test_text_is_written_as_it_is():
    with analyses():
        data = fileformat.to_bytes(default_project("metric_kpa"), {}, "0.1.0-ñ", "0.1.0")
    assert "0.1.0-ñ".encode("utf-8") in data


# ------------------------------------------------------------ T6: refusals and conversion (RF-8, RF-9)


def test_each_refusal_names_the_field_or_the_version():
    with analyses(PERIMETER, END):
        assert _refused(b"{ not json").said.code == "file.not_json"
        assert _refused(b"\xff\xfe\x00broken").said.code in ("file.not_text", "file.not_json")
        assert _refused(b'{"format": "other"}').said.code == "file.not_project"
        newer = _refused(_file(format_version=fileformat.CURRENT_VERSION + 1))
        assert newer.said.code == "file.newer" and "later OGR InfraBlock" in newer.said.english
        assert _refused(_file(format_version="1")).said.code == "field.version"
        unknown = _refused(_file(model__axis={"trend": 0}))  # spec 003 is not there yet
        assert isinstance(unknown, FieldError) and unknown.path == "model.axis"
        missing = _refused(_file(written_by=_DELETE))
        assert isinstance(missing, FieldError) and missing.path == "written_by"
        deep = _refused(_file(model__settings__analyses__perimeter="yes"))
        assert deep.path == "model.settings.analyses.perimeter"
        units = _refused(_file(units="cubits"))
        assert units.path == "units" and "cubits" in units.said.english
        extra = _refused(_file(comment="hello"))
        assert extra.path == "comment" and extra.said.code == "field.unknown"
        result = _refused(_file(results__field_stress={"model_fingerprint": "x", "program": "1", "ogr_coreblock": "1",
                                                   "data": {}}))
        assert result.path == "results.field_stress"


def test_a_non_finite_value_in_the_data_is_refused_by_its_path():
    with analyses(PERIMETER, END):
        text = _file().decode("utf-8").replace('"perimeter": true', '"perimeter": NaN')
        error = _refused(text.encode("utf-8"))
        assert error.path == "model.settings.analyses.perimeter" and "NaN" in error.said.english
        inside = _file(results__perimeter={"model_fingerprint": "x", "program": "1", "ogr_coreblock": "1",
                                       "data": {"fs": 1.0}}).decode("utf-8").replace('"fs": 1.0', '"fs": Infinity')
        error = _refused(inside.encode("utf-8"))
        assert error.path == "results.perimeter.data.fs" and error.said.code == "field.not_finite"


def test_an_older_version_is_converted_step_by_step_with_the_defaults():
    def from_0(document):  # version 0 had no settings: they take their defaults (as OGR FEM2D tests it)
        document["model"]["settings"] = {"analyses": {"perimeter": True, "end": True}}
        return document

    old = json.loads(_file())
    old["format_version"] = 0
    del old["model"]["settings"]
    with analyses(PERIMETER, END):
        fileformat.MIGRATIONS[0] = from_0
        try:
            loaded = fileformat.from_bytes(json.dumps(old).encode("utf-8"), UNIT_KEYS)
        finally:
            del fileformat.MIGRATIONS[0]
        assert loaded.converted_from == 0
        assert dict(loaded.project.section("settings").analyses) == {"perimeter": True, "end": True}
        assert _refused(json.dumps(old).encode("utf-8")).said.code == "file.no_conversion"


# ------------------------------------------------------------ T7: the disk (RF-10, RF-11)


def test_saving_is_atomic_and_a_failure_leaves_the_old_file():
    folder = Path(tempfile.mkdtemp(prefix="ogr-infrablock-ñ save "))
    path = folder / "tunel ñandú.ogrib"
    try:
        first = fileformat.write_file(path, b"first\n")
        assert path.read_bytes() == b"first\n" and first == fileformat.digest(b"first\n")
        real = os.replace

        def broken(*_args):
            raise OSError(28, "No space left on device")

        os.replace = broken
        try:
            fileformat.write_file(path, b"second\n")
        except ProjectError as error:
            assert error.said.code == "file.cannot_write" and "No space left" in error.said.english
        else:
            raise AssertionError("the failure was not reported")
        finally:
            os.replace = real
        assert path.read_bytes() == b"first\n"
        assert sorted(p.name for p in folder.iterdir()) == [path.name], "a temporary file was left"
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def test_a_read_only_file_says_why_it_cannot_be_saved():
    folder = Path(tempfile.mkdtemp(prefix="ogr-infrablock-readonly-"))
    path = folder / "locked.ogrib"
    try:
        path.write_bytes(b"old\n")
        os.chmod(path, stat.S_IREAD)
        try:
            fileformat.write_file(path, b"new\n")
        except ProjectError as error:
            assert error.said.code == "file.cannot_write"
        else:
            raise AssertionError("a read-only file was overwritten")
        assert path.read_bytes() == b"old\n"
    finally:
        os.chmod(path, stat.S_IREAD | stat.S_IWRITE)
        shutil.rmtree(folder, ignore_errors=True)


def test_a_file_changed_on_disk_is_seen_by_its_content():
    folder = Path(tempfile.mkdtemp(prefix="ogr-infrablock-disk-"))
    path = folder / "a.ogrib"
    try:
        remembered = fileformat.write_file(path, b"mine\n")
        assert not fileformat.changed_on_disk(path, remembered)
        os.utime(path, (1, 1))  # a new date with the same content is not a change
        assert not fileformat.changed_on_disk(path, remembered)
        path.write_bytes(b"theirs\n")
        assert fileformat.changed_on_disk(path, remembered)
        path.unlink()
        assert not fileformat.changed_on_disk(path, remembered)
        try:
            fileformat.read_file(path)
        except ProjectError as error:
            assert error.said.code == "file.cannot_read" and "a.ogrib" in error.said.english
        else:
            raise AssertionError("a missing file was read")
    finally:
        shutil.rmtree(folder, ignore_errors=True)
