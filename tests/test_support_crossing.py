# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 009, decision 37 (R01-08, RF-8): why a bolt put in does not act, read in the section, without a window.

The quick-start tutorial of the reference program with its pattern of the support tutorial (which acts on the roof,
lower left and lower right wedges) and spot bolts put on purpose: one that ends inside the roof wedge, one that crosses
it in the section far along the axis, where the wedge is not, one that points into the excavation, and one at the near
end inside the face of its wedge, too short to leave it."""

from __future__ import annotations

import numpy as np
from _reference import QUICK_START_SECTION, SUPPORT_TUTORIAL_POINTS

from ogr_infrablock.api.ops import call
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.core.support import layout
from ogr_infrablock.core.support.crossing import _regions, _segment_in_polygon, crossing
from ogr_infrablock.core.wedges.analysis import KEY

START, END = (list(p) for p in SUPPORT_TUTORIAL_POINTS)


def _quick_start():
    workspace = Workspace()
    pid = call(workspace, "project_new")["project_id"]
    call(workspace, "section_set", project_id=pid, vertices=[list(v) for v in QUICK_START_SECTION])
    call(workspace, "excavation_set", project_id=pid, trend=45.0, plunge=0.0)
    call(workspace, "joints_set", project_id=pid,
         joints=[{"dip": 60.0, "dip_direction": 30.0, "property": "rough"},
                 {"dip": 60.0, "dip_direction": 150.0, "property": "smooth"},
                 {"dip": 60.0, "dip_direction": 270.0, "property": "smooth"}],
         properties=[{"key": "rough", "name": "Rough", "model": "mohr_coulomb",
                      "parameters": {"mohr_coulomb": [10.0, 35.0, 0.0]}},
                     {"key": "smooth", "name": "Smooth", "model": "mohr_coulomb",
                      "parameters": {"mohr_coulomb": [0.0, 20.0, 0.0]}}])
    return workspace, pid


def _state(workspace, pid):
    document = workspace.get(pid)
    call(workspace, "compute", project_id=pid)
    return document.project, document.results[KEY].data


def _roof_point(project, data) -> list[float]:
    """The point of the contour nearest the centre of the region of the roof wedge [8] (in its face)."""

    roof = next(w for w in data["wedges"] if w["number"] == 8)
    centre = np.mean(np.asarray(roof["outline"], dtype=float), axis=0)
    return list(layout.Contour(project.section("section").vertices).nearest(centre))


def test_decision37_a_pattern_that_acts_is_said_to_act():
    workspace, pid = _quick_start()
    call(workspace, "support_add", project_id=pid, kind="patterns", item={"length": 5.0, "start": START, "end": END})
    project, data = _state(workspace, pid)
    got = crossing(project, data, "patterns", 0)
    assert got.case == "acts" and got.acts == [3, 6, 8]


def test_decision37_the_three_cases_of_a_spot_bolt_that_does_not_act():
    workspace, pid = _quick_start()
    project, data = _state(workspace, pid)
    point = _roof_point(project, data)
    # shorter than the roof wedge is deep there (its apex height is 3.85 m): it ends inside, no anchorage (RF-22)
    call(workspace, "support_add", project_id=pid, kind="spot_bolts", item={"length": 0.5, "point": point})
    # long enough, but 1000 m along the axis, where the roof wedge is not: it crosses it only in the section
    call(workspace, "support_add", project_id=pid, kind="spot_bolts",
         item={"length": 10.0, "point": point, "offset": 1000.0})
    # pointing into the excavation (90° from X at the roof: straight down)
    call(workspace, "support_add", project_id=pid, kind="spot_bolts",
         item={"length": 10.0, "point": point, "orientation": {"kind": "angle_x", "angle": 270.0}})
    # the same as the second at z = 0: it acts
    call(workspace, "support_add", project_id=pid, kind="spot_bolts", item={"length": 10.0, "point": point})
    project, data = _state(workspace, pid)
    short, far, down, acting = (crossing(project, data, "spot_bolts", k) for k in range(4))
    assert short.case == "ends_inside" and short.ends_inside == [8] and not short.acts
    assert far.case == "through" and far.through == [8] and not far.acts
    assert down.case == "none"
    assert acting.case == "acts" and 8 in acting.acts


def test_decision37_a_bolt_of_an_end_inside_the_face_of_its_wedge_that_does_not_act():
    workspace, pid = _quick_start()
    project, data = _state(workspace, pid)
    near = next(w for w in data["wedges"] if w["number"] == 9)
    centre = [float(v) for v in np.mean(np.asarray(near["outline"], dtype=float), axis=0)]
    call(workspace, "support_add", project_id=pid, kind="end_spot_bolts",
         item={"end": "near", "length": 0.05, "point": centre})
    call(workspace, "support_add", project_id=pid, kind="end_spot_bolts",
         item={"end": "near", "length": 30.0, "point": centre})
    project, data = _state(workspace, pid)
    short, long_ = crossing(project, data, "end_spot_bolts", 0), crossing(project, data, "end_spot_bolts", 1)
    assert short.case == "face" and short.face == [9]
    assert long_.case == "acts" and long_.acts == [9]


def test_decision37_a_cut_wedge_is_read_by_its_pieces():
    square = [[0.0, 0.0], [10.0, 0.0], [10.0, 10.0], [0.0, 10.0]]
    piece = [[0.0, 0.0], [4.0, 0.0], [4.0, 4.0], [0.0, 4.0]]
    data = {"wedges": [{"number": 2, "kind": "perimeter", "valid": True, "outline": square,
                        "pieces": [{"points": piece, "edges": []}]}]}
    (number, polygons), = _regions(data, "perimeter")
    assert number == 2 and len(polygons) == 1 and polygons[0].tolist() == piece
    # a segment across the square above the piece crosses the wedge uncut, not the cut one
    assert _segment_in_polygon([-1.0, 7.0], [11.0, 7.0], np.asarray(square, dtype=float), 1e-9) == (True, False)
    assert _segment_in_polygon([-1.0, 7.0], [11.0, 7.0], polygons[0], 1e-9) == (False, False)
    assert _segment_in_polygon([2.0, 0.0], [2.0, 3.0], polygons[0], 1e-9) == (True, True)
    assert _segment_in_polygon([2.0, 0.0], [2.0, 6.0], polygons[0], 1e-9) == (True, False)
