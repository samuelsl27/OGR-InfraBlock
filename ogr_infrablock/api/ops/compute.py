# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Compute what is out of date (spec 001, RF-19 to RF-22, RF-35)."""

from __future__ import annotations

from ogr_infrablock.api.ops.project import project_summary
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.core.project.compute import Cancelled, Progress, compute as compute_results


def compute(workspace: Workspace, project_id: str, everything: bool = False, analyses: list[str] | None = None,
            cancelled: Cancelled | None = None, progress: Progress | None = None, workers: int | None = None) -> dict:
    """The active analyses whose results are out of date, or all of them with ``everything``; only
    those of ``analyses`` when it is given (the window computes the long ones apart, RF-22).

    ``cancelled`` and ``progress`` are for the window's background task (RF-22): a cancelled run
    raises ``CalculationCancelled`` and stores nothing, so the previous results stay, out of date. Spec 012: ``workers``,
    the processes of the probabilistic analysis (1: in this one; None: as it decides, decision 16)."""

    document = workspace.get(project_id)
    keys = None if everything else document.out_of_date()
    if analyses is not None:
        keys = tuple(k for k in (keys if keys is not None else tuple(analyses)) if k in analyses)
    if keys != ():
        from ogr_infrablock.core.probabilistic.engine import workers_for

        with workers_for(workers):
            document.store(compute_results(document.project, keys=keys, cancelled=cancelled or (lambda: False),
                                           progress=progress))
    return project_summary(workspace, project_id)
