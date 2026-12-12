# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The summaries of a probabilistic result (spec 012, RF-10, RF-13, RF-14, RF-16, RF-18, RF-20 to RF-25; plan, «Los
resúmenes»).

The result of the engine keeps, per sample, the data of each segment and of each end wedge (``engine``). Here: the
values of a datum in a place (one segment, several —the critical one of each sample: decision 28— or an end wedge) or of
an input column; which samples are valid there and which fail (decision 18); the value at a percentile and its sample
(decisions 21, 22, 24); the probability view (RF-14); the statistics with the samples left out (RF-23, OGR-CoreBlock 010
``value_statistics``); the histogram, the best fit and the density of an input (RF-20, RF-21; ``histogram``,
``best_fit``, ``distribution_density``); the scatter with its regression line (RF-22) and the sample nearest a point
(RF-18). Values in internal units (kPa, m, kN; factors of safety without unit; the inputs in theirs).
"""

from __future__ import annotations

import math

import numpy as np
from ogr_coreblock.statistics import DISTRIBUTIONS, Distribution, best_fit, distribution_density, histogram, \
    value_statistics

from ogr_infrablock.core.messages import FieldError, say
from ogr_infrablock.core.probabilistic.engine import END_DATA, ENDS, SEGMENT_DATA
from ogr_infrablock.core.probabilistic.model import KINDS

#: RF-14: the data of the probability view, in the order of the panel
VIEW_DATA = ("pressure", "depth", "weight", "fs", "probability")
#: the data of a place (RF-20, decision 27)
PLACE_DATA = SEGMENT_DATA
#: the largest of each datum is the critical one, but the factor of safety, whose least is
_LARGEST = {"pressure": True, "depth": True, "weight": True, "fs": False}


def _check_datum(datum: str, allowed: tuple[str, ...], path: str = "datum") -> None:
    if datum not in allowed:
        raise FieldError("field.choice", path, found=datum, allowed=", ".join(allowed))


def check_segments(result: dict, segments, path: str = "segments") -> list[int]:
    count = int(result["segment_count"])
    numbers = [int(s) for s in segments]
    if not numbers:
        raise FieldError("probabilistic.location", path)
    for number in numbers:
        if not 1 <= number <= count:
            raise FieldError("probabilistic.no_segment", path, number=number, count=count)
    return numbers


def _segment_array(result: dict, datum: str) -> np.ndarray:
    return np.asarray(result["segments"][datum], dtype=float)


def place_values(result: dict, datum: str, segments=None, end: str | None = None) -> tuple[np.ndarray, np.ndarray,
                                                                                            np.ndarray]:
    """RF-13, RF-20 (decisions 18, 21, 28): per sample, the value of ``datum`` in the place, whether a valid wedge is
    there and whether it fails. Several segments: the critical value of each sample among them (the largest, the least
    factor of safety). NaN where there is no value (no wedge, or a pressure that cannot be reached)."""

    _check_datum(datum, PLACE_DATA)
    design = float(result["design_fs"])
    if end is not None:
        if end not in ENDS:
            raise FieldError("field.choice", "end", found=end, allowed=", ".join(ENDS))
        data = result["ends"][end]
        fs = np.asarray(data["fs"], dtype=float)
        values = np.asarray(data[datum], dtype=float)
        valid = ~np.isnan(fs)
        return values, valid, valid & (fs < design)
    numbers = check_segments(result, segments if segments is not None else ())
    columns = [n - 1 for n in numbers]
    depth = _segment_array(result, "depth")[:, columns]
    fs = _segment_array(result, "fs")[:, columns]
    raw = _segment_array(result, datum)[:, columns]
    present = ~np.isnan(depth)
    valid = present.any(axis=1)
    failed = (present & (fs < design)).any(axis=1)
    with np.errstate(all="ignore"):
        if _LARGEST[datum]:
            values = np.where(np.isnan(raw), -np.inf, raw).max(axis=1)
            values = np.where(np.isneginf(values), np.nan, values)
        else:
            values = np.where(np.isnan(raw), np.inf, raw).min(axis=1)
            values = np.where(valid, values, np.nan)
    return values, valid, failed


def input_values(result: dict, column: str) -> np.ndarray:
    """RF-20: the value of an input column in each sample (with every combination, that of its subsample)."""

    names = [c["name"] for c in result["columns"]]
    if column not in names:
        raise FieldError("probabilistic.no_column", "column", name=column)
    inputs = np.asarray(result["inputs"], dtype=float)
    return inputs[np.asarray(result["subsample"], dtype=int), names.index(column)]


def column_of(result: dict, column: str) -> dict:
    return next(c for c in result["columns"] if c["name"] == column)


# ------------------------------------------------------------ percentiles (decisions 21, 22, 24)


def at_percentile(values: np.ndarray, percentile: float, datum: str) -> float:
    """The value of the valid samples (not NaN) at ``percentile`` (linear interpolation between the sorted values,
    Hyndman and Fan 1996, definition 7, as OGR-CoreBlock); for a factor of safety, at 100 − ``percentile`` (decision 22),
    an infinitely stable one counted as infinite. NaN without valid samples."""

    if not 0.0 <= percentile <= 100.0:
        raise FieldError("field.between", "percentile", minimum="0", maximum="100")
    q = 100.0 - percentile if datum == "fs" else percentile
    ordered = np.sort(values[~np.isnan(values)])
    if ordered.size == 0:
        return math.nan
    position = q / 100.0 * (ordered.size - 1)
    low, high = int(math.floor(position)), int(math.ceil(position))
    a, b = ordered[low], ordered[high]
    if low == high or a == b:
        return float(a)
    if math.isinf(b):
        return math.inf
    return float(a + (position - low) * (b - a))


def sample_of(values: np.ndarray, value: float) -> int | None:
    """Decision 24: the first sample whose value is nearest ``value`` (None without valid samples)."""

    valid = ~np.isnan(values)
    if not valid.any() or math.isnan(value):
        return None
    if math.isinf(value):
        hits = np.flatnonzero(valid & (values == value))
        return int(hits[0]) if hits.size else None
    distance = np.where(valid & np.isfinite(values), np.abs(values - value), np.inf)
    return int(np.argmin(distance)) if np.isfinite(distance).any() else int(np.flatnonzero(valid)[0])


def _place_summary(values, valid, failed, datum, percentile) -> dict:
    count = len(valid)
    valid_count, failed_count = int(valid.sum()), int(failed.sum())
    value = at_percentile(values, percentile, datum) if datum != "probability" else failed_count / count
    sample = sample_of(values, value) if datum != "probability" else None
    return {"samples": count, "valid": valid_count, "failed": failed_count,
            "probability_of_failure": failed_count / count if count else math.nan,
            "probability_of_sliding": failed_count / valid_count if valid_count else math.nan,
            "value": value, "sample": sample}


def probability_view(result: dict, datum: str, percentile: float = 100.0) -> dict:
    """RF-10, RF-14, RF-16: for each segment and each end wedge, its samples, valid ones, failed ones, probabilities of
    failure and of sliding, the value of ``datum`` at ``percentile`` (the probability of failure has none) and the
    sample of that value."""

    _check_datum(datum, VIEW_DATA)
    place_datum = "fs" if datum == "probability" else datum
    rows = []
    for segment in range(1, int(result["segment_count"]) + 1):
        values, valid, failed = place_values(result, place_datum, [segment])
        rows.append({"segment": segment, **_place_summary(values, valid, failed, datum, percentile)})
    ends = {}
    for end in ENDS:
        values, valid, failed = place_values(result, place_datum, end=end)
        ends[end] = _place_summary(values, valid, failed, datum, percentile)
    return {"datum": datum, "percentile": percentile, "segments": rows, "ends": ends}


# ------------------------------------------------------------ statistics, histogram and fit (RF-20, RF-21, RF-23)


def statistics(values: np.ndarray) -> dict:
    """RF-20, RF-23: the statistics of the valid finite values (OGR-CoreBlock 010, ``value_statistics``) and how many
    were left out: the infinitely stable ones and those without a value."""

    result = value_statistics(values)
    first = {name: np.asarray(getattr(result, name)).reshape(-1)[0] for name in
             ("count", "valid_count", "finite_count", "infinite_count", "invalid_count", "mean", "std", "minimum",
              "maximum")}
    return {k: (int(v) if k.endswith("count") else float(v)) for k, v in first.items()}


def _density(kind: str, params, x: np.ndarray) -> np.ndarray:
    result = distribution_density(int(KINDS[kind]), np.asarray(params, dtype=float), x)
    return np.asarray(result.pdf, dtype=float).reshape(-1)


def histogram_data(values: np.ndarray, failed: np.ndarray | None = None, bins: int = 30, fit: bool = False,
                   distribution: dict | None = None) -> dict:
    """RF-20, RF-21: the histogram of the valid finite values (``bins`` intervals, 1 to 50 000), the counts of those
    that fail in each, the best fit of OGR-CoreBlock 010 (``fit``) or the density of the input ``distribution``, both
    as the expected count at the centre of each interval (to be drawn over the bars), the statistics and ``notes``
    (messages as the API gives them). A range OGR-CoreBlock cannot divide into intervals has no bars and no fit, and
    says so (decision 41); a constant variable (:func:`_constant`) has no fit, and says so when one was asked for
    (decision 42)."""

    if isinstance(bins, bool) or not isinstance(bins, (int, np.integer)) or not 1 <= bins <= 50_000:
        raise FieldError("probabilistic.whole", "bins", minimum="1", maximum="50000")
    stats = statistics(values)
    out = {"statistics": stats, "edges": [], "counts": [], "failed": [], "fit": None, "curve": [], "notes": []}
    finite = np.isfinite(values)
    if not finite.any():
        return out
    drawn = histogram(values, bins=int(bins))
    if not bool(np.asarray(drawn.valid).reshape(-1)[0]):
        # decision 41: HISTOGRAM_RANGE_INVALID (OGR-CoreBlock v0.1.5) gives NaN edges; no bars, and no fit to draw
        # over them (best_fit of v0.1.5 raises on a range that overflows)
        out["notes"].append(say("probabilistic.histogram_range").as_dict())
        return out
    edges = np.asarray(drawn.edges).reshape(-1)
    counts = np.asarray(drawn.counts).reshape(-1)
    out["edges"], out["counts"] = edges.tolist(), counts.tolist()
    if failed is not None:
        failed_counts, _ = np.histogram(values[finite & failed], bins=edges)
        out["failed"] = failed_counts.tolist()
    centres = (edges[:-1] + edges[1:]) / 2.0
    width = float(edges[1] - edges[0])
    total = int(finite.sum())
    if fit and _constant(values[finite]):
        # decision 42: best_fit gives "normal" with a deviation of 1e-16 for values equal but in the last digits
        out["fit"] = {"kind": DISTRIBUTIONS[Distribution.NONE].key,
                      "params": [float(np.mean(values[finite])), 0.0, 0.0, 0.0], "statistic": math.nan}
        out["notes"].append(say("probabilistic.constant_values").as_dict())
    elif fit:
        best = best_fit(values)
        kind = Distribution(int(np.asarray(best.kind).reshape(-1)[0]))
        params = np.asarray(best.params).reshape(-1, 4)[0].tolist()
        statistic = np.asarray(best.statistic).reshape(1, -1)[0]
        key = DISTRIBUTIONS[kind].key
        out["fit"] = {"kind": key, "params": params,
                      "statistic": float(np.nanmin(statistic)) if np.isfinite(statistic).any() else math.nan}
        if kind != Distribution.NONE:
            out["curve"] = (_density(key, params, centres) * width * total).tolist()
    elif distribution is not None and distribution["kind"] != "none":
        out["curve"] = (_density(distribution["kind"], distribution["params"], centres) * width * total).tolist()
    return out


def _constant(values: np.ndarray) -> bool:
    """Decision 42: whether the finite ``values`` are all equal to the last figures of a float, their range no more
    than 1e-12 times the largest of their magnitudes and 1 (OGR SupraBlock's rule, its spec 014 RF-8, so that both
    programs say the same). A range that overflows is not constant."""

    low, high = float(np.min(values)), float(np.max(values))
    with np.errstate(over="ignore"):
        return high - low <= 1e-12 * max(abs(low), abs(high), 1.0)


def cumulative_data(values: np.ndarray) -> dict:
    """RF-22: the sorted valid finite values and the probability of each being not exceeded, (i + 1)/n."""

    ordered = np.sort(values[np.isfinite(values)])
    n = ordered.size
    return {"values": ordered.tolist(), "probabilities": ((np.arange(n) + 1) / n).tolist() if n else [],
            "statistics": statistics(values)}


def scatter_data(x: np.ndarray, y: np.ndarray) -> dict:
    """RF-22: the samples with both values finite, Pearson's correlation coefficient and the least-squares line
    y = α + β x (decision 30); NaN where they are not defined (fewer than two points, a constant one)."""

    both = np.isfinite(x) & np.isfinite(y)
    xs, ys = x[both], y[both]
    r = alpha = beta = math.nan
    if xs.size >= 2 and np.ptp(xs) > 0.0:
        beta, alpha = (float(v) for v in np.polyfit(xs, ys, 1))
        if np.ptp(ys) > 0.0:
            r = float(np.corrcoef(xs, ys)[0, 1])
    return {"samples": np.flatnonzero(both).tolist(), "x": xs.tolist(), "y": ys.tolist(), "correlation": r,
            "alpha": alpha, "beta": beta}


def nearest(values: np.ndarray, value: float, y: np.ndarray | None = None, y_value: float | None = None,
            x_scale: float = 1.0, y_scale: float = 1.0) -> int | None:
    """RF-18 (decision 25): the sample nearest a point of a chart: in a histogram or a cumulative, the one of value
    nearest ``value``; in a scatter, the nearest in the scale of the axes (``x_scale``, ``y_scale``: their spans)."""

    if y is None:
        return sample_of(np.where(np.isfinite(values), values, np.nan), value)
    both = np.isfinite(values) & np.isfinite(y)
    if not both.any():
        return None
    distance = np.hypot((values - value) / (x_scale or 1.0), (y - y_value) / (y_scale or 1.0))
    return int(np.argmin(np.where(both, distance, np.inf)))


# ------------------------------------------------------------ the tables of the CSV (RF-24, decision 34)


def samples_table(result: dict) -> tuple[list[tuple[str, str | None, dict | None]], list[list[float]]]:
    """RF-24: the columns (key, quantity, English text with its fields or None) and one row per sample: its number (from
    1), its combination and subsample with every combination, the inputs and, per segment and per end wedge, the four
    data. Internal units."""

    combos = len(result["combinations"]) > 1
    header: list[tuple[str, str | None, dict | None]] = [("sample", None, None)]
    if combos:
        header += [("combination", None, None), ("subsample", None, None)]
    header += [(c["name"], c["quantity"], c["text"]) for c in result["columns"]]
    quantities = {"pressure": "stress", "depth": "length", "weight": "force", "fs": None}
    count = int(result["segment_count"])
    header += [("segment " + str(s) + " " + d, quantities[d], None) for s in range(1, count + 1) for d in SEGMENT_DATA]
    header += [(e + " " + d, quantities[d], None) for e in ENDS for d in END_DATA]
    inputs = np.asarray(result["inputs"], dtype=float)
    segments = np.stack([_segment_array(result, d) for d in SEGMENT_DATA], axis=2) if count else None
    rows = []
    for job in range(int(result["samples"])):
        sub = int(result["subsample"][job])
        row: list[float] = [job + 1]
        if combos:
            row += ["-".join(str(j) for j in result["combinations"][result["combination"][job]]), sub + 1]
        row += inputs[sub].tolist() if inputs.size else []
        if segments is not None:
            row += segments[job].reshape(-1).tolist()
        row += [result["ends"][e][d][job] for e in ENDS for d in END_DATA]
        rows.append(row)
    return header, rows
