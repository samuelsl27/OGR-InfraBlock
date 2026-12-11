# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The random variables of a project and the project of a sample (spec 012, RF-4 to RF-8, RF-19; plan, «Las
variables de un proyecto»).

A :class:`Variable` is one random datum of the model, or the orientation of a joint (two columns): its name, its
columns, the English text of each (with its fields, the window translates it), the quantity of each (OGR-CoreBlock
012, None without unit), its variable of OGR-CoreBlock 010 and the path of its distribution in the model. The names of
the columns are stable (decision 6): ``J1.dip`` and ``J1.dip_direction`` (a joint), ``property:p1:friction_angle`` (a
datum of a joint property), ``bolt:bolt1:tensile_capacity``, ``shotcrete:shotcrete1:thickness``, ``stress:sigma1`` and
``offset:2`` (the random offset of the second perimeter pattern, RF-7).

Only what acts is a variable (decision 14): the joints of the combination (all, when every combination is computed)
and their properties, the bolt and shotcrete properties some installed support uses, the field stress when it is used
(σ1–σ3 of a constant field, K_H and K_h of a gravitational one, ν), the parameters of the model chosen and of the type
of bolt. A distribution whose limits leave the range of its datum refuses the calculation by its path (RF-8).

Values are internal: degrees, kPa, kN, kN/m, m, kN/m³.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Any

import numpy as np
from ogr_coreblock.statistics import Correlation, Distribution, FisherVariable, PlaneVariable, RandomVariable, \
    Sampling, fisher_k
from ogr_coreblock.strength import MODELS
from ogr_coreblock.support import BOLT_PARAMETERS, BOLT_TYPES, BoltType

from ogr_infrablock.core.joints.combinations import all_combinations
from ogr_infrablock.core.joints.model import CONTINUITY_KEY, DISTRIBUTION_KEYS, WATER_KEY, WAVINESS_KEY, datum_range
from ogr_infrablock.core.messages import FieldError, say
from ogr_infrablock.core.probabilistic.model import BOLT_KEYS, SHOTCRETE_KEYS, STRESS_KEYS, Dist, check_dist

#: the English names of the data of a joint property (decision 9; texts of the interface)
PROPERTY_NAMES = {"cohesion": "Cohesion", "friction_angle": "Friction angle", "tensile_strength": "Tensile strength",
                  "jrc": "JRC", "jcs": "JCS", "residual_friction_angle": "Residual friction angle", "a": "a",
                  "b": "b", "d": "d", WAVINESS_KEY: "Waviness", WATER_KEY: "Water pressure",
                  CONTINUITY_KEY: "Continuity"}
#: the quantity of each (the a of the power curve has a compound unit: shown as it is, decision 37)
PROPERTY_QUANTITIES = {"cohesion": "stress", "friction_angle": None, "tensile_strength": "stress", "jrc": None,
                       "jcs": "stress", "residual_friction_angle": None, "a": None, "b": None, "d": None,
                       WAVINESS_KEY: None, WATER_KEY: "stress", CONTINUITY_KEY: "length"}
#: the angles among them (degrees, no unit of the system)
ANGLES = ("friction_angle", "residual_friction_angle", WAVINESS_KEY)
BOLT_NAMES = {"tensile_capacity": "Tensile capacity", "plate_capacity": "Plate capacity",
              "anchor_capacity": "Anchor capacity", "bond_strength": "Bond strength"}
BOLT_QUANTITIES = {"tensile_capacity": "force", "plate_capacity": "force", "anchor_capacity": "force",
                   "bond_strength": "force_per_length"}
SHOTCRETE_NAMES = {"strength": "Shotcrete strength", "thickness": "Thickness", "unit_weight": "Unit weight"}
SHOTCRETE_QUANTITIES = {"strength": "stress", "thickness": "length", "unit_weight": "unit_weight"}
STRESS_NAMES = {"sigma1": "Sigma 1", "sigma2": "Sigma 2", "sigma3": "Sigma 3", "major_ratio": "Major horizontal ratio",
                "minor_ratio": "Minor horizontal ratio", "poisson": "Poisson's ratio"}
STRESS_QUANTITIES = {"sigma1": "stress", "sigma2": "stress", "sigma3": "stress", "major_ratio": None,
                     "minor_ratio": None, "poisson": None}
#: the index of each bolt datum among the six parameters of OGR-CoreBlock 008
BOLT_INDEX = {key: [p.key for p in BOLT_PARAMETERS].index(key) for key in BOLT_KEYS}
#: decision 38: a Fisher deviation above this (degrees) is warned of
WIDE_FISHER = 40.0


def column(*parts: str) -> str:
    """The name of a column of the samples (see the module): its parts joined by colons, a key never shown."""

    return ":".join(parts)


def joint_name(number: int) -> str:
    """The name of the variable of the orientation of joint ``number`` («J1»), the prefix of its two columns."""

    return "J" + str(number)


def term(text: str) -> dict:
    """A field of a text that is itself a text of the interface (the window translates it)."""

    return {"term": text}


@dataclass(frozen=True)
class Variable:
    """One random variable (see the module): ``columns`` and, for each, its ``texts`` ({"template", "fields"}) and
    ``quantities``; ``sampling``, the variable of OGR-CoreBlock 010; ``path``, where its distribution is in the model."""

    name: str
    columns: tuple[str, ...]
    texts: tuple[dict, ...]
    quantities: tuple[str | None, ...]
    sampling: Any
    path: str

    @property
    def fisher(self) -> bool:
        return isinstance(self.sampling, FisherVariable)


def _scalar(name: str, dist: Dist, mean: float, text: dict, quantity: str | None, path: str) -> Variable:
    return Variable(name, (name,), (text,), (quantity,),
                    RandomVariable(name, int(dist.distribution), dist.params(mean)), path)


def _text(template: str, **fields) -> dict:
    return {"template": template, "fields": fields}


def _kind(dist: Dist) -> int:
    return int(dist.distribution) if not dist.fixed else int(Distribution.NONE)


# ------------------------------------------------------------ what acts


def joints_in_use(project) -> tuple[int, ...]:
    """The numbers of the joints the calculation uses: those of the combination, or every one when every combination is
    computed (RF-11)."""

    joints = project.section("joints")
    if project.section("probabilistic").all_combinations:
        return tuple(range(1, joints.count + 1))
    return tuple(joints.combination)


def combinations_in_use(project) -> tuple[tuple[int, int, int], ...]:
    """RF-11: the combinations computed: that of the project, or every combination of three joints."""

    joints = project.section("joints")
    if project.section("probabilistic").all_combinations:
        return tuple(tuple(c) for c in all_combinations(joints.count))
    return (tuple(joints.combination),)


def used_bolt_properties(project) -> tuple[str, ...]:
    """The keys of the bolt properties some installed bolt uses (decision 14, «Show only used»)."""

    support = project.section("support")
    keys = [item.property for kind in ("patterns", "spot_bolts", "end_patterns", "end_spot_bolts")
            for item in support.items(kind)]
    return tuple(dict.fromkeys(keys))


def used_shotcrete_properties(project) -> tuple[str, ...]:
    support = project.section("support")
    keys = [layer.property for layer in support.shotcrete_layers] + list(support.end_shotcrete)
    return tuple(dict.fromkeys(keys))


def bolt_keys_of(kind: BoltType) -> tuple[str, ...]:
    """Decision 11: the data of a type of bolt that may be random: its slots among tensile, plate, anchor and bond."""

    slots = BOLT_TYPES[kind].slots
    return tuple(key for key in BOLT_KEYS if BOLT_INDEX[key] in slots)


def stress_keys_of(field_stress) -> tuple[str, ...]:
    """Decision 11: σ1–σ3 of a constant field, K_H and K_h of a gravitational one, and ν; none when it is not used."""

    from ogr_infrablock.core.stress.model import CONSTANT

    if not field_stress.use:
        return ()
    if field_stress.type == CONSTANT:
        return ("sigma1", "sigma2", "sigma3", "poisson")
    return ("major_ratio", "minor_ratio", "poisson")


#: RF-8: why a datum cannot be random (English texts of the interface)
WHY_NOT = ("The field stress is not used in the analysis", "This datum is not of the type of field stress chosen",
           "There is no such bolt property", "The type of this bolt property does not use this datum",
           "There is no such shotcrete property", "There is no such joint property",
           "The water pressure of this property is not constant", "The continuity of this property is infinite",
           "The strength model of this property does not use this datum")
#: the texts of the columns of the samples (templates with their fields)
COLUMN_TEMPLATES = ("Dip (J{joint})", "Dip Direction (J{joint})", "{datum} ({property})",
                    "Bolt offset (pattern {pattern})", "{datum}")


def why_not(project, area: str, key: str, datum: str) -> str | None:
    """RF-8: why datum ``datum`` of the ``area`` property ``key`` (``stress``: no key) cannot be random, as an English
    text of the interface, or None when it can."""

    if area == "stress":
        stress = project.section("stress")
        if not stress.use:
            return "The field stress is not used in the analysis"
        if datum not in stress_keys_of(stress):
            return "This datum is not of the type of field stress chosen"
        return None
    if area == "bolts":
        support = project.section("support")
        prop = next((p for p in support.bolt_properties if p.key == key), None)
        if prop is None:
            return "There is no such bolt property"
        if datum not in bolt_keys_of(prop.kind):
            return "The type of this bolt property does not use this datum"
        return None
    if area == "shotcrete":
        support = project.section("support")
        return None if any(p.key == key for p in support.shotcrete_properties) else "There is no such shotcrete property"
    prop = next((p for p in project.section("joints").properties if p.key == key), None)
    if prop is None:
        return "There is no such joint property"
    if datum == WATER_KEY and prop.datum(WATER_KEY) is None:
        return "The water pressure of this property is not constant"
    if datum == CONTINUITY_KEY and prop.datum(CONTINUITY_KEY) is None:
        return "The continuity of this property is infinite"
    if prop.datum(datum) is None:
        return "The strength model of this property does not use this datum"
    return None


# ------------------------------------------------------------ the range of a datum (RF-8, decision 14)


def check_variable(project, area: str, key: str, datum: str, dist: Dist, path: str) -> None:
    """RF-8: refuse by ``path`` a distribution of datum ``datum`` of the ``area`` property ``key`` (``stress``: no key)
    whose limits leave the range of the datum: capacities ≥ 0; thickness, strength and unit weight of a shotcrete > 0;
    ratios ≥ 0; 0 ≤ ν < 0.5; any σ."""

    if area == "bolts":
        prop = project.section("support").bolt(key)
        check_dist(dist, float(prop.values()[BOLT_INDEX[datum]]), path, 0.0)
    elif area == "shotcrete":
        prop = project.section("support").shotcrete(key)
        check_dist(dist, float(getattr(prop, datum)), path, 0.0, include_minimum=False)
    else:
        mean = _stress_value(project.section("stress"), datum)
        if datum == "poisson":
            check_dist(dist, mean, path, 0.0, 0.5, include_maximum=False)
        elif datum in ("major_ratio", "minor_ratio"):
            check_dist(dist, mean, path, 0.0)
        else:
            check_dist(dist, mean, path)


# ------------------------------------------------------------ the variables (RF-4 to RF-7)


def _joint_variables(project, numbers: tuple[int, ...]) -> list[Variable]:
    joints = project.section("joints")
    out = []
    for n in numbers:
        joint = joints.joint(n)
        path = "joints.joints[" + str(n - 1) + "]"
        name = joint_name(n)
        texts = (_text("Dip (J{joint})", joint=n), _text("Dip Direction (J{joint})", joint=n))
        if joints.statistics == "fisher" and joint.dispersion is not None:
            k = joint.dispersion if joints.fisher_option == "k" else float(fisher_k(joint.dispersion).value[0])
            out.append(Variable(name, (name + ".dip", name + ".dip_direction"), texts, (None, None),
                                FisherVariable(name, joint.dip, joint.dip_direction, k), path + ".dispersion"))
        elif joints.statistics == "dip_dip_direction" and not (joint.dip_stats.fixed and joint.dip_direction_stats.fixed):
            check_dist(joint.dip_stats, joint.dip, path + ".dip_stats", 0.0, 90.0)
            check_dist(joint.dip_direction_stats, joint.dip_direction, path + ".dip_direction_stats")
            out.append(Variable(name, (name + ".dip", name + ".dip_direction"), texts, (None, None),
                                PlaneVariable(name, _kind(joint.dip_stats), joint.dip_stats.params(joint.dip),
                                              _kind(joint.dip_direction_stats),
                                              joint.dip_direction_stats.params(joint.dip_direction)),
                                path + ".dip_stats"))
    return out


def _property_variables(project, numbers: tuple[int, ...]) -> tuple[list[Variable], list[Correlation]]:
    joints = project.section("joints")
    used = dict.fromkeys(joints.joint(n).property for n in numbers)
    out, correlations = [], []
    for index, prop in enumerate(joints.properties):
        if prop.key not in used:
            continue
        where = "joints.properties[" + str(index) + "].distributions"
        names = {}
        for key in DISTRIBUTION_KEYS:
            dist = prop.distributions.get(key)
            mean = prop.datum(key)
            if dist is None or dist.fixed or mean is None:
                continue
            check_dist(dist, mean, where + "." + key, *datum_range(prop, key))
            name = column("property", prop.key, key)
            text = _text("{datum} ({property})", datum=term(_property_name(prop, key)), property=prop.name)
            out.append(_scalar(name, dist, mean, text, PROPERTY_QUANTITIES[key], where + "." + key))
            names[key] = name
        # RF-5, decision 10: the correlation of c and φ of Mohr-Coulomb, when both are random
        if prop.correlate and prop.model == "mohr_coulomb" and {"cohesion", "friction_angle"} <= set(names):
            correlations.append(Correlation(names["friction_angle"], names["cohesion"], prop.correlation))
    return out, correlations


def _property_name(prop, key: str) -> str:
    if key == CONTINUITY_KEY:
        return CONTINUITY_NAMES[prop.continuity.kind]
    if key == "cohesion" and prop.model == "power_curve":
        return "c"
    return PROPERTY_NAMES[key]


#: the names of the continuity datum by its kind
CONTINUITY_NAMES = {"persistence": "Persistence", "trace_length": "Trace length", "infinite": "Continuity"}


def _support_variables(project) -> list[Variable]:
    settings = project.section("probabilistic")
    support = project.section("support")
    out = []
    for key in used_bolt_properties(project):
        prop = support.bolt(key)
        values = prop.values()
        for datum, dist in settings.bolts.get(key, {}).items():
            if dist.fixed or datum not in bolt_keys_of(prop.kind):
                continue
            path = ".".join(("probabilistic.variables.bolts", key, datum))
            mean = float(values[BOLT_INDEX[datum]])
            check_variable(project, "bolts", key, datum, dist, path)
            text = _text("{datum} ({property})", datum=term(BOLT_NAMES[datum]), property=prop.name)
            out.append(_scalar(column("bolt", key, datum), dist, mean, text, BOLT_QUANTITIES[datum], path))
    for key in used_shotcrete_properties(project):
        prop = support.shotcrete(key)
        for datum, dist in settings.shotcrete.get(key, {}).items():
            if dist.fixed:
                continue
            path = ".".join(("probabilistic.variables.shotcrete", key, datum))
            mean = float(getattr(prop, datum))
            check_variable(project, "shotcrete", key, datum, dist, path)
            text = _text("{datum} ({property})", datum=term(SHOTCRETE_NAMES[datum]), property=prop.name)
            out.append(_scalar(column("shotcrete", key, datum), dist, mean, text, SHOTCRETE_QUANTITIES[datum], path))
    if settings.random_bolt_offset:  # RF-7, decision 13
        for index, pattern in enumerate(support.patterns, start=1):
            half = pattern.out_of_plane_spacing / 2.0
            name = column("offset", str(index))
            out.append(Variable(name, (name,), (_text("Bolt offset (pattern {pattern})", pattern=index),), ("length",),
                                RandomVariable(name, int(Distribution.UNIFORM), (half, 0.0, half, half)),
                                "probabilistic.random_bolt_offset"))
    return out


def _stress_variables(project) -> list[Variable]:
    settings = project.section("probabilistic")
    stress = project.section("stress")
    out = []
    for datum in stress_keys_of(stress):
        dist = settings.stress.get(datum)
        if dist is None or dist.fixed:
            continue
        path = "probabilistic.variables.stress." + datum
        mean = _stress_value(stress, datum)
        check_variable(project, "stress", "", datum, dist, path)
        out.append(_scalar(column("stress", datum), dist, mean, _text("{datum}", datum=term(STRESS_NAMES[datum])),
                           STRESS_QUANTITIES[datum], path))
    return out


def _stress_value(stress, datum: str) -> float:
    if datum == "poisson":
        return float(stress.poisson)
    if datum in ("major_ratio", "minor_ratio"):
        return float(getattr(stress.gravitational, datum))
    return float(getattr(stress.constant, datum))


def variables(project) -> tuple[list[Variable], list[Correlation]]:
    """RF-4 to RF-7: the random variables of ``project`` that act, in the order joints, joint properties, bolts,
    shotcrete, offsets, field stress, and the correlations of c and φ; a distribution out of the range of its datum
    raises :class:`FieldError` by its path (RF-8)."""

    numbers = joints_in_use(project)
    found = _joint_variables(project, numbers)
    props, correlations = _property_variables(project, numbers)
    return found + props + _support_variables(project) + _stress_variables(project), correlations


def sampling_plan(project, seed: int | None) -> tuple[Sampling, list[Variable]]:
    """The plan of OGR-CoreBlock 010 of ``project`` (RF-2, RF-3) with ``seed`` (None: from the clock) and its
    variables."""

    found, correlations = variables(project)
    settings = project.section("probabilistic")
    return Sampling(tuple(v.sampling for v in found), settings.sampling_method, seed, tuple(correlations)), found


def _distributions(variable: Variable) -> tuple:
    """RF-21: the distribution of each column of a variable ({"kind", "params"}), None for a Fisher orientation (its dip
    alone has no distribution of its own: decision 29)."""

    from ogr_infrablock.core.probabilistic.model import KIND_KEYS

    sampling = variable.sampling
    if isinstance(sampling, RandomVariable):
        return ({"kind": KIND_KEYS[Distribution(sampling.kind)], "params": list(sampling.params)},)
    if isinstance(sampling, PlaneVariable):
        return tuple({"kind": KIND_KEYS[Distribution(kind)], "params": list(params)}
                     for kind, params in ((sampling.dip_kind, sampling.dip_params),
                                          (sampling.dip_direction_kind, sampling.dip_direction_params)))
    return (None, None)


def columns_of(found: list[Variable]) -> list[dict]:
    """The columns of the samples as the result keeps them: name, English text, quantity and distribution."""

    return [{"name": c, "text": t, "quantity": q, "distribution": d} for v in found
            for c, t, q, d in zip(v.columns, v.texts, v.quantities, _distributions(v))]


def warnings_of(project, found: list[Variable]) -> list:
    """Decision 38: what the variables warn of (a very wide Fisher distribution)."""

    joints = project.section("joints")
    out = []
    for variable in found:
        if variable.fisher:
            joint = joints.joint(int(variable.name[1:]))
            deviation = joint.dispersion if joints.fisher_option == "std" else 81.0 / np.sqrt(joint.dispersion)
            if deviation > WIDE_FISHER:
                out.append(say("probabilistic.wide_fisher", joint=variable.name[1:], deviation=f"{deviation:.0f}"))
    return out


# ------------------------------------------------------------ the project of a sample (RF-19, decision 15)


def sample_project(project, columns, values, combination: tuple[int, int, int] | None = None):
    """``project`` with the value of each of ``columns`` in its datum (and, when every combination is computed, the
    ``combination`` of the sample): the model a sample is computed with, as the deterministic one is."""

    by_name = dict(zip(columns, (float(v) for v in values)))
    joints = project.section("joints")
    rows = list(joints.joints)
    props = {p.key: p for p in joints.properties}
    support = project.section("support")
    bolts = {p.key: p for p in support.bolt_properties}
    shotcrete = {p.key: p for p in support.shotcrete_properties}
    patterns = list(support.patterns)
    stress = project.section("stress")
    constant, gravitational = stress.constant, stress.gravitational
    poisson = stress.poisson
    for name, value in by_name.items():
        if name.startswith("J"):
            number, datum = name[1:].split(".")
            index = int(number) - 1
            rows[index] = replace(rows[index], **{datum: value % 360.0 if datum == "dip_direction" else value})
        elif name.startswith("property:"):
            _, key, datum = name.split(":")
            props[key] = _set_property(props[key], datum, value)
        elif name.startswith("bolt:"):
            _, key, datum = name.split(":")
            props_row = list(bolts[key].parameters)
            index = [k for k in BoltType].index(bolts[key].kind)
            row = list(props_row[index])
            row[BOLT_INDEX[datum]] = value
            props_row[index] = tuple(row)
            bolts[key] = replace(bolts[key], parameters=tuple(props_row))
        elif name.startswith("shotcrete:"):
            _, key, datum = name.split(":")
            shotcrete[key] = replace(shotcrete[key], **{datum: value})
        elif name.startswith("offset:"):
            index = int(name.split(":")[1]) - 1
            patterns[index] = replace(patterns[index], offset=value)
        elif name.startswith("stress:"):
            datum = name.split(":")[1]
            if datum == "poisson":
                poisson = value
            elif datum in ("major_ratio", "minor_ratio"):
                gravitational = replace(gravitational, **{datum: value})
            else:
                constant = replace(constant, **{datum: value})
    new_joints = replace(joints, joints=tuple(rows), properties=tuple(props[p.key] for p in joints.properties),
                         combination=tuple(combination) if combination is not None else joints.combination)
    out = project.with_section("joints", new_joints)
    if bolts or shotcrete or patterns:
        out = out.with_section("support", replace(support, bolt_properties=tuple(bolts[p.key] for p in
                                                                                   support.bolt_properties),
                                                  shotcrete_properties=tuple(shotcrete[p.key] for p in
                                                                             support.shotcrete_properties),
                                                  patterns=tuple(patterns)))
    if any(name.startswith("stress:") for name in by_name):
        out = out.with_section("stress", replace(stress, constant=constant, gravitational=gravitational,
                                                 poisson=poisson))
    return out


def _set_property(prop, datum: str, value: float):
    if datum == WAVINESS_KEY:
        return replace(prop, waviness=value)
    if datum == WATER_KEY:
        return replace(prop, water=replace(prop.water, pressure=value))
    if datum == CONTINUITY_KEY:
        return replace(prop, continuity=replace(prop.continuity, value=value))
    names = [p.key for p in MODELS[prop.strength_model].parameters]
    values = list(prop.parameters[prop.model])
    values[names.index(datum)] = value
    return replace(prop, parameters={**prop.parameters, prop.model: tuple(values)})


def deterministic_project(project, columns, values, combination=None):
    """RF-19, decision 26: the model of a sample, deterministic and without distributions."""

    from ogr_infrablock.core.probabilistic.model import NO_DIST, Probabilistic

    sample = sample_project(project, columns, values, combination)
    joints = sample.section("joints")
    plain = replace(joints, statistics="none",
                    joints=tuple(replace(j, dispersion=None, dip_stats=NO_DIST, dip_direction_stats=NO_DIST)
                                 for j in joints.joints),
                    properties=tuple(replace(p, distributions={}, correlate=False) for p in joints.properties))
    settings = sample.section("settings")
    analyses = {**settings.analyses, "probabilistic": False}
    old = sample.section("probabilistic")
    return (sample.with_section("joints", plain)
            .with_section("settings", replace(settings, analyses=analyses))
            .with_section("probabilistic", Probabilistic(old.method, old.samples, old.random_seed, old.seed,
                                                         old.location_scaling, False, False)))


def refuse_empty(found: list[Variable]) -> None:
    """The calculation needs a datum with a distribution (the reference: «at least one input parameter must be defined
    as a random variable»)."""

    if not found:
        raise FieldError("probabilistic.no_variable", "probabilistic")
