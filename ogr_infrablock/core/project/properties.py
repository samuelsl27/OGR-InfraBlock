# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The joint, bolt and shotcrete properties of another project, imported into this one (spec 001, RF-38 to RF-41,
decisions 68 to 71; Revision 01, R01-34).

A property is taken whole: its data and its distributions. Those of a joint property are inside it; those of a bolt or
a shotcrete property are in the part ``probabilistic``, by the key of the property (spec 012, decision 6), and go with
it. Both projects keep internal units, so nothing is converted, whatever units each one shows.

A property whose name the project already has is replaced or added with another name, as the :class:`Choice` says; one
without that answer is refused, never decided here (RF-39). Replacing keeps the key and the place of the property of
the project, so the joints and the support that use it take the new values; adding changes nothing that was there.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any, Collection, Mapping, Sequence

from ogr_infrablock.core.joints.model import write_property
from ogr_infrablock.core.messages import FieldError, ProjectError, Said, say
from ogr_infrablock.core.probabilistic.model import write_dist
from ogr_infrablock.core.probabilistic.variables import check_variable, why_not
from ogr_infrablock.core.project import fileformat
from ogr_infrablock.core.support.model import write_bolt_property, write_shotcrete_property

JOINTS, BOLTS, SHOTCRETE = "joints", "bolts", "shotcrete"
#: the kinds of property, by the keys of the areas of the variables (spec 012), in the order of the interface
KINDS = (JOINTS, BOLTS, SHOTCRETE)
#: RF-39: what to do with a property whose name the project already has
REPLACE, ADD = "replace", "add"
ANSWERS = (REPLACE, ADD)
#: how each property ended (:attr:`Imported.how`)
ADDED, RENAMED, REPLACED, UNCHANGED = "added", "renamed", "replaced", "unchanged"

#: where the properties of each kind are: the part of the model and its field
_PLACE = {JOINTS: ("joints", "properties"), BOLTS: ("support", "bolt_properties"),
          SHOTCRETE: ("support", "shotcrete_properties")}
_WRITE = {JOINTS: write_property, BOLTS: write_bolt_property, SHOTCRETE: write_shotcrete_property}
#: how a new key starts, as those of the editors
_KEY = {JOINTS: "p", BOLTS: "bolt", SHOTCRETE: "shotcrete"}


@dataclass(frozen=True)
class Choice:
    """A property of the other project to import: its kind, its key there and, when the project has one of its name,
    what to do (:data:`ANSWERS`)."""

    kind: str
    key: str
    if_same_name: str | None = None


@dataclass(frozen=True)
class Imported:
    """How a property chosen ended: ``source_key`` in the other project, ``key`` and ``name`` in this one."""

    kind: str
    source_key: str
    key: str
    name: str
    how: str


def read_source(path: str | Path, unit_keys: Collection[str]):
    """The project saved at ``path`` (of any version of the format) and the version it was converted from (None when
    current). Its results are not read: they are most of the file and no property depends on them."""

    document = fileformat.parse(fileformat.read_file(Path(path)))
    if isinstance(document, dict) and "results" in document:
        document = {**document, "results": {}}
    loaded = fileformat.from_document(document, unit_keys)
    return loaded.project, loaded.converted_from


def properties_of(project, kind: str) -> tuple:
    part, field = _PLACE[kind]
    return getattr(project.section(part), field)


def distributions_of(project, kind: str, prop) -> dict:
    """The distributions of ``prop`` that are some, by their datum."""

    if kind == JOINTS:
        found = prop.distributions
    else:
        found = getattr(project.section("probabilistic"), kind).get(prop.key, {})
    return {datum: dist for datum, dist in found.items() if not dist.fixed}


def written(kind: str, prop) -> dict:
    """The property as the file writes it."""

    return _WRITE[kind](prop)


def _content(project, kind: str, prop) -> dict:
    """What makes two properties the same: everything but the key, with only the distributions that are some."""

    data = {**written(kind, prop), "name": prop.name.strip(),
            "distributions": {k: write_dist(d) for k, d in distributions_of(project, kind, prop).items()}}
    del data["key"]
    return data


def namesakes(properties, name: str) -> list:
    """The properties called ``name`` (the names of a project are compared without the spaces around them)."""

    return [p for p in properties if p.name.strip() == name.strip()]


def is_same(project, source, kind: str, prop) -> bool:
    """Whether the project already has ``prop`` of ``source``: one of its name with the same data."""

    mine = _content(source, kind, prop)
    return any(_content(project, kind, other) == mine for other in namesakes(properties_of(project, kind), prop.name))


def free_name(properties, name: str) -> str:
    """RF-39: ``name`` with the first number no property has: «Rough (2)»."""

    number = 2
    while namesakes(properties, f"{name.strip()} ({number})"):
        number += 1
    return f"{name.strip()} ({number})"


def _free_key(properties, kind: str, key: str) -> str:
    taken = {p.key for p in properties}
    number = len(taken) + 1
    while key in taken:
        key = _KEY[kind] + str(number)
        number += 1
    return key


def _users(project, kind: str, key: str) -> tuple[int, ...] | bool:
    """The numbers of the joints that use a joint property; whether the support installed uses one of the others."""

    if kind == JOINTS:
        return tuple(n for n, joint in enumerate(project.section("joints").joints, start=1) if joint.property == key)
    support = project.section("support")
    return key in (support.used_bolts() if kind == BOLTS else support.used_shotcrete())


def _put(project, kind: str, properties, key: str, dists: Mapping[str, Any]):
    """``project`` with ``properties`` of ``kind`` and, for a bolt or a shotcrete one, the distributions of ``key``
    (those a deleted property left under it, or those of the one replaced, go)."""

    part, field = _PLACE[kind]
    project = project.with_section(part, replace(project.section(part), **{field: tuple(properties)}))
    if kind == JOINTS:
        return project
    settings = project.section("probabilistic")
    kept = {k: v for k, v in getattr(settings, kind).items() if k != key}
    if dists:
        kept[key] = dict(dists)
    return project.with_section("probabilistic", replace(settings, **{kind: kept}))


def _check_distributions(project, kind: str, key: str, dists: Mapping[str, Any]) -> None:
    """Spec 012, RF-8: a distribution of a bolt or of a shotcrete that leaves the range of its datum is refused by its
    path (those of a joint property were checked when the file was read)."""

    for datum, dist in dists.items():
        if why_not(project, kind, key, datum) is None:
            check_variable(project, kind, key, datum, dist, ".".join(("probabilistic.variables", kind, key, datum)))


def _water_note(project, prop) -> Said | None:
    """What the water of an imported joint property needs of this project: why it would have none (spec 007, RF-17: the
    unsafe side), or that its elevation is in the coordinates of the other project."""

    from ogr_infrablock.core.water.model import ELEVATION
    from ogr_infrablock.core.water.pressure import water_context

    found = water_context(project).field(prop)
    if isinstance(found, Said):
        return found
    return say("properties.water_elevation", name=prop.name) if prop.water.type == ELEVATION else None


def check_choices(source, choices: Sequence[Choice]) -> None:
    """Each choice names a property of ``source``, once, and an answer there is."""

    seen = set()
    for index, choice in enumerate(choices):
        where = "chosen[" + str(index) + "]"
        if choice.kind not in KINDS:
            raise FieldError("field.choice", where + ".kind", found=str(choice.kind), allowed=", ".join(KINDS))
        keys = [p.key for p in properties_of(source, choice.kind)]
        if choice.key not in keys:
            raise FieldError("field.choice", where + ".key", found=str(choice.key), allowed=", ".join(keys))
        if choice.if_same_name is not None and choice.if_same_name not in ANSWERS:
            raise FieldError("field.choice", where + ".if_same_name", found=str(choice.if_same_name),
                             allowed=", ".join(ANSWERS))
        if (choice.kind, choice.key) in seen:
            raise FieldError("properties.repeated", where)
        seen.add((choice.kind, choice.key))


def import_properties(project, source, choices: Sequence[Choice]):
    """RF-38 to RF-40: ``project`` with the properties of ``source`` chosen, how each one ended (:class:`Imported`)
    and what the user must know of it (messages). Nothing chosen, or a name taken without an answer, is a
    :class:`ProjectError`, and so is replacing a name that several properties of the project have."""

    if not choices:
        raise ProjectError(say("import.nothing"))
    check_choices(source, choices)
    done: list[Imported] = []
    notes: list[Said] = []
    touched: set[tuple[str, str]] = set()  # what this import put: two of the file with one name never cover each other
    for choice in choices:
        kind = choice.kind
        prop = next(p for p in properties_of(source, kind) if p.key == choice.key)
        dists = distributions_of(source, kind, prop)
        properties = list(properties_of(project, kind))
        taken = namesakes(properties, prop.name)
        targets = [p for p in taken if (kind, p.key) not in touched]
        mine = _content(source, kind, prop)
        same = next((p for p in targets if _content(project, kind, p) == mine), None)
        if same is not None and choice.if_same_name != ADD:
            done.append(Imported(kind, prop.key, same.key, same.name, UNCHANGED))
            continue
        if targets and choice.if_same_name is None:
            raise ProjectError(say("properties.same_name", name=prop.name.strip()))
        if targets and choice.if_same_name == REPLACE:
            if len(targets) > 1:
                raise ProjectError(say("properties.several", count=len(targets), name=prop.name.strip()))
            old = targets[0]
            new = replace(prop, key=old.key)
            properties[properties.index(old)] = new
            how = REPLACED
            users = _users(project, kind, old.key)
            if users:
                notes.append(say("properties.used_by_joints", name=new.name, joints=", ".join(f"J{n}" for n in users))
                             if kind == JOINTS else say("properties.used_by_support", name=new.name))
            if distributions_of(project, kind, old) and not dists:
                notes.append(say("properties.distributions_lost", name=new.name))
        else:
            new = replace(prop, key=_free_key(properties, kind, prop.key))
            how = ADDED
            if taken:
                new, how = replace(new, name=free_name(properties, prop.name)), RENAMED
            properties.append(new)
        touched.add((kind, new.key))
        project = _put(project, kind, properties, new.key, dists)
        if kind == JOINTS:
            note = _water_note(project, new)
            if note is not None:
                notes.append(note)
        else:
            _check_distributions(project, kind, new.key, dists)
        done.append(Imported(kind, prop.key, new.key, new.name, how))
    return project, tuple(done), tuple(notes)
