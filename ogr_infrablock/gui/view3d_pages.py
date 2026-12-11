# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The 3D views of the wedges (spec 011, RF-2, RF-6 to RF-14, RF-16, RF-17; plan, «Las vistas 3D con
``View3DWidget``»).

The scene of the core (``core.views.scene``) becomes the data of the 3D view of OGR-CoreBlock 015
(:func:`view_data`): the excavation translucent, the ground and truncation surfaces, each wedge opaque in its colour
with its number by its apex («8s» when scaled), grey when a filter excludes it (spec 010), its cut faces grey (spec
006, RF-22), its joint faces in the colour of their joint when the display option says so (RF-9), its direction of
separation, its data tip; the bolts by their visibility, those that act tied to their wedge; the contours on the joint
faces (RF-17); the measure (RF-16).

Four pages use it: «3D Wedge View» (four panels), «Multi Perspective» (one perspective per wedge), «End Wedges» (the
two end wedges) and «Front, Perspective» (the front and a perspective side by side). A page gives its data to its views
again only when something changed, and frames them again only when the geometry changed (decision 33); a camera is
changed through the public camera of OGR-CoreBlock (``canvas.camera``, decision 13).
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace

import numpy as np
from PySide6.QtCore import QEvent, QObject, Qt, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QSizePolicy, QSplitter, QVBoxLayout, QWidget

from ogr_ui.i18n import tr
from ogr_ui.themes import theme_color

from ogr_infrablock.gui.joint_values import joint_colour
from ogr_infrablock.gui.wedge_colours import wedge_colour
from ogr_infrablock.gui.wedge_fields import fs_text, wedge_number, wedge_title

#: the cut faces of a wedge (spec 006, RF-22; decision 15)
CLIP_GREY = "#9e9e9e"
#: the width of a bolt, in pixels
BOLT_WIDTH = 2.5
#: the views of OGR-CoreBlock whose cameras a page keeps
CAMERA_KEYS = ("single", "plan", "perspective", "front", "side")
#: the choices of «Wedge Visibility» (RF-12, decision 18)
WEDGE_VISIBILITY = ("all", "perimeter", "end", "below_design", "chosen", "none")
WEDGE_VISIBILITY_TEXTS = {"all": "All Wedges", "perimeter": "Perimeter Wedges", "end": "End Wedges",
                          "below_design": "FS < Design", "chosen": "Chosen Wedges", "none": "No Wedges"}


def grey(colour: str) -> str:
    """RF-19, decision 26: a colour turned to the grey of the same luminance (ITU-R BT.601)."""

    c = QColor(colour)
    level = round(0.299 * c.red() + 0.587 * c.green() + 0.114 * c.blue())
    return QColor(level, level, level).name()


@dataclass
class ViewState:
    """What a window shows of the 3D views and is not saved (decisions 18, 21): which wedges, the mode of failure of
    the bolts shown, the separation, the contours, whether the cameras of «Multi Perspective» are linked, the
    measure."""

    wedges: str = "all"
    chosen: set = field(default_factory=set)
    bolt_failure: str | None = None
    separation: float = 0.0
    contour: str = "none"
    settings: dict = field(default_factory=dict)
    mesh: bool = False
    linked: bool = True
    measure: list = field(default_factory=list)


def shown_wedge(wedge, state: ViewState, design_fs: float) -> bool:
    """RF-12: whether ``wedge`` (a ``WedgeSolid``) is shown with the visibility of ``state``."""

    mode = state.wedges
    if mode == "none":
        return False
    if mode == "perimeter":
        return wedge.kind == "perimeter"
    if mode == "end":
        return wedge.kind == "end"
    if mode == "below_design":
        fs = wedge.data.get("fs")
        return wedge.valid and fs is not None and fs == fs and fs < design_fs
    if mode == "chosen":
        return wedge.number in state.chosen
    return True


def bolt_shown(bolt, visibility: str, failure: str | None) -> bool:
    """RF-13, decision 19: a bolt drawn with the visibility of the designers and, when given, the mode of failure."""

    if visibility == "none":
        return False
    if failure is not None:
        return bolt.wedge is not None and bolt.failure == failure
    return visibility == "all" or bolt.wedge is not None


def block_key(number: int) -> str:
    return f"w{number}"


def number_of(key: str) -> int | None:
    if key and key.startswith("w") and key[1:].isdigit():
        return int(key[1:])
    return None


def face_colours(wedge, colour: str, joint_colours: bool, grayscale: bool) -> tuple[str, ...]:
    """RF-9, decision 15: the colour of each face: a joint face its joint's (with the option) or the wedge's, a face
    on the excavation the wedge's, a cut face grey."""

    out = []
    for kind, joint in zip(wedge.face_kinds, wedge.face_joints):
        if kind == "clip":
            c = CLIP_GREY
        elif kind == "joint" and joint_colours:
            c = joint_colour(joint)
        else:
            c = colour
        out.append(grey(c) if grayscale else c)
    return tuple(out)


def view_data(host, scene, state: ViewState, numbers=None, title: str = "", tip=None, contours=()):
    """The ``View3DData`` of ``scene`` for ``host`` (the window: its display options, its bolt visibility) with the
    visibility of ``state``; ``numbers``, the wedges this view draws (None: all); ``tip(wedge)`` the data tip of a
    wedge; ``contours``, the faces with contours (:func:`contour_layers`)."""

    from ogr_coreblock.ui.view3d import Block3D, Segments3D, Surface3D, View3DData

    display = host.display()
    grayscale = display.grayscale
    paint = grey if grayscale else (lambda c: c)
    surfaces = []
    if scene.excavation is not None:
        vertices, faces = scene.excavation
        surfaces.append(Surface3D("excavation", tr("Excavation"), vertices, faces, paint(display.excavation_colour),
                                  display.excavation_opacity))
        from ogr_infrablock.gui.section_view import ground_colour

        colours = {"ground": ground_colour(), "truncation": theme_color("caution")}
        names = {"ground": tr("Ground surface"), "truncation": tr("Truncation surface")}
        for key, points, polygons in scene.surfaces:
            surfaces.append(Surface3D(key, names[key], points, polygons, paint(colours[key]), 0.35))
    design_fs = host.document.project.section("analysis").design_fs
    blocks, segments = [], []
    contoured = {c["number"] for c in contours}
    shown_numbers = []
    for wedge in scene.wedges:
        if not wedge.drawable or (numbers is not None and wedge.number not in numbers):
            continue
        colour = wedge_colour(wedge.number) if wedge.valid else theme_color("separator")
        polygons, colours = list(wedge.faces), list(face_colours(wedge, colour, display.joint_colours, grayscale))
        if wedge.number in contoured:  # RF-17: its joint faces are drawn by the contours, which move with it
            keep = [k for k, kind in enumerate(wedge.face_kinds) if kind != "joint"]
            polygons, colours = [polygons[k] for k in keep], [colours[k] for k in keep]
        if not polygons:
            continue
        faces = tuple(polygons)
        blocks.append(Block3D(block_key(wedge.number), wedge_number(wedge.data), wedge.vertices, faces,
                              paint(colour), tuple(colours), wedge.direction, tip(wedge) if tip else "",
                              draggable=wedge.number not in contoured))
        shown_numbers.append(wedge.number)
    for layer in contours:
        if layer["number"] in shown_numbers:
            blocks.append(layer["block"])
    properties = {p.key: p.colour for p in host.document.project.section("support").bolt_properties}
    visibility = host.app.bolt_visibility()
    tied: dict[int, list] = {}
    loose = []
    for bolt in scene.bolts:
        if not bolt_shown(bolt, visibility, state.bolt_failure):
            continue
        if bolt.wedge is not None:
            if bolt.wedge in shown_numbers:
                tied.setdefault(bolt.wedge, []).append(bolt)
        elif numbers is None:
            loose.append(bolt)
    for number, bolts in tied.items():
        segments.append(Segments3D(f"bolts{number}", tr("Bolts"), [b.start for b in bolts], [b.stop for b in bolts],
                                   tuple(paint(properties.get(b.property, "#000000")) for b in bolts), BOLT_WIDTH,
                                   block=block_key(number)))
    if loose:
        segments.append(Segments3D("bolts", tr("Bolts"), [b.start for b in loose], [b.stop for b in loose],
                                   tuple(paint(properties.get(b.property, "#000000")) for b in loose), BOLT_WIDTH))
    if len(state.measure) >= 2:
        points = np.asarray(state.measure, dtype=float)
        segments.append(Segments3D("measure", tr("Measure"), points[:-1], points[1:], theme_color("accent"), 3.0))
    trend = host.document.project.section("excavation").trend
    fields = tuple(layer["field"] for layer in contours if layer["number"] in shown_numbers)
    return View3DData(tuple(blocks), tuple(surfaces), tuple(segments), (), fields, trend, title)


def hidden_keys(scene, state: ViewState, design_fs: float, numbers=None) -> tuple[str, ...]:
    """RF-12: the keys of the wedges the visibility of ``state`` hides (and the contours of those)."""

    out = []
    for wedge in scene.wedges:
        if numbers is not None and wedge.number not in numbers:
            continue
        if not shown_wedge(wedge, state, design_fs):
            out.append(block_key(wedge.number))
            out.append(f"c{wedge.number}")
    return tuple(out)


# ------------------------------------------------------------ cameras (decision 13)


def set_camera(canvas, key: str, camera, remember: bool = True) -> None:
    """Put ``camera`` in panel ``key`` of ``canvas`` (the object OGR-CoreBlock gives with ``canvas.camera``), keeping
    the one before in its history."""

    current = canvas.camera(key)
    if current is None:
        return
    if remember:
        canvas.history(key).push(current.copy())
    current.focal, current.direction, current.up = camera.focal.copy(), camera.direction.copy(), camera.up.copy()
    current.distance, current.parallel, current.scale = camera.distance, camera.parallel, camera.scale
    current.angle, current.view = camera.angle, camera.view
    canvas.update()
    canvas.view_changed.emit()


def cameras_of(canvas) -> dict:
    return {key: canvas.camera(key).copy() for key in CAMERA_KEYS if canvas.camera(key) is not None}


def give_data(widget, data, refit: bool) -> None:
    """Give ``data`` to ``widget``; without ``refit`` the cameras stay as the user left them (decision 33)."""

    saved = {} if refit else cameras_of(widget.canvas)
    widget.set_data(data)
    for key, camera in saved.items():
        set_camera(widget.canvas, key, camera, remember=False)


def perspective_key(widget) -> str:
    """The panel of the perspective: «perspective» in the four views, «single» in one."""

    return "perspective" if widget.options().layout == "quad" else "single"


def reset_rotation(widget) -> None:
    """RF-7, decision 13: the perspective of start («the default viewing angle»)."""

    from ogr_coreblock.ui.view3d.camera import standard

    key = perspective_key(widget)
    canvas = widget.canvas
    w, h = canvas._panel_size(key) if hasattr(canvas, "_panel_size") else (canvas.width(), canvas.height())
    set_camera(canvas, key, standard("perspective", widget.data().front_trend, canvas.frame_points(), w, h))


def north_up(widget) -> None:
    """RF-7, decision 13: a perspective that looks North, 30° down, with North up the screen."""

    from ogr_coreblock.ui.view3d.camera import standard

    key = perspective_key(widget)
    canvas = widget.canvas
    w, h = canvas._panel_size(key) if hasattr(canvas, "_panel_size") else (canvas.width(), canvas.height())
    # the perspective of OGR-CoreBlock looks 30° to the right of the front: a front of −30° looks North
    set_camera(canvas, key, standard("perspective", -30.0, canvas.frame_points(), w, h))


# ------------------------------------------------------------ the pages


def new_view(host, layout: str = "quad", view: str = "perspective", controls: bool = False):
    """A 3D view of OGR-CoreBlock for a page: its options of the display options of the project, its controls under
    it only in a window of views (decision 4)."""

    from ogr_coreblock.ui.view3d import View3DOptions, View3DWidget

    widget = View3DWidget(options=View3DOptions(layout=layout, view=view,
                                                opacity=host.display().excavation_opacity))
    widget.set_controls_visible(controls)
    widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
    if hasattr(host, "watch_view"):
        host.watch_view(widget)
    return widget


class View3DPage(QWidget):
    """A page of 3D views: ``views`` (View3DWidget), each drawing some wedges (``numbers``, None: all)."""

    #: the key of the page in the selector
    key = ""
    #: the views whose data changed (a 3D view is shown)
    refreshed = Signal()

    def __init__(self, host, controls: bool = False) -> None:
        super().__init__()
        self.host = host
        self.controls = controls
        self.views: list = []
        self._geometry_key = None
        self._look_key = None

    def state(self) -> ViewState:
        return self.host.view_state

    def numbers_of(self, index: int):
        return None

    def title_of(self, index: int, scene) -> str:
        return ""

    def look(self, scene) -> tuple:
        """What the data of the views are made of besides the scene: when none of it changes, the views keep their
        data (decision 33)."""

        from ogr_ui.i18n import current_language
        from ogr_ui.themes import current_theme

        host, state = self.host, self.state()
        return (host.display(), host.app.bolt_visibility(), state.bolt_failure, state.contour, state.mesh,
                tuple(sorted((k, repr(v.to_dict())) for k, v in state.settings.items())),
                tuple(tuple(p) for p in np.asarray(state.measure, dtype=float).tolist()),
                tuple(f.key for f in host.wedge_fields()), host.app.data_tip_mode(), current_language(),
                current_theme(), tuple(self.numbers_of(k) and tuple(sorted(self.numbers_of(k)))
                                       for k in range(len(self.views))))

    def refresh(self, force: bool = False) -> None:
        """Give each view its data when something changed, and frame it again only when the geometry did (decision
        33); the visibility and the separation are options of the views."""

        scene = self.host.scene()
        geometry = (scene, self._layout_key(scene))
        refit = force or self._geometry_key is None or geometry[0] is not self._geometry_key[0] or \
            geometry[1] != self._geometry_key[1]
        look = self.look(scene)
        if refit or look != self._look_key:
            contours = self.host.contour_layers(scene)
            for index, widget in enumerate(self.views):
                data = view_data(self.host, scene, self.state(), self.numbers_of(index), self.title_of(index, scene),
                                 self.host.wedge_tip, contours)
                give_data(widget, data, refit)
        self._geometry_key, self._look_key = geometry, look
        self.apply_options()
        self.after_refresh(scene)
        self.refreshed.emit()

    def apply_options(self) -> None:
        """RF-12, RF-14: the wedges hidden and the separation of the window in each view."""

        scene = self.host.scene()
        design_fs = self.host.document.project.section("analysis").design_fs
        for index, widget in enumerate(self.views):
            numbers = self.numbers_of(index)
            state = self.state()
            # RF-17: with contours, the triangles are the edges of the view («Show triangles»)
            edges = state.mesh if state.contour != "none" else True
            options = replace(widget.options(), hidden=hidden_keys(scene, state, design_fs, numbers),
                              separation=state.separation, opacity=self.host.display().excavation_opacity,
                              show_edges=edges)
            widget.set_options(options)

    def _layout_key(self, scene) -> tuple:
        return ()

    def after_refresh(self, scene) -> None:
        pass

    def active_view(self):
        """The view the commands of «View» act on: the one with the focus, or the first."""

        for widget in self.views:
            if widget.canvas.hasFocus():
                return widget
        return self.views[0] if self.views else None


class Wedges3DPage(View3DPage):
    """RF-6, RF-7: «3D Wedge View», the four panels of OGR-CoreBlock (plan, perspective, front, side)."""

    key = "wedges3d"

    def __init__(self, host, controls: bool = False) -> None:
        super().__init__(host, controls)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        widget = new_view(host, "quad", controls=controls)
        layout.addWidget(widget)
        self.views = [widget]

    def title_of(self, index: int, scene) -> str:
        return scene_title(self.host, scene)


def scene_title(host, scene) -> str:
    """The text at the top of a 3D view: why there are no wedges, or that the plan shows the section of a shaft
    (decision 12)."""

    if scene.excavation is None:
        return tr("Draw the opening section")
    if not scene.computed:
        return tr("The wedges are not computed: use Compute (F9) or Auto Compute")
    if scene.shaft:
        return tr("Vertical shaft: the plan view shows the section")
    return ""


__all__ = ["View3DPage", "Wedges3DPage", "ViewState", "view_data", "hidden_keys", "grey", "WEDGE_VISIBILITY",
           "WEDGE_VISIBILITY_TEXTS", "set_camera", "reset_rotation", "north_up", "number_of", "block_key",
           "scene_title"]
