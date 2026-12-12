# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Read and change the project settings (spec 001, RF-23 to RF-25, RF-27, RF-35), with those of spec 003:
the mode of analysis, the end wedges, the design factor of safety and the design standard (RF-7, RF-14,
RF-16, RF-23, RF-26)."""

from __future__ import annotations

from typing import Any, Mapping, Sequence

from ogr_coreblock.design import STANDARDS

from ogr_infrablock.api import units as unit_systems
from ogr_infrablock.api.ops.project import project_summary, recompute
from ogr_infrablock.api.workspace import ApiError, Workspace
from ogr_infrablock.core.excavation.model import ANALYSIS
from ogr_infrablock.core.messages import FieldError, say
from ogr_infrablock.core.project.sections import SETTINGS
from ogr_infrablock.core.report.model import SUMMARY

#: the name of the step an accepted «Project Settings» makes (a text of the interface)
STEP = "Project settings"


def settings_get(workspace: Workspace, project_id: str) -> dict:
    """The project settings: units, analyses, mode, end wedges, design FS and standard, sampling and summary."""

    project = workspace.get(project_id).project
    analysis = ANALYSIS.write(project.section("analysis"))
    from ogr_infrablock.core.probabilistic.model import PROBABILISTIC

    written = PROBABILISTIC.write(project.section("probabilistic"))
    # spec 012, RF-2, RF-3, RF-11, RF-12: the settings of the sampling (its variables go with probabilistic_set)
    sampling = {k: v for k, v in written.items() if k != "variables"}
    return {"units": project.units, "units_label": unit_systems.label(project.units),
            "unit_list": unit_systems.unit_list(project.units),
            "analyses": dict(project.section("settings").analyses), **analysis,
            "predefined_standards": list(STANDARDS), "probabilistic": sampling,
            # spec 014, RF-15: the summary of the project
            "summary": SUMMARY.write(project.section("summary"))}


def analysis_data(current: dict, mode, end_wedges, design_fs, design_standard, standards) -> dict:
    """The part ``analysis`` as written, with what is given changed (spec 003). ``design_standard`` is
    the key of a predefined standard or the name of one of the user's (after ``standards`` replaced
    them)."""

    data = dict(current)
    for key, value in (("mode", mode), ("end_wedges", end_wedges), ("design_fs", design_fs)):
        if value is not None:
            data[key] = value
    if standards is not None:
        data["standards"] = [dict(s) for s in standards]
    if design_standard is not None:
        if design_standard in STANDARDS:
            chosen = STANDARDS[design_standard]
            data["design_standard"] = {"name": chosen.name, "predefined": True, "factors": list(chosen.factors)}
        else:
            mine = [s for s in data["standards"] if isinstance(s, Mapping) and s.get("name") == design_standard]
            if not mine:
                raise ApiError(say("standard.none", name=design_standard))
            data["design_standard"] = {"name": design_standard, "predefined": False, "factors": mine[0].get("factors")}
    return data


def settings_set(workspace: Workspace, project_id: str, units: str | None = None,
                 analyses: Mapping[str, bool] | None = None, mode: str | None = None, end_wedges: bool | None = None,
                 design_fs: float | None = None, design_standard: str | None = None,
                 standards: Sequence[Mapping[str, Any]] | None = None, probabilistic: Mapping[str, Any] | None = None,
                 summary: Mapping[str, str] | None = None, compute: bool | None = None) -> dict:
    """One step of the history for everything changed at once (RF-23, RF-26: «Project settings»).
    The unit system changes no internal value (RF-25) and leaves the results current (decision 5);
    all analyses unticked is refused (RF-24). Spec 003: ``mode`` (tunnel, shaft), ``end_wedges``,
    ``design_fs`` (> 0), ``design_standard`` (a key of a predefined standard or the name of one of
    ``standards``) and ``standards``, the user's ({"name", "factors": fifteen numbers}). Spec 012: ``probabilistic``,
    the settings of the sampling named (``method``, ``samples``, ``seed`` {"random", "value"}, ``location_scaling``,
    ``all_combinations``); the type of analysis is the box ``probabilistic`` of ``analyses``. Spec 014, RF-15:
    ``summary``, the fields of the summary of the project named (``title``, ``author``, ``company``, ``date``,
    ``comments``), free text."""

    document = workspace.get(project_id)
    project = document.project
    if units is not None:
        if units not in unit_systems.UNIT_KEYS:
            raise FieldError("field.choice", "units", found=units, allowed=", ".join(unit_systems.UNIT_KEYS))
        project = project.with_units(units)
    if analyses is not None:
        merged = {**project.section("settings").analyses, **analyses}
        project = project.with_section("settings", SETTINGS.read({"analyses": merged}, "settings"))
    if any(v is not None for v in (mode, end_wedges, design_fs, design_standard, standards)):
        data = analysis_data(ANALYSIS.write(project.section("analysis")), mode, end_wedges, design_fs, design_standard,
                         standards)
        project = project.with_section("analysis", ANALYSIS.read(data, "analysis"))
    if probabilistic is not None:
        from ogr_infrablock.core.probabilistic.model import PROBABILISTIC

        data = PROBABILISTIC.write(project.section("probabilistic"))
        for key, value in dict(probabilistic).items():
            if key == "variables" or key not in data:
                raise FieldError("field.unknown", "probabilistic." + str(key))
            data[key] = {**data[key], **value} if key == "seed" and isinstance(value, Mapping) else value
        project = project.with_section("probabilistic", PROBABILISTIC.read(data, "probabilistic"))
    if summary is not None:
        if not isinstance(summary, Mapping):
            SUMMARY.read(summary, "summary")  # says what is wrong by its path
        project = project.with_section("summary", SUMMARY.read({**SUMMARY.write(project.section("summary")),
                                                                 **summary}, "summary"))
    document.edit(STEP, project)
    recompute(workspace, project_id, compute)
    return project_summary(workspace, project_id)
