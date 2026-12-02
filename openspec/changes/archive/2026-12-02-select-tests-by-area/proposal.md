# Proposal

## Why

Two decisions about which tests to run are made by hand:
- **for a change in the reference:** every `tasks.md` lists suites by hand, and `AGENTS.md` asks for `test_launcher` and `test_wrapper` on every change;
- **for a wrapper adoption:** `tools/propagate.py` `checklist()` applies hard-coded rules, mirrored by a hand-written table in `docs/propagation.md`.

Neither selection knows which tests exercise which files.

The test review of 2026-12-02 found errors in both directions in the propagation rules:
- **Missed modes.** A change to `launcher/core.sh` never selects `--network`, although that mode runs the installed wrapper. A change to `setup/` never selects `--wrapper`, although the core runs five setup modules. A changed source file never selects its own unit module: `setup/engine.py` does not select `test_engine`, and `network/mirror*.py` does not select the mirror suites.
- **Extra modes.** Session, policy, proxy, control and TLS changes select `--guard`, which does not exercise them.

Nothing checks the rules, so a new file or test module can stay outside every rule. The defect `cover-provider-lifecycle-in-reference` fixed came from the same kind of hand-written list.

## What Changes

- **One map of source areas.** `tools/test-areas.json` maps path patterns to:
  - the unit test modules that exercise them;
  - the runner modes, with their `-k` selections;
  - the images to prepare;
  - lint and checks;
  - manual steps.

  Python imports are resolved automatically, so the map names only what imports cannot show: files a script executes, files read as data, runner modes, and cross-cutting files that select everything.
- **A selector.** `tools/select-tests.py` reads `git` for the files changed since a base (default `HEAD`, untracked files included) and prints the commands to run, grouped by kind. Options:
  - `--tag`: the modes in full, with no `-k` selection, as required before a tag;
  - `--full`: everything.

  Each run prints a digest of the map. A changed file the map does not cover selects everything and is named.
- **The propagation checklist comes from the same map.** `checklist()` evaluates the map's runner modes, preparation and manual steps, filtered by what the target's runner offers. The hard-coded rules go, and `docs/propagation.md` points to the selector instead of keeping its own table. The mode errors above are fixed:
  - the launcher core also selects `--network`;
  - setup modules the core runs select `--wrapper`;
  - session and policy code no longer select `--guard`.

  The checklist's host unit entry keeps today's rule: the reference-copy and alignment tests plus the changed shared test modules without a runner mode. Unit modules selected through imports serve the reference's own selector; which shared unit tests a wrapper reruns is change 4's perimeter. Other behavior also stays the same: the order, the `--shared` choice, engine selections, images and manual steps.
- **A guard.** `tests/test_areas.py` fails when:
  - a tracked file matches no area and is not ignored;
  - a runner mode is never selected;
  - a qualified file (`SHARED_CODE`) does not select `--qualification`;
  - a Python entry point that `launcher/core.sh` runs does not select the launcher tests;
  - an area names a test module or mode that does not exist.

  Mutation cases prove that each check fires.
- **Guidelines.** `AGENTS.md` "Testing Guidelines" tells a change to run the selector's output instead of a fixed suite list. `docs/propagation.md` step 1 describes the map.

Not in this change:
- the adoption perimeter (whether wrappers keep fixture-only shared tests);
- release batches;
- the spec rules of the change workflow.

Those are change 4.

## Capabilities

### New Capabilities

- `test-selection`: the map of source areas to checks, the selector and its tiers, and the guard that keeps the map complete.

### Modified Capabilities

- `reference-propagation`: "Checklist commands by changed component" now derives the checklist's modes from the map. Its scenarios change where the mode errors are fixed:
  - the launcher core also selects `--network`;
  - setup modules the core runs select `--wrapper`;
  - session and policy code no longer select `--guard`;
  - a changed file the map does not cover selects every mode.

## Impact

**Changed:**
- new `tools/test-areas.json`, `tools/select-tests.py` and `tests/test_areas.py`, all reference-only like the other tools;
- `tools/propagate.py` (checklist) and `tests/test_propagate.py`;
- `AGENTS.md`, `docs/propagation.md` and `docs/validation.md`.

**Unchanged:**
- no shared file changes, so the change needs no tag;
- the wrappers' runners and `tools/adoption-run.sh`, which consumes the checklist as before;
- production code.
