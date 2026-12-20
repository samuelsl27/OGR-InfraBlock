# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Read and change the joints, the combination and the joint properties, and import joints (spec 004, RF-8,
RF-13, RF-27, RF-29, RF-31).

``joints_set`` is one step «Joints», ``joints_combination`` one step «Joint combination» and
``joints_import`` one step «Import joints»; every change recomputes as every operation does. A value that is
not valid is refused by its path (``joints.joints[3].dip``) and the project does not change. Joints are
numbered from 1 by their row (RF-5); values in internal units: degrees and kPa.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping, Sequence

from ogr_infrablock.api.ops.project import project_summary, recompute
from ogr_infrablock.api.workspace import ApiError, Workspace
from ogr_infrablock.core.joints import importing
from ogr_infrablock.core.joints.combinations import count, parallel_pairs, position, stepped
from ogr_infrablock.core.joints.model import DEFAULT_COLOUR, JOINTS, MODEL_KEYS, Joints
from ogr_infrablock.core.messages import say

#: the names of the steps of this spec (texts of the interface)
STEPS: dict[str, str] = {"set": "Joints", "combination": "Joint combination", "import": "Import joints",
                         # spec 011, RF-5: a joint moved on the stereonet or in its fields
                         "orientation": "Joint orientation"}


def describe(project) -> dict:
    """What the API says of the joints: the part as the file writes it, how many joints and combinations
    there are, where the combination is among them (from 1) and the pairs of its joints that are parallel
    (RF-13, RF-29)."""

    joints = project.section("joints")
    return {**JOINTS.write(joints), "count": joints.count, "combinations": count(joints.count),
            "position": position(joints.combination, joints.count),
            "parallel": [said.as_dict() for said in parallel_pairs(joints)]}


def joints_get(workspace: Workspace, project_id: str) -> dict:
    """The joints (dip, dip direction in degrees, property), the combination and the joint properties."""

    return {"project_id": project_id, "joints": describe(workspace.get(project_id).project)}


def _property(item: Any) -> Any:
    """A property as the API takes it: ``key`` and ``name`` are needed; the rest, when left out, takes the
    defaults of OGR-CoreBlock 005 (as a property added in the common editor), a parameter list per model, and no
    water (spec 007, RF-20) and an infinite continuity (spec 010, RF-1); a ``water`` or a ``continuity`` given in part
    takes the defaults of the data it leaves out."""

    if not isinstance(item, Mapping):
        return item  # the reading says what is wrong, by its path
    from ogr_coreblock.strength import MODELS

    parameters = {MODEL_KEYS[model]: [p.default for p in info.parameters] for model, info in MODELS.items()}
    given = item.get("parameters")
    if isinstance(given, Mapping):
        parameters.update({k: list(v) if isinstance(v, (list, tuple)) else v for k, v in given.items()})
    elif given is not None:
        parameters = given
    from ogr_infrablock.core.water.model import WaterPressure, write_water

    water = write_water(WaterPressure())
    given_water = item.get("water")
    if isinstance(given_water, Mapping):
        water.update(given_water)
    elif given_water is not None:
        water = given_water
    # spec 010, RF-1: infinitely continuous until it is given; a partial one takes the rest of the default
    from ogr_infrablock.core.joints.model import Continuity, write_continuity

    continuity = write_continuity(Continuity())
    given_continuity = item.get("continuity")
    if isinstance(given_continuity, Mapping):
        continuity.update(given_continuity)
    elif given_continuity is not None:
        continuity = given_continuity
    # spec 012, RF-5: no distributions and the correlation of c and φ unticked until they are given
    from ogr_infrablock.core.probabilistic.model import CORRELATION

    return {"colour": DEFAULT_COLOUR, "model": "mohr_coulomb", "waviness": 0.0, "distributions": {},
            "correlate": False, "correlation": CORRELATION, **dict(item), "parameters": parameters,
            "water": water, "continuity": continuity}


#: spec 012, RF-4: the distributions of a joint that has none
_NO_STATS = {"dispersion": None, "dip_stats": {"kind": "none", "std": 0.0, "relative_minimum": 0.0, "relative_maximum": 0.0},
             "dip_direction_stats": {"kind": "none", "std": 0.0, "relative_minimum": 0.0, "relative_maximum": 0.0}}


def joints_value(current: Joints, joints: Sequence[Mapping[str, Any]] | None = None,
                 combination: Sequence[int] | None = None,
                 properties: Sequence[Mapping[str, Any]] | None = None,
                 statistics: Mapping[str, Any] | None = None) -> Joints:
    """``current`` with what is given replaced: the ``joints`` (``{"dip", "dip_direction", "property"}``; a
    joint without a property takes the first one), the ``combination`` (three joint numbers in the order of
    their roles) and the ``properties`` (``{"key", "name", …}``, see :func:`_property`). Read as a file is
    read: a bad value is a :class:`~ogr_infrablock.core.messages.FieldError` by its path (RF-4, RF-8)."""

    data = JOINTS.write(current)
    if properties is not None:
        data["properties"] = [_property(p) for p in properties]
    if joints is not None:
        first = next((p.get("key") for p in data["properties"] if isinstance(p, Mapping)), None)
        # spec 012, RF-4: a joint given without its distributions has none
        data["joints"] = [{"property": first, **_NO_STATS, **dict(j)} if isinstance(j, Mapping) else j for j in joints]
    if combination is not None:
        data["combination"] = list(combination) if isinstance(combination, (list, tuple)) else combination
    if statistics is not None:  # spec 012, RF-4: the method of the table and what a Fisher dispersion is
        data["statistics"] = {**data["statistics"], **dict(statistics)} if isinstance(statistics, Mapping) else statistics
    return JOINTS.read(data, "joints")


def _put(workspace: Workspace, project_id: str, step: str, joints: Joints, compute: bool | None) -> dict:
    document = workspace.get(project_id)
    document.edit(step, document.project.with_section("joints", joints))
    recompute(workspace, project_id, compute)
    return {**project_summary(workspace, project_id), "joints": describe(document.project)}


def joints_set(workspace: Workspace, project_id: str, joints: Sequence[Mapping[str, Any]] | None = None,
               combination: Sequence[int] | None = None, properties: Sequence[Mapping[str, Any]] | None = None,
               statistics: Mapping[str, Any] | None = None, compute: bool | None = None) -> dict:
    """RF-31: change the joints, the combination or the properties, any of them, in one step «Joints».
    Taking away a property a joint uses is refused, naming the joints (RF-8). Spec 012, RF-4, RF-5: a joint may carry
    its ``dispersion``, ``dip_stats`` and ``dip_direction_stats`` and a property its ``distributions``, ``correlate``
    and ``correlation``; ``statistics`` is the method of the table (``{"method", "fisher_option"}``)."""

    current = workspace.get(project_id).project.section("joints")
    return _put(workspace, project_id, STEPS["set"], joints_value(current, joints, combination, properties, statistics),
                compute)


def joint_orientation_set(workspace: Workspace, project_id: str, number: int, dip: float, dip_direction: float,
                          compute: bool | None = None) -> dict:
    """Spec 011, RF-5: the dip and the dip direction of joint ``number`` (from 1), in one step «Joint orientation»
    (what the stereonet of the views changes); a bad value is refused by its path."""

    from ogr_infrablock.core.messages import FieldError

    current = workspace.get(project_id).project.section("joints")
    written = JOINTS.write(current)
    index = int(number) - 1
    if not 0 <= index < len(written["joints"]):
        raise FieldError("field.between", f"joints.joints[{number}]", minimum="1", maximum=str(len(written["joints"])))
    written["joints"][index] = {**written["joints"][index], "dip": dip, "dip_direction": dip_direction}
    value = JOINTS.read(written, "joints")
    return _put(workspace, project_id, STEPS["orientation"], value, compute)


def joints_combination(workspace: Workspace, project_id: str, step: int | None = None,
                       combination: Sequence[int] | None = None, compute: bool | None = None) -> dict:
    """RF-13: the combination ``step`` places after (1) or before (−1) the one in use, in lexicographic
    order and round, or the ``combination`` given, in one step «Joint combination». With three joints there
    is no other one to go to."""

    current = workspace.get(project_id).project.section("joints")
    if combination is None:
        if count(current.count) <= 1:
            raise ApiError(say("joints.no_other_combination"))
        combination = stepped(current.combination, current.count, int(step or 1))
    return _put(workspace, project_id, STEPS["combination"], joints_value(current, combination=combination), compute)


# ------------------------------------------------------------ importing (RF-27)


def joints_import_read(workspace: Workspace, path: str | Path, weighted: bool = False) -> dict:
    """What a file of joints holds, without touching any project: where it comes from, each set with its
    name, its poles and its mean plane (with the Terzaghi weights when ``weighted``), how many planes and
    which user planes, and the rows left out, the notices and what is not imported, with their reasons."""

    from ogr_coreblock.io import JointSource  # with scipy: only when a file is read

    imported = importing.read(path)
    told = importing.report(imported)
    return {"path": str(path), "source": JointSource(imported.source).name.lower(),
            "declination": float(imported.declination), "sets": importing.set_means(imported, weighted),
            "planes": int(len(imported.dip)),
            "user_planes": [{"label": p.label, "dip": float(p.dip), "dip_direction": float(p.dip_direction)}
                            for p in imported.user_planes],
            "skipped": [s.as_dict() for s in told.skipped], "notices": [s.as_dict() for s in told.notices],
            "not_imported": [s.as_dict() for s in told.not_imported]}


def joints_import(workspace: Workspace, project_id: str, path: str | Path, kinds: Sequence[str] = ("sets",),
                  weighted: bool = False, replace: bool = False, duplicates: bool = False, fisher: bool = False,
                  compute: bool | None = None) -> dict:
    """RF-27: import the ``kinds`` of planes of a file (``sets``, ``planes``, ``user_planes``) in one step
    «Import joints»: the sets by their mean (with the Terzaghi weights when ``weighted``), replacing the
    joints there are (the combination goes back to 1-2-3) or after them, and leaving out a plane equal to
    another unless ``duplicates``. The joints take the first property. Spec 012, RF-4: with ``fisher``, each set takes its
    K of Fisher as its dispersion (the table goes to Fisher with K, when a K is brought); decision 47: the ``notes`` say
    what that changes in the joints there are when appending."""

    unknown = [k for k in kinds if k not in importing.KINDS]
    if unknown or not kinds:
        raise ApiError(say("import.kinds", allowed=", ".join(importing.KINDS)))
    imported = importing.read(path)
    found = importing.planes_of(imported, tuple(kinds), weighted=weighted, duplicates=duplicates)
    current = workspace.get(project_id).project.section("joints")
    joints, added, left_out = importing.imported_joints(current, found.planes, replace=replace, duplicates=duplicates,
                                                        fisher=found.fisher if fisher else None)
    notes = list(found.notes)
    if joints.statistics == "fisher" and current.statistics != "fisher":  # decision 47 (4): it went to Fisher
        note = importing.fisher_note(current, replace)
        notes += [note] if note is not None else []
    done = _put(workspace, project_id, STEPS["import"], joints, compute)
    return {**done, "added": added, "left_out": left_out + found.left_out, "notes": [s.as_dict() for s in notes]}

