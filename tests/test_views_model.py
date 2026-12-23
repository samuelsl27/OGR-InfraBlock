# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 011, RF-19 to RF-21, RF-25: the display options and the annotations as a part of the project (format 11), and
what an annotation measures."""

from __future__ import annotations

import math
from dataclasses import replace
from pathlib import Path

from _fakes import UNIT_KEYS

from ogr_infrablock.core.messages import FieldError
from ogr_infrablock.core.project import fileformat
from ogr_infrablock.core.project.fingerprint import document_fingerprint, model_fingerprint
from ogr_infrablock.core.project.model import default_project
from ogr_infrablock.core.project.sections import SECTIONS
from ogr_infrablock.core.views.model import (
    KINDS,
    VIEWS_PART,
    Annotation,
    Display,
    Style,
    Views,
    dimension_value,
    length_of,
    write_annotation,
)

DATA = Path(__file__).resolve().parent / "data"


def _refused(data, path="views") -> FieldError:
    try:
        VIEWS_PART.read(data, path)
    except FieldError as error:
        return error
    raise AssertionError("not refused")


def test_the_part_is_registered_in_version_11_with_the_defaults_of_the_program():
    assert SECTIONS["views"] is VIEWS_PART and VIEWS_PART.since == 11 <= fileformat.CURRENT_VERSION
    views = default_project("metric_kpa").section("views")
    assert views == Views() and views.annotations == ()
    display = views.display
    assert (display.projection, display.unused_joints, display.joint_colours, display.grayscale) == \
        ("equal_angle", True, False, False)
    assert display.end_bolt_size == 100 and 0.0 < display.excavation_opacity < 1.0


def test_every_kind_of_annotation_goes_and_comes_back():
    annotations = []
    for kind, (least, _most) in KINDS.items():
        points = tuple((float(k), float(2 * k)) for k in range(least))
        image = {"path": "C:/figures/logo.png", "relative": "logo.png", "angle": 12.5} if kind == "image" else None
        annotations.append(Annotation(kind, points, "perimeter" if kind == "text" else "section", text="J1",
                                      style=Style("#ff0000", 2.0, "dash", True, "#00ff00", 0.5, 12.0, True, False),
                                      decimals=3, image=image, hidden=kind == "axes"))
    views = Views(Display("#123456", 0.5, True, False, "equal_area", 150, True), tuple(annotations))
    assert VIEWS_PART.read(VIEWS_PART.write(views), "views") == views


def test_a_bad_value_is_refused_by_its_path():
    good = VIEWS_PART.write(Views(Display(), (Annotation("line", ((0.0, 0.0), (1.0, 1.0))),)))
    cases = [
        (("display", "excavation_colour", "grey"), "joints.colour", "views.display.excavation_colour"),
        (("display", "excavation_opacity", 1.5), "field.between", "views.display.excavation_opacity"),
        (("display", "end_bolt_size", 250), "views.whole", "views.display.end_bolt_size"),
        (("display", "end_bolt_size", 99.5), "views.whole", "views.display.end_bolt_size"),
        (("display", "projection", "polar"), "field.choice", "views.display.projection"),
    ]
    for (part, key, value), code, path in cases:
        data = VIEWS_PART.write(VIEWS_PART.read(good, "views"))
        data[part][key] = value
        error = _refused(data)
        assert (error.said.code, error.said.fields["path"]) == (code, path), key
    for change, code, path in (
            ({"points": [[0.0, 0.0]]}, "annotation.points", "views.annotations[0].points"),
            ({"points": [[0.0, 0.0], [1.0]]}, "section.not_point", "views.annotations[0].points[1]"),
            ({"kind": "star"}, "field.choice", "views.annotations[0].kind"),
            ({"view": "stereonet"}, "field.choice", "views.annotations[0].view"),
            ({"decimals": 9}, "views.whole", "views.annotations[0].decimals"),
            ({"kind": "image", "image": None}, "field.missing", "views.annotations[0].image"),
            ({"colour": "red"}, "joints.colour", "views.annotations[0].style.colour")):
        data = VIEWS_PART.write(VIEWS_PART.read(good, "views"))
        item = data["annotations"][0]
        if "colour" in change:
            item["style"]["colour"] = change["colour"]
        else:
            item.update(change)
        error = _refused(data)
        assert (error.said.code, error.said.fields["path"]) == (code, path), change


def test_rf25_nothing_of_the_part_changes_a_result_but_it_is_saved():
    project = default_project("metric_kpa")
    changed = project.with_section("views", Views(Display(grayscale=True),
                                                  (Annotation("text", ((1.0, 2.0),), text="Roof"),)))
    assert model_fingerprint(changed) == model_fingerprint(project)
    assert document_fingerprint(changed) != document_fingerprint(project)


def test_rf25_the_sample_of_version_11_goes_and_comes_back_and_version_10_opens_with_the_defaults():
    # spec 012 raised the format to version 12: the sample of version 11 opens converted and saves as the current one
    sample = (DATA / "format_v11.ogrib").read_bytes()
    loaded = fileformat.from_bytes(sample, UNIT_KEYS)
    assert loaded.converted_from == 11 and b'"format_version": 11' in sample
    current = (DATA / "format_v18.ogrib").read_bytes()
    assert fileformat.to_bytes(loaded.project, loaded.results, "0.0.0", "0.0.0") == current
    old = fileformat.from_bytes((DATA / "format_v10.ogrib").read_bytes(), UNIT_KEYS)
    assert old.converted_from == 10 and old.project.section("views") == Views()


def test_a_project_with_annotations_goes_and_comes_back():
    views = Views(Display(excavation_colour="#808080"), (
        Annotation("dimension_angle", ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0)), decimals=1),
        Annotation("polygon", ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0)), style=Style(fill=True))))
    project = default_project("metric_kpa").with_section("views", views)
    loaded = fileformat.from_bytes(fileformat.to_bytes(project, {}, "0.0.0", "0.0.0"), UNIT_KEYS)
    assert loaded.project == project


def test_what_an_annotation_measures():
    assert math.isclose(length_of(((0.0, 0.0), (3.0, 4.0), (3.0, 10.0))), 11.0)
    p = ((1.0, 1.0), (4.0, 5.0))
    assert math.isclose(dimension_value(Annotation("dimension_length", p)), 5.0)
    assert math.isclose(dimension_value(Annotation("dimension_x", p)), 3.0)
    assert math.isclose(dimension_value(Annotation("dimension_y", p)), 4.0)
    angle = Annotation("dimension_angle", ((1.0, 0.0), (0.0, 0.0), (1.0, 1.0)))
    assert math.isclose(dimension_value(angle), 45.0)
    moved = replace(Annotation("line", p)).moved(1.0, -1.0)
    assert moved.points == ((2.0, 0.0), (5.0, 4.0))
    assert write_annotation(moved)["points"] == [[2.0, 0.0], [5.0, 4.0]]
