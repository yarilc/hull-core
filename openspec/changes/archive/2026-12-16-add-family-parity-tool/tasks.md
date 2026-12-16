# Tasks

Scratch for this change goes under `.scratch/add-family-parity-tool/` in the workspace root.

## 1. The tool and its tests

- [x] 1.1 Create the branch `add-family-parity-tool` from a clean hull-core `main`. Write `tests/test_parity.py`. Each case builds a fixture workspace under `test_setting('TEST_TMPDIR')` and runs `python3 -I tools/parity.py --workspace <fixture>` as a subprocess. The fixture holds:
  - the seven Hull checkouts named in `setup/family-paths.json`, each with `agent/profile.json` (`display_name`), `AGENTS.md` with the block and the section (a `#` heading in one wrapper), `CLAUDE.md` and a contract with a seven-row parity table;
  - the ten kits of design D1, each with `AGENTS.md` and `CLAUDE.md`;
  - a root `AGENTS.md` and `CLAUDE.md`.

  Cover every scenario of the `family-alignment` spec:
  - an aligned workspace, where `check` exits 0 and prints `aligned` per item;
  - a kit block, the root block and a wrapper section that differ, where `check` exits 1 naming each path, `sync` writes them keeping the `#` heading, and `check` then exits 0;
  - a wrapper's own row edited in the wrapper, where `sync` copies it to the six other tables and leaves the other rows alone;
  - several rows edited in `hull-core`, where `sync --from hull-core` makes all seven tables equal to it;
  - `check block section` exits 0 while the tables differ;
  - a `CLAUDE.md` with an extra line, which `check` reports and `sync` leaves unchanged;
  - `sync` with nothing to write, which reports so;
  - each refusal of the spec (missing kit, missing or repeated markers, missing section, missing or repeated table, wrong cell count, missing row, row of no repository), each exiting 2 with every fixture file unchanged;
  - `KITS` equal to the kit list in `docs/propagation.md`, "Toolchain kits".

  Verify that the module fails before the tool exists. Run it with `HULL_TEST_TMPDIR` set to a new `0700` directory under the scratch directory.
- [x] 1.2 Write `tools/parity.py` following design D1 to D5:
  - Python 3.9-compatible;
  - a docstring with usage, sources and exit codes;
  - the table parser loaded from `tools/propagate.py` with `importlib`;
  - every file parsed before any write.

  Verify that `python3 -B tools/parallel_tests.py test_parity test_propagate` passes.
- [x] 1.3 Run the tool on the real workspace, from hull-core:
  - `python3 -I tools/parity.py check`;
  - then `python3 -I tools/parity.py sync`.

  Verify that `check` exits 0 and `sync` prints `nothing to write`, and that `git status --porcelain` stays empty in all 17 repositories. If `check` reports any difference, stop and show it to the user before any sync. Save both outputs under the scratch directory.

## 2. Test selection

- [x] 2.1 Update `tools/test-areas.json` as design D6 describes:
  - the `guidelines` check;
  - the `family-alignment` and `family-guidelines` areas;
  - `test_parity` in the `propagation` area.

  Verify:
  - `python3 -B tools/parallel_tests.py test_areas` passes;
  - `python3 -I tools/select-tests.py` on a scratch edit of `AGENTS.md`, reverted afterwards, prints `python3 -I tools/parity.py check block section` together with the render and legacy checks;
  - the selector range of the branch prints `test_parity`;
  - no selection prints a table check.

## 3. Procedure

- [x] 3.1 In `docs/propagation.md`, rewrite §4 as design D7 describes. Add a "Family alignment" section after "Toolchain kits", covering:
  - the three texts and their repositories;
  - their sources and owner rows;
  - `--from`;
  - the exit codes;
  - the rule to edit the block and the section only in `hull-core` and then sync.

  Verify:
  - every command in the new text runs as written on the workspace, with the same exit codes;
  - `python3 -I tools/render_docs.py --check` passes;
  - `python3 -I tools/legacy-names.py` passes.
- [x] 3.2 In the unversioned root `AGENTS.md`, change the note above the block to name `python3 -I tools/parity.py sync`, run from `hull-core`, as the way to copy the block. Verify that the block itself is unchanged, by `python3 -I tools/parity.py check block` exiting 0.

## 4. Verification and record

- [x] 4.1 Run `python3 -I tools/select-tests.py main HEAD` in hull-core and every check it prints. Add a compile of `tools/parity.py` and `tests/test_parity.py` under the Rocky 9 image's Python 3.9. For unit runs:
  - keep `/usr/local/bin` out of `PATH`;
  - set `HULL_TEST_TMPDIR` to a new `0700` directory under the scratch directory, removed afterwards;
  - run independent checks in parallel on Haiku sub-agents, each from a prepared script with its own log;
  - check every report against its log.

  Verify that every printed check passes, or is recorded as unavailable in the session with its reason.
- [x] 4.2 Add an entry at the top of hull-core's `docs/validation.md` with:
  - the selector output and its `map sha256`;
  - the red and green results of 1.1 and 1.2;
  - the real-workspace output of 1.3;
  - the results of 2.1 to 4.1;
  - the checks unavailable in the session;
  - the follow-up below as pending.

  Commit it on the branch. Verify that `openspec validate add-family-parity-tool --strict`, `python3 -I tools/legacy-names.py` and `git diff --check main` pass.

## Follow-up after closure

- Push hull-core, and check that its hosted CI is green.

## Workflow follow-up

- Archive the change after review, syncing `family-alignment` (new). Then merge the branch with `--no-ff` into hull-core `main`.
- After the merge, with the user's go-ahead, remove the parity source material from the workspace root: `.ref18-scripts/parity.py`, `.ref18-scripts/sync_parity.py`, `.release-ref13-logs/sync-parity.py` and `.scratch/version-workspace-openspec-history/`. Update the `workspace-cleanup-2026-12-16` memory.
