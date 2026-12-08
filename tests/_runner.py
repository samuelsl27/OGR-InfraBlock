# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Test runner of OGR InfraBlock: the runner of ``ogr_coreblock.testing``, pointed at this
repository (spec 001, RF-1; plan 001, «Runner común sin copia»).

The runner is OGR-CoreBlock's (C-001), the same for the three Block repositories: in parallel by
default, in series every 100 commits, timing tests at the end and on their own, windows destroyed
between tests, modal dialogs failing, the user's settings never touched. This file only says what
this repository is. Every run opens with ``tree:`` and ``shared:``, and is refused (exit code 2) if
it would measure another tree or a core that is not the pinned version. No pytest (AGENTS.md).

    python tests/_runner.py              # serial or parallel, as due
    python tests/_runner.py --serial     # one process, one test after another
    python tests/_runner.py --parallel   # parallel even if a serial run is due
    python tests/_runner.py -j 8         # parallel with 8 processes
    python tests/_runner.py --dev-core   # against a tree of the core being changed (PYTHONPATH)
"""

from __future__ import annotations

import sys
from pathlib import Path

_TESTS = Path(__file__).resolve().parent
_ROOT = _TESTS.parent
# This tree first, before any installed copy can answer for it: the suite measures the tree it is
# run from.
sys.path.insert(0, str(_ROOT))

try:
    from ogr_coreblock.testing import runner
except ImportError as error:  # no core, or one older than ogr_coreblock.testing
    runner = None
    _MISSING = f"{error.__class__.__name__}: {error}"

#: how to go on when there is no core to run with
HOW = ("Install the core this repository pins:\n"
       "  python -m pip install -e \".[mcp]\"\n"
       "or, to try a tree of the core being changed, run against it:\n"
       "  PYTHONPATH=../../CoreBlock/OGR-CoreBlock python tests/_runner.py --dev-core\n"
       "(PowerShell: $env:PYTHONPATH='..\\..\\CoreBlock\\OGR-CoreBlock'; "
       ".venv\\Scripts\\python tests\\_runner.py --dev-core)")
#: the exit code of a run refused before any test, the same as the common runner's
REFUSED = 2

#: what this repository says of itself (C-001, RF-33): its package, the core it pins and the name
#: of its records (``ogr-infrablock-serial-run.json`` in its git folder)
CONFIG = {} if runner is None else {
    "own": ("ogr_infrablock",),
    "shared": ("ogr_coreblock",),
    "pinned": {"ogr_coreblock": runner.pinned_from_pyproject(_ROOT / "pyproject.toml", "ogr-coreblock")},
    "label": "ogr-infrablock",
}


def main(argv: list[str] | None = None) -> int:
    if runner is None:
        print("OGR InfraBlock's tests need the runner of OGR-CoreBlock (ogr_coreblock.testing), which "
              f"cannot be imported ({_MISSING}).\n" + HOW, file=sys.stderr)
        return REFUSED
    return runner.cli(_TESTS, argv, **CONFIG)


if __name__ == "__main__":
    raise SystemExit(main())
