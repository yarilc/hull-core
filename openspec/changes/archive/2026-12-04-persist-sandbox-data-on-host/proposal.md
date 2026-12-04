# Proposal

## Why

On macOS and Windows hosts that run containers inside a Podman Machine, wrapper session data, credentials, shared tool settings, dependency mirror profiles, toolchain recipes, and non-secret setup preferences currently live inside the Podman Machine's guest disk. Even though Change 1 (`manage-dedicated-podman-machine`) moved machine configuration into `${HOME}/.config/sandboxes/machine.json` and automated provisioning of the dedicated `sandboxes` machine, recreating or losing that machine still wipes all user state, mirror profiles, and toolchain definitions, forcing manual reconfiguration from scratch.

## What Changes

- Store persistent user-owned sandbox data on the host under `${HOME}/.config/sandboxes/` (macOS `~/.config/sandboxes/`, Windows `%USERPROFILE%\.config\sandboxes\`) when running through the macOS or Windows Podman Machine entries, while keeping native Linux defaults unchanged:
  - Per-wrapper shared configuration/credentials/history: `${HOME}/.config/sandboxes/<wrapper>/config/`
  - Per-wrapper isolated application home: `${HOME}/.config/sandboxes/<wrapper>/state/`
  - Per-wrapper portable non-secret setup preferences: `${HOME}/.config/sandboxes/<wrapper>/preferences.json`
  - Cross-wrapper shared directories declared by the profile (such as `.config/openspec`): `${HOME}/.config/sandboxes/shared/<relative>`
  - Cross-wrapper dependency mirror profile library: `${HOME}/.config/sandboxes/shared/mirrors/`
  - Cross-wrapper saved toolchain recipe snapshots: `${HOME}/.config/sandboxes/shared/toolchains/<name>.json`
- Keep guest-executed binaries and engine-internal state on native Linux guest storage inside the Podman Machine (`~/.local/lib/<wrapper>`, `~/.local/bin/<wrapper>`, egress runtime directories, container images, and extracted toolchain binaries plus the toolchain OCI image store under `~/.local/share/sandbox-toolchains`).
- Enforce host-side privacy across both host filesystem models without weakening native Linux or macOS POSIX guarantees:
  - On macOS (`virtiofs`), preserve strict POSIX `0700`/`0600` caller-owned checks while admitting host-backed state under the verified `~/.config/sandboxes/` share.
  - On Windows (`drvfs`), enforce strict user-only Windows NTFS ACLs and non-reparse-point safety on `%USERPROFILE%\.config\sandboxes` from the Windows host before launch/setup, pass a reserved host-verified marker into WSL, and admit `drvfs` state/mirror/recipe paths only under that host-verified root on a confirmed `drvfs`/`9p` mount while keeping all other paths strictly POSIX `0700` fail-closed.
- Refine writable-mount isolation inside `${HOME}/.config/sandboxes/` so workspaces still never overlap the sandbox root at all, while a wrapper's writable state mounts (`<wrapper>/config`, `<wrapper>/state`, `shared/<shared_dir>`) are strictly isolated from `machine.json`, `preferences.json`, `shared/mirrors/`, `shared/toolchains/`, and any other wrapper's subtree.
- Add host-persisted toolchain recipe snapshots and explicit recovery:
  - Automatically save/remove normalized validated recipe JSONs under `${HOME}/.config/sandboxes/shared/toolchains/` on `--container-toolchain add` and `remove`.
  - Add `--container-toolchain restore [<name>]` to rebuild missing toolchains in dependency order from saved recipes through the existing verified `add` pipeline.
  - After `--container-setup` or `--container-advanced-setup` activates a release, detect saved host recipes missing from the guest library and offer interactively to restore them without blocking or rolling back the activated sandbox.
- Seed fresh-machine setup defaults from `${HOME}/.config/sandboxes/<wrapper>/preferences.json` (without auto-migrating or silently copying guest-local credentials) and update documentation and tests across macOS, Windows, and shared setup/mirror/toolchain flows.

## Capabilities

### New Capabilities

### Modified Capabilities
- `persistent-state`: Default Podman Machine entries to host-backed `<host_root>/<wrapper>/config`, `<host_root>/<wrapper>/state`, and `<host_root>/shared/<shared_dir>` (including read-only state mode), and admit host-NTFS-ACL-verified `drvfs` state paths strictly under the verified Windows sandbox root while preserving strict POSIX `0700` checks elsewhere.
- `dependency-mirror`: Store operator mirror profiles under `${HOME}/.config/sandboxes/shared/mirrors/` when running through macOS/Windows Podman Machine entries so profiles survive machine recreation, with host-verified `drvfs` admission on Windows and reliable guest-local locking on host shares.
- `toolchain-library`: Persist normalized recipe JSON snapshots under `${HOME}/.config/sandboxes/shared/toolchains/` on `add`/`remove`, add `--container-toolchain restore [<name>]` with topological dependency ordering, and update Windows/macOS documentation to distinguish native guest extracted binaries/images from host-persisted recipes.
- `container-setup`: Default macOS/Windows setup state paths into `${HOME}/.config/sandboxes/`, persist and reload portable non-secret `<wrapper>/preferences.json` for fresh-machine recovery, refine overlap protection inside the sandbox config root, and offer an interactive post-setup prompt to restore missing saved toolchains.
- `macos-launcher`: Forward and verify `~/.config/sandboxes` as the host sandbox data root on `virtiofs` shares, allow host-backed wrapper state/shared mounts under that root while keeping releases, runtime, and extracted toolchains on native guest storage and keeping workspaces and control/sibling paths isolated, and document host persistence and machine recovery.
- `windows-launcher`: Verify/enforce user-only Windows NTFS ACLs and non-reparse-point safety on `%USERPROFILE%\.config\sandboxes` before setup and launch, forward the host-verified root into WSL for both setup and ordinary launches, preserve workspace and sibling/control isolation, and document host persistence and recovery on Windows.

## Impact

- **Prerequisite**: Builds on the archived `manage-dedicated-podman-machine` change (Change 1), which established `${HOME}/.config/sandboxes/machine.json` and dedicated `sandboxes` machine lifecycle management.
- **Affected code**:
  - Shared core & setup: `setup/common.py`, `setup/setup.py`, `setup/launch.py`, `setup/mirrors.py`, `setup/toolchains.py`, `launcher/core.sh`
  - macOS launcher: `launcher/macos/entry.py`, `launcher/macos/guest.py`, `launcher/macos/machine.py`
  - Windows launcher: `launcher/windows/machine.ps1`, `launcher/windows/core.ps1`, `launcher/windows/bootstrap.sh`, `launcher/windows/enter.sh`
- **Affected docs & templates**: `docs/templates/README.md.tmpl`, `docs/templates/macos.md.tmpl`, `docs/templates/windows.md.tmpl`, `docs/templates/mirrors.md.tmpl`, rendered docs (`README.md`, `docs/macos.md`, `docs/windows.md`, `docs/mirrors.md`), `docs/toolchains.md`, `docs/setup.md`, `docs/state-migration.md`, `docs/launcher-contract.md`, `docs/validation.md`.
- **Affected tests**: `tests/test_setup.py`, `tests/test_macos_launcher.py`, `tests/test_windows_bootstrap.py`, `tests/test_windows_enter.py`, `tests/test_mirror_profiles.py`, `tests/test_toolchains.py`, `tests/test_launcher.py`, `tests/test_render_docs.py`, and `tests/windows/shim_tests.ps1`.
- **Compatibility**: Native Linux behavior and `setup.json` schema v3 remain unchanged; no silent credential copying or migration occurs from legacy guest-local directories. Downstream agent wrappers inherit the behavior automatically when updated to a release containing this change.
