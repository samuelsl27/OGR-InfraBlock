# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 002: the orders of the menu «Geometry» that are not drawing commands, off screen: templates,
deleting the section, a project without one (RF-15, RF-31 to RF-33), simplify and clean up (RF-16,
RF-17), DXF (RF-26 to RF-30), and the menu and inventory as a whole (RF-36)."""

from __future__ import annotations

import math

from _gui import answers, folder, program, qapp

from ogr_infrablock.core.section.templates import template

NEEDS_A_SECTION = ("delete_section", "add_vertices", "move_vertices", "delete_vertices", "simplify", "cleanup",
                   "export_dxf")


def _window(app):
    window = app.new_project()
    window.resize(1100, 700)
    qapp().processEvents()
    return window


def _steps(window):
    return window.document.history.steps()


def _section(window):
    return window.document.project.section("section")


# ------------------------------------------------------------ T23: templates, deleting, no section (RF-15, RF-31–RF-33)


def test_each_template_is_put_in_one_step_with_the_dimensions_of_the_dialog():
    with program() as app:
        window = _window(app)
        for kind, dims in (("horseshoe", {"radius": 4.0, "depth": 2.0}), ("d_shaped", {"width": 8.0, "wall": 3.0}),
                           ("circular", {"radius": 2.5})):
            window.actions_by_key["section_template"].trigger()
            dialog = window.template_dialog
            dialog.kind.setCurrentIndex(dialog.kind.findData(kind))
            for name, value in dims.items():
                getattr(dialog, name).set_internal(value)
            dialog.centre_x.set_internal(1.0)
            dialog.centre_y.set_internal(-2.0)
            dialog.accept()
            assert _section(window) == template(kind, centre=(1.0, -2.0), segments=40, **dims)
        assert _steps(window) == ["Section template"] * 3


def test_the_template_dialog_shows_the_fields_of_each_kind_in_the_unit_of_the_project():
    with program() as app:
        window = _window(app)
        window.apply_settings({"units": "imperial_psf"})
        window.actions_by_key["section_template"].trigger()
        dialog = window.template_dialog
        assert dialog.radius.suffix() == " ft" and abs(dialog.radius.internal_value() - 5.0) < 1e-6
        dialog.kind.setCurrentIndex(dialog.kind.findData("circular"))
        assert dialog.radius.isEnabled() and not dialog.depth.isEnabled() and not dialog.width.isEnabled()
        dialog.kind.setCurrentIndex(dialog.kind.findData("d_shaped"))
        assert dialog.width.isEnabled() and dialog.wall.isEnabled() and not dialog.radius.isEnabled()
        dialog.kind.setCurrentIndex(dialog.kind.findData("horseshoe"))
        dialog.depth.set_internal(6.0)
        dialog.gate()
        assert not dialog.buttons.button(dialog.buttons.StandardButton.Ok).isEnabled()
        assert dialog.problem() == "The floor must be below the centre and above the bottom of the circle (0 < h < R)"
        dialog.reject()


def test_deleting_the_section_is_undone_and_without_it_its_orders_say_why():
    with program() as app:
        window = _window(app)
        window.actions_by_key["delete_section"].trigger()
        assert _section(window) is None and _steps(window) == ["Delete section"]
        assert window.view.section == () and window.view.empty_text == "There is no section: draw one or use a template"
        assert "Ctrl+Z" in window.statusBar().currentMessage()
        for key in NEEDS_A_SECTION:
            action = window.actions_by_key[key]
            assert not action.isEnabled() and action.statusTip() == "There is no section: draw one or use a template"
        window.do_undo()
        assert _section(window).count == 40
        assert all(window.actions_by_key[key].isEnabled() for key in NEEDS_A_SECTION)


def test_a_project_without_a_section_is_saved_and_opened_again():
    with program() as app, folder() as where:
        window = _window(app)
        window.actions_by_key["delete_section"].trigger()
        path = where / "sin sección.ogrib"
        with answers(save_path=lambda w, name: str(path)):
            window.do_save()
        window.close()
        (opened,) = app.open_paths([str(path)])
        assert opened.document.project.section("section") is None and opened.view.section == ()


# ------------------------------------------------------------ T27: simplify and clean up (RF-16, RF-17)

NEAR_SQUARE = [[0, 0], [5, 0], [10, 0], [10.0004, 0.0004], [10, 5.0001], [10, 10], [0, 10]]


def _near_square(app):
    window = _window(app)
    window.run("section_set", vertices=NEAR_SQUARE)
    window.changed()
    return window


def test_simplify_proposes_its_tolerance_in_the_unit_of_the_project_and_says_how_many_went():
    with program() as app:
        window = _near_square(app)
        window.apply_settings({"units": "imperial_psf"})
        window.actions_by_key["simplify"].trigger()
        dialog = window.tolerance_dialog
        diagonal = math.hypot(10.0004, 10.0)
        assert dialog.tolerance.suffix() == " ft" and abs(dialog.tolerance.internal_value() - 1e-4 * diagonal) < 1e-9
        dialog.tolerance.set_internal(0.001)
        dialog.accept()
        assert _section(window).count == 4 and _steps(window)[-1] == "Simplify boundary"
        assert window.statusBar().currentMessage() == "3 vertices were removed"


def test_clean_up_joins_and_removes_and_says_how_many():
    with program() as app:
        window = _near_square(app)
        window.actions_by_key["cleanup"].trigger()
        window.tolerance_dialog.accept()
        assert _section(window).count == 4 and _steps(window)[-1] == "Geometry cleanup"
        assert window.statusBar().currentMessage() == "1 vertices were joined and 2 collinear vertices removed"


def test_simplify_and_clean_up_need_a_section():
    with program() as app:
        window = _window(app)
        window.actions_by_key["delete_section"].trigger()
        for key in ("simplify", "cleanup", "add_vertices", "move_vertices", "delete_vertices"):
            action = window.actions_by_key[key]
            assert not action.isEnabled() and action.statusTip() == "There is no section: draw one or use a template"


# ------------------------------------------------------------ T28: DXF (RF-26 to RF-30)

from _reference import QUICK_START_SECTION  # noqa: E402

from ogr_infrablock.core.section import dxf  # noqa: E402


def _import(window, path):
    with answers(open_dxf_path=lambda w: str(path)):
        window.actions_by_key["import_dxf"].trigger()
    return getattr(window, "dxf_dialog", None)


def test_a_drawing_with_two_contours_asks_which_is_the_section():
    with program() as app, folder() as where:
        window = _window(app)
        path = where / "plano.dxf"
        dxf.save_dxf(path, {"A": ((0, 0), (1, 0), (1, 1)), "SECTION": QUICK_START_SECTION})
        dialog = _import(window, path)
        assert dialog.isVisible() and dialog.contours.count() == 2
        assert dialog.message.text() == "The drawing has 2 closed contours: choose which is the section"
        ok = dialog.buttons.button(dialog.buttons.StandardButton.Ok)
        assert not ok.isEnabled()
        dialog.contours.setCurrentRow(1)
        assert ok.isEnabled() and dialog.preview.chosen == ("closed", 1)
        dialog.accept()
        assert _section(window).vertices == QUICK_START_SECTION and _steps(window) == ["Import DXF"]


def test_a_drawing_that_does_not_close_says_where_the_gap_is_in_the_unit_of_the_project():
    with program() as app, folder() as where:
        window = _window(app)
        window.apply_settings({"units": "imperial_psf"})
        path = where / "abierto.dxf"
        path.write_text("0\nSECTION\n2\nENTITIES\n0\nLINE\n8\n0\n10\n0\n20\n0\n11\n3.048\n21\n0\n"
                        "0\nLINE\n8\n0\n10\n3.048\n20\n0\n11\n3.048\n21\n3.048\n0\nENDSEC\n0\nEOF\n", encoding="ascii")
        dialog = _import(window, path)
        assert dialog.contours.count() == 0
        assert dialog.message.text().startswith("No set of entities of the drawing forms a closed contour")
        assert "gap of 14.14 ft between (0.00, 0.00) and (10.00, 10.00)" in dialog.message.text()  # √2 · 10 ft
        assert not dialog.buttons.button(dialog.buttons.StandardButton.Ok).isEnabled()
        dialog.reject()


def test_the_unit_of_the_drawing_is_proposed_by_its_header_and_changes_what_is_read():
    with program() as app, folder() as where:
        window = _window(app)
        path = where / "cm.dxf"
        path.write_text(dxf.write_dxf({"SECTION": tuple((x * 100, y * 100) for x, y in QUICK_START_SECTION)})
                        .replace("$INSUNITS\n 70\n6", "$INSUNITS\n 70\n5"), encoding="ascii")
        dialog = _import(window, path)
        assert dialog.unit.currentData() == "cm"
        dialog.unit.setCurrentIndex(dialog.unit.findData("m"))
        assert dialog.result["unit"] == "m"
        dialog.unit.setCurrentIndex(dialog.unit.findData("cm"))
        dialog.accept()
        assert _section(window).vertices[0] == (264.5, 303.0)


def test_export_and_import_give_the_same_section():
    with program() as app, folder() as where:
        window = _window(app)
        window.run("section_set", vertices=[list(p) for p in QUICK_START_SECTION])
        window.changed()
        path = where / "sección exportada.dxf"
        with answers(save_dxf_path=lambda w, name: str(path)):
            window.actions_by_key["export_dxf"].trigger()
        assert path.exists() and "SECTION" in path.read_text(encoding="ascii")
        assert window.statusBar().currentMessage() == "The section was exported to sección exportada.dxf"
        _import(window, path).accept()
        assert all(abs(a - b) < 1e-9 for p, q in zip(_section(window).vertices, QUICK_START_SECTION)
                   for a, b in zip(p, q))


def test_a_file_that_is_not_a_dxf_says_why():
    with program() as app, folder() as where:
        window = _window(app)
        path = where / "nada.dxf"
        path.write_bytes(b"hello\n")
        _import(window, path)
        assert window.statusBar().currentMessage() == "The file is not a DXF"
