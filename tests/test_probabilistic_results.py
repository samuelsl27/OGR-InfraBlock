# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 012, RF-10, RF-13, RF-14, RF-16, RF-18, RF-20 to RF-25: the summaries of a probabilistic result, on a result
small enough to count by hand."""

from __future__ import annotations

import math

import numpy as np

from ogr_infrablock.core.messages import FieldError
from ogr_infrablock.core.probabilistic.results import (
    at_percentile,
    cumulative_data,
    histogram_data,
    input_values,
    nearest,
    place_values,
    probability_view,
    samples_table,
    sample_of,
    scatter_data,
    statistics,
)

NAN, INF = math.nan, math.inf


def _result() -> dict:
    """Four samples, two segments, design FS 1. Segment 1: a wedge in samples 1, 3 and 4 (FS 0.5, stable, 2); segment
    2: in samples 3 and 4 (FS 0.8 and 3; the pressure of the last one cannot be reached). The near end wedge fails in
    sample 2."""

    return {"seed": 10116, "method": "latin_hypercube", "samples": 4, "per_combination": 4, "segment_count": 2,
            "design_fs": 1.0, "combinations": [[1, 2, 3]], "combination": [0, 0, 0, 0], "subsample": [0, 1, 2, 3],
            "columns": [{"name": "property:p1:friction_angle", "quantity": None,
                         "text": {"template": "{datum} ({property})", "fields": {}},
                         "distribution": {"kind": "normal", "params": [35.0, 5.0, 15.0, 15.0]}}],
            "inputs": [[30.0], [35.0], [40.0], [45.0]],
            "segments": {"depth": [[1.0, NAN], [NAN, NAN], [2.0, 3.0], [1.0, 1.0]],
                         "fs": [[0.5, NAN], [NAN, NAN], [INF, 0.8], [2.0, 3.0]],
                         "pressure": [[10.0, NAN], [NAN, NAN], [0.0, 5.0], [0.0, NAN]],
                         "weight": [[100.0, NAN], [NAN, NAN], [200.0, 50.0], [100.0, 40.0]]},
            "ends": {"near": {"fs": [1.5, 0.9, NAN, 2.0], "pressure": [0.0, 3.0, NAN, 0.0],
                              "depth": [1.0, 1.0, NAN, 1.0], "weight": [10.0, 10.0, NAN, 10.0]},
                     "far": {"fs": [NAN] * 4, "pressure": [NAN] * 4, "depth": [NAN] * 4, "weight": [NAN] * 4}},
            "failed": [False] * 4, "notes": []}


def _same(a, b) -> bool:
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    return a.shape == b.shape and bool(np.all((a == b) | (np.isnan(a) & np.isnan(b))))


def test_rf13_rf18_the_values_of_a_place_with_its_valid_and_failed_samples():
    result = _result()
    values, valid, failed = place_values(result, "fs", [1])
    assert _same(values, [0.5, NAN, INF, 2.0]) and valid.tolist() == [True, False, True, True]
    assert failed.tolist() == [True, False, False, False]
    # decision 28: several segments, the critical value of each sample (the least FS, the largest pressure)
    values, valid, failed = place_values(result, "fs", [1, 2])
    assert _same(values, [0.5, NAN, 0.8, 2.0]) and failed.tolist() == [True, False, True, False]
    values, _, _ = place_values(result, "pressure", [1, 2])
    assert _same(values, [10.0, NAN, 5.0, 0.0])
    values, valid, failed = place_values(result, "fs", end="near")
    assert valid.tolist() == [True, True, False, True] and failed.tolist() == [False, True, False, False]
    assert _same(input_values(result, "property:p1:friction_angle"), [30.0, 35.0, 40.0, 45.0])
    for call, code in ((lambda: place_values(result, "fs", [3]), "probabilistic.no_segment"),
                       (lambda: place_values(result, "fs", []), "probabilistic.location"),
                       (lambda: place_values(result, "volume", [1]), "field.choice"),
                       (lambda: input_values(result, "J9.dip"), "probabilistic.no_column")):
        try:
            call()
        except FieldError as error:
            assert error.said.code == code, error.said.code
        else:
            raise AssertionError(code)


def test_rf14_rf22_percentiles_the_factor_of_safety_reversed_with_the_stable_ones_infinite():
    fs = np.array([0.5, NAN, INF, 2.0])
    assert at_percentile(fs, 100.0, "fs") == 0.5  # the least
    assert at_percentile(fs, 50.0, "fs") == 2.0  # the median of 0.5, 2, ∞
    assert at_percentile(fs, 0.0, "fs") == INF  # the largest: stable
    assert at_percentile(fs, 40.0, "fs") == INF  # between 2 and ∞
    pressure = np.array([10.0, NAN, 0.0, 0.0])
    assert at_percentile(pressure, 100.0, "pressure") == 10.0 and at_percentile(pressure, 0.0, "pressure") == 0.0
    assert math.isclose(at_percentile(pressure, 75.0, "pressure"), 5.0)
    assert math.isnan(at_percentile(np.array([NAN, NAN]), 50.0, "depth"))
    assert sample_of(pressure, 10.0) == 0 and sample_of(pressure, 0.4) == 2 and sample_of(fs, INF) == 2
    try:
        at_percentile(fs, 101.0, "fs")
    except FieldError as error:
        assert error.path == "percentile"
    else:
        raise AssertionError("a percentile of 101 was accepted")


def test_rf10_rf14_the_probability_view_of_each_segment_and_end_wedge():
    result = _result()
    view = probability_view(result, "pressure", 100.0)
    first, second = view["segments"]
    assert (first["samples"], first["valid"], first["failed"]) == (4, 3, 1)
    assert first["probability_of_failure"] == 0.25 and math.isclose(first["probability_of_sliding"], 1 / 3)
    assert first["value"] == 10.0 and first["sample"] == 0
    assert (second["valid"], second["failed"], second["value"], second["sample"]) == (2, 1, 5.0, 2)
    near = view["ends"]["near"]
    assert (near["valid"], near["failed"], near["probability_of_failure"]) == (3, 1, 0.25)
    assert math.isclose(near["probability_of_sliding"], 1 / 3)
    assert view["ends"]["far"]["valid"] == 0 and math.isnan(view["ends"]["far"]["probability_of_sliding"])
    assert probability_view(result, "fs", 100.0)["segments"][1]["value"] == 0.8
    assert probability_view(result, "probability")["segments"][0]["value"] == 0.25
    assert probability_view(result, "depth", 50.0)["segments"][0]["value"] == 1.0


def test_rf20_rf23_the_statistics_leave_out_the_stable_ones_and_those_without_a_wedge():
    stats = statistics(np.array([0.5, NAN, INF, 2.0]))
    assert (stats["count"], stats["valid_count"], stats["finite_count"], stats["infinite_count"],
            stats["invalid_count"]) == (4, 3, 2, 1, 1)
    assert stats["mean"] == 1.25 and stats["minimum"] == 0.5 and stats["maximum"] == 2.0
    assert math.isclose(stats["std"], math.sqrt(((0.5 - 1.25) ** 2 + (2 - 1.25) ** 2) / 1))


def test_rf20_rf21_histogram_with_failed_ones_best_fit_and_input_density():
    rng = np.random.default_rng(3)
    values = rng.lognormal(math.log(10.0), 0.3, 400)
    failed = values > 15.0
    data = histogram_data(values, failed, bins=20, fit=True)
    assert len(data["edges"]) == 21 and sum(data["counts"]) == 400 and sum(data["failed"]) == int(failed.sum())
    assert data["fit"]["kind"] == "lognormal" and len(data["curve"]) == 20 and data["notes"] == []
    assert abs(sum(data["curve"]) - 400) < 40  # the expected counts of the fit add up to about the samples
    normal = rng.normal(35.0, 5.0, 400)
    data = histogram_data(np.clip(normal, 20, 50), bins=10, distribution={"kind": "normal",
                                                                          "params": [35.0, 5.0, 15.0, 15.0]})
    assert data["fit"] is None and abs(sum(data["curve"]) - 400) < 40
    empty = histogram_data(np.array([NAN, INF]), bins=5)
    assert empty["edges"] == [] and empty["statistics"]["infinite_count"] == 1
    for bad in (0, 50_001, 2.5):
        try:
            histogram_data(values, bins=bad)
        except FieldError as error:
            assert error.path == "bins"
        else:
            raise AssertionError(bad)


# ------------------------------------------------------------ correction of 2026-12-12 (decisions 41, 42)
# The cases of OGR-CoreBlock's notice of its v0.1.5 (../../Promps/2026_12_12_coreblock_avisa_infrablock_v0.1.5.md).


def _codes(data: dict) -> list[str]:
    return [note["code"] for note in data["notes"]]


def test_decision41_a_range_that_cannot_be_divided_has_no_bars_and_says_so():
    values = np.array([1e17, 1e17 + 16.0])
    for failed in (None, np.array([True, False])):
        data = histogram_data(values, failed, bins=30)
        # no NaN edges, no counts of zero: no bars at all, and why
        assert data["edges"] == [] and data["counts"] == [] and data["failed"] == [] and data["curve"] == []
        assert _codes(data) == ["probabilistic.histogram_range"]
        assert data["notes"][0]["message"] == "The range of the values cannot be divided into intervals: no histogram " \
                                              "is drawn"
        # the statistics do not depend on the intervals
        assert data["statistics"]["finite_count"] == 2 and data["statistics"]["minimum"] == 1e17
    # a range that overflows: no bars, so no fit drawn over them (best_fit of v0.1.5 would raise here), but the
    # statistics and the cumulative
    wide = np.array([-1.5e308, 1.5e308, 0.0])
    data = histogram_data(wide, bins=30, fit=True)
    assert data["edges"] == [] and data["curve"] == [] and _codes(data) == ["probabilistic.histogram_range"]
    assert data["fit"] is None and data["statistics"]["maximum"] == 1.5e308
    assert histogram_data(values, bins=30, fit=True)["fit"] is None
    # a histogram that can be drawn says nothing
    assert histogram_data(np.array([1.0, 2.0, 3.0]), bins=3)["notes"] == []


def test_decision42_values_equal_but_in_the_last_digits_have_no_fit_and_say_so():
    v = 0.7002075382097
    values = np.array([v, v + 2e-16, v])
    failed = np.array([True, False, True])
    # without the fit: the histogram of OGR-CoreBlock v0.1.5 (half a unit on each side), nothing to say
    data = histogram_data(values, failed, bins=30)
    assert math.isclose(data["edges"][0], v - 0.5) and math.isclose(data["edges"][-1], v + 0.5)
    assert sum(data["counts"]) == 3 and sum(data["failed"]) == 2 and data["notes"] == [] and data["fit"] is None
    # with the fit: none (best_fit says "normal" with a deviation of 1e-16 and a curve of zeros), and why
    data = histogram_data(values, failed, bins=30, fit=True)
    assert data["fit"]["kind"] == "none" and data["curve"] == []
    assert math.isclose(data["fit"]["params"][0], v) and data["fit"]["params"][1:] == [0.0, 0.0, 0.0]
    assert math.isnan(data["fit"]["statistic"])
    assert _codes(data) == ["probabilistic.constant_values"]
    assert data["notes"][0]["message"] == "All the values are equal: no distribution is fitted"
    # exactly equal, and in kN (the rule is relative): the same
    for same in (np.full(5, 0.7), np.array([1234.5, 1234.5 * (1 + 5e-13)])):
        data = histogram_data(same, bins=10, fit=True)
        assert data["fit"]["kind"] == "none" and _codes(data) == ["probabilistic.constant_values"]
    # a dispersion that means something is fitted
    data = histogram_data(np.array([1234.5, 1234.5 * (1 + 1e-9), 1234.5 * (1 + 2e-9)]), bins=3, fit=True)
    assert "probabilistic.constant_values" not in _codes(data)
    # around zero the scale is 1: 1e-13 apart is constant, 1e-6 apart is not
    assert _codes(histogram_data(np.array([0.0, 1e-13]), bins=2, fit=True)) == ["probabilistic.constant_values"]
    assert "probabilistic.constant_values" not in _codes(histogram_data(np.array([0.0, 1e-6, 2e-6]), bins=2,
                                                                         fit=True))


def test_rf22_rf18_cumulative_scatter_and_the_nearest_sample():
    data = cumulative_data(np.array([3.0, NAN, 1.0, INF, 2.0]))
    assert data["values"] == [1.0, 2.0, 3.0] and data["probabilities"] == [1 / 3, 2 / 3, 1.0]
    x = np.array([0.0, 1.0, 2.0, NAN, 4.0])
    y = 1.0 + 2.0 * x
    scatter = scatter_data(x, y)
    assert scatter["samples"] == [0, 1, 2, 4] and math.isclose(scatter["correlation"], 1.0)
    assert math.isclose(scatter["alpha"], 1.0) and math.isclose(scatter["beta"], 2.0)
    assert math.isnan(scatter_data(np.array([1.0]), np.array([2.0]))["correlation"])
    assert nearest(np.array([1.0, 5.0, NAN, 9.0]), 6.2) == 1
    assert nearest(x, 2.1, y, 9.0, x_scale=4.0, y_scale=8.0) == 4  # (4, 9) is nearer (2.1, 9) than (2, 5) in scale


def test_rf24_the_table_of_the_samples():
    header, rows = samples_table(_result())
    keys = [key for key, _, _ in header]
    assert keys[:2] == ["sample", "property:p1:friction_angle"] and keys[2:6] == [
        "segment 1 pressure", "segment 1 depth", "segment 1 weight", "segment 1 fs"]
    assert keys[-1] == "far weight" and len(keys) == 2 + 8 + 8
    assert dict((k, q) for k, q, _ in header)["segment 2 pressure"] == "stress"
    assert rows[0][:6] == [1, 30.0, 10.0, 1.0, 100.0, 0.5] and len(rows) == 4
    combined = {**_result(), "combinations": [[1, 2, 3], [1, 2, 4]], "combination": [0, 0, 1, 1],
                "subsample": [0, 1, 0, 1], "inputs": [[30.0], [35.0]]}
    header, rows = samples_table(combined)
    assert [k for k, _, _ in header][:4] == ["sample", "combination", "subsample", "property:p1:friction_angle"]
    assert rows[2][:4] == [3, "1-2-4", 1, 30.0]
