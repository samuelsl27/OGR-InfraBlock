# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The calculation layer of OGR InfraBlock: the project model and, from spec 002 on, the excavation,
the axis, the joints and the wedges.

It imports neither Qt, VTK, OGR-GUI nor the units of the user (``ogr_coreblock.units``): values are
always internal (m, kN, kPa, kN/m³, degrees) and texts are English templates that the interface
translates (AGENTS.md, layers; spec 001, RF-4).
"""
