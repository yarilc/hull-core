# Tasks

Scratch for this change goes under `.scratch/use-native-overlay-in-session-engine/` in the workspace root, and is removed once its results are in `docs/validation.md`. The spike scripts of the design are not kept: the design records their commands and results.

## 1. Preparation

- [x] 1.1 Create the branch `use-native-overlay-in-session-engine` from a clean local `main` in `hull-core`, and create the scratch directory with a `logs/` subdirectory. Verify that `git status --short` is empty on the new branch.

## 2. Engine on kernel overlay

- [x] 2.1 First add tests to `tests/test_engine.py` and confirm that they fail:
  - `container_options()` has no `/dev/fuse` and keeps `--device=/dev/net/tun`. The existing expected list at line ~434 changes.
  - `launcher/engine/storage.conf` sets `mount_program = ""` and `mountopt = "nodev"` under `[storage.options.overlay]` (design D1).
  - The Containerfile runs `chown -R -h podman:podman /opt/hull-engine/probe-rootfs` after creating the skeleton (design D3).

  Then change the three files, and update the `container_options()` docstring and the Containerfile comments. Verify that `python3 -I -m unittest tests.test_engine` passes.
- [x] 2.2 In `setup/toolchains.py`, drop `--device /dev/fuse` from `store_command()`, with a test in `tests/test_toolchains.py` that the helper command has no `--device` option. Verify that `python3 -I -m unittest tests.test_toolchains` passes.
- [x] 2.3 In `network/qualify.py`, `ENGINE_STATE` reports `fuse=absent` or `fuse=present`, and the gate expects `fuse=absent` (design D2). Update the fake engine state in `tests/test_qualification.py` (line ~314), and add a case where `fuse=present` fails the gate with the hardening message. Verify that `python3 -I -m unittest tests.test_qualification` passes.

## 3. Old-format store guard

- [x] 3.1 Add `store_format_old(library)` to `setup/toolchains.py` (design D4). First add tests for each case and confirm that they fail:
  - no store, or no marker file, gives false;
  - `false` gives false;
  - `true` and `true\n` give true;
  - other content gives false;
  - a symlink, a file over 64 bytes and an unreadable file give true.

  Verify that the tests pass.
- [x] 3.2 Guard `add` and `restore` through `_install_recipe()`, and guard `verify`, for toolchains that list images (design D6). Share one guidance message with setup, depending on the platform (design D5). Test each case:
  - **`add` with images:** it fails before any fetch or helper call, and the library is unchanged.
  - **`add` and `verify` of a file-only toolchain:** they proceed.
  - **`restore`:** it skips the image recipe with the guidance, restores an independent file recipe, and exits nonzero.
  - **`verify` with images:** it starts no check engine.
  - **`remove`:** it still calls the helper's `rmi`, and leaves the marker alone.

  Verify that `python3 -I -m unittest tests.test_toolchains` passes.
- [x] 3.3 In `launch_env()`, leave out the `store` line and add the guidance warning when the store is old-format. Test that `launch-env` then prints no `store` line, prints the warning on stderr, and keeps the `path`, `env` and `state` lines. Verify that `python3 -I -m unittest tests.test_toolchains` passes.

## 4. Setup

- [x] 4.1 In `setup/setup.py`, check the store as design D5 describes, and test each branch in `tests/test_setup.py`:
  - **Image toolchains, macOS entry:** setup stops before the review prompt. The message names the toolchains, `podman machine rm` with the default machine name, and the restore offer.
  - **Image toolchains, Windows entry:** the same.
  - **Image toolchains, native Linux:** setup stops before the review prompt. The message names the toolchains with the remove, rerun and add steps.
  - **No listed image, no engine:** the deletion appears among the reviewed mutations. After consent, it runs `podman unshare rm -rf <store>` under the library lock, and is reported in the changes.
  - **No listed image, an engine running:** setup stops naming the session, and runs no deletion.
  - **Store absent, or marker `false`:** setup takes no store action.

  Verify that `python3 -I -m unittest tests.test_setup` passes.

## 5. Documentation

- [x] 5.1 Update `docs/templates/toolchains.md.tmpl` (design D7):
  - the hardening exceptions without FUSE;
  - in the container-tests section, the kernel overlay storage and the keep-id cost, measured at about 1.5 s per nested container start against about 60 ms in the default user namespace.

  Render with `python3 -I tools/render_docs.py`. Verify that `python3 -I tools/render_docs.py --check` passes, and that `grep -n -i fuse docs/toolchains.md` finds no engine device.
- [x] 5.2 Update:
  - `docs/network-contract.md`: the engine exceptions without FUSE;
  - `docs/setup.md`: the upgrade note gains the one-time store rebuild, the machine-host and native Linux paths, and the rollback effect;
  - `CHANGELOG.md`: an `[Unreleased]` entry marked breaking.

  Verify that `grep -rn -i 'fuse' docs/network-contract.md docs/setup.md` finds no engine device, and that the documentation tests the selection lists pass.

## 6. Validation

- [x] 6.1 Commit the work on the branch. Run `python3 -I tools/select-tests.py main HEAD --checklist`, and keep its output and `map sha256` for the record. Write one script per independent check under the scratch directory, each with its own log. Run them in parallel through Haiku subagents, and check each report against its log. The runtime checks must include the qualification through the real wrapper, which covers design D3 and the `fuse=absent` state, and a session engine that runs a library systemd image. Fix every failure the change causes. Record a failure caused by the session's nesting (design D8) as unavailable, with its reason. Verify that every selected check passes or is recorded as unavailable.
- [ ] 6.2 Add the change's record to `docs/validation.md`:
  - the selection and its `map sha256`;
  - each check with its result, naming the checks that shared an engine;
  - the spikes, by reference to the design;
  - as unavailable in the session, with their reasons: the macOS upgrade end to end (setup stop, machine removal and restore), a Windows WSL machine, and a native Linux host.

  Commit it, and verify that `git status --short` is empty.
- [ ] 6.3 Remove `.scratch/use-native-overlay-in-session-engine/` after checking its contents. Verify that the directory no longer exists.

## Workflow follow-up

- Archive the change, syncing its delta specs into `session-container-engine`, `toolchain-library` and `container-setup`, then merge the branch into the local `main`. Push only when the user asks.
- The next reference release carries the change to the six wrappers, through its own adoption change.
- Separate changes from the same exploration: the engine's task budget, where the engine API stopped answering at about six parallel systemd targets, and its CPU budget.

## Follow-up after closure

- The checks of 6.2 that the session cannot run: the runtime modes with a freshly built engine image, the macOS upgrade end to end, a Windows WSL machine and a native Linux host.
