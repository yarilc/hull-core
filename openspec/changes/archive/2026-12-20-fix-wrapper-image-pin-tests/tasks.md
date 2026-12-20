# Tasks

## 1. Checklist and reference test in `hull-core`

- [x] 1.1 On a branch `fix-wrapper-image-pin-tests` from `main` `d2ee433`:
  - in `tools/propagate.py` `checklist()`, add to the host unit command the target's own unit modules that the map names for the changed files (design D3);
  - in `tests/test_propagate.py`, cover the four scenarios of the added requirement, and give the `hull-ref-36` case a fixture target with `tests/test_image_pins.py` and `tests/test_setup_wrapper.py`;
  - in `docs/propagation.md`, extend the checklist's "Always: `unit`" entry with the rule.

  Verify:
  - `python3 -B tools/parallel_tests.py test_propagate test_adoption_run` passes;
  - `python3 -I tools/propagate.py --checklist ../<wrapper> hull-ref-19 hull-ref-20` lists `tests.test_image_pins` after the three fixed modules for all six wrappers, and lists neither `tests.test_guard` nor `tests.test_setup`.
- [x] 1.2 In `hull-core`'s own `tests/test_image_pins.py`, take the `unpinned package` case's gcc specification from the recipe (design D1 and D2). Verify that `python3 -B tools/parallel_tests.py test_image_pins` passes and that the case still fails when the recipe drops the gcc pin.
- [x] 1.3 Run `python3 -I tools/select-tests.py` for the working tree's changes, and everything it prints. Commit without the change directory.

  Verify:
  - every printed check passes, or is recorded as unavailable in the session with its reason;
  - `git diff --check` and `legacy-names.py` exit 0;
  - `privacy.py check --ref refs/heads/fix-wrapper-image-pin-tests` passes.

## 2. Fix and verify the wrappers

- [x] 2.1 In `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz` and `hull-slate`, on a branch `fix-wrapper-image-pin-tests` from `main`:
  - apply the D1 edit to `tests/test_image_pins.py`;
  - in "Adoption of `hull-ref-20`", replace the follow-up line that holds the push for the proxy recheck with the push of 2026-12-19, the failed hosted CI and this change.

  In `hull-opal`, on the same branch name, make only the record correction, with its passing CI. Commit each with the co-author trailer.

  Verify that the diff of each of the five touches only those two files, and `hull-opal`'s only `docs/validation.md`.
- [x] 2.2 Adapt `.scratch/ci-units/run.sh` to compare the fix commit with the current `main`, and add the CI-equivalent packaging dry-run at the fix commit (`--source-repository yarilc/<wrapper>`, `--source-revision <commit>`, `sha256sum -c SHA256SUMS`, `--verify-archives`). Run it through one Haiku subagent per wrapper, each with its own directory and log, and no more than two containers at once. Check every report against its log.

  Verify for each of the five:
  - the `unpinned package` case fails only at `main`;
  - no failure occurs at the fix commit that `main` lacks;
  - the dry-run verified both archives.

  For `hull-opal`, verify that the dry-run passes.
- [x] 2.3 In each of the six wrappers, verify the branch, then merge it into the local `main` with `--no-ff`.

  Verify on the branch:
  - `python3 -I ../hull-core/tools/legacy-names.py .`, `git diff --check` and `python3 -I .github/scripts/privacy.py check --ref refs/heads/fix-wrapper-image-pin-tests` pass.

  Verify after the merge:
  - the working tree is clean;
  - `privacy.py check --ref refs/heads/main` passes.

## 3. Records

- [x] 3.1 In `hull-core` `docs/validation.md`, on the branch of group 1, record "Change `fix-wrapper-image-pin-tests` (2026-12-19)":
  - the hosted CI results by repository, with the failing step and case;
  - the reproduction and its baseline comparison;
  - the published state checked over HTTPS;
  - the fix commits and results of each wrapper;
  - the selector output with its `map sha256`;
  - the checks unavailable in the session;
  - the pending follow-up.

  In "Release `hull-ref-20`", point the adoption paragraph to this record.

  Verify that `git diff --check`, `legacy-names.py` and `privacy.py staged` pass.
- [x] 3.2 Update the shared memory on the same branch:
  - in `status.md`:
    - the kits' `main` and `kit-ref-6` are published;
    - the tags are checked on GitHub;
    - the hosted CI results;
    - how a session reads public refs and CI over HTTPS;
  - in `open-items.md`:
    - close the `hull-ref-19` item for checking the tags on GitHub;
    - close the hosted CI reports of the earlier pushes, now known;
    - add the pending push of this fix and its CI check.

  Merge the branch into `main` with `--no-ff`.

  Verify that each entry names its record, that the `Updated:` lines are current, and that `privacy.py check --ref refs/heads/main` passes.
- [x] 3.3 Check the contents of `.scratch/ci-units/`, then remove it. Verify that the directory no longer exists and that `git worktree list` shows only the main checkouts in the seven repositories.

## Workflow follow-up

- Archive `fix-wrapper-image-pin-tests`, syncing `reference-propagation`, on a branch merged into `main` with `--no-ff`. Push only when the user asks.
- Delete the merged branches on request, with `git branch -d`.

## Follow-up after closure

- The user pushes `hull-core` `main` and the six wrappers' `main`. Then check hosted CI in the seven repositories; the five wrappers must pass "Host unit tests".
- The proxy base recheck at or after 2026-12-20T23:07:22Z, as "Release `hull-ref-20`" states.
