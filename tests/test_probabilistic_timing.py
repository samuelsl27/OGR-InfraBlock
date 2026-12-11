# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 012, validation and non-functional requirements: the tutorial of the probabilistic analysis of the reference
program (rule 1; its numbers in its captures 092 and 097, ``../Referencias/``) with its 1000 samples, and the analytic
distribution of the factor of safety with only φ random, both with the group of processes; 1000 samples of the
tutorial in less than 40 s (decision 17).

Timing tests of the runner of OGR-CoreBlock: they run at the end, on their own, each in a Python of its own (the group
of processes starts from it)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

TIMED = ("test_the_tutorial_of_the_reference_with_1000_samples_in_less_than_40_s",
         "test_with_only_phi_random_the_factor_of_safety_has_the_transformed_distribution")
TESTS = Path(__file__).resolve().parent

SCRIPT = """
import json, sys, time
sys.path.insert(0, {tests!r})
from dataclasses import replace
import numpy as np
from _wedge_projects import probabilistic_tutorial, sliding_square, with_probabilistic
from ogr_infrablock.core.probabilistic.engine import run
from ogr_infrablock.core.probabilistic.model import Dist
from ogr_infrablock.core.probabilistic.results import histogram_data, place_values, probability_view
from ogr_infrablock.core.wedges.compute import compute_wedges

if __name__ == "__main__":
    case = {case!r}
    if case == "tutorial":
        project = probabilistic_tutorial(1000)
        began = time.perf_counter()
        result = run(project)
        seconds = time.perf_counter() - began
        pressure, valid, _ = place_values(result, "pressure", [9])
        fit = histogram_data(pressure, bins=30, fit=True)["fit"]["kind"]
        view = probability_view(result, "probability")
        mean = {{w.number: (w.fs, w.weight) for w in compute_wedges(project).wedges}}
        print(json.dumps({{"seconds": seconds, "mean": float(np.nanmean(pressure)),
                          "std": float(np.nanstd(pressure, ddof=1)), "valid": int(valid.sum()), "fit": fit,
                          "near": view["ends"]["near"]["value"], "far": view["ends"]["far"]["value"],
                          "wedges": mean, "notes": result["notes"]}}))
    else:
        project = sliding_square()
        joints = project.section("joints")
        prop = replace(joints.properties[0], distributions={{"friction_angle": Dist("normal", 5.0, 15.0, 15.0)}})
        project = with_probabilistic(project.with_section("joints", replace(joints, properties=(prop,))), samples=1000)
        result = run(project)
        fs = np.array(result["segments"]["fs"])[:, 3]  # segment 4: the wedge sliding on J2
        phi = np.array(result["inputs"])[:, 0]
        print(json.dumps({{"fs": fs.tolist(), "phi": phi.tolist(),
                          "mean_fs": compute_wedges(project).wedge(6).fs}}))
"""


def _run(case: str) -> dict:
    environment = {**os.environ, "QT_QPA_PLATFORM": "offscreen"}
    script = SCRIPT.format(tests=str(TESTS), case=case)
    done = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True, env=environment, timeout=600,
                          cwd=str(TESTS.parent))
    assert done.returncode == 0, done.stderr[-3000:]
    return json.loads(done.stdout.strip().splitlines()[-1])


def test_the_tutorial_of_the_reference_with_1000_samples_in_less_than_40_s():
    data = _run("tutorial")
    # the mean wedges are those of its panel (capture 092): floor [1] stable, 0.691 MN; floor [3] FS 13.258, 0.628 MN
    wedges = {int(k): v for k, v in data["wedges"].items()}
    assert wedges[1][0] == float("inf") and round(wedges[1][1] / 1000, 3) == 0.691
    assert round(wedges[3][0], 3) == 13.258 and round(wedges[3][1] / 1000, 3) == 0.628
    # segment 9 (the crown), capture 097: mean 0.01129 MPa within three standard errors, deviation 0.00356 MPa within
    # 10 %, a lognormal best fit; a wedge on it in every sample
    assert data["valid"] == 1000
    error = data["std"] / 1000 ** 0.5
    assert abs(data["mean"] - 11.29) <= 3 * error, data["mean"]
    assert abs(data["std"] - 3.56) <= 0.356, data["std"]
    assert data["fit"] == "lognormal"
    # the end wedges never fail (capture 092: «Near End Wedge Probability of Failure=0», «Far End… =0»)
    assert data["near"] == 0.0 and data["far"] == 0.0
    assert not any(n["code"] == "probabilistic.serial" for n in data["notes"])
    assert data["seconds"] < 40.0, f"1000 samples took {data['seconds']:.1f} s"


def test_with_only_phi_random_the_factor_of_safety_has_the_transformed_distribution():
    """FS = tan φ / tan φ̄ · FS̄ (without cohesion): its distribution function is that of φ at atan(FS · tan φ̄ / FS̄);
    the Kolmogorov-Smirnov test of the 1000 factors of safety against it (Massey 1951) does not reject it (p > 0.05)."""

    import math

    import numpy as np
    from ogr_coreblock.statistics import Distribution, distribution_density
    from scipy.stats import kstest

    data = _run("phi")
    fs = np.array(data["fs"])
    mean_fs = data["mean_fs"]

    def cdf(x):
        phi = np.degrees(np.arctan(np.asarray(x) * math.tan(math.radians(35.0)) / mean_fs))
        result = distribution_density(int(Distribution.NORMAL), np.array([35.0, 5.0, 15.0, 15.0]), phi)
        return np.asarray(result.cdf, dtype=float).reshape(-1)

    assert np.allclose(fs, mean_fs * np.tan(np.radians(data["phi"])) / math.tan(math.radians(35.0)), rtol=1e-9)
    assert kstest(fs, cdf).pvalue > 0.05
