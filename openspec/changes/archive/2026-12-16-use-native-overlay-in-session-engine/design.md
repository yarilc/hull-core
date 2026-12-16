# Design

## Context

See `proposal.md` for the motivation. The current state is as follows.

- **Engine image** (`launcher/engine/Containerfile`):
  - It starts from `quay.io/podman/stable:v6.2.0-immutable`.
  - The base's `/etc/containers/storage.conf` sets `mount_program = "/usr/bin/fuse-overlayfs"`, `mountopt = "nodev,fsync=0"` and `additionalimagestores = ["/var/lib/shared"]`.
  - Hull adds only the drop-in `launcher/engine/storage.conf`, installed as `/etc/containers/storage.rootless.conf.d/30-hull-engine.conf`, which sets `rootless_storage_path = "/var/lib/hull-engine/storage"`.
- **Engine container** (`container_options()` in `setup/engine.py`):
  - It runs with `--userns=keep-id:uid=1000,gid=1000` and `--device=/dev/fuse`.
  - Its session storage is an anonymous volume at `/var/lib/hull-engine`.
  - It mounts the library's `.images/storage` read-only at `/var/lib/shared`.
- **Store helper** (`store_command()` in `setup/toolchains.py`): it runs the same image as `podman` with `--device /dev/fuse` and the store at `/var/lib/hull-engine`. All wrappers on a host share the library and its store.
- **Qualification** (`network/qualify.py`):
  - It runs two nested probes with `--rootfs /opt/hull-engine/probe-rootfs:O`. The image creates that skeleton as root.
  - Its `ENGINE_STATE` expects `fuse=c`.
- **Store format:** containers/storage writes `overlay/.has-mount-program` in each graph root. Hull's library store holds `true`. Its owner is the host user, because keep-id maps the engine user to the caller. This was measured in this session on the mounted `/toolchains/.images` (owner uid 501, content `true`), so the host reads it without `podman unshare`.

### Spikes

Both spikes ran on 2026-12-16 on the macOS host, in the Podman Machine `hull`:
- **Machine:** Fedora kernel 7.2.11, aarch64, 4 vCPU, 7903 MiB, Podman 6.2.1 and cgroup v2 with systemd.
- **How they ran:** as user `core` in `podman machine ssh hull`, with `python3 -I <script>`. The scripts lived under `.scratch/engine-native-overlay/`.
- **Engines compared:**
  - **old:** the running session engine's image, `localhost/hull-amber-engine:setup-94ef879d…`, on the library store, with FUSE;
  - **new:** that image rebuilt with the drop-in of D1, without `/dev/fuse`, on a kernel-format copy of the library images.
- **Shared conditions:**
  - both engines got the session budgets (`--cpus=2 --memory=4g --pids-limit=921`) and the systemd cgroup manager;
  - the work directory was on the machine's xfs;
  - the library store was mounted read-only only;
  - each run removed its containers, images and work directory, and reported `cleanup: nothing left`.

- **S1. Does kernel overlay work, and how much faster is it?** (`spike.py`)
  - **Configuration:** the drop-in alone gave `driver=overlay`, `mount_program=none`, `mountopt='nodev'`, `native_diff=true` and kept `/var/lib/shared` as an additional store. A `sed` of the base file was not needed.
  - **Store copy:**
    - Command: the old image ran `podman save <id>` on the library store, piped into `podman load` of a helper of the new image without `/dev/fuse`.
    - Result: the 4 library images were copied with their IDs kept: powershell, docgen, al2023-systemd and rockylinux.
    - The copy holds 71 whiteouts as `0/0` character devices, 10 `user.overlay.opaque` directories and no `.wh.` file. The library store holds 71 `.wh.` files and 10 `.wh..wh..opq` markers.
  - **Correctness:**
    - Each image listed the same file hashes in both engines.
    - `al2023-systemd` booted to `running` in 400 ms on new against 873 ms on old. `rockylinux` booted in 323 ms against 614 ms. The journal worked on both.
    - The store stayed read-only.
    - The new engine had no `/dev/fuse` and a delegated cgroup.
  - **File benchmark**, in one container on a warm cache, old → new:

    | Operation | Old | New |
    |---|---|---|
    | `du` of `/usr` | 364 ms | 10 ms |
    | walk of `/usr` | 148 ms | 20 ms |
    | read all of `/usr` | 1080 ms | 73 ms |
    | `cp -a` of the Python stdlib | 1382 ms | 45 ms |
    | `compileall` | 831 ms | 414 ms |
    | `rm -rf` of the copy | 268 ms | 17 ms |

  - **Parallel benchmark:** N `al2023-systemd` targets, each booting, reading its tree, writing files and running `podman exec` tasks, old → new:

    | Targets | Wall time | Engine CPU |
    |---|---|---|
    | 1 | 6.7 s → 3.2 s | 3.1 s → 1.8 s |
    | 2 | 8.3 s → 3.0 s | 7.3 s → 3.4 s |
    | 4 | 8.9 s → 4.0 s | 17.3 s → 7.3 s |

    Per target, reads dropped from 2.8–3.7 s to 0.36–0.82 s, writes from 1.4–1.9 s to 0.1–0.2 s, and boots from 0.6–1.4 s to 0.37–0.52 s. The `exec`-bound steps stayed alike, at 1.6–2.8 s against 1.9–2.5 s.
  - **Compatibility:**
    - The old engine on the kernel-format copy listed the same hashes and booted systemd.
    - The old helper opened the copy with status 0.
    - The new helper listed an old-format store and removed an image from it with status 0. containers/storage itself refuses neither combination.
  - **Failures:**
    - The nested qualification probe failed on new with `creating /etc/mtab symlink: permission denied`; S2 answers it.
    - The build test stopped on an `rmi` status that the script did not expect; S2 answers it.
    - A marker check tested only whether the file exists; S2 replaced it.
- **S2. The open points of S1.** (`spike2.py`, which copied only `al2023-systemd` and `docgen`)
  - **Qualification probes:**
    - Command: `NESTED_PROBE` and `NESTED_CGROUP_PROBE`, taken from `network/qualify.py`, with the same `podman run` arguments, on three engines:
      - old;
      - new;
      - new rebuilt with `RUN chown -R -h podman:podman /opt/hull-engine/probe-rootfs`.
    - Result:
      - both probes passed on old;
      - both failed on new with `creating /etc/mtab symlink: permission denied`;
      - both passed on the rebuilt engine, with the same output as old: `procs=4`, no routes, closed TCP, and every limit file `denied`.
  - **Image operations:**
    - Command: `podman build` with a `RUN` step from `al2023-systemd`, then `save`, `rmi`, `load` and `run`. Then a `load` into the store through the helper while the engine ran.
    - Result: everything passed on both engines. The image added to the running engine's store was listed after 0.1 s and ran.
    - On new, `rmi` removed the built image but returned 125: `cannot remove read-only image "d6847143…"`. The spike copied images by ID without naming them, so the parent had no name, and Podman then also tries to remove the parent. Setup names every copied image (`copy_local()` tags it after `load`), so the library images keep their names.
  - **Marker content** at each step:

    | Store and step | `.has-mount-program` |
    |---|---|
    | kernel-format store, after the new helper | `false` |
    | the same store, after the old helper listed it (status 0) | `true` |
    | old-format store, after the old helper | `true` |
    | the same store, after the new helper listed it (status 0) | `true` |
    | the same store, after the new helper removed an image (status 0) | `true` |
    | empty store, after the new helper | `false` |

  - **Cost of `--userns=keep-id`:**

    | Image | Engine | keep-id, first run | keep-id, second run | Default user namespace |
    |---|---|---|---|---|
    | `al2023-systemd` | old | 88 ms | 77 ms | 75 ms |
    | `al2023-systemd` | new | 1513 ms | 1346 ms | 56 ms |
    | `docgen` | old | 90 ms | 79 ms | 69 ms |
    | `docgen` | new | 1601 ms | 1747 ms | 60 ms |

    The cost does not grow with image size. S1 found no growth of the session storage either.

## Goals / Non-Goals

**Goals:**
- Nested containers and builds run on kernel overlay in every session engine, with no FUSE device anywhere in the engine or the helper.
- No session engine ever reads a store in the fuse-overlayfs format.
- Upgrading costs one store rebuild, with guidance at each entry point.

**Non-Goals:**
- Converting an old store in place, or rebuilding it automatically.
- Changing the engine's task or CPU budgets. The exploration measured both; separate changes will address them.
- Removing fuse-overlayfs from the engine image. Without the device it cannot run.
- Speeding up `--userns=keep-id` nested containers.

## Decisions

### D1. Kernel overlay through the existing storage drop-in

`launcher/engine/storage.conf` gains:

```toml
[storage.options.overlay]
mount_program = ""
mountopt = "nodev"
```

S1 measured that this drop-in alone yields the overlay driver with no mount program and native diffs, and keeps the additional store. `mountopt` replaces the base's `nodev,fsync=0`, because `fsync=0` is an option of fuse-overlayfs.

*Alternative:* edit the base `storage.conf` in the Containerfile. That depends on the base file's text and gains nothing.

### D2. No FUSE device

`container_options()` and `store_command()` drop `/dev/fuse`. The hardening exceptions and their documentation then name only the TUN device.

The qualification's `ENGINE_STATE` reports `fuse=absent` or `fuse=present` instead of the device type, and the gate expects `fuse=absent`. That keeps a check that the device is gone. Removing the field would only stop checking it.

### D3. A probe root owned by the engine user

The Containerfile creates `/opt/hull-engine/probe-rootfs` as before, then runs `chown -R -h podman:podman` on it. The `-h` flag keeps the four `usr/...` links pointing where they did.

S2 measured that the two probes then pass unchanged. The likely cause is that kernel overlay checks the permissions of the lower directory, and in the nested user namespace the root-owned skeleton belongs to an unmapped ID, while fuse-overlayfs did not enforce this. The spikes did not establish the cause, only the fix.

*Alternatives:*
- Change the probes, for example by dropping `:O` or adding a user namespace option. That changes what qualification measures.
- Add a tmpfs over `/etc`. That changes the probe root's shape.

### D4. The marker content is the format test

A store is old-format when `<library>/.images/storage/overlay/.has-mount-program` reads `true`, ignoring surrounding whitespace.

- **Missing store or missing file:** not old-format.
- **Any other content:** not old-format.
- **Unreadable file, a symlink, or larger than 64 bytes:** treated as old-format, so the check fails closed. The message names the file.

The file is read as the host user with `O_NOFOLLOW`. One helper in `setup/toolchains.py`, `store_format_old(library)`, serves setup, the toolchain commands and `launch-env`.

S2 shows why the marker is reliable:
- every earlier helper writes `true` each time it opens the store;
- the new helper writes `false` on a new store and never changes an existing `true`.

So `true` means "an earlier Hull's helper has opened this store". That covers both stores written before the upgrade and stores that a wrapper of an earlier release touches afterwards.

*Alternatives:*
- **Scan the layers for `.wh.` files:** slow on large stores, and an earlier helper could add such a layer after the scan.
- **A Hull-owned stamp file:** earlier helpers would not update it when they write fuse-format layers.

### D5. Setup acts before it prepares anything

`setup.py` checks the store once the library path is known and before the review prompt. It handles three cases.

- **Old-format, with an installed toolchain that lists an image:** setup raises `SetupError` before any candidate exists. The message names the toolchains and gives the guidance below.
- **Old-format, with no listed image:** setup adds "Delete the old-format image store `<path>`" to the reviewed mutations. After consent, inside the installation lock, it takes the library lock and checks again for listed images and for running engines (`running_engines()`). If an engine runs, setup stops and names its sessions. Otherwise it deletes the store with `podman unshare rm -rf`, because the layers belong to subordinate IDs, and records the deletion in its changes.
- **Store absent or kernel format:** setup does nothing.

The guidance depends on the platform:
- **macOS and Windows** (`WRAPPER_MACOS_INSTALLATION` or `windows_entry()`): close the sessions, run `podman machine stop` and `podman machine rm` for the dedicated machine (`hull` unless the operator chose another name), and rerun setup. Setup recreates the machine, and its existing restore offer then re-adds the saved toolchains into a kernel-format store. The guest cannot know a custom machine name, so the message gives the default and says so.
- **Native Linux:**
  - list the image toolchains;
  - remove them with `--hull-toolchain remove`, which still runs the installed release and its helper;
  - rerun setup, which then deletes the empty store;
  - add them again.

Removing the machine is the fast path on machine hosts, because everything in the machine may be deleted at any time and the host keeps the recipes. On those hosts, `remove` also deletes the saved recipe, so the native Linux path would lose the restore.

*Alternative:* activate the release and leave the toolchains to the operator. That leaves sessions without an engine until the operator acts, so setup stops instead.

### D6. Toolchain commands guard only what uses the store

The check of D4 runs in three places:
- in `_install_recipe()`, before fetching, when the recipe lists images. That covers `add` and `restore`, and `restore` keeps going with independent recipes, as it does for its other failures;
- in `verify`, before `check_engine()`, for a toolchain that lists images;
- in `launch_env()`, which leaves out the `store` line when the store is old-format and adds a warning with the guidance. The launcher already prints `launch-env` warnings, so `launcher/core.sh` does not change.

`remove` needs no guard. Deleting layers does not depend on their format: S1 and S2 removed an image from an old-format store with status 0, and the marker stayed `true`.

### D7. Documentation

- **`docs/templates/toolchains.md.tmpl`**, rendered with `python3 -I tools/render_docs.py`:
  - the hardening exceptions drop FUSE;
  - the container-tests section states the storage driver and the keep-id cost.
- **`docs/network-contract.md`:** its list of engine exceptions drops FUSE.
- **`docs/setup.md`:** the upgrade note adds the one-time store rebuild with the two platform paths of D5.
- **`CHANGELOG.md`:** an `[Unreleased]` entry marks the store rebuild as breaking.

### D8. Validation in the session

- **Which checks:** the change runs what `python3 -I tools/select-tests.py` prints for its files, and the record keeps that output with its `map sha256`.
- **Unit tests:** `test_engine`, `test_toolchains`, `test_setup` and `test_qualification` cover:
  - the options without FUSE;
  - the drop-in;
  - the Containerfile `chown`;
  - the marker cases of D4;
  - the setup branches of D5;
  - the command guards and the `launch-env` warning of D6.
- **Runtime checks** run in Haiku subagents in parallel, each with a prepared script and its own log under `.scratch/use-native-overlay-in-session-engine/`.
  - They start the new engine inside the session's current engine, which still uses fuse-overlayfs. The probe root's lower directory is then on a FUSE mount, which the spikes did not cover.
  - A failure caused by that nesting is recorded as unavailable, with its reason.
- **Unavailable in the session:** the macOS upgrade end to end, a Windows WSL machine and a native Linux host are host operations. They are recorded in `docs/validation.md` as unavailable and listed as follow-up.

## Risks / Trade-offs

- **`--userns=keep-id` nested containers start about 1.5 s slower** (S2). → Nested containers that do not ask for keep-id get the default user namespace, which is unaffected. The cost is documented (D7). The mechanism was not investigated.
- **A wrapper on an earlier release, sharing the library, writes the store again.** For example, its `add` marks the store `true`, and the new release then refuses image toolchains and gives sessions no engine. → Each refusal and the warning carry the rebuild guidance. The family adopts a reference release in all wrappers together.
- **Rollback marks the store old-format.** → The earlier engine reads a kernel-format store correctly (S1). Moving forward again needs one more rebuild, which `docs/setup.md` states.
- **A host whose engine volumes are on a file system that kernel overlay cannot use as an upper layer**, such as an NFS home. → Rootless Podman on such a home is already unsupported, and the engine's start error names the mount. No check is added, by the decision recorded in the proposal.
- **In-session runtime checks nest one level deeper than production.** → See D8. The spikes measured the production layout directly.

## Migration Plan

1. Implement in `hull-core` on a branch and validate (D8). The next reference release carries the change to the wrappers, through a separate adoption change.
2. **macOS or Windows operator:** run setup, which stops with the guidance. Remove the machine, rerun setup and accept the restore.
3. **Native Linux operator:** run setup, which stops with the guidance. Remove the image toolchains, rerun setup and add them again. An operator who followed the existing upgrade note, removing every toolchain before upgrading, meets only the automatic deletion of the empty store.
4. **Rollback:** select the previous release, as `docs/setup.md` describes. Its engine reads the kernel-format store. Its first helper use marks the store `true`, and returning to this release then needs the rebuild again.

## Open Questions

- Would the current engine also return 125 from `rmi` of an image built from an unnamed library parent? The library stores `docker.io/rockylinux/rockylinux` without a name, because it was pulled by digest. S2's status 125 came from unnamed copies on the new engine, and the old engine was measured only with named parents. The behavior belongs to Podman's image removal rather than to the storage driver, so it does not change this design.
