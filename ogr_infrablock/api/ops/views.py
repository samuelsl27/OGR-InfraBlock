# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Read and change the display options and the annotations of a project (spec 011, RF-19, RF-21, RF-24, RF-25; plan,
«API»).

``views_get`` gives the part ``views`` as the file writes it. ``display_set`` changes the options named (the keys of
``display``) in one step «Display options». ``annotation_add`` adds one (``kind`` and ``points`` are needed; the rest
takes its defaults, a ``style`` given in part too) in one step «Add annotation»; ``annotation_edit`` changes what is
given of annotation ``number`` (from 1) in one step «Edit annotation»; ``annotation_delete`` takes away those of
``numbers`` in one step «Delete annotations»; ``annotations_shown`` shows or hides them all (or those of a view) in one
step «Show annotations» or «Hide annotations». An image is given by its ``path``: its path relative to the folder of
the project is kept beside it (decision 28). Points in metres of the section; nothing here changes a result (decision
31). A bad value is refused by its path and the project does not change.
"""

from __future__ import annotations

import os
from dataclasses import replace
from pathlib import Path
from typing import Any, Mapping, Sequence

from ogr_infrablock.api.ops.project import project_summary
from ogr_infrablock.api.workspace import Workspace
from ogr_infrablock.core.messages import FieldError, ProjectError, say
from ogr_infrablock.core.views.model import (
    DISPLAY_KEYS,
    STYLE_KEYS,
    VIEWS_PART,
    Views,
    read_annotation,
    read_display,
    write_annotation,
    write_display,
    write_style,
    Style,
)

#: the names of the steps of this spec (texts of the interface)
STEPS: dict[str, str] = {"display": "Display options", "add": "Add annotation", "edit": "Edit annotation",
                         "delete": "Delete annotations", "show": "Show annotations", "hide": "Hide annotations", "scale_image": "Scale image",
                         "probability": "Probability display options"}


def _views(workspace: Workspace, project_id: str) -> Views:
    return workspace.get(project_id).project.section("views")


def _put(workspace: Workspace, project_id: str, step: str, views: Views) -> dict:
    document = workspace.get(project_id)
    document.edit(STEPS[step], document.project.with_section("views", views))
    return {**project_summary(workspace, project_id), "views": VIEWS_PART.write(views)}


def views_get(workspace: Workspace, project_id: str) -> dict:
    """RF-24: the display options and the annotations, as the file writes them."""

    return {"project_id": project_id, "views": VIEWS_PART.write(_views(workspace, project_id))}


def display_set(workspace: Workspace, project_id: str, **options: Any) -> dict:
    """RF-19: the display options named (``excavation_colour``, ``excavation_opacity``, ``joint_colours``,
    ``unused_joints``, ``projection``, ``end_bolt_size``, ``grayscale``) in one step «Display options»."""

    views = _views(workspace, project_id)
    data = write_display(views.display)
    for key, value in options.items():
        if key not in DISPLAY_KEYS:
            raise FieldError("views.unknown_option", "display." + key, found=key)
        data[key] = value
    display = read_display(data, "display")
    return _put(workspace, project_id, "display", replace(views, display=display))


def probability_display_set(workspace: Workspace, project_id: str, **options: Any) -> dict:
    """Spec 012, RF-15: the options of the probability view named (``values``, ``size_mode``, ``size``, ``outward``,
    ``fill``, ``hatch``, ``colour``) in one step «Probability display options»; they change no result."""

    from ogr_infrablock.core.views.model import PROBABILITY_KEYS, read_probability, write_probability

    views = _views(workspace, project_id)
    data = write_probability(views.probability)
    for key, value in options.items():
        if key not in PROBABILITY_KEYS:
            raise FieldError("views.unknown_option", "probability." + key, found=key)
        data[key] = value
    return _put(workspace, project_id, "probability", replace(views, probability=read_probability(data, "probability")))


def _image(workspace: Workspace, project_id: str, image: Any, angle: float = 0.0) -> Any:
    """An image as the API takes it (a path, or ``{"path", "angle"}``) with its path relative to the folder of the
    project; without an ``angle`` it keeps the one it had (decision 71)."""

    if image is None:
        return None
    path = image if isinstance(image, str) else (image.get("path") if isinstance(image, Mapping) else None)
    if not isinstance(path, str):
        return image  # refused by its path when read
    if isinstance(image, Mapping):
        for key in image:
            if key not in ("path", "relative", "angle"):
                raise FieldError("field.unknown", "annotation.image." + str(key))
    relative = image.get("relative", "") if isinstance(image, Mapping) else ""
    if isinstance(image, Mapping):
        angle = image.get("angle", angle)
    folder = workspace.get(project_id).path
    if folder is not None and path:
        try:
            relative = os.path.relpath(path, Path(folder).parent)
        except ValueError:  # another drive: no relative path
            relative = ""
    return {"path": path, "relative": relative, "angle": angle}


def _annotation_data(workspace: Workspace, project_id: str, item: Mapping[str, Any],
                     base: Mapping[str, Any] | None = None) -> dict:
    """An annotation as the file writes it from what is given over ``base`` (its defaults when adding)."""

    data = dict(base) if base is not None else {"kind": None, "view": "section", "points": None, "text": "",
                                                "style": write_style(Style()), "decimals": 2, "image": None,
                                                "hidden": False}
    for key, value in item.items():
        if key == "style" and isinstance(value, Mapping):
            style = dict(data["style"])
            for name, given in value.items():
                if name not in STYLE_KEYS:
                    raise FieldError("field.unknown", "annotation.style." + str(name))
                style[name] = given
            data["style"] = style
        elif key == "image":
            had = data["image"] if isinstance(data["image"], Mapping) else {}
            data["image"] = _image(workspace, project_id, value, had.get("angle", 0.0))
        elif key in data:
            data[key] = [list(p) for p in value] if key == "points" and isinstance(value, (list, tuple)) else value
        else:
            raise FieldError("field.unknown", "annotation." + str(key))
    return data


def annotation_add(workspace: Workspace, project_id: str, kind: str, points: Sequence[Sequence[float]],
                   **fields: Any) -> dict:
    """RF-20, RF-21: a new annotation (``view``, ``text``, ``style``, ``decimals``, ``image``, ``hidden`` take their
    defaults when not given), last of the list, in one step «Add annotation»; its ``number`` is given back."""

    views = _views(workspace, project_id)
    data = _annotation_data(workspace, project_id, {"kind": kind, "points": points, **fields})
    annotation = read_annotation(data, "annotation")
    done = _put(workspace, project_id, "add", replace(views, annotations=views.annotations + (annotation,)))
    return {**done, "number": len(views.annotations) + 1}


def _number(views: Views, number: int) -> int:
    index = int(number) - 1
    if not 0 <= index < len(views.annotations):
        raise ProjectError(say("annotation.no_item", number=number, count=len(views.annotations)))
    return index


def annotation_edit(workspace: Workspace, project_id: str, number: int, **fields: Any) -> dict:
    """RF-21: what is given of annotation ``number`` (``points``, ``text``, ``style`` in part, ``decimals``, ``image``,
    ``hidden``, ``view``) in one step «Edit annotation»."""

    views = _views(workspace, project_id)
    index = _number(views, number)
    if not fields:
        raise ProjectError(say("annotation.none"))
    if "kind" in fields:
        raise FieldError("field.unknown", "annotation.kind")
    data = _annotation_data(workspace, project_id, fields, write_annotation(views.annotations[index]))
    annotation = read_annotation(data, "annotation")
    items = list(views.annotations)
    items[index] = annotation
    return {**_put(workspace, project_id, "edit", replace(views, annotations=tuple(items))), "number": index + 1}


def _two_points(data: Any, path: str) -> list[tuple[float, float]]:
    from ogr_infrablock.core.project.sections import expect_number

    if not isinstance(data, (list, tuple)) or len(data) != 2 or not all(
            isinstance(p, (list, tuple)) and len(p) == 2 for p in data):
        raise FieldError("image.two_points", path)
    out = [(expect_number(p[0], f"{path}[{k}][0]"), expect_number(p[1], f"{path}[{k}][1]"))
           for k, p in enumerate(data)]
    if out[0] == out[1]:
        raise FieldError("image.same_point", path)
    return out


def image_scale(workspace: Workspace, project_id: str, number: int, pixels: Sequence[Sequence[float]],
                section_points: Sequence[Sequence[float]]) -> dict:
    """RF-28: the image annotation ``number`` (from 1) placed at scale by two known points, in one step «Scale image»:
    ``pixels`` [[column, row], [column, row]] of its file, from its top left corner, go to ``section_points`` [[x, y],
    [x, y]] of the section in metres. It is scaled, moved and turned, never deformed; its metres_per_pixel and its angle
    (degrees, anticlockwise) are given back. It changes no result."""

    from ogr_infrablock.core.views.image import image_size, place, resolved_image

    views = _views(workspace, project_id)
    index = _number(views, number)
    annotation = views.annotations[index]
    if annotation.kind != "image":
        raise ProjectError(say("image.not_image", number=number))
    marks, targets = _two_points(pixels, "pixels"), _two_points(section_points, "section_points")
    project = workspace.get(project_id).path
    file = resolved_image(annotation, None if project is None else Path(project).parent)
    name = Path((annotation.image or {}).get("path", "")).name
    if file is None:
        raise ProjectError(say("image.not_found", name=name))
    size = image_size(file)
    if size is None:
        raise ProjectError(say("image.unreadable", name=name))
    for k, (column, row) in enumerate(marks):
        if not (0.0 <= column <= size[0] and 0.0 <= row <= size[1]):
            raise FieldError("image.outside", f"pixels[{k}]", width=size[0], height=size[1])
    placed = place(size, marks, targets)
    if placed is None:
        raise FieldError("image.same_point", "section_points")
    items = list(views.annotations)
    items[index] = replace(annotation, points=placed.points, image={**annotation.image, "angle": placed.angle})
    return {**_put(workspace, project_id, "scale_image", replace(views, annotations=tuple(items))),
            "number": index + 1, "metres_per_pixel": placed.scale, "angle": placed.angle}


def annotation_delete(workspace: Workspace, project_id: str, numbers: Sequence[int]) -> dict:
    """RF-21: the annotations of ``numbers`` taken away in one step «Delete annotations»; the others are renumbered."""

    views = _views(workspace, project_id)
    gone = {_number(views, n) for n in numbers}
    kept = tuple(a for k, a in enumerate(views.annotations) if k not in gone)
    return _put(workspace, project_id, "delete", replace(views, annotations=kept))


def annotations_shown(workspace: Workspace, project_id: str, shown: bool, view: str | None = None) -> dict:
    """RF-21: every annotation (of ``view``, when given) shown or hidden in one step."""

    views = _views(workspace, project_id)
    items = tuple(replace(a, hidden=not shown) if view is None or a.view == view else a for a in views.annotations)
    return _put(workspace, project_id, "show" if shown else "hide", replace(views, annotations=items))
