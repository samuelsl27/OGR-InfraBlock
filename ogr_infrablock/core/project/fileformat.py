# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The project file, ``.ogrib`` (spec 001, RF-6 to RF-11; plan, «Fichero» and «Guardado atómico»).

Strict JSON (RFC 8259: no ``NaN`` nor ``Infinity``), UTF-8 written as is, indented by 2, keys in the
fixed order the code writes them, a final newline: opening and saving an unchanged file gives the
same bytes. The envelope::

    {"format": "ogrib", "format_version": 1,
     "written_by": {"program": …, "ogr_coreblock": …},
     "units": "metric_kpa",
     "model": {<one key per registered section, in their order>},
     "results": {<analysis>: {"model_fingerprint", "program", "ogr_coreblock", "data"}},
     "window": {"view": <the view the window showed when it was saved>}}

The block ``window`` (version 17; spec 001, decision 63, R01-11) is no part of the model: it is not in its fingerprint
nor in its history, and changing it does not make the project modified.

The values of the model are internal units. In the results, a value that is not finite is written as
the text ``"inf"``, ``"-inf"`` or ``"nan"`` and read back as the number (RF-7; as OGR-Core writes
the arguments of its messages); in the model it is an error. A field this version does not know, or
one that is missing, is refused by its path (decision 27), and so is a later format version.

Each spec that adds a section raises :data:`CURRENT_VERSION` and registers in :data:`MIGRATIONS` the
step from the previous version (the missing section takes its defaults), with its sample file in
``tests/data/`` (RF-8; decision 33).
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Collection, Mapping

from ogr_infrablock.core.messages import TYPE_NAMES, FieldError, ProjectError, Term, say
from ogr_infrablock.core.project.compute import ANALYSES, Result
from ogr_infrablock.core.project.model import Project
from ogr_infrablock.core.project.sections import (
    SECTIONS,
    NonFinite,
    expect_object,
    expect_text,
)

FORMAT = "ogrib"
SUFFIX = ".ogrib"
#: the version this program writes (2: the section of the excavation, spec 002; 3: the settings of the
#: analysis and the data of the excavation, spec 003; 4: the joints, spec 004; 5: the analysis «wedges»,
#: spec 005; 6: the surfaces and planes that bound the wedges, spec 006; 7: the water of the joint properties and
#: the grid of water pressures, spec 007; 8: the field stress, spec 008; 9: the support, spec 009; 10: the continuity of
#: the joint properties, the limits of the scaling and the filters, spec 010; 11: the display options and the
#: annotations, spec 011; 12: the probabilistic analysis, its variables and the options of its view, spec 012; 13: the
#: settings of the sweep of orientations and its result, spec 013; 14: the summary of the project and the settings of the
#: report, spec 014; 15: the volume of a negligible wedge in the data of the excavation, spec 003, decision 20; 16: whether
#: the excavation drains in the grid of water pressures, spec 007, decision 24; 17: the view the window was saved in,
#: spec 001, decision 63; 18: the angle of an image annotation, spec 011, decision 71)
CURRENT_VERSION = 18
#: spec 001, decision 63: the block ``window`` of a file that has none
DEFAULT_WINDOW = {"view": "section"}


def _add_the_section(document: dict) -> dict:
    """1 → 2 (spec 002, RF-37): a file of version 1 has no section; it takes the default one, as
    every part that is missing (spec 001, RF-8)."""

    model = document.get("model")
    if isinstance(model, dict) and "section" not in model:
        part = SECTIONS["section"]
        document["model"] = {**model, "section": part.write(part.default())}
    return document


def _add_the_excavation(document: dict) -> dict:
    """2 → 3 (spec 003, RF-27): a file of version 2 has no settings of the analysis nor data of the
    excavation; they take their defaults (spec 001, RF-8)."""

    model = document.get("model")
    if isinstance(model, dict):
        added = {key: SECTIONS[key].write(SECTIONS[key].default()) for key in ("analysis", "excavation")
                 if key not in model}
        document["model"] = {**model, **added}
    return document


def _add_the_joints(document: dict) -> dict:
    """3 → 4 (spec 004, RF-32): a file of version 3 has no joints; it takes the default ones (three joints,
    the combination 1-2-3 and «Joint Property 1»), as every part that is missing (spec 001, RF-8)."""

    model = document.get("model")
    if isinstance(model, dict) and "joints" not in model:
        part = SECTIONS["joints"]
        document["model"] = {**model, "joints": part.write(part.default())}
    return document


def _add_the_wedges(document: dict) -> dict:
    """4 → 5 (spec 005, RF-21): the analysis «wedges» is active in a file of version 4, as in a new project
    (spec 001, RF-8). It is added only where it is registered: the tests of spec 001 run with analyses of
    their own."""

    model = document.get("model")
    settings = model.get("settings") if isinstance(model, dict) else None
    analyses = settings.get("analyses") if isinstance(settings, dict) else None
    if isinstance(analyses, dict) and "wedges" in ANALYSES and "wedges" not in analyses:
        document["model"] = {**model, "settings": {**settings, "analyses": {**analyses, "wedges": True}}}
    return document


def _add_the_boundaries(document: dict) -> dict:
    """5 → 6 (spec 006, RF-27): a file of version 5 has no surfaces nor planes; it takes the default part
    (none of them), as every part that is missing (spec 001, RF-8)."""

    model = document.get("model")
    if isinstance(model, dict) and "boundaries" not in model:
        part = SECTIONS["boundaries"]
        document["model"] = {**model, "boundaries": part.write(part.default())}
    return document


def _add_the_water(document: dict) -> dict:
    """6 → 7 (spec 007, RF-19): the joint properties of a file of version 6 have no water: each takes «none»
    (the defaults of every type); and the file has no grid of pressures: it takes the default part (no points)."""

    from ogr_infrablock.core.water.model import WaterPressure, write_water

    model = document.get("model")
    if not isinstance(model, dict):
        return document
    joints = model.get("joints")
    properties = joints.get("properties") if isinstance(joints, dict) else None
    if isinstance(properties, list):
        dry = write_water(WaterPressure())
        joints = {**joints, "properties": [{**item, "water": dict(dry)} if isinstance(item, dict) and "water" not in item
                                           else item for item in properties]}
        model = {**model, "joints": joints}
    if "water" not in model and "water" in SECTIONS:
        part = SECTIONS["water"]
        model = {**model, "water": part.write(part.default())}
    document["model"] = model
    return document


def _add_the_stress(document: dict) -> dict:
    """7 → 8 (spec 008, RF-21): a file of version 7 has no field stress; it takes the default part (not used), as
    every part that is missing (spec 001, RF-8)."""

    model = document.get("model")
    if isinstance(model, dict) and "stress" not in model and "stress" in SECTIONS:
        part = SECTIONS["stress"]
        document["model"] = {**model, "stress": part.write(part.default())}
    return document


def _add_the_support(document: dict) -> dict:
    """8 → 9 (spec 009, RF-32): a file of version 8 has no support: it takes the default part (the two default
    properties, nothing installed); and its field stress takes the pressures as boundary conditions (RF-29), which
    move nothing without pressures."""

    model = document.get("model")
    if not isinstance(model, dict):
        return document
    if "support" not in model and "support" in SECTIONS:
        part = SECTIONS["support"]
        model = {**model, "support": part.write(part.default())}
    stress = model.get("stress")
    if isinstance(stress, dict) and "pressures_as_boundary" not in stress:
        model = {**model, "stress": {**stress, "pressures_as_boundary": True}}
    document["model"] = model
    return document


def _add_the_scaling(document: dict) -> dict:
    """9 → 10 (spec 010, RF-17): the joint properties of a file of version 9 are infinitely continuous (5 m kept for
    when they are not); the file has no limits of the scaling nor filters: it takes the default parts (none)."""

    from ogr_infrablock.core.joints.model import Continuity, write_continuity

    model = document.get("model")
    if not isinstance(model, dict):
        return document
    joints = model.get("joints")
    properties = joints.get("properties") if isinstance(joints, dict) else None
    if isinstance(properties, list):
        infinite = write_continuity(Continuity())
        joints = {**joints, "properties": [{**item, "continuity": dict(infinite)}
                                           if isinstance(item, dict) and "continuity" not in item else item
                                           for item in properties]}
        model = {**model, "joints": joints}
    for key in ("scaling", "filter"):
        if key not in model and key in SECTIONS:
            model = {**model, key: SECTIONS[key].write(SECTIONS[key].default())}
    document["model"] = model
    return document


def _add_the_views(document: dict) -> dict:
    """10 → 11 (spec 011, RF-25): a file of version 10 has no display options nor annotations: it takes the default
    part (the options of the program, no annotation)."""

    model = document.get("model")
    if isinstance(model, dict) and "views" not in model and "views" in SECTIONS:
        document["model"] = {**model, "views": SECTIONS["views"].write(SECTIONS["views"].default())}
    return document


def _add_the_probabilistic(document: dict) -> dict:
    """11 → 12 (spec 012, RF-26): a file of version 11 is deterministic and has no variables: the box of the
    probabilistic analysis unticked, the default part ``probabilistic``, joints and joint properties without
    distributions (the table without statistics, the correlation of c and φ unticked) and the default options of the
    probability view."""

    from ogr_infrablock.core.probabilistic.model import CORRELATION, NO_DIST, write_dist

    model = document.get("model")
    if not isinstance(model, dict):
        return document
    model = dict(model)
    settings = model.get("settings")
    if isinstance(settings, dict) and isinstance(settings.get("analyses"), dict) and "probabilistic" in ANALYSES:
        model["settings"] = {**settings, "analyses": {**settings["analyses"], "probabilistic": False}}
    if "probabilistic" not in model and "probabilistic" in SECTIONS:
        model["probabilistic"] = SECTIONS["probabilistic"].write(SECTIONS["probabilistic"].default())
    joints = model.get("joints")
    if isinstance(joints, dict):
        none = write_dist(NO_DIST)
        joints = {**joints, "statistics": {"method": "none", "fisher_option": "std"}}
        if isinstance(joints.get("joints"), list):
            joints["joints"] = [{**j, "dispersion": None, "dip_stats": dict(none), "dip_direction_stats": dict(none)}
                                if isinstance(j, dict) else j for j in joints["joints"]]
        if isinstance(joints.get("properties"), list):
            joints["properties"] = [{**p, "distributions": {}, "correlate": False, "correlation": CORRELATION}
                                    if isinstance(p, dict) else p for p in joints["properties"]]
        model["joints"] = joints
    views = model.get("views")
    if isinstance(views, dict) and "probability" not in views:
        from ogr_infrablock.core.views.model import ProbabilityDisplay, write_probability

        model["views"] = {**views, "probability": write_probability(ProbabilityDisplay())}
    document["model"] = model
    return document


def _add_the_orientation(document: dict) -> dict:
    """12 → 13 (spec 013, decision 28): a file of version 12 has no settings of the sweep of orientations: the default
    part. The analysis on demand has no box: the settings do not change."""

    model = document.get("model")
    if isinstance(model, dict) and "orientation" not in model and "orientation" in SECTIONS:
        document["model"] = {**model, "orientation": SECTIONS["orientation"].write(SECTIONS["orientation"].default())}
    return document


def _add_the_report(document: dict) -> dict:
    """13 → 14 (spec 014, decision 30): a file of version 13 has no summary of the project nor settings of the report:
    the default parts (an empty summary; every heading, the default wedge data, no image)."""

    model = document.get("model")
    if isinstance(model, dict):
        added = {key: SECTIONS[key].write(SECTIONS[key].default()) for key in ("summary", "report")
                 if key not in model and key in SECTIONS}
        document["model"] = {**model, **added}
    return document


def _add_the_negligible_volume(document: dict) -> dict:
    """14 → 15 (R01-04 of the first review; spec 003, decision 20): the data of the excavation of a file of version 14
    have no volume of a negligible wedge: it takes the default, 1e-4 m³. Its results were computed with 1e-9 m³ and
    no longer belong to the model (the fingerprint of the excavation carries the volume: spec 001, RF-12)."""

    from ogr_infrablock.core.excavation.model import NEGLIGIBLE_VOLUME

    model = document.get("model")
    excavation = model.get("excavation") if isinstance(model, dict) else None
    if isinstance(excavation, dict) and "negligible_volume" not in excavation:
        document["model"] = {**model, "excavation": {**excavation, "negligible_volume": NEGLIGIBLE_VOLUME}}
    return document


def _add_the_drained_grid(document: dict) -> dict:
    """15 → 16 (R01-20 of the first review; spec 007, decision 24): the grid of water pressures of a file of version 15
    does not say whether the excavation drains: it does not, as it was taken until then. Its fingerprint and its results
    do not change (only a ticked box is in the fingerprint)."""

    model = document.get("model")
    water = model.get("water") if isinstance(model, dict) else None
    grid = water.get("grid") if isinstance(water, dict) else None
    if isinstance(grid, dict) and "drained" not in grid:
        document["model"] = {**model, "water": {**water, "grid": {**grid, "drained": False}}}
    return document


def _add_the_window(document: dict) -> dict:
    """16 → 17 (R01-11 of the first review; spec 001, decision 63): a file of version 16 does not say the view it was
    saved in: the section, the view every file opened in until then."""

    if "window" not in document:
        document["window"] = dict(DEFAULT_WINDOW)
    return document


def _add_the_angle_of_the_images(document: dict) -> dict:
    """17 → 18 (R01-35 of the first review; spec 011, decision 71): the images of a file of version 17 are not turned."""

    model = document.get("model")
    views = model.get("views") if isinstance(model, dict) else None
    items = views.get("annotations") if isinstance(views, dict) else None
    if isinstance(items, list):
        turned = [{**item, "image": {**item["image"], "angle": 0.0}}
                  if isinstance(item, dict) and isinstance(item.get("image"), dict) and "angle" not in item["image"]
                  else item for item in items]
        document["model"] = {**model, "views": {**views, "annotations": turned}}
    return document


def read_window(data: Any, path: str = "window") -> dict:
    """The block ``window``: an object with the key ``view``, one of the views of the window."""

    from ogr_infrablock.core.views.model import VIEW_KEYS

    data = expect_object(data, path, ("view",))
    where = path + ".view"
    view = expect_text(data["view"], where)
    if view not in VIEW_KEYS:
        raise FieldError("field.choice", where, found=view, allowed=", ".join(VIEW_KEYS))
    return {"view": view}


#: version n → the step that turns a file of version n into one of version n + 1
MIGRATIONS: dict[int, Callable[[dict], dict]] = {1: _add_the_section, 2: _add_the_excavation, 3: _add_the_joints,
                                                 4: _add_the_wedges, 5: _add_the_boundaries, 6: _add_the_water,
                                                 7: _add_the_stress, 8: _add_the_support, 9: _add_the_scaling,
                                                 10: _add_the_views, 11: _add_the_probabilistic,
                                                 12: _add_the_orientation, 13: _add_the_report,
                                                 14: _add_the_negligible_volume, 15: _add_the_drained_grid,
                                                 16: _add_the_window, 17: _add_the_angle_of_the_images}

_ENVELOPE = ("format", "format_version", "written_by", "units", "model", "results", "window")
_RESULT = ("model_fingerprint", "program", "ogr_coreblock", "data")
_NON_FINITE = {"inf": math.inf, "-inf": -math.inf, "nan": math.nan}


@dataclass(frozen=True)
class Loaded:
    """What a file gave: the project, its stored results, the version it was converted from (None
    when it was current), who wrote it and (spec 001, decision 63) the block ``window``."""

    project: Project
    results: Mapping[str, Result]
    converted_from: int | None
    written_by: Mapping[str, str]
    window: Mapping[str, str] = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        if self.window is None:
            object.__setattr__(self, "window", dict(DEFAULT_WINDOW))


# ------------------------------------------------------------ writing (RF-6, RF-7)


def _encode(value: Any) -> Any:
    if isinstance(value, float) and not math.isfinite(value):
        return "nan" if math.isnan(value) else ("inf" if value > 0 else "-inf")
    if isinstance(value, Mapping):
        return {k: _encode(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_encode(v) for v in value]
    return value


def to_bytes(project: Project, results: Mapping[str, Result], program: str, core: str,
             window: Mapping[str, str] | None = None) -> bytes:
    """The file of ``project`` and its results (only those computed without error); ``window``, the block of the view
    it was saved in (spec 001, decision 63; None: the section)."""

    document = {
        "format": FORMAT,
        "format_version": CURRENT_VERSION,
        "written_by": {"program": program, "ogr_coreblock": core},
        "units": project.units,
        "model": {key: SECTIONS[key].write(value) for key, value in project.sections.items()},
        "results": {key: {"model_fingerprint": r.model_fingerprint, "program": r.program,
                          "ogr_coreblock": r.ogr_coreblock, "data": _encode(dict(r.data))}
                    for key, r in results.items() if r.data is not None and r.error is None},
        "window": read_window(dict(window) if window is not None else dict(DEFAULT_WINDOW)),
    }
    text = json.dumps(document, indent=2, ensure_ascii=False, allow_nan=False)
    return (text + "\n").encode("utf-8")


# ------------------------------------------------------------ reading (RF-8, RF-9)


def _decode(value: Any, path: str) -> Any:
    if isinstance(value, NonFinite):
        raise FieldError("field.not_finite", path, found=value.literal)
    if isinstance(value, str) and value in _NON_FINITE:
        return _NON_FINITE[value]
    if isinstance(value, dict):
        return {k: _decode(v, f"{path}.{k}") for k, v in value.items()}
    if isinstance(value, list):
        return [_decode(v, f"{path}[{i}]") for i, v in enumerate(value)]
    return value


def parse(data: bytes) -> Any:
    """The JSON of a file, with ``NaN`` and ``Infinity`` kept as :class:`NonFinite` so that the
    field that holds one is named (RF-9)."""

    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ProjectError(say("file.not_text")) from exc
    try:
        return json.loads(text, parse_constant=NonFinite)
    except json.JSONDecodeError as exc:
        raise ProjectError(say("file.not_json", detail=f"line {exc.lineno}, column {exc.colno}: {exc.msg}")) from exc


def _upgrade(document: dict) -> tuple[dict, int | None]:
    version = document.get("format_version")
    if isinstance(version, bool) or not isinstance(version, int) or version < 0:
        raise FieldError("field.version", "format_version", found=json.dumps(version, default=str))
    if version > CURRENT_VERSION:
        raise ProjectError(say("file.newer", found=version, current=CURRENT_VERSION))
    if version == CURRENT_VERSION:
        return document, None
    start = version
    while version < CURRENT_VERSION:
        step = MIGRATIONS.get(version)
        if step is None:
            raise ProjectError(say("file.no_conversion", found=version))
        document = step(dict(document))
        version += 1
        document["format_version"] = version
    return document, start


def from_document(document: Any, unit_keys: Collection[str]) -> Loaded:
    """The project of a parsed file. ``unit_keys``: the keys of the unit systems of OGR-CoreBlock
    012, which the API gives (this layer does not import the units: RF-4)."""

    if not isinstance(document, dict) or document.get("format") != FORMAT:
        raise ProjectError(say("file.not_project"))
    document, converted_from = _upgrade(document)
    # the envelope: its fields have no parent, so their path is their name
    for key in document:
        if key not in _ENVELOPE:
            raise FieldError("field.unknown", key)
    for key in _ENVELOPE:
        if key not in document:
            raise FieldError("field.missing", key)
    written = expect_object(document["written_by"], "written_by", ("program", "ogr_coreblock"))
    written_by = {k: expect_text(written[k], f"written_by.{k}") for k in ("program", "ogr_coreblock")}
    units = expect_text(document["units"], "units")
    if units not in unit_keys:
        raise FieldError("field.choice", "units", found=units, allowed=", ".join(unit_keys))
    model = expect_object(document["model"], "model", tuple(SECTIONS))
    sections = {key: section.read(model[key], f"model.{key}") for key, section in SECTIONS.items()}
    stored = expect_object(document["results"], "results", (), tuple(ANALYSES))
    results = {}
    for key, value in stored.items():
        path = f"results.{key}"
        value = expect_object(value, path, _RESULT)
        stamp = [expect_text(value[k], f"{path}.{k}") for k in _RESULT[:3]]
        data = _decode(value["data"], f"{path}.data")
        if not isinstance(data, dict):
            raise FieldError("field.type", f"{path}.data", expected=Term(TYPE_NAMES[dict]), found=Term(TYPE_NAMES.get(type(data), type(data).__name__)))
        results[key] = Result(*stamp, data=data)
    window = read_window(document["window"])
    return Loaded(Project(units, sections), results, converted_from, written_by, window)


def from_bytes(data: bytes, unit_keys: Collection[str]) -> Loaded:
    return from_document(parse(data), unit_keys)


# ------------------------------------------------------------ the disk (RF-10, RF-11)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_file(path: Path) -> bytes:
    try:
        return Path(path).read_bytes()
    except OSError as exc:
        raise ProjectError(say("file.cannot_read", name=Path(path).name, reason=exc.strerror or str(exc))) from exc


def on_disk_digest(path: Path) -> str | None:
    """The SHA-256 of what is on disk now, or None when there is nothing there."""

    try:
        return digest(Path(path).read_bytes())
    except OSError:
        return None


def changed_on_disk(path: Path, remembered: str | None) -> bool:
    """RF-11: the file is there and is not what was read or written last (by content: a copy or a
    synchronised folder can change its date without changing it)."""

    now = on_disk_digest(path)
    return now is not None and remembered is not None and now != remembered


def write_file(path: Path, data: bytes) -> str:
    """RF-10: write a temporary file in the same folder and replace the old one with it, so a
    failure leaves the old file as it was. Returns the digest of what was written."""

    path = Path(path)
    handle, temporary = None, None
    try:
        handle, temporary = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
        with os.fdopen(handle, "wb") as out:
            handle = None
            out.write(data)
            out.flush()
            os.fsync(out.fileno())
        os.replace(temporary, path)
        temporary = None
    except OSError as exc:
        raise ProjectError(say("file.cannot_write", name=path.name, reason=exc.strerror or str(exc))) from exc
    finally:
        if handle is not None:
            os.close(handle)
        if temporary is not None and os.path.exists(temporary):
            os.remove(temporary)
    return digest(data)
