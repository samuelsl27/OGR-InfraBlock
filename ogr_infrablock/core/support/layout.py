# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Where the support is in the excavation (spec 009, RF-5 to RF-8, RF-10, RF-12, RF-13, RF-15, RF-17 to RF-19,
RF-23, RF-28; plan, «La geometría del sostenimiento, sin Qt»).

The section is anticlockwise (spec 002, RF-20); a point of the perimeter is its arc length s from the first
vertex, and a stretch is a start s₀ and a length, walked anticlockwise (the help of the reference program: «the
pattern is always created in a counter-clockwise direction»), the whole perimeter when its two points are the same.
A point given off the perimeter is taken at its nearest point of it (decision 4 of the spec).

The bolts of a pattern start exactly at its start point and follow at the in-plane spacing measured along the
segments, the last one that fits before the end (the help, «Add Bolt Pattern»); a bolt at a vertex takes the normal
of the segment that follows (decision 5). The orientations, in the local axes of the excavation (X right, Y up, Z
towards whoever looks at the section; ``excavation.frame``):

- normal: the outward normal of its segment, into the rock;
- angle with X: (cos a, sin a, 0), a anticlockwise from +X;
- from a drilling point D: (P − D)/|P − D|, radial;
- local trend and plunge (decision 6): the axis of the tunnel (−Z) is the local north, +X the local east, plunge
  downwards (−Y): b = (cos p · sin t, −sin p, −cos p · cos t); in a horizontal tunnel, the global trend and plunge
  less the trend of the axis;
- the out-of-plane angle β tilts an in-plane direction towards +Z (decision 7): (cos β · d, sin β); not with trend
  and plunge, which already give any direction (the help).

The rows of a pattern are at z = offset + k · out-of-plane spacing, k any whole number (decision 8). Lengths in
metres, angles in degrees.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

import numpy as np

from ogr_infrablock.core.support.model import EndPattern, EndSpotBolt, Orientation, Pattern, SpotBolt

#: a fraction of the perimeter below which two arc lengths are the same point
ARC_TOL = 1e-9
#: the near end has its rock on +Z, the far one on −Z (spec 005, ``ends.ENDS``)
END_SIGN = {"near": 1.0, "far": -1.0}


@dataclass(frozen=True)
class Position:
    """A bolt of a pattern in the section: its ``index`` in the pattern, its point ``xy``, the ``segment`` (from 0)
    it is on and its ``direction`` (3,), local and unit."""

    index: int
    xy: tuple[float, float]
    segment: int
    direction: tuple[float, float, float]


class Contour:
    """The perimeter of a section (anticlockwise) by its arc length."""

    def __init__(self, vertices: Sequence[Sequence[float]]) -> None:
        self.points = np.asarray(vertices, dtype=float)
        self.ends = np.roll(self.points, -1, axis=0)
        steps = self.ends - self.points
        self.lengths = np.linalg.norm(steps, axis=1)
        self.tangents = steps / np.where(self.lengths > 0.0, self.lengths, 1.0)[:, None]
        self.cumulative = np.concatenate([[0.0], np.cumsum(self.lengths)])
        self.total = float(self.cumulative[-1])
        self.tol = ARC_TOL * max(self.total, 1e-300)

    @property
    def count(self) -> int:
        return len(self.points)

    def normal(self, segment: int) -> np.ndarray:
        """The outward unit normal of ``segment`` (towards the rock)."""

        t = self.tangents[segment]
        return np.array([t[1], -t[0]])

    def project(self, point: Sequence[float]) -> float:
        """The arc length of the point of the perimeter nearest ``point``."""

        p = np.asarray(point, dtype=float)
        step = self.ends - self.points
        squared = np.einsum("ij,ij->i", step, step)
        t = np.clip(np.einsum("ij,ij->i", p - self.points, step) / np.where(squared > 0.0, squared, 1.0), 0.0, 1.0)
        distance = np.linalg.norm(self.points + t[:, None] * step - p, axis=1)
        i = int(np.argmin(distance))
        return float((self.cumulative[i] + t[i] * self.lengths[i]) % self.total) if self.total else 0.0

    def nearest(self, point: Sequence[float]) -> tuple[float, float]:
        """The point of the perimeter nearest ``point``."""

        return self.at(self.project(point))[0]

    def segment_of(self, s: float) -> int:
        """The segment of the arc length ``s``: the one that starts at it at a vertex (decision 5)."""

        s = s % self.total
        i = int(np.searchsorted(self.cumulative, s + self.tol, side="right") - 1)
        return min(max(i, 0), self.count - 1)

    def at(self, s: float) -> tuple[tuple[float, float], int]:
        """The point of arc length ``s`` and its segment."""

        s = s % self.total
        i = self.segment_of(s)
        local = min(max(s - self.cumulative[i], 0.0), self.lengths[i])
        xy = self.points[i] + local * self.tangents[i]
        return (float(xy[0]), float(xy[1])), i

    def span(self, start: Sequence[float], end: Sequence[float]) -> tuple[float, float]:
        """The stretch from ``start`` to ``end`` anticlockwise: its start s₀ and its length; the whole perimeter when
        both are the same point (RF-7)."""

        s0, s1 = self.project(start), self.project(end)
        length = (s1 - s0) % self.total
        if length <= self.tol or self.total - length <= self.tol:
            length = self.total
        return s0, length

    def intervals(self, s0: float, length: float) -> list[tuple[float, float]]:
        """The stretch as one or two intervals of [0, total] (split where it passes the first vertex)."""

        if length >= self.total - self.tol:
            return [(0.0, self.total)]
        a, b = s0 % self.total, s0 % self.total + length
        if b <= self.total + self.tol:
            return [(a, min(b, self.total))]
        return [(a, self.total), (0.0, b - self.total)]

    def path(self, s0: float, length: float) -> list[tuple[float, float]]:
        """The points of the stretch: its start, the vertices it passes and its end, in order."""

        inner = []
        for i in range(self.count):
            d = (self.cumulative[i] - s0) % self.total
            if self.tol < d < length - self.tol:
                inner.append((d, (float(self.points[i][0]), float(self.points[i][1]))))
        inner.sort()
        return [self.at(s0)[0]] + [p for _, p in inner] + [self.at(s0 + length)[0]]

    def contains(self, s: float, s0: float, length: float) -> bool:
        """Whether the arc length ``s`` is in the stretch (its ends included)."""

        return any(a - self.tol <= s % self.total <= b + self.tol for a, b in self.intervals(s0, length))


# ------------------------------------------------------------ directions (RF-6, RF-13, RF-15)


def local_direction(trend: float, plunge: float) -> np.ndarray:
    """Decision 6: the unit direction (local x, y, z) of a local ``trend`` and ``plunge`` (degrees)."""

    t, p = math.radians(trend), math.radians(plunge)
    return np.array([math.cos(p) * math.sin(t), -math.sin(p), -math.cos(p) * math.cos(t)])


def local_trend_plunge(direction: Sequence[float]) -> tuple[float, float]:
    """The local trend and plunge (degrees) of a direction (local x, y, z), the inverse of :func:`local_direction`
    (spec 011, change of 2026-12-11, decision 42); a vertical direction has trend 0."""

    d = np.asarray(direction, dtype=float)
    d = d / np.linalg.norm(d)
    plunge = math.degrees(math.asin(max(-1.0, min(1.0, -float(d[1])))))
    if math.hypot(float(d[0]), float(d[2])) < 1e-12:
        return 0.0, plunge
    return math.degrees(math.atan2(float(d[0]), -float(d[2]))) % 360.0, plunge


def tilted(direction_xy: Sequence[float], angle: float) -> np.ndarray:
    """Decision 7: an in-plane direction tilted ``angle`` degrees towards +Z."""

    d = np.asarray(direction_xy, dtype=float)
    d = d / np.linalg.norm(d)
    b = math.radians(angle)
    return np.array([math.cos(b) * d[0], math.cos(b) * d[1], math.sin(b)])


def perimeter_direction(contour: Contour, xy, segment: int, orientation: Orientation, angle: float) -> np.ndarray:
    """RF-6: the unit direction of a bolt of the perimeter at ``xy`` on ``segment``."""

    if orientation.kind == "trend_plunge":
        return local_direction(orientation.trend, orientation.plunge)
    if orientation.kind == "angle_x":
        a = math.radians(orientation.angle)
        flat = np.array([math.cos(a), math.sin(a)])
    elif orientation.kind == "drilling_point":
        flat = np.asarray(xy, dtype=float) - np.asarray(orientation.point, dtype=float)
        if np.linalg.norm(flat) <= contour.tol:
            flat = contour.normal(segment)
    else:
        flat = contour.normal(segment)
    return tilted(flat, angle)


def end_direction(orientation: Orientation, end: str) -> np.ndarray:
    """RF-13, RF-15: the unit direction of a bolt at ``end``: normal to the face into the rock, or the local trend
    and plunge, mirrored in Z at the far end (decision 6)."""

    if orientation.kind == "trend_plunge":
        d = local_direction(orientation.trend, orientation.plunge)
        return d if end == "near" else d * np.array([1.0, 1.0, -1.0])
    return np.array([0.0, 0.0, END_SIGN[end]])


# ------------------------------------------------------------ patterns and spot bolts (RF-5 to RF-8, RF-12)


def pattern_positions(contour: Contour, pattern: Pattern) -> list[Position]:
    """RF-7: the bolts of ``pattern`` in the section, from its start anticlockwise at its in-plane spacing."""

    s0, length = contour.span(pattern.start, pattern.end)
    count = int(math.floor((length + contour.tol) / pattern.in_plane_spacing)) + 1
    if length >= contour.total - contour.tol:
        # the whole perimeter: the last bolt is not the first again
        count = max(1, int(math.ceil(length / pattern.in_plane_spacing - 1e-9)))
    out = []
    for k in range(count):
        xy, segment = contour.at(s0 + k * pattern.in_plane_spacing)
        direction = perimeter_direction(contour, xy, segment, pattern.orientation, pattern.out_of_plane_angle)
        out.append(Position(k, xy, segment, tuple(map(float, direction))))
    return out


def spot_position(contour: Contour, bolt: SpotBolt) -> Position:
    """RF-12: a spot bolt at the point of the perimeter nearest its point."""

    xy, segment = contour.at(contour.project(bolt.point))
    direction = perimeter_direction(contour, xy, segment, bolt.orientation, bolt.out_of_plane_angle)
    return Position(0, xy, segment, tuple(map(float, direction)))


def rows(offset: float, spacing: float, low: float, high: float) -> np.ndarray:
    """RF-8: the whole numbers k of the rows z = offset + k·spacing within [low, high]."""

    first = math.ceil((low - offset) / spacing - 1e-9)
    last = math.floor((high - offset) / spacing + 1e-9)
    return np.arange(first, last + 1)


# ------------------------------------------------------------ the ends (RF-13, RF-15)


def inside_section(section: Sequence[Sequence[float]], points: np.ndarray, tol: float = 0.0) -> np.ndarray:
    """Which ``points`` (P, 2) are inside the polygon ``section`` (even-odd), or within ``tol`` of its contour."""

    a = np.asarray(section, dtype=float)
    b = np.roll(a, -1, axis=0)
    p = np.asarray(points, dtype=float).reshape(-1, 2)
    crossing = (a[None, :, 1] > p[:, None, 1]) != (b[None, :, 1] > p[:, None, 1])
    with np.errstate(divide="ignore", invalid="ignore"):
        x = a[None, :, 0] + (p[:, None, 1] - a[None, :, 1]) * (b - a)[None, :, 0] / (b - a)[None, :, 1]
    inside = (np.count_nonzero(crossing & (x > p[:, None, 0]), axis=1) % 2) == 1
    if tol > 0.0:
        step = b - a
        squared = np.einsum("ij,ij->i", step, step)
        t = np.clip(np.einsum("pij,ij->pi", p[:, None, :] - a[None], step) / squared, 0.0, 1.0)
        near = np.linalg.norm(a[None] + t[..., None] * step[None] - p[:, None, :], axis=2).min(axis=1) <= tol
        inside |= near
    return inside


def end_grid(section: Sequence[Sequence[float]], pattern: EndPattern) -> list[tuple[int, int, tuple[float, float]]]:
    """RF-15: the points of the grid of ``pattern`` inside the section: (i, j, (x, y)) with x = px + i·h and
    y = py + j·v."""

    polygon = np.asarray(section, dtype=float)
    (x0, y0), (x1, y1) = polygon.min(axis=0), polygon.max(axis=0)
    px, py = pattern.point
    h, v = pattern.horizontal_spacing, pattern.vertical_spacing
    i_range = range(math.ceil((x0 - px) / h - 1e-9), math.floor((x1 - px) / h + 1e-9) + 1)
    j_range = range(math.ceil((y0 - py) / v - 1e-9), math.floor((y1 - py) / v + 1e-9) + 1)
    points = np.array([(px + i * h, py + j * v) for j in j_range for i in i_range]).reshape(-1, 2)
    keys = [(i, j) for j in j_range for i in i_range]
    keep = inside_section(polygon, points)
    return [(i, j, (float(p[0]), float(p[1]))) for (i, j), p, k in zip(keys, points, keep) if k]


def pattern_ends(pattern: EndPattern) -> tuple[str, ...]:
    return ("near", "far") if pattern.ends == "both" else (pattern.ends,)


def end_spot_point(bolt: EndSpotBolt) -> tuple[float, float]:
    return tuple(map(float, bolt.point))


# ------------------------------------------------------------ stretches: layers and pressures (RF-17 to RF-20)


def stretch_of(contour: Contour, item) -> tuple[float, float]:
    """The stretch (s₀, length) of a shotcrete layer or a pressure (the whole perimeter for a whole pressure)."""

    if getattr(item, "whole", False):
        return 0.0, contour.total
    return contour.span(item.start, item.end)


def overlap(contour: Contour, first: tuple[float, float], second: tuple[float, float]) -> list[tuple[float, float]]:
    """RF-19: the intervals (a, b) of arc length where two stretches overlap (more than a point)."""

    out = []
    for a0, b0 in contour.intervals(*first):
        for a1, b1 in contour.intervals(*second):
            a, b = max(a0, a1), min(b0, b1)
            if b - a > contour.tol:
                out.append((a, b))
    return out


def pressure_at(contour: Contour, pressures, points) -> np.ndarray:
    """RF-29: the pressure (kPa) of the perimeter at points (P, 2) on it: the sum of the pressures whose stretch holds
    each (they do not overlap, RF-19)."""

    points = np.asarray(points, dtype=float).reshape(-1, 2)
    out = np.zeros(len(points))
    stretches = [(p.magnitude, stretch_of(contour, p)) for p in pressures]
    for row, point in enumerate(points):
        s = contour.project(point)
        out[row] = sum(magnitude for magnitude, stretch in stretches if contour.contains(s, *stretch))
    return out


# ------------------------------------------------------------ the ground surface (RF-23)


def ground_cut(head, direction, length: float, ground: Sequence[Sequence[float]] | None) -> float:
    """RF-23 (decision 13): the length of a bolt from ``head`` (local x, y, z) along ``direction`` (local, unit) up to
    where its projection on the section first meets the polyline ``ground``; its whole ``length`` if it does not."""

    if not ground:
        return length
    h = np.asarray(head, dtype=float)[:2]
    d = np.asarray(direction, dtype=float)[:2]
    if np.linalg.norm(d) < 1e-12:
        return length
    line = np.asarray(ground, dtype=float)
    best = length
    for a, b in zip(line[:-1], line[1:]):
        e = b - a
        denom = d[0] * (-e[1]) - d[1] * (-e[0])
        if abs(denom) < 1e-300:
            continue
        rhs = a - h
        t = (rhs[0] * (-e[1]) - rhs[1] * (-e[0])) / denom
        u = (d[0] * rhs[1] - d[1] * rhs[0]) / denom
        if 1e-12 < t < best and -1e-12 <= u <= 1.0 + 1e-12:
            best = t
    return float(best)
