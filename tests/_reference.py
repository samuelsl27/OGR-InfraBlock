# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""External data the tests contrast with (rule 1): numbers transcribed from the reference program's
examples, which are private and never published (``../Referencias/``; rule 9: not named).

The section of its quick-start tutorial (spec 002, non-functional requirement; spec 005 uses it for
its table of wedges): 17 vertices in metres, as its example file stores them — a box with a stepped
floor and an arched roof of 12 segments, anticlockwise from (264.5, 303), x from 264.5 to 277.5 and y
from 303 to 320 (its capture 052)."""

from __future__ import annotations

from pathlib import Path

QUICK_START_SECTION: tuple[tuple[float, float], ...] = (
    (264.5, 303.0),
    (273.0, 303.0),
    (273.0, 306.0),
    (277.5, 306.0),
    (277.5, 317.0),
    (276.636607108267, 317.876177967748),
    (275.65631536735, 318.619254827403),
    (274.579455265819, 319.213819742608),
    (273.428360044962, 319.647541899274),
    (272.226902524728, 319.911426237073),
    (271.0, 320.0),
    (269.773097475272, 319.911426237073),
    (268.571639955038, 319.647541899274),
    (267.420544734181, 319.213819742608),
    (266.34368463265, 318.619254827403),
    (265.363392891733, 317.876177967748),
    (264.5, 317.0),
)


def private_examples(pattern: str) -> list[Path]:
    """The files of the reference program's installed examples that match ``pattern``, when the
    private references are next to the repository; an empty list elsewhere (the continuous
    integration), and the test that needs them is skipped saying why."""

    root = Path(__file__).resolve().parent.parent.parent / "Referencias" / "Ejemplos"
    return sorted(root.glob(f"*/*/tutorials/{pattern}")) if root.is_dir() else []
