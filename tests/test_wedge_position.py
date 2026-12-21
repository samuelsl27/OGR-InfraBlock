# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 005, decision 20, spec 010, decision 32, and spec 014, decision 41 (R01-06 of the review): when a wedge fits
as large in several places, the central one is taken (RF-1), the wedge says that its place is not unique and between
which limits it may be (RF-2), and that its factor of safety depends on it when a spot bolt reaches it there (RF-3)."""

from __future__ import annotations

import math

import numpy as np

from ogr_infrablock.core.wedges.ends import Triangle, _inside, search_face
from ogr_infrablock.core.wedges.position import (POSITION_TOL, Slide, end_area, end_line, end_slide, moved, reaches,
                                                 straight_slide)

RIGHT = np.array([(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)])


def _fits(section, triangle: Triangle) -> bool:
    """The triangle inside the section: a grid of its points in it, the oracle of ``test_wedges_ends.py``."""

    polygon = np.asarray(section, dtype=float)
    v = np.asarray(triangle.vertices, dtype=float)
    for u in np.linspace(0.0, 1.0, 21):
        for w in np.linspace(0.0, 1.0 - u, 21):
            if not _inside(polygon, v[0] + u * (v[1] - v[0]) + w * (v[2] - v[0]), 1e-7):
                return False
    return True


def _face(section, shape=RIGHT) -> Triangle:
    return search_face(np.asarray(section, dtype=float), np.asarray(shape, dtype=float)).triangle


# ------------------------------------------------------------ T1: the slide of an end face (decision 20)


def test_decision20_a_face_between_two_walls_slides_their_free_height():
    # a right triangle of legs h in a box 10 wide and 20 tall: h = 10 (the width) and its foot from y = 0 to y = 10,
    # the geometry by hand; the linear programme gives one end of it
    box = [(0.0, 0.0), (10.0, 0.0), (10.0, 20.0), (0.0, 20.0)]
    face = _face(box)
    assert math.isclose(face.h, 10.0, rel_tol=1e-9)
    slide = end_slide(box, face)
    assert slide is not None
    assert math.isclose(slide.length, 10.0, rel_tol=1e-9)
    assert math.isclose(abs(slide.direction[1]), 1.0, rel_tol=1e-12)
    for t in (slide.low, slide.middle, slide.high):
        assert _fits(box, moved(face, slide, t))
    feet = sorted(min(y for _, y in moved(face, slide, t).vertices) for t in (slide.low, slide.high))
    assert np.allclose(feet, [0.0, 10.0], atol=1e-7)
    middle = moved(face, slide, slide.middle)
    assert math.isclose(min(y for _, y in middle.vertices), 5.0, abs_tol=1e-7)


def test_decision20_a_face_in_a_corner_is_the_only_place():
    # in a square the right triangle fills a corner: no slide
    square = [(0.0, 0.0), (10.0, 0.0), (10.0, 10.0), (0.0, 10.0)]
    face = _face(square)
    assert end_slide(square, face) is None


def test_decision20_with_a_recess_the_slide_stops_where_the_face_no_longer_fits():
    # a tall box with a notch in its right wall at y = 14: the triangle slides up until its hypotenuse meets it; past
    # the limits it no longer fits, and in the middle it does
    notched = [(0.0, 0.0), (10.0, 0.0), (10.0, 13.0), (9.0, 14.0), (10.0, 15.0), (10.0, 30.0), (0.0, 30.0)]
    face = _face(notched)
    slide = end_slide(notched, face)
    assert slide is not None and slide.length > 1.0
    assert _fits(notched, moved(face, slide, slide.middle))
    assert _fits(notched, moved(face, slide, slide.low)) and _fits(notched, moved(face, slide, slide.high))
    step = 1e-3
    assert not _fits(notched, moved(face, slide, slide.low - step)) or not _fits(
        notched, moved(face, slide, slide.high + step))


def test_decision20_the_line_of_a_face_is_its_centroid_from_end_to_end():
    box = [(0.0, 0.0), (10.0, 0.0), (10.0, 20.0), (0.0, 20.0)]
    face = _face(box)
    slide = end_slide(box, face)
    middle = moved(face, slide, slide.middle)
    line = end_line(middle, slide)
    assert line.kind == "line" and math.isclose(line.length, 10.0, rel_tol=1e-9)
    ys = sorted(y for _, y in line.points)
    assert np.allclose(ys, [10.0 / 3.0, 10.0 / 3.0 + 10.0], atol=1e-7)
    assert np.allclose([x for x, _ in line.points], 10.0 / 3.0, atol=1e-7)


def test_decision32_a_scaled_end_wedge_may_be_anywhere_in_the_face_of_the_largest():
    largest = Triangle((0.0, 0.0), 6.0, ((0.0, 0.0), (6.0, 0.0), (0.0, 6.0)))
    centre = np.array([2.0, 2.0])
    scaled = Triangle((1.0, 1.0), 3.0, tuple(tuple(centre + 0.5 * (np.array(v) - centre)) for v in largest.vertices))
    area = end_area(largest, scaled, 0.5, None)
    assert area.kind == "area"
    expected = centre + 0.5 * (np.asarray(largest.vertices) - centre)
    assert np.allclose(sorted(area.points), sorted(map(tuple, expected)), atol=1e-12)
    assert math.isclose(area.length, float(np.linalg.norm(expected - centre, axis=1).max()), rel_tol=1e-12)
    along = end_area(largest, scaled, 0.5, Slide((0.0, 1.0), -1.0, 1.0))
    assert len(along.points) >= 4


# ------------------------------------------------------------ the straight footprint (decision 32 of spec 010)


def test_decision32_a_straight_footprint_slides_along_its_stretch_of_the_face():
    # the face of the largest wedge from (10, 0) to (0, 0); a footprint from x = 3 to 5 may have its middle from 1 to 9
    found = straight_slide([(10.0, 0.0), (0.0, 0.0)], [(4.0, -1.0), (3.0, 0.0), (5.0, 0.0)], 10.0)
    assert found is not None
    slide, middle = found
    assert np.allclose(middle, (4.0, 0.0))
    assert np.allclose([slide.at(middle, slide.low), slide.at(middle, slide.high)], [(1.0, 0.0), (9.0, 0.0)])
    # on a curved face, the stretch it is on: the bottom of a U from (0, 5) down to (10, 5)
    found = straight_slide([(0.0, 5.0), (0.0, 0.0), (10.0, 0.0), (10.0, 5.0)], [(4.0, -1.0), (3.0, 0.0), (5.0, 0.0)],
                           10.0)
    slide, middle = found
    assert math.isclose(slide.length, 8.0, rel_tol=1e-12)
    # a footprint that fills its stretch, or is not straight, does not slide
    assert straight_slide([(0.0, 0.0), (2.0, 0.0)], [(1.0, -1.0), (0.0, 0.0), (2.0, 0.0)], 10.0) is None
    assert straight_slide([(0.0, 0.0), (2.0, 0.0)], [(1.0, -1.0), (0.0, 0.0), (1.0, 0.5), (2.0, 0.0)], 10.0) is None
    assert POSITION_TOL < 1e-3


# ------------------------------------------------------------ RF-3 of R01-06: a spot bolt in the range


def test_rf3_a_bolt_reaches_a_wedge_somewhere_in_its_range_or_not():
    # the unit cube 0 ≤ x, y, z ≤ 1 may move 3 m along +x: a bolt at x = 2.5 along z crosses it there, one at x = 5
    # does not, and one at x = 2.5 that stops short of the cube neither
    normals = np.array([[1.0, 0, 0], [-1.0, 0, 0], [0, 1.0, 0], [0, -1.0, 0], [0, 0, 1.0], [0, 0, -1.0]])
    ds = np.array([1.0, 0.0, 1.0, 0.0, 1.0, 0.0])
    offsets = np.array([[0.0, 0, 0], [3.0, 0, 0]])
    heads = np.array([[2.5, 0.5, -1.0], [5.0, 0.5, -1.0], [2.5, 0.5, -1.0]])
    ends = np.array([[2.5, 0.5, 2.0], [5.0, 0.5, 2.0], [2.5, 0.5, -0.5]])
    assert list(reaches(normals, ds, heads, ends, offsets, 10.0)) == [True, False, False]
    # without a range (only where it is given) the first does not reach it either: the range moves the answer (rule 7)
    assert not reaches(normals, ds, heads[:1], ends[:1], offsets[:1], 10.0)[0]


# ------------------------------------------------------------ T2: the end wedges of a project (decision 20)

#: the joints of the quick-start tutorial (and of the truncation tutorial, which is it with support and cuts)
QUICK_JOINTS = [(60, 30, "rough"), (60, 150, "smooth"), (60, 270, "smooth")]
#: the end wedges of the truncation tutorial of the reference program before its cuts («initial»), from its results:
#: factor of safety and required support pressure (kPa) with its spot bolt at each end
TRUNCATION_ENDS = {9: (0.8017239191862922, 3.972570197479184), 10: (0.7366648388118501, 3.953429166178864)}


def _quick(section):
    from _wedge_projects import joint_property, project_with

    return project_with(section, QUICK_JOINTS, properties=(joint_property("rough", 10.0, 35.0),
                                                           joint_property("smooth", 0.0, 20.0)), trend=45.0)


def _truncation_tutorial():
    """The truncation tutorial before its cuts: the quick-start tutorial with a pattern of Swellex bolts 5 m long at 2 × 2 m
    on the floor and a spot bolt at each end, as its file has them."""

    from _wedge_projects import quick_start
    from ogr_coreblock.support import BoltType

    from ogr_infrablock.core.support.model import BoltProperty, EndSpotBolt, Pattern, Support

    support = Support(bolt_properties=(BoltProperty(kind=BoltType.SWELLEX),),
                      patterns=(Pattern(length=5.0, in_plane_spacing=2.0, out_of_plane_spacing=2.0, offset=0.0,
                                        start=(277.5, 306.0), end=(264.5, 303.0)),),
                      end_spot_bolts=(EndSpotBolt("near", length=5.0, point=(273.113754029813, 313.472200410695)),
                                      EndSpotBolt("far", length=5.0, point=(270.217349207869, 310.880680306851))))
    return quick_start().with_section("support", support)


def test_decision20_rf1_in_a_rectangle_the_end_wedges_are_symmetric_about_its_centre():
    # the rectangle is symmetric about its centre and the far pyramid is the near one turned about the axis (−T): each
    # face in the middle of its slide puts them symmetric; the end of a slide the linear programme gives does not
    from ogr_infrablock.core.wedges.compute import compute_wedges

    box = [(-6.5, -10.0), (6.5, -10.0), (6.5, 10.0), (-6.5, 10.0)]
    found = compute_wedges(_quick(box))
    near, far = found.wedge(9), found.wedge(10)
    for wedge in (near, far):
        assert wedge.position_range is not None and wedge.position_range["kind"] == "line"
        assert wedge.position_range["length"] > 1.0
        centre = np.asarray(wedge.outline).mean(axis=0)
        assert np.allclose(np.asarray(wedge.position_range["points"]).mean(axis=0), centre, atol=1e-9)
        # it slides up and down between the walls: in the middle, its face is as far from the floor as from the roof
        ys = np.asarray(wedge.outline)[:, 1]
        assert math.isclose(ys.min() + ys.max(), 0.0, abs_tol=1e-7)  # before: 4.17 m off for each
    assert np.allclose(np.asarray(near.outline).mean(axis=0), -np.asarray(far.outline).mean(axis=0), atol=1e-7)
    assert math.isclose(near.position_range["length"], far.position_range["length"], rel_tol=1e-9)


def test_decision20_rf1_the_end_wedges_of_the_truncation_tutorial_have_the_reference_factors_of_safety():
    # regla 1: in the middle of their slide (4.770 m for [9], 2.345 m for [10]) the spot bolt goes in whole, as in the
    # reference program; at the bottom of its slide (the place the linear programme gave) [10] had FS 0.7231
    from ogr_infrablock.core.wedges.compute import compute_wedges

    found = compute_wedges(_truncation_tutorial())
    lengths = {9: 4.770394528, 10: 2.344518862}
    for number, (fs, pressure) in TRUNCATION_ENDS.items():
        wedge = found.wedge(number)
        assert math.isclose(wedge.fs, fs, rel_tol=1e-3), (number, wedge.fs)
        assert math.isclose(wedge.required_pressure, pressure, rel_tol=1e-3), (number, wedge.required_pressure)
        assert wedge.position_range["kind"] == "line"
        assert math.isclose(wedge.position_range["length"], lengths[number], rel_tol=1e-6)
        assert wedge.position_bolts  # RF-3: the spot bolt of its end reaches it
        data = wedge.data()
        assert data["position_range"]["kind"] == "line" and data["position_bolts"] is True


def test_decision20_a_wedge_in_its_only_place_has_no_range():
    from ogr_infrablock.core.wedges.compute import compute_wedges

    square = [(-6.5, -6.5), (6.5, -6.5), (6.5, 6.5), (-6.5, 6.5)]
    found = compute_wedges(_quick(square))
    for wedge in found.wedges:
        if wedge.kind == "perimeter":
            assert wedge.position_range is None and not wedge.position_bolts
            assert wedge.data()["position_range"] is None


# ------------------------------------------------------------ T3: the scaled wedges (decision 32 of spec 010)


def _intersecting_with_length(length: float = 5.0):
    """The tutorial of intersecting tunnels: its section and joints, a tunnel 5 m long (its wedges [2], [4], [5] and [7]
    scaled by it)."""

    from dataclasses import replace

    from _wedge_projects import intersecting_tunnels

    project = intersecting_tunnels()
    return project.with_section("excavation", replace(project.section("excavation"), length_on=True,
                                                      length=float(length), rock_unit_weight=27.0))


def test_decision32_rf1_a_scaled_wedge_on_a_straight_stretch_of_a_curved_face_goes_to_its_middle():
    # [7] rests on the straight wall x = 78 (y 48 to 58) of a face that turns into the slope and the arch: every place
    # along the wall gives the same wedge; the search had kept y 52.17 to 54.88 (the noise of its tolerance), now the
    # middle of the wall, with the same volume
    from ogr_infrablock.core.wedges.compute import compute_wedges

    found = compute_wedges(_intersecting_with_length())
    seven = found.wedge(7)
    footprint = np.asarray(seven.outline[1:])
    assert np.allclose(footprint[:, 0], 78.0, atol=1e-9)
    assert math.isclose(footprint[:, 1].mean(), 53.0, abs_tol=1e-7)
    assert math.isclose(seven.volume, 2.921784972008579, rel_tol=1e-9)
    assert seven.position_range["kind"] == "line"
    assert math.isclose(seven.position_range["length"], 10.0 - float(np.ptp(footprint[:, 1])), rel_tol=1e-9)


def test_decision32_rf2_a_scaled_wedge_on_a_flat_face_says_how_far_it_may_go():
    # [2] on the left wall (x = 48, y 30 to 70), 2.706 m long: the middle of its footprint from y 31.353 to 68.647, as
    # the geometry gives it; in the middle already (decision 4 of spec 010), its place does not change
    from ogr_infrablock.core.wedges.compute import compute_wedges

    two = compute_wedges(_intersecting_with_length()).wedge(2)
    footprint = np.asarray(two.outline[1:])
    span = float(np.ptp(footprint[:, 1]))
    assert math.isclose(footprint[:, 1].mean(), 50.0, abs_tol=1e-9)
    assert two.position_range["kind"] == "line"
    assert np.allclose(sorted(y for _, y in two.position_range["points"]), [30.0 + span / 2, 70.0 - span / 2],
                       atol=1e-9)
    assert math.isclose(two.position_range["length"], 40.0 - span, rel_tol=1e-12)


def test_decision32_rf2_a_weight_limit_on_a_curved_face_gives_the_same_volume_along_it():
    # the floor wedge [1] of the quick-start tutorial limited to 200 kN: the same weight at most places of its face,
    # with another shape at each (decision 3: it stays nearest the middle of the face); it says it, «face»
    from _wedge_projects import quick_start

    from ogr_infrablock.core.wedges.compute import compute_wedges
    from ogr_infrablock.core.wedges.options import Limit, ScaleLimits, Scaling

    limits = ScaleLimits(weight=Limit(True, 200.0))
    project = quick_start().with_section("scaling", Scaling(limits, {}))
    one = compute_wedges(project).wedge(1)
    assert one.scaled_by["parameter"] == "weight"
    assert one.position_range["kind"] == "face" and one.position_range["length"] > 1.0


# ------------------------------------------------------------ T4: RF-3, the spot bolts


def _with_spot(project, *bolts):
    from ogr_infrablock.core.support.model import Orientation, SpotBolt, Support

    spots = tuple(SpotBolt(length=2.0, orientation=Orientation("normal"), offset=z, point=(x, y)) for x, y, z in bolts)
    return project.with_section("support", Support(spot_bolts=spots))


def test_rf3_a_spot_bolt_in_the_range_of_a_wedge_says_its_factor_of_safety_depends_on_it():
    # the two spot bolts of the tutorial on the left wall (y 53.49 and 52.73) do not cross [2] where it is given (FS as
    # without them) but do somewhere along its range; moved to the other end of the opening, they do not (rule 7)
    from ogr_infrablock.core.wedges.compute import compute_wedges

    tutorial = ((48.0, 53.4882885992543, 1.07498457811206), (48.0, 52.7315648870294, 1.83881724177152))
    found = compute_wedges(_with_spot(_intersecting_with_length(), *tutorial))
    two = found.wedge(2)
    assert not two.supported and two.position_bolts
    away = compute_wedges(_with_spot(_intersecting_with_length(), (78.0, 50.0, 0.0)))
    assert not away.wedge(2).position_bolts
    plain = compute_wedges(_intersecting_with_length())
    assert all(not w.position_bolts for w in plain.wedges)


def test_rf3_an_end_spot_bolt_in_the_slide_of_an_end_wedge_says_it():
    # in the tall box, an end spot bolt where the near face passes only at the bottom of its slide: it does not cross
    # the face in the middle, but it reaches it in its range; one out of every place it can be, no
    from ogr_infrablock.core.support.model import EndSpotBolt, Support
    from ogr_infrablock.core.wedges.compute import compute_wedges

    box = [(-6.5, -10.0), (6.5, -10.0), (6.5, 10.0), (-6.5, 10.0)]
    near = compute_wedges(_quick(box)).wedge(9)
    points = np.asarray(near.position_range["points"])
    low = points[np.argmin(points[:, 1])]
    given = np.asarray(near.outline)
    assert not _inside(given, low, 1e-9)  # the centroid at the bottom of its slide is out of the face given
    project = _quick(box).with_section("support", Support(end_spot_bolts=(EndSpotBolt("near", length=5.0,
                                                                                       point=tuple(low)),)))
    wedge = compute_wedges(project).wedge(9)
    assert not wedge.supported and wedge.position_bolts
    corner = (-6.4, 9.9) if not _inside(given, (-6.4, 9.9), 1e-9) else (6.4, 9.9)
    project = _quick(box).with_section("support", Support(end_spot_bolts=(EndSpotBolt("near", length=5.0,
                                                                                       point=corner),)))
    wedge = compute_wedges(project).wedge(9)
    assert not wedge.position_bolts


# ------------------------------------------------------------ T5: results kept before (decision 20)


def test_decision20_a_result_kept_before_the_change_is_out_of_date():
    import json

    import ogr_infrablock.core.orientation.analysis  # noqa: F401  (registers the sweep)
    import ogr_infrablock.core.probabilistic.analysis  # noqa: F401  (registers the probabilistic analysis)
    from _fakes import UNIT_KEYS

    from ogr_infrablock.core.project import fileformat
    from ogr_infrablock.core.project.compute import compute, result_fingerprint
    from ogr_infrablock.core.project.document import Document, State
    from ogr_infrablock.core.section.model import SECTION, WEDGE_POSITION, SectionPart
    from ogr_infrablock.core.wedges.analysis import KEY

    project = _truncation_tutorial()
    assert SECTION.fingerprint_data(project.section("section"))["wedge_position"] == WEDGE_POSITION == 1
    saved = SectionPart.fingerprint_data

    def before(self, value):
        data = saved(self, value)
        if data is not None:
            data.pop("wedge_position", None)
        return data

    def stamped_before(key):
        try:
            SectionPart.fingerprint_data = before
            return result_fingerprint(key, project)
        finally:
            SectionPart.fingerprint_data = saved

    result = compute(project, (KEY,))[KEY]
    document = json.loads(fileformat.to_bytes(project, {KEY: result}, "0.0.0", "0.0.0"))
    document["results"][KEY]["model_fingerprint"] = stamped_before(KEY)
    loaded = fileformat.from_bytes(json.dumps(document).encode("utf-8"), UNIT_KEYS)
    assert Document(loaded.project, results=dict(loaded.results)).state_of(KEY) is State.STALE
    for key in ("probabilistic", "orientation"):
        assert result_fingerprint(key, project) != stamped_before(key), key
    # and as it is now, current
    fresh = fileformat.from_bytes(fileformat.to_bytes(project, {KEY: result}, "0.0.0", "0.0.0"), UNIT_KEYS)
    assert Document(fresh.project, results=dict(fresh.results)).state_of(KEY) is State.CURRENT


# ------------------------------------------------------------ T6: what is said (decision 20 of 005, 41 of 014)


def _end_data():
    from ogr_infrablock.core.project.compute import compute

    return {w["number"]: w for w in compute(_truncation_tutorial())["wedges"].data["wedges"]}


def test_decision20_rf2_rf3_the_texts_say_the_range_in_the_units_of_the_project():
    from ogr_ui.i18n import package_translations

    from ogr_infrablock.api.report.fields import position_bolts_text, position_text
    from ogr_infrablock.i18n import spanish

    wedges = _end_data()
    near = wedges[9]
    assert position_text(near, "metric_kpa") == ("Position not unique: as large anywhere along 4.77 m, its centre from "
                                                 "(272.01, 308.83) to (272.01, 313.60); given in the middle")
    assert position_text(near, "metric_kpa", cell=True) == "Not unique: along 4.77 m; its FS depends on it (spot bolt)"
    assert position_bolts_text(near) == "Its factor of safety depends on where it is: a spot bolt reaches it in that range"
    # in feet: 4.770 m are 15.65 ft
    assert "along 15.65 ft" in position_text(near, "imperial_tons")
    words = {**package_translations("es"), **spanish()}
    spanish_text = position_text(near, "metric_kpa", lambda t: words.get(t, t))
    assert spanish_text.startswith("Posición no única: igual de grande en cualquier punto de 4.77 m"), spanish_text
    assert position_bolts_text(near, lambda t: words.get(t, t)).startswith("Su FS depende de dónde esté")
    # a wedge in its only place, or a result kept before the change (no such datum), says nothing
    assert position_text(wedges[8], "metric_kpa") == "" and position_bolts_text(wedges[8]) == ""
    old = {k: v for k, v in near.items() if k not in ("position_range", "position_bolts")}
    assert position_text(old, "metric_kpa") == "" and position_bolts_text(old) == ""


def test_decision41_the_table_of_the_report_has_a_row_for_the_position():
    from test_report_content import _report, _table

    table = _table(_report(_truncation_tutorial()))
    rows = {row[0]: row[1:] for row in table.rows}
    assert table.rows[-1][0] == "Position"
    cells = dict(zip(table.header[1:], rows["Position"]))
    assert cells["Near End [9]"] == "Not unique: along 4.77 m; its FS depends on it (spot bolt)"
    assert cells["Far End [10]"] == "Not unique: along 2.34 m; its FS depends on it (spot bolt)"
    assert cells["Roof [8]"] == "—"
    # without a wedge whose place is not unique (the square, without end wedges), no such row
    from _wedge_projects import joint_property, project_with

    square = project_with([(-6.5, -6.5), (6.5, -6.5), (6.5, 6.5), (-6.5, 6.5)], QUICK_JOINTS, trend=45.0,
                          properties=(joint_property("rough", 10.0, 35.0), joint_property("smooth", 0.0, 20.0)),
                          end_wedges=False)
    assert "Position" not in [row[0] for row in _table(_report(square)).rows]


def test_decision20_the_panel_and_wedge_information_say_it():
    from _gui import program, qapp
    from ogr_ui.i18n import set_language

    with program() as app:
        window = app.new_project()
        window.resize(1366, 768)
        window.show()
        window.run("section_set", vertices=[[-6.5, -10.0], [6.5, -10.0], [6.5, 10.0], [-6.5, 10.0]], compute=False)
        window.run("excavation_set", trend=45.0, compute=False)
        window.run("joints_set", compute=False,
                   joints=[{"dip": 60.0, "dip_direction": d, "property": "p1"} for d in (30.0, 150.0, 270.0)])
        window.recompute()
        qapp().processEvents()
        numbers = window.wedges_panel.numbers()
        texts = {n: window.wedges_panel.row_text(i) for i, n in enumerate(numbers)}
        assert "Position not unique: as large anywhere along" in texts[9], texts[9]
        assert "Position not unique" not in texts[numbers[0]]
        assert "spot bolt" not in texts[9]  # RF-3: no spot bolt, no warning
        window.actions_by_key["wedge_info"].trigger()
        table = window.wedge_info_window.table
        labels = [table.verticalHeaderItem(r).text() for r in range(table.rowCount())]
        row = labels.index("Position")
        cells = [table.item(row, c).text() for c in range(table.columnCount())]
        assert any(c.startswith("Not unique: along") for c in cells) and "—" in cells
        window.wedge_info_window.close()
        set_language("es")
        try:
            window.refresh()
            texts = [window.wedges_panel.row_text(i) for i in range(len(numbers))]
            assert any("Posición no única: igual de grande en cualquier punto de" in t for t in texts), texts
        finally:
            set_language("en")
