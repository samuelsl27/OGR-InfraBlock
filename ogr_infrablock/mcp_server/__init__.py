# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""The MCP server of OGR InfraBlock: one tool per operation of the API (spec 015, RF-8 to RF-12).

A thin layer over ``ogr_infrablock.api``, published with the official MCP SDK (``mcp``, MIT) over stdio::

    pip install "ogr-infrablock[mcp]"
    ogr-infrablock-mcp --workdir C:\\path\\to\\projects

Importable without the SDK (nothing here imports ``mcp``), so the command can say how to install the extra instead of
failing. With the program's window open, the calls act on its projects (the channel of OGR-CoreBlock's
automation, C-017).
"""
