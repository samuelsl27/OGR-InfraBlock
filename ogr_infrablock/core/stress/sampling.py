# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The triangles of the joint faces of a wedge where the field stress is sampled (spec 008, RF-12; decision 5 of the
spec; plan, «El muestreo de una cara»).

The face of each joint of a wedge is its polygons in each convex part (``solid.Measures.joint_polygons``: never the
faces of a cut nor the free ones). Each polygon is cut in a fan and each triangle of the fan into k² equal
triangles, k = max(1, round(√(N·a/A))) with a its area and A that of the whole face of its joint: about N
triangles per face, each sampled at its centroid (the theory manual of the reference program, §8, step 3: «about
100 triangles on each joint plane»).

Lengths in m, areas in m²; points in the global axes.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class FaceSamples:
    """The triangles of the joint faces of one wedge: ``vertices`` (Q, 3, 3), ``centroids`` (Q, 3), ``areas`` (Q,)
    and the ``joint`` of each (Q,, 0 to 2)."""

    vertices: np.ndarray
    centroids: np.ndarray
    areas: np.ndarray
    joint: np.ndarray

    @property
    def count(self) -> int:
        return len(self.areas)


def _split(a: np.ndarray, b: np.ndarray, c: np.ndarray, k: int) -> np.ndarray:
    """The k² equal triangles (k², 3, 3) of the triangle a, b, c."""

    u, v = (b - a) / k, (c - a) / k
    out = []
    for i in range(k):
        for j in range(k - i):
            corner = a + i * u + j * v
            out.append((corner, corner + u, corner + v))
            if i + j < k - 1:
                out.append((corner + u, corner + u + v, corner + v))
    return np.asarray(out, dtype=float)


def joint_samples(polygons, polygon_joint, count: int) -> FaceSamples:
    """RF-12: about ``count`` triangles on the face of each joint of a wedge whose joint faces are ``polygons``
    (F, K, 3; NaN after the last vertex of each) of the joints ``polygon_joint`` (F,)."""

    polygons = np.asarray(polygons, dtype=float)
    joint_of = np.asarray(polygon_joint, dtype=int)
    fans: list[tuple[int, np.ndarray, float]] = []
    total = np.zeros(3)
    for polygon, joint in zip(polygons, joint_of):
        points = polygon[np.isfinite(polygon).all(axis=1)]
        for i in range(1, len(points) - 1):
            triangle = np.array([points[0], points[i], points[i + 1]])
            area = 0.5 * float(np.linalg.norm(np.cross(triangle[1] - triangle[0], triangle[2] - triangle[0])))
            if area > 0.0:
                fans.append((int(joint), triangle, area))
                total[joint] += area
    pieces, joints = [], []
    for joint, triangle, area in fans:
        k = max(1, int(round(math.sqrt(count * area / total[joint]))))
        small = _split(*triangle, k)
        pieces.append(small)
        joints.append(np.full(len(small), joint))
    if not pieces:
        empty = np.zeros((0, 3))
        return FaceSamples(np.zeros((0, 3, 3)), empty, np.zeros(0), np.zeros(0, dtype=int))
    vertices = np.vstack(pieces)
    areas = 0.5 * np.linalg.norm(np.cross(vertices[:, 1] - vertices[:, 0], vertices[:, 2] - vertices[:, 0]), axis=1)
    return FaceSamples(vertices, vertices.mean(axis=1), areas, np.concatenate(joints))

