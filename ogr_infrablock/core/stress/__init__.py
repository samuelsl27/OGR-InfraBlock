# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The field stress around the excavation (spec 008): the field and its settings as part of the model (``model``),
the stress analysis of the section by boundary elements in complete plane strain (``bem``), the field of a project
at the points of the rock (``field``) and the triangles of the joint faces where it is sampled (``sampling``). The
kinematics, the strength of the joints and the formulas of the factor of safety are OGR-CoreBlock's (specs 005,
006); the wedges add the forces of the stresses in ``core.wedges.stress``."""
