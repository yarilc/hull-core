# Proposal

## Why

An audit of `sandbox-container` after `sandbox-ref-44` (`support-enforcing-selinux-sessions`) and `sandbox-ref-46` (`support-selinux-egress-sessions`) found three remaining gaps on engines with SELinux in `Enforcing` mode (such as the Apple Silicon Fedora CoreOS Podman Machine and native SELinux Linux hosts):

1. **Toolchain library commands (`add` and `verify`) ignore SELinux labels.** Setup labels the default library and `launch-env --selinux` labels a library it creates, but `setup/toolchains.py add` and `verify` neither label a newly created library nor check `container_accessible()` on an existing one. With a custom `*_TOOLCHAINS_DIR`, a freshly created library, or a library reset by `restorecon -F`, `add` extracts into unlabeled storage and its confined `check()` container fails with an opaque SELinux denial (`Permission denied` / exit `126` or `139`) — affecting both file-based toolchains and image-only toolchains (which still source `/toolchains/<name>/env.sh`). In addition, `list` and `remove` call `prepare_library(..., create=True)`, which can silently create an empty unlabeled library before `add` or a session launch runs.
2. **Custom host CA bundles are not staged for confined containers or builds.** `support-selinux-egress-sessions` left host CA trust under enforcing SELinux as a non-goal: the egress proxy already copies the CA bundle into the labeled session directory, but the agent container (`launcher/core.sh`), `--container-build` (`launcher/core.sh`), and setup's guard-toolchain build (`setup/setup.py`) mount or pass the operator's host CA path directly. While system bundles typically carry `cert_t`, an operator-supplied custom CA file under `$HOME` carries `default_t` or `user_home_t` and is denied `read` by `container_t`.
3. **Nested engine configuration relies implicitly on `/sys/fs/selinux` absence.** `launcher/engine/Containerfile` replaces the base image's `containers.conf` (which disables SELinux labeling for nested Podman) with `launcher/engine/containers.conf`, which omits `label = false` under `[containers]`. Explicitly declaring `label = false` matches the engine container's `--security-opt=label=disable` exception and hardens nested container launches (including nested systemd targets) against host/runtime variations.

## What Changes

- **SELinux-aware toolchain commands (`setup/toolchains.py`):**
  - Query `podman info --format '{{.Host.Security.SELinuxEnabled}}'` in `add` and `verify` (after recipe validation and path/overlap checks, before any fetch or container execution).
  - When SELinux is enabled and `add` creates a new library directory, give the empty directory the shared container label (`container_file_t:s0`) before locking or staging; remove the empty directory if labeling fails.
  - When SELinux is enabled and an existing library is not container-accessible (`container_file_t:s0` or fixed filesystem context), stop before fetching or running containers without relabeling it, naming the library and giving setup + exact `chcon -R -t container_file_t -l s0` guidance (matching the launcher's Linux, macOS, and Windows hints).
  - Prevent `list`, `remove`, and `verify` from creating a missing library directory as a side effect.
- **Staged host CA bundle for sessions and builds (`launcher/core.sh` and `setup/setup.py`):**
  - When host CA trust is enabled, stage a private `0400` byte copy of the selected CA bundle inside the launch's session directory (which is already labeled `container_file_t:s0` on SELinux engines) and mount that staged copy read-only into the agent container (and into the session container engine when active). Keep the operator's original CA file untouched and unlabeled; pass the original host path to `network/session.py` / `control.py` so `trusted_path()` and qualification identity checks stay unchanged.
  - For image builds with `--secret id=build-ca` in `launcher/core.sh` (`--container-build` and on-demand builds) and `setup/setup.py` (`build_image` for `network/guard-build.Containerfile`), stage a private `0400` copy in a temporary directory (labeled `container_file_t:s0` when SELinux is enabled), pass the staged file as `src=`, and remove the stage directory after the build (including on failure or signal).
- **Explicit nested container label setting (`launcher/engine/containers.conf`):**
  - Add `label = false` under `[containers]` in `launcher/engine/containers.conf` and enforce it in `tests/test_engine.py`.
- **Tests and documentation:**
  - Add synthetic unit tests in `tests/test_toolchains.py`, `tests/test_launcher.py`, `tests/test_setup.py`, and `tests/test_engine.py`.
  - Update `README.md`, `docs/launcher-contract.md`, `docs/setup.md`, and `docs/validation.md` (and `docs/network-contract.md` reference row on closure).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `toolchain-library`: require `add` and `verify` to label newly created libraries and refuse existing unlabeled libraries on SELinux engines, and prevent read-only/removal commands from creating a missing library.
- `host-ca-trust`: stage a private read-only copy of the selected host CA bundle for session containers and `build-ca` build secrets without modifying or relabeling the host file.
- `container-isolation`: extend launch inputs on SELinux hosts to cover staged host CA copies in session directories and temporary build stages.
- `session-container-engine`: declare `label = false` explicitly in the engine image's `containers.conf` to match its disabled SELinux labeling exception.

## Impact

Affected areas:

- **Toolchain library:** `setup/toolchains.py`.
- **Launcher:** `launcher/core.sh` (session CA staging, `build-ca` staging, and engine SELinux query for `build_only` with host CA).
- **Setup:** `setup/setup.py` (`build_image` `build-ca` staging with SELinux state passed from `prepare_artifacts`).
- **Session container engine:** `launcher/engine/containers.conf` (updates `engine_sources_sha256`, triggering an engine image rebuild on the next `--container-setup`).
- **Tests:** `tests/test_toolchains.py`, `tests/test_launcher.py`, `tests/test_setup.py`, and `tests/test_engine.py`.
- **Documentation:** `README.md`, `docs/launcher-contract.md`, `docs/setup.md`, `docs/validation.md`, and `docs/network-contract.md`.

All modified code and engine inputs are shared across wrappers and will be adopted by the five sibling wrappers via `tools/propagate.py`. Unchanged: operator workspace policy (workspaces are never relabeled), `network/control.py` host CA path trust validation, proxy `config/ca.pem` snapshotting, and the guard/relay binaries.
