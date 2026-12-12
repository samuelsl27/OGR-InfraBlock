# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The project model: an immutable value made of the registered sections (spec 001, RF-5, RF-6).

An edit makes a new value (:meth:`Project.with_section`, :meth:`Project.with_units`); the history
keeps the values (plan, «Deshacer por instantáneas del modelo inmutable»).
"""

from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType
from typing import Any, Mapping

from ogr_infrablock.core.excavation.model import ANALYSIS, EXCAVATION
from ogr_infrablock.core.joints.model import JOINTS
from ogr_infrablock.core.messages import FieldError
from ogr_infrablock.core.orientation.model import ORIENTATION
from ogr_infrablock.core.probabilistic.model import PROBABILISTIC
from ogr_infrablock.core.project.sections import SECTIONS, register
from ogr_infrablock.core.report.model import REPORT, SUMMARY
from ogr_infrablock.core.section.boundaries import BOUNDARIES
from ogr_infrablock.core.section.model import SECTION
from ogr_infrablock.core.stress.model import STRESS
from ogr_infrablock.core.support.model import SUPPORT
from ogr_infrablock.core.water.model import WATER
from ogr_infrablock.core.views.model import VIEWS_PART
from ogr_infrablock.core.wedges.options import FILTER, SCALING

# the parts of the model each spec brings, in the order of the work flow (after «settings», which
# registers itself): spec 002, the section of the excavation; spec 003, the settings of the analysis
# and the data of the excavation; spec 004, the joints; spec 006, the surfaces and planes that bound the wedges;
# spec 007, the grid of water pressures; spec 008, the field stress; spec 009, the support; spec 010, the limits of
# the scaling of the wedges and the filters of modes and codes; spec 011, the display options and the annotations; spec
# 012, the settings of the probabilistic analysis and the variables of the support and the field stress; spec 013, the
# settings of the sweep of orientations and of the plot of the axis; spec 014, the summary of the project and what the
# report shows
register(SECTION)
register(ANALYSIS)
register(EXCAVATION)
register(JOINTS)
register(BOUNDARIES)
register(WATER)
register(STRESS)
register(SUPPORT)
register(SCALING)
register(FILTER)
register(VIEWS_PART)
register(PROBABILISTIC)
register(ORIENTATION)
register(SUMMARY)
register(REPORT)


@dataclass(frozen=True)
class Project:
    """``units``: the key of the unit system of OGR-CoreBlock 012 («metric_kpa»), for display
    only: every value of the sections is internal. ``sections``: key → immutable value, in the order
    of :data:`SECTIONS`."""

    units: str
    sections: Mapping[str, Any]

    def __post_init__(self) -> None:
        object.__setattr__(self, "sections", MappingProxyType(dict(self.sections)))

    def section(self, key: str) -> Any:
        return self.sections[key]

    def with_section(self, key: str, value: Any) -> "Project":
        return Project(self.units, {**self.sections, key: value})

    def with_units(self, units: str) -> "Project":
        return Project(units, self.sections)


def default_project(units: str, user_defaults: Mapping[str, Any] | None = None) -> Project:
    """RF-5: every registered section with its default values, and the settings the user made the
    default (RF-26), when there are some and they are still valid.

    ``units`` is the default system the API gives (OGR-CoreBlock 012). ``user_defaults`` is what
    «Make current settings the default» stored: ``{"units": key, "settings": written settings}``.
    A stored value this version does not accept is ignored, not trusted (as ``ogr_ui`` does with
    its preferences)."""

    sections = {key: section.default() for key, section in SECTIONS.items()}
    if user_defaults:
        stored_units = user_defaults.get("units")
        if isinstance(stored_units, str):
            units = stored_units
        for key, data in user_defaults.items():
            if key == "settings" and isinstance(data, Mapping) and isinstance(data.get("analyses"), Mapping):
                # spec 012: defaults stored before an analysis was registered get its box as it starts
                from ogr_infrablock.core.project.compute import ANALYSES, boxed_analyses

                boxed = boxed_analyses()
                data = {**data, "analyses": {**{k: ANALYSES[k].default_on for k in boxed},
                                             **{k: v for k, v in data["analyses"].items() if k in boxed}}}
            if key in SECTIONS and key != "units":
                try:
                    sections[key] = SECTIONS[key].read(data, f"defaults.{key}")
                except FieldError:
                    pass
    return Project(units, sections)


def user_defaults_of(project: Project, keys: tuple[str, ...] = ("settings",)) -> dict:
    """What «Make current settings the default» stores: the units and the written settings
    (RF-26). The data of the model (section, axis, joints…) are not settings and never stored."""

    return {"units": project.units, **{key: SECTIONS[key].write(project.section(key)) for key in keys}}
