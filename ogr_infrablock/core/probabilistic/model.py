# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The part ``probabilistic`` of the project model and the distribution of a datum (spec 012, RF-2, RF-3, RF-6, RF-7,
RF-11, RF-12, RF-26; plan, «La parte probabilistic»).

A distribution (:class:`Dist`) is the kind of OGR-CoreBlock 010 (``normal``, ``lognormal``…), its standard deviation
and its relative minimum and maximum, the distances from the mean to the limits; its **mean is the value of the
datum** (decision 6 of the spec), so it is not kept. The part keeps the settings of the sampling and the variables
the common editors do not carry (decision 6): those of the bolt properties, of the shotcrete properties (by the key
of their property) and of the field stress::

    {"method": "latin_hypercube", "samples": 10000, "seed": {"random": false, "value": 10116},
     "location_scaling": true, "all_combinations": false, "random_bolt_offset": false,
     "variables": {"bolts": {"bolt1": {"tensile_capacity": {"kind": "normal", "std": 10.0,
                                       "relative_minimum": 30.0, "relative_maximum": 30.0}}},
                   "shotcrete": {}, "stress": {}}}

It is out of the fingerprint of the model: the probabilistic analysis has its own (decision 33). Values are internal
(kN, kPa, m, kN/m³, degrees); a bad value is refused by its path.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any, Mapping

import numpy as np
from ogr_coreblock.orientation import Code
from ogr_coreblock.statistics import DEFAULT_CORRELATION, DEFAULT_SEED, DISTRIBUTIONS, Distribution, \
    SamplingMethod, check_distribution

from ogr_infrablock.core.messages import FieldError
from ogr_infrablock.core.project.sections import expect_bool, expect_choice, expect_number, expect_object

#: the kinds of distribution by the key the file writes (OGR-CoreBlock 010, ``DISTRIBUTIONS``)
KINDS: dict[str, Distribution] = {info.key: kind for kind, info in DISTRIBUTIONS.items()}
KIND_KEYS: dict[Distribution, str] = {kind: key for key, kind in KINDS.items()}
#: RF-2: the methods of sampling by their key
METHODS: dict[str, SamplingMethod] = {"latin_hypercube": SamplingMethod.LATIN_HYPERCUBE,
                                      "monte_carlo": SamplingMethod.MONTE_CARLO}
#: RF-2: the number of samples by default and the most allowed; above the warning one the result warns (decision 38)
DEFAULT_SAMPLES = 10_000
MAX_SAMPLES = 100_000
WARN_SAMPLES = 20_000
#: RF-6 (decision 11): the data of each area that may be random, in their order
BOLT_KEYS = ("tensile_capacity", "plate_capacity", "anchor_capacity", "bond_strength")
SHOTCRETE_KEYS = ("strength", "thickness", "unit_weight")
STRESS_KEYS = ("sigma1", "sigma2", "sigma3", "major_ratio", "minor_ratio", "poisson")
AREAS = ("bolts", "shotcrete", "stress")
#: RF-5: the correlation of cohesion and friction by default (OGR-CoreBlock 010)
CORRELATION = DEFAULT_CORRELATION

_DIST_KEYS = ("kind", "std", "relative_minimum", "relative_maximum")


def _at(path: str, key: str) -> str:
    return path + "." + key


# ------------------------------------------------------------ a distribution (decision 6)


@dataclass(frozen=True)
class Dist:
    """The distribution of a datum without its mean (the datum is the mean): ``kind`` a key of :data:`KINDS`, the
    standard deviation and the relative limits in the internal unit of the datum."""

    kind: str = "none"
    std: float = 0.0
    relative_minimum: float = 0.0
    relative_maximum: float = 0.0

    @property
    def fixed(self) -> bool:
        """Whether it is its mean: «none», or both relative limits 0 (OGR-CoreBlock 010, RF-2)."""

        return self.kind == "none" or (self.relative_minimum == 0.0 and self.relative_maximum == 0.0)

    @property
    def distribution(self) -> Distribution:
        return KINDS[self.kind]

    def params(self, mean: float) -> tuple[float, float, float, float]:
        """The four parameters of OGR-CoreBlock 010 with ``mean``."""

        return float(mean), float(self.std), float(self.relative_minimum), float(self.relative_maximum)

    def limits(self, mean: float) -> tuple[float, float]:
        """The minimum and the maximum it is truncated to."""

        if self.fixed:
            return float(mean), float(mean)
        return float(mean) - self.relative_minimum, float(mean) + self.relative_maximum


NO_DIST = Dist()


def read_dist(data: Any, path: str) -> Dist:
    """A distribution as the file and the API write it, refused by the path of what fails."""

    data = expect_object(data, path, _DIST_KEYS)
    kind = expect_choice(data["kind"], _at(path, "kind"), tuple(KINDS))
    values = []
    for key in _DIST_KEYS[1:]:
        value = expect_number(data[key], _at(path, key))
        if value < 0.0:
            raise FieldError("field.at_least", _at(path, key), minimum=0)
        values.append(value)
    return Dist(kind, *values)


def write_dist(value: Dist) -> dict:
    return {"kind": value.kind, "std": value.std, "relative_minimum": value.relative_minimum,
            "relative_maximum": value.relative_maximum}


def _shown(value: float) -> str:
    return f"{value:g}"


#: the message of each code of OGR-CoreBlock 010 a distribution may give (RF-8, decision 14)
_CODE_MESSAGES = {
    int(Code.STANDARD_DEVIATION_INVALID): "distribution.std",
    int(Code.MEAN_NOT_POSITIVE): "distribution.mean_positive",
    int(Code.TRIANGULAR_MODE_OUTSIDE): "distribution.triangular",
    int(Code.BETA_MOMENTS_INVALID): "distribution.beta",
    int(Code.TRUNCATION_EMPTY): "distribution.empty",
}


def check_dist(value: Dist, mean: float, path: str, minimum: float = -math.inf, maximum: float = math.inf,
               include_minimum: bool = True, include_maximum: bool = True) -> None:
    """RF-8, decision 14: refuse a distribution of a datum of value ``mean`` that OGR-CoreBlock 010 does not define
    (``check_distribution``) or whose limits leave the range of the datum, by ``path``."""

    if value.fixed:
        return
    result = check_distribution(int(value.distribution), np.array(value.params(mean)))
    code = int(np.asarray(result.code).reshape(-1)[0])
    if code != int(Code.OK):
        raise FieldError(_CODE_MESSAGES.get(code, "distribution.invalid"), path, mean=_shown(mean),
                         reason=Code(code).name)
    low, high = value.limits(mean)
    above = low >= minimum if include_minimum else low > minimum
    below = high <= maximum if include_maximum else high < maximum
    if not (above and below):
        raise FieldError("distribution.range", path, low=_shown(low), high=_shown(high), minimum=_shown(minimum),
                         maximum=_shown(maximum))


def read_dists(data: Any, path: str, keys: tuple[str, ...]) -> Mapping[str, Dist]:
    """The distributions of the data ``keys`` by their key (a datum left out has none)."""

    data = expect_object(data, path, (), keys)
    return MappingProxyType({key: read_dist(data[key], _at(path, key)) for key in keys if key in data})


def write_dists(values: Mapping[str, Dist]) -> dict:
    return {key: write_dist(value) for key, value in values.items()}


# ------------------------------------------------------------ the part (RF-2, RF-3, RF-7, RF-11, RF-12)


def _frozen(mapping: Mapping) -> Mapping:
    return MappingProxyType({k: (MappingProxyType(dict(v)) if isinstance(v, Mapping) else v)
                             for k, v in dict(mapping).items()})


@dataclass(frozen=True)
class Probabilistic:
    """The settings of the probabilistic analysis (RF-2, RF-3, RF-7, RF-11, RF-12) and the variables of the bolt
    properties and the shotcrete properties (by the key of their property, then of their datum) and of the field
    stress (by its datum) (RF-6)."""

    method: str = "latin_hypercube"
    samples: int = DEFAULT_SAMPLES
    random_seed: bool = False
    seed: int = DEFAULT_SEED
    location_scaling: bool = True
    all_combinations: bool = False
    random_bolt_offset: bool = False
    bolts: Mapping[str, Mapping[str, Dist]] = field(default_factory=dict)
    shotcrete: Mapping[str, Mapping[str, Dist]] = field(default_factory=dict)
    stress: Mapping[str, Dist] = field(default_factory=dict)

    def __post_init__(self) -> None:
        object.__setattr__(self, "bolts", _frozen(self.bolts))
        object.__setattr__(self, "shotcrete", _frozen(self.shotcrete))
        object.__setattr__(self, "stress", MappingProxyType(dict(self.stress)))

    @property
    def sampling_method(self) -> SamplingMethod:
        return METHODS[self.method]


def _whole(data: Any, path: str, low: int, high: int) -> int:
    value = expect_number(data, path)
    if value != int(value) or not low <= value <= high:
        raise FieldError("probabilistic.whole", path, minimum=str(low), maximum=str(high))
    return int(value)


def _by_property(data: Any, path: str, keys: tuple[str, ...]) -> dict:
    data = expect_object(data, path, (), tuple(data) if isinstance(data, dict) else ())
    return {key: read_dists(value, _at(path, key), keys) for key, value in data.items()}


class ProbabilisticPart:
    """The part ``probabilistic`` of the model (version 12 of the format)."""

    key = "probabilistic"
    since = 12

    def default(self) -> Probabilistic:
        return Probabilistic()

    def read(self, data: Any, path: str) -> Probabilistic:
        data = expect_object(data, path, ("method", "samples", "seed", "location_scaling", "all_combinations",
                                          "random_bolt_offset", "variables"))
        method = expect_choice(data["method"], _at(path, "method"), tuple(METHODS))
        samples = _whole(data["samples"], _at(path, "samples"), 1, MAX_SAMPLES)
        where = _at(path, "seed")
        seed = expect_object(data["seed"], where, ("random", "value"))
        random_seed = expect_bool(seed["random"], _at(where, "random"))
        value = _whole(seed["value"], _at(where, "value"), 0, 2 ** 31 - 1)
        flags = [expect_bool(data[k], _at(path, k)) for k in ("location_scaling", "all_combinations",
                                                               "random_bolt_offset")]
        where = _at(path, "variables")
        variables = expect_object(data["variables"], where, AREAS)
        bolts = _by_property(variables["bolts"], _at(where, "bolts"), BOLT_KEYS)
        shotcrete = _by_property(variables["shotcrete"], _at(where, "shotcrete"), SHOTCRETE_KEYS)
        stress = read_dists(variables["stress"], _at(where, "stress"), STRESS_KEYS)
        return Probabilistic(method, samples, random_seed, value, *flags, bolts, shotcrete, stress)

    def write(self, value: Probabilistic) -> dict:
        return {"method": value.method, "samples": value.samples,
                "seed": {"random": value.random_seed, "value": value.seed},
                "location_scaling": value.location_scaling, "all_combinations": value.all_combinations,
                "random_bolt_offset": value.random_bolt_offset,
                "variables": {"bolts": {k: write_dists(v) for k, v in value.bolts.items()},
                              "shotcrete": {k: write_dists(v) for k, v in value.shotcrete.items()},
                              "stress": write_dists(value.stress)}}

    def fingerprint_data(self, value: Probabilistic) -> None:
        # decision 33: no result of the model depends on it; the probabilistic analysis has its own fingerprint
        return None


PROBABILISTIC = ProbabilisticPart()
