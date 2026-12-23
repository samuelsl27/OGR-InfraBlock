# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001, decision 64 (Revision 01, R01-11, RF-5): «View» in submenus, at most 20 entries a level.

Before: 67 entries in its first level (and four submenus of options)."""

from __future__ import annotations

from _gui import program, qapp

from ogr_ui import command_search
from ogr_ui.i18n import set_language

from ogr_infrablock.gui.actions import ACTIONS, VIEW_SUBMENUS

#: at most this many entries in each level of «View»
MOST = 20


def tree(menu, path=()):
    """Every level of ``menu``: (its path, its entries without separators)."""

    entries = [a for a in menu.actions() if not a.isSeparator()]
    levels = [(path, entries)]
    for action in entries:
        if action.menu() is not None:
            levels += tree(action.menu(), path + (action.text(),))
    return levels


def in_tree(menu) -> list:
    return [a for _path, entries in tree(menu) for a in entries]


def test_decision64_view_has_at_most_20_entries_a_level_in_english_and_in_spanish():
    for language in ("en", "es"):
        set_language(language)
        try:
            with program() as app:
                window = app.new_project()
                levels = tree(window.menus["view"])
                assert all(len(entries) <= MOST for _path, entries in levels), \
                    [(p, len(e)) for p, e in levels if len(e) > MOST]
                assert len(levels[0][1]) == 19 and len(levels) >= 10
        finally:
            set_language("en")


def test_decision64_every_action_of_view_is_once_in_its_tree_and_in_the_submenu_its_table_says():
    with program() as app:
        window = app.new_project()
        found = in_tree(window.menus["view"])
        for spec in ACTIONS:
            if spec.menu != "view":
                assert not spec.submenu, spec.key
                continue
            action = window.actions_by_key[spec.key]
            assert found.count(action) == 1, spec.key
            where = next(path for path, entries in tree(window.menus["view"]) if action in entries)
            assert where == ((VIEW_SUBMENUS[spec.submenu],) if spec.submenu else ()), (spec.key, where)


def test_decision64_the_first_level_in_its_order():
    with program() as app:
        window = app.new_project()
        first = [a.text() for a in window.menus["view"].actions() if not a.isSeparator()]
        assert first == ["Find Command...", "Select View", "Zoom All", "View Limits...", "Grid and Snap",
                         "Toolbars and Panels", "Filter Wedge Info...", "Display Options...", "Grayscale",
                         "Data Tips", "3D View", "Measure", "Bolts", "Contours", "Water Grid", "End Wedge Visibility",
                         "Tunnel Axis Plot", "Probability", "Open Report in Browser"]


def test_decision64_the_submenus_of_options_are_inside_their_group():
    with program() as app:
        window = app.new_project()
        levels = dict(tree(window.menus["view"]))
        assert "Wedge Visibility" in [a.text() for a in levels[("3D View",)]]
        assert "Bolt Failure Mode" in [a.text() for a in levels[("Bolts",)]]
        contours = [a.text() for a in levels[("Contours",)]]
        assert contours[-1] == "Contour Options..." and len(contours) == 11
        assert [a.text() for a in levels[("Measure",)]] == ["Length & Angles", "Snap to Wedges", "Snap to Excavation",
                                                            "Snap to Bolts"]
        assert [a.text() for a in levels[("Select View",)]][:3] == ["Opening Section", "Stereonet", "3D Wedge View"]


def test_decision64_the_command_search_finds_the_entries_of_the_submenus_with_their_path():
    with program() as app:
        window = app.new_project()
        found = command_search.entries(window)
        plan = next(e for e in found if e.action is window.actions_by_key["view_plan"])
        assert plan.where == "View › 3D View"
        qapp().processEvents()
