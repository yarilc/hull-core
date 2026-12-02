# Tasks

**Where tests run:**
- unit tests in `docgen:1.0.0` (Python 3.12), with a private executable tmpfs as `SANDBOX_TEST_TMPDIR`;
- tests that need Git (`test_propagate`, `test_adoption_run`, the selector's command tests) on the host, with `SANDBOX_TEST_TMPDIR` on the workspace mount;
- Python 3.9 checks in the Rocky 9 image (`c7307cfbcff9`).

Mutation checks run on a copy of the map in a temporary directory. Independent runs may run in parallel.

## 1. The library and the map

- [x] 1.1 Add `tools/areas.py` (design D2-D4):
  - loading and schema validation of the map;
  - pattern matching;
  - the AST import resolver and reverse closure;
  - `select(changed, tier, shared_code)` with the default, `--tag` and `--full` tiers;
  - unmapped and `full` reasons.

  Add its unit cases to `tests/test_areas.py`, on synthetic maps and trees:
  - directory and `fnmatch` patterns, deleted paths;
  - a two-step import closure and an ambiguous name;
  - selections dropped by a full mode;
  - the `--tag` and `--full` tiers;
  - unmapped and `full` paths;
  - the `SHARED_CODE` rule.

  Verify the cases pass under Python 3.12 and 3.9.

- [x] 1.2 Write `tools/test-areas.json` for the whole tree (design D1), moving into it `MODE_TESTS`, `MODE_ORDER`, the engine selections, the images per mode and the manual steps of `tools/propagate.py`. Verify that `select()` on the real tree reports no unmapped tracked file outside `openspec/`.

## 2. The guard

- [x] 2.1 Add the guard checks of design D6 to `tests/test_areas.py`, with one mutation case per check, and the scenarios of the `test-selection` delta spec as `select()` cases. Verify:
  - the guard passes on the real tree, in Docgen without Git and on the host with Git;
  - each mutation fails naming its item.

## 3. The selector command

- [x] 3.1 Add `tools/select-tests.py` (design D3): `[--tag | --full] [--json] [BASE [HEAD]]`, grouped output, and the map digest. Add command cases to `tests/test_areas.py` on a temporary Git repository: a working-tree change, an untracked file, a two-commit range, `--json`.

  Verify on the host:
  - the cases pass;
  - `python3 -I tools/select-tests.py sandbox-ref-52 sandbox-ref-53` prints the qualification and network modes and the qualification and network runtime tests;
  - `--tag` on an engine-only path prints no `-k` selection.

## 4. The checklist from the map

- [x] 4.1 Make `tools/propagate.py` `checklist()` evaluate the map (design D5) and remove the constants that moved. Name unmapped paths in `report()`. Update `tests/test_propagate.py`: real paths in place of invented ones where a case needs a mapped file, and the scenarios of the `reference-propagation` delta, including Claude's `sandbox-ref-35` to `sandbox-ref-36` order.

  Verify:
  - `test_propagate` and `test_adoption_run` pass on the host;
  - a dry run of `python3 -I tools/propagate.py ../claude-container sandbox-ref-38 sandbox-ref-53` prints its checklist without errors, and changes nothing in the wrapper.

- [x] 4.2 Replace the table of `docs/propagation.md` step 1 with the map, the selector's `--tag` command for the reference, and `tools/propagate.py` for a wrapper. Check the text against the implementation.

## 5. Guidelines, history and record

- [x] 5.1 Update "Testing Guidelines" in `AGENTS.md`: a change runs what `python3 -I tools/select-tests.py` prints, and the full tier before a release. Keep the serial and parallel unit commands. Check that every command written there runs as written.

- [x] 5.2 Compare the selector with history (design D7). For each tag range from `sandbox-ref-38`..`sandbox-ref-39` to `sandbox-ref-52`..`sandbox-ref-53`, run the selector and compare its output with the checks the tag's section of `docs/validation.md` records.

  Fix the map where it drops a check whose failure a record shows. Verify that each such fix is covered by a guard or `select()` case.

- [x] 5.3 Run:
  - the unit discovery through `tools/parallel_tests.py` in Docgen;
  - `test_areas`, `test_propagate` and `test_adoption_run` on the host;
  - a Python 3.9 compile of `tools/areas.py`, `tools/select-tests.py`, `tools/propagate.py` and `tests/test_areas.py`;
  - `git diff --check`;
  - `openspec validate select-tests-by-area --strict`;
  - the selector on this change's own working tree.

  Record in `docs/validation.md`, in a section for this change:
  - the results and the selector's output for this change;
  - the history comparison;
  - the follow-up as pending.

## Follow-up after closure

- On WSL and on the native Linux host, run `tools/adoption-run.sh` for one wrapper with the derived checklist, and record that the runner consumed it unchanged.

## Workflow follow-up

- Archive the change with its spec sync, commit on a branch and merge into `main` when the operator asks. No tag is needed: no shared file changes.
