# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The factors of safety without what can only raise them (spec 014, RF-5, B11; decision 10).

Without the field stress and without the support the result already says (``fs_without_stress`` of spec 008,
``fs_unsupported`` of spec 009). Without cohesion (the cohesion and the tensile strength of the properties of the
combination at zero) and without scaling (no limit, no tunnel length, infinite continuity: the largest wedge) the
report computes the wedges of a copy of the project with ``compute_wedges`` (spec 005), only when the combination has
cohesion or some wedge is scaled. A row is given for each wedge on which the force acts; its factor of safety is
marked «†» where the force raises it.
"""

from __future__ import annotations

import math

from ogr_infrablock.api.report import fields as written
from ogr_infrablock.core.project.sections import SECTIONS


def _raised(fs: float, without: float) -> bool:
    """Whether the factor of safety given is higher than the one without the force (a stable wedge is infinite)."""

    if math.isnan(fs) or math.isnan(without):
        return False
    return fs > without and written.fs_text(fs) != written.fs_text(without)


def without_cohesion(project):
    """The project with the cohesion and the tensile strength of every property at zero (Mohr–Coulomb: c and σt;
    the power curve: its c), or None when the joints of its combination have none."""

    part = SECTIONS["joints"]
    data = part.write(project.section("joints"))
    keys = {data["joints"][n - 1]["property"] for n in data["combination"]}
    found = False
    for prop in data["properties"]:
        if prop["key"] not in keys:
            continue
        mc = list(prop["parameters"]["mohr_coulomb"])
        pc = list(prop["parameters"]["power_curve"])
        acts = (prop["model"] == "mohr_coulomb" and (mc[0] > 0.0 or mc[2] > 0.0)) or (
            prop["model"] == "power_curve" and pc[2] > 0.0)
        found = found or acts
        mc[0], mc[2], pc[2] = 0.0, 0.0, 0.0
        prop["parameters"] = {**prop["parameters"], "mohr_coulomb": mc, "power_curve": pc}
    if not found:
        return None
    return project.with_section("joints", part.read(data, "joints"))


def without_scaling(project):
    """The project with no limit of the scaling, no tunnel length and every property of infinite continuity
    (spec 010: the largest wedges)."""

    scaling = SECTIONS["scaling"].write(project.section("scaling"))
    for item in scaling["all"]["trace"] + scaling["all"]["persistence"]:
        item["on"] = False
    for key in ("volume", "weight", "exposed_area", "apex_height", "z_length"):
        scaling["all"][key]["on"] = False
    scaling["wedges"] = {}
    excavation = SECTIONS["excavation"].write(project.section("excavation"))
    excavation["length"]["on"] = False
    joints = SECTIONS["joints"].write(project.section("joints"))
    for prop in joints["properties"]:
        prop["continuity"] = {**prop["continuity"], "type": "infinite"}
    return (project.with_section("scaling", SECTIONS["scaling"].read(scaling, "scaling"))
            .with_section("excavation", SECTIONS["excavation"].read(excavation, "excavation"))
            .with_section("joints", SECTIONS["joints"].read(joints, "joints")))


def _fs_of(project) -> dict[int, float]:
    from ogr_infrablock.core.wedges.compute import compute_wedges

    data = compute_wedges(project).data()
    return {w["number"]: w["fs"] for w in data["wedges"] if w["valid"]}


def favourable_rows(c, wedges: list[dict]) -> tuple[dict[str, dict[int, str]], set[int], list[str]]:
    """RF-5: for each force that acts («stress», «support», «cohesion», «scaling»), the factor of safety written
    without it by wedge number (only the wedges on which it acts); the numbers of the wedges whose factor of safety
    one of them raises (marked «†»); and the notes under the table."""

    tr = c.tr
    rows: dict[str, dict[int, str]] = {}
    raised: set[int] = set()
    notes: list[str] = []
    stress = {w["number"]: w["fs_without_stress"] for w in wedges
              if w.get("fs_without_stress") is not None and w.get("stress_governs")}
    if stress:
        rows["stress"] = {n: written.fs_text(v, tr) for n, v in stress.items()}
    support = {w["number"]: w["fs_unsupported"] for w in wedges if w.get("supported") and
               w.get("fs_unsupported") is not None}
    if support:
        rows["support"] = {n: written.fs_text(v, tr) for n, v in support.items()}
    computed: dict[str, dict[int, float]] = {}
    if not c.picked:
        project = c.project
        alternative = without_cohesion(project)
        if alternative is not None:
            computed["cohesion"] = _fs_of(alternative)
        if any(written.is_scaled(w) for w in wedges):
            computed["scaling"] = _fs_of(without_scaling(project))
    for key, values in computed.items():
        acting = {w["number"]: values[w["number"]] for w in wedges if w["number"] in values and (
            key != "scaling" or written.is_scaled(w))}
        if acting:
            rows[key] = {n: written.fs_text(v, tr) for n, v in acting.items()}
    fs = {w["number"]: w["fs"] for w in wedges}
    for key in ("stress", "support"):
        source = stress if key == "stress" else support
        raised |= {n for n, v in source.items() if _raised(fs[n], v)}
    for key, values in computed.items():
        raised |= {n for n in rows.get(key, {}) if _raised(fs[n], values[n])}
    if rows:
        notes.append(tr("† The factor of safety includes forces that can only raise it; the rows «FS without …» give "
                        "it without each of them"))
    if any(w.get("water_raises_fs") for w in wedges):
        names = ", ".join(written.wedge_title(w, tr) for w in wedges if w.get("water_raises_fs"))
        notes.append(tr("The water raises the factor of safety of {wedges}").format(wedges=names))
    if c.picked and (without_cohesion(c.project) is not None):
        notes.append(tr("For the sample picked the factors of safety without cohesion and without scaling are not "
                        "given"))
    return rows, raised, notes
