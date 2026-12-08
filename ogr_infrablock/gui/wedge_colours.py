# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The colour of each wedge (spec 005, RF-24; plan, «Colores»): one per number, the same in every view, the list
and the report. Wedges 1 to 8 take the palette of Okabe and Ito (2008) that OGR-CoreBlock gives its blocks
(``ui.colours.BLOCK_PALETTE``), 9 and 10 two more colours distinguishable by colour-blind readers from Tol
(2021, «Colour Schemes», SRON/EPS/TN/09-002, the muted scheme). A wedge is never told by its colour alone: its
number goes with it (B4)."""

from __future__ import annotations

from ogr_coreblock.ui.colours import BLOCK_PALETTE

#: wedge n takes WEDGE_COLOURS[n − 1]
WEDGE_COLOURS: tuple[str, ...] = tuple(BLOCK_PALETTE[:8]) + ("#882255", "#44aa99")


def wedge_colour(number: int) -> str:
    """The colour of wedge ``number`` (1 to 10), «#rrggbb»."""

    return WEDGE_COLOURS[(int(number) - 1) % len(WEDGE_COLOURS)]
