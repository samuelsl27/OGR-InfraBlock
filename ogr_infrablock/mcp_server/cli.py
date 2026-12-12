# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""``ogr-infrablock-mcp``: the MCP server over stdio (spec 015, RF-8; decision 12).

Nothing is written to the standard output: over stdio that stream is the protocol. Messages and the log go to the
standard error (or ``--log-file``).
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path


def _parse(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="ogr-infrablock-mcp",
                                     description="MCP server of OGR InfraBlock (wedges around underground "
                                                 "excavations), over stdio.")
    parser.add_argument("--workdir", help="Folder of the relative paths (projects, sheets, reports). Default: the "
                                          "current folder.")
    parser.add_argument("--language", choices=("en", "es"), default="en",
                        help="Language of the messages and of the files written. Default: en.")
    parser.add_argument("--no-window", action="store_true",
                        help="Never act on the projects of an open window of the program.")
    parser.add_argument("--log-file", help="Write the log here instead of the standard error.")
    parser.add_argument("--version", action="store_true", help="Write the version (to the standard error) and end.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse(sys.argv[1:] if argv is None else argv)
    from ogr_infrablock import __version__

    if args.version:
        print(f"ogr-infrablock-mcp {__version__}", file=sys.stderr)
        return 0
    target = {"filename": args.log_file} if args.log_file else {"stream": sys.stderr}
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s", **target)
    try:
        import mcp  # noqa: F401
    except ImportError:
        print('The MCP SDK is not installed. Install the extra:\n    pip install "ogr-infrablock[mcp]"',
              file=sys.stderr)
        return 3
    if args.workdir and not Path(args.workdir).is_dir():
        print(f"--workdir {args.workdir} is not a folder.", file=sys.stderr)
        return 2
    from ogr_infrablock.mcp_server.server import build_server

    build_server(workdir=args.workdir, language=args.language, window=not args.no_window).run("stdio")
    return 0
