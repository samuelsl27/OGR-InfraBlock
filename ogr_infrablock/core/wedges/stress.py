# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The factor of safety of wedges with the field stress on their joints (spec 008, RF-12 to RF-14; decisions 6 and 7
of the spec; plan, «El FS con tensiones» and «Tracción»).

The theory manual of the reference program, §8 (steps 5 to 11) and its example of §9: the normal forces of the
joints are those of the stresses, not those of the equilibrium of its §4, and every joint resists in shear.

- For each triangle k of the face of joint j (``stress.sampling``) with the stress tensor σ at its centroid, the
  normal stress σn = n̂ⱼ·σ·n̂ⱼ (compression positive; n̂ⱼ the unit normal of the joint into the wedge). A triangle
  whose tension −σn exceeds the design tensile strength of its joint opens: σn = 0 and no strength, neither in shear,
  cohesion included, nor in tension (RF-14; decisions 29 and 30: the tensile strength is the stress at which a
  discontinuity separates, Brady and Brown 2004, §4.8.1, and «when separation occurs at a joint, normal and shear
  forces at the block surfaces vanish», §6.7.1). The reference program follows another criterion: it drops the normal
  stress of an open triangle but keeps its cohesion and its tensile strength, which is on the unsafe side.
- The resultant of the stresses Nσ = Σ σn·a·n̂ⱼ is one more active force: with A = W + U + … + Nσ, OGR-CoreBlock
  006 finds how the wedge moves (``sliding_direction``, seismic force included).
- The shear strength of each joint Sⱼ = Σ τ(σn)·a, τ of OGR-CoreBlock 005 (``shear_strength``) with the design
  strength of the joint (divided by its ``strength_factor``); its resisting force Jⱼ = Sⱼ·cos θⱼ (θⱼ the angle
  between ŝ and the joint, the §5.3 of the manual), on the three joints.
- The tensile resistance Tⱼ = σt·Aⱼ·sin θⱼ on the joints the wedge leaves, as OGR-CoreBlock 006 (capacity of
  ``shear_force``), with Aⱼ the area that does not open (decision 30).
- The factor of safety is the largest of the unsupported one, Σ (Jⱼ + Tⱼ) / (A·ŝ), and of the falling one,
  Σ Tⱼ(ŝ₀) / |A| (the §6 of the manual; OGR-CoreBlock 006, RF-10, RF-12). A wedge that does not move is
  infinitely stable.
- With support (spec 009, RF-30; decision 19 of its spec; the manual, §8, step 11, «in the equations of §6»): the
  passive force P (bolts, shotcrete, passive pressures) adds the supported factor of safety
  (−P·ŝ + Σ (Jⱼ + Tⱼ)) / (A·ŝ), with the same Jⱼ of the stresses, and the falling one becomes
  (−P·ŝ₀ + Σ Tⱼ(ŝ₀)) / |A|; the largest of the three is given.
- The required support pressure with the stresses (spec 008, change of 2026-12-21, decision 28; R01-22 of the
  Revision 01): the pressure p of OGR-CoreBlock 006 (its RF-17, RF-18; the theory manual, §2.2.1), uniform and normal to
  each polygon of the exposed face, towards the rock, as passive support −p·e (e = Σ aₖ n̂ₖ, outward normals), that
  brings the factor of safety with the stresses to the design one. Neither ŝ (of the active forces) nor the normal
  forces of the joints (of the stresses) depend on P, so the three factors of safety are straight lines in p: the
  unsupported one stays, the supported one rises p·(e·ŝ)/(A·ŝ) and the falling one p·(e·ŝ₀)/|A|. The pressure is the
  least p that brings a rising line to the design factor of safety, 0 when it is already reached, NaN when no line
  rises — what the bisection of OGR-CoreBlock gives, to the precision of a double.

Forces in kN, stresses in kPa, areas in m²; directions in the global axes x East, y North, z up.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from ogr_coreblock.mechanics import FailureMode, FsDefinition, sliding_direction
from ogr_coreblock.strength import StrengthModel, shear_force, shear_strength

from ogr_infrablock.core.joints.calculation import BARTON_BANDIS_MAX_ANGLE


@dataclass(frozen=True)
class Stressed:
    """The equilibrium of N wedges with the field stress: ``fs`` (N,), ``mode``, ``faces`` (N, 2), ``direction``
    (N, 3), ``trend``, ``plunge``, ``force`` A (N, 3), ``resultant`` Nσ (N, 3), per joint (N, 3) the ``normal_force``
    Σ σn·a, the ``shear_resistance`` J and the ``tensile_resistance`` T of the factor of safety that governs,
    ``driving_force`` and ``resisting_force`` (N,), ``governing`` (:class:`FsDefinition`) and ``valid``; spec 005,
    change of 2026-12-17 (decision 12): ``angle_limited`` (N, 3), a triangle of the joint had its angle of
    Barton-Bandis limited; spec 008, change of 2026-12-21 (decision 28): ``required_pressure`` (N,), kPa, the support
    pressure that brings ``fs`` to the design factor of safety, None when it was not asked; change (2) of 2026-12-23
    (decision 31): ``open_area`` (N,), the part of the area of the three joints that opens in tension, %."""

    fs: np.ndarray
    mode: np.ndarray
    faces: np.ndarray
    direction: np.ndarray
    trend: np.ndarray
    plunge: np.ndarray
    force: np.ndarray
    resultant: np.ndarray
    normal_force: np.ndarray
    shear_resistance: np.ndarray
    tensile_resistance: np.ndarray
    driving_force: np.ndarray
    resisting_force: np.ndarray
    governing: np.ndarray
    valid: np.ndarray
    angle_limited: np.ndarray
    open_area: np.ndarray
    required_pressure: np.ndarray | None = None


def tensile_capacity(model, params, waviness, strength_factor) -> np.ndarray:
    """The design tensile strength (kPa) of the three joints: σt of Mohr-Coulomb, d of the power curve, 0 of
    Barton-Bandis (OGR-CoreBlock 005, ``shear_force``: the tensile force of a face of 1 m²), divided by the factor
    of the design standard."""

    model = np.asarray(model)
    unit = shear_force(model, params, waviness, np.zeros(len(model)), np.ones(len(model)),
                       np.zeros(len(model), dtype=bool)).tensile
    return np.asarray(unit, dtype=float) / np.asarray(strength_factor, dtype=float)


def joint_stresses(samples, tensors: np.ndarray, inward: np.ndarray,
                   capacity: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """RF-12, RF-14: σn (Q,) of each triangle of ``samples`` with the tensors (Q, 3, 3) at their centroids
    (compression positive), and which ones open (Q,): their tension exceeds the ``capacity`` (3,) of their joint, and
    their σn is 0."""

    normal = inward[samples.joint]
    sigma = np.einsum("qi,qij,qj->q", normal, tensors, normal)
    sigma = np.where(np.isfinite(sigma), sigma, 0.0)
    opened = sigma < -capacity[samples.joint]
    return np.where(opened, 0.0, sigma), opened


def stressed_equilibrium(normals, areas, samples, tensors, model, params, waviness, strength_factor, weight,
                         active, *, seismic=0.0, seismic_direction=None, passive=None, exposed=None,
                         design_fs=None) -> Stressed:
    """RF-12 to RF-14: the equilibrium of N wedges of outward joint ``normals`` (N, 3, 3) and face ``areas``
    (N, 3), whose joint faces are ``samples`` (N ``FaceSamples``) with the stress ``tensors`` (N arrays (Q, 3, 3),
    global, compression positive) at their centroids. The three joints as ``design_wedge_joints`` gives them
    (``model`` (3,), ``params`` (3, 4), ``waviness`` (3,), ``strength_factor`` (3,)); ``weight`` (N,) the design
    weight, ``active`` (N, 3) the other active forces (the water), and the seismic force as OGR-CoreBlock 006;
    ``passive`` (spec 009), the passive force (N, 3) or a function of the directions of movement (N, 3) that gives
    it (the bolts), None without support. Spec 008, change of 2026-12-21 (decision 28): with ``exposed`` (N, 3), Σ aₖ n̂ₖ
    of the exposed face of each wedge (m², outward normals), and ``design_fs`` (N,), also the required support pressure
    (:func:`required_pressure`)."""

    normals = np.asarray(normals, dtype=float)
    n = len(normals)
    inward = -normals / np.linalg.norm(normals, axis=-1, keepdims=True)
    areas = np.asarray(areas, dtype=float)
    factor = np.asarray(strength_factor, dtype=float)
    capacity = tensile_capacity(model, params, waviness, factor)
    normal_force = np.zeros((n, 3))
    strength = np.zeros((n, 3))
    limited = np.zeros((n, 3), dtype=bool)
    closed = areas.copy()  # decision 30: the area of each joint that does not open
    resultant = np.zeros((n, 3))
    for i in range(n):
        sample = samples[i]
        if sample.count == 0:
            continue
        sigma, opened = joint_stresses(sample, np.asarray(tensors[i], dtype=float), inward[i], capacity)
        joint = sample.joint
        # spec 005, change of 2026-12-17 (decision 12): the angle of Barton-Bandis limited to 70°
        found = shear_strength(np.asarray(model)[joint], np.asarray(params)[joint], np.asarray(waviness)[joint],
                               sigma, max_angle=BARTON_BANDIS_MAX_ANGLE)
        # decision 29: an open triangle touches nothing; at σn = 0 the strength of the core is still the cohesion
        tau = np.where(opened, 0.0, found.tau / factor[joint])
        cut = np.asarray(found.beyond_angle_limit, dtype=bool) & (sigma > 0.0) & (
            np.asarray(model)[joint] == int(StrengthModel.BARTON_BANDIS))
        limited[i] = np.bincount(joint, cut, minlength=3) > 0
        sampled = np.bincount(joint, sample.areas, minlength=3)
        gone = np.bincount(joint, np.where(opened, sample.areas, 0.0), minlength=3)
        closed[i] *= 1.0 - gone / np.where(sampled > 0.0, sampled, 1.0)
        normal_force[i] = np.bincount(joint, sigma * sample.areas, minlength=3)
        strength[i] = np.bincount(joint, tau * sample.areas, minlength=3)
        resultant[i] = normal_force[i] @ inward[i]
    # decision 31: of the three joints together, the same area that gives no strength
    total = areas.sum(axis=1)
    open_area = 100.0 * (areas - closed).sum(axis=1) / np.where(total > 0.0, total, 1.0)
    move = sliding_direction(normals, np.asarray(weight, dtype=float), np.asarray(active, dtype=float) + resultant,
                             seismic=seismic, seismic_direction=seismic_direction)
    mode = np.asarray(move.mode)
    force = np.asarray(move.force)
    moves = (mode != int(FailureMode.STABLE)) & np.asarray(move.valid, dtype=bool)
    s = np.where(moves[:, None], np.nan_to_num(move.direction), 0.0)
    sn = np.einsum("nk,nmk->nm", s, inward)
    cos = np.sqrt(np.clip(1.0 - sn ** 2, 0.0, None))
    shear = strength * cos
    tensile = capacity[None, :] * closed * np.clip(sn, 0.0, None)
    driving = np.einsum("nk,nk->n", force, s)
    size = np.linalg.norm(force, axis=1)
    if passive is None:
        support = np.zeros((n, 3))
    elif callable(passive):
        direction = np.where(moves[:, None], np.asarray(move.direction, dtype=float), np.nan)
        support = np.nan_to_num(np.asarray(passive(direction), dtype=float))
    else:
        support = np.asarray(passive, dtype=float).reshape(n, 3)
    with np.errstate(invalid="ignore", divide="ignore"):
        s0 = np.where((size > 0.0)[:, None], force / size[:, None], 0.0)
        tensile_0 = capacity[None, :] * closed * np.clip(np.einsum("nk,nmk->nm", s0, inward), 0.0, None)
        held = shear.sum(axis=1) + tensile.sum(axis=1)
        unsupported = held / driving
        supported = (-np.einsum("nk,nk->n", support, s) + held) / driving
        falling = (-np.einsum("nk,nk->n", support, s0) + tensile_0.sum(axis=1)) / size
    # the largest of the three; a tie goes to the unsupported one, then the supported (OGR-CoreBlock 006, RF-13)
    best = np.maximum(np.maximum(unsupported, supported), falling)
    # decision 28: the pressure with the lines of A·ŝ and |A| before ``driving`` becomes the one that governs
    pressure = None
    if exposed is not None:
        e = np.asarray(exposed, dtype=float).reshape(n, 3)
        with np.errstate(invalid="ignore", divide="ignore"):
            pressure = required_pressure(best, np.asarray(design_fs, dtype=float).reshape(n), moves,
                                         (supported, np.einsum("nk,nk->n", e, s) / driving),
                                         (falling, np.einsum("nk,nk->n", e, s0) / size))
    falls = (falling > np.maximum(unsupported, supported))
    holds = ~falls & (supported > unsupported)
    fs = best
    governing = np.where(falls, int(FsDefinition.FALLING),
                         np.where(holds, int(FsDefinition.SUPPORTED), int(FsDefinition.UNSUPPORTED)))
    shear = np.where(falls[:, None], 0.0, shear)
    tensile = np.where(falls[:, None], tensile_0, tensile)
    driving = np.where(falls, size, driving)
    resisting = np.where(falls, -np.einsum("nk,nk->n", support, s0) + tensile_0.sum(axis=1),
                         np.where(holds, -np.einsum("nk,nk->n", support, s) + held, held))
    still = ~moves
    fs = np.where(still, np.inf, fs)
    governing = np.where(still, int(FsDefinition.NONE), governing)
    shear[still] = 0.0
    tensile[still] = 0.0
    driving = np.where(still, 0.0, driving)
    resisting = np.where(still, 0.0, resisting)
    return Stressed(fs, mode, np.asarray(move.faces), np.asarray(move.direction), np.asarray(move.trend),
                    np.asarray(move.plunge), force, resultant, normal_force, shear, tensile, driving, resisting,
                    governing, np.asarray(move.valid, dtype=bool), limited, open_area, pressure)


def required_pressure(fs, design_fs, moves, *lines) -> np.ndarray:
    """Spec 008, change of 2026-12-21 (decision 28): the support pressure (N,), kPa, that brings the factor of safety
    ``fs`` (N,), the largest of three straight lines in the pressure p, to ``design_fs`` (N,): 0 where it does not move
    or already reaches it; else the least p over the ``lines`` (value at p = 0, slope per kPa; the unsupported one,
    which does not rise, needs none) that rise, (design − value)/slope; NaN where none rises (no pressure reaches it,
    as OGR-CoreBlock 006, ``PRESSURE_UNREACHABLE``)."""

    n = len(fs)
    least = np.full(n, np.inf)
    for value, slope in lines:
        value, slope = np.asarray(value, dtype=float), np.asarray(slope, dtype=float)
        rises = np.isfinite(value) & np.isfinite(slope) & (slope > 0.0)
        with np.errstate(invalid="ignore", divide="ignore"):
            needed = np.where(rises, (design_fs - value) / np.where(rises, slope, 1.0), np.inf)
        least = np.minimum(least, np.clip(needed, 0.0, None))
    met = ~np.asarray(moves, dtype=bool) | (np.asarray(fs, dtype=float) >= design_fs)
    return np.where(met, 0.0, np.where(np.isfinite(least), least, np.nan))


# ------------------------------------------------------------ the stresses on the faces (RF-24; decision 16)


def principal_stresses(tensors: np.ndarray) -> np.ndarray:
    """σ1 ≥ σ2 ≥ σ3 (…, 3) of tensors (…, 3, 3), compression positive."""

    return np.linalg.eigvalsh(tensors)[..., ::-1]


def face_values(samples, tensors: np.ndarray, inward: np.ndarray, frame: np.ndarray) -> dict[str, np.ndarray]:
    """What the views of spec 011 draw on each triangle (decision 16): the normal and shear stress on its joint, σ1
    and σ3, and σx, σy, τxy in the plane of the section (local axes X, Y), compression positive, kPa; NaN where
    the field gives none."""

    from ogr_infrablock.core.stress.field import to_local

    normal = inward[samples.joint]
    traction = np.einsum("qij,qj->qi", tensors, normal)
    sigma_n = np.einsum("qi,qi->q", traction, normal)
    shear = np.linalg.norm(traction - sigma_n[:, None] * normal, axis=1)
    local = to_local(frame, tensors)
    finite = np.isfinite(tensors).all(axis=(1, 2))
    principal = np.full((len(tensors), 3), np.nan)
    if finite.any():
        principal[finite] = principal_stresses(tensors[finite])
    return {"normal_stress": sigma_n, "shear_stress": shear, "sigma1": principal[:, 0], "sigma3": principal[:, 2],
            "sigma_x": local[:, 0, 0], "sigma_y": local[:, 1, 1], "tau_xy": local[:, 0, 1]}


def wedge_face_stresses(project, number: int, context=None) -> list[dict] | None:
    """RF-24: the triangles of the face of each joint of the perimeter wedge ``number`` of ``project`` with the
    stresses on them (``face_values``), or None when there is no such perimeter wedge. ``context`` is the field
    stress of the project (``stress_context``), which must act."""

    from ogr_infrablock.core.stress.field import stress_context
    from ogr_infrablock.core.stress.sampling import joint_samples
    from ogr_infrablock.core.wedges.compute import perimeter_shapes

    context = context or stress_context(project)
    shape = next((s for s in perimeter_shapes(project) if s.number == number), None)
    if shape is None or shape.size.joint_polygons is None:
        return None
    samples = joint_samples(shape.size.joint_polygons, shape.size.polygon_joint, context.value.sample_points)
    tensors = context.at_global_points(samples.centroids)
    inward = -shape.pyramid.normals / np.linalg.norm(shape.pyramid.normals, axis=-1, keepdims=True)
    values = face_values(samples, tensors, inward, context.frame)
    numbers = project.section("joints").combination
    faces = []
    for joint in range(3):
        mine = samples.joint == joint
        faces.append({"joint": int(numbers[joint]), "vertices": samples.vertices[mine].tolist(),
                      "centroids": samples.centroids[mine].tolist(), "areas": samples.areas[mine].tolist(),
                      **{key: value[mine].tolist() for key, value in values.items()}})
    return faces
