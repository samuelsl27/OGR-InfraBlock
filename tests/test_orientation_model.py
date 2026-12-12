# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 013, RF-3, RF-4, RF-17 to RF-19: the part ``orientation`` of the model, its errors by path, the format 13 and
the analysis on demand that has no box (decisions 9, 14 to 16, 28)."""

from __future__ import annotations

from ogr_infrablock.core.messages import FieldError
from ogr_infrablock.core.orientation.model import ORIENTATION, Orientation, Range, TracePoint, UserDatum
from ogr_infrablock.core.project.fingerprint import model_fingerprint
from ogr_infrablock.core.project.model import default_project


def _refused(data: dict, path: str, code: str) -> None:
    try:
        ORIENTATION.read(data, "orientation")
    except FieldError as error:
        assert error.path == path, error.path
        assert error.said.code == code, error.said.code
    else:
        raise AssertionError(f"{path} was accepted")


def _written(**changes) -> dict:
    data = ORIENTATION.write(Orientation())
    data.update(changes)
    return data


def test_rf3_the_default_sweep_is_that_of_the_reference():
    """Decision 9: trend 0–360° in 36 intervals and plunge 0–90° in 9 (37 × 10 orientations), every wedge, the
    combination of the model, the worst combination in the plot, no data of the user nor trace."""

    value = default_project("metric_kpa").section("orientation")
    assert value == Orientation()
    assert value.axis == "trend_plunge" and value.wedges == "all" and not value.all_combinations
    assert value.combine == "worst" and value.user_data == () and value.trace == ()
    assert len(value.trend.angles()) == 37 and value.trend.angles()[:3] == (0.0, 10.0, 20.0)
    assert value.trend.angles()[-1] == 360.0
    assert value.plunge.angles() == tuple(float(10 * k) for k in range(10))


def test_rf3_rf4_rf17_rf18_the_part_is_read_as_it_is_written():
    value = Orientation("trend", Range(30.0, 120.0, 9), Range(5.0, 45.0, 4), 8, True, "mean",
                        (UserDatum("Index", "max_pressure * exposed_area"),),
                        (TracePoint(40.0, 8.0, "Ramp 1"), TracePoint(55.0, 8.0, "")))
    data = ORIENTATION.write(value)
    assert ORIENTATION.read(data, "orientation") == value
    assert data["wedges"] == 8 and data["trace"][0] == {"trend": 40.0, "plunge": 8.0, "label": "Ramp 1"}


def test_rf3_a_bad_range_is_refused_by_its_path():
    _refused(_written(trend={"minimum": 0, "maximum": 360, "intervals": 0}), "orientation.trend.intervals",
             "orientation.whole")
    _refused(_written(trend={"minimum": 0, "maximum": 360, "intervals": 2.5}), "orientation.trend.intervals",
             "orientation.whole")
    _refused(_written(plunge={"minimum": 50, "maximum": 50, "intervals": 2}), "orientation.plunge.maximum",
             "orientation.empty_range")
    _refused(_written(plunge={"minimum": 0, "maximum": 95, "intervals": 2}), "orientation.plunge.maximum",
             "orientation.angle")
    _refused(_written(trend={"minimum": 0, "maximum": 400, "intervals": 2}), "orientation.trend.maximum",
             "orientation.wide_range")
    _refused(_written(axis="spiral"), "orientation.axis", "field.choice")
    _refused(_written(wedges=11), "orientation.wedges", "orientation.whole")
    _refused(_written(wedges="roof"), "orientation.wedges", "field.choice")
    _refused(_written(combine="median"), "orientation.combine", "field.choice")
    _refused(_written(trace=[{"trend": 10, "plunge": 91, "label": ""}]), "orientation.trace[0].plunge",
             "orientation.angle")


def test_rf17_a_datum_of_the_user_needs_a_name_of_its_own():
    """Decision 15: a name, not repeated and not that of a datum of the program."""

    _refused(_written(user_data=[{"name": "  ", "expression": "volume"}]), "orientation.user_data[0].name",
             "orientation.no_name")
    _refused(_written(user_data=[{"name": "volume", "expression": "weight"}]), "orientation.user_data[0].name",
             "orientation.name_taken")
    _refused(_written(user_data=[{"name": "A", "expression": "volume"}, {"name": "a", "expression": "weight"}]),
             "orientation.user_data[1].name", "orientation.name_taken")
    # and an expression the evaluator accepts
    _refused(_written(user_data=[{"name": "A", "expression": "volume +"}]), "orientation.user_data[0].expression",
             "expression.syntax")
    _refused(_written(user_data=[{"name": "A", "expression": "__import__('os')"}]),
             "orientation.user_data[0].expression", "expression.function")


def test_rf19_the_part_changes_no_result_of_the_model():
    """Decision 28: no wedge depends on the settings of the sweep: they are out of the fingerprint of the model."""

    project = default_project("metric_kpa")
    changed = project.with_section("orientation", Orientation(axis="trend", all_combinations=True))
    assert model_fingerprint(changed) == model_fingerprint(project)


def test_rf19_a_file_of_version_12_opens_with_the_default_sweep():
    """Decision 28: the format 13 adds the part; a file of version 12 opens with its defaults and the settings of the
    analyses keep their boxes (the sweep has none)."""

    from pathlib import Path

    from _fakes import UNIT_KEYS

    from ogr_infrablock.core.project import fileformat

    data = Path(__file__).resolve().parent / "data"
    loaded = fileformat.from_bytes((data / "format_v12.ogrib").read_bytes(), UNIT_KEYS)
    assert loaded.converted_from == 12 and fileformat.CURRENT_VERSION >= 13  # spec 014 raised it to 14
    assert loaded.project.section("orientation") == Orientation()
    assert "orientation" not in loaded.project.section("settings").analyses
    again = fileformat.to_bytes(loaded.project, loaded.results, "0.0.0", "0.0.0")
    assert again == (data / "format_v14.ogrib").read_bytes()
