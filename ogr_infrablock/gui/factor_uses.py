# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""What each partial factor of a design standard acts on in this program (spec 003, decision 25; spec 009, decision 45;
R01-24 of the Revision 01, RF-2).

The editors of OGR-CoreBlock show it in the tip of each row and, for the row chosen, in a line under their table
(``factor_uses``, its spec 016, RF-34 to RF-36). The texts say what the code does, read from where each factor is
applied (OGR-CoreBlock 009): ``design_joint`` on the joints, ``design_weight`` on the weight of the wedges,
``design_water`` on their water, ``design_seismic`` on the seismic coefficient (``core/excavation/calculation.py``);
``design_bolts``, ``design_shotcrete`` and, for the weight of the shotcrete, ``design_load``
(``core/wedges/support.py``). Three factors act on nothing here, and say so (rule 7). Each text is a function: the
editors ask again when the language changes.
"""

from __future__ import annotations

from collections.abc import Callable

from ogr_ui.i18n import tr


def _no_variable_loads() -> str:
    return tr("Nothing in this program, which has no variable loads: the support pressures take no partial factor")


#: by the key of each factor of ``ogr_coreblock.design.FACTORS``, the text of what it acts on, in the active language
FACTOR_USES: dict[str, Callable[[], str]] = {
    "permanent_unfavourable": lambda: tr(
        "The whole weight of each wedge, whether it moves it or holds it, and the weight of the shotcrete. The field "
        "stress takes no partial factor"),
    "permanent_favourable": lambda: tr(
        "Nothing in this program: the whole weight takes the unfavourable factor, and the support pressures take none"),
    "variable_unfavourable": _no_variable_loads,
    "variable_favourable": _no_variable_loads,
    "effective_cohesion": lambda: tr("The cohesion and the tensile strength of the Mohr-Coulomb joints"),
    "shearing_resistance": lambda: tr("tan φ of the Mohr-Coulomb joints, and the tangent of their waviness"),
    "weight_density": lambda: tr("The weight of each wedge, not that of the shotcrete"),
    "shear_strength_other_models": lambda: tr(
        "The whole strength of the Barton-Bandis and power curve joints, with their waviness and tensile strength"),
    "earth_resistance": lambda: tr(
        "The whole strength of every joint, shear and tensile, with any model, on top of its other factors"),
    "anchorage_tensile_and_plate": lambda: tr(
        "The tensile and plate capacities of a bolt, the force of a simple bolt and the table of a user-defined one"),
    "anchorage_bond": lambda: tr("The bond strength and the anchor capacity of a bolt: its pullout"),
    "anchorage_shear": lambda: tr("The shear capacity of a bolt, if its property uses it"),
    "seismic_coefficient": lambda: tr("The seismic coefficient, whatever the direction of the force"),
    "water_pressure": lambda: tr(
        "The water force on the joints of each wedge. The program shows it without this factor"),
    "shotcrete_shear_strength": lambda: tr(
        "The shear strength of the shotcrete. Eurocode 7 does not deal with shotcrete: its standards leave it at 1"),
}
