# Tasks

Session scratch goes under `.scratch/check-wrapper-spec-alignment/` in the workspace root, with one directory and one log per subagent or run. Host unit checks run in parallel subagents on a cheaper, faster model, each with a prepared script. Every report is checked against its log. No wrapper is edited: wrapper runs use disposable clones under the scratch directory.

## 1. Classes and the comparison module

- [x] 1.1 Create a branch `check-wrapper-spec-alignment` from `main` `6f8f8db`, and commit this change's planning artifacts on it. In a `git archive` export of the branch under the scratch directory, add two JSON files to `openspec/`. Then run `openspec list --specs --json` and `openspec validate --specs` with and without them.

  Verify that both commands give the same output in the two runs (design D3).
- [x] 1.2 Add `tools/spec-classes.json` with the D1 classes. Add the class test to `tests/test_parity.py`: a capability without a class, one classed twice, and a listed capability without a main spec each fail and are named. Map `openspec/specs/` to `test_parity` in `tools/test-areas.json`.

  Verify that:
  - `python3 -B tools/parallel_tests.py test_parity test_areas` passes;
  - the class test fails on a scratch copy of `hull-core` with an extra `openspec/specs/example-capability/spec.md`.
- [x] 1.3 Write `tests/spec_alignment.py` with D2 and D4:
  - block parsing;
  - normalization version 1;
  - the digest, the manifest builder and the comparison, which returns departures as data.

  Add it to `SHARED_TESTS`. Add the mechanics tests to `tests/test_alignment.py`, with the fixture profiles and synthetic specs in a private temporary directory. They cover each scenario of "Requirements are compared as normalized blocks", "Departures are declared with the reviewed digest" and "The wrapper check reports every departure".

  Verify that:
  - the new tests pass, and each one fails when its rule is removed from the module (one mutation at a time, reverted);
  - the shared-file identifier scan of `test_alignment` passes;
  - `tests/spec_alignment.py` and `tests/test_alignment.py` compile under Python 3.9.
- [x] 1.4 Add the checkout check to `tests/test_alignment.py` (D5). In a wrapper, which means a checkout with `tests/test_reference_copy.py`, it requires the manifest and lists every departure. In `hull-core`, it only checks that each product capability parses with unique titles.

  Verify that:
  - it passes in `hull-core`;
  - in a disposable clone of `hull-jade`, with the module, the test and a manifest built from `hull-ref-22` copied in, it fails and lists the departures. Keep their count for 2.2.

## 2. The family check

- [x] 2.1 Add the item `specs` to `tools/parity.py` (D6, D7):
  - the pinned tag read from each wrapper;
  - the reference's specs and profile at that tag;
  - the tag's module, or the checkout's module for a tag without one;
  - the classes of the running checkout;
  - the comparison with the wrapper's exceptions and manifest;
  - the word diff, and the exit codes of the `family-alignment` delta.

  `sync` keeps writing only the three texts. Update the module docstring. Add a `tests/test_parity.py` case for each scenario of the `family-alignment` delta.

  Verify that `python3 -B tools/parallel_tests.py test_parity` passes.
- [x] 2.2 Run `python3 -I tools/parity.py check specs` from `hull-core` on the workspace, and keep its output in the scratch log.

  Verify that:
  - it exits 1 and writes nothing: `git status --short` is empty in the six wrappers;
  - for each wrapper, the counts of different, missing and extra requirements in the capabilities it has equal the proposal's table, and the missing product capabilities are listed apart. Any other count is explained before the record;
  - for `hull-jade`, the departures equal those of 1.4.

## 3. Propagation

- [x] 3.1 Extend `tools/propagate.py` (D7, D8):
  - load the module of each tag from the tag's tree;
  - check the target's manifest against the old tag, and accept a target without one when the old tag has no classes;
  - add the plan's requirement work, with `range` and `before`;
  - mark `[not in target]` only on `family` capabilities, and mark the changes still active at the new tag;
  - write `openspec/reference-requirements.json` in the applied run's write set, so the rollback covers it.

  Add a `tests/test_propagate.py` case for each scenario of the `reference-propagation` delta.

  Verify that `python3 -B tools/parallel_tests.py test_propagate` passes.
- [x] 3.2 Run `python3 -I tools/propagate.py ../<wrapper> hull-ref-22 HEAD` as a dry run for each of the six wrappers.

  Verify that:
  - each wrapper stays clean;
  - each plan lists `session-container-engine` "Nested containers have no default task limit" as missing, marked `range`;
  - `[not in target]` appears only on `family` capabilities;
  - the other requirement work matches the 2.2 output for that wrapper.
- [x] 3.3 In a disposable clone of `hull-core` with a scratch tag on the branch head, and a disposable clone of `hull-jade`, run `propagate.py --apply` from `hull-ref-22` to the scratch tag.

  Verify that:
  - the written manifest equals the one that `parity.py check specs` computes for the clone;
  - `test_alignment` in the clone fails with the 3.2 requirement work;
  - an `omitted` entry with the manifest's digest removes one missing requirement from the output, and the same entry with another digest is reported as stale;
  - one changed digest in the manifest makes `check specs` report a hand edit.

  Remove both clones.

## 4. Documentation and records

- [x] 4.1 Update `docs/propagation.md`:
  - §2: the requirement work, the three-way merge to the tag's main specs, exception review and the check in the checklist (D8). This replaces "Apply each applicable reference delta";
  - a new subsection on `openspec/reference-exceptions.json`, with its kinds and an example;
  - "Family alignment": the item `specs`, and the D9 note that `check` with no names fails until `align-wrapper-specs` ends;
  - §1: archive implemented changes before their tag.

  In `AGENTS.md` "Shared and agent-specific files", name `openspec/reference-requirements.json`, written only by the tool, and `openspec/reference-exceptions.json` as per-wrapper files.

  Verify that:
  - `python3 -I tools/render_docs.py --check`, `python3 -I tools/legacy-names.py .` and `git diff --check` pass;
  - `python3 -I tools/parity.py check block section` exits 0.
- [x] 4.2 Run what `python3 -I tools/select-tests.py` prints for the branch's changes, with unit modules through `tools/parallel_tests.py`. Keep the output and its `map sha256`. Commit with the co-author trailer.

  Verify that:
  - every printed check passes, or is kept as unavailable in the session with its reason;
  - `openspec validate check-wrapper-spec-alignment --strict` passes;
  - `python3 -I .github/scripts/privacy.py check --ref refs/heads/check-wrapper-spec-alignment` passes.
- [x] 4.3 In `docs/validation.md`, add "Change `check-wrapper-spec-alignment` (<date>)" with:
  - the selector output with its `map sha256`, and the results;
  - the 2.2 baseline per wrapper, which is the starting point of `align-wrapper-specs`;
  - the 3.2 dry runs and the 3.3 mutation results;
  - the D9 statement that the tag waits for `align-wrapper-specs`, as the user decided;
  - the checks unavailable in the session;
  - the pending follow-up.

  Verify that `git diff --check`, `legacy-names.py` and `privacy.py staged` pass.
- [x] 4.4 Update the shared memory:
  - `open-items.md`: add this change to the next `hull-ref-*` list, with the sequence of D9 and the two planned changes that follow;
  - `status.md`: the `hull-core` line;
  - `README.md`: the `Updated:` lines.

  Merge the branch into `main` with `--no-ff`. Verify that each entry names its record, that `privacy.py check --ref refs/heads/main` passes and that `git status` is clean.
- [x] 4.5 Check the contents of `.scratch/check-wrapper-spec-alignment/`, then remove it. Verify that the directory no longer exists, that `git worktree list` shows only the main checkout and that the six wrappers are clean.

## 5. Verification follow-ups

The verification of 2026-12-23, after the merge, found these follow-ups.

- [x] 5.1 Create a branch `check-wrapper-spec-alignment-fixes` from `main` `63b4162`, and commit this change's revised planning artifacts on it. Before any code edit, keep in the scratch log the output of `python3 -I tools/parity.py check specs` and of the six dry runs `python3 -I tools/propagate.py ../<wrapper> hull-ref-22 HEAD`.
- [x] 5.2 In `tools/parity.py`, build each tag's expected manifest with that tag's `tools/spec-classes.json`, parsed by the tag's module. Use the running checkout's classes only for a tag without one (design D6). This replaces the running checkout's classes of 2.1. Update the module docstring, and the `specs` row and paragraph of "Family alignment" in `docs/propagation.md`. Add a `tests/test_parity.py` case for the scenario "Capability reclassified after the pinned tag".

  Verify that `python3 -B tools/parallel_tests.py test_parity` passes, and that the new case fails with the classes of 2.1 (one mutation, reverted).
- [x] 5.3 Write the tag module loader and the manifest comparison once, in `tools/propagate.py` (design D7). The loader takes the repository it reads from. `tools/parity.py` calls both, and drops `load_tag_module` and `manifest_differences`. In `tests/test_parity.py`, read the class list with `spec_alignment.parse_classes` instead of the parser of `spec_class_problems`, and keep the three named failures of 1.2 (design D1).

  Verify that:
  - `python3 -B tools/parallel_tests.py test_parity test_propagate` passes;
  - the output of `parity.py check specs` and of the six dry runs equals the output kept in 5.1, apart from the commits that the `manifest:` lines name.
- [x] 5.4 In `tools/test-areas.json`, add `test_alignment` to the `reference-specs` area (design D1).

  Verify that `python3 -I tools/select-tests.py ff0e9da^ ff0e9da`, the archive of `align-nested-task-limit`, prints `test_alignment` and `test_parity`, and that `python3 -B tools/parallel_tests.py test_areas` passes.
- [x] 5.5 Run what `python3 -I tools/select-tests.py` prints for the branch's changes, with unit modules through `tools/parallel_tests.py`. Keep the output and its `map sha256`. Commit with the co-author trailer.

  Verify that:
  - every printed check passes, or is kept as unavailable in the session with its reason;
  - `openspec validate check-wrapper-spec-alignment --strict` passes;
  - `python3 -I .github/scripts/privacy.py check --ref refs/heads/check-wrapper-spec-alignment-fixes` passes.
- [x] 5.6 In `docs/validation.md`, add "Verification follow-ups" to the record "Change `check-wrapper-spec-alignment` (2026-12-23)", with:
  - the four follow-ups: the classes of each pinned tag, the code written once, `test_alignment` in the `reference-specs` area, and the class of `wrapper-spec-alignment` at the archive;
  - the selector output with its `map sha256`, and the results;
  - the 5.3 output comparison.

  Update the `hull-core` line of the shared memory's `status.md`, and the `Updated:` lines of its `README.md` when they change. Merge the branch into `main` with `--no-ff`. Verify that `git diff --check`, `legacy-names.py` and `privacy.py check --ref refs/heads/main` pass, and that `git status` is clean.
- [x] 5.7 Check the contents of `.scratch/check-wrapper-spec-alignment/`, then remove it. Verify that the directory no longer exists and that the six wrappers are clean.

## 6. Test follow-ups

The second verification of 2026-12-23 suggested these two test follow-ups, and the user asked to apply them. Session scratch goes under `.scratch/check-wrapper-spec-alignment-tests/`. Each task is marked in a branch commit, so the merge commit holds no edit of its own.

- [x] 6.1 Create a branch `check-wrapper-spec-alignment-tests` from `main` `f08ff63`, and commit on it these tasks and the `family-alignment` scenario "Malformed class file at a pinned tag".
- [x] 6.2 In `tests/test_parity.py`, make `test_capability_reclassified_after_the_pinned_tag` assert its precondition: the running checkout's `tools/spec-classes.json` classes `family-alignment` as `family`.

  Verify that `python3 -B tools/parallel_tests.py test_parity` passes. In a disposable clone whose `tools/spec-classes.json` classes `family-alignment` as `product`, verify that the case fails on its precondition (one mutation, reverted).
- [x] 6.3 In `tests/test_parity.py`, add a case for the scenario "Malformed class file at a pinned tag". A wrapper pins a tag whose `tools/spec-classes.json` is not valid JSON, or classes a capability twice. `check specs` exits 2, names the wrapper, the file and the tag, and writes nothing.

  Verify that `test_parity` passes. In a disposable clone whose `tools/parity.py` falls back to the running checkout's classes for a class file it cannot parse, verify that the case fails (one mutation, reverted).
- [x] 6.4 Run what `python3 -I tools/select-tests.py` prints for the branch's changes, with unit modules through `tools/parallel_tests.py`. Keep the output and its `map sha256`. Commit with the co-author trailer.

  Verify that:
  - every printed check passes, or is kept as unavailable in the session with its reason;
  - `openspec validate check-wrapper-spec-alignment --strict` passes;
  - `python3 -I .github/scripts/privacy.py check --ref refs/heads/check-wrapper-spec-alignment-tests` passes.
- [x] 6.5 In `docs/validation.md`, add "Test follow-ups (2026-12-23)" to the record "Change `check-wrapper-spec-alignment` (2026-12-23)". It holds the two cases, the two mutations, the selector output with its `map sha256`, and the results. Update the "Spec alignment check" line of the shared memory's `status.md`. Check the contents of `.scratch/check-wrapper-spec-alignment-tests/`, then remove it.

  Verify that `git diff --check`, `legacy-names.py` and `privacy.py check --ref refs/heads/check-wrapper-spec-alignment-tests` pass after the commit.
- [x] 6.6 Merge the branch into `main` with `--no-ff`, then mark this task in a commit on `main`. Verify that:
  - `git diff --check`, `legacy-names.py` and `privacy.py check --ref refs/heads/main` pass;
  - `git status` is clean;
  - the six wrappers are clean.

## Workflow follow-up

- Archive `check-wrapper-spec-alignment` when the user asks, on a branch merged into `main` with `--no-ff`. The archive syncs:
  - `wrapper-spec-alignment`, a new main spec;
  - `reference-propagation`;
  - `family-alignment`.

  The archive commit, which creates the `wrapper-spec-alignment` main spec, also adds `wrapper-spec-alignment` to `family` in `tools/spec-classes.json` (design D1). Without it, `test_parity` fails. The archive must come before `hull-ref-23` (D8).
- Delete the merged branches on request, with `git branch -d`.
- Propose `align-wrapper-specs`, then `share-runtime-cases`, when the user asks.

## Follow-up after closure

- The user pushes `hull-core` `main`. Then check hosted CI on the exact commit.
- `hull-ref-23` is created after `align-wrapper-specs` merges. Its adoptions write each wrapper's manifest and turn the check on in wrapper CI.
