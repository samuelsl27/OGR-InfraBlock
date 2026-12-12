# OGR InfraBlock

Desktop program of the [OpenGeoRock](https://opengeorock.org) suite for
stability of **wedges around underground excavations** (tunnels of any axis and vertical shafts) formed by three joint sets: perimeter and end wedges, factor of safety, required support pressure, rock support, water, seismic, in-situ stress, probabilistic analysis and optimum tunnel orientation.

It builds on **OGR CoreBlock** (the shared rock-block core) and **OGR GUI**
(the suite's common interface).

> **Status:** early development. Spec 001 (window, project file `.ogrib`,
> undo, settings, languages and themes) is being built; the excavation, the
> joints and the wedges come with the next specifications. The work is
> defined in `spec/` and done one approved specification at a time
> (spec-driven development).

## Running it

With the repository's `.venv` (Python 3.11 or later):

```bash
python -m pip install -e ".[mcp]"
python -m ogr_infrablock [project.ogrib …]
```

This installs the OGR CoreBlock tag the program pins (`pyproject.toml`).

## From Python and from an agent

Every operation of the window is an operation of the API, without a window (values in kN, kPa, m, kN/m³ and degrees):

```python
from ogr_infrablock.client import Api

api = Api(language="en")                    # or "es"
p = api.project_open("tunnel.ogrib")["project_id"]
api.excavation_set(p, trend=30.0)
print(api.wedge_get(p, number=8)["wedge"]["fs"])
print(api.help("automation_run"))
```

The MCP server (the extra `[mcp]`) gives a tool per operation over stdio; with the program's window open, the calls
act on its projects:

```bash
ogr-infrablock-mcp --workdir C:\path\to\projects --language en
```

«File → Batch Compute...» computes a queue of projects; «Analysis → Automate from Spreadsheet...» computes a case per
row of a sheet (the same operations: `batch_run`, `automation_template`, `automation_run`).

## For contributors

Read [`AGENTS.md`](AGENTS.md) (in Spanish) before changing anything, and the
constitution in [`spec/constitution/`](spec/constitution/).

## License

AGPL-3.0-or-later. © 2026 Samuel Sáez López (UPCT).
