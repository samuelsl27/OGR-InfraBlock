# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The water pressure of each joint property of a project at the points of a joint (spec 007, RF-2 to RF-5,
RF-7, RF-8, RF-14, RF-16, RF-17; plan, «La presión de una junta, como "campo"» and «Posición a lo largo del
pozo»).

:func:`water_context` reads, once per calculation, what the water of a project needs: the axes, the mode, the
length, the unit weight of water, the surface or plane that is a piezometric line and the interpolation of the
grid. :meth:`WaterContext.field` gives, for a joint property, its :class:`PressureField` or why it has no water
(RF-17). A field gives the nominal pressure (kPa, negative above the water: OGR-CoreBlock cuts it at zero,
007 RF-8, RF-11) at points in the local axes X, Y, Z of the excavation (spec 003; m):

- constant: u = p (RF-2);
- by elevation: u = γw·(z_w − y) (RF-3; decision 4: y, the Y of the point in the section);
- by surface: u = γw·(y_s(x) − y), y_s the highest Y of the surface at the X of the point, horizontal beyond its
  ends (RF-4, decision 5);
- by the grid: u = v(x, y) for a pore pressure, γw·(h(x, y) − y) for a total head and γw·h_p(x, y) for a
  pressure head (RF-14), interpolated (``interpolation``);
- in a shaft, by distance or by plane: u = γw·(d + z₀ − Z) (RF-8, decision 8), z₀ the depth below the roof end
  of the plane Z = 0 of the wedge (``depth_of_section``): half the length for a perimeter wedge, 0 for the roof
  wedge [9], the length for the floor wedge [10].

The first four in a tunnel and the last two in a shaft are linear in the points (``linear``): their pressure at
the vertices of a polygon is integrated exactly by OGR-CoreBlock; by surface and by grid are functions of the
points (integrated by subdivision). «Zero pressure on the boundary» (RF-5) is applied by the calculation of the
wedges, which knows the distance of each point to the excavation.

A grid whose excavation drains (RF-23, RF-25; decisions 24 and 26) gives a perimeter wedge the interpolation with the
boundary of the section at zero pressure, and an end wedge the one without it, times min(1, d/D) from the plane of the
face (as «zero pressure on the boundary», RF-5): the field of the end wedges is :attr:`PressureField.end`. The grid
is in the plane of the section and says nothing along the axis, so the face is drained only by d/D; and the
boundary of the section around an end wedge, inside it, would leave it with no water at all.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from ogr_infrablock.core.messages import Said, Term, say
from ogr_infrablock.core.water.model import (
    CONSTANT,
    DISTANCE,
    ELEVATION,
    GRID,
    NONE,
    PLANE,
    PORE_PRESSURE,
    PRESSURE_HEAD,
    SHAFT_TYPES,
    SURFACE,
    TOTAL_HEAD,
    TUNNEL_TYPES,
    TYPE_TEXTS,
)

#: RF-7, decision 7: above this plunge (degrees) the result says the pressure is taken as in a horizontal tunnel
PLUNGE_NOTE = 5.0
#: decision 16: the change of the force between two levels of the subdivision at which it stops (OGR-CoreBlock's)
SUBDIVISION = 1e-4
#: decision 27: the same with the boundary of a draining excavation in the grid. Chugh's methods jump where the
#: nearest point of a quadrant changes, and with the boundary every metre the jumps are many and near the joints: the
#: change halves at each level and 1e-4 is not reached before the last one (fifteen times the time). Stopping at 1 %
#: leaves an error of that order, against the 5 to 15 % of the interpolation itself (R01-20)
DRAINED_SUBDIVISION = 1e-2
#: the types taken in the plane of the section (RF-7)
SECTION_TYPES = (ELEVATION, SURFACE, GRID)
#: the words of the modes in the messages (texts of the interface)
MODE_TERMS = {"tunnel": "a tunnel", "shaft": "a vertical shaft"}
#: the words of the surfaces in the messages (texts of the interface)
SURFACE_TERMS = {"ground": "ground surface", "truncation": "truncation surface"}


def piezometric_line(vertices, x) -> np.ndarray:
    """RF-4, decision 5: the highest Y of the polyline ``vertices`` at each X of ``x`` (m), horizontal beyond its
    ends (the Y of its leftmost or rightmost vertex, the highest if several)."""

    points = np.asarray(vertices, dtype=float)
    x = np.asarray(x, dtype=float)
    a, b = points[:-1], points[1:]
    low, high = np.minimum(a[:, 0], b[:, 0]), np.maximum(a[:, 0], b[:, 0])
    span = (x[..., None] >= low) & (x[..., None] <= high) & (high > low)
    with np.errstate(invalid="ignore", divide="ignore"):
        t = (x[..., None] - a[:, 0]) / (b[:, 0] - a[:, 0])
    y = np.where(span, a[:, 1] + t * (b[:, 1] - a[:, 1]), -np.inf)
    # a vertical segment at that X counts with its highest end
    vertical = (high == low) & (x[..., None] == low)
    y = np.where(vertical, np.maximum(a[:, 1], b[:, 1]), y)
    top = y.max(axis=-1)
    left_x, right_x = points[:, 0].min(), points[:, 0].max()
    left_y = points[points[:, 0] == left_x, 1].max()
    right_y = points[points[:, 0] == right_x, 1].max()
    top = np.where(x < left_x, left_y, top)
    top = np.where(x > right_x, right_y, top)
    return np.where(np.isfinite(x), top, np.nan)


@dataclass
class PressureField:
    """The water pressure of one joint property in one project. ``type`` of the property; ``linear``: the
    pressure is linear in the points (its values at the vertices of a polygon are enough); ``zero``: nil on the
    boundary (RF-5, applied by the calculation of the wedges). ``secondary`` and ``evaluated`` count the points
    of the grid that needed the secondary methods (RF-13)."""

    type: str
    linear: bool
    zero: bool
    unit_weight: float
    constant: float = 0.0
    level: float = 0.0  # the elevation of the water table, or d of a shaft
    surface: tuple = ()
    grid_kind: str = PORE_PRESSURE
    interpolation: object = None
    secondary: int = 0
    evaluated: int = 0
    end: "PressureField | None" = None  # RF-25: that of the end wedges, when it is another one
    tolerance: float = SUBDIVISION  # decision 27: the change at which its integration by subdivision stops

    def of_wedge(self, kind: str) -> "PressureField":
        """The field of a wedge of ``kind`` («perimeter» or «end»): :attr:`end` for an end wedge if there is one."""

        return self.end if kind == "end" and self.end is not None else self

    def pressure(self, local, z0: float = 0.0) -> np.ndarray:
        """The nominal pressure (kPa) at the points ``local`` (..., 3) in the local axes (m), for a wedge whose
        plane Z = 0 is at the depth ``z0`` below the roof end of a shaft (m); NaN where a point is NaN."""

        local = np.asarray(local, dtype=float)
        x, y, z = local[..., 0], local[..., 1], local[..., 2]
        gw = self.unit_weight
        if self.type == CONSTANT:
            return np.where(np.isfinite(x), self.constant, np.nan)
        if self.type == ELEVATION:
            return gw * (self.level - y)
        if self.type in (DISTANCE, PLANE):
            return gw * (self.level + z0 - z)
        if self.type == SURFACE:
            return gw * (piezometric_line(self.surface, x) - y)
        if self.type == GRID:
            got = self.interpolation.at(np.stack([x.reshape(-1), y.reshape(-1)], axis=-1))
            values = got.values.reshape(x.shape)
            asked = np.isfinite(x.reshape(-1))
            self.evaluated += int(asked.sum())
            self.secondary += int(got.secondary.sum())
            if self.grid_kind == TOTAL_HEAD:
                return gw * (values - y)
            if self.grid_kind == PRESSURE_HEAD:
                return gw * values
            return values
        return np.where(np.isfinite(x), 0.0, np.nan)


@dataclass(frozen=True)
class WaterContext:
    """What the water of a project needs, read once (see :func:`water_context`)."""

    shaft: bool
    plunge: float
    length: float
    unit_weight: float
    surface: tuple | None  # the vertices of the surface that is the piezometric line, or None
    misfit: str | None  # the kind of the surface that does not fit the section (no piezometric line), or None
    plane: float | None  # the distance of the plane at the roof end of a shaft, or None
    grid: object
    section: tuple = ()  # the vertices of the section: the boundary of a draining excavation (RF-23)

    def field(self, prop) -> PressureField | Said | None:
        """The pressure field of the joint property ``prop``, None when it has no water, or why its type cannot
        be applied (RF-17)."""

        water, name = prop.water, prop.name
        kind = water.type
        if kind == NONE:
            return None
        allowed = SHAFT_TYPES if self.shaft else TUNNEL_TYPES
        if kind not in allowed:
            mode = "tunnel" if kind in TUNNEL_TYPES else "shaft"
            return say("water.mode", type=Term(TYPE_TEXTS[kind]), name=name, mode=Term(MODE_TERMS[mode]))
        gw = self.unit_weight
        if kind == CONSTANT:
            return PressureField(kind, True, False, gw, constant=water.pressure)
        if kind == ELEVATION:
            return PressureField(kind, not water.zero, water.zero, gw, level=water.elevation)
        if kind == SURFACE:
            if self.surface is None:
                if self.misfit is not None:
                    return say("water.surface_ignored", name=name, surface=Term(SURFACE_TERMS[self.misfit]))
                return say("water.no_surface", name=name)
            return PressureField(kind, False, water.zero, gw, surface=self.surface)
        if kind == GRID:
            if not self.grid.points:
                return say("water.empty_grid", name=name)
            return self.grid_field()
        if not math.isfinite(self.length):
            return say("water.no_length", name=name)
        if kind == DISTANCE:
            return PressureField(kind, not water.zero, water.zero, gw, level=water.distance)
        if self.plane is None:  # PLANE
            return say("water.no_plane", name=name)
        return PressureField(kind, not water.zero, water.zero, gw, level=self.plane)

    def grid_field(self) -> PressureField:
        """RF-12 to RF-14, RF-23, RF-25: the field of the grid (which has points). When the excavation drains, the
        interpolation takes the boundary of the section with zero pressure, and the end wedges take the one without
        it with zero pressure on their face (decision 26)."""

        from ogr_infrablock.core.water.interpolation import interpolator

        grid, gw = self.grid, self.unit_weight
        plain = interpolator(grid)
        if not (grid.drained and len(self.section) >= 3):
            return PressureField(GRID, False, False, gw, grid_kind=grid.kind, interpolation=plain)
        end = PressureField(GRID, False, True, gw, grid_kind=grid.kind, interpolation=plain)
        return PressureField(GRID, False, False, gw, grid_kind=grid.kind,
                             interpolation=interpolator(grid, self.section), end=end, tolerance=DRAINED_SUBDIVISION)

    def depth_of_section(self, kind: str, end: str | None) -> float:
        """RF-8, decision 8: the depth below the roof end of a shaft of the plane Z = 0 of a wedge (m): half the
        length for a perimeter wedge, 0 for the roof wedge (the near end), the length for the floor wedge."""

        if kind != "end":
            return self.length / 2.0
        return 0.0 if end == "near" else self.length


def _surface_of(project) -> tuple[tuple | None, str | None]:
    """RF-4, decision 5: the vertices of the ground surface, or of the truncation surface without it, when it fits
    the section of the moment (spec 006, RF-26); otherwise None, and the kind of the one that does not fit."""

    from ogr_infrablock.core.wedges.truncation import surface_misfit

    boundaries = project.section("boundaries")
    section = project.section("section")
    for kind in ("ground", "truncation"):
        surface = boundaries.surface(kind)
        if surface is None:
            continue
        if section is not None and surface_misfit(kind, surface, section.vertices) is not None:
            return None, kind
        points = list(surface.vertices)
        if surface.closed:
            points.append(points[0])
        return tuple(points), None
    return None, None


def water_context(project) -> WaterContext:
    """RF-2 to RF-8, RF-16: what the water of ``project`` needs, read once for a calculation."""

    from ogr_infrablock.core.excavation.model import axis_of

    options = project.section("analysis")
    excavation = project.section("excavation")
    boundaries = project.section("boundaries")
    _, plunge = axis_of(project)
    surface, misfit = _surface_of(project)
    plane = None
    if options.shaft:
        if boundaries.ground_plane.on:
            plane = float(boundaries.ground_plane.distance)
        elif boundaries.near_end.on:
            plane = float(boundaries.near_end.distance)
    section = project.section("section")
    vertices = tuple(map(tuple, section.vertices)) if section is not None else ()
    return WaterContext(options.shaft, float(plunge), float(excavation.finite_length),
                        float(excavation.water_unit_weight), surface, misfit, plane, project.section("water").grid,
                        vertices)


def grid_pressure_at(project, xy) -> tuple[np.ndarray, int]:
    """RF-27: the water pressure (kPa) of the grid of ``project`` at the points ``xy`` (P, 2) of the section (m), as a
    perimeter wedge takes it: interpolated with the boundary of a draining excavation (RF-23), turned into pressure
    from the kind of the grid (RF-14) and with its negative part dropped (RF-6); NaN inside the excavation and at a
    point not given. And at how many of the points the method chosen gave no value (RF-13). The grid must have
    points, in a tunnel: :class:`~ogr_infrablock.core.messages.ProjectError` otherwise."""

    from ogr_infrablock.core.messages import ProjectError
    from ogr_infrablock.core.support.layout import inside_section

    context = water_context(project)
    if context.shaft:
        raise ProjectError(say("water.grid_in_shaft"))
    if not context.grid.points:
        raise ProjectError(say("water.no_grid"))
    xy = np.asarray(xy, dtype=float).reshape(-1, 2)
    asked = np.isfinite(xy).all(axis=1)
    if len(context.section) >= 3:
        for start in range(0, len(xy), 4096):
            block = slice(start, start + 4096)
            asked[block] &= ~inside_section(context.section, xy[block])
    out = np.full(len(xy), np.nan)
    field = context.grid_field()
    if asked.any():
        local = np.column_stack([xy[asked], np.zeros(int(asked.sum()))])
        out[asked] = np.maximum(field.pressure(local), 0.0)
    return out, field.secondary


def water_notes(project, context: WaterContext, properties) -> list[Said]:
    """RF-7: the note of a tunnel whose axis plunges more than 5° while a property of ``properties`` (those of the
    joints of the combination) takes its water in the section."""

    if context.shaft or context.plunge <= PLUNGE_NOTE:
        return []
    if any(p.water.type in SECTION_TYPES for p in properties):
        return [say("water.plunge", plunge=f"{context.plunge:g}")]
    return []
