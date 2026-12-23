# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 002: the section as a value of the model and its check (``core.section.model``), without Qt.

T3: RF-18 to RF-22 and RF-34 — every reason a section is refused and every note it is accepted with,
in English (the window translates them).
"""

from __future__ import annotations

import math

from ogr_infrablock.core.messages import ProjectError
from ogr_infrablock.core.section.model import MANY_VERTICES, MAX_VERTICES, Section, SectionError, check, \
    section_of


def _regular(n: int, r: float = 5.0, cx: float = 0.0, cy: float = 0.0):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def test_a_valid_section_is_stored_in_canonical_form_without_notes():
    checked = check([(1, 1), (1, 0), (0, 0), (0, 1)])  # clockwise
    assert checked.said is None and checked.notes == () and checked.crossings == ()
    assert checked.section == Section(((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)))
    assert checked.section.count == 4
    assert checked.section.area == 1.0 and checked.section.perimeter == 4.0


def test_fewer_than_three_vertices_is_refused_saying_how_many():
    checked = check([(0, 0), (1, 0)])
    assert checked.section is None
    assert checked.said.code == "section.too_few"
    assert checked.said.english == "The section needs at least three vertices: it has 2"


def test_vertices_on_a_line_have_no_area_and_are_refused():
    checked = check([(0, 0), (1, 0), (2, 0), (3, 0)])
    assert checked.section is None and checked.said.code == "section.no_area"


def test_a_section_that_crosses_itself_names_the_segments_from_one_and_gives_the_points():
    checked = check([(0, 0), (2, 2), (2, 0), (0, 2)])
    assert checked.section is None
    assert checked.said.english == "The section crosses itself: segments 1 and 3 meet"
    assert checked.crossings == ((1.0, 1.0),)


def test_repeated_consecutive_vertices_are_removed_and_said():
    # the first one again at the end (a table that closes) and one twice in the middle
    checked = check([(0, 0), (1, 0), (1, 0), (1, 1), (0, 1), (0, 0)])
    assert checked.section.count == 4
    assert [n.english for n in checked.notes] == ["2 repeated vertices were removed"]


def test_more_than_the_limit_is_refused_and_many_are_accepted_with_a_note():
    assert MANY_VERTICES == 400 and MAX_VERTICES == 2000  # the owner's decision of 2026-12-08
    refused = check(_regular(MAX_VERTICES + 1))
    assert refused.section is None
    assert refused.said.english == "The section has 2001 vertices: at most 2000 are allowed"
    many = check(_regular(MANY_VERTICES + 1))
    assert many.section is not None
    assert [n.code for n in many.notes] == ["section.many"]
    assert check(_regular(MANY_VERTICES)).notes == ()


def test_coordinates_four_orders_of_magnitude_apart_are_accepted_with_a_warning():
    # RF-21: X near 0 and Y near a million (the case the reference program's help describes)
    far = check(_regular(40, 5.0, 0.0, 1.0e6))
    assert far.section is not None and [n.code for n in far.notes] == ["section.far"]
    # UTM: both large, the same order: no warning
    assert check(_regular(40, 5.0, 650_000.0, 4_200_000.0)).notes == ()
    # near the origin: no warning
    assert check(_regular(40, 5.0, 3.0, -2.0)).notes == ()


def test_a_vertex_that_is_not_two_finite_numbers_is_named_by_its_path():
    for bad, found in (([(0, 0), (1, 0), (1, math.nan)], "vertices[2]"),
                       ([(0, 0), (1,), (1, 1)], "vertices[1]"),
                       ([(0, 0), (1, 0), ("1", 1)], "vertices[2]")):
        try:
            section_of(bad)
        except ProjectError as error:
            assert error.path == found, error.path
            assert error.said.code == "section.not_point"
        else:
            raise AssertionError(f"{bad} was accepted")


def test_putting_a_section_that_is_not_valid_raises_with_its_crossings():
    try:
        section_of([(0, 0), (2, 2), (2, 0), (0, 2)])
    except SectionError as error:
        assert error.crossings == ((1.0, 1.0),)
        assert error.said.code == "section.crosses"
    else:
        raise AssertionError("the bow tie was accepted")
    assert section_of([(0, 0), (1, 0), (0, 1)]) == Section(((0.0, 0.0), (1.0, 0.0), (0.0, 1.0)))


def test_the_segments_of_a_section_are_numbered_from_one_in_its_order():
    section = section_of([(0, 0), (1, 0), (1, 1), (0, 1)])
    assert section.segment(1) == ((0.0, 0.0), (1.0, 0.0))
    assert section.segment(4) == ((0.0, 1.0), (0.0, 0.0))


# ------------------------------------------------------------ T6: the section in the project and its file (RF-32, RF-37)

import json  # noqa: E402
from pathlib import Path  # noqa: E402

from _fakes import UNIT_KEYS, analyses  # noqa: E402

from ogr_infrablock.core.messages import FieldError  # noqa: E402
from ogr_infrablock.core.project import fileformat  # noqa: E402
from ogr_infrablock.core.project.model import default_project  # noqa: E402
from ogr_infrablock.core.project.sections import SECTIONS  # noqa: E402
from ogr_infrablock.core.section.templates import default_section  # noqa: E402

DATA = Path(__file__).resolve().parent / "data"


def test_the_section_is_the_second_part_of_the_model_and_a_new_project_has_the_default_one():
    assert list(SECTIONS)[:2] == ["settings", "section"] and SECTIONS["section"].since == 2
    assert default_project("metric_kpa").section("section") == default_section()


def test_the_sample_of_version_2_opens_and_saves_as_the_sample_of_the_current_version():
    # spec 003 raised the format to version 3, spec 004 to version 4, spec 005 to version 5 and spec 006 to version 6: the sample of
    # version 2 keeps its section and is saved in the current version, with the defaults of the analysis, the
    # excavation and the joints, and the analysis «wedges» active
    data = (DATA / "format_v2.ogrib").read_bytes()
    loaded = fileformat.from_bytes(data, UNIT_KEYS)
    assert loaded.converted_from == 2
    assert loaded.project.section("section") == default_section()
    again = fileformat.to_bytes(loaded.project, loaded.results, "0.0.0", "0.0.0")
    assert again == (DATA / "format_v18.ogrib").read_bytes()
    assert b'"format_version": 2' in data


def test_a_file_of_version_1_opens_with_the_default_section():
    with analyses():
        loaded = fileformat.from_bytes((DATA / "format_v1.ogrib").read_bytes(), UNIT_KEYS)
    assert loaded.converted_from == 1 and loaded.project.section("section") == default_section()


def test_a_project_without_a_section_is_saved_and_opened_as_such():
    with analyses():
        project = default_project("metric_kpa").with_section("section", None)
        data = fileformat.to_bytes(project, {}, "0.0.0", "0.0.0")
        assert b'"section": null' in data
        assert fileformat.from_bytes(data, UNIT_KEYS).project == project


def _with_section(section) -> bytes:
    with analyses():
        document = json.loads(fileformat.to_bytes(default_project("metric_kpa"), {}, "0.0.0", "0.0.0"))
    document["model"]["section"] = section
    return json.dumps(document).encode("utf-8")


def _refusal(data: bytes) -> FieldError:
    try:
        with analyses():
            fileformat.from_bytes(data, UNIT_KEYS)
    except FieldError as error:
        return error
    raise AssertionError("accepted")


def test_a_section_in_a_file_that_is_not_valid_is_refused_by_its_path_and_its_reason():
    crossing = _refusal(_with_section({"vertices": [[0, 0], [2, 2], [2, 0], [0, 2]]}))
    assert crossing.path == "model.section.vertices"
    assert crossing.said.english == ("model.section.vertices: The section crosses itself: segments 1 and 3 "
                                     "meet")
    assert _refusal(_with_section({"vertices": [[0, 0], [1, "x"], [0, 1]]})).path == "model.section.vertices[1]"
    assert _refusal(_with_section({"points": []})).path == "model.section.points"
    assert _refusal(_with_section([])).path == "model.section"
