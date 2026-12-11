# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 004, RF-1, RF-4–RF-6, RF-9–RF-13, RF-29: the tab «Joint Orientations», off screen.

The table of OGR-CoreBlock, the three selectors of the combination (a joint chosen twice swaps), the arrows
and «combination k of N», the combination following its joints when a row is deleted, the note of parallel
joints, and the stereonet redrawn at every edit with the joints of the combination in their colour, the
others in grey or left out, and the axis of the tunnel."""

from __future__ import annotations

from _gui import qapp
from ogr_coreblock.ui.editors import JointRow
from ogr_ui.themes import theme_color

from ogr_infrablock.api.ops import call
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.gui.joint_values import joint_colour, orientation_text, properties_of
from ogr_infrablock.gui.joints_tab import JointsTab


def _tab(rows=None, axis=(0.0, 0.0)) -> JointsTab:
    qapp()
    workspace = Workspace(auto_compute=False)
    pid = call(workspace, "project_new")["project_id"]
    data = call(workspace, "joints_get", project_id=pid)["joints"]
    tab = JointsTab(data, properties_of(data), axis)
    if rows is not None:
        tab.table.set_rows([JointRow(d, a, "p1") for d, a in rows])
    return tab


FIVE = [(45.0, 180.0), (45.0, 60.0), (45.0, 300.0), (50.0, 180.0), (55.0, 5.0)]


def _texts(selector) -> list[str]:
    return [selector.itemText(i) for i in range(selector.count())]


def test_a_new_project_shows_its_three_joints_and_a_single_combination():
    tab = _tab()
    assert [(r.dip, r.dip_direction, r.property) for r in tab.rows()] == \
        [(45.0, 180.0, "p1"), (45.0, 60.0, "p1"), (45.0, 300.0, "p1")]
    assert [s.currentData() for s in tab.selectors] == [1, 2, 3] and _texts(tab.selectors[0]) == ["J1", "J2", "J3"]
    assert tab.count_label.text() == "Three joints: a single combination"
    assert not tab.next.isEnabled() and tab.next.toolTip() == \
        "There are only three joints: there is no other combination"
    values = tab.values()
    # spec 012: each joint carries its distributions back (none here)
    assert [{k: j[k] for k in ("dip", "dip_direction", "property")} for j in values["joints"]] == [
        {"dip": 45.0, "dip_direction": 180.0, "property": "p1"}, {"dip": 45.0, "dip_direction": 60.0, "property": "p1"},
        {"dip": 45.0, "dip_direction": 300.0, "property": "p1"}] and values["combination"] == [1, 2, 3]
    assert values["joints"][0]["dispersion"] is None and values["joints"][0]["dip_stats"]["kind"] == "none"


def test_with_five_joints_the_arrows_go_through_the_ten_combinations():
    tab = _tab(FIVE)
    assert tab.count_label.text() == "Combination 1 of 10" and tab.next.isEnabled()
    tab.next.click()
    assert tab.combination == (1, 2, 4) and tab.count_label.text() == "Combination 2 of 10"
    assert [s.currentData() for s in tab.selectors] == [1, 2, 4]
    tab.previous.click()
    tab.previous.click()
    assert tab.combination == (3, 4, 5) and tab.count_label.text() == "Combination 10 of 10"


def test_choosing_in_a_selector_the_joint_of_another_swaps_them():
    tab = _tab(FIVE)
    tab.selectors[0].setCurrentIndex(1)
    tab.selectors[0].activated.emit(1)
    assert tab.combination == (2, 1, 3)
    tab.selectors[2].setCurrentIndex(4)
    tab.selectors[2].activated.emit(4)
    assert tab.combination == (2, 1, 5) and [s.currentData() for s in tab.selectors] == [2, 1, 5]


def test_the_combination_follows_its_joints_when_rows_are_deleted():
    tab = _tab(FIVE)
    tab.set_combination((1, 4, 5))
    tab.table.view.selectRow(1)
    tab.table.delete_rows()
    assert tab.joint_count() == 4 and tab.combination == (1, 3, 4) and not tab.note.isVisibleTo(tab)
    tab.table.view.selectRow(0)
    tab.table.delete_rows()
    assert tab.combination == (1, 2, 3)
    assert tab.note.text() == "A joint of the combination was deleted: the combination is 1, 2 and 3 again"


def test_fewer_than_three_joints_cannot_be_accepted():
    tab = _tab()
    tab.table.view.selectRow(2)
    tab.table.delete_rows()
    assert tab.problem() == "At least three joints are needed: there are 2"
    assert not tab.selectors[0].isEnabled()
    tab.table.add_row()
    assert tab.problem() == "" and tab.combination == (1, 2, 3)


def test_parallel_joints_of_the_combination_are_said():
    tab = _tab([(45.0, 180.0), (45.0, 180.0), (45.0, 300.0), (60.0, 10.0)])
    assert tab.note.text() == "Joints 1 and 2 are parallel: they form no wedge"
    tab.set_combination((1, 3, 4))
    assert tab.note.text() == ""


def test_a_bad_orientation_is_not_written_and_a_good_one_redraws_the_stereonet():
    tab = _tab()
    model = tab.table.model
    assert not model.setData(model.index(0, 0), 95.0)
    assert tab.rows()[0].dip == 45.0
    assert model.setData(model.index(0, 0), 50.0) and model.setData(model.index(0, 1), 370.0)
    plane = tab.stereonet.data().plane("j1")
    assert (plane.dip, plane.dip_direction) == (50.0, 10.0)
    assert {k: tab.values()["joints"][0][k] for k in ("dip", "dip_direction", "property")} == {
        "dip": 50.0, "dip_direction": 10.0, "property": "p1"}


def test_the_stereonet_shows_the_combination_in_colour_the_others_in_grey_and_the_axis():
    tab = _tab(FIVE, axis=(30.0, 10.0))
    tab.set_combination((4, 1, 2))
    data = tab.stereonet.data()
    assert [p.key for p in data.planes] == ["j1", "j2", "j3", "j4", "j5"]
    assert data.plane("j4").colour == joint_colour(4) and data.plane("j1").colour == joint_colour(1)
    assert data.plane("j3").colour == theme_color("separator") and data.plane("j3").style == "dash"
    assert data.plane("j1").name == "J1"
    (axis,) = data.lines
    assert (axis.trend, axis.plunge, axis.trace) == (30.0, 10.0, "radius")
    tab.show_unused.setChecked(False)
    assert [p.key for p in tab.stereonet.data().planes] == ["j1", "j2", "j4"]
    tab.set_axis(90.0, 45.0)
    assert (tab.stereonet.data().lines[0].trend, tab.stereonet.data().lines[0].plunge) == (90.0, 45.0)


def test_the_colour_of_a_joint_is_that_of_its_number_and_its_orientation_has_three_figures():
    from ogr_coreblock.ui.colours import BLOCK_PALETTE

    assert [joint_colour(n) for n in (1, 2, 9)] == [BLOCK_PALETTE[0], BLOCK_PALETTE[1], BLOCK_PALETTE[0]]
    assert orientation_text(45.0, 60.0) == "45/060" and orientation_text(45.5, 5.25) == "45.5/005.2"
    assert orientation_text(0.0, 0.0) == "0/000"
