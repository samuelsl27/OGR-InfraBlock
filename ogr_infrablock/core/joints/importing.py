# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Importing joints (spec 004, RF-27; plan, «Importación»).

OGR-CoreBlock 011 reads the file (``JointImport``): the project archive or the data text of versions 7 and 8
of the stereonet program, or the results file of its version 9, recognised by their content, or a CSV table.
Here the program chooses what to take, as the help of the reference program describes its import («Import
Joints»): the mean plane of each set
(with the weights of Terzaghi 1965 if asked), every plane measured, or the planes the user drew; and
whether a plane equal to another (to 1e-9°) is left out. The joints imported take the first property;
replacing puts the combination back to 1-2-3.

The reasons of OGR-CoreBlock (the keys of ``JointImportError``, the ``Code`` of each row left out, the keys
of what is not imported) are said with the messages of the catalogue. ``ogr_coreblock.io`` and
``statistics`` load scipy: they are imported only when a file is read.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from ogr_coreblock.orientation import Code

from ogr_infrablock.core.excavation.model import normalized_trend
from ogr_infrablock.core.joints.model import MINIMUM_JOINTS, Joint, Joints
from ogr_infrablock.core.messages import ProjectError, Said, say

#: RF-27: what can be imported, in this order
KINDS = ("sets", "planes", "user_planes")
#: two planes are the same when their dip and dip direction agree to this many decimals of a degree (the
#: same as ``JointImport.without_duplicates`` of OGR-CoreBlock 011)
SAME_DECIMALS = 9

#: the Code of a row left out or noticed → its message
ROW_MESSAGES = {
    Code.ORIENTATION_NOT_NUMERIC: "import.code.orientation_not_numeric",
    Code.QUANTITY_INVALID: "import.code.quantity_invalid",
    Code.TRAVERSE_UNKNOWN: "import.code.traverse_unknown",
    Code.TRAVERSE_NOT_IMPORTED: "import.code.traverse_not_imported",
    Code.DATA_FORMAT_UNKNOWN: "import.code.data_format_unknown",
    Code.ORIENTATION_NORMALIZED: "import.code.orientation_normalized",
    Code.SET_ID_INVALID: "import.code.set_id_invalid",
    Code.SET_NAME_AMBIGUOUS: "import.code.set_name_ambiguous",
    Code.TERZAGHI_WEIGHT_INVALID: "import.code.terzaghi_weight_invalid",
}
#: decision 17: in a results file a pole gives its set by its name, not by a number
RESULTS_MESSAGES = {**ROW_MESSAGES, Code.SET_ID_INVALID: "import.code.set_not_a_name"}
#: what a file brings and is never imported (OGR-CoreBlock 011, RF-14) → its message
NOT_IMPORTED = ("extra_columns", "filters", "borehole_surveys", "oriented_core", "curved_borehole", "clinorule",
                "traverse_type_unknown", "other_view_states", "set_windows", "tools", "views", "report", "images",
                "other_files", "set_statistics", "user_planes", "traverses", "spacing_statistics",
                "persistence_statistics", "other_data")
#: the reasons a file is not read at all (``JointImportError.reason``) that this program says
ERRORS = ("version_unknown", "orientation_format_unknown", "archive_unsafe", "archive_too_large", "archive_damaged",
          "no_data", "csv_columns_unknown")


@dataclass(frozen=True)
class Planes:
    """What :func:`planes_of` takes from a file: the ``planes`` (dip, dip direction), how many were
    ``left_out`` as repeated, and the ``notes`` (a set without a mean). Spec 012, RF-4 (decision 8): ``fisher``, the K
    of Fisher of each plane (that of its set; None for a plane that is no mean of a set)."""

    planes: tuple[tuple[float, float], ...]
    left_out: int = 0
    notes: tuple[Said, ...] = ()
    fisher: tuple[float | None, ...] = ()


@dataclass(frozen=True)
class Report:
    """What a file said besides its joints: the rows ``skipped`` and the ``notices``, with their line (in a
    results file, the number of the pole: decision 17), and what it brings and is ``not_imported``."""

    skipped: tuple[Said, ...]
    notices: tuple[Said, ...]
    not_imported: tuple[Said, ...]


def _refused(error, name: str, csv: bool) -> ProjectError:
    reason = getattr(error, "reason", "")
    if reason == "csv_columns_unknown" and not csv:
        return ProjectError(say("import.unknown", name=name))
    if reason == "version_unknown" and not error.found:
        return ProjectError(say("import.version_missing"))
    if reason in ERRORS:
        return ProjectError(say("import." + reason, found=error.found if error.found is not None else ""))
    return ProjectError(say("import.unknown", name=name))


def read(path) -> "JointImport":  # noqa: F821 (OGR-CoreBlock 011, imported when called)
    """RF-27: the joints of the file at ``path``: a file of the stereonet program, recognised by its content
    (OGR-CoreBlock 011, ``JointImport.from_file``), and otherwise a CSV table (``from_csv``). A file that is
    neither, or one the core refuses, is a :class:`ProjectError` with its reason."""

    from ogr_coreblock.io import JointImport, JointImportError

    path = Path(path)
    csv = path.suffix.lower() == ".csv"
    try:
        try:
            if csv:
                return JointImport.from_csv(path)
            return JointImport.from_file(path)
        except JointImportError as error:
            if error.reason != "not_a_joint_file":
                raise _refused(error, path.name, csv) from None
        return JointImport.from_csv(path)
    except OSError as error:
        raise ProjectError(say("file.cannot_read", name=path.name, reason=error.strerror or str(error))) from None
    except JointImportError as error:
        raise _refused(error, path.name, csv) from None
    except (ValueError, UnicodeError):
        raise ProjectError(say("import.unknown", name=path.name)) from None


def set_name(joint_set) -> str:
    """The name of a set of the file, or its number when it has none."""

    return joint_set.name or str(joint_set.id)


def _without_mean(imported, joint_set, code: int) -> str:
    """Decision 18: the message of why a set of the file has no mean plane, by the ``code`` of its statistics."""

    if code == Code.TERZAGHI_WEIGHT_INVALID:
        return "import.set_weight_invalid"
    return "import.set_quantity_zero" if np.any(imported.set_id == joint_set.id) else "import.set_without_mean"


def planes_of(imported, kinds, weighted: bool, duplicates: bool) -> Planes:
    """RF-27: the planes of ``imported`` (a ``JointImport``) of the ``kinds`` chosen (:data:`KINDS`), in
    that order: the mean plane of each set (``set_statistics`` of OGR-CoreBlock 011, with the Terzaghi
    weights when ``weighted``; a set without a mean is noted), every plane measured, and the user planes.
    Without ``duplicates``, a plane equal to one before it is left out (and counted)."""

    planes: list[tuple[float, float]] = []
    fisher: list[float | None] = []
    notes: list[Said] = []
    if "sets" in kinds and imported.sets:
        stats = imported.set_statistics(weighted=weighted)
        for index, joint_set in enumerate(imported.sets):
            if bool(stats.valid[index]):
                planes.append((float(stats.dip[index]), float(stats.dip_direction[index])))
                k = float(stats.k[index])
                fisher.append(k if np.isfinite(k) and k > 0.0 else None)  # spec 012, decision 8
            else:
                notes.append(say(_without_mean(imported, joint_set, int(stats.code[index])), name=set_name(joint_set)))
    if "planes" in kinds:
        planes += [(float(d), float(a)) for d, a in zip(imported.dip, imported.dip_direction)]
    if "user_planes" in kinds:
        planes += [(float(p.dip), float(p.dip_direction)) for p in imported.user_planes]
    fisher += [None] * (len(planes) - len(fisher))
    if duplicates:
        return Planes(tuple(planes), 0, tuple(notes), tuple(fisher))
    kept, left_out = _without_repeats(planes, ())
    first = {}
    for plane, k in zip(planes, fisher):  # the K of the first of equal planes
        first.setdefault(_key(*plane), k)
    return Planes(tuple(kept), left_out, tuple(notes), tuple(first[_key(*plane)] for plane in kept))


def _key(dip: float, direction: float) -> tuple[float, float]:
    return round(float(dip), SAME_DECIMALS), round(normalized_trend(direction), SAME_DECIMALS)


def _without_repeats(planes, already) -> tuple[list[tuple[float, float]], int]:
    seen = {_key(d, a) for d, a in already}
    kept = []
    for dip, direction in planes:
        key = _key(dip, direction)
        if key not in seen:
            seen.add(key)
            kept.append((dip, direction))
    return kept, len(planes) - len(kept)


def imported_joints(joints: Joints, planes, replace: bool, duplicates: bool,
                    fisher: tuple[float | None, ...] | None = None) -> tuple[Joints, int, int]:
    """RF-27: ``joints`` with the ``planes`` imported, how many were added and how many were left out as
    repeated. They take the first property. Replacing puts the combination back to 1-2-3; appending keeps
    it, and without ``duplicates`` leaves out a plane equal to a joint already there. Nothing to import, or
    fewer than three joints at the end, is a :class:`ProjectError`.

    Spec 012, RF-4 (decision 8): with ``fisher`` (the K of each plane, None for none), each joint imported takes its K
    as its dispersion and the table goes to Fisher with K (the deviations already there become their K, (81/σ)²,
    Butler 1992). Decision 47 (2): only when some joint imported brings a K; otherwise the table stays as it was."""

    planes = [(float(d), float(a)) for d, a in planes]
    k_of = {}
    if fisher is not None:
        for plane, k in zip(planes, fisher):
            k_of.setdefault(_key(*plane), k)
    if not planes:
        raise ProjectError(say("import.nothing"))
    already = () if replace else [(j.dip, j.dip_direction) for j in joints.joints]
    kept, left_out = (planes, 0) if duplicates else _without_repeats(planes, already)
    first = joints.first_property()
    new = tuple(Joint(dip, normalized_trend(direction), first,
                      dispersion=k_of.get(_key(dip, direction)) if fisher is not None else None)
                for dip, direction in kept)
    old = joints.joints
    statistics, option = joints.statistics, joints.fisher_option
    if any(j.dispersion is not None for j in new):  # only with fisher; decision 47 (2): a K brought
        if option == "std":
            from dataclasses import replace as replaced

            old = tuple(replaced(j, dispersion=None if j.dispersion is None else (81.0 / j.dispersion) ** 2)
                        for j in old)
        statistics, option = "fisher", "k"
    rows = new if replace else old + new
    if len(rows) < MINIMUM_JOINTS:
        raise ProjectError(say("import.too_few", count=len(rows)))
    combination = (1, 2, 3) if replace else joints.combination
    return Joints(rows, combination, joints.properties, statistics, option), len(new), left_out


def fisher_note(joints: Joints, replace: bool) -> Said | None:
    """Spec 012, decision 47 (4; R01-33): what changes in ``joints`` (those there are) when the K of Fisher is appended
    to them: the statistics are of the whole table (decision 7) and go to Fisher with K. The distributions of dip and
    dip direction of a table «dip and dip direction» are kept but stop acting; the dispersions of a table without
    statistics start acting. None when replacing (none is left), when the table is already Fisher (a deviation is the
    same distribution as its K, (81/σ)², Butler 1992) or when nothing of the kind is there."""

    if replace or joints.statistics == "fisher":
        return None
    if joints.statistics == "dip_dip_direction":
        if any(not (j.dip_stats.fixed and j.dip_direction_stats.fixed) for j in joints.joints):
            return say("import.fisher_stops")
        return None
    if any(j.dispersion is not None for j in joints.joints):
        return say("import.fisher_starts")
    return None


def _row(issue, results: bool) -> Said:
    try:
        code = Code(int(issue.code))
    except ValueError:
        code = None
    message = (RESULTS_MESSAGES if results else ROW_MESSAGES).get(code)
    reason = say(message) if message else say("import.code.other", code=code.name if code else int(issue.code))
    return say("import.row_pole" if results else "import.row", line=int(issue.line), reason=reason)


def report(imported) -> Report:
    """RF-27: the rows of ``imported`` left out and noticed, with their line and reason, and what the file
    brings and is not imported (OGR-CoreBlock 011, RF-6 and RF-14)."""

    from ogr_coreblock.io import JointSource  # with scipy: only when a file is read

    results = imported.source == JointSource.RESULTS
    not_imported = tuple(say("import.not." + key) if key in NOT_IMPORTED else say("import.not.other", key=key)
                         for key in imported.not_imported)
    return Report(tuple(_row(i, results) for i in imported.skipped),
                  tuple(_row(i, results) for i in imported.notices), not_imported)


def set_means(imported, weighted: bool) -> list[dict]:
    """Each set of ``imported`` with its name, its number of poles and its mean plane (None when it has
    none), for a summary of the file (RF-27)."""

    if not imported.sets:
        return []
    stats = imported.set_statistics(weighted=weighted)
    out = []
    for index, joint_set in enumerate(imported.sets):
        valid = bool(stats.valid[index])
        out.append({"id": int(joint_set.id), "name": set_name(joint_set),
                    "poles": int(np.count_nonzero(imported.set_id == joint_set.id)),
                    "dip": float(stats.dip[index]) if valid else None,
                    "dip_direction": float(stats.dip_direction[index]) if valid else None,
                    # spec 012, RF-4: the K of Fisher of the set
                    "k": float(stats.k[index]) if valid and np.isfinite(stats.k[index]) else None})
    return out
