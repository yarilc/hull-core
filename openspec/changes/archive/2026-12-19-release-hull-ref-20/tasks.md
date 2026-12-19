# Tasks

## 1. Tag `hull-ref-20`

- [x] 1.1 Verify the starting state:
  - `hull-core` `main` is `a0107a6` and equal to `origin/main`;
  - `release-hull-ref-20` is `a0107a6` plus `a91a62b` and `1071684`;
  - no `hull-ref-20` tag exists;
  - the six wrappers are clean on `main` at the commits in design Context and pin `hull-ref-19`.

  Then, on the branch `release-hull-ref-20`:
  - name `hull-ref-20` in the tag list of `docs/propagation.md` and in the reference row of the parity table in `docs/network-contract.md`;
  - name `hull-ref-20` in the follow-up lines that wait for the next reference release, in the records since `hull-ref-19`: "Change `upgrade-session-engine-podman`", "Change `refresh-proxy-python-base`", "Change `migrate-guard-compiler-alpine`", "Change `fix-non-dumpable-guard-tests`" and "Native Linux release run of `hull-ref-19`";
  - in "Release `hull-ref-20`", move the recheck gate from the merge and tag to the push, in the candidate paragraph and in the follow-up list (design D1). The recheck stays pending there, as the first follow-up.

  Then run `python3 -I tools/select-tests.py` for the changes and everything it prints. Commit without the change directory (design D6).

  Verify:
  - `git diff --check`, `legacy-names.py` and the printed checks exit 0;
  - `git diff --name-only a0107a6 HEAD` lists only `docs/` files and the shared memory, and no file of the wrappers' manifest (design D1);
  - `privacy.py check --ref refs/heads/release-hull-ref-20` passes.
- [x] 1.2 Merge `release-hull-ref-20` into `main` with `--no-ff` ("Merge reference preparation for hull-ref-20"). Then:
  - run `python3 -I tools/propagate.py ../<wrapper> hull-ref-19 HEAD` for the six wrappers;
  - run the CI-equivalent packaging dry-run on the merge commit: `SOURCE_DATE_EPOCH` from it, `--source-repository yarilc/hull-core`, `--source-revision <sha>`, `sha256sum -c SHA256SUMS` and `--verify-archives`. Remove its output afterwards;
  - create the annotated tag with the message of design Migration Plan step 1;
  - add the dry-run result and the tag's commit to the release record, in a commit on `main`.

  Verify:
  - each dry run exits 0 with 14 modified files, `.github/scripts/privacy.py` added and no migration note;
  - the packaging dry-run verified both archives;
  - `git cat-file -t refs/tags/hull-ref-20` prints `tag`;
  - `git rev-parse 'refs/tags/hull-ref-20^{commit}'` is the merge commit;
  - `hull-ref-19` still peels to `7d06d4e`;
  - `privacy.py check --ref refs/tags/hull-ref-20` and `--ref refs/heads/main` pass.

## 2. Adopt `hull-ref-20` in the six wrappers

- [x] 2.1 In `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz` and `hull-slate`, on the branch `adopt-hull-ref-20`:
  - run `python3 -I tools/propagate.py ../<wrapper> hull-ref-19 hull-ref-20`, then the same with `--apply`;
  - review the two `AGENTS.md` lines that the plan names (design D3).

  Verify for each wrapper:
  - `migration_notes()`, called from `hull-core` on the checkout, returns `[]`;
  - `python3 -I tools/render_docs.py --check --target ../<wrapper> --tag hull-ref-20` exits 0;
  - `tests/test_reference_copy.py` pins `hull-ref-20` and its commit;
  - `git diff --stat` lists only the copied files, `.github/scripts/privacy.py`, the manifest, the rendered docs and the documents whose tag references `--apply` rewrote;
  - `python3 -I .github/scripts/privacy.py check --ref refs/heads/adopt-hull-ref-20` passes after the commit in 2.3.
- [x] 2.2 In each wrapper, create an `adopt-hull-ref-20` OpenSpec change with the `network-egress` delta of design D4.

  Validate it with `openspec validate adopt-hull-ref-20 --strict`, then archive it with the spec synced. Verify:
  - the wrapper's main spec states that the waiting guard is non-dumpable;
  - its "Confined supervisor" scenario carries the descriptor and memory line;
  - `openspec validate --specs --strict` reports nothing beyond the warnings of the wrapper's `main`;
  - the planned agent CLI change is unchanged.
- [x] 2.3 In each wrapper, run the printed session checklist (design D5):
  - through one Haiku subagent per wrapper, with a prepared script and its own log under `.scratch/release-hull-ref-20/`, checked against its log;
  - the runner modes serially in the main session, where the images build and the cases fit two containers.

  Then:
  - record "Adoption of `hull-ref-20`" in `docs/validation.md`, from the plan's template. It holds the checklist map, the citation of the reference's release record, the unavailable checks with their reasons and the pending follow-up;
  - add the result to the wrapper's Real enforcement cell;
  - commit with the printed message and the co-author trailer;
  - run the packaging dry-run on that commit (`--source-repository yarilc/<wrapper>`, `--source-revision <commit>`, `sha256sum -c` and `--verify-archives`), record its result, remove its output, and merge `adopt-hull-ref-20` into the local `main`.

  Verify for each wrapper:
  - the working tree is clean;
  - every checklist entry passed or is recorded as unavailable with its reason;
  - the dry-run verified both archives;
  - `privacy.py check --ref refs/heads/main` passes.

## 3. Family parity and shared memory

- [x] 3.1 Run `python3 -I tools/parity.py sync`, then `python3 -I tools/parity.py check table`. Commit the contracts it wrote:
  - in each wrapper on `main`;
  - in `hull-core` through the branch `sync-parity-hull-ref-20`, merged with `--no-ff`.

  Verify:
  - `python3 -I tools/parity.py check` prints `table: aligned`, `block: aligned` and `section: aligned`;
  - `test_alignment` passes in `hull-core` and in the six wrappers;
  - all six manifests pin `hull-ref-20`;
  - `git status --short` and `git diff --check` are empty in all seven repositories, except for this change's untracked directory.
- [x] 3.2 Update the shared memory in `hull-core`, on `sync-parity-hull-ref-20` before its merge:
  - in `status.md`, the local tag `hull-ref-20`, the six adoptions, and that nothing is pushed before the proxy recheck holds;
  - in `open-items.md`:
    - rewrite "`hull-ref-20` release" so that the recheck at or after 2026-12-20T23:07:22Z gates the push, not the merge and tag, and state what a failed recheck does (design D2 and D7);
    - close the release preparation and adoption items;
    - close "Privacy check on the wrappers" once each wrapper's check passes;
    - keep the proxy recheck, the push, the host runs, `--hull-setup` and the hosted CI as pending.

  Verify that each entry points to its record, that no line still makes the merge or the tag wait for the recheck, that `privacy.py staged` passes, and that the `Updated:` lines and the README index are current.
- [x] 3.3 Check the contents of `.scratch/release-hull-ref-20/`, then remove it, with any worktree it holds. Verify that the directory no longer exists and that `git worktree list` shows only the main checkouts.

## Workflow follow-up

- Archive `release-hull-ref-20` (`skip_specs`, no spec sync). Commit the archive on a branch after a fast-forward to `main`, and merge it with `--no-ff`. Push only when the user asks, and only after the recheck below holds.
- Delete the merged local branches on request, with `git branch -d`.

## Follow-up after closure

- **Push gate:** at or after 2026-12-20T23:07:22Z, with network access, the proxy base recheck of design D2, with scripts under `.scratch/proxy-recheck/`. Record the result in "Change `refresh-proxy-python-base`" and in "Release `hull-ref-20`", through a commit on `hull-core` `main`. If `239247b4474b` was withdrawn or superseded by a fix of its own, push nothing: a new emergency check opens its own change, which follows design D7.
- Once the recheck holds and the user asks, push `hull-core` `main`, the tag `hull-ref-20` and the six wrappers' `main`. Check hosted CI in all seven repositories, including the new privacy step.
- `bash tools/release-run.sh hull-ref-20` on WSL: pending.
- `bash tools/release-run.sh hull-ref-20` on the native Linux host: pending.
- From `hull-core` on WSL or the native Linux host: `bash tools/adoption-run.sh ../<wrapper> hull-ref-19 hull-ref-20`, for each of the six wrappers.
- Rerun `--hull-setup` for every installed wrapper on each host, because the proxy, engine and guard images change.
- `--guard` on the macOS and Windows Podman machines, which checks the observer of the rewritten guard tests (the `fix-non-dumpable-guard-tests` follow-up).
- The manual steps that `tools/release-run.sh` lists as not run.
