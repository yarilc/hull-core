# Design

## Context

See `proposal.md` for motivation. This change completes the SELinux `Enforcing` support introduced in `sandbox-ref-44` (`support-enforcing-selinux-sessions`) and `sandbox-ref-46` (`support-selinux-egress-sessions`) across the three remaining host-to-container paths:

1. **`setup/toolchains.py` (`add`, `verify`, `list`, `remove`)**:
   - `setup/setup.py` labels the default toolchain library during `--container-setup`, and `launcher/core.sh` passes `--selinux` to `toolchains.py launch-env` when starting a session.
   - However, `add()` and `verify()` currently call `prepare_library(library, ...)` directly without querying `SELinuxEnabled`, labeling a newly created directory, or checking `container_accessible(library)` on an existing one.
   - Both file-based toolchains and image-only toolchains run `check()` inside a confined `container_t` runtime container that bind-mounts `<root>:/toolchains/<name>:ro,nosuid,nodev` and executes `. /toolchains/<name>/env.sh && exec "$@"`. An unlabeled library therefore fails every toolchain kind during `add` or `verify`.
   - `listing()` and `remove()` also call `prepare_library(..., create=True)`, which can create an empty unlabeled directory before `add` or a launch runs.
2. **Host CA bundle (`launcher/core.sh` and `setup/setup.py`)**:
   - `network/control.py snapshot` already copies the operator's CA bundle into `<session_dir>/config/ca.pem` (`0400`) inside the labeled session directory for the egress proxy.
   - The agent container (`launcher/core.sh:1305`), the session container engine (`launcher/core.sh:1181`), `--container-build` (`launcher/core.sh:904`), and setup's guard-toolchain build (`setup/setup.py:548`) currently pass or mount the operator's host CA path directly. A custom CA file under `$HOME` (`default_t` on Fedora CoreOS, `user_home_t` on Rocky/Fedora) is denied `read` by confined `container_t` sessions and builds.
3. **Session container engine (`launcher/engine/containers.conf`)**:
   - `setup/engine.py` starts the session engine with `--security-opt=label=disable` (`spc_t`), and `launcher/engine/Containerfile` replaces the base image's `/etc/containers/containers.conf` with `launcher/engine/containers.conf`.
   - The replacement currently omits `label = false` under `[containers]`, relying implicitly on `/sys/fs/selinux` not being mounted writable inside the engine container.

## Goals / Non-Goals

**Goals:**

- Make `--container-toolchain add` and `verify` follow the exact same SELinux labeling contract as launches (`sandbox-ref-44`): label only newly created libraries while empty, never relabel pre-existing directories, and refuse existing unlabeled libraries before any fetch or container operation with actionable setup/`chcon` guidance.
- Stop read-only and removal toolchain subcommands (`list`, `remove`, `verify`) from creating an empty library directory as a side effect.
- Make custom host CA bundles (`TRUST_HOST_CA=1`, `CA_BUNDLE=<path>`) work reliably in confined sessions and image builds on enforcing SELinux hosts without modifying or relabeling the operator's file.
- Explicitly declare `label = false` in `launcher/engine/containers.conf` and verify it in `tests/test_engine.py`.
- Preserve one uniform staging path across SELinux and non-SELinux engines so synthetic unit tests on SELinux-disabled environments exercise the exact same staging mechanics.

**Non-Goals:**

- Automatically relabeling pre-existing toolchain libraries or operator workspaces.
- Staging the CA bundle inside `setup/toolchains.py:store_command` (that helper runs with `--security-opt label=disable` and already reads any host CA file).
- Changes to standalone toolchain repositories (such as `al2023-systemd-toolchain/build.sh` or `aarch64` kit variants); those belong to their own repositories after this change.
- Weakening host CA path validation in `network/control.py` (`trusted_path`) or `setup/setup.py`.

## Decisions

1. **SELinux helper and non-creating library checks in `setup/toolchains.py`.**
   - Extend `prepare_library(path, avoid, *, create=True)` so `listing()`, `remove()`, and `verify()` pass `create=False`. When `create=False` and `not os.path.lexists(path)`:
     - Path/overlap/ancestor checks still run (`trusted(path, missing=True)` via `private(path, create=False)`).
     - `listing()` treats `installed` as empty and prints the library header plus catalog entries with zero engine calls.
     - `remove()` raises `toolchain is not installed: <name>`.
     - `verify()` raises `toolchain is not installed: <name>` if a name was given, or returns cleanly (nothing installed) if no name was given.
   - Add `selinux_enabled()` in `setup/toolchains.py` querying `podman info --format '{{.Host.Security.SELinuxEnabled}}'` (bounded with `timeout=10`), accepting only exact `'true\n'` or `'false\n'` and raising `SetupError('The Podman engine reported an unverifiable SELinux state.')` otherwise.
   - Add `ensure_selinux_library(library, created, env)`:
     - Called in `add()` right after `resolve_recipe()` and `prepare_library(..., create=True)` (so invalid recipes and unsafe locations still fail before any Podman query, matching existing tests).
     - Called in `verify()` when the library exists, before entering the lock / checking toolchains.
     - Queries `selinux_enabled()`; when `False`, returns immediately without touching labels.
     - When `True` and `created` and not `container_accessible(library)`: calls `label_for_containers(library)`; if `chcon` fails, removes the empty newly created directory (`rmdir`) before re-raising `SetupError`.
     - When `True` and not `created` and not `container_accessible(library)`: raises `SetupError` naming the library path and giving platform-aware setup + `chcon -R -t container_file_t -l s0 -- <quoted path>` guidance (Windows entry -> `<name>.ps1 --container-setup`; macOS entry via `WRAPPER_MACOS_INSTALLATION` -> `<wrapper> --container-setup from its checkout on the Mac` and `label it inside the machine (podman machine ssh) with`; Linux -> `run --container-setup, or label it with`).
   - *Alternatives considered:*
     - Passing `--selinux` from `launcher/core.sh` to `--container-toolchain` was rejected because `core_arguments()` dispatches `--container-toolchain` early before `core_engine()` runs, and operators/tests also invoke `setup/toolchains.py` directly.
     - Automatically relabeling an existing library in `add` was rejected because `support-enforcing-selinux-sessions` establishes that persistent relabeling of existing directories happens only in setup with operator consent.

2. **Stage the host CA bundle into `$session_dir/ca-bundle.pem` for every session with `trust_host_ca=1`.**
   - In `launcher/core.sh:core_create_start()`, immediately after `$session_dir` is created (`0700`) and labeled (`label_new_directory "$session_dir"` when `selinux_enabled=1`), stage the selected `$ca_bundle` into `$session_dir/ca-bundle.pem` using `(umask 077; cat -- "$ca_bundle" >"$staged_ca_bundle" && chmod 0400 -- "$staged_ca_bundle")`.
   - Using shell redirection with `cat` creates a brand-new inode inside `$session_dir` so it always inherits `$session_dir`'s `container_file_t:s0` context (unlike `cp -p`, which could copy `default_t`) and works transparently when `$ca_bundle` is a symlink or on another filesystem.
   - Mount `$staged_ca_bundle:$AGENT_HOME/ca/bundle.pem:ro` into the agent container (no `:Z` needed because `$session_dir` has the shared `container_file_t:s0` label, so both the agent container and the session container engine can read the same staged file).
   - Pass `--ca-bundle "$staged_ca_bundle"` to `setup/engine.py options` in `core_engine_start()` instead of the raw host path so the session container engine sees the exact same immutable per-session snapshot.
   - Keep passing the original host path `$ca_bundle` to `network_inputs` (`network/session.py prepare` and `start`) so `network/control.py:trusted_path()` validates the operator's host file location, `control.py snapshot` copies it into `config/ca.pem`, and `qualification_records.py` hashes the host file as before.
   - `shutdown()` already removes `$session_dir` (`rm -rf -- "$session_dir"`) in every network mode (including `unrestricted` and qualification probes).
   - *Alternatives considered:*
     - Mounting `$ca_bundle` with `:ro,Z` or `:ro,z` was rejected because it would relabel the operator's host file (and could fail on read-only `/etc` system bundles or break concurrent consumers).
     - Staging into `$release_stage` was rejected because unrestricted sessions have no `$release_stage`, whereas every session has `$session_dir`, which is already labeled `container_file_t:s0` on SELinux engines.

3. **Stage `build-ca` into a private labeled temporary directory for image builds (`launcher/core.sh` and `setup/setup.py`).**
   - In `launcher/core.sh`:
     - Extract `core_selinux_state()` so `core_engine_session()` calls it for sessions and `core_build_image()` calls it when `((build_only)) && [[ -n "$ca_bundle" ]]` (leaving `build_only` without host CA free of extra engine queries).
     - In `core_build_image()`, when `[[ -n "$ca_bundle" ]]`, create a private temporary directory `build_ca_stage=$(umask 077; mktemp -d)`, label it with `label_new_directory "$build_ca_stage"` when `((selinux_enabled))`, write `$build_ca_stage/build-ca.pem` (`0400` via `cat >`), and pass `--secret "id=build-ca,src=$build_ca_stage/build-ca.pem"` to `podman build`.
     - Remove `$build_ca_stage` immediately after `podman build` completes and in cleanup traps (`shutdown()` for session builds, and an `EXIT`/`INT`/`TERM`/`HUP` cleanup path for `build_only=1`) so a failed or interrupted build never leaves a temporary directory behind.
     - Note: in `core_build_image()`, if `label_new_directory` fails, remove `$build_ca_stage` before exiting non-zero and before calling `podman build`.
   - In `setup/setup.py`:
     - Add keyword-only `selinux=False` to `prepare_artifacts(..., selinux=False)` and `build_image(..., selinux=False)` (defaulting to `False` for full backwards compatibility with existing unit test call sites; `main()` passes `selinux=selinux`).
     - Inside `build_image()`, when `ca_bundle` is non-empty, wrap `podman build` in `with tempfile.TemporaryDirectory(prefix='.' + PROFILE.name + '-ca-') as stage:`: if `selinux and not container_accessible(stage)`, call `label_for_containers(stage)`; write `Path(stage) / 'build-ca.pem'` with bytes of `ca_bundle` and `chmod(0o400)`; pass `--secret id=build-ca,src=<staged>`. `TemporaryDirectory` guarantees cleanup on success, failure, and signals/exceptions.
   - *Alternatives considered:*
     - Staging only when `selinux_enabled=1` was rejected because keeping one staging path for all engines matches `support-enforcing-selinux-sessions` D1 and ensures staging/cleanup bugs are caught on SELinux-disabled test hosts.

4. **Explicit `label = false` in `launcher/engine/containers.conf`.**
   - Add `label = false` under `[containers]` in `launcher/engine/containers.conf` and require `settings.get('label') == 'false'` in `tests/test_engine.py:configuration_violations()`.
   - Because `launcher/engine/containers.conf` is in `setup/engine.py:INPUTS`, `engine_sources_sha256` changes automatically and the next `--container-setup` rebuilds the engine image cleanly.

## Risks / Trade-offs

- [Changing `launcher/core.sh` and `tests/test_launcher.py` from direct `{ca}` mounts to staged `<session_dir>/ca-bundle.pem` and `<build_ca_stage>/build-ca.pem`] → Existing tests (`test_ca_mount_and_security_policy`, `test_runtime_build_receives_host_ca_only_when_trusted`) check the literal mount/secret source; update them to inspect the staged copy's content, `0400` mode, absence of host path in `--volume`/`--secret`, and cleanup after exit.
- [`TMPDIR` mounted on a filesystem that rejects `chcon` during `--container-build` with host CA] → `label_new_directory` already accepts fixed-context filesystems (`context=`); otherwise `chcon` fails cleanly before `podman build`, cleans up the empty stage directory, and prints `chcon`'s error (same trade-off as `support-selinux-egress-sessions`).
- [Updating `launcher/engine/containers.conf` invalidates `engine_sources_sha256`] → Expected and desired: `--container-setup` rebuilds the local engine image offline from the already-pinned base with no network fetch needed when the base is cached.
- [Enforcing SELinux and real nested `systemd` cannot be observed in the WSL2 working session] → Synthetic unit tests with stubbed `stat`/`findmnt`/`chcon` and fake Podman verify every branch here; real Apple Silicon Fedora CoreOS `Enforcing` validation (including custom CA bundle, custom `TOOLCHAINS_DIR`, and nested `systemd`) is recorded under follow-up after closure.

## Migration Plan

No breaking configuration changes. Existing installations continue working; rerunning `--container-setup` activates the updated launcher, toolchain helper, and rebuilt engine image with `label = false`. After closure as the next reference tag, the five sibling wrappers adopt the shared changes via `tools/propagate.py`.
