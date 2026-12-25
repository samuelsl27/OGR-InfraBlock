# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 007, change of 2026-12-21 (first review, R01-20): a grid of water pressures whose excavation drains — RF-23 to
RF-25, RF-27 (its data) and decisions 24 to 28, 30. T15: the model, the file and the fingerprint; T16: the boundary in
the interpolation; T17: the calculation; T18: against a closed form; T19: the API and the report.

Validated against the exact seepage around a drained circular tunnel below a plane of constant pore pressure (rule 1;
decision 28): the field is built by the method of images (Harr 1962) and checked here against its own conditions."""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import numpy as np
from _fakes import UNIT_KEYS
from _wedge_projects import joint_property, project_with

from ogr_infrablock.core.excavation.frame import axes
from ogr_infrablock.core.excavation.model import axis_of
from ogr_infrablock.core.messages import FieldError, ProjectError
from ogr_infrablock.core.project import fileformat
from ogr_infrablock.core.project.model import default_project
from ogr_infrablock.core.water.interpolation import BOUNDARY_SPACING, boundary_points, interpolator
from ogr_infrablock.core.water.model import DRAINED_METHODS, WATER, PressureGrid, Water, WaterPressure, grid_of
from ogr_infrablock.core.water.pressure import (
    DRAINED_SUBDIVISION,
    SUBDIVISION,
    grid_pressure_at,
    water_context,
)
from ogr_infrablock.core.wedges.compute import compute_wedges
from ogr_infrablock.core.wedges.water import wedge_face_pressures

DATA = Path(__file__).resolve().parent / "data"
GW = 9.81
#: a box 10 m wide and 8 m high, floor at y = 0, and three joints that cut wedges from it
BOX = ((0.0, 0.0), (10.0, 0.0), (10.0, 8.0), (0.0, 8.0))
JOINTS = [(45, 180, "p1"), (45, 60, "p1"), (45, 300, "p1")]
#: piezometers around the box
AROUND = ((-4.0, -3.0), (14.0, -3.0), (14.0, 11.0), (-4.0, 11.0), (5.0, 13.0), (5.0, -5.0), (-6.0, 4.0), (16.0, 4.0))


def _grid_project(values, kind="pore_pressure", method="modified_chugh", drained=True, section=BOX, points=AROUND,
                  end_wedges=True):
    """The box (or ``section``) with its three joints of one property by the grid; the grid of ``points`` with
    ``values`` (one per point, or a function of x, y)."""

    prop = replace(joint_property("p1", 0.0, 35.0), water=WaterPressure("grid"))
    project = project_with(section, JOINTS, properties=(prop,), end_wedges=end_wedges)
    if callable(values):
        values = [float(values(x, y)) for x, y in points]
    grid = grid_of(kind, method, [[x, y, v] for (x, y), v in zip(points, values)], drained=drained)
    return project.with_section("water", Water(grid))


def _refused(action, path: str) -> FieldError:
    try:
        action()
    except FieldError as error:
        assert error.path == path, (error.path, path)
        return error
    raise AssertionError(f"accepted: {path}")


# ------------------------------------------------------------ T15: the model, the file, the fingerprint (decision 24)


def test_rf23_a_grid_does_not_drain_by_default_and_a_file_of_version_15_opens_so():
    assert PressureGrid().drained is False and default_project("metric_kpa").section("water").grid.drained is False
    loaded = fileformat.from_bytes((DATA / "format_v15.ogrib").read_bytes(), UNIT_KEYS)
    assert loaded.converted_from == 15 and loaded.project.section("water").grid.drained is False
    assert fileformat.CURRENT_VERSION >= 16  # R01-11 raised it to 17 (spec 001, decision 63)
    saved = fileformat.to_bytes(loaded.project, loaded.results, "0.0.0", "0.0.0")
    assert saved == (DATA / "format_v18.ogrib").read_bytes() and b'"drained": false' in saved
    # it goes and comes back ticked
    project = loaded.project.with_section("water", Water(grid_of("total_head", "modified_chugh", [[0, 0, 5]],
                                                                 drained=True)))
    again = fileformat.from_bytes(fileformat.to_bytes(project, {}, "0.0.0", "0.0.0"), UNIT_KEYS)
    assert again.project.section("water").grid.drained is True


def test_rf23_the_fingerprint_carries_the_box_only_when_ticked():
    grid = grid_of("pore_pressure", "modified_chugh", [[0, 0, 5], [3, 0, 6], [0, 3, 7]])
    before = {"grid": {"kind": "pore_pressure", "method": "modified_chugh",
                       "points": [[0.0, 0.0, 5.0], [3.0, 0.0, 6.0], [0.0, 3.0, 7.0]]}}
    assert WATER.fingerprint_data(Water(grid)) == before  # as before R01-20: no result goes out of date
    ticked = WATER.fingerprint_data(Water(replace(grid, drained=True)))
    assert ticked["grid"]["drained"] is True and ticked != before
    assert WATER.write(Water(grid))["grid"]["drained"] is False  # the file always says it


def test_rf24_with_the_excavation_draining_only_the_modified_chugh_interpolates():
    assert DRAINED_METHODS == ("modified_chugh",)
    points = [[0, 0, 5], [3, 0, 6], [0, 3, 7]]
    for method in ("thin_plate_spline", "local_thin_plate_spline", "chugh", "delaunay", "inverse_distance",
                   "linear_by_elevation"):
        error = _refused(lambda: grid_of("pore_pressure", method, points, drained=True), "water.grid.method")
        assert error.said.english == (f"water.grid.method: with the excavation draining, the grid is interpolated by "
                                      f"the modified Chugh method (modified_chugh), not by «{method}»")
        assert grid_of("pore_pressure", method, points).drained is False  # without the box, any
    assert grid_of("pore_pressure", "modified_chugh", points, drained=True).drained is True
    # a file that says otherwise is refused by its path
    data = {"grid": {"kind": "pore_pressure", "method": "chugh", "points": points, "drained": True}}
    _refused(lambda: WATER.read(json.loads(json.dumps(data)), "model.water"), "model.water.grid.method")
    data["grid"]["drained"] = "yes"
    _refused(lambda: WATER.read(data, "model.water"), "model.water.grid.drained")


# ------------------------------------------------------------ T16: the boundary in the interpolation (decision 24)


def test_rf24_the_help_of_the_grid_names_the_methods_of_a_draining_excavation_and_no_other():
    """R02-20: the docstring is the help of the operation (``api.help``, the MCP server); it still offered ``chugh``,
    refused since R01-20."""

    import re

    from ogr_infrablock.api.ops import water
    from ogr_infrablock.core.water.model import METHODS

    for text in (water.water_grid_set.__doc__, water.__doc__):
        named = set(re.findall(r"``(\w+)``", text)) & set(METHODS)
        assert named == set(DRAINED_METHODS), named


def test_rf23_the_boundary_is_evenly_spaced_at_most_a_metre_apart_however_the_section_is_drawn():
    ring = boundary_points(BOX)
    assert len(ring) == 36 and np.allclose(ring[0], (0.0, 0.0)) and np.allclose(ring[10], (10.0, 0.0))
    steps = np.hypot(*np.diff(np.vstack([ring, ring[:1]]), axis=0).T)
    assert np.allclose(steps, 1.0) and BOUNDARY_SPACING == 1.0
    # a circle of radius 5 drawn with 36 or with 360 sides: the same number of points, a metre apart at most
    for sides in (36, 360):
        t = np.linspace(0.0, 2.0 * np.pi, sides + 1)[:-1]
        ring = boundary_points(np.column_stack([5.0 * np.cos(t), 5.0 * np.sin(t)]))
        assert len(ring) == 32, (sides, len(ring))
        assert np.hypot(*np.diff(np.vstack([ring, ring[:1]]), axis=0).T).max() <= 1.0
        assert np.allclose(np.hypot(*ring.T), 5.0, atol=0.02)


def test_rf23_the_interpolation_is_zero_on_the_boundary_with_every_kind_and_a_point_of_the_grid_stays():
    for kind, value in (("pore_pressure", lambda x, y: 50.0), ("total_head", lambda x, y: 12.0),
                        ("pressure_head", lambda x, y: 4.0)):
        ticked = water_context(_grid_project(value, kind=kind)).grid_field()
        plain = water_context(_grid_project(value, kind=kind, drained=False)).grid_field()
        ring = boundary_points(BOX)
        local = np.column_stack([ring, np.zeros(len(ring))])
        assert np.abs(ticked.pressure(local)).max() < 1e-9, kind
        assert plain.pressure(local).min() > 1.0, kind  # without it the boundary takes the pressure of the points
    # a point of the grid on the boundary keeps its value; the boundary point there is left out
    points = AROUND + ((5.0, 0.0),)
    project = _grid_project([30.0] * len(AROUND) + [12.0], points=points)
    field = water_context(project).grid_field()
    assert abs(field.pressure(np.array([[5.0, 0.0, 0.0]]))[0] - 12.0) < 1e-12
    assert len(field.interpolation.points) == len(points) + 36 - 1


def test_rf23_the_interpolation_with_the_boundary_is_built_once():
    project = _grid_project(lambda x, y: 40.0)
    grid, section = project.section("water").grid, project.section("section").vertices
    assert interpolator(grid, section) is interpolator(grid, section)
    assert interpolator(grid, section) is not interpolator(grid)
    assert interpolator(replace(grid, drained=False), section) is interpolator(grid)  # without the box, no boundary


# ------------------------------------------------------------ T17: the calculation (decisions 25 to 27)


def _faces(project, number):
    frame = axes(*axis_of(project))
    out = []
    for face in wedge_face_pressures(project, number, 400) or []:
        local = np.asarray(face["centroids"]).reshape(-1, 3) @ frame.T
        out.append((local, np.asarray(face["pressure"])))
    return out


def test_rf25_the_perimeter_wedges_take_the_boundary_and_no_d_over_d():
    project = _grid_project(lambda x, y: 6.0 + 2.0 * x - 1.5 * y)
    field = water_context(project).grid_field()
    assert field.of_wedge("perimeter") is field and not field.zero and field.tolerance == DRAINED_SUBDIVISION
    wedges = compute_wedges(project)
    perimeter = [w for w in wedges.wedges if w.kind == "perimeter" and w.valid]
    assert perimeter
    for wedge in perimeter:
        for local, pressure in _faces(project, wedge.number):
            if len(local):
                expected = np.maximum(field.pressure(local), 0.0)
                assert np.allclose(pressure, expected, rtol=0.0, atol=1e-9), wedge.number


def test_rf25_an_end_wedge_takes_the_grid_without_the_boundary_and_zero_pressure_on_its_face():
    """A hydrostatic grid (a constant total head) gives γw·(h − y) with any method; with the box ticked the end wedges
    take it times min(1, d/D) from their face: what a property by elevation with «zero pressure on the boundary»
    gives them (decision 6), to the rounding."""

    level = 14.0
    ticked = _grid_project(lambda x, y: level, kind="total_head")
    by_elevation = ticked.with_section("joints", replace(
        ticked.section("joints"), properties=(replace(joint_property("p1", 0.0, 35.0),
                                                      water=WaterPressure("elevation", elevation=level,
                                                                          zero_on_boundary=True)),)))
    end = water_context(ticked).grid_field().of_wedge("end")
    assert end.zero and end.end is None and end.tolerance == SUBDIVISION
    assert end.interpolation is interpolator(ticked.section("water").grid)  # without the boundary
    mine = {w.number: w for w in compute_wedges(ticked).wedges}
    theirs = {w.number: w for w in compute_wedges(by_elevation).wedges}
    ends = [n for n, w in mine.items() if w.kind == "end" and w.valid]
    assert ends
    for number in ends:
        for a, b in zip(mine[number].joints, theirs[number].joints):
            assert abs(a.water_force - b.water_force) <= 1e-9 * max(b.water_force, 1.0), (number, a, b)
        assert abs(mine[number].fs - theirs[number].fs) <= 1e-9 * abs(theirs[number].fs)


def test_rf23_without_the_box_the_grid_is_as_before():
    level = 14.0
    plain = _grid_project(lambda x, y: level, kind="total_head", method="local_thin_plate_spline", drained=False)
    field = water_context(plain).grid_field()
    assert field.end is None and field.tolerance == SUBDIVISION and not field.zero
    assert field.interpolation is interpolator(plain.section("water").grid)
    # a hydrostatic grid gives what a property by elevation gives, on every wedge
    by_elevation = plain.with_section("joints", replace(
        plain.section("joints"), properties=(replace(joint_property("p1", 0.0, 35.0),
                                                     water=WaterPressure("elevation", elevation=level)),)))
    mine = compute_wedges(plain).wedges
    theirs = compute_wedges(by_elevation).wedges
    for a, b in zip(mine, theirs):
        if b.valid:
            assert abs(a.fs - b.fs) <= 1e-6 * abs(b.fs), (a.number, a.fs, b.fs)


# ------------------------------------------------------------ T18: against a closed form (rule 1, decision 28)

#: a drained circular tunnel of radius R, its centre at the origin, a plane of constant pore pressure γw·H at y = D
R, D, H = 5.0, 15.0, 10.0
A = (D * D - R * R) ** 0.5
#: the ratio of the distances to the two poles on the circle (Apollonius)
K = (R - D + A) / (D + A - R)


def _exact(x, y):
    """The pore pressure (kPa) of the steady seepage around the tunnel, by the method of images (Harr 1962): with the
    poles (0, D − a) inside the tunnel and (0, D + a) its image, a = √(D² − R²), u = γw·H·(1 − ln(ρ₁/ρ₂)/ln k) is
    harmonic (the logarithm of a distance is), nil on the circle (ρ₁/ρ₂ = k there) and γw·H on the plane y = D
    (ρ₁ = ρ₂). The head h = y + u/γw is harmonic too: a seepage with zero pressure on the boundary of the tunnel."""

    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    near = np.hypot(x, y - (D - A))
    image = np.hypot(x, y - (D + A))
    return GW * H * (1.0 - np.log(near / image) / np.log(K))


def test_the_closed_form_meets_its_conditions():
    t = np.linspace(0.0, 2.0 * np.pi, 50)
    assert np.abs(_exact(R * np.cos(t), R * np.sin(t))).max() < 1e-10
    assert np.allclose(_exact(np.array([-40.0, 0.0, 25.0]), np.full(3, D)), GW * H, rtol=1e-12)
    # its Laplacian is zero (five points, h = 1 cm) at points around the tunnel
    h = 0.01
    for x, y in ((7.0, 0.0), (0.0, -8.0), (-6.0, 4.0), (3.0, 9.0)):
        laplacian = (_exact(x + h, y) + _exact(x - h, y) + _exact(x, y + h) + _exact(x, y - h) - 4 * _exact(x, y)) / h ** 2
        assert abs(laplacian) < 1e-4 * GW * H, (x, y, laplacian)


def _errors(drained: bool) -> np.ndarray:
    """The error of the water force of each joint of the valid perimeter wedges, in % of their mean exact force: the
    tunnel drawn with 36 sides, the three joints of the box, 8 piezometers at 1.6 R with the exact pressure."""

    t = np.linspace(0.0, 2.0 * np.pi, 37)[:-1]
    circle = tuple(zip(5.0 * np.cos(t), 5.0 * np.sin(t)))
    angle = np.radians(np.arange(8) * 45.0 + 22.5)
    piezometers = tuple(zip(1.6 * R * np.cos(angle), 1.6 * R * np.sin(angle)))
    project = _grid_project(lambda x, y: _exact(x, y), section=circle, points=piezometers, drained=drained,
                            end_wedges=False)
    frame = axes(*axis_of(project))
    exact, mine = [], []
    for wedge in compute_wedges(project).wedges:
        if wedge.kind != "perimeter" or not wedge.valid:
            continue
        for k, face in enumerate(wedge_face_pressures(project, wedge.number, 2000)):
            if face["areas"]:
                local = np.asarray(face["centroids"]) @ frame.T
                exact.append(float((_exact(local[:, 0], local[:, 1]) * np.asarray(face["areas"])).sum()))
                mine.append(wedge.joints[k].water_force)
    exact, mine = np.array(exact), np.array(mine)
    assert len(exact) >= 12
    return (mine - exact) / exact.mean() * 100.0


def test_rf23_rf24_with_the_excavation_draining_the_force_of_the_joints_is_that_of_the_closed_form():
    ticked = _errors(True)
    assert np.abs(ticked).mean() < 15.0 and ticked.min() > -25.0, ticked
    # without it the grid does not know the pressure falls to zero at the excavation: many times the force
    assert _errors(False).mean() > 100.0


# ------------------------------------------------------------ T22: «zero pressure on the boundary» (decision 31, R01-21)


def _below_a_table(c: float):
    """The pore pressure (kPa) of the steady seepage towards the drained tunnel of radius R (centre at the origin) from
    a horizontal water table held at y = c: u/γw = (c − y) + φ, φ harmonic, nil at y = c and −(c − y) on the circle. The
    map w = (z + ia)/(z − ia), z = x + i(y − c), a = √(c² − R²), takes the rock below the table to the ring α ≤ |w| ≤ 1
    and φ is there its Fourier series (Harr 1962: seepage by conformal mapping)."""

    a = (c * c - R * R) ** 0.5
    alpha = abs((R - 1j * c + 1j * a) / (R - 1j * c - 1j * a))
    q = alpha * np.exp(2j * np.pi * np.arange(1024) / 1024)
    f = np.fft.rfft((1j * a * (q + 1.0) / (q - 1.0)).imag) / 1024

    def pressure(x, y):
        z = np.asarray(x, dtype=float) + 1j * (np.asarray(y, dtype=float) - c)
        w = (z + 1j * a) / (z - 1j * a)
        r, t = np.clip(np.abs(w), alpha, 1.0), np.angle(w)
        phi = f[0].real * np.log(r) / np.log(alpha)
        for n in range(1, 41):
            phi = phi + 2.0 * (f[n] * np.exp(1j * n * t)).real * (r ** n - r ** -n) / (alpha ** n - alpha ** -n)
        return GW * (c - np.asarray(y, dtype=float) + phi)

    return pressure


def test_decision31_the_seepage_from_a_water_table_meets_its_conditions():
    exact, t, h = _below_a_table(15.0), np.linspace(0.0, 2.0 * np.pi, 50), 0.02
    assert np.abs(exact(R * np.cos(t), R * np.sin(t))).max() < 1e-9
    assert np.abs(exact(np.array([-40.0, 0.0, 25.0]), np.full(3, 15.0))).max() < 1e-9
    for x, y in ((7.0, 0.0), (0.0, -8.0), (-6.0, 4.0), (3.0, 9.0)):
        laplacian = (exact(x + h, y) + exact(x - h, y) + exact(x, y + h) + exact(x, y - h) - 4 * exact(x, y)) / h ** 2
        assert abs(laplacian) < 1e-3, (x, y, laplacian)


def _ratios(dip: float) -> list:
    """(depth of the wedge into the rock in widths of the tunnel, water force of the program over that of the closed
    form) of each joint of the perimeter wedges of three joints of this dip, the water table 10 m above the crown."""

    t = np.linspace(0.0, 2.0 * np.pi, 37)[:-1]
    circle = tuple(zip(R * np.cos(t), R * np.sin(t)))
    prop = replace(joint_property("p1", 0.0, 35.0), water=WaterPressure("elevation", elevation=15.0,
                                                                        zero_on_boundary=True))
    project = project_with(circle, [(dip, 180, "p1"), (dip, 60, "p1"), (dip, 300, "p1")], properties=(prop,),
                           end_wedges=False)
    exact, frame, out = _below_a_table(15.0), axes(*axis_of(project)), []
    for number in range(1, 9):
        faces = wedge_face_pressures(project, number, 1500)
        if not faces:
            continue
        corners = np.concatenate([np.asarray(f["vertices"]).reshape(-1, 3) for f in faces if f["areas"]]) @ frame.T
        depth = (np.hypot(corners[:, 0], corners[:, 1]).max() - R) / (2.0 * R)
        for face in faces:
            if face["areas"]:
                at, area = np.asarray(face["centroids"]) @ frame.T, np.asarray(face["areas"])
                true = np.where(at[:, 1] < 15.0, np.maximum(exact(at[:, 0], at[:, 1]), 0.0), 0.0)
                if (true * area).sum() > 1.0:  # kN
                    out.append((depth, float((np.asarray(face["pressure"]) * area).sum() / (true * area).sum())))
    return out


def test_decision31_it_gives_more_water_than_the_seepage_in_a_wedge_shallower_than_the_tunnel_is_wide():
    ratios = _ratios(45.0) + _ratios(75.0)
    assert max(depth for depth, _q in ratios) > 0.5
    shallow = [q for depth, q in ratios if depth < 1.0]
    assert len(shallow) >= 9 and min(shallow) > 1.0, ratios


def test_decision31_it_can_give_less_in_a_deeper_wedge():
    deep = [q for depth, q in _ratios(85.0) if depth > 1.0]
    assert deep and min(deep) < 0.9, deep


# ------------------------------------------------------------ T19: the API and the report (RF-27, decisions 29, 30)


def _api_project():
    from ogr_infrablock.api.ops import call
    from ogr_infrablock.api.workspace import Workspace

    workspace = Workspace()
    pid = call(workspace, "project_new")["project_id"]
    call(workspace, "section_set", project_id=pid, vertices=[list(p) for p in BOX], compute=False)
    return workspace, pid, call


def test_rf23_rf24_the_api_ticks_the_box_in_one_step_and_refuses_another_method():
    workspace, pid, call = _api_project()
    call(workspace, "water_grid_set", project_id=pid, points=[[x, y, 30.0] for x, y in AROUND], compute=False)
    try:
        call(workspace, "water_grid_set", project_id=pid, drained=True)
    except FieldError as error:
        assert error.path == "water.grid.method"
    else:
        raise AssertionError("the local thin plate spline was accepted with the box")
    assert call(workspace, "water_grid_get", project_id=pid)["grid"]["drained"] is False
    done = call(workspace, "water_grid_set", project_id=pid, drained=True, method="modified_chugh")
    assert done["grid"]["drained"] is True and done["grid"]["method"] == "modified_chugh"
    steps = call(workspace, "history", project_id=pid)["steps"]
    assert steps[-1] == "Water pressure grid"
    call(workspace, "undo", project_id=pid)
    assert call(workspace, "water_grid_get", project_id=pid)["grid"]["drained"] is False


def test_rf27_water_at_gives_the_pressure_a_perimeter_wedge_takes_and_none_inside():
    workspace, pid, call = _api_project()
    call(workspace, "water_grid_set", project_id=pid, points=[[x, y, 30.0 + x] for x, y in AROUND],
         method="modified_chugh", drained=True, compute=False)
    got = call(workspace, "water_at", project_id=pid, points=[[5.0, 4.0], [5.0, 9.0], [-2.0, -2.0], [-2.0, 4.0]])
    assert got["drained"] is True and got["pressures"][0] is None  # inside the excavation
    project = workspace.get(pid).project
    expected = np.maximum(water_context(project).grid_field().pressure(np.array([[5.0, 9.0, 0.0], [-2.0, -2.0, 0.0],
                                                                                  [-2.0, 4.0, 0.0]])), 0.0)
    assert np.allclose(got["pressures"][1:], expected, atol=1e-12) and min(got["pressures"][1:]) > 0.0
    values, secondary = grid_pressure_at(project, np.array([[5.0, 9.0]]))
    assert values[0] == got["pressures"][1] and secondary == 0


def test_rf27_water_at_is_refused_in_a_shaft_and_without_points():
    workspace, pid, call = _api_project()
    for arguments, english in (({}, "The water pressure grid has no points"),):
        try:
            call(workspace, "water_at", project_id=pid, points=[[1.0, 1.0]], **arguments)
        except ProjectError as error:
            assert error.said.english == english
        else:
            raise AssertionError("accepted without points")
    call(workspace, "water_grid_set", project_id=pid, points=[[1, 1, 5], [2, 1, 6], [1, 2, 7]], compute=False)
    call(workspace, "settings_set", project_id=pid, mode="shaft", compute=False)
    try:
        call(workspace, "water_at", project_id=pid, points=[[1.0, 1.0]])
    except ProjectError as error:
        assert error.said.english == "In a vertical shaft the water pressure grid is not used: the water is given by depth"
    else:
        raise AssertionError("accepted in a shaft")


def test_decision30_the_report_says_the_method_and_whether_the_excavation_drains():
    from ogr_infrablock.api.report.content import build_report
    from ogr_infrablock.api.report.document import Pairs

    workspace, pid, call = _api_project()
    joints = call(workspace, "joints_get", project_id=pid)["joints"]
    properties = [dict(p) for p in joints["properties"]]
    properties[0]["water"] = {**properties[0]["water"], "type": "grid"}
    call(workspace, "joints_set", project_id=pid, properties=properties, compute=False)
    call(workspace, "water_grid_set", project_id=pid, points=[[x, y, 30.0] for x, y in AROUND], compute=False)
    blocks = build_report(workspace, pid).heading("water").blocks
    assert blocks[-1] == Pairs((("Interpolation", "Local thin plate spline"), ("The excavation drains", "No")))
    call(workspace, "water_grid_set", project_id=pid, method="modified_chugh", drained=True, compute=False)
    blocks = build_report(workspace, pid).heading("water").blocks
    assert blocks[-1] == Pairs((("Interpolation", "Modified Chugh"), ("The excavation drains", "Yes")))
