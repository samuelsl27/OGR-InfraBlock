# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The host of the calculation (spec 001, RF-12, RF-19, RF-21, RF-22, RF-27).

Each analysis (perimeter and end wedges: spec 005, the field stress of spec 008 included in it; probabilistic:
012; tunnel orientation: 013) registers itself here with its key, its name, whether it may take long and its ``compute``. The engine computes the active
ones, keeps the error of each apart, and stamps every result with the fingerprint of the model and
the versions of the program and of OGR-CoreBlock that made it. A result whose stamp differs from the
model in use, or from the versions in use, is out of date (decision of the owner of 2026-12-06).

Spec 001 registers no analysis: its tests register their own. Spec 005 registers «wedges», spec 012 «probabilistic»
and spec 013 «orientation», on demand (imported at the end of this module, so that every user of the host has them).
"""

from __future__ import annotations

import contextvars
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any, Callable, Mapping

import ogr_coreblock

import ogr_infrablock
from ogr_infrablock.core.messages import Said, Term, say
from ogr_infrablock.core.project.fingerprint import model_fingerprint
from ogr_infrablock.core.project.model import Project

Cancelled = Callable[[], bool]
Progress = Callable[[int, int], None]


class CalculationCancelled(Exception):
    """Raised by an analysis that sees ``cancelled()`` become true (RF-22)."""


#: spec 012, decision 45: who hears what a calculation says while it runs (a message, or None: nothing to say now)
Notice = Callable[[Said | None], None]
_NOTICE: contextvars.ContextVar = contextvars.ContextVar("calculation_notice", default=None)


@contextmanager
def notices_to(listener: Notice | None):
    """The calculations run inside tell ``listener`` what they say while they run (spec 012, decision 45: the window
    writes it in its progress dialog). The listener is called on the thread of the calculation."""

    token = _NOTICE.set(listener)
    try:
        yield
    finally:
        _NOTICE.reset(token)


def notice(said: Said | None) -> None:
    """Tell the listener of :func:`notices_to`, if there is one, ``said`` (None: nothing to say any more)."""

    listener = _NOTICE.get()
    if listener is not None:
        listener(said)


@dataclass(frozen=True)
class Analysis:
    """``name`` is English and a text of the interface (it is translated as a :class:`Term`).
    ``compute(project, cancelled, progress)`` returns a JSON-able dict, in internal units.

    Spec 012 (decisions 2 and 33): ``default_on``, whether its box of the settings is ticked in a new project;
    ``fingerprint(project)``, the fingerprint its results are stamped with when it reads more than the model's
    (None: the model's).

    Spec 013 (decision 16): ``on_demand``, a tool the user runs (the sweep of orientations): it has no box in the
    settings, «Compute» never takes it and it is computed only when a caller names it; its result is kept with its
    state as any other."""

    key: str
    name: str
    compute: Callable[[Project, Cancelled, Progress | None], dict]
    may_be_long: bool = False
    default_on: bool = True
    fingerprint: Callable[[Project], str] | None = None
    on_demand: bool = False


#: key → analysis, in the order of the work flow
ANALYSES: dict[str, Analysis] = {}


def register(analysis: Analysis) -> None:
    ANALYSES[analysis.key] = analysis


def unregister(key: str) -> None:
    ANALYSES.pop(key, None)


def boxed_analyses() -> tuple[str, ...]:
    """The analyses with a box in the settings: every registered one but those on demand (spec 013, decision 16)."""

    return tuple(key for key, analysis in ANALYSES.items() if not analysis.on_demand)


def result_fingerprint(key: str, project: Project) -> str:
    """The fingerprint the result of analysis ``key`` is stamped with: its own, or the model's (spec 012,
    decision 33)."""

    analysis = ANALYSES.get(key)
    if analysis is not None and analysis.fingerprint is not None:
        return analysis.fingerprint(project)
    return model_fingerprint(project)


def versions() -> tuple[str, str]:
    """(program, OGR-CoreBlock) in use."""

    return ogr_infrablock.__version__, ogr_coreblock.__version__


@dataclass(frozen=True)
class Result:
    """What an analysis gave for one model: ``data`` or ``error``, and its stamp."""

    model_fingerprint: str
    program: str
    ogr_coreblock: str
    data: Mapping[str, Any] | None = None
    error: Said | None = None

    def is_current(self, project: Project, key: str | None = None) -> bool:
        """Whether it belongs to ``project`` and the versions in use; ``key``, the analysis it is of, when that one has
        a fingerprint of its own (spec 012, decision 33)."""

        fingerprint = model_fingerprint(project) if key is None else result_fingerprint(key, project)
        return self.model_fingerprint == fingerprint and (self.program, self.ogr_coreblock) == versions()


def active_analyses(project: Project) -> tuple[str, ...]:
    """The registered analyses the settings leave active (RF-27)."""

    settings = project.section("settings")
    return tuple(key for key in ANALYSES if not ANALYSES[key].on_demand and settings.analyses.get(key, False))


def compute(project: Project, keys: tuple[str, ...] | None = None, cancelled: Cancelled = lambda: False,
            progress: Progress | None = None) -> dict[str, Result]:
    """The results of the active analyses (or of ``keys``, active ones only).

    An analysis that raises is reported in its own result (RF-21) and the others go on. A
    cancelled one stops the whole run with :class:`CalculationCancelled`: the caller keeps its
    previous results, now out of date (RF-22)."""

    program, core = versions()
    chosen = [k for k in active_analyses(project) if keys is None or k in keys]
    # spec 013, decision 16: an analysis on demand, only when it is named
    chosen += [k for k in keys or () if k in ANALYSES and ANALYSES[k].on_demand and k not in chosen]
    results = {}
    for key in chosen:
        analysis = ANALYSES[key]
        fingerprint = result_fingerprint(key, project)
        if cancelled():
            raise CalculationCancelled()
        try:
            data = analysis.compute(project, cancelled, progress)
        except CalculationCancelled:
            raise
        except Exception as exc:  # noqa: BLE001  (RF-21: one failing analysis does not stop the others)
            results[key] = Result(fingerprint, program, core,
                                  error=say("compute.failed", analysis=Term(analysis.name), reason=str(exc) or
                                            type(exc).__name__))
        else:
            results[key] = Result(fingerprint, program, core, data=data)
    return results


# spec 005: the perimeter and end wedges (it imports this module: it comes once everything above is defined); spec 012:
# the probabilistic analysis, after it
from ogr_infrablock.core.wedges import analysis as _wedges  # noqa: E402,F401
from ogr_infrablock.core.probabilistic import analysis as _probabilistic  # noqa: E402,F401
# spec 013: the sweep of orientations, on demand
from ogr_infrablock.core.orientation import analysis as _orientation  # noqa: E402,F401
