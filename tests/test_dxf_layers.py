# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 006, decision 19 (Revision 01, R01-09, RF-6): the layer of a DXF proposes what it is.

The reading keeps the layers of each closed contour and open polyline; a layer whose name says ground, truncation or
section proposes that target when the drawing says only one; the dialog opens with it and chooses the only piece of
that target, and it can always be changed. The drawing of the reference program's tutorial of the ground surface (a
polyline in a layer of the ground) opens as the ground surface (private references; skipped without them)."""

from __future__ import annotations

import unittest

from _gui import answers, folder, program, qapp
from _reference import private_examples

from ogr_infrablock.core.section import dxf
from ogr_infrablock.core.section.dxf import layer_target, proposed_target, save_dxf

GROUND = ((-10.0, 7.0), (10.0, 7.0))
SQUARE = ((-6.0, -6.0), (4.0, -6.0), (4.0, 4.0), (-6.0, 4.0))
RING = ((-8.0, -8.0), (8.0, -8.0), (8.0, 8.0), (-8.0, 8.0))


def _line(layer, a, b) -> str:
    return "".join(f"{code}\n{value}\n" for code, value in (
        (0, "LINE"), (8, layer), (10, a[0]), (20, a[1]), (30, 0.0), (11, b[0]), (21, b[1]), (31, 0.0)))


def _text(*entities) -> str:
    return "0\nSECTION\n2\nENTITIES\n" + "".join(entities) + "0\nENDSEC\n0\nEOF\n"


# ------------------------------------------------------------ the core


def test_decision19_the_words_of_a_layer():
    for name, target in (("GROUNDSURFACE", "ground"), ("GROUND_SURFACE", "ground"), ("Terreno", "ground"),
                         ("topografía", "ground"), ("TRUNCATION_SURFACE", "truncation"), ("truncamiento", "truncation"),
                         ("SECTION", "section"), ("Sección", "section"), ("EXCAVATIONS", "section"),
                         ("excavación-1", "section"), ("Opening", "section"), ("TUNEL", "section"),
                         ("0", None), ("RING", None), ("", None), ("Bolts", None)):
        assert layer_target(name) == target, name


def test_decision19_the_layers_are_kept_when_pieces_are_joined():
    a, b, c = (0.0, 0.0), (4.0, 0.0), (4.0, 3.0)
    drawing = dxf.read_text(_text(_line("WALLS", a, b), _line("ROOF", b, c), _line("WALLS", c, a),
                                  _line("GROUND", (-5.0, 9.0), (0.0, 9.0)), _line("GROUND", (0.0, 9.0), (5.0, 9.0))))
    found = dxf.contours(drawing)
    assert len(found.closed) == 1 and found.closed_layers == (("ROOF", "WALLS"),)
    assert len(found.open) == 1 and found.open_layers == (("GROUND",),)
    assert proposed_target(found) == "ground"  # WALLS and ROOF say nothing


def _found(open_layers=(), closed_layers=()):
    lines = [_line(layer, (float(i), 0.0), (float(i), 1.0)) for i, layer in enumerate(open_layers)]
    for i, layer in enumerate(closed_layers):
        a, b, c = (10.0 * i, 5.0), (10.0 * i + 3.0, 5.0), (10.0 * i, 8.0)
        lines += [_line(layer, a, b), _line(layer, b, c), _line(layer, c, a)]
    return dxf.contours(dxf.read_text(_text(*lines)))


def test_decision19_a_target_is_proposed_only_when_the_drawing_says_one():
    assert proposed_target(_found(["GROUNDSURFACE"])) == "ground"
    assert proposed_target(_found(["TRUNCATION", "TRUNCATION"])) == "truncation"
    assert proposed_target(_found(closed_layers=["TRUNCATION"])) == "truncation"
    assert proposed_target(_found(closed_layers=["EXCAVATIONS"])) == "section"
    assert proposed_target(_found(["0", "LINES"])) is None
    assert proposed_target(_found(["GROUND_SURFACE"], ["SECTION"])) is None  # as InfraBlock exports both
    # a layer that says a target which cannot take its piece proposes nothing: an open line is no section, a closed
    # contour no ground surface
    assert proposed_target(_found(["EXCAVATIONS"])) is None
    assert proposed_target(_found(closed_layers=["GROUND"])) is None


def test_decision19_the_api_reading_gives_the_layers_and_the_target():
    from ogr_infrablock.api.ops import call
    from ogr_infrablock.api.workspace import Workspace

    with folder() as where:
        path = where / "ground.dxf"
        save_dxf(path, {"GROUNDSURFACE": GROUND}, open_layers=("GROUNDSURFACE",))
        read = call(Workspace(), "dxf_read", path=str(path))
        assert read["target_proposed"] == "ground" and read["open_layers"] == [["GROUNDSURFACE"]]
        assert read["contours"] == []
        path = where / "both.dxf"
        save_dxf(path, {"SECTION": SQUARE, "GROUND_SURFACE": GROUND}, open_layers=("GROUND_SURFACE",))
        read = call(Workspace(), "dxf_read", path=str(path))
        assert read["target_proposed"] is None and read["contours"][0]["layers"] == ["SECTION"]


# ------------------------------------------------------------ the dialog


def _open(app, path, section=None):
    window = app.new_project()
    window.resize(1100, 700)
    if section is not None:
        window.run("section_set", vertices=[list(p) for p in section], compute=False)
        window.changed()
    qapp().processEvents()
    with answers(open_dxf_path=lambda w: str(path)):
        window.actions_by_key["import_dxf"].trigger()
    return window, window.dxf_dialog


def test_decision19_a_drawing_of_the_ground_opens_as_the_ground_with_its_polyline_chosen():
    with program() as app, folder() as where:
        path = where / "ground.dxf"
        save_dxf(path, {"GROUNDSURFACE": GROUND, "NOTES": ((0.0, 20.0), (3.0, 20.0))},
                 open_layers=("GROUNDSURFACE", "NOTES"))
        window, dialog = _open(app, path)
        assert dialog.target.currentData() == "ground" and dialog.contours.count() == 2
        assert dialog.contours.currentRow() == 0 and dialog.problem() == ""  # the one in the layer of the ground
        dialog.accept()
        assert window.document.project.section("boundaries").surface("ground").vertices == GROUND


def test_decision19_a_drawing_with_the_section_and_the_ground_opens_as_the_section_and_the_ground_is_chosen_when_asked():
    with program() as app, folder() as where:
        path = where / "both.dxf"
        save_dxf(path, {"SECTION": SQUARE, "RING": RING, "GROUND_SURFACE": GROUND}, open_layers=("GROUND_SURFACE",))
        window, dialog = _open(app, path)
        assert dialog.target.currentData() == "section" and dialog.contours.count() == 2
        assert dialog.contours.currentRow() == -1  # the section, chosen by the user among several (spec 002, RF-28)
        dialog.target.setCurrentIndex(dialog.target.findData("truncation"))
        assert dialog.contours.currentRow() == -1  # no layer says truncation: the user chooses (spec 002, RF-28)
        dialog.target.setCurrentIndex(dialog.target.findData("ground"))
        assert dialog.contours.currentRow() == 0 and dialog.problem() == ""
        dialog.target.setCurrentIndex(dialog.target.findData("section"))  # and it can always be changed
        assert dialog.target.currentData() == "section"
        dialog.reject()


def test_decision19_the_drawing_of_the_reference_programs_tutorial_of_the_ground_surface():
    files = private_examples("Tutorial 10*.dxf")
    if not files:
        raise unittest.SkipTest("the private references (../Referencias/) are not next to the repository")
    with program() as app:
        # a section under its ground (x from 12 to 92 m, y from 42 to 72 m), as the tutorial's
        window, dialog = _open(app, files[0], section=((40.0, 20.0), (60.0, 20.0), (60.0, 35.0), (40.0, 35.0)))
        assert dialog.target.currentData() == "ground" and dialog.problem() == ""
        dialog.accept()
        ground = window.document.project.section("boundaries").surface("ground")
        assert ground is not None and len(ground.vertices) == 9
