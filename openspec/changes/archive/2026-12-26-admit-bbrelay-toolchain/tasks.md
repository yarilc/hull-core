# Tasks

Apply this change only after `add-bbrelay-toolchain` has been verified, archived and merged onto `bbrelay-toolchain` `main` (design D1). Its inventory reads that kit's recipe, README and workflows, and its block sync commits on that kit's `main`. "The eighteen repositories" are `hull-core`, the six wrappers, the ten existing kits and `bbrelay-toolchain`. `bbrelay` is not one of them, and only task 8.2 touches it.

## 1. Starting state

- [x] 1.1 Verify the starting state of design D1:
  - `bbrelay-toolchain` `main` holds the merge of `add-bbrelay-toolchain`, and its `openspec/changes/archive/` holds the archived change;
  - each of the eighteen repositories is clean on `main`, except this change directory in `hull-core`;
  - `hull-core`, the six wrappers and the ten existing kits are equal to `origin/main`;
  - `hull-core` has no other active change (`openspec list --json`).

  Rebuild the scratch inventory of design D4 under `.scratch/admit-bbrelay-toolchain/`, and run `python3 -I tools/update-check.py inventory --inventory <scratch copy>` against the kit's `main`. Verify that it exits 0 with no gap and no differing copy; if not, revise design D4 before any edit. Then create the branch `admit-bbrelay-toolchain` in each of the eighteen repositories, and verify that all eighteen are on it.

## 2. `kit-ref-8` in the ten existing kits

- [x] 2.1 For each of the ten existing kits, run `python3 -I tools/propagate_kit.py ../<kit> kit-ref-8` from `hull-core`, then with `--apply` (design D2). Commit "Adopt kit-ref-8: bbrelay privacy baselines" on the kit's branch. Verify for each kit:
  - the dry run lists only `.github/scripts/privacy.py` and `tests/test_reference_copy.py`, apart from a removal of an ignored `.github/scripts/__pycache__` file;
  - `git diff --name-only main` lists only those two files;
  - `python3 -m unittest tests.test_reference_copy -v` passes;
  - `python3 -I .github/scripts/privacy.py check --ref refs/heads/admit-bbrelay-toolchain` passes.

## 3. The eleventh kit in the family lists (`family-alignment`, `family-workspace`)

- [x] 3.1 In `hull-core`, add `bbrelay-toolchain` at the end of `KITS` in `tools/parity.py`, and in its place in the sorted `KITS` of `tests/test_parity.py`, whose docstring then says "the eleven toolchain kits" (design D5). In `docs/propagation.md`, list the eleven kits in the "Toolchain kits" paragraph, and write "the eleven kits above" in the family alignment table. Verify that `python3 -B tools/parallel_tests.py test_parity` passes, `test_kits_match_the_propagation_guide` included.
- [x] 3.2 In the "Family workspace" block of `hull-core/AGENTS.md`, replace "the ten toolchain kits" with "the eleven toolchain kits". Then run `python3 -I tools/parity.py sync`. Verify:
  - `python3 -I tools/parity.py check` exits 0, with `table`, `block`, `section`, `specs` and `claude` aligned;
  - the block has one SHA-256 in the eighteen repositories and in the root `AGENTS.md`;
  - each sibling changed only its `AGENTS.md`, and no kit `AGENTS.md` has a CRLF line ending.

  Commit "Synchronize the family workspace block" on the branch of each of the seventeen siblings.

## 4. Bounded wait exemption (`upstream-update-admission`, `upstream-update-check`)

- [x] 4.1 In `tools/update-check.py`, accept the optional input field `wait_exempt_below` (design D3). `validate_inventory()` refuses a value that is not a final `X.Y.Z` in ASCII digits with no leading zero, an input whose scheme is not `semver` and an input without a `version` location. In `evaluate()`, a version release below the bound is not pending for its age, and gets the signal "under 36 hours: the 36-hour condition does not apply below `<bound>`". Update the module docstring. Add tests to `tests/test_update_check.py` with a fixture input that declares `1.0.0`. Verify that `python3 -B tools/parallel_tests.py test_update_check` passes with tests for:
  - a `0.2.0` published 3 hours before `--now` that becomes the candidate with the signal, with no pending entry and no recheck line;
  - a `1.0.0` published 3 hours before `--now` that is pending, with its time;
  - a `v0.3.0-rc.1` GitHub tag, read through the `bbrelay` tag pattern of design D4, that reaches `evaluate()` and is excluded and named as not general availability;
  - a burst of three young `0.x` releases that is still marked;
  - the three invalid declarations, each exiting 2 and naming the input before any query, the fake transport recording no request. The invalid values include one with a non-ASCII digit, such as `1.0.1٠`, and one with a leading zero.
- [x] 4.2 In `docs/propagation.md`, "Updating pinned upstream inputs", write 18 repositories. Below condition 4, add one paragraph for the bbrelay exemption: below `1.0.0` the 36-hour wait does not apply, every other condition does, the record says so, it ends at `1.0.0` by itself, and the inventory declares it with `wait_exempt_below`, which the tool honors and the guard test limits to `bbrelay`. Write a scratch list under `.scratch/admit-bbrelay-toolchain/` that maps each requirement and scenario of `specs/upstream-update-admission/spec.md` and `specs/upstream-update-check/spec.md` to the paragraph or test that covers it. Verify that every one has a line, and that `python3 -I tools/legacy-names.py` and `git diff --check` exit 0.

## 5. Inventory (`upstream-update-check`)

- [x] 5.1 In `tools/update-inputs.json` (design D4):
  - add `bbrelay-toolchain` at the end of `repositories.kits`;
  - add the `bbrelay-toolchain` locations to `actions-checkout-kits`, `actions-setup-python-kits`, `actions-attest-build-provenance-kits` and `psscriptanalyzer-kits`, with the patterns of `docgen-toolchain`;
  - add the input `bbrelay` with `wait_exempt_below` `1.0.0`, the source tag pattern of design D4, which accepts a pre-release suffix, its owner and its three copies.

  Add the guard test of design D3 to `InventoryGuardTests`, which also fails on a fixture copy that adds the field to the OpenSpec input. Verify:
  - `python3 -I tools/update-check.py inventory` exits 0 with no gap and no differing copy over the eighteen checkouts;
  - `inventory --input bbrelay` prints `version=0.1.0` with its owner and three copies;
  - the `bbrelay` source in `tools/update-inputs.json` holds the tag pattern of design D4, the one the pre-release test of 4.1 uses;
  - `python3 -B tools/parallel_tests.py test_update_check` passes, `test_repository_lists_match_the_family` and the guard test included.

## 6. Toolchain guide

- [x] 6.1 Add the `bbrelay-toolchain` row of design D5 to the repository table of `docs/templates/toolchains.md.tmpl`, after `openspec-toolchain`, and render with `python3 -I tools/render_docs.py`. Add an `[Unreleased]` entry for the row to `CHANGELOG.md`. Verify:
  - `python3 -I tools/render_docs.py --check` exits 0;
  - `python3 -B tools/parallel_tests.py test_render_docs` passes;
  - the row's repository and release links name `yarilc/bbrelay-toolchain`.

## 7. Checks, record, commits and merges

- [x] 7.1 Run what `python3 -I tools/select-tests.py main` prints for the `hull-core` branch, and keep its output with its `map sha256`. Run each kit check with a prepared script that has its own scratch directory and log under `.scratch/admit-bbrelay-toolchain/`, on a cheaper, faster model where subagents are available. Run at most two containers at once. For each of the ten existing kits, run the `kit-ref-7` validation pattern of design D2 on its branch. For each of the seventeen siblings, run `python3 -I tools/legacy-names.py ../<repository>` from `hull-core` and `git diff --check main`. Check every report against its log. Record a check that the session cannot run as unavailable, with its reason. Verify that every selected check passes or is recorded, and that `openspec validate admit-bbrelay-toolchain --strict` passes.
- [x] 7.2 Add a section "Change: `admit-bbrelay-toolchain` (<date>)" to `hull-core/docs/validation.md`. It holds:
  - the selector output and its `map sha256`;
  - the results of 7.1, with one row per kit;
  - the block SHA-256;
  - the SHA-256 of `tools/update-inputs.json`, with the inventory result;
  - the follow-up after closure.

  In the record "Add bbrelay and bbrelay-toolchain privacy baselines (2026-12-26)", move the pending `actionlint` bullet out of the hosted CI bullet to the top level of the follow-ups. Record hosted CI run `51989103663` on `77df74b` as passed (design D6). Commit on the branches, with the co-author trailer:
  - in `hull-core`: the code, the tests, the documentation and the records;
  - in each sibling: the commits of 2.1 and 3.2 only.

  Merge each branch into `main` with `--no-ff`. Verify on `main` in all eighteen repositories:
  - `git status --short` is empty, except this change directory in `hull-core`;
  - `python3 -I .github/scripts/privacy.py check --ref refs/heads/main` passes;
  - from `hull-core`, `python3 -I tools/parity.py check` and `python3 -I tools/update-check.py inventory` exit 0.

## 8. Shared memory and housekeeping

- [x] 8.1 Update the shared memory in `hull-core/openspec/workspace-history/memory/` (design D6):
  - `working-practices.md`: `bbrelay` is an independent sibling checkout outside the family, which the parity and inventory tools never cover; add `.bbrelay/` to "Workspace root: never delete these items";
  - `status.md`: hosted CI run `51989103663` passed on `77df74b`, bbrelay `v0.1.0` was published at 2026-12-26T18:24:20Z, and `admit-bbrelay-toolchain` is complete locally and awaits the push;
  - `open-items.md`: replace the bbrelay item with what remains: the push of the eighteen `main` branches, hosted CI, the kit release `bbrelay-toolchain` `v0.1.0` and the pending `actionlint` check.

  Update the `Updated:` lines and the index of `README.md`, and commit on `hull-core` `main`. Verify that `python3 -I .github/scripts/privacy.py staged` passes before the commit and that the memory names no personal data.
- [ ] 8.2 Ask the user for an explicit request to delete the branches `add-bbrelay-privacy-baselines` in `hull-core` and `add-bbrelay` in `bbrelay`. With that request, delete each with `git branch -d`, and only after verifying:
  - it is an ancestor of a published `main`, with `git merge-base --is-ancestor`;
  - the hosted CI of that `main` passed: run `51989103663` for `hull-core`, and the public Actions API for `bbrelay` `main`.

  Verify that `git branch --list` no longer shows them. Without the request, or when a check fails, keep the branch and add an item to `open-items.md`.
- [x] 8.3 Remove `.scratch/admit-bbrelay-toolchain/`. Verify that it no longer exists.

## Follow-up after closure

- Hosted CI on each of the eighteen published `main` commits, after the user's push. Record the runs in the record of 7.2.
- The `actionlint` check of `toolchain-kit/.github/workflows/{ci,release}.yml`, still pending from "Add bbrelay and bbrelay-toolchain privacy baselines (2026-12-26)", in a session that has the pinned image.

## Workflow follow-up

- Archive the change after review. This syncs `family-alignment`, `family-workspace`, `upstream-update-admission` and `upstream-update-check` into `openspec/specs/`.
- Push only when the user asks: the eighteen `main` branches, with `bbrelay-toolchain` `main` carrying `add-bbrelay-toolchain`.
- Publish `bbrelay-toolchain` `v0.1.0` following `toolchain-releases`, with the operator smoke record for `x86_64` and `aarch64`.
- The next `hull-ref-*` lets the wrappers render the new toolchain table row, and propagates the `kit-ref-8` privacy checker to them.
