# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What several test files share that is not about the window (spec 001).

The checks of rule 9 and of the licence header are OGR-CoreBlock's, imported from
``ogr_coreblock.testing`` where they are used (RF-2, RF-3; plan 001, «Runner común sin copia»).
"""

from __future__ import annotations

from pathlib import Path

#: the root of this repository
ROOT = Path(__file__).resolve().parent.parent
