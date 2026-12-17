# Tasks

Scratch for this change goes under `.scratch/rebuild-local-images-after-machine-recreation/` in the workspace root, and is removed once its results are in `docs/validation.md`. Unit tests run with `python3 -B tools/parallel_tests.py <modules>`, with `HULL_TEST_TMPDIR` pointing at a directory in the scratch.

## 1. Preparation

- [x] 1.1 Create the branch `rebuild-local-images-after-machine-recreation` from a clean local `main` in `hull-core`, and create the scratch directory with a `logs/` subdirectory. Verify that `git status --short` is empty on the new branch.

## 2. Guidance names local-image toolchains

- [x] 2.1 First add tests to `tests/test_toolchains.py` and confirm that they fail:
  - `local_image_toolchains()` returns the sorted names whose manifest `images` hold a record with a `local` key, and leaves out file-only and digest-pinned toolchains.
  - On a machine host, with an old-format store, the message from `add`, `verify`, `launch-env` and `old_store_check()` names a local-image toolchain with the rebuild step: build it again in the new machine, for example with its kit, then add the recipe it writes. It does not name a digest-pinned toolchain that way.
  - On a machine host with no local-image toolchain, the message is unchanged.
  - On native Linux, the message is unchanged.

  Then change `old_store_guidance()` to take the installed toolchain mapping, add `local_image_toolchains()`, and update the four callers (design D1). `launch_env()` reads `installed(library)` only in its old-store branch. Verify that `python3 -B tools/parallel_tests.py test_toolchains test_setup` shows no failure beyond the baseline on `main`.

## 3. Restore reports a lost local image

- [x] 3.1 First add a test to `tests/test_toolchains.py` and confirm that it fails. On a machine host, a saved recipe `db` lists a local image the fake engine does not have, and a saved recipe `solo` is file-only. `restore`:
  - fails `db` with its image ID and the rebuild step, before any source fetch or helper call;
  - restores `solo`;
  - exits 1.

  Add a second case where the engine has the image under the recorded ID, and `db` is restored. Then add the pre-check to `restore()` next to the missing-archive check (design D2). Verify that `python3 -B tools/parallel_tests.py test_toolchains` shows no failure beyond the baseline on `main`.

## 4. Documentation

- [x] 4.1 Update `docs/templates/toolchains.md.tmpl` (design D3):
  - the restore bullet says that recipes with local images are not restored after a machine recreation, and that their dependents are restored by a second `restore` once the rebuilt toolchains are added;
  - the "Local images on macOS and Windows" section gains a "Machine recreated" bullet.

  Render with `python3 -I tools/render_docs.py`, and verify that `python3 -I tools/render_docs.py --check` passes.
- [x] 4.2 Update the macOS and Windows bullet of the store rebuild in `docs/setup.md` with the local-image rebuild step, and add an `[Unreleased]` line to `CHANGELOG.md`. Verify that `grep -n 'kit' docs/setup.md` shows the new step, and that the documentation tests the selection lists pass.

## 5. Validation

- [x] 5.1 Commit the work on the branch. Run `python3 -I tools/select-tests.py main HEAD --checklist`, and keep its output and `map sha256` for the record. Write one script per independent check under the scratch directory, each with its own log. Run them in parallel through Haiku subagents, and check each report against its log. Compare the failures with the same modules on `main`, and fix every failure the change causes. Verify that every selected check passes, matches the `main` baseline, or is recorded as unavailable.
- [x] 5.2 Add the change's record to `docs/validation.md`. It contains:
  - the selection and its `map sha256`;
  - each check with its result, and the baseline failures it shares with `main`;
  - as unavailable in the session, with its reason: a real machine recreation followed by the restore and a kit rebuild.

  Commit it, and verify that `git status --short` is empty.
- [x] 5.3 Remove `.scratch/rebuild-local-images-after-machine-recreation/` after checking its contents. Verify that the directory no longer exists.

## Workflow follow-up

- Archive the change, syncing its delta specs into `toolchain-library` and `container-setup`, then merge the branch into the local `main`. Push only when the user asks.
- The next reference release carries this change to the six wrappers, together with `use-native-overlay-in-session-engine`.

## Follow-up after closure

- On a macOS host, run the upgrade end to end: setup stops on the old-format store, then remove the machine, rerun setup and accept the restore, rebuild the local-image toolchains with their kits, and add the recipes they write.
