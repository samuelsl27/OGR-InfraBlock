# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 001: the package and its version, written once."""

from __future__ import annotations

import importlib.metadata


def test_version_is_written_once_and_matches_the_metadata():
    import ogr_infrablock

    try:
        installed = importlib.metadata.version("ogr-infrablock")
    except importlib.metadata.PackageNotFoundError as missing:
        raise AssertionError("ogr-infrablock is not installed: python -m pip install --no-deps -e .") from missing
    assert ogr_infrablock.__version__ == installed
