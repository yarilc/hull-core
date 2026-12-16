# Tasks

Scratch for this change goes under `.scratch/version-workspace-openspec-history/` in the workspace root.

## 1. Workspace history in hull-core

- [x] 1.1 Create the branch `version-workspace-openspec-history` from a clean hull-core `main`. Copy the 11 change directories of the root `openspec/changes/archive/` (not its `.gitkeep`) with `cp -a` to `openspec/workspace-history/changes/`. Write `openspec/workspace-history/README.md` as design D1 describes.

  Verify:
  - `diff -r` between the root archive and the new `changes/` reports only the root `.gitkeep`;
  - the new directory holds 60 files plus the README;
  - `openspec list` lists no new change;
  - `openspec validate --specs` still passes.
- [x] 1.2 Make the history checks see the new directory (design D3):
  - add `openspec/workspace-history/` to `SKIPPED_PREFIXES` in `tools/legacy-names.py`, and name the workspace history in its docstring;
  - in `tests/test_legacy_names.py`, extend `test_history_is_not_scanned` with an old tag under `openspec/workspace-history/changes/`;
  - in `tests/test_propagate.py`, add a file under `openspec/workspace-history/changes/` to the range of `test_reference_changes_of_the_range`, keeping its expected output.

  Verify:
  - before the tool edit, `python3 -I tools/legacy-names.py` reports the `rename-to-hull` lines under the new directory, and the extended legacy test fails;
  - after it, the tool exits 0 on hull-core;
  - `python3 -B tools/parallel_tests.py test_legacy_names test_propagate` passes.
- [x] 1.3 Commit 1.1 and 1.2 on the branch. Then follow design D2:
  - check out the commit in a `git worktree` under the scratch directory;
  - compare it with the root archive using `diff -r`;
  - only if that reports nothing but the `.gitkeep`, remove the root `openspec/changes/`;
  - rewrite the root `openspec/README.md` to point to `hull-core/openspec/workspace-history/`;
  - remove the worktree.

  Verify that the root `openspec/` holds only `README.md` and `config.yaml`, and that `git worktree list` shows only the main checkout.

## 2. Family workspace block

- [x] 2.1 In hull-core's `AGENTS.md`, add the "Family workspace" section as the first section after the title, with the block body of design D4. Commit it on the branch.

  Verify:
  - a script extracts the text between the markers, and it equals the body in design D4 byte for byte;
  - `python3 -I tools/render_docs.py --check` passes;
  - `python3 -I tools/legacy-names.py` passes.
- [x] 2.2 In each of the six wrappers, confirm a clean `main` with no other local branch, and create the branch `version-workspace-openspec-history`. Then:
  - add the section as in 2.1, with a `#` heading in `hull-cobalt`;
  - make the edits of design D5 in `hull-cobalt`, `hull-quartz` and `hull-opal`;
  - commit `AGENTS.md` only.

  Verify with a script under the scratch directory:
  - the seven block bodies have one SHA-256;
  - the seven "Change workflow and validation environments" bodies have one SHA-256;
  - each `CLAUDE.md` is `@AGENTS.md`;
  - `git diff --stat main` names only `AGENTS.md`, and the diffs of `hull-cobalt`, `hull-quartz` and `hull-opal` remove only the lines that design D5 names;
  - `git diff --check main` passes in each wrapper;
  - `python3 -I tools/legacy-names.py ../<wrapper>` passes for each wrapper.
- [x] 2.3 In each of the ten kits, confirm a clean `main` with no other local branch, and create the branch. Add an `AGENTS.md` (design D4) and a `CLAUDE.md` holding `@AGENTS.md`, and commit them.

  Verify with the script of 2.2, extended to the kits:
  - the 17 block bodies have one SHA-256;
  - each kit's `CLAUDE.md` is `@AGENTS.md`;
  - no tracked file has a CRLF line ending (the kit CI's check);
  - `git diff --check main` passes in each kit;
  - `python3 -I tools/legacy-names.py ../<kit>` passes for each kit.
- [x] 2.4 Write the unversioned root `AGENTS.md` (design D4) and the root `CLAUDE.md` holding `@AGENTS.md`. Verify that the script of 2.3 finds the root block with the same SHA-256 as the 17 repositories.

## 3. Verification and record

- [x] 3.1 Run `python3 -I tools/select-tests.py main HEAD` in hull-core and every check it prints. For unit runs:
  - keep `/usr/local/bin` out of `PATH`;
  - set `HULL_TEST_TMPDIR` to a new `0700` directory under the scratch directory, removed afterwards;
  - run independent checks in parallel on Haiku sub-agents, each from a prepared script with its own log;
  - check every report against its log.

  Run the script of 2.3 once more on the final state. Verify that every printed check passes, or is recorded as unavailable in the session with its reason.
- [x] 3.2 Add an entry at the top of hull-core's `docs/validation.md` with:
  - the selector output and its `map sha256`;
  - the results of 1.1 to 3.1, including the block SHA-256 and the sibling branches with their commits;
  - the checks that shared an engine;
  - the checks unavailable in the session;
  - the follow-up below as pending.

  Commit it on the branch. Verify that `openspec validate version-workspace-openspec-history --strict`, `python3 -I tools/legacy-names.py` and `git diff --check main` pass.

## Follow-up after closure

- Push hull-core, the six wrappers and the ten kits, and check that their hosted CI is green.

## Workflow follow-up

- Archive the change after review, syncing `family-workspace` (new), `change-validation` and `product-naming`. Then merge the branch with `--no-ff` into `main` in hull-core and in each of the 16 sibling repositories.
- After the merge, delete the Claude memories that the block now covers (`family-changes-in-hull-core`, `workspace-history-location` and `session-scratch-location`), and update `MEMORY.md`.
