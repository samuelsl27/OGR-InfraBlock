# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 012, RF-9 to RF-13 and its validation: the engine of the probabilistic analysis — the samples of the
variables, the wedges of each, the data per segment and per end wedge."""

from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
from _wedge_projects import probabilistic_tutorial, quick_start, sliding_square, with_probabilistic

from ogr_infrablock.core.messages import FieldError
from ogr_infrablock.core.probabilistic.engine import _extract, compute_sample, run
from ogr_infrablock.core.probabilistic.model import Dist
from ogr_infrablock.core.wedges.compute import compute_wedges


def _phi_only(samples: int = 40, **settings):
    """The square with φ normal 35°/5° within ±15° and nothing else random."""

    project = sliding_square()
    joints = project.section("joints")
    prop = replace(joints.properties[0], distributions={"friction_angle": Dist("normal", 5.0, 15.0, 15.0)})
    return with_probabilistic(project.with_section("joints", replace(joints, properties=(prop,))), samples=samples,
                              **settings)


def _same(a, b) -> bool:
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    return a.shape == b.shape and bool(np.all((a == b) | (np.isnan(a) & np.isnan(b))))


def test_rnf_a_sample_with_the_mean_values_is_the_deterministic_model():
    project = probabilistic_tutorial()
    columns = ["J1.dip", "J1.dip_direction", "J2.dip", "J2.dip_direction", "J3.dip", "J3.dip_direction",
               "property:p1:friction_angle"]
    means = [45.0, 180.0, 45.0, 60.0, 45.0, 300.0, 35.0]
    segments, ends, failed = compute_sample(project, columns, means, (1, 2, 3), 17, True)
    expected_segments, expected_ends = _extract(compute_wedges(project), 17, True)
    assert not failed and _same(segments, expected_segments) and _same(ends, expected_ends)
    # the data of a segment are those of spec 005 (the largest apex height, weight and pressure)
    deterministic = compute_wedges(project).segments
    for row, segment in zip(segments, deterministic):
        if segment["wedges"]:
            assert row[1] == segment["apex_height"] and row[2] == segment["weight"]
        else:
            assert np.isnan(row).all()
    assert ends[0, 0] == compute_wedges(project).wedge(9).fs  # near end: FS 11.318 in the reference


def test_rnf_with_only_phi_random_each_factor_of_safety_scales_with_its_tangent():
    """Validation (analytic): without cohesion, tension, water or support, every factor of safety is proportional to
    tan φ (Hoek and Bray 1981: FS = Σ Nᵢ tan φ / D), so FS = tan φ / tan φ̄ · FS̄ in every sample."""

    project = _phi_only()
    result = run(project, workers=1)
    assert result["samples"] == 40 and result["seed"] == 10116 and result["method"] == "latin_hypercube"
    assert [c["name"] for c in result["columns"]] == ["property:p1:friction_angle"]
    phi = np.array(result["inputs"])[:, 0]
    assert phi.min() >= 20.0 and phi.max() <= 50.0
    mean, _ = _extract(compute_wedges(project), 4, True)
    fs = np.array(result["segments"]["fs"])
    for segment in (1, 3):  # segments 2 and 4: the two sliding wedges
        expected = mean[segment, 3] * np.tan(np.radians(phi)) / np.tan(np.radians(35.0))
        assert np.allclose(fs[:, segment], expected, rtol=1e-9, atol=0.0)
    assert np.all(fs[:, 2] == 0.0) and np.all(np.isinf(fs[:, 0]))  # the roof falls, the floor is stable
    # the weights and depths do not change with φ
    assert np.all(np.array(result["segments"]["weight"])[:, 1] == mean[1, 2])
    assert result["failed"] == [False] * 40 and result["design_fs"] == 1.0


def test_rf12_a_scaled_wedge_counts_as_the_largest_on_each_segment_or_on_the_whole_largest_wedge():
    """Decision 46 (the change of 2026-12-18, which replaces decision 20): with the box, each segment of a scaled wedge
    takes the largest wedge of its code scaled to the limits that rests on it; without it, the scaled wedge of the
    deterministic analysis counts on every segment of the largest wedge."""

    from ogr_infrablock.core.joints.model import Continuity

    project = quick_start()
    joints = project.section("joints")
    props = tuple(replace(p, continuity=Continuity("persistence", 6.0)) for p in joints.properties)
    project = project.with_section("joints", replace(joints, properties=props))
    wedges = compute_wedges(project, positions=True)
    roof = wedges.wedge(8)
    # the thin parts measured by the core (spec 005, decision 17, change of 2026-12-21; OGR-CoreBlock v0.1.23): the
    # scaled roof wedge goes from a factor of 0.65279 to 0.65297 and no longer touches segment 7
    assert roof.scale_factor < 1.0 and roof.segments == (8, 9, 10, 11, 12)
    assert roof.extent_segments == (5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15)
    placed = {s: w for w in wedges.positions if w.number == 8 for s in w.placed_on}
    assert set(placed) == set(roof.extent_segments)
    located, _ = _extract(wedges, 17, True)
    anywhere, _ = _extract(wedges, 17, False)
    # segment 14: before the change nothing rested on it with the box; now the largest roof wedge that does
    assert 14 in placed[14].segments and placed[14].volume < roof.volume
    assert located[13, 1] >= placed[14].apex_height and located[13, 2] >= placed[14].weight
    assert anywhere[13, 1] == roof.apex_height and anywhere[13, 2] == roof.weight
    # no segment of the scaled roof wedge is left without data with the box
    assert not np.isnan(located[4:15, 2]).any()
    # without the positions (the deterministic analysis), the box counts the wedges where they rest
    plain, _ = _extract(compute_wedges(project), 17, True)
    assert np.isnan(plain[13, 1])
    unscaled = quick_start()
    assert compute_wedges(unscaled).wedge(8).extent_segments == compute_wedges(unscaled).wedge(8).segments
    assert compute_wedges(unscaled, positions=True).positions == ()


def test_decision46_a_result_with_the_box_from_before_the_change_is_out_of_date():
    from ogr_infrablock.core.probabilistic.analysis import fingerprint
    from ogr_infrablock.core.project.fingerprint import _digest, model_fingerprint
    from ogr_infrablock.core.project.sections import SECTIONS

    def before(project) -> str:  # the fingerprint of decision 33, as it was
        parts = {key: SECTIONS[key].write(project.section(key)) for key in ("joints", "probabilistic")}
        return _digest({"model": model_fingerprint(project), **parts})

    project = _phi_only(samples=4)
    assert project.section("probabilistic").location_scaling and fingerprint(project) != before(project)
    unticked = with_probabilistic(project, location_scaling=False)
    assert fingerprint(unticked) == before(unticked)


def test_rf3_a_random_seed_is_kept_in_the_result_and_said():
    project = _phi_only(samples=3, random_seed=True)
    result = run(project, workers=1)
    note = result["notes"][-1]
    assert note["code"] == "probabilistic.random_seed" and note["fields"]["seed"] == str(result["seed"])
    again = run(with_probabilistic(project, random_seed=False, seed=result["seed"]), workers=1)
    assert again["inputs"] == result["inputs"] and _same(again["segments"]["fs"], result["segments"]["fs"])


def test_without_any_variable_the_calculation_is_refused():
    try:
        run(with_probabilistic(sliding_square(), samples=5), workers=1)
    except FieldError as error:
        assert error.said.code == "probabilistic.no_variable"
    else:
        raise AssertionError("a calculation without variables was accepted")


def test_rf9_the_registered_analysis_computes_when_ticked_with_its_own_fingerprint():
    from ogr_infrablock.core.probabilistic.analysis import KEY, fingerprint
    from ogr_infrablock.core.project.compute import ANALYSES, compute
    from ogr_infrablock.core.project.document import Document, State

    analysis = ANALYSES[KEY]
    assert analysis.may_be_long and not analysis.default_on and analysis.name == "Probabilistic"
    project = _phi_only(samples=4)
    results = compute(project, keys=(KEY,))
    assert results[KEY].error is None and results[KEY].data["samples"] == 4
    assert results[KEY].model_fingerprint == fingerprint(project)
    document = Document(project)
    document.store(compute(project))
    states = document.states()  # spec 013 registers the sweep of orientations on demand: it is not computed here
    assert {k: states[k] for k in ("wedges", KEY)} == {"wedges": State.CURRENT, KEY: State.CURRENT}
    document.edit("Probabilistic settings", with_probabilistic(project, samples=8))
    states = document.states()
    assert {k: states[k] for k in ("wedges", KEY)} == {"wedges": State.CURRENT, KEY: State.STALE}
    # deterministic (unticked): the probabilistic result is not computed
    plain = with_probabilistic(project, on=False)
    assert KEY not in compute(plain)


# ------------------------------------------------------------ T7: every combination and the random offset


def test_rf11_every_combination_divides_the_samples_and_each_sample_keeps_its_combination():
    from ogr_infrablock.core.joints.model import Joint
    from ogr_infrablock.core.probabilistic.variables import sample_project

    project = _phi_only(samples=9, all_combinations=True)
    joints = project.section("joints")
    project = project.with_section("joints", replace(joints, joints=joints.joints + (Joint(30.0, 135.0, "p1"),)))
    result = run(project, workers=1)
    # four combinations of four joints: 9 // 4 = 2 samples of the variables, computed by each (decision 19)
    assert result["combinations"] == [[1, 2, 3], [1, 2, 4], [1, 3, 4], [2, 3, 4]]
    assert result["samples"] == 8 and result["per_combination"] == 2 and len(result["inputs"]) == 2
    assert result["combination"] == [0, 0, 1, 1, 2, 2, 3, 3] and result["subsample"] == [0, 1, 0, 1, 0, 1, 0, 1]
    sample = sample_project(project, ["property:p1:friction_angle"], result["inputs"][1], (1, 3, 4))
    expected, _ = _extract(compute_wedges(sample), 4, True)
    assert _same(np.array(result["segments"]["fs"])[5], expected[:, 3])
    try:
        run(with_probabilistic(project, samples=3), workers=1)
    except FieldError as error:
        assert error.said.code == "probabilistic.too_few_for_combinations" and error.said.fields["count"] == 4
    else:
        raise AssertionError("3 samples for 4 combinations were accepted")


def test_rf7_the_random_offset_of_a_pattern_is_uniform_up_to_its_spacing_and_moves_the_factor_of_safety():
    from ogr_infrablock.core.support.model import Pattern

    project = sliding_square()
    roof = Pattern(start=(10.0, 8.0), end=(0.0, 8.0), length=4.0, in_plane_spacing=1.5, out_of_plane_spacing=2.5)
    project = project.with_section("support", replace(project.section("support"), patterns=(roof,)))
    result = run(with_probabilistic(project, samples=8, random_bolt_offset=True), workers=1)
    offsets = np.array(result["inputs"])[:, 0]
    assert [c["name"] for c in result["columns"]] == ["offset:1"] and result["columns"][0]["quantity"] == "length"
    assert offsets.min() >= 0.0 and offsets.max() <= 2.5
    # Latin Hypercube: one sample in each eighth of [0, 2.5]
    assert sorted(np.floor(offsets / (2.5 / 8)).astype(int).tolist()) == list(range(8))
    roof_fs = np.array(result["segments"]["fs"])[:, 2]
    assert len(set(np.round(roof_fs, 9))) > 1  # rule 7: the offset moves the factor of safety of the roof wedge


# ------------------------------------------------------------ T8: processes, progress and Cancel


def test_rnf_several_processes_give_the_same_result_bit_for_bit():
    project = _phi_only(samples=24)
    alone = run(project, workers=1)
    shared = run(project, workers=3)
    assert shared["inputs"] == alone["inputs"]
    for key in ("pressure", "depth", "weight", "fs"):
        assert _same(shared["segments"][key], alone["segments"][key]), key
    assert not any(n["code"] == "probabilistic.serial" for n in shared["notes"])


def test_rf9_the_progress_is_told_and_cancel_stops_at_once():
    import time

    from ogr_infrablock.core.project.compute import CalculationCancelled

    told = []
    run(_phi_only(samples=6), progress=lambda done, total: told.append((done, total)), workers=1)
    assert told == [(k, 6) for k in range(1, 7)]
    for workers in (1, 3):
        seen: list = []
        started = time.perf_counter()
        try:
            # Cancel as soon as the first sample is told: in this process, or with the group already asked
            run(_phi_only(samples=400), cancelled=lambda: bool(seen), progress=lambda done, total: seen.append(done),
                workers=workers)
        except CalculationCancelled:
            pass
        else:
            raise AssertionError("the calculation was not cancelled")
        assert time.perf_counter() - started < 8.0  # the first sample, the start of the processes and < 1 s
        assert seen == [1]


# ------------------------------------------------------------ decision 48 (R01-13): fewer calls, the same result


def test_decision48_the_samples_are_computed_without_the_faces_of_the_views_with_the_same_result():
    from ogr_infrablock.core.wedges import compute

    project = probabilistic_tutorial(6)
    drawing, made = compute.face_data, []
    compute.face_data = lambda *args: made.append(args) or drawing(*args)
    try:
        without = run(project, workers=1)
    finally:
        compute.face_data = drawing
    assert not made  # no face of the views is made for a sample
    original = compute.compute_wedges
    asked = []

    def with_faces(project, positions=False, faces=True):
        asked.append(faces)
        return original(project, positions=positions, faces=True)

    compute.compute_wedges = with_faces
    try:
        drawn = run(project, workers=1)
    finally:
        compute.compute_wedges = original
    assert asked and not any(asked)  # the engine asks for none
    assert without == drawn


def test_decision48_a_block_of_the_group_is_about_a_second_of_samples():
    from ogr_infrablock.core.probabilistic import engine

    assert [engine.block_size(each) for each in (0.074, 0.3, 0.5, 0.9, 4.0, 0.0, math.nan)] == [4, 3, 2, 1, 1, 4, 4]
    project = _phi_only(samples=24)
    alone = run(project, workers=1)
    target = engine.BLOCK_SECONDS_TARGET
    engine.BLOCK_SECONDS_TARGET = 1e-9  # one sample per block
    try:
        shared = run(project, workers=3)
    finally:
        engine.BLOCK_SECONDS_TARGET = target
    for key in ("pressure", "depth", "weight", "fs"):
        assert _same(shared["segments"][key], alone["segments"][key]), key


def test_decision48_rf2_the_time_left_is_told_while_the_group_computes():
    from ogr_infrablock.core.project.compute import notices_to

    told = []
    with notices_to(told.append):
        run(_phi_only(samples=40), workers=3)
    codes = [t.code if t is not None else None for t in told]
    assert codes and codes[-1] is None
    assert set(codes[:-1]) <= {"probabilistic.left_seconds", "probabilistic.left_minutes"} and len(codes) >= 2
