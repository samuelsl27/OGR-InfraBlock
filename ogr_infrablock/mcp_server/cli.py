# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""``ogr-infrablock-mcp``: the MCP server over stdio (spec 015, RF-8; decisions 12, 47).

The command line is OGR-CoreBlock's (C-017: ``--workdir``, ``--no-window``, ``--log-file``, ``--version``; exit 3
without the SDK, 2 with a ``--workdir`` that is not a folder) with this program's ``--language``. Nothing is written
to the standard output: over stdio that stream is the protocol.
"""

from __future__ import annotations

import argparse


def _language(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--language", choices=("en", "es"), default="en",
                        help="Language of the messages and of the files written. Default: en.")


def _build(args: argparse.Namespace):
    from ogr_infrablock.mcp_server.server import build_server

    return build_server(workdir=args.workdir, language=args.language, window=not args.no_window)


def main(argv: list[str] | None = None) -> int:
    from ogr_coreblock.automation.mcp.cli import main as run

    from ogr_infrablock.api.program import PROGRAM
    from ogr_infrablock.mcp_server.guide import DESCRIPTION

    return run(PROGRAM, DESCRIPTION, argv, extra=_language, build=_build,
               summary="wedges around underground excavations")
