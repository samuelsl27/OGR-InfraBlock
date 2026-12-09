# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The drawing commands of the section (spec 002, RF-3 to RF-9, RF-12 to RF-14; plan, «Órdenes de
dibujo como máquinas de estados»).

A command takes points (a click in the view, already snapped, or a point typed in the X,Y entry of
OGR-GUI: absolute, ``@dx, dy`` or ``@d<angle`` from its :meth:`Command.reference`), option letters
(the shortcuts of the menu «Geometry», or a letter typed in the X,Y entry and Enter), Enter
(:meth:`Command.finish`) and Escape (:meth:`Command.cancel`). It neither paints nor reads the mouse:
the window shows its :meth:`Command.prompt` and its :meth:`Command.preview`, and asks it which letters
it takes now (:meth:`Command.letters`), to enable their actions. It edits the project only through
the window, which goes through the API.

The option letters are the same in every language (spec 002, non-functional requirements); the words
of the prompt are translated.
"""

from __future__ import annotations

import math

from ogr_ui.i18n import tr

Point = tuple[float, float]

#: the word each option letter stands for, in the prompts (English keys of ``tr()``)
LETTER_WORDS = {"u": "undo", "c": "close", "t": "table", "i": "circle", "a": "arc",
                # spec 009, decision 10: a stretch of the contour being picked turned round
                "r": "reverse"}


def prompt_text(text: str, letters, enter: bool | str = False) -> str:
    """«Enter a vertex [u=undo, c=close, Esc=cancel]»: ``text`` already translated; ``enter``: Enter
    finishes the command (True: «done») or what it does (a translated word)."""

    options = [f"{letter}={tr(LETTER_WORDS[letter])}" for letter in letters]
    if enter:
        options.append(tr("Enter") + "=" + (enter if isinstance(enter, str) else tr("done")))
    return f"{text} [{', '.join(options + ['Esc=' + tr('cancel')])}]"


class Command:
    """What every drawing command answers; the defaults are those of a command that takes nothing."""

    def __init__(self, window) -> None:
        self.window = window

    def prompt(self) -> str:
        return ""

    def letters(self) -> tuple[str, ...]:
        """The option letters it takes now."""

        return ()

    def reference(self) -> Point | None:
        """The point ``@dx, dy`` and ``@d<angle`` are measured from, and ORTHO locks to."""

        return None

    def preview(self) -> list[Point]:
        """The open polyline the view draws for it."""

        return []

    def rubber(self) -> bool:
        """Whether the view draws a line from the last point of the preview to the cursor."""

        return False

    def picks_windows(self) -> bool:
        """Whether a drag in the view draws a window to choose vertices."""

        return False

    def point(self, x: float, y: float) -> None:
        pass

    def window_rect(self, x0: float, y0: float, x1: float, y1: float) -> None:
        pass

    def option(self, letter: str) -> None:
        pass

    def finish(self) -> None:
        """Enter."""

    def can_finish(self) -> bool:
        """Whether Enter (and «Finish Command») means something now."""

        return False

    def cancel(self) -> None:
        """Escape: the command ends; what it already put in the project stays (Ctrl+Z takes it)."""

        self.window.end_command()

    def changed(self) -> None:
        """Tell the window that what it shows of the command has changed."""

        self.window.command_changed()


# ------------------------------------------------------------ «Add Opening Section» (RF-3 to RF-9)


class DrawSection(Command):
    """The vertices of a new section, one at a time; closed, it replaces the section of the project
    (RF-11)."""

    def __init__(self, window) -> None:
        super().__init__(window)
        self.points: list[Point] = []
        #: a circle or an arc being given: its kind, the options of its dialog and its points so far
        self.stage: str | None = None
        self.options: dict = {}
        self.given: list[Point] = []

    def prompt(self) -> str:
        if self.stage == "circle":
            text = tr("Enter the centre of the circle") if not self.given else tr("Enter a point on the circle")
            return prompt_text(text, ())
        if self.stage == "arc":
            method = self.options["method"]
            if method == "three_points":
                text = tr("Enter a point the arc goes through") if not self.given else tr("Enter the end of the arc")
            elif method == "centre_angle":
                text = tr("Enter the centre of the arc")
            else:
                text = tr("Enter the end of the arc")
            return prompt_text(text, ())
        return prompt_text(tr("Enter a vertex"), self.letters())

    def letters(self) -> tuple[str, ...]:
        if self.stage is not None:
            return ()
        letters = []
        if self.points:
            letters.append("u")
        if len(self.points) >= 3:
            letters.append("c")
        letters.append("t")
        if not self.points:
            letters.append("i")  # a circle is the whole section (RF-8)
        else:
            letters.append("a")  # an arc starts at the last vertex (RF-9)
        return tuple(letters)

    def reference(self) -> Point | None:
        if self.given:
            return self.given[-1]
        return self.points[-1] if self.points else None

    def preview(self) -> list[Point]:
        return list(self.points) + list(self.given)

    def rubber(self) -> bool:
        return bool(self.points or self.given)

    def point(self, x: float, y: float) -> None:
        self.window.mark_crossings(())  # the mark of a refused section lasts until the next change
        if self.stage == "circle":
            self._circle_point((float(x), float(y)))
            return
        if self.stage == "arc":
            self._arc_point((float(x), float(y)))
            return
        if len(self.points) >= 3:
            fx, fy = self.points[0]
            if math.hypot(x - fx, y - fy) <= self.window.view.pick_tolerance():
                self.close()  # RF-5: a click on the first vertex
                return
        self.points.append((float(x), float(y)))
        self.changed()

    def option(self, letter: str) -> None:
        self.window.mark_crossings(())
        if letter == "u" and self.points:
            self.points.pop()
            self.changed()
        elif letter == "c" and len(self.points) >= 3:
            self.close()
        elif letter == "t":
            self.window.open_table(self)  # RF-6
        elif letter == "i" and not self.points:
            self.window.open_circle(self)  # RF-8
        elif letter == "a" and self.points:
            self.window.open_arc(self)  # RF-9

    # ---- an arc (RF-9)

    def take_arc(self, options: dict) -> None:
        """The arc dialog accepted: its points come next, from the last vertex."""

        self.stage, self.options, self.given = "arc", dict(options), []
        self.changed()

    def _arc_point(self, point: Point) -> None:
        from ogr_infrablock.core.messages import ProjectError
        from ogr_infrablock.core.section import templates

        self.given.append(point)
        method = self.options["method"]
        if method == "three_points" and len(self.given) < 2:
            self.changed()
            return
        conversion = {k: self.options[k] for k in ("segments", "length") if k in self.options}
        start = self.points[-1]
        try:
            if method == "three_points":
                arc = templates.arc_three_points(start, self.given[0], self.given[1], **conversion)
            elif method == "centre_angle":
                arc = templates.arc_centre_angle(start, self.given[0], self.options["angle"], **conversion)
            else:
                arc = templates.arc_end_radius(start, self.given[0], self.options["radius"], **conversion)
        except ProjectError as error:
            self.window.tell(error.said)
            arc = []
        self.points += arc
        self.stage, self.given = None, []
        self.changed()

    # ---- a circle (RF-8)

    def take_circle(self, options: dict) -> None:
        """The circle dialog accepted: its centre comes next, then a point on it unless the radius was
        given."""

        self.stage, self.options, self.given = "circle", dict(options), []
        self.changed()

    def _circle_point(self, point: Point) -> None:
        from ogr_infrablock.core.section.templates import circle, circle_segments

        self.given.append(point)
        if self.options["method"] == "centre_point" and len(self.given) < 2:
            self.changed()
            return
        centre = self.given[0]
        radius = self.options.get("radius") or math.hypot(point[0] - centre[0], point[1] - centre[1])
        if radius <= 0.0:
            self.given.pop()
            self.changed()
            return
        conversion = {k: self.options[k] for k in ("segments", "length") if k in self.options}
        n, note = circle_segments(radius, **conversion)
        if self.window.put_section(circle(centre, radius, n), notes=[note] if note else []):
            self.window.end_command()
        else:
            self.stage, self.given = None, []
            self.changed()

    def take_table(self, points: list[Point]) -> None:
        """RF-7: the vertices of the table accepted; when its first is its last, the section closes."""

        from ogr_infrablock.core.section.geometry import diagonal

        points = [(float(x), float(y)) for x, y in points]
        closes = len(points) >= 2 and math.hypot(points[0][0] - points[-1][0], points[0][1] - points[-1][1])             <= 1e-9 * diagonal(points)
        self.points = points[:-1] if closes else points
        if closes:
            self.close()
        else:
            self.changed()

    def close(self) -> None:
        """RF-5: the section without repeating the first vertex; refused, the drawing stays open with
        the reason said and the crossings marked (RF-18, RF-19)."""

        if self.window.put_section(self.points):
            self.window.end_command()
        else:
            self.changed()


# ------------------------------------------------------------ «Add Vertices» (RF-12)


class AddVertices(Command):
    """Each point given is projected on the nearest segment and put there as a vertex, one step each,
    until Enter."""

    def prompt(self) -> str:
        return prompt_text(tr("Enter a point near the section to add a vertex there"), (), enter=True)

    def can_finish(self) -> bool:
        return True

    def point(self, x: float, y: float) -> None:
        if self.window.run("section_add_vertex", x=float(x), y=float(y), compute=False) is not None:
            self.window.changed()

    def finish(self) -> None:
        self.window.end_command()


# ------------------------------------------------------------ choosing vertices (RF-13, RF-14)


class PickVertices(Command):
    """Vertices chosen one at a time with a click (a second click lets it go) or by a window drawn
    with the mouse; Enter ends the choice."""

    def __init__(self, window) -> None:
        super().__init__(window)
        #: the vertices chosen, as indices (from 0) of the section of the project
        self.selected: set[int] = set()

    def vertices(self) -> tuple[Point, ...]:
        section = self.window.document.project.section("section")
        return () if section is None else section.vertices

    def picks_windows(self) -> bool:
        return True

    def can_finish(self) -> bool:
        return True

    def prompt(self) -> str:
        return prompt_text(tr("Choose vertices with a click or a window"), (), enter=True)

    def point(self, x: float, y: float) -> None:
        vertices = self.vertices()
        if not vertices:
            return
        nearest = min(range(len(vertices)), key=lambda i: math.hypot(vertices[i][0] - x, vertices[i][1] - y))
        vx, vy = vertices[nearest]
        if math.hypot(vx - x, vy - y) <= self.window.view.pick_tolerance():
            self.selected ^= {nearest}
            self.changed()

    def window_rect(self, x0: float, y0: float, x1: float, y1: float) -> None:
        low_x, high_x, low_y, high_y = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1)
        self.selected |= {i for i, (x, y) in enumerate(self.vertices())
                          if low_x <= x <= high_x and low_y <= y <= high_y}
        self.changed()

    def numbers(self) -> list[int]:
        """The vertices chosen as the API numbers them (from 1, RF-22)."""

        return sorted(i + 1 for i in self.selected)

    def finish(self) -> None:
        if not self.selected:
            self.window.statusBar().showMessage(tr("Choose at least one vertex"), 10000)
            return
        self.chosen()

    def chosen(self) -> None:
        """What follows the choice."""


class MoveVertices(PickVertices):
    """RF-13: the vertices chosen move by a base point and a second point: by two points, by a typed
    displacement ``@dx, dy`` or distance and angle ``@d<a`` from the base, or, with one vertex chosen,
    to a point (the base is the vertex itself: Enter). One step."""

    def __init__(self, window) -> None:
        super().__init__(window)
        self.stage = "choose"
        self.base: Point | None = None

    def prompt(self) -> str:
        if self.stage == "base":
            return prompt_text(tr("Enter the base point"), (), enter=tr("the vertex") if len(self.selected) == 1 else False)
        if self.stage == "second":
            return prompt_text(tr("Enter the second point"), ())
        return super().prompt()

    def picks_windows(self) -> bool:
        return self.stage == "choose"

    def can_finish(self) -> bool:
        return self.stage == "choose" or (self.stage == "base" and len(self.selected) == 1)

    def reference(self) -> Point | None:
        return self.base

    def preview(self) -> list[Point]:
        return [self.base] if self.base is not None else []

    def rubber(self) -> bool:
        return self.base is not None

    def chosen(self) -> None:
        self.stage = "base"
        self.changed()

    def finish(self) -> None:
        if self.stage == "choose":
            super().finish()
        elif self.stage == "base" and len(self.selected) == 1:
            self._take_base(self.vertices()[next(iter(self.selected))])

    def _take_base(self, point: Point) -> None:
        self.base = (float(point[0]), float(point[1]))
        self.stage = "second"
        self.changed()

    def point(self, x: float, y: float) -> None:
        if self.stage == "choose":
            super().point(x, y)
        elif self.stage == "base":
            self._take_base((x, y))
        elif self.stage == "second":
            dx, dy = float(x) - self.base[0], float(y) - self.base[1]
            done = self.window.run("section_move_vertices", vertices=self.numbers(), dx=dx, dy=dy, compute=False)
            if done is not None:
                self.window.changed()
                self.window.said_by(done)
                self.window.end_command()
            else:
                self.stage, self.base = "base", None
                self.changed()


class DeleteVertices(PickVertices):
    """RF-14: the vertices chosen are deleted in one step; a section that would be left with fewer
    than three is refused, and the choice stays."""

    def chosen(self) -> None:
        if self.window.run("section_delete_vertices", vertices=self.numbers(), compute=False) is not None:
            self.window.changed()
            self.window.end_command()


# ------------------------------------------------------------ the surfaces (spec 006, RF-1, RF-9, RF-24)


class DrawSurface(DrawSection):
    """Spec 006, RF-1, RF-9: the vertices of the ground surface or of the truncation surface (``kind``), with
    the tools of the section: points, typed points, the table, arcs; Enter finishes an open one (two vertices
    or more). The truncation surface may also close, with «c» or a click on its first vertex, or be a circle.
    Put, it replaces the one there was (RF-8)."""

    def __init__(self, window, kind: str) -> None:
        super().__init__(window)
        self.kind = kind

    @property
    def closes(self) -> bool:
        return self.kind == "truncation"

    def prompt(self) -> str:
        if self.stage is not None:
            return super().prompt()
        text = tr("Enter a vertex of the ground surface") if self.kind == "ground" \
            else tr("Enter a vertex of the truncation surface")
        return prompt_text(text, self.letters(), enter=self.can_finish())

    def letters(self) -> tuple[str, ...]:
        if self.stage is not None:
            return ()
        letters = []
        if self.points:
            letters.append("u")
        if self.closes and len(self.points) >= 3:
            letters.append("c")
        letters.append("t")
        if not self.points and self.closes:
            letters.append("i")  # a closed truncation surface round the section
        if self.points:
            letters.append("a")
        return tuple(letters)

    def can_finish(self) -> bool:
        return self.stage is None and len(self.points) >= 2

    def point(self, x: float, y: float) -> None:
        if self.stage is None and not (self.closes and len(self.points) >= 3):
            self.window.mark_crossings(())
            self.points.append((float(x), float(y)))
            self.changed()
            return
        super().point(x, y)

    def _circle_point(self, point: Point) -> None:
        from ogr_infrablock.core.section.templates import circle, circle_segments

        self.given.append(point)
        if self.options["method"] == "centre_point" and len(self.given) < 2:
            self.changed()
            return
        centre = self.given[0]
        radius = self.options.get("radius") or math.hypot(point[0] - centre[0], point[1] - centre[1])
        if radius <= 0.0:
            self.given.pop()
            self.changed()
            return
        conversion = {k: self.options[k] for k in ("segments", "length") if k in self.options}
        n, _ = circle_segments(radius, **conversion)
        if self.window.put_surface(self.kind, circle(centre, radius, n), closed=True):
            self.window.end_command()
        else:
            self.stage, self.given = None, []
            self.changed()

    def take_table(self, points: list[Point]) -> None:
        """The vertices of the table; a truncation surface whose first is its last closes, any other is put
        open."""

        from ogr_infrablock.core.section.geometry import diagonal

        points = [(float(x), float(y)) for x, y in points]
        closes = (self.closes and len(points) >= 4
                  and math.hypot(points[0][0] - points[-1][0], points[0][1] - points[-1][1]) <= 1e-9 * diagonal(points))
        self.points = points[:-1] if closes else points
        if closes:
            self.close()
        elif len(self.points) >= 2:
            self.finish()
        else:
            self.changed()

    def close(self) -> None:
        if self.window.put_surface(self.kind, self.points, closed=True):
            self.window.end_command()
        else:
            self.changed()

    def finish(self) -> None:
        if not self.can_finish():
            return
        if self.window.put_surface(self.kind, self.points, closed=False):
            self.window.end_command()
        else:
            self.changed()


class MoveSurface(Command):
    """Spec 006, RF-24: the surface of ``kind`` moves by a base point and a second point, or by a typed
    displacement ``@dx, dy`` or distance and angle ``@d<a`` from the base. One step."""

    def __init__(self, window, kind: str) -> None:
        super().__init__(window)
        self.kind = kind
        self.base: Point | None = None

    def prompt(self) -> str:
        if self.base is None:
            return prompt_text(tr("Enter the base point"), ())
        return prompt_text(tr("Enter the second point"), ())

    def reference(self) -> Point | None:
        return self.base

    def preview(self) -> list[Point]:
        return [self.base] if self.base is not None else []

    def rubber(self) -> bool:
        return self.base is not None

    def point(self, x: float, y: float) -> None:
        if self.base is None:
            self.base = (float(x), float(y))
            self.changed()
            return
        dx, dy = float(x) - self.base[0], float(y) - self.base[1]
        done = self.window.run("surface_move", kind=self.kind, dx=dx, dy=dy, compute=False)
        if done is not None:
            self.window.changed()
            self.window.said_by(done)
            self.window.end_command()
        else:
            self.base = None
            self.changed()
