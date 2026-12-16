# Tasks

## 1. Reproduce the rewrite on disposable clones

- [x] 1.1 Create the branch `keep-parity-history-commits` from hull-core `main`. Then reproduce the defect, following design decision 4, in the new scratch directory `/Volumes/SSD1/Workspace/sandboxes/.keep-parity-check/`, which is outside every repository:
  - clone `hull-core`, `hull-jade` and `hull-amber` side by side;
  - create the scratch tag `hull-ref-19` at the `hull-core` clone's `main`;
  - from the `hull-core` clone, run `python3 -I tools/propagate.py ../hull-jade hull-ref-18 hull-ref-19 --apply`, then the same for `../hull-amber`.

  Verify that, in each target clone, `git diff -- docs/network-contract.md` shows the hull-core row's link `blob/93259e4095c57536d51be6c6b385d43907f9dd48/docs/validation.md#release-hull-ref-18-2026-12-15` rewritten to the scratch tag's commit. Note the dry run's documents line for each target. Keep the scratch directory for 3.1. Check that the real checkouts are clean and that the real `hull-core` has no `hull-ref-19` tag.

## 2. Commit rule in the network contract rewrite

- [x] 2.1 In `tests/test_propagate.py`, apply design decision 3:
  - add a commit-pinned record link to the `CONTRACT` fixture, in the reference row's real enforcement cell and in the Codex row;
  - make `adopted_contract()` move the old commit only outside the parity table;
  - add a test showing that, after `--apply`, both links still name the old commit, while the reference line and the closing "Commit … is the copied state." line name the new commit;
  - update the dry run's expected documents line in `test_dry_run_plans_without_writing`.

  Verify that the new and updated assertions fail against the unchanged `tools/propagate.py`.
- [x] 2.2 In `rewrite_contract()` (`tools/propagate.py`), apply design decisions 1 and 2. In the parity table, move the old commit only in the contract adoption cells of the target's row and of the reference row; outside the table, move it after the reference line pair. Add the old-commit mentions kept in the table to the kept count. Update the `rewrite_contract()` docstring and the `CONTRACT` comment, which still say that the old commit moves anywhere. Verify that `python3 -B tools/parallel_tests.py test_propagate test_adoption_run` passes, with `HULL_TEST_TMPDIR` set to a new directory on the workspace mount, removed afterwards.
- [x] 2.3 Update `docs/propagation.md`:
  - in the step that lists the `--apply` rewrites, the old commit moves outside the parity table and in the two contract adoption cells;
  - the paragraph on what the rest of the contract keeps names the commit-pinned record links in real enforcement cells;
  - in the dry-run list, the network contract's kept count covers old-tag and old-commit mentions.

  Verify that `grep -n 'old commit wherever' docs/propagation.md` finds nothing, and that every changed sentence matches the requirement "Network contract references" in this change's delta spec.

## 3. Integration and record

- [x] 3.1 Rerun design decision 4 with the fix in `.keep-parity-check/`:
  - fetch the branch into the `hull-core` clone and move the scratch tag `hull-ref-19` to its head;
  - reset both target clones to their original `main`;
  - run the dry run and `--apply` against `hull-jade` and `hull-amber`.

  Verify, in each target, that the four hull-core record links are byte-identical. Check that the target's and the reference's contract adoption cells name `hull-ref-19`. In `hull-jade`, check that the reference line names `hull-ref-19` with the scratch tag's commit. Check that each dry run's kept count is higher than in 1.1 by the links now kept. Then remove `.keep-parity-check/`. Confirm that the real checkouts are clean and that the real `hull-core` has no `hull-ref-19` tag.
- [x] 3.2 Commit the work on the branch and run `python3 -I tools/select-tests.py main HEAD` and every check it prints. For unit runs:
  - keep `/usr/local/bin` out of `PATH`;
  - set `HULL_TEST_TMPDIR` to a new directory on the workspace mount, removed afterwards;
  - run independent checks in parallel on Haiku sub-agents, each from a prepared script with its own scratch directory;
  - check every report against its log.

  Verify that every printed check passes, or is recorded as unavailable in the session with its reason. A check that fails on `main` too is recorded as a pre-existing failure.
- [x] 3.3 Add an entry at the top of `docs/validation.md` with:
  - the selector output and its `map sha256`;
  - the results of 3.2, naming the checks that shared an engine;
  - the reproduction of 1.1 and the clone results of 3.1, with both dry runs' documents lines;
  - the checks unavailable in the session;
  - the follow-up items below as pending.

  Commit the entry on the branch. Verify that `openspec validate keep-parity-history-commits --strict`, `python3 -I tools/legacy-names.py` and `git diff --check main` pass.

## Follow-up after closure

- Push hull-core and check that its `verify` job is green.
- At the next reference adoption, check that the dry run's kept count for `docs/network-contract.md` includes the hull-core row's record links, and that the applied run leaves them unchanged in all six wrappers.

## Workflow follow-up

- Archive the change after review, sync the `reference-propagation` spec, then commit and merge the branch into hull-core `main` with `--no-ff`.
