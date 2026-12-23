# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What the main window does with the annotations (spec 011, RF-3, RF-20, RF-21; decisions 27 and 28).

A mixin of :class:`~ogr_infrablock.gui.main_window.MainWindow`, as the others: the tools of the menu «Tools» (a command
of spec 002 for each, on the view of the section or of a designer: the annotation belongs to that view), and, with no
command running, choosing an annotation with a click, moving it by dragging it, changing a point by dragging it,
«Format» with a double click, Delete, and its menu (format, copy, hide, delete, relink an image). Every change is one
step of the API (``annotation_add``, ``annotation_edit``, ``annotation_delete``, ``annotations_shown``).
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QImage
from PySide6.QtWidgets import QMenu

from ogr_ui.i18n import tr

from ogr_infrablock.core.views.model import write_annotation
from ogr_infrablock.gui import questions
from ogr_infrablock.gui.actions import gate
from ogr_infrablock.gui.section_view import DRAG_PX

#: the tools of «Tools»: action key → kind (RF-20)
TOOLS = {"tool_text": "text", "tool_line": "line", "tool_arrow": "arrow", "tool_pencil": "pencil",
         "tool_polyline": "polyline", "tool_polygon": "polygon", "tool_rectangle": "rectangle",
         "tool_circle": "circle", "tool_image": "image", "tool_dimension_length": "dimension_length",
         "tool_dimension_x": "dimension_x", "tool_dimension_y": "dimension_y",
         "tool_dimension_angle": "dimension_angle", "tool_axes": "axes"}
#: the commands on the annotation chosen (RF-21)
CHOSEN_ACTIONS = ("format_annotation", "copy_annotation", "hide_annotation", "delete_annotation")
#: how far up and to the right a copy goes, in pixels (the help of the reference program: «slightly above and to the
#: right»)
COPY_PX = 12.0


#: and those on an image
IMAGE_ACTIONS = ("scale_image", "relink_image")


class AnnotationsWindow:
    """The annotations' part of the main window."""

    def _build_annotations(self) -> None:
        self.chosen_annotation: int | None = None
        self._drag = None
        self.format_dialog = None
        self.view.hook = self
        self.view.dragged.connect(self._dragged)

    # -------------------------------------------------------- what the view draws

    def length_unit(self):
        """(shown, symbol) of the length unit of the project, for the rulers and the dimensions (B12)."""

        from ogr_coreblock.units import Quantity

        units = self.units()
        return (lambda value: units.shown(value, Quantity.LENGTH)), units.symbol(Quantity.LENGTH)

    def _view_annotations(self) -> list:
        views = self.document.project.section("views")
        return [(k, a) for k, a in enumerate(views.annotations) if a.view == self.view_mode]

    def _show_annotations(self) -> None:
        view = self.view
        items = self._view_annotations()
        indices = {k for k, _a in items}
        if self.chosen_annotation not in indices:
            self.chosen_annotation = None
        view.annotations = items
        view.chosen_annotation = self.chosen_annotation
        view.length_unit = self.length_unit()
        path = self.document.path
        view.annotation_folder = None if path is None else Path(path).parent
        two_d = getattr(self, "current_view", "section") in ("section", "perimeter", "end")
        why = tr("Only in the section and the support designers")
        for key in TOOLS:
            gate(self.actions_by_key[key], two_d, why)
        chosen = self.chosen()
        for key in CHOSEN_ACTIONS:
            gate(self.actions_by_key[key], chosen is not None, tr("Click an annotation first"))
        for key in IMAGE_ACTIONS:
            gate(self.actions_by_key[key], chosen is not None and chosen.kind == "image", tr("Click an image first"))
        every = self.document.project.section("views").annotations
        gate(self.actions_by_key["show_all_annotations"], any(a.hidden for a in every), tr("No annotation is hidden"))
        gate(self.actions_by_key["hide_all_annotations"], any(not a.hidden for a in every),
             tr("There is no annotation shown"))
        view.update()

    def chosen(self):
        if self.chosen_annotation is None:
            return None
        items = self.document.project.section("views").annotations
        return items[self.chosen_annotation] if self.chosen_annotation < len(items) else None

    def annotation_tip(self, x: float, y: float) -> str:
        """RF-18: the data tip of the annotation under (x, y)."""

        from ogr_ui.data_tip_mode import DataTipMode

        from ogr_infrablock.gui.annotations import annotation_at, annotation_tip

        index = annotation_at(self.view, self._view_annotations(), self.view.to_screen(x, y))
        if index is None:
            return ""
        annotation = self.document.project.section("views").annotations[index]
        return annotation_tip(annotation, self.length_unit(), self.app.data_tip_mode() is DataTipMode.MAXIMUM)

    # -------------------------------------------------------- Tools: adding (RF-20)

    def _tool(self, kind: str) -> None:
        if kind == "image":
            self._add_image()
            return
        from ogr_infrablock.gui.annotations import AddAnnotation

        self.start_command(AddAnnotation(self, kind, lambda points, k=kind: self._add(k, points)))

    def _add(self, kind: str, points, **fields) -> None:
        if kind == "text" and "text" not in fields:
            from ogr_infrablock.gui.annotation_dialogs import TextDialog

            dialog = TextDialog(self)
            dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
            dialog.accepted.connect(lambda: self._add(kind, points, text=dialog.text()))
            self.text_dialog = dialog
            dialog.open()
            return
        fields.setdefault("view", self.view_mode)
        done = self.run("annotation_add", kind=kind, points=[list(p) for p in points], **fields)
        if done is not None:
            self.chosen_annotation = done["number"] - 1
            self.refresh()

    def _add_image(self) -> None:
        """RF-20: an image, centred on the view with its proportions, to be moved and sized after."""

        path = questions.open_image_path(self)
        if not path:
            return
        image = QImage(path)
        x0, y0, x1, y1 = self.view.visible_rect()
        w, h = 0.6 * (x1 - x0), 0.6 * (y1 - y0)
        if not image.isNull() and image.width() > 0 and image.height() > 0:
            ratio = image.height() / image.width()
            w, h = (w, w * ratio) if w * ratio <= h else (h / ratio, h)
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        self._add("image", [(cx - w / 2.0, cy + h / 2.0), (cx + w / 2.0, cy - h / 2.0)], image=path)

    def _dragged(self, x: float, y: float) -> None:
        dragged = getattr(self.command, "dragged", None)
        if dragged is not None:
            dragged(x, y)

    # -------------------------------------------------------- choosing, moving, changing a point (RF-21)

    def annotation_press(self, view, pos: QPointF) -> bool:
        """A press of the left button over the view: on an annotation (and no command running), it is chosen and
        the drag of its body or of a control point starts."""

        from ogr_infrablock.gui.annotations import annotation_at, handle_at

        if self.command is not None:
            return False
        chosen = self.chosen()
        handle = None
        if chosen is not None and chosen.view == self.view_mode:
            handle = handle_at(view, chosen, pos)
        index = self.chosen_annotation if handle is not None else annotation_at(view, self._view_annotations(), pos)
        if index is None:
            if self.chosen_annotation is not None:
                self.chosen_annotation = None
                self._show_annotations()
            return False
        self.chosen_annotation = index
        self._drag = {"index": index, "handle": handle, "start": view.to_world(pos), "from": pos, "moved": False}
        self._show_annotations()
        return True

    def annotation_move(self, view, pos: QPointF) -> None:
        drag = self._drag
        if drag is None:
            return
        if not drag["moved"] and (pos - drag["from"]).manhattanLength() <= DRAG_PX:
            return  # decision 73: a click that trembles moves nothing (it took an image at scale off its place)
        x, y = view.to_world(pos)
        dx, dy = x - drag["start"][0], y - drag["start"][1]
        annotation = self.document.project.section("views").annotations[drag["index"]]
        if drag["handle"] is None:
            moved = annotation.moved(dx, dy)
        else:
            from dataclasses import replace

            points = list(annotation.points)
            px, py = points[drag["handle"]]
            points[drag["handle"]] = (px + dx, py + dy)
            moved = replace(annotation, points=tuple(points))
        drag["moved"] = True
        drag["preview"] = moved
        view.dragging = (drag["index"], moved)
        view.update()

    def annotation_release(self, view, pos: QPointF) -> None:
        drag, self._drag = self._drag, None
        view.dragging = None
        if drag is not None and drag["moved"]:
            moved = drag["preview"]
            if self.run("annotation_edit", number=drag["index"] + 1, points=[list(p) for p in moved.points]) is not None:
                self.refresh()
        view.update()

    def annotation_double(self, view, pos: QPointF) -> bool:
        from ogr_infrablock.gui.annotations import annotation_at

        if self.command is not None:
            return False
        index = annotation_at(view, self._view_annotations(), pos)
        if index is None or self._under_the_model(index, view, pos):
            return False
        self.chosen_annotation = index
        self.do_format_annotation()
        return True

    def _under_the_model(self, index: int, view, pos: QPointF) -> bool:
        """Decision 73: whether annotation ``index`` is an image with the section, a surface or an item of the support
        drawn over it at ``pos``: the menu and the double click there are theirs, not those of the image traced."""

        from ogr_infrablock.gui.section_view import distance_to_polyline, inside_polygon

        if self.document.project.section("views").annotations[index].kind != "image":
            return False
        x, y = view.to_world(pos)
        if self.view_mode != "section" and self.support_item_at(x, y) is not None:
            return True
        section = view.section
        return self.surface_at(x, y) is not None or bool(section) and (
            inside_polygon(section, x, y)
            or distance_to_polyline(section, x, y, closed=True) <= view.pick_tolerance())

    def annotation_key(self, key) -> bool:
        """Delete takes away the annotation chosen (B9: Undo brings it back)."""

        if key in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace) and self.chosen() is not None and self.command is None:
            self.do_delete_annotation()
            return True
        return False

    def annotation_menu(self, view, pos: QPointF, where) -> bool:
        """The menu of the annotation under the right button: format, copy, hide, delete, relink an image."""

        from ogr_infrablock.gui.annotations import annotation_at

        if self.command is not None:
            return False
        index = annotation_at(view, self._view_annotations(), pos)
        if index is None or self._under_the_model(index, view, pos):
            return False
        self.chosen_annotation = index
        self._show_annotations()
        menu = QMenu(self)
        for key in CHOSEN_ACTIONS + IMAGE_ACTIONS:
            menu.addAction(self.actions_by_key[key])
        menu.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.annotation_context = menu
        menu.popup(where)
        return True

    # -------------------------------------------------------- Tools: editing (RF-21)

    def do_format_annotation(self) -> None:
        from ogr_ui.themes import theme_color

        from ogr_infrablock.gui.annotation_dialogs import FormatDialog

        chosen = self.chosen()
        if chosen is None:
            return
        number = self.chosen_annotation + 1
        dialog = FormatDialog(self, chosen, theme_color("ink"))
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.applied.connect(lambda values: self._edit(number, **values))
        dialog.destroyed.connect(lambda *_: setattr(self, "format_dialog", None))
        self.format_dialog = dialog
        dialog.show()

    def _edit(self, number: int, **fields) -> None:
        if self.run("annotation_edit", number=number, **fields) is not None:
            self.refresh()

    def do_copy_annotation(self) -> None:
        """RF-21: a copy a little above and to the right (the help of the reference program), chosen."""

        chosen = self.chosen()
        if chosen is None:
            return
        step = COPY_PX / self.view.scale
        data = write_annotation(chosen.moved(step, step))
        kind, points = data.pop("kind"), data.pop("points")
        self._add(kind, points, **data)

    def do_hide_annotation(self) -> None:
        if self.chosen() is not None:
            number = self.chosen_annotation + 1
            self.chosen_annotation = None
            self._edit(number, hidden=True)

    def do_delete_annotation(self) -> None:
        if self.chosen() is not None:
            number = self.chosen_annotation + 1
            self.chosen_annotation = None
            if self.run("annotation_delete", numbers=[number]) is not None:
                self.refresh()
                self.statusBar().showMessage(tr("The annotation was deleted: Ctrl+Z brings it back"), 8000)

    def do_show_all_annotations(self) -> None:
        if self.run("annotations_shown", shown=True) is not None:
            self.refresh()

    def do_hide_all_annotations(self) -> None:
        self.chosen_annotation = None
        if self.run("annotations_shown", shown=False) is not None:
            self.refresh()

    def do_relink_image(self) -> None:
        """Decision 28: look again for the file of the image chosen."""

        chosen = self.chosen()
        if chosen is None or chosen.kind != "image":
            return
        path = questions.open_image_path(self)
        if path:
            self._edit(self.chosen_annotation + 1, image=path)

    def do_scale_image(self) -> None:
        """RF-28: two points of the image chosen, clicked on it, and their coordinates; the view then frames it."""

        from ogr_infrablock.core.messages import say
        from ogr_infrablock.core.views.image import image_size, resolved_image
        from ogr_infrablock.gui.annotations import ScaleImage, image_box

        chosen = self.chosen()
        if chosen is None or chosen.kind != "image":
            return
        path = self.document.path
        file = resolved_image(chosen, None if path is None else Path(path).parent)
        size = None if file is None else image_size(file)
        if size is None:
            name = Path((chosen.image or {}).get("path", "")).name
            self.tell(say("image.not_found" if file is None else "image.unreadable", name=name))
            return
        number = self.chosen_annotation + 1
        self.start_command(ScaleImage(self, image_box(chosen), size,
                                      lambda pixels, marks: self._scale_dialog(number, size, pixels, marks)))

    def _scale_dialog(self, number: int, size, pixels, marks) -> None:
        from ogr_infrablock.gui.annotation_dialogs import ScaleImageDialog

        dialog = ScaleImageDialog(self, self.units(), size, pixels, marks)
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        command = self.command
        dialog.accepted.connect(lambda: self._put_scale(number, pixels, dialog.coordinates()))
        dialog.finished.connect(lambda *_: self.command is command and self.end_command())
        self.scale_image_dialog = dialog
        dialog.open()

    def _put_scale(self, number: int, pixels, coordinates) -> None:
        from ogr_infrablock.gui.annotations import image_box

        done = self.run("image_scale", number=number, pixels=[list(p) for p in pixels], section_points=coordinates)
        if done is None:
            return
        self.refresh()
        annotation = self.document.project.section("views").annotations[number - 1]
        self.frame_points(image_box(annotation).corners())  # its coordinates may be far from what was shown
        self.statusBar().showMessage(tr("The image is at scale: Ctrl+Z puts it back as it was"), 10000)

    def frame_points(self, points) -> None:
        """Show the rectangle round ``points``, with the margin of «Zoom All»."""

        from ogr_infrablock.gui.section_view import MARGIN

        xs, ys = [p[0] for p in points], [p[1] for p in points]
        room = MARGIN * max(max(xs) - min(xs), max(ys) - min(ys), 1e-6)
        self.view.show_rect(min(xs) - room, min(ys) - room, max(xs) + room, max(ys) + room)

    # the tools, one each (rule 3)
    def do_tool_text(self) -> None:
        self._tool("text")

    def do_tool_line(self) -> None:
        self._tool("line")

    def do_tool_arrow(self) -> None:
        self._tool("arrow")

    def do_tool_pencil(self) -> None:
        self._tool("pencil")

    def do_tool_polyline(self) -> None:
        self._tool("polyline")

    def do_tool_polygon(self) -> None:
        self._tool("polygon")

    def do_tool_rectangle(self) -> None:
        self._tool("rectangle")

    def do_tool_circle(self) -> None:
        self._tool("circle")

    def do_tool_image(self) -> None:
        self._tool("image")

    def do_tool_dimension_length(self) -> None:
        self._tool("dimension_length")

    def do_tool_dimension_x(self) -> None:
        self._tool("dimension_x")

    def do_tool_dimension_y(self) -> None:
        self._tool("dimension_y")

    def do_tool_dimension_angle(self) -> None:
        self._tool("dimension_angle")

    def do_tool_axes(self) -> None:
        self._tool("axes")
