# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The field stress of a project at the points of the rock (spec 008, RF-4, RF-6, RF-7, RF-11, RF-22; plan, «El
campo de un proyecto» and «El campo gravitacional en el contorno»).

Read once for a calculation: the initial field in the local axes of the excavation (X, Y in the section, Z along
the axis: ``excavation.frame``), the boundary of the section and its solution (``bem``, kept between calculations:
RF-11), and what is said of it. A constant field is the tensor of its principal stresses; a gravitational one is
σv(x, y) times the tensor of its ratios, with σv = γ·max(0, z_t − y), γ the unit weight of the rock (spec 003) and
z_t the elevation of the ground or, with a ground surface that fits the section (spec 006), its highest Y at the X
of the point, horizontal beyond its ends (the rule of the piezometric line of spec 007, decision 5).

Compression positive, kPa; lengths in m; angles in degrees.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from ogr_infrablock.core.excavation.frame import axes
from ogr_infrablock.core.excavation.model import axis_of
from ogr_infrablock.core.messages import Said, say
from ogr_infrablock.core.stress import bem
from ogr_infrablock.core.stress.model import GRAVITATIONAL, FieldStress, gravitational_unit, principal_tensor

#: RF-7: above this plunge (degrees) the depth taken in the section is said (the threshold of spec 007, RF-7)
PLUNGE_LIMIT = 5.0
#: the theory manual of the reference program, §8: below this ratio of length to width the end effects matter
SHORT_RATIO = 3.0


def to_local(frame: np.ndarray, tensors: np.ndarray) -> np.ndarray:
    """Tensors (…, 3, 3) from the global axes to the local ones: F σ Fᵀ (F, the rows X, Y, Z)."""

    return np.einsum("ai,...ij,bj->...ab", frame, tensors, frame)


def to_global(frame: np.ndarray, tensors: np.ndarray) -> np.ndarray:
    """Tensors (…, 3, 3) from the local axes to the global ones: Fᵀ σ F."""

    return np.einsum("ai,...ab,bj->...ij", frame, tensors, frame)


def ground_line(project):
    """The vertices of the ground surface when it fits the section of the moment (spec 006, RF-26), or None."""

    from ogr_infrablock.core.wedges.truncation import surface_misfit

    ground = project.section("boundaries").ground
    section = project.section("section")
    if ground is None or section is None or surface_misfit("ground", ground, section.vertices) is not None:
        return None
    return tuple(tuple(map(float, v)) for v in ground.vertices)


@dataclass(frozen=True)
class GravityField:
    """RF-6: σv(x, y)·U at points of the section: ``unit`` (3, 3) the tensor of the ratios in local axes, γ, and the
    ground as an ``elevation`` or a ``line`` (its vertices)."""

    unit: np.ndarray
    unit_weight: float
    elevation: float
    line: tuple | None = None

    def ground(self, x: np.ndarray) -> np.ndarray:
        if self.line is None:
            return np.full(np.shape(x), self.elevation)
        from ogr_infrablock.core.water.pressure import piezometric_line

        return piezometric_line(self.line, x)

    def vertical(self, points: np.ndarray) -> np.ndarray:
        """σv = γ·max(0, z_t − y) at points (P, 2)."""

        return self.unit_weight * np.maximum(0.0, self.ground(points[:, 0]) - points[:, 1])

    def __call__(self, points: np.ndarray) -> np.ndarray:
        return self.vertical(np.asarray(points, dtype=float))[:, None, None] * self.unit[None, :, :]

    def key(self) -> tuple:
        return ("gravitational", self.unit.tobytes(), self.unit_weight, self.elevation, self.line)


@dataclass(frozen=True)
class StressContext:
    """The field stress of a project for one calculation: ``value`` (the part ``stress``), whether it ``acts``
    (used and applicable), its ``solution`` around the section, the local axes ``frame`` (rows X, Y, Z), ``notes``
    of the field and ``reason`` why it does not act although it is used (RF-22)."""

    value: FieldStress
    acts: bool
    frame: np.ndarray
    solution: bem.Solution | None = None
    notes: tuple[Said, ...] = ()
    reason: Said | None = None
    far_key: tuple | None = field(default=None, repr=False)

    @property
    def elements(self) -> int | None:
        return None if self.solution is None else self.solution.elements.count

    def local(self, points) -> np.ndarray:
        """RF-8: the stresses (P, 3, 3) in the local axes at points (P, 2) of the section; NaN inside the
        excavation."""

        return self.solution.at(points)

    def at_global_points(self, points) -> np.ndarray:
        """The stresses (P, 3, 3) in the global axes at global points (P, 3): the field is the same along the axis,
        so each point is taken at its X, Y in the section."""

        points = np.asarray(points, dtype=float).reshape(-1, 3)
        local = points @ self.frame.T
        return to_global(self.frame, self.solution.at(local[:, :2]))


def far_field(project, frame: np.ndarray):
    """The initial field of ``project`` as a function of points of the section (local tensors) and its key."""

    value = project.section("stress")
    if value.type == GRAVITATIONAL:
        unit = to_local(frame, gravitational_unit(value.gravitational))
        far = GravityField(unit, float(project.section("excavation").rock_unit_weight),
                           float(value.gravitational.ground_elevation), ground_line(project))
        return far, far.key()
    tensor = to_local(frame, principal_tensor(value.constant))
    return bem.constant_field(tensor), ("constant", tensor.tobytes())


def _notes(project, value: FieldStress, far, elements: bem.Elements) -> list[Said]:
    """Decision 20: the plunge (RF-7), the cover, a short excavation and more segments than elements."""

    notes = []
    excavation = project.section("excavation")
    vertices = np.asarray(project.section("section").vertices, dtype=float)
    width = float(np.ptp(vertices[:, 0]))
    size = max(width, float(np.ptp(vertices[:, 1])))
    if value.type == GRAVITATIONAL:
        _, plunge = axis_of(project)
        if plunge > PLUNGE_LIMIT:
            notes.append(say("stress.plunge", plunge=f"{plunge:g}"))
        cover = float(np.min(far.ground(vertices[:, 0]) - vertices[:, 1]))
        if cover < size:
            notes.append(say("stress.cover"))
    if excavation.finite_length < SHORT_RATIO * width:
        notes.append(say("stress.short"))
    if elements.segments > value.elements:
        notes.append(say("stress.segments", segments=elements.segments, elements=value.elements))
    return notes


def support_pressures(project, elements: bem.Elements) -> np.ndarray | None:
    """Spec 009, RF-29: the pressure of the perimeter support on each element (kPa), when the field stress takes the
    pressures as boundary conditions; None without them."""

    from ogr_infrablock.core.support.layout import Contour, pressure_at

    pressures = project.section("support").pressures
    if not project.section("stress").pressures_as_boundary or not pressures:
        return None
    return pressure_at(Contour(project.section("section").vertices), pressures, elements.centres)


def stress_context(project) -> StressContext:
    """RF-2, RF-4, RF-6 to RF-8, RF-11, RF-22: the field stress of ``project``, solved around its section when it
    is used and can act."""

    value = project.section("stress")
    frame = axes(*axis_of(project))
    section = project.section("section")
    if not value.use or section is None:
        return StressContext(value, False, frame)
    if value.type == GRAVITATIONAL and project.section("analysis").shaft:
        reason = say("stress.shaft")
        return StressContext(value, False, frame, notes=(reason,), reason=reason)
    far, key = far_field(project, frame)
    boundary = bem.boundary(section.vertices, value.elements, value.poisson)
    solution = bem.solve(boundary, far, key, support_pressures(project, boundary.elements))
    notes = _notes(project, value, far, boundary.elements)
    return StressContext(value, True, frame, solution, tuple(notes), far_key=key)
