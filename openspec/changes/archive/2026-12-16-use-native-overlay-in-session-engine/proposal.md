# Proposal

## Why

Parallel Ansible tests on the `al2023-systemd` and `rocky9-systemd` images are slow in the session engine. One measured cause is storage. The engine image inherits `mount_program = "/usr/bin/fuse-overlayfs"` from its `quay.io/podman/stable` base, so every nested container's root file system goes through a user-space FUSE daemon. Two spikes ran on the macOS Podman Machine (kernel 7.2) with the session engine's budgets of 2 CPUs and 4 GiB. Replacing fuse-overlayfs with the kernel's overlay gave these results:
- with two parallel systemd targets, the case the operator normally runs, a test run dropped from 8.3 s to 3.0 s, and the engine CPU it used dropped from 7.3 s to 3.4 s;
- file reads, copies and deletions ran 10 to 30 times faster;
- systemd booted about twice as fast.

Every supported host can use it. Hull requires Landlock ABI 3, hence a Linux kernel of 6.2 or later, and kernel overlay works rootless in the engine's nested user namespace from that version.

## What Changes

- **Engine storage:**
  - The engine image's storage drop-in selects the kernel overlay driver with no mount program, using `mountopt = "nodev"`.
  - The engine container and the store helper no longer get the FUSE device (`--device /dev/fuse`), so the engine's hardening exceptions shrink by one device.
- **Qualification probe root:** the qualification probe's skeleton root file system in the engine image becomes owned by the engine user.
  - With kernel overlay, a nested container cannot write a root-owned lower directory. The nested probes failed with `creating /etc/mtab symlink: permission denied`, and the spike measured that the ownership change fixes them.
  - Qualification expects the engine to have no FUSE device.
- **BREAKING, image store format:**
  - The store helper writes layers in the kernel overlay format, where whiteouts are device nodes and opaque directories carry an extended attribute. A store written by an earlier Hull helper uses the fuse-overlayfs format instead, with `.wh.*` files.
  - containers/storage records the difference in `overlay/.has-mount-program`. Every earlier helper writes `true` there, and the new helper never changes an existing `true`. Hull uses this marker to refuse an old-format store; nothing converts one automatically.
  - **Setup** checks the store before it prepares a new release:
    - when no toolchain lists an image, setup deletes the old-format store and continues;
    - otherwise, setup stops before installing anything. On macOS and Windows, its guidance is to remove the dedicated Podman machine, rerun setup and accept the offered restore of the saved toolchains. On native Linux, its guidance is to remove the image toolchains with the installed release, rerun setup and add them again.
  - **`--hull-toolchain add`, `restore` and `verify`** refuse an old-format store with the same guidance. `remove` still deletes images from it.
  - **A session** whose library has an old-format store gets no engine, and the launcher warns with the same guidance.
- **Documentation:**
  - `docs/toolchains.md`, through its template, and `docs/network-contract.md` drop the FUSE device. `docs/toolchains.md` also states the engine's storage driver and the measured cost of `--userns=keep-id` for nested containers, about 1.5 s per start.
  - The upgrade note in `docs/setup.md` covers the store format change.
  - `CHANGELOG.md` records the change.
- **Out of scope:** two other findings of the same exploration go to separate changes:
  - the engine's task budget, where the engine API stopped answering at about six parallel systemd targets;
  - its CPU budget of the session limit minus two CPUs.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `session-container-engine`:
  - the engine stores nested containers on kernel overlay without a FUSE device;
  - the hardening exceptions no longer list the FUSE device;
  - a session with an old-format image store gets no engine;
  - the documentation names the storage driver and the keep-id cost.
- `toolchain-library`:
  - the store helper writes the kernel overlay format without a FUSE device;
  - the toolchain commands refuse an old-format store, except `remove`.
- `container-setup`: setup deletes an old-format store that holds no listed image, and otherwise stops before installing, with platform guidance.

## Impact

- **Engine recipe:** `launcher/engine/storage.conf` and `launcher/engine/Containerfile` change. The engine's input identity therefore changes: setup builds a new engine image, and restricted installations requalify under the existing rule.
- **Shared modules:**
  - `setup/engine.py`: the container options;
  - `setup/toolchains.py`: the store helper, the store-format check in `add`, `restore`, `verify` and `launch-env`;
  - `setup/setup.py`: the setup check;
  - `network/qualify.py`: the engine state;
  - `launcher/core.sh`, only if the warning needs a launcher path.
- **Tests:** `tests/test_engine.py`, `tests/test_qualification.py`, `tests/test_toolchains.py`, `tests/test_setup.py` and the runtime checks that `tools/select-tests.py` selects.
- **Documentation:**
  - `docs/templates/toolchains.md.tmpl`, then `docs/toolchains.md` rendered through `tools/render_docs.py`;
  - `docs/network-contract.md`, `docs/setup.md` and `CHANGELOG.md`;
  - the `docs/validation.md` record.
- **Operators:**
  - Every host with image toolchains rebuilds its image store once.
  - On machine hosts, removing the machine is the fast path, because all its content may be deleted at any time.
  - No production native Linux installation exists yet.
- **Rollback:** the earlier release's engine reads a kernel-format store correctly, as the spike measured. Its helper, however, marks the store `true` again, and the new release then refuses the store until it is rebuilt.
- **Propagation:** the shared modules and the engine recipe reach the wrappers through the next reference release and its adoption, which is a separate change.
