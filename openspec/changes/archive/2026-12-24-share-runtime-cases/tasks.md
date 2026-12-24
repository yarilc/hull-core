# Tasks

Session scratch goes under `.scratch/share-runtime-cases/` in the workspace root, with one directory and one log per subagent or run. Host unit checks run in parallel subagents on a cheaper, faster model. Each subagent gets a prepared script, and every report is checked against its log. No wrapper is edited: wrapper runs use disposable clones under the scratch directory.

## 1. The shared engine cases

- [x] 1.1 On the branch `share-runtime-cases`, created from `main` `67efe78`, commit this change's planning artifacts. Before any code edit, keep these outputs in the scratch log:
  - the six dry runs `python3 -I tools/propagate.py ../<wrapper> hull-ref-22 HEAD`;
  - `python3 -I tools/update-check.py inventory`.

  Verify that `openspec validate share-runtime-cases --strict` passes, and that the six wrappers stay clean.
- [x] 1.2 Write a scratch script that compares each wrapper's `SessionEngineTests` with the reference's, after the product names are replaced. List every difference in the scratch log, each with its D4 outcome: folded in or dropped, and why.

  Verify that:
  - the case counts per wrapper equal the proposal's table: 4 for `hull-amber`, `hull-cobalt` and `hull-jade`, 6 for `hull-quartz` and `hull-slate`, and no class in `hull-opal`;
  - every difference has an outcome.
- [x] 1.3 Write `tests/engine_runtime_cases.py` (design D3, D5):
  - the ten cases, with the D3 names, and the differences that 1.2 folds in;
  - the helpers and the sample pins.

  Add the module and the two `tests/systemd-sample.<arch>.Containerfile` recipes to `SHARED_TESTS`, as literal entries. Add the module to `REAL_READERS`. In `hull-core`'s `tests/test_runtime.py`, import `SessionEngineTests` on its own line (design D2), and import `engine_budgets` and `start_crowd`, instead of defining them.

  Verify that:
  - `python3 -B tools/parallel_tests.py test_runtime test_alignment` passes;
  - `python3 -I -m unittest -v tests.test_runtime -k SessionEngineTests` lists the ten cases as skipped;
  - a word diff of each case body against `main` shows only the D3 names and the 1.2 folds;
  - the identifier scans of `test_alignment` pass.
- [x] 1.4 Add the checkout check of design D7 to `tests/test_alignment.py`, with its detection test on a temporary copy.

  Verify that:
  - `python3 -B tools/parallel_tests.py test_alignment` passes;
  - the detection test fails twice, one mutation at a time, each reverted: when the check accepts a missing import, and when it accepts a class of its own.
- [x] 1.5 Run `python3 -I tools/select-tests.py` on the branch's changes so far, and keep its output. If it names runner modes whose images the session engine lacks, ask the user now for an unrestricted session (shared memory, working practices, "Runner modes in change sessions"). Verify that the output and the user's answer are in the scratch log.

## 2. Selection and the pin inventory

- [x] 2.1 In `tools/test-areas.json`, add the `engine-runtime-cases` area, and change the `runtime-engine` selection pattern to the two forms of design D8. In `tests/test_propagate.py`, give the engine fixture the import form beside the class form. In `tests/test_areas.py`, add a case for a change of the module alone.

  Verify that:
  - `python3 -B tools/parallel_tests.py test_areas test_propagate` passes;
  - with the real map, a change of `tests/engine_runtime_cases.py` alone selects `test_runtime`, `test_update_check`, the full default mode and the `engine` preparation;
  - for a target with the import form and an engine input change, the checklist names `bash tests/run-runtime.sh -k SessionEngineTests`.
- [x] 2.2 In `tools/update-inputs.json`, move `hull-core`'s three Alpine sample locations from `tests/test_runtime.py` to `tests/engine_runtime_cases.py`, with the same forms and owner (design D6).

  Verify that:
  - `python3 -I tools/update-check.py inventory` exits 0 on the workspace;
  - its output equals the 1.1 output, apart from the moved paths;
  - `python3 -B tools/parallel_tests.py test_update_check` passes.

## 3. Adoption

- [x] 3.1 Add the two migration lines of design D8 to `migration_notes()` in `tools/propagate.py`. Add a `tests/test_propagate.py` case for each scenario of "Plan names the engine case migration".

  Verify that:
  - `python3 -B tools/parallel_tests.py test_propagate` passes;
  - removing the rule of each line, one mutation at a time and reverted, fails its case.
- [x] 3.2 Run the six dry runs of 1.1 again.

  Verify that:
  - each wrapper stays clean;
  - `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz` and `hull-slate` each print the `tests/test_runtime.py` migration line;
  - `hull-opal` prints that line and the `tests/run-runtime.sh` line;
  - apart from those lines, each plan equals its 1.1 output.
- [x] 3.3 Make one disposable clone of each wrapper under the scratch directory, and apply the D10 edits: copy the module, the recipes and the new `tests/test_alignment.py`, and replace the class with the import. In `hull-opal`, add the import.

  Verify in each clone that:
  - `python3 -I -m unittest tests.test_runtime` imports the module and skips;
  - `HULL_RUNTIME_TESTS=1 python3 -I -m unittest tests.test_runtime -k SessionEngineTests` skips in `setUpClass` with `prepare localhost/<name>-engine:latest in the engine first`;
  - the D7 check passes, and fails in an unedited copy;
  - the entry script, variable names and image defaults that the module resolves equal the constants of the wrapper's own `tests/test_runtime.py`.

  Remove the clones.

## 4. Documentation, the map and records

- [x] 4.1 In `docs/launcher-test-map.md`, add the "Runtime cases" section (design D9). In the "Session container engine" section, name the module, and list the 1.2 differences with their outcomes.

  Verify that:
  - a scratch script finds exactly one row for each of the 74 case names, with the repositories that hold it;
  - each row has one of the four classes and a "Covered by" cell;
  - `python3 -I tools/render_docs.py --check`, `python3 -I tools/legacy-names.py .` and `git diff --check` pass.
- [x] 4.2 Update `docs/propagation.md`:
  - "First adoption with the shared engine cases", with the two edits, the session limit of `-k SessionEngineTests` and the reference's inventory commit (design D6, D8);
  - the release-host pull script and the sentence before it, which read the Alpine sample from the module.

  In `AGENTS.md`, name the module among the shared tests that read the checkout's profile.

  Verify that:
  - the pull script's `alpine=$(sed …)` line prints the `x86_64` and the `aarch64` digest from a scratch copy of the module;
  - `render_docs.py --check`, `legacy-names.py`, `git diff --check` and `python3 -I tools/parity.py check block section` pass.
- [x] 4.3 Run what `python3 -I tools/select-tests.py` prints for the branch's changes, with unit modules through `tools/parallel_tests.py`. Keep the output and its `map sha256`. Run the runner modes as design D10 describes: in an unrestricted session when the user grants one, with the selections that fit two containers. Keep `-k SessionEngineTests` as unavailable in the session (`newuidmap`). Commit with the co-author trailer.

  Verify that:
  - every printed check passes, or is kept as unavailable in the session with its reason;
  - `openspec validate share-runtime-cases --strict` passes;
  - `python3 -I .github/scripts/privacy.py check --ref refs/heads/share-runtime-cases` passes.
- [x] 4.4 In `docs/validation.md`, add "Change `share-runtime-cases` (<date>)" with:
  - the selector output with its `map sha256`, and the results;
  - the 1.2 differences, the 3.2 dry runs, the 3.3 clone results and the mutation results;
  - the checks unavailable in the session;
  - the pending follow-up, including the reference's inventory commit after each `hull-ref-23` adoption.

  Verify that `git diff --check`, `legacy-names.py` and `privacy.py staged` pass.
- [x] 4.5 Update the shared memory:
  - `open-items.md`: the `hull-ref-23` sequence, with this change merged, its archive and the inventory commit after each adoption; and the candidate change that shares the `RuntimeTests` cases, citing the map;
  - `status.md`: the `hull-core` line;
  - `README.md`: the `Updated:` lines.

  Merge the branch into `main` with `--no-ff`. Verify that each entry names its record, that `privacy.py check --ref refs/heads/main` passes, and that `git status` is clean.
- [x] 4.6 Check the contents of `.scratch/share-runtime-cases/`, then remove it. Verify that the directory no longer exists, that `git worktree list` shows only the main checkout, and that the six wrappers are clean.

## 5. Fixes after verification

The verification of 2026-12-24 found two warnings and one suggestion. Branch `share-runtime-cases-fixes`, created from `main` `c150203`, carries the fixes.

- [x] 5.1 In `design.md`, make D3 name the workspace root that the module uses: `HULL_TEST_STATE_ROOT`, else `REAL_ROOT / '.test-state'`. Add the move of the reference's own cases to the native volume to the risks.
- [x] 5.2 In `tests/test_propagate.py`, add a case for the scenario "Shared engine cases changed", and a case that checks that the plan's migration rule and `engine_runtime_case_problems()` of `tests/test_alignment.py` agree on the same sources. In `tools/propagate.py`, name the shared check beside the plan's rule.

  Verify that:
  - `python3 -B tools/parallel_tests.py test_propagate` passes;
  - each rule mutation, applied one at a time and reverted, fails the agreement case: an aliased import accepted by the alignment check, a relative import accepted by the plan, a nested class missed by the plan;
  - the scenario case fails when the checklist loses both paths to the full mode: the area's mode and the importers of the changed helper.
- [x] 5.3 Run what `python3 -I tools/select-tests.py` prints for the branch's changes, with unit modules through `tools/parallel_tests.py`. In `docs/validation.md`, add "Fixes after verification (2026-12-24)" to the change record, with the findings, the selector output and its `map sha256`, the results and the mutations. Merge the branch into `main` with `--no-ff`.

  Verify that `openspec validate share-runtime-cases --strict`, `git diff --check`, `legacy-names.py` and `privacy.py check --ref refs/heads/share-runtime-cases-fixes` pass.

## Workflow follow-up

- Archive `share-runtime-cases` when the user asks, on a branch merged into `main` with `--no-ff`. The archive syncs `reference-propagation` and `upstream-update-check`, and must come before `hull-ref-23`.
- Then the gate of design D8 of `check-wrapper-spec-alignment` runs on the commit to tag, and `hull-ref-23` is created. Each of the six adoptions:
  1. applies the migration lines;
  2. runs its checklist;
  3. merges;
  4. is followed by the reference's inventory commit for that wrapper (design D6).
- Delete the merged branches on request, with `git branch -d`.

## Follow-up after closure

- The user pushes `hull-core` `main`. Then check hosted CI on the exact commit.
- `SessionEngineTests` run in every product on a real engine:
  - with the full modes of the next product release's host runs, on WSL and on the macOS Podman Machine;
  - with each wrapper's `tools/adoption-run.sh` for `hull-ref-23`.

  The shared memory's open items already list both runs.
