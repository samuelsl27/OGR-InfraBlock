# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Synthetic files of joints that the tests of spec 004 write (RF-27): the data text and the views text of
version 8 of the project format of the stereonet program, with the sections OGR-CoreBlock 011 reads (as
its own tests write them), a ZIP archive of the two, the results file of version 9 (a TAR archive of BSON documents,
bsonspec.org; decision 17) and CSV tables. No file of a third party is used."""

from __future__ import annotations

import io
import math
import shutil
import struct
import tarfile
import tempfile
import zipfile
from contextlib import contextmanager
from pathlib import Path

import numpy as np


def data_text(rows, columns=("Dip", "Dip Direction"), orientation="DIP/DIPDIRECTION", declination=0.0,
              min_bias=15.0, traverses=(), version="8.027", head="Stereonet Data File:") -> str:
    """A data text: ``rows`` are lists of strings, one per column; ``traverses`` dicts with ID, Type,
    Orientation, Coord1, Coord2, Coord3 and Comment."""

    lines = [head, f"  version: {version}", "", "project settings:", "  Quantity: 0", "  Distance: 0",
             "  Units: 0", f"  Declination: {declination}", f"  Min Bias Angle: {min_bias}",
             f'  Orientation: "{orientation}"', '  Convention: "TREND/PLUNGE"', '  project title: ""', "",
             "kinematic:", "  slope trend: 180", "  slope plunge: 20", "", "traverses:", f"  num: {len(traverses)}",
             "  items start:"]
    for i, traverse in enumerate(traverses, start=1):
        for key in ("ID", "Type", "Orientation", "Coord1", "Coord2", "Coord3", "Comment"):
            lines.append(f'    {i} {key}: "{traverse.get(key, "")}"')
    lines += ["  items end:", "  num collars oc: 0", "  oc collar entries start:", "  oc collar entries end:", "",
              "columns:", f"  num: {len(columns)}", "  column names start:"]
    lines += [f'    {i}: "{name}"' for i, name in enumerate(columns, start=1)]
    lines += ["  column names end:", "", "data start:", "", f"num: {len(rows)}"]
    for i, row in enumerate(rows, start=1):
        lines += [f"  {i}: {value}".rstrip() for value in row]
    lines += ["", "data end:", "", "filters:", "  num filters: 0", "  auto delete filters: yes", "",
              "rockmass settings:", "  center x: 0", ""]
    return "\r\n".join(lines)


def views_text(sets=(), user_planes=(), head="Stereonet View States File:") -> str:
    """A views text: ``sets`` (id, name), ``user_planes`` (id, label, trend, plunge of the pole)."""

    lines = [head, '  version: "8.027"', "", "Views States Start:", "  num states: 1",
             '  view state name 1: "Default"', '  view state ID 1: "{A}"', "  view state {S0} start:",
             "    data sets start:", "      custom interval: 50", f"      num data sets: {len(sets)}"]
    for i, (number, name) in enumerate(sets, start=1):
        lines += [f"      set {i} start:", f"        ID: {number}", "        show outline: yes",
                  "        num windows: 0", "        windows start:", "        windows end:",
                  "        mean plane unweighted start:", '          tool type: "mean plane"', "          trend: 85",
                  "          plunge: 43", f'          label: "{name}"', "        mean plane unweighted end:",
                  f"      set {i} end:"]
    lines += ["    data sets end:", "    user planes start:", f"      num planes: {len(user_planes)}"]
    for i, (number, label, trend, plunge) in enumerate(user_planes, start=1):
        lines += [f"      user plane {i} start:", '        tool type: "user plane"', f"        trend: {trend}",
                  f"        plunge: {plunge}", f"        plane id: {number}", f'        plane string id: "{number}"',
                  "        daylight : no", f'        label: "{label}"', f"      user plane {i} end:"]
    lines += ["    user planes end:", "    tools start:", "      num tools: 0", "    tools end:", "    views start:",
              "      num views: 1", "    views end:", "  view state {S0} end:", "Views States End:", ""]
    return "\r\n".join(lines)


def archive(members) -> bytes:
    """The bytes of a ZIP archive with ``members`` (name, text)."""

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as z:
        for name, content in members:
            z.writestr(name, content.encode("utf-8") if isinstance(content, str) else content)
    return buffer.getvalue()


def bson(document: dict) -> bytes:
    """A BSON document (bsonspec.org) of the types a results file uses."""

    body = b""
    for key, value in document.items():
        name = str(key).encode() + b"\0"
        if value is None:
            body += b"\x0a" + name
        elif isinstance(value, bool):
            body += b"\x08" + name + bytes([value])
        elif isinstance(value, int):
            body += b"\x10" + name + struct.pack("<i", value)
        elif isinstance(value, float):
            body += b"\x01" + name + struct.pack("<d", value)
        elif isinstance(value, str):
            text = value.encode() + b"\0"
            body += b"\x02" + name + struct.pack("<i", len(text)) + text
        elif isinstance(value, dict):
            body += b"\x03" + name + bson(value)
        else:
            body += b"\x04" + name + bson(dict(enumerate(value)))
    return struct.pack("<i", len(body) + 5) + body + b"\0"


def pole(dip: float, direction: float, joint_set=None, weight: float = 1.0, **more) -> dict:
    """A pole of a results file: its plane in radians."""

    return {"Plane": {"Dip": math.radians(dip), "DipDirection": math.radians(direction)}, "Quantity": 1.0,
            "Weight": weight, "Traverse": "T", "Set": joint_set, **more}


def results(poles, sets=(), version=(9, 1), **more) -> bytes:
    """The bytes of a results file with ``poles`` and the ``sets`` named; ``version`` None: it does not say it."""

    data = {"_t": "StereonetResults", "IsMetric": True, "Poles": list(poles), "Sets": [{"Name": s} for s in sets],
            **more}
    index = {"version": None if version is None else {"major": version[0], "minor": version[1]}}
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        for name, content in (("a.x", bson(data)), ("b.y", bson(index))):
            info = tarfile.TarInfo(name)
            info.size = len(content)
            tar.addfile(info, io.BytesIO(content))
    return buffer.getvalue()


@contextmanager
def folder():
    path = Path(tempfile.mkdtemp(prefix="ogr-infrablock-joints-"))
    try:
        yield path
    finally:
        shutil.rmtree(path, ignore_errors=True)


def write(where: Path, name: str, content) -> Path:
    path = where / name
    path.write_bytes(content.encode("utf-8") if isinstance(content, str) else content)
    return path


def normal(dip: float, direction: float) -> np.ndarray:
    """The upward unit normal of a plane (spec 002 of OGR-CoreBlock, RF-4)."""

    d, a = math.radians(dip), math.radians(direction)
    return np.array([math.sin(d) * math.sin(a), math.sin(d) * math.cos(a), math.cos(d)])


def plane(vector) -> tuple[float, float]:
    """The dip and dip direction of the plane whose normal is ``vector`` (turned up)."""

    v = np.asarray(vector, dtype=float)
    v = v / np.linalg.norm(v)
    if v[2] < 0.0:
        v = -v
    return math.degrees(math.acos(min(1.0, v[2]))), math.degrees(math.atan2(v[0], v[1])) % 360.0


def around(dip: float, direction: float, angle: float) -> list[tuple[float, float]]:
    """Two planes whose normals are ``angle`` degrees either side of that of dip/direction, in the vertical
    plane of its dip direction: their vector mean is that plane (Fisher 1953)."""

    axis = normal(dip, direction)
    a = math.radians(direction)
    across = np.array([math.sin(a + math.pi / 2), math.cos(a + math.pi / 2), 0.0])
    side = np.cross(axis, across)
    t = math.radians(angle)
    return [plane(axis * math.cos(t) + side * math.sin(t)), plane(axis * math.cos(t) - side * math.sin(t))]
