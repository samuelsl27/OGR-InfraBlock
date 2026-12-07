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

Until OGR CoreBlock publishes its first tag, install with `--no-deps` and run
against its source tree, as [`AGENTS.md`](AGENTS.md) explains.

## For contributors

Read [`AGENTS.md`](AGENTS.md) (in Spanish) before changing anything, and the
constitution in [`spec/constitution/`](spec/constitution/).

## License

AGPL-3.0-or-later. © 2026 Samuel Sáez López (UPCT).
