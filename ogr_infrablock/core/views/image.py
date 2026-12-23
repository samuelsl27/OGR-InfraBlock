# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""An image annotation at scale (spec 011, RF-28; decisions 70 and 71): its file, the size of it, its box on the section
and the box two known points give.

The box of an image is kept by its top left and bottom right corners and its angle (degrees, anticlockwise). With two
points of the image and their coordinates in the section it is placed by the only similarity (one scale, one rotation
and one translation: four unknowns, four equations) that takes one pair to the other; with x + iy for a point and
c − ir for the pixel (column c, row r, down from the top), it is w = A·z + B, A = (w₂ − w₁)/(z₂ − z₁), whose modulus is
the metres of a pixel and whose argument is the angle. Its proportions are those of the file.
"""

from __future__ import annotations

import cmath
import math
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO

Point = tuple[float, float]


def resolved_image(annotation, folder: Path | None) -> Path | None:
    """Decision 28: the file of an image annotation: its path relative to the folder of the project first, then its
    own path; None when neither is there."""

    image = annotation.image or {}
    candidates = []
    if folder is not None and image.get("relative"):
        candidates.append(Path(folder) / image["relative"])
    if image.get("path"):
        candidates.append(Path(image["path"]))
    for path in candidates:
        if path.is_file():
            return path
    return None


# ------------------------------------------------------------ the size of a file


def _jpeg_size(file: BinaryIO) -> tuple[int, int] | None:
    """The size in the frame header (SOF) of a JPEG (ITU-T T.81, B.2.2), its markers skipped by their length."""

    file.seek(2)
    while True:
        byte = file.read(1)
        while byte and byte != b"\xff":
            byte = file.read(1)
        while byte == b"\xff":
            byte = file.read(1)
        if not byte:
            return None
        marker = byte[0]
        if marker == 0x01 or 0xD0 <= marker <= 0xD9:  # without a length
            continue
        head = file.read(2)
        if len(head) < 2:
            return None
        length = int.from_bytes(head, "big")
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            data = file.read(5)
            return (int.from_bytes(data[3:5], "big"), int.from_bytes(data[1:3], "big")) if len(data) == 5 else None
        if length < 2:
            return None
        file.seek(length - 2, 1)


def image_size(path: str | Path) -> tuple[int, int] | None:
    """(columns, rows) of a PNG, JPEG, BMP or GIF file, from its header alone (the picture is not read); None when it
    is not one of them or cannot be read. As stored: the rotation a camera may write in the file is not applied, as the
    view does not either."""

    try:
        with open(path, "rb") as file:
            head = file.read(26)
            size = None
            if head[:8] == b"\x89PNG\r\n\x1a\n" and len(head) >= 24:
                size = int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")
            elif head[:6] in (b"GIF87a", b"GIF89a"):
                size = int.from_bytes(head[6:8], "little"), int.from_bytes(head[8:10], "little")
            elif head[:2] == b"BM" and len(head) == 26:
                if int.from_bytes(head[14:18], "little") == 12:
                    size = int.from_bytes(head[18:20], "little"), int.from_bytes(head[20:22], "little")
                else:  # the rows of a BMP written from the top are negative
                    size = (abs(int.from_bytes(head[18:22], "little", signed=True)),
                            abs(int.from_bytes(head[22:26], "little", signed=True)))
            elif head[:2] == b"\xff\xd8":
                size = _jpeg_size(file)
    except OSError:
        return None
    return size if size is not None and size[0] > 0 and size[1] > 0 else None


# ------------------------------------------------------------ the box


@dataclass(frozen=True)
class Box:
    """The rectangle of an image on the section: its centre, its sides (m) and its angle (degrees, anticlockwise)."""

    centre: Point
    width: float
    height: float
    angle: float

    def local(self, x: float, y: float) -> Point:
        """(x, y) from the centre, in the axes of the image (right, up)."""

        a = math.radians(self.angle)
        dx, dy = x - self.centre[0], y - self.centre[1]
        return dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)

    def corners(self) -> tuple[Point, ...]:
        """Top left, top right, bottom right, bottom left (of the image, whatever its angle)."""

        a = math.radians(self.angle)
        out = []
        for u, v in ((-0.5, 0.5), (0.5, 0.5), (0.5, -0.5), (-0.5, -0.5)):
            lx, ly = u * self.width, v * self.height
            out.append((self.centre[0] + lx * math.cos(a) - ly * math.sin(a),
                        self.centre[1] + lx * math.sin(a) + ly * math.cos(a)))
        return tuple(out)

    def contains(self, x: float, y: float) -> bool:
        lx, ly = self.local(x, y)
        return abs(lx) <= self.width / 2.0 and abs(ly) <= self.height / 2.0

    def pixel(self, x: float, y: float, size: tuple[int, int]) -> Point | None:
        """The pixel (column, row, with decimals, from the top left corner) of an image of ``size`` drawn in this box
        that is at (x, y); None in a box without sides."""

        if self.width <= 0.0 or self.height <= 0.0:
            return None
        lx, ly = self.local(x, y)
        return (lx / self.width + 0.5) * size[0], (0.5 - ly / self.height) * size[1]


def box_of(points, angle: float = 0.0) -> Box:
    """The box of two opposite corners (in any order) turned ``angle`` degrees."""

    (x0, y0), (x1, y1) = points
    flat = Box(((x0 + x1) / 2.0, (y0 + y1) / 2.0), 0.0, 0.0, angle)
    lx, ly = flat.local(x1, y1)
    return Box(flat.centre, abs(2.0 * lx), abs(2.0 * ly), angle)


@dataclass(frozen=True)
class Placed:
    """Where two known points put an image: its two corners, its angle (degrees, anticlockwise) and its scale (metres of
    a pixel)."""

    points: tuple[Point, Point]
    angle: float
    scale: float


def place(size: tuple[int, int], pixels, coordinates) -> Placed | None:
    """The image of ``size`` with its two ``pixels`` (column, row) at the two ``coordinates`` (x, y); None when the two
    pixels or the two coordinates are the same point."""

    z1, z2 = (complex(c, -r) for c, r in pixels)
    w1, w2 = (complex(x, y) for x, y in coordinates)
    if z1 == z2 or w1 == w2:
        return None
    a = (w2 - w1) / (z2 - z1)
    b = w1 - a * z1
    if abs(a) == 0.0 or not cmath.isfinite(a) or not cmath.isfinite(b):
        return None
    last = a * complex(size[0], -size[1]) + b
    return Placed(((b.real, b.imag), (last.real, last.imag)), math.degrees(cmath.phase(a)), abs(a))
