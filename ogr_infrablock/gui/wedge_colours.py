# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The colour of each wedge (spec 005, RF-24 and decision 21): one per number, the same in every view, the list and
the report, and none of them a colour of a joint: the joints have the palette of Okabe and Ito (2008) that OGR-CoreBlock
gives (``colours.BLOCK_PALETTE``), and until R01-10 the wedges 1 to 8 had the same, so that orange was J1 and wedge [1].

The ten are taken from published palettes — Tol (2021, «Colour Schemes», SRON/EPS/TN/09-002: bright, light and muted)
and ColorBrewer (Harrower and Brewer 2003: Dark2 and Paired) — as those that differ most from the eight of the joints
and from each other by the colour difference CIEDE2000 (Sharma, Wu and Dalal 2005): 13 or more, where the wedges [3] and
[10] had 9.6 before; no grey (a cut face, a wedge a filter excludes) and none near the colour of a mode of failure of
a bolt. Wedges of opposite codes (n and 9 − n), the two of the ends and the consecutive ones differ by 30 or more. With
a deficiency of colour vision eighteen colours cannot all be told apart: a wedge is never told by its colour alone, its
number goes with it (B4)."""

from __future__ import annotations

from ogr_ui.themes import theme_color

#: wedge n takes WEDGE_COLOURS[n − 1]
WEDGE_COLOURS: tuple[str, ...] = ("#ffaabb", "#aa4499", "#ee8866", "#e7298a", "#999933", "#882255", "#cab2d6",
                                  "#117733", "#6a3d9a", "#ee6677")


def wedge_colour(number: int) -> str:
    """The colour of wedge ``number`` (1 to 10), «#rrggbb»."""

    return WEDGE_COLOURS[(int(number) - 1) % len(WEDGE_COLOURS)]


#: spec 001, decision 59 (R01-28, RF-3): the least contrast a colour given as a datum is drawn with, against the
#: canvas (WCAG 2.1, 1.4.11, the graphical objects)
LEAST_CONTRAST = 3.0


def _channel(value: float) -> float:
    return value / 12.92 if value <= 0.03928 else ((value + 0.055) / 1.055) ** 2.4


def luminance(colour: str) -> float:
    """The relative luminance of «#rrggbb» (WCAG 2.1, «relative luminance»)."""

    r, g, b = (int(colour[i:i + 2], 16) / 255.0 for i in (1, 3, 5))
    return 0.2126 * _channel(r) + 0.7152 * _channel(g) + 0.0722 * _channel(b)


def contrast(a: str, b: str) -> float:
    """The contrast ratio of two colours (WCAG 2.1, «contrast ratio»): (L1 + 0.05) / (L2 + 0.05)."""

    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def _mixed(colour: str, target: tuple[int, int, int], t: float) -> str:
    rgb = [int(colour[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(c + (g - c) * t):02x}" for c, g in zip(rgb, target))


def shown_colour(colour: str, theme: str | None = None) -> str:
    """Spec 001, decision 59 (R01-28, RF-3): the colour a datum of colour (a bolt or shotcrete property, the bars of
    the probability view) is drawn with on the canvas of ``theme`` (the active one by default): itself when it has
    3:1 against the canvas, else the same hue mixed with white (dark canvas) or black (light canvas) just enough to
    have it. The datum never changes: the bolt blue of the projects (``#1f4fd8``) has 2.49 on the dark canvas and is
    drawn ``#3460dc`` there; on the light one it is drawn as it is."""

    background = theme_color("canvas_bg", theme)
    if contrast(colour, background) >= LEAST_CONTRAST:
        return colour.lower()
    target = (255, 255, 255) if luminance(background) < 0.18 else (0, 0, 0)
    low, high = 0.0, 1.0
    for _ in range(24):  # bisection on the share of the mix: the contrast grows with it
        middle = (low + high) / 2.0
        if contrast(_mixed(colour, target, middle), background) >= LEAST_CONTRAST:
            high = middle
        else:
            low = middle
    return _mixed(colour, target, high)
