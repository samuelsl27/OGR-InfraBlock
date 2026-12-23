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
set with the public ``set_camera`` of OGR-CoreBlock (decisions 13 and 41).
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace

import numpy as np
from PySide6.QtCore import QEvent, QObject, Qt, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QSizePolicy, QSplitter, QVBoxLayout, QWidget

from ogr_ui.data_tip_mode import DataTipMode
from ogr_ui.i18n import tr
from ogr_ui.themes import theme_color

from ogr_infrablock.gui.joint_values import joint_colour
from ogr_infrablock.gui.wedge_colours import shown_colour, wedge_colour
from ogr_infrablock.core.views.visibility import WEDGE_VISIBILITY, bolt_shown, wedge_shown  # noqa: F401
from ogr_infrablock.gui.wedge_fields import fs_text, wedge_number, wedge_title

#: the cut faces of a wedge (spec 006, RF-22; decision 15)
CLIP_GREY = "#9e9e9e"
#: the width of a bolt, in pixels
BOLT_WIDTH = 2.5
#: the choices of «Wedge Visibility» (RF-12, decision 18)
#: the classes of vertices a measure snaps to (decision 44) and those of the 3D view of OGR-CoreBlock they are
SNAP_CLASSES = {"wedges": "blocks", "excavation": "surfaces", "bolts": "segments"}
#: the colours of the handles: red at the start, blue at the end, as the reference program's cubes (decision 42)
HANDLE_START, HANDLE_END = "#d62728", "#1f77b4"
#: the handle of the vertex B of a measure of three points: grey, told apart from both ends in the two themes (the
#: selection colour of the light theme is a blue like the end's) [SIN FUENTE]
HANDLE_MIDDLE = "#8c8c8c"
#: from this plunge the front is named «Side» (decision 47; the help: «If the plunge is 70 degrees to 90 degrees»)
STEEP_PLUNGE = 70.0
#: the sources of the spot bolts in the result «bolts» (spec 009)
SPOT_SOURCES = ("spot", "end_spot")
WEDGE_VISIBILITY_TEXTS = {"all": "All Wedges", "perimeter": "Perimeter Wedges", "end": "End Wedges",
                          "below_design": "FS < Design", "chosen": "Chosen Wedges", "none": "No Wedges"}
#: decision 60 (R01-08, RF-3): the colour of each mode of failure on a force diagram, those of the help of the reference
#: program («light blue = stripping, red = tensile, green = pullout, yellow = user-defined, dark blue = compression»;
#: shear purple) as OGR SupraBlock draws them (its spec 010, decision 11); the end of a bolt, where nothing holds, grey
FAILURE_COLOURS = {"pullout": "#00a000", "tensile": "#e00000", "stripping": "#00c8c8", "compression": "#00008b",
                   "shear": "#d000d0", "user_defined": "#d4b000", "simple_force": "#006400", "none": "#808080"}
#: the width of the strokes of a force diagram and of a cross of an intersection, in pixels
DIAGRAM_WIDTH, CROSS_WIDTH = 2.0, 2.5
#: decision 61 (R01-08, RF-4): the opacity of the shotcrete in 3D («semi-transparent shading») [SIN FUENTE]
SHOTCRETE_OPACITY = 0.5


def grey(colour: str) -> str:
    """RF-19, decision 26: a colour turned to the grey of the same luminance (ITU-R BT.601)."""

    c = QColor(colour)
    level = round(0.299 * c.red() + 0.587 * c.green() + 0.114 * c.blue())
    return QColor(level, level, level).name()


@dataclass
class ViewState:
    """What a window shows of the 3D views and is not saved (decisions 18, 21): which wedges, the mode of failure of
    the bolts shown, the separation, the contours, whether the cameras of «Multi Perspective» are linked, the
    measure; whether the spot bolts have their handles (change of 2026-12-11, decision 42) and what the measure snaps
    to (decision 44: ``wedges``, ``excavation``, ``bolts``)."""

    wedges: str = "all"
    chosen: set = field(default_factory=set)
    bolt_failure: str | None = None
    separation: float = 0.0
    contour: str = "none"
    settings: dict = field(default_factory=dict)
    mesh: bool = False
    linked: bool = True
    measure: list = field(default_factory=list)
    moving_spots: bool = False
    snap: set = field(default_factory=lambda: set(SNAP_CLASSES))
    rulers: bool = True  # change of 2026-12-11 (2), decision 51: the rulers of the orthogonal panels
    force_diagrams: bool = False  # decision 60 (R01-08, RF-3): the force diagrams on the bolts
    intersections: bool = False  # decision 60: where each bolt that acts leaves its wedge
    central: bool = False  # decision 67 (R01-10, RF-4): the automatic legend on the central range of the data


def shown_wedge(wedge, state: ViewState, design_fs: float) -> bool:
    """RF-12: whether ``wedge`` (a ``WedgeSolid``) is shown with the visibility of ``state`` (the rule is the core's:
    spec 014 exports what the views show)."""

    return wedge_shown(wedge, state.wedges, state.chosen, design_fs)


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


#: decision 63 (R01-28): the width of the edges of a wedge with contours, px (as OGR-CoreBlock draws edges)
EDGE_WIDTH = 1.5


def wedge_edges(vertices, faces, tol: float = 1e-9) -> tuple:
    """Decision 63 (R01-28, RF-5): (starts, ends) of the edges of a solid given by convex ``faces`` (tuples of indices
    into ``vertices``): an edge two coplanar faces share (where a face was cut into convex pieces) is not one."""

    points = np.asarray(vertices, dtype=float)
    normals = []
    for face in faces:
        corners = points[list(face)]
        normal = np.zeros(3)
        for a, b in zip(corners, np.roll(corners, -1, axis=0)):  # Newell's normal of a polygon
            normal += np.cross(a, b)
        size = np.linalg.norm(normal)
        normals.append(normal / size if size > 0.0 else normal)
    around: dict = {}
    for k, face in enumerate(faces):
        for a, b in zip(face, face[1:] + face[:1]):
            around.setdefault((min(a, b), max(a, b)), []).append(k)
    kept = [edge for edge, sides in around.items()
            if len(sides) != 2 or float(np.dot(normals[sides[0]], normals[sides[1]])) < 1.0 - tol]
    return points[[a for a, _ in kept]], points[[b for _, b in kept]]


def view_data(host, scene, state: ViewState, numbers=None, title: str = "", tip=None, contours=(), layers=None):
    """The ``View3DData`` of ``scene`` for ``host`` (the window: its display options, its bolt visibility) with the
    visibility of ``state``; ``numbers``, the wedges this view draws (None: all); ``tip(wedge)`` the data tip of a
    wedge; ``contours``, the faces with contours (:func:`contour_layers`); ``layers``, a dictionary filled with the
    bolts (``BoltSegment``) of each layer of bolts, in the order of its segments."""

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
        # decision 61 (R01-08, RF-4): the shotcrete of the perimeter, translucent, in the colour of its innermost layer
        shotcretes = {p.key: p for p in host.document.project.section("support").shotcrete_properties}
        for k, (key, points, polygons) in enumerate(getattr(scene, "shotcrete", ())):
            prop = shotcretes.get(key)
            surfaces.append(Surface3D(f"shotcrete{k}", tr("Shotcrete: {name}").format(name=prop.name if prop else key),
                                      points, polygons, paint(prop.colour if prop else "#888888"), SHOTCRETE_OPACITY))
    design_fs = host.document.project.section("analysis").design_fs
    blocks, segments = [], []
    contoured = {c["number"] for c in contours}
    shown_numbers = []
    valued = any(w.number in contoured and w.drawable and (numbers is None or w.number in numbers)
                 for w in scene.wedges)  # whether this view has contours
    for wedge in scene.wedges:
        if not wedge.drawable or (numbers is not None and wedge.number not in numbers):
            continue
        colour = wedge_colour(wedge.number) if wedge.valid else theme_color("separator")
        polygons, colours = list(wedge.faces), list(face_colours(wedge, colour, display.joint_colours, grayscale))
        if valued:  # decision 69 (R01-10): the colour of a wedge or of a joint could be read as a value of the legend
            colour, colours = CLIP_GREY, [CLIP_GREY] * len(polygons)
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
    # decision 63 (R01-28, RF-5): without «Show triangles» a view with contours has no edges at all, and a wedge lost
    # its shape where the low colours of the scale meet the background: its own edges, tied to it. Decision 66 (R01-10):
    # also those of the wedges without contours, whose faces have no light either
    if valued and not state.mesh:
        for number in shown_numbers:
            wedge = scene.wedge(number)
            starts, ends = wedge_edges(wedge.vertices, wedge.faces)
            if len(starts):
                segments.append(Segments3D(f"edges{number}", tr("Edges"), starts, ends,
                                           (theme_color("ink"),) * len(starts), EDGE_WIDTH,
                                           block=f"c{number}" if number in contoured else block_key(number)))
    properties = {p.key: p.colour for p in host.document.project.section("support").bolt_properties}
    visibility = host.app.bolt_visibility()
    tied: dict[int, list] = {}
    loose = []
    moving = state.moving_spots and numbers is None and scene.excavation is not None
    for bolt in scene.bolts:
        if not bolt_shown(bolt, visibility, state.bolt_failure):
            continue
        if moving and bolt.key[0] in SPOT_SOURCES:
            continue  # drawn by the layer of the handles (decision 42)
        if bolt.wedge is not None:
            if bolt.wedge in shown_numbers:
                tied.setdefault(bolt.wedge, []).append(bolt)
        elif numbers is None:
            loose.append(bolt)
    from ogr_infrablock.gui.data_tips import bolt_tip

    handles = []
    tips_on = host.app.data_tip_mode() is not DataTipMode.NONE

    def bolt_layer(key: str, bolts: list, block: str | None = None) -> None:
        # change of 2026-12-11: a bolt is chosen with a click (decision 43) and has its data tip (decision 45)
        segments.append(Segments3D(key, tr("Bolts"), [b.start for b in bolts], [b.stop for b in bolts],
                                   tuple(shown_colour(paint(properties.get(b.property, "#000000"))) for b in bolts),
                                   BOLT_WIDTH,
                                   block=block, pickable=True,
                                   tips=tuple(bolt_tip(host, b) for b in bolts) if tips_on else None))
        if layers is not None:
            layers[key] = list(bolts)

    for number, bolts in tied.items():
        bolt_layer(f"bolts{number}", bolts, block_key(number))
    if loose:
        bolt_layer("bolts", loose)
    support_layers(host, scene, state, tied, loose, segments, paint)
    if moving:
        spots = spot_bolts_drawn(host.document.project, scene)
        if spots:
            bolt_layer("spots", spots)
            handles += spot_handles(scene, spots)
    if len(state.measure) >= 2:
        points = np.asarray(state.measure, dtype=float)
        segments.append(Segments3D("measure", tr("Measure"), points[:-1], points[1:], theme_color("accent"), 3.0))
        handles += measure_handles(len(points), state.snap)
    trend = host.document.project.section("excavation").trend
    fields = tuple(layer["field"] for layer in contours if layer["number"] in shown_numbers)
    origin, unit, axes = ruler_data(host, scene)
    return View3DData(tuple(blocks), tuple(surfaces), tuple(segments), (), fields, trend, title, tuple(handles),
                      panel_names(host.document.project), ruler_origin=origin, ruler_unit=unit, ruler_axes=axes)


def support_layers(host, scene, state: ViewState, tied: dict, loose: list, segments: list, paint) -> None:
    """Decision 60 (R01-08, RF-3): when the window asks, the force diagram of each bolt drawn and the cross where each
    bolt that acts leaves its wedge, in layers tied to the wedge of their bolts (they move with it) or loose."""

    from ogr_coreblock.ui.view3d import Segments3D

    if not (state.force_diagrams or state.intersections):
        return
    from ogr_infrablock.core.views.diagrams import bolt_diagrams, intersection_marks

    groups = [(f"{number}", bolts, block_key(number)) for number, bolts in tied.items()]
    if loose:
        groups.append(("", loose, None))
    if state.force_diagrams:
        drawn = [b for _, bolts, _ in groups for b in bolts]
        diagrams = {id(d.bolt): d for d in bolt_diagrams(host.document.project, drawn, scene.frame)}
        for name, bolts, block in groups:
            parts = [diagrams[id(b)].segments() for b in bolts if id(b) in diagrams]
            if not parts:
                continue
            starts = np.vstack([s for s, _, _ in parts])
            ends = np.vstack([e for _, e, _ in parts])
            colours = tuple(paint(FAILURE_COLOURS.get(m, FAILURE_COLOURS["none"])) for _, _, modes in parts
                            for m in modes)
            segments.append(Segments3D(f"diagram{name}", tr("Bolt Force Diagrams"), starts, ends, colours,
                                       DIAGRAM_WIDTH, block=block))
    if state.intersections:
        ink = paint(theme_color("ink"))
        for name, bolts, block in groups:
            marks = intersection_marks(bolts, scene.frame)
            if not marks:
                continue
            starts = np.vstack([s for _, _, s, _ in marks])
            ends = np.vstack([e for _, _, _, e in marks])
            segments.append(Segments3D(f"cross{name}", tr("Bolt–Joint Intersections"), starts, ends,
                                       (ink,) * len(starts), CROSS_WIDTH, block=block))


#: change of 2026-12-11 (2), decision 50: the rulers are drawn with the axis within this of horizontal or vertical (°)
RULER_PLUNGE = 5.0


def ruler_data(host, scene) -> tuple:
    """Decision 49: the origin, the unit and the axes of the rulers: the global origin (the local coordinates of the status
    bar are ``frame @ point``, RF-8), the length unit of the project and the local axes X, Y, Z of spec 003."""

    from ogr_coreblock.units import Quantity

    units = host.units()
    unit = (units.shown(1.0, Quantity.LENGTH), units.symbol(Quantity.LENGTH))
    frame = np.asarray(scene.frame, dtype=float)
    return (0.0, 0.0, 0.0), unit, tuple((name, tuple(frame[k])) for k, name in enumerate("XYZ"))


def rulers_reason(project) -> str:
    """Decision 50: why the rulers cannot be drawn ("" when they can): an axis more than 5° from horizontal or vertical,
    whose ruler would not give the coordinate."""

    from ogr_infrablock.core.excavation.model import axis_of

    _trend, plunge = axis_of(project)
    if abs(plunge) <= RULER_PLUNGE or abs(plunge) >= 90.0 - RULER_PLUNGE:
        return ""
    return tr("The axis plunges {plunge}°: a ruler would not give the coordinate; the status bar does").format(
        plunge=f"{abs(plunge):g}")


def panel_names(project) -> dict:
    """Decision 47 (change of 2026-12-11; the help of the reference program, «Naming of Orthogonal Views»: from 70° of
    plunge «the "front" view becomes the "top" view»): the panel that looks along a steep axis is the plan here, which
    keeps its name; the front looks sideways and is a side view. Decision 64 (R01-28, RF-7): the two side views had the
    same name («Side», as the reference's two): each says where it looks — the front towards the trend of the axis,
    the side towards the trend − 90° (OGR-CoreBlock, ``camera.view_direction``) — and the plan of a shaft says it is
    its section (the text at the top of the view said it and covered the north arrow of the perspective)."""

    from ogr_infrablock.core.excavation.model import axis_of

    trend, plunge = axis_of(project)
    if abs(plunge) < STEEP_PLUNGE:
        return {}
    looking = tr("Side, looking {azimuth}°")
    names = {"front": looking.format(azimuth=_azimuth(trend)), "side": looking.format(azimuth=_azimuth(trend - 90.0))}
    if project.section("analysis").shaft:
        names["plan"] = tr("Plan: section of the shaft")
    return names


def _azimuth(degrees: float) -> str:
    """An azimuth from 0 to 359 as the axis gives it («0», «270», «37.5»)."""

    value = round(float(degrees) % 360.0, 1)
    return f"{0.0 if value == 360.0 else value:g}"


def spot_bolts_drawn(project, scene) -> list:
    """The spot bolts as ``BoltSegment`` of the scene, drawn from the model (decision 42), keyed as the result keys them
    (source, item, 0, 0, end)."""

    from ogr_infrablock.core.views.scene import BoltSegment
    from ogr_infrablock.core.views.spot import spot_segments

    support = project.section("support")
    out = []
    for spot in spot_segments(project, scene):
        if spot.kind == "spot_bolts":
            key = ("spot", spot.index, 0, 0, None)
        else:
            key = ("end_spot", spot.index, 0, 0, support.end_spot_bolts[spot.index].end)
        out.append(BoltSegment(key, spot.property, spot.head, spot.end, None, None,
                               float(np.linalg.norm(spot.end - spot.head))))
    return out


def measure_handles(count: int, snap) -> list:
    """Decision 44: a handle on each point of a measure of ``count`` (2 or 3) points, which snaps to the classes of
    ``snap``: A red, the last blue, and B, with three points, grey, the end of AB and the start of BC."""

    from ogr_coreblock.ui.view3d import Handle3D

    classes = tuple(core for name, core in SNAP_CLASSES.items() if name in snap)
    out = [Handle3D("measureA", (("measure", 0, "start"),), snap=classes, colour=HANDLE_START)]
    if count == 2:
        out.append(Handle3D("measureB", (("measure", 0, "end"),), snap=classes, colour=HANDLE_END))
    else:
        out.append(Handle3D("measureB", (("measure", 0, "end"), ("measure", 1, "start")), snap=classes,
                            colour=HANDLE_MIDDLE))
        out.append(Handle3D("measureC", (("measure", 1, "end"),), snap=classes, colour=HANDLE_END))
    return out


def spot_handles(scene, spots) -> list:
    """Decision 42: for each spot bolt of the layer «spots», its head handle (red), which moves both its ends, on the
    excavation (a bolt of the perimeter) or on the plane of its face (a bolt of an end), and its end handle (blue),
    free."""

    from ogr_coreblock.ui.view3d import Handle3D

    out = []
    axis = np.asarray(scene.frame, dtype=float)[2]
    for k, bolt in enumerate(spots):
        both = (("spots", k, "start"), ("spots", k, "end"))
        if bolt.key[0] == "spot":
            out.append(Handle3D(f"spothead{k}", both, constraint="surface", surface="excavation",
                                colour=HANDLE_START))
        else:
            out.append(Handle3D(f"spothead{k}", both, constraint="plane", plane_point=bolt.start,
                                plane_normal=axis, colour=HANDLE_START))
        out.append(Handle3D(f"spotend{k}", (("spots", k, "end"),), colour=HANDLE_END))
    return out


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


# ------------------------------------------------------------ cameras (decisions 13 and 41)


def set_camera(canvas, key: str, camera, remember: bool = True) -> None:
    """Make ``camera`` the camera of panel ``key`` of ``canvas`` with the public ``set_camera`` of OGR-CoreBlock
    (v0.1.3; change of 2026-12-11, decision 41), the one before kept for «Previous View» if ``remember``; a panel the
    canvas does not have now is left alone."""

    if canvas.camera(key) is None:
        return
    canvas.set_camera(key, camera, remember)


#: the views whose camera follows the azimuth of the front (OGR-CoreBlock 015, ``view_direction``)
TURNING_VIEWS = ("plan", "front", "side", "perspective")


def give_data(widget, data, refit: bool) -> None:
    """Give ``data`` to ``widget``; without ``refit`` the cameras stay as the user left them (decisions 33 and 41).

    Change of 2026-12-11 (2), decision 53: when the trend of the axis changes, the plan, the front, the side and the
    perspective look again along the new axis, as they do when the view is made (the front along the tunnel)."""

    from ogr_coreblock.ui.view3d.camera import standard

    # the trend the cameras look along (OGR-CoreBlock makes them on its first, empty data, looking North)
    oriented = getattr(widget, "oriented_trend", None)
    widget.set_data(data, keep_cameras=not refit)
    if oriented is not None and abs(oriented - data.front_trend) <= 1e-9:
        return
    widget.oriented_trend = data.front_trend
    canvas = widget.canvas
    for key in ("plan", "front", "side", "perspective", "single"):
        camera = canvas.camera(key)
        if camera is None or camera.view not in TURNING_VIEWS:
            continue
        w, h = canvas._panel_size(key)
        set_camera(canvas, key, standard(camera.view, data.front_trend, canvas.frame_points(), w, h), remember=False)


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

    # change of 2026-12-17 (OGR-CoreBlock v0.1.12, RF-39): the first image and the views frame the tunnel with its
    # wedges («frame all»); «Zoom to fit» frames the wedges, «Zoom to fit all» everything again
    widget = View3DWidget(options=View3DOptions(layout=layout, view=view, frame="all",
                                                opacity=host.display().excavation_opacity))
    from ogr_infrablock.gui import view3d_local

    view3d_local.install(widget)  # decisions 65 and 66 (R01-10): until OGR-CoreBlock brings them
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
        self._scene = None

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
                tuple(tuple(p) for p in np.asarray(state.measure, dtype=float).tolist()), state.moving_spots,
                tuple(sorted(state.snap)), state.force_diagrams, state.intersections,
                state.central, tuple(f.key for f in host.wedge_fields()), host.app.data_tip_mode(), current_language(),
                current_theme(), tuple(self.numbers_of(k) and tuple(sorted(self.numbers_of(k)))
                                       for k in range(len(self.views))),
                host.document.project.units)  # change of 2026-12-11 (2): the unit of the rulers

    def refresh(self, force: bool = False) -> None:
        """Give each view its data when something changed, and frame it again only when what it frames did
        (decisions 33 and 41: a bolt moved keeps the cameras); the visibility and the separation are options of the
        views."""

        scene = self.host.scene()
        geometry = (scene.framing(), self._layout_key(scene))
        refit = force or self._geometry_key is None or geometry != self._geometry_key
        look = self.look(scene)
        if refit or look != self._look_key or scene is not self._scene:
            contours = self.host.contour_layers(scene)
            for index, widget in enumerate(self.views):
                layers: dict = {}
                data = view_data(self.host, scene, self.state(), self.numbers_of(index), self.title_of(index, scene),
                                 self.host.wedge_tip, contours, layers)
                widget.bolt_layers = layers  # which bolt each segment is (decision 43)
                # decision 65 (R01-10): where the number of each wedge goes
                widget.canvas.label_points = {block_key(w.number): w.apex for w in scene.wedges if w.apex is not None}
                give_data(widget, data, refit)
        self._geometry_key, self._look_key, self._scene = geometry, look, scene
        self.apply_options()
        self.after_refresh(scene)
        self.refreshed.emit()

    def redraw(self) -> None:
        """Give the views their data again without framing them (a handle let go that changed nothing puts its
        segments back, decision 42)."""

        self._look_key = None
        self.refresh()

    def apply_options(self) -> None:
        """RF-12, RF-14: the wedges hidden and the separation of the window in each view."""

        scene = self.host.scene()
        design_fs = self.host.document.project.section("analysis").design_fs
        for index, widget in enumerate(self.views):
            numbers = self.numbers_of(index)
            state = self.state()
            # RF-17: with contours, the triangles are the edges of the view («Show triangles»)
            edges = state.mesh if state.contour != "none" else True
            # change of 2026-12-11 (2), decisions 50, 51: the rulers, as the window says and the axis allows
            rulers = state.rulers and not rulers_reason(self.host.document.project)
            options = replace(widget.options(), hidden=hidden_keys(scene, state, design_fs, numbers),
                              separation=state.separation, opacity=self.host.display().excavation_opacity,
                              show_edges=edges, show_rulers=rulers)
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
    """The text at the top of a 3D view: why there are no wedges (decision 12; that the plan shows the section of a
    shaft is the name of its plan since decision 64)."""

    if scene.excavation is None:
        return tr("Draw the opening section")
    if not scene.computed:
        return tr("The wedges are not computed: use Compute (F9) or Auto Compute")
    # decision 64 (R01-28, RF-7): a shaft says it in the name of its plan (``panel_names``)
    return ""


__all__ = ["View3DPage", "Wedges3DPage", "ViewState", "view_data", "hidden_keys", "grey", "WEDGE_VISIBILITY",
           "WEDGE_VISIBILITY_TEXTS", "set_camera", "reset_rotation", "north_up", "number_of", "block_key",
           "scene_title"]
