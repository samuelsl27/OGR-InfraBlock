# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 004, RF-10 and its non-functional requirement: with 30 joints, editing an orientation in the table
of «Joint Orientations» redraws the stereonet of the dialog in less than 100 ms (B2).

A timing test of the runner of OGR-CoreBlock: it runs at the end and on its own. One edit first warms up
what is loaded once; the edit measured is the next one, as the table writes it (the model of the table,
the combination, the note of parallel joints and the stereonet painted)."""

from __future__ import annotations

import time

from _gui import qapp
from ogr_coreblock.ui.editors import JointRow

from ogr_infrablock.api.ops import call
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.gui.joint_values import properties_of
from ogr_infrablock.gui.joints_tab import JointsTab

TIMED = ("test_an_edit_of_an_orientation_with_30_joints_redraws_the_stereonet_in_less_than_100_ms",)
LIMIT_S = 0.1


def test_an_edit_of_an_orientation_with_30_joints_redraws_the_stereonet_in_less_than_100_ms():
    qapp()
    workspace = Workspace(auto_compute=False)
    pid = call(workspace, "project_new")["project_id"]
    data = call(workspace, "joints_get", project_id=pid)["joints"]
    tab = JointsTab(data, properties_of(data), (30.0, 10.0))
    tab.table.set_rows([JointRow(20.0 + (n * 7) % 70, (n * 37.0) % 360.0, "p1") for n in range(30)])
    tab.resize(1000, 560)
    tab.show()
    qapp().processEvents()
    model = tab.table.model

    def edit(dip: float) -> float:
        began = time.perf_counter()
        assert model.setData(model.index(0, 0), dip)
        tab.stereonet.canvas.repaint()  # painted now, not when the event loop gets to it
        return time.perf_counter() - began

    edit(41.0)
    seconds = edit(42.0)
    assert tab.stereonet.data().plane("j1").dip == 42.0
    assert seconds < LIMIT_S, f"an edit with 30 joints took {seconds * 1000:.0f} ms"
    tab.close()
