# Tests

The suite's runner is OGR-CoreBlock's; `tests/_runner.py` only points it here
(spec 001, RF-1). Until the pinned core ships `ogr_coreblock.testing`, run it
against the core's tree with `--dev-core` (commands in `AGENTS.md`).

Test files are `test_<area>.py` with argument-less `test_*` functions; no
pytest. A file names its timing tests in `TIMED`; they run at the end, on
their own. Every test leaves what it changes as it found it (rule 5): the
runner points the preferences at a folder of its own (`OGR_SETTINGS_DIR`), and
the helpers below put back languages, themes, registries and answers.

Helpers beside the tests (not tests themselves):

| File | What it gives |
|---|---|
| `_shared.py` | The checks OGR-CoreBlock owns (rule 9), found without copying them |
| `_fakes.py` | Analyses that exist only in the tests (spec 001 registers none) |
| `_gui.py` | A program with empty preferences, the questions of the window answered by the test |
| `data/format_v<N>.ogrib` | The sample of each version of the project format: it must keep opening |
