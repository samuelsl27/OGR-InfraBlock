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
            from ogr_infrablock.core.water.interpolation import interpolator

            return PressureField(kind, False, False, gw, grid_kind=self.grid.kind,
                                 interpolation=interpolator(self.grid))
        if not math.isfinite(self.length):
            return say("water.no_length", name=name)
        if kind == DISTANCE:
            return PressureField(kind, not water.zero, water.zero, gw, level=water.distance)
        if self.plane is None:  # PLANE
            return say("water.no_plane", name=name)
        return PressureField(kind, not water.zero, water.zero, gw, level=self.plane)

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
    return WaterContext(options.shaft, float(plunge), float(excavation.finite_length),
                        float(excavation.water_unit_weight), surface, misfit, plane, project.section("water").grid)


def water_notes(project, context: WaterContext, properties) -> list[Said]:
    """RF-7: the note of a tunnel whose axis plunges more than 5° while a property of ``properties`` (those of the
    joints of the combination) takes its water in the section."""

    if context.shaft or context.plunge <= PLUNGE_NOTE:
        return []
    if any(p.water.type in SECTION_TYPES for p in properties):
        return [say("water.plunge", plunge=f"{context.plunge:g}")]
    return []
