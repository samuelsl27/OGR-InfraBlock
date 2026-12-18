# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The analysis «probabilistic» of the project (spec 012, RF-1, RF-9; plan, «Un análisis registrado más»): registered
in the host of the calculation, unticked by default (the deterministic analysis is the default type: its box is the
«Analysis type» of «Project Settings»), long (it runs in the background with Cancel) and stamped with its own
fingerprint: that of the model, every joint and joint property with their distributions (all of them count when every
combination is computed) and the part ``probabilistic`` (decision 33). Its result is the engine's
(``core.probabilistic.engine``), JSON in internal units, kept with the project with its samples."""

from __future__ import annotations

from ogr_infrablock.core.project.compute import Analysis, register
from ogr_infrablock.core.project.fingerprint import _digest, model_fingerprint
from ogr_infrablock.core.project.sections import SECTIONS

KEY = "probabilistic"
#: decision 46 (the change of 2026-12-18): the rule that places the scaled wedges on the segments with «location
#: dependent scaling»; a result computed with another rule is out of date (2: the least favourable of the positions,
#: point 14)
PLACEMENT = 2


def fingerprint(project) -> str:
    """Decision 33: what the probabilistic result depends on besides the model's fingerprint; with «location dependent
    scaling», the rule that places the scaled wedges (decision 46)."""

    parts = {key: SECTIONS[key].write(project.section(key)) for key in ("joints", "probabilistic") if key in SECTIONS}
    if project.section("probabilistic").location_scaling:
        parts["placement"] = PLACEMENT
    return _digest({"model": model_fingerprint(project), **parts})


def _compute(project, cancelled, progress) -> dict:
    from ogr_infrablock.core.probabilistic.engine import run

    return run(project, cancelled, progress)


#: «Probabilistic» is a text of the interface (the window translates it)
PROBABILISTIC_ANALYSIS = Analysis(KEY, "Probabilistic", _compute, may_be_long=True, default_on=False,
                                  fingerprint=fingerprint)
register(PROBABILISTIC_ANALYSIS)
