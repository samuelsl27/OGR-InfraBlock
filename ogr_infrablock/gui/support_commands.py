# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The commands of the support designers (spec 009, RF-5, RF-11 to RF-13, RF-15, RF-17, RF-18, RF-28; plan,
«Órdenes de sostenimiento»), on the commands of the section of spec 002 (``section_commands.Command``).

- :class:`PickStretch`: the drilling point of a radial pattern (when it has one), then the start and the end of a
  stretch on the contour; while the end is chosen, the pattern, layer or pressure is drawn anticlockwise with its
  number of bolts, and the letter «r» turns it round (decision 10).
- :class:`PickPoint`: a point on the contour (a spot bolt) or inside the section (an end pattern, an end spot bolt).
- :class:`PickItems`: a click chooses the item under it; to edit, the first one opens its dialog; to delete, each
  click adds or takes one and Enter deletes them in one step.

A point clicked or typed off the contour is taken at its nearest point on it (RF-5). The commands never edit the
project: what they pick goes to a function of the window, which goes through the API.
"""

from __future__ import annotations

from typing import Callable

from ogr_ui.i18n import tr

from ogr_infrablock.core.support import layout
from ogr_infrablock.gui.section_commands import Command, prompt_text

#: spec 009: the letter of «Reverse Direction» and what it is called in the prompts
REVERSE = "r"


class PickStretch(Command):
    """RF-5, RF-11, RF-17, RF-18: a stretch of the contour from a start to an end, anticlockwise; ``what`` is
    «patterns», «shotcrete_layers» or «pressures»; ``item`` the item being made (its fields), for the preview;
    ``done(start, end, drilling)`` takes the points."""

    def __init__(self, window, what: str, item, done: Callable, drilling: bool = False) -> None:
        super().__init__(window)
        self.what = what
        self.item = item
        self.done = done
        self.drilling = None if drilling else False
        self.start: tuple[float, float] | None = None
        self.hover: tuple[float, float] | None = None
        self.reversed = False

    def contour(self) -> layout.Contour:
        return layout.Contour(self.window.document.project.section("section").vertices)

    def prompt(self) -> str:
        if self.drilling is None:
            return prompt_text(tr("Enter the drilling point"), ())
        if self.start is None:
            return prompt_text(tr("Enter the start point on the boundary"), ())
        text = tr("Enter the end point on the boundary (anticlockwise)")
        count = self.count()
        if count is not None:
            text += " — " + tr("{count} bolts").format(count=count)
        return prompt_text(text, self.letters())

    def letters(self) -> tuple[str, ...]:
        return (REVERSE,) if self.start is not None else ()

    def point(self, x: float, y: float) -> None:
        if self.drilling is None:
            self.drilling = (x, y)
        elif self.start is None:
            self.start = self.contour().nearest((x, y))
        else:
            end = self.contour().nearest((x, y))
            start, end = (end, self.start) if self.reversed else (self.start, end)
            self.window.end_command()
            self.done(start, end, self.drilling or None)
            return
        self.changed()

    def option(self, letter: str) -> None:
        if letter == REVERSE and self.start is not None:
            self.reversed = not self.reversed
            self.changed()

    def moved(self, x: float, y: float) -> None:
        if self.start is not None:
            self.hover = self.contour().nearest((x, y))
            self.changed()

    def stretch(self):
        if self.start is None or self.hover is None:
            return None
        start, end = (self.hover, self.start) if self.reversed else (self.start, self.hover)
        return start, end

    def count(self) -> int | None:
        stretch = self.stretch()
        if stretch is None or self.what != "patterns":
            return None
        return len(self._positions(*stretch))

    def _positions(self, start, end):
        from dataclasses import replace

        from ogr_infrablock.core.support.model import Orientation

        orientation = self.item.orientation
        if self.drilling:
            orientation = replace(orientation, point=tuple(self.drilling))
        pattern = replace(self.item, start=tuple(start), end=tuple(end), orientation=orientation
                          if isinstance(orientation, Orientation) else self.item.orientation)
        return layout.pattern_positions(self.contour(), pattern)

    def support_preview(self) -> dict | None:
        """RF-11: what the view draws while the end is chosen."""

        stretch = self.stretch()
        if stretch is None:
            return {"points": [self.start]} if self.start is not None else None
        contour = self.contour()
        if self.what == "patterns":
            bolts = [(p.xy, (p.xy[0] + self.item.length * p.direction[0], p.xy[1] + self.item.length * p.direction[1]))
                     for p in self._positions(*stretch)]
            return {"bolts": bolts}
        return {"path": contour.path(*contour.span(*stretch))}


class PickPoint(Command):
    """RF-12, RF-13, RF-15: one point; ``where`` is «contour» (taken at its nearest point of the contour) or «inside»
    (any point of the section); ``done(point)`` takes it."""

    def __init__(self, window, where: str, done: Callable, text: str) -> None:
        super().__init__(window)
        self.where = where
        self.done = done
        self.text = text

    def prompt(self) -> str:
        return prompt_text(self.text, ())

    def point(self, x: float, y: float) -> None:
        section = self.window.document.project.section("section")
        if self.where == "contour":
            point = layout.Contour(section.vertices).nearest((x, y))
        else:
            if not layout.inside_section(section.vertices, [(x, y)], 1e-9)[0]:
                self.window.statusBar().showMessage(tr("The point must be inside the section"), 5000)
                return
            point = (x, y)
        self.window.end_command()
        self.done(point)


class PickItems(Command):
    """RF-28: choose items of the support by clicking on them; ``mode`` «edit» (the first one) or «delete» (several,
    then Enter)."""

    def __init__(self, window, mode: str) -> None:
        super().__init__(window)
        self.mode = mode
        self.chosen: list[tuple[str, int]] = []

    def prompt(self) -> str:
        if self.mode == "edit":
            return prompt_text(tr("Click the support to edit"), ())
        return prompt_text(tr("Click the support to delete ({count} chosen)").format(count=len(self.chosen)), (),
                           enter=tr("delete"))

    def can_finish(self) -> bool:
        return self.mode == "delete" and bool(self.chosen)

    def point(self, x: float, y: float) -> None:
        found = self.window.support_item_at(x, y)
        if found is None:
            self.window.statusBar().showMessage(tr("There is no support there"), 5000)
            return
        if self.mode == "edit":
            self.window.end_command()
            self.window.edit_support_item(*found)
            return
        if found in self.chosen:
            self.chosen.remove(found)
        else:
            self.chosen.append(found)
        self.changed()

    def finish(self) -> None:
        if self.can_finish():
            chosen = list(self.chosen)
            self.window.end_command()
            self.window.delete_support_items(chosen)

    def selection(self) -> set:
        return set(self.chosen)
