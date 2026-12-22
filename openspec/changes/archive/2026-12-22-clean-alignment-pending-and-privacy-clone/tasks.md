# Tasks

Session scratch goes under `.scratch/clean-alignment-pending-and-privacy-clone/` in the workspace root, with one directory and one log per subagent run. A run that needs native storage uses a new `0700` directory under `/hull-scratch/clean-alignment-pending-and-privacy-clone/`. Unit checks run in parallel Claude Haiku subagents, each from a prepared script that sets the working directory, a `PATH` without `/usr/local/bin` and its own `HULL_TEST_TMPDIR`, and runs under `timeout 590`. Containers run one at a time. Every report is checked against its log.

## 1. Adoption-pending entries in `tests/test_alignment.py`

- [x] 1.1 On a branch `clean-alignment-pending-and-privacy-clone` from `hull-core` `main` (`fabf8ca` when planned; record the actual commit), first check that the six wrappers are clean on `main` and pin `hull-ref-20`. Then add `test_pending_exception_follows_the_legacy_pin` (design D2) next to the two tests it replaces, and delete `test_amber_exception_follows_the_legacy_pin` and `test_storage_migration_exceptions_follow_the_legacy_pin`. Verify:
  - `python3 -B tools/parallel_tests.py -k FamilyTableAlignment test_alignment` passes with the 11 entries still present;
  - the new test fails when `family_differences` is called with an empty pending map in its first step, a mutation run once and then reverted.
- [x] 1.2 Set `ADOPTION_PENDING = {}` with the comment of design D1. Remove `AMBER_OPEN_SPEC`, `OPAL`, `QUARTZ`, `SLATE`, `SLATE_CACHE` and the comment above them. Leave `product_on_legacy_pin`, `family_differences` and the stale-entry check unchanged. Verify:
  - `python3 -B tools/parallel_tests.py test_alignment` passes, and `FamilyTableAlignment` prints no "pending for" line;
  - `grep -nE "hull-ref-1[27]|AMBER_OPEN_SPEC|SLATE_CACHE" tests/test_alignment.py` finds nothing;
  - `python3 -B tools/parallel_tests.py test_propagate` passes, because `shared_set` still reads `SHARED_TESTS` from the edited file.
- [x] 1.3 Edit `docs/propagation.md` as design D5 says: shorten the Amber bullet in "First adoption with toolchain state", and replace the paragraph starting "Amber's `.config/openspec` entry" with the general paragraph. Verify:
  - `grep -n "fails in the reference until then" docs/propagation.md` finds nothing;
  - the new paragraph matches the code of 1.2. It names the tag tie, the stale-entry rule and the manual removal.
  - `git diff --check` passes.

  Commit group 1 without the change directory, with the co-author trailer.

## 2. Linked worktree case in `tests/test_privacy.py`

- [x] 2.1 Rewrite `test_documented_hook_commands_share_installation_with_linked_worktree` on `self.repo` and a worktree linked to it, with the steps and assertions of design D3. Verify, each from a prepared script with its own log:
  - with `HULL_TEST_TMPDIR` under `.scratch/` on the `virtiofs` workspace, the case passes in 5 runs alone, and `python3 -B tools/parallel_tests.py test_privacy` passes all 34 tests;
  - with `HULL_TEST_TMPDIR` under `/hull-scratch/`, the case passes alone, and the module passes;
  - with the `hooks install` call removed, the case fails because the worktree commit succeeds. This mutation is run once and then reverted;
  - `grep -n '"clone"' tests/test_privacy.py` shows only the shallow clone case.

  Commit without the change directory, with the co-author trailer.

## 3. Branch checks

- [x] 3.1 Run `python3 -I tools/select-tests.py main` for the branch, and keep its output and `map sha256` for the record. Run everything it prints, unit modules through `tools/parallel_tests.py`, split among Haiku subagents. A Python 3.9 compile runs in the image the selector names, with `--network=none`. Verify:
  - every printed check passes, or is kept for the record as unavailable in the session, with its reason;
  - `python3 -I tools/legacy-names.py .` and `git diff --check main` exit 0;
  - `python3 -I .github/scripts/privacy.py check --ref refs/heads/clean-alignment-pending-and-privacy-clone` passes;
  - each subagent report matches its log.

## 4. Records and shared memory

- [x] 4.1 In `docs/validation.md`, add "Change `clean-alignment-pending-and-privacy-clone` (<date>)" with the content of design D5:
  - the 11 removed entries;
  - the corrected diagnosis, with the spike results from design.md;
  - the results of 1.1, 1.2 and 2.1, the two mutation checks included;
  - the selector output and its `map sha256`, and the results of 3.1;
  - the checks unavailable in the session;
  - the follow-up.

  Add the pointer sentence to "Privacy test: runner variables (2026-12-21)". Verify that `git diff --check`, `python3 -I tools/legacy-names.py .` and `python3 -I .github/scripts/privacy.py staged` pass.
- [x] 4.2 Update the shared memory on the same branch, as design D5 says:
  - in `open-items.md`, remove the two "Small cleanups" bullets, keep the `hull-cobalt` bullet, and add the candidate `virtiofs` clone item with a pointer to the new record;
  - in `session-environment.md`, add the trap entry with its "How to apply", and correct the `/hull-scratch` line;
  - in `README.md`, update the `Updated:` lines.

  Verify that each new entry names its record, and that no entry names the user or an account.
- [x] 4.3 Commit the records, then merge the branch into `main` with `--no-ff` using `Merge clean-alignment-pending-and-privacy-clone`. Verify:
  - `python3 -B tools/parallel_tests.py test_alignment test_privacy` passes on `main`;
  - `python3 -I .github/scripts/privacy.py check --ref refs/heads/main` passes;
  - `git status --short` is empty.
- [x] 4.4 Check the contents of `.scratch/clean-alignment-pending-and-privacy-clone/` and of `/hull-scratch/clean-alignment-pending-and-privacy-clone/`, then remove both. Verify that neither directory exists, and that `git worktree list` in `hull-core` shows only the main checkout.

## Workflow follow-up

- Archive `clean-alignment-pending-and-privacy-clone`, syncing `toolchain-state`, on a branch merged into `main` with `--no-ff`, when the user asks.
- Delete the merged branches on request, with `git branch -d`.

## Follow-up after closure

- The user pushes `hull-core` `main`. Then check hosted CI on the exact commit, `test_alignment` and `test_privacy` included.
- The next `hull-ref-*` carries the new `tests/test_alignment.py` to the six wrappers. Each adoption checklist runs `tests.test_alignment` in the wrapper, and it must pass with the empty map.
- The candidate `virtiofs` clone item in `open-items.md` waits for the user's request.
