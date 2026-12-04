# Design

## Context

See `proposal.md` for motivation and scope. Change 1 (`manage-dedicated-podman-machine`) introduced the shared dedicated `sandboxes` Podman Machine, host machine configuration at `${HOME}/.config/sandboxes/machine.json`, and automatic multi-session start/stop on macOS (`libkrun` `virtiofs`) and Windows (WSL `drvfs`). However, all wrapper session state, credentials, shared directories, mirror profiles, toolchain recipes, and setup preferences still default to guest-local Linux paths inside the machine.

Several existing architecture constraints shape how host persistence must be integrated:

1. **Filesystem privacy semantics differ across platforms**:
   - Native Linux and macOS `libkrun` `virtiofs` preserve Unix UID ownership and POSIX mode bits (`0700`/`0600`).
   - Windows WSL `drvfs` (default Podman Machine mounts without `metadata`) always reports mode `0777` in Linux `stat()`, which currently causes `setup/common.py` (`trusted()`, `private()`), `setup/mirrors.py` (`open_library()`), and `launcher/core.sh` (`private_directory()`) to reject `drvfs` state and library paths.
2. **Existing guest-only checks on macOS**:
   - Both `launcher/macos/guest.py` (`consume()`) and `setup/setup.py` (`planned_paths()`) currently enforce `native_path()` (`btrfs`/`ext4`/`xfs`/`tmpfs`) on `mounts[1:]` (all state directories), rejecting `virtiofs` paths.
3. **Existing blanket overlap check on `${HOME}/.config/sandboxes`**:
   - Change 1 added `${HOME}/.config/sandboxes` to the blanket `WINDOWS_SANDBOX_PATHS` check in `setup/common.py` (`protect_mounts()`), which blocks *any* writable mount (including wrapper state mounts) overlapping that tree.
4. **Native guest requirements for binaries, engines, and SELinux**:
   - Releases (`~/.local/lib/<wrapper>`), compiled static guards, egress runtime sockets, container image layers, and extracted toolchain binaries plus the toolchain OCI image store (`~/.local/share/sandbox-toolchains/.images`) require native Linux filesystem semantics (Unix domain sockets, hardlinks, execute bits, rootless subuid storage, and SELinux labels).
5. **Dual Windows entry paths**:
   - Ordinary launches enter WSL through `core.ps1 -> bootstrap.sh -> enter.sh -> launch.py -> wrapper`, whereas setup (`--container-setup`, `--container-advanced-setup`, `--container-install`) enters WSL through `core.ps1 (Invoke-Setup) -> enter.sh -> wrapper -> setup/setup.py`, bypassing `bootstrap.sh`.

## Goals / Non-Goals

**Goals:**
- Persist wrapper state, credentials, shared directories, mirror profiles, portable wrapper preferences, and toolchain recipe snapshots under `${HOME}/.config/sandboxes/` on macOS and Windows so recreating the dedicated Podman Machine preserves user data and allows fast recovery.
- Maintain fail-closed privacy enforcement on all platforms: strict POSIX `0700` on native Linux and macOS `virtiofs`, and host-verified user-only Windows NTFS ACLs + non-reparse-point safety on Windows `drvfs`.
- Keep workspaces strictly outside `${HOME}/.config/sandboxes/`, and isolate every wrapper's writable state mounts from `machine.json`, `preferences.json`, `shared/mirrors/`, `shared/toolchains/`, and sibling wrappers.
- Keep `setup.json` schema version 3 and native Linux behavior unchanged.
- Stay strictly standard-library-only (Python 3.9+ on Linux/macOS guests, Windows PowerShell 5.1 & PowerShell 7 built-in .NET APIs on Windows, ASCII-only `.ps1` files).

**Non-Goals:**
- Moving managed releases, egress runtime sockets, container images, or extracted toolchain binaries / `.images` OCI stores onto host shares (`virtiofs`/`drvfs`).
- Silently copying or auto-migrating existing guest-local credentials/history into `${HOME}/.config/sandboxes/` (preserves the `persistent-state` explicit-migration contract).
- Changing native Linux storage locations (`~/.config/<wrapper>`, `~/.config/openspec`, `~/.local/share/sandbox-mirrors`, `~/.local/share/sandbox-toolchains`).
- Automatic silent toolchain downloads during setup without explicit operator confirmation.

## Decisions

### D1: Host Persistence Layout vs. Native Guest Storage Boundary

When running through the macOS or Windows Podman Machine entries, `${HOME}/.config/sandboxes/` (macOS `~/.config/sandboxes/`, Windows `%USERPROFILE%\.config\sandboxes\`) uses the following layout:

```text
${HOME}/.config/sandboxes/
  machine.json                        # Shared dedicated Podman Machine config (Change 1)
  shared/
    mirrors/                          # Operator mirror profiles (<name>.json)
    toolchains/                       # Normalized schema-2 toolchain recipe snapshots (<name>.json)
    <shared_dir_relative>             # Profile shared_dirs (e.g. .config/openspec), shared across wrappers
  <wrapper>/
    preferences.json                  # Portable non-secret setup preferences (schema_version: 1)
    config/                           # Wrapper shared configuration, credentials, Bash history
    state/                            # Wrapper isolated application home (when isolated mode selected)
```

Everything requiring native Linux execution, Unix sockets, subuid storage, or compiled artifacts stays inside the Podman Machine guest:
- `~/.local/lib/<wrapper>/` (managed releases, guard binary, `setup.json`, qualification reports)
- `~/.local/bin/<wrapper>` (guest managed dispatcher)
- `~/.local/state/<wrapper-state>/` (egress proxy runtime directory and sockets)
- `~/.local/share/sandbox-toolchains/` (extracted toolchain roots, `env.sh`, `index.json`, `toolchains.md`, and `.images/` OCI store)
- Container engine images (runtime, proxy, guard toolchain, session engine)

**Rationale**: Keeps user data, credentials, policies, and declarative definitions durable on the host while avoiding `drvfs`/`virtiofs` failures on Unix sockets, ELF execution, hardlinks, and rootless OCI storage.
**Alternatives considered**: Putting extracted toolchains or OCI image stores on host shares was rejected because `drvfs` lacks execute-bit/hardlink/subuid semantics and `virtiofs` adds significant I/O overhead and overlay/storage incompatibilities.

### D2: Internal Host-Root Environment Handoff Contract

Introduce two reserved internal variables (both already blocked from caller environment by `WRAPPER_*` stripping in `launcher/macos/entry.py` `host_overrides()` and `launcher/windows/core.ps1` `$reservedPrefixes`):
- `WRAPPER_HOST_SANDBOX_DIR`: canonical absolute Linux path to the host's `${HOME}/.config/sandboxes` inside the guest (`/Users/<user>/.config/sandboxes` on macOS, `/mnt/<drive>/Users/<user>/.config/sandboxes` on Windows).
- `WRAPPER_HOST_SANDBOX_DRVFS`: set to `'1'` *only* by the Windows entry transport (`bootstrap.sh` or `enter.sh`) when `WRAPPER_WINDOWS_SANDBOX_TRUSTED=1` was forwarded by `core.ps1` after passing host NTFS ACL and reparse-point checks.

Transport paths:
- **macOS (`entry.py` -> `guest.py`)**: `entry.py` verifies `~/.config/sandboxes` (no symlinks, caller-owned, mode `0700` if present; created with `0700` during setup pre-flight) and adds `WRAPPER_HOST_SANDBOX_DIR` to `request_env` inside the existing JSON payload schema (keeping `read_payload()`'s exact key set unchanged). `guest.py` (`consume()`) verifies that `WRAPPER_HOST_SANDBOX_DIR` resolves on a writable `virtiofs`/`9p` share, passes `trusted(..., missing=True)`, and does not overlap the workspace.
- **Windows ordinary launches (`core.ps1` -> `bootstrap.sh` -> `enter.sh`)**: `core.ps1` runs `Confirm-PrivateSandboxConfigRoot` (without creating if absent on ordinary launch, or verifying existing root) and forwards `WRAPPER_WINDOWS_SANDBOX_CONFIG` and `WRAPPER_WINDOWS_SANDBOX_TRUSTED=1` via `WSLENV`. `bootstrap.sh` translates `WRAPPER_WINDOWS_SANDBOX_CONFIG` via `wslpath -a -u`, exports `WRAPPER_WINDOWS_SANDBOX_CONFIG`, `WRAPPER_HOST_SANDBOX_DIR`, and (when `WRAPPER_WINDOWS_SANDBOX_TRUSTED == 1`) `WRAPPER_HOST_SANDBOX_DRVFS=1`, and unsets `WRAPPER_WINDOWS_SANDBOX_TRUSTED`.
- **Windows setup (`core.ps1 Invoke-Setup` -> `enter.sh` -> `wrapper` -> `setup/setup.py`)**: `core.ps1` runs `Confirm-PrivateSandboxConfigRoot -Create` before setup and forwards `WRAPPER_WINDOWS_SANDBOX_CONFIG`, `WRAPPER_WINDOWS_SANDBOX_STATE`, and `WRAPPER_WINDOWS_SANDBOX_TRUSTED=1` via `WSLENV`. `enter.sh` (when `WRAPPER_WINDOWS_SETUP=1` and `WRAPPER_WINDOWS_SANDBOX_CONFIG` holds a raw Windows drive path) translates it via `wslpath -a -u` (along with `WRAPPER_WINDOWS_SANDBOX_STATE` if raw) and exports `WRAPPER_WINDOWS_SANDBOX_CONFIG`, `WRAPPER_HOST_SANDBOX_DIR`, and `WRAPPER_HOST_SANDBOX_DRVFS=1` before writing the private `env -0` transport file.

**Rationale**: Ensures setup, smoke checks, ordinary sessions, `--container-mirror`, and `--container-toolchain` all receive the identical `WRAPPER_HOST_SANDBOX_DIR` contract while keeping `setup.json` at schema 3 and preventing caller spoofing.
**Alternatives considered**: Storing `host_sandbox_dir` or `shared_dir_root` in `setup.json` (schema 4) was considered and rejected because `drvfs` trust must be re-verified by the Windows host on every launch rather than trusted from a stale file, and keeping schema 3 avoids unnecessary schema churn for native Linux users.

### D3: Windows Host NTFS ACL Gate and Guest `drvfs` Admission

On Windows (`launcher/windows/machine.ps1`):
- Add `Test-SandboxConfigAclRules` (pure, testable against mock ACL objects on Linux `pwsh` as well as real Windows `DirectorySecurity` objects) and `Confirm-PrivateSandboxConfigRoot` (called from `Write-MachineConfig`, `Invoke-Setup`, and ordinary launches in `core.ps1`):
  1. Verify no existing ancestor of `%USERPROFILE%\.config\sandboxes` (nor the directory itself) is a reparse point (`Test-MachineReparsePoint`).
  2. When creating `%USERPROFILE%\.config\sandboxes` (during setup / `Write-MachineConfig`), create the directory and immediately apply a protected NTFS DACL (`SetAccessRuleProtection($true, $false)` to disable inheritance) with explicit `FullControl` (`ContainerInherit, ObjectInherit`) rules **only** for:
     - Current user SID (`[Security.Principal.WindowsIdentity]::GetCurrent().User`)
     - `NT AUTHORITY\SYSTEM` (`S-1-5-18`)
     - `BUILTIN\Administrators` (`S-1-5-32-544`)
     Then re-verify with `Test-SandboxConfigAclRules`.
  3. When `%USERPROFILE%\.config\sandboxes` already exists, inspect its owner and `Get-Acl`:
     - Owner MUST be current user SID or `BUILTIN\Administrators`.
     - `AreAccessRulesProtected` MUST be `$true` (inheritance disabled).
     - Every `Allow` access rule MUST target only `{current user SID, S-1-5-18, S-1-5-32-544}`. Any `Allow` rule for another principal (`Users`, `Authenticated Users`, `Everyone`, another user SID, etc.) fails closed with status 1, naming the path, the offending principal(s), and an explicit `icacls` repair command — without silently modifying existing ACLs.
     - Note on upgrading from Change 1: If a user already ran Change 1 before Change 2 so `%USERPROFILE%\.config\sandboxes` exists with default inherited Windows `%USERPROFILE%` ACLs and contains *only* `machine.json` (no foreign user data), `icacls` guidance explains the exact one-line fix (`icacls "%USERPROFILE%\.config\sandboxes" /inheritance:r /grant:r "%USERNAME%:(OI)(CI)F" "SYSTEM:(OI)(CI)F" "Administrators:(OI)(CI)F"`). We deliberately do NOT silently mutate existing directory ACLs in order to preserve the no-silent-permission-repair invariant.

Inside the Linux guest (`setup/common.py` and `launcher/core.sh`):
- Define a single helper `host_verified_drvfs(path, env)` (Python) and `is_verified_drvfs_path()` (Bash):
  - Returns true **only** when ALL of the following hold:
    1. `WRAPPER_HOST_SANDBOX_DRVFS == '1'` and `WRAPPER_HOST_SANDBOX_DIR` is a non-empty canonical absolute path.
    2. The resolved physical path of `path` (and its lexical target without escaping symlinks) lies strictly inside `WRAPPER_HOST_SANDBOX_DIR` (case-insensitive comparison on `/mnt/<drive>/...`), and no component from `WRAPPER_HOST_SANDBOX_DIR` downward is a symlink.
    3. The filesystem holding `WRAPPER_HOST_SANDBOX_DIR` (and `path`) is confirmed via `/proc/self/mountinfo` (Python) / `findmnt -n -o FSTYPE -T` (Bash) to have fstype `drvfs` or `9p`.
- When `host_verified_drvfs(path, env)` is true:
  - `setup/common.py` `trusted()` / `private()` and `launcher/core.sh` `private_directory()` skip only the POSIX mode-bit (`& 0o077` / `& 0o022`) check, while still enforcing directory/regular-file type, non-symlink components under the root, caller read/write/traverse access (`os.access` / `[[ -d -r -w -x ]]`), and `st_nlink == 1` for regular config/profile/recipe files.
- Everywhere else (native Linux, macOS `virtiofs`, or any `drvfs` path outside `WRAPPER_HOST_SANDBOX_DIR`, or if `WRAPPER_HOST_SANDBOX_DRVFS != '1'`):
  - Strict POSIX `0700`/`0600` caller-owned checks remain completely unchanged and fail-closed.

**Rationale**: Directly addresses WSL `drvfs` reporting `0777` without asking users to edit `/etc/wsl.conf` or weakening privacy on native Linux, macOS, or arbitrary `drvfs` directories.
**Alternatives considered**: Configuring WSL `drvfs` `metadata` in `/etc/wsl.conf` was rejected because modifying global WSL distro config requires root/distro restart and violates the user-scoped prerequisite contract.

### D4: Refined Writable-Mount Isolation Inside `${HOME}/.config/sandboxes/`

Update `setup/common.py` (`writable_mounts()` and `protect_mounts()`), `launcher/core.sh` (`core_state_directories()` and `core_readonly_state()`), and `launcher/macos/guest.py` (`consume()`):

1. **Shared directories base**:
   - In `setup/common.py` `writable_mounts(env, ...)`: when `WRAPPER_HOST_SANDBOX_DIR` is set, shared directories (`PROFILE.shared_dirs`) resolve to `Path(env['WRAPPER_HOST_SANDBOX_DIR']) / 'shared' / relative` instead of `Path(env['HOME']) / relative`, and default `config_dir` (when neither `STATE_DIR` nor `CONFIG_DIR` is set) resolves to `Path(env['WRAPPER_HOST_SANDBOX_DIR']) / PROFILE.name / 'config'`.
   - In `launcher/core.sh` `core_state_directories()` and `core_readonly_state()`: mirror the exact same default resolution using `${WRAPPER_HOST_SANDBOX_DIR:-}` (default `config_dir="${cfg_CONFIG_DIR:-$WRAPPER_HOST_SANDBOX_DIR/$AGENT_NAME/config}"` and shared root `"$WRAPPER_HOST_SANDBOX_DIR/shared"` when `WRAPPER_HOST_SANDBOX_DIR` is set, otherwise `$HOME`).
2. **Protection rules in `protect_mounts()`**:
   - `mounts[0]` (workspace, widened to parent in worktree mode) MUST NOT overlap `WRAPPER_HOST_SANDBOX_DIR`, `WRAPPER_WINDOWS_SANDBOX_CONFIG`, `WRAPPER_WINDOWS_SANDBOX_STATE`, or `WRAPPER_WINDOWS_ENTRY`.
   - `mounts[1:]` (state mounts) MUST NOT overlap `WRAPPER_WINDOWS_ENTRY` or `WRAPPER_WINDOWS_SANDBOX_STATE`.
   - Whenever a state mount `m` overlaps `host_root` (`WRAPPER_HOST_SANDBOX_DIR` or `WRAPPER_WINDOWS_SANDBOX_CONFIG`), apply a strict **positive allowlist** (`allowed_host_sandbox_mount(m, host_root, is_shared_dir)`):
     - If `m` is `config_dir` or `state_dir`: `m` MUST be strictly inside `<host_root>/<PROFILE.name>/` (so `m != host_root` and `m != <host_root>/<PROFILE.name>`) AND MUST NOT overlap `<host_root>/<PROFILE.name>/preferences.json`.
     - If `m` is a declared `shared_dir` (in shared mode): `m` MUST be strictly inside `<host_root>/shared/` (so `m != <host_root>/shared`) AND MUST NOT overlap `<host_root>/shared/mirrors` or `<host_root>/shared/toolchains`.
     - Every other overlap with `host_root` (including `machine.json`, `<host_root>/<other_wrapper>`, `shared/mirrors`, `shared/toolchains`, `preferences.json`, or `host_root` itself) raises `EntryOverlap` / `SetupError` before engine operations.
   - Note: `setup/mirrors.py` (`outside_mounts()`) and `setup/toolchains.py` (`outside_mounts()`) continue checking that `shared/mirrors` and recipe files do not overlap any entry in `mounts`; because `mounts` contains only `[workspace, <wrapper>/config|state, shared/<shared_dir>]`, sibling paths `shared/mirrors/` and `shared/toolchains/` stay cleanly disjoint from every writable mount!

**Rationale**: Positive allowlisting guarantees cross-wrapper and control-file isolation even for wrappers that have not yet been initialized on the machine.

### D5: Portable Wrapper Preferences (`<host_root>/<wrapper>/preferences.json`)

Add portable preference helpers in `setup/common.py` (used by `setup/setup.py`):
- Path: `<host_root>/<PROFILE.name>/preferences.json` (active only when `WRAPPER_HOST_SANDBOX_DIR` is set).
- Exact schema (`HOST_PREFS_SCHEMA = 1`):
  `schema_version`, `wrapper`, `network`, `auth`, `state_mode` (`'shared'` or `'isolated'`), `yolo`, `worktree`, `memory_limit`, `cpu_limit`, `pids_limit`, `run_timeout`, `trust_ca`.
- Validation:
  - Regular non-symlink file (`O_NOFOLLOW`, `S_ISREG`, `st_nlink == 1`), <= 16 KiB, `unique_object` duplicate-key rejection.
  - POSIX `0600` caller-owned on macOS `virtiofs`; host-verified `drvfs` admission on Windows.
  - `wrapper == PROFILE.name`; valid `network`/`auth`/`state_mode`/bools/canonical budgets matching `PROFILE`.
- Lifecycle in `setup/setup.py`:
  - **On fresh VM (`old is None`)**: If `preferences.json` exists, load & validate it (failing early if corrupt/untrusted), then overlay its fields onto `defaults(root)` and map `state_mode`: `'shared'` -> `config_dir = <host_root>/<wrapper>/config`, `state_dir = ''`; `'isolated'` -> `state_dir = <host_root>/<wrapper>/state`, `config_dir = ''`. If `preferences.json` is absent, default shared state to `<host_root>/<wrapper>/config` (and advanced setup's isolated prompt default to `<host_root>/<wrapper>/state`).
  - **On existing VM (`old is not None`)**: Guest `setup.json` remains authoritative for rerun defaults; on successful activation, atomically write/update `<host_root>/<wrapper>/preferences.json` (temp file + `chmod 0600` + `os.replace`, under `<host_root>/<wrapper>` created privately) so host preferences stay current.
  - **Never** copy or import files from legacy guest `~/.config/<wrapper>` into `<host_root>/<wrapper>/config`.

**Rationale**: Clean separation between machine-portable operator choices and guest-specific paths/image digests.

### D6: Host-Persisted Mirror Profile Library and Safe Locking

In `setup/mirrors.py`:
- `library_path(env)`: when `WRAPPER_HOST_SANDBOX_DIR` is set, return `Path(absolute(env['WRAPPER_HOST_SANDBOX_DIR'])) / 'shared/mirrors'`; otherwise keep `${XDG_DATA_HOME:-$HOME/.local/share}/sandbox-mirrors`.
- `open_library(env, mounts, *, create=False)`: verifies `outside_mounts(library, mounts)` and validates privacy via `private(library, create=create)` (which automatically enforces POSIX `0700` on Linux/macOS and host-verified `drvfs` admission on Windows).
- `load_profile(path, ...)`: when reading installed profiles inside a host-verified `drvfs` library, pass `verify_trusted=True` with our updated `trusted()` helper (which checks non-symlink + host-verified `drvfs` admission + `st_nlink == 1` regular file).
- **Concurrency locking**: Add a helper `library_lock(library)` that uses `<library>/.lock` on native Linux filesystems, and uses a guest-local runtime lock file `${XDG_RUNTIME_DIR:-/run/user/<uid>}/sandbox-mirrors-<sha256(library)[:16]>.lock` when `library` resides on a non-native host share (`drvfs`, `9p`, `virtiofs`).

**Rationale**: Avoids host-share `flock` quirks on WSL `drvfs`/`9p` and macOS `virtiofs` while keeping native Linux locking unchanged and preserving atomic `write_atomic()` publication in the host directory.

### D7: Host-Persisted Toolchain Recipe Snapshots, `restore`, and Post-Setup Prompt

In `setup/toolchains.py`:
- `recipes_dir(env)`: returns `Path(absolute(env['WRAPPER_HOST_SANDBOX_DIR'])) / 'shared/toolchains'` when `WRAPPER_HOST_SANDBOX_DIR` is set, else `None`.
- `serialize_recipe(recipe)`: produces a canonical schema-2 recipe dict (`schema: 2`, `name`, `version`, `sources` when non-empty, `images` when non-empty, `path`, `env`, `requires`, `notes`, `check`, `default`, `registries` when non-empty).
- **On `add`**: After `publish(library, name, staging)` succeeds (still holding `locked(library)`), if `recipes_dir(env)` is active, privately create/verify `recipes_dir` and atomically write `<recipes_dir>/<name>.json` (`0600` via `write_atomic`). Failed `add` never touches `recipes_dir`.
- **On `remove`**: After removing the toolchain from the guest library (holding `locked(library)`), if `<recipes_dir>/<name>.json` exists (non-symlink regular file), unlink it.
- **New `restore [<name>]` operation**:
  - Update usage/help in `setup/toolchains.py` and `launcher/core.sh` to `add <recipe.json> | list | remove <name> | verify [<name>] | restore [<name>]`.
  - Reads and validates every saved `*.json` under `recipes_dir(env)` (non-symlink regular file, `st_nlink == 1`, valid `NAME`, stem matches `recipe['name']`, passes full recipe validation).
  - If `<name>` is specified, validates it exists in saved recipes and computes its transitive `requires` closure across `saved ∪ installed` (failing if a required dependency is neither installed nor saved).
  - Orders target recipes topologically by `requires` (using `closure()`), skips any recipe already present in `installed(library)`, and installs each missing recipe through the existing `add` pipeline (which verifies checksums, pulls digest-pinned images, runs offline checks against the active runtime image, and updates `index.json` and `toolchains.md`).
  - If a recipe's local archive file is missing (or a recipe fails), reports a clear per-recipe error, marks dependents of the failed recipe as skipped/failed, continues independent recipes when restoring all, and returns exit status `1` if any target failed.
- **Post-setup prompt in `setup/setup.py`**:
  - Add `offer_toolchain_restore(value, candidate)` right after `reverify_toolchains(value, candidate)`:
    - Checks `toolchains.recipes_dir(env)`; if present, compares saved recipe names against `toolchains.installed(library)`.
    - If missing saved recipes exist, prints their sorted names and prompts `Restore saved toolchains now?` (default `yes`).
    - On `yes`: runs `[sys.executable, '-I', str(candidate / 'setup/toolchains.py'), 'restore']` with `runtime_environment(value, candidate, overrides=False)` inheriting terminal stdout/stderr so progress is visible; catches `SetupError` / `KeyboardInterrupt` / nonzero exit and reports the retry command without rolling back or failing setup.
    - On `no`: prints the `<command> --container-toolchain restore` command for later manual execution.

### D8: macOS `guest.py` and `setup.py` `virtiofs` Admission

- In `launcher/macos/guest.py`:
  - Add `host_sandbox_root(raw)` verifying `raw` is absolute, canonical, on a writable `virtiofs`/`9p` share, and passes `trusted(..., missing=True)`.
  - In `consume()`: validate `WRAPPER_HOST_SANDBOX_DIR` if present in `value['env']` (ensuring it never overlaps the workspace); validate every path in `mounts[1:]` with either `native_path(path)` OR verified `host_sandbox_state_path(path, host_root)` (enforcing `trusted(..., missing=True)` + D4 allowlist + writable `virtiofs` mount). Keep strict `native_path()` on `saved['command']`, `NETWORK_RUNTIME_DIR`, `NETWORK_POLICY`, `CA_BUNDLE`, and `TOOLCHAINS_DIR`.
- In `setup/setup.py` (`planned_paths()`):
  - Mirror the exact same rule under `WRAPPER_MACOS_INSTALLATION`: keep strict `native_path()` for `root`, `value['command']`, `value['runtime_dir']`, `value['ca_bundle']`, while admitting `writable_mounts(env)[1:]` under either `native_path()` or the verified `WRAPPER_HOST_SANDBOX_DIR` on `virtiofs`.

## Risks / Trade-offs

- **[Existing Change-1 Windows users with inherited ACLs on `%USERPROFILE%\.config\sandboxes`]** → When Change 1 created `%USERPROFILE%\.config\sandboxes` for `machine.json`, Windows applied inherited `%USERPROFILE%` ACLs. Under Change 2's strict NTFS ACL gate, those existing directories will fail closed until repaired. Mitigation: print an exact, copy-pasteable `icacls` command in the refusal diagnostic and document it in `docs/windows.md` and `docs/state-migration.md`.
- **[SELinux xattr behavior on macOS `virtiofs` shares]** → Fedora CoreOS Podman Machine guests mount `virtiofs` with fixed SELinux context options (`context=...`), which `fixed_context()` / `container_accessible()` already recognize without invoking `chcon`. Mitigation: verify actual `findmnt` options on real Apple Silicon `libkrun` hardware in post-closure validation and ensure `setup.py` `container_labels()` skips fixed-context host shares cleanly.
- **[`drvfs` I/O latency & case-insensitivity for wrapper state]** → Some agents store caches/history in `<wrapper>/config` or `<wrapper>/state`. `drvfs` is slower than ext4 for small-file churn and is case-insensitive. Mitigation: keep ephemeral tmpfs `/sandbox-home` for non-persistent files in shared mode, keep container images and extracted toolchains on fast native guest storage, compare `/mnt/<drive>/...` paths case-insensitively in all overlap checks, and allow advanced setup to choose a guest-local path if desired.
- **[Local archive sources in saved toolchain recipes]** → Saved recipes referencing HTTPS URLs or OCI digests restore seamlessly after VM recreation, whereas recipes referencing a deleted local archive file cannot re-download it. Mitigation: `restore` detects missing local archives cleanly per recipe, continues restoring independent recipes, and prints an actionable message naming the missing archive.
- **[Qualification code coverage (`launcher/macos/guest.py`)]** → Editing `launcher/macos/guest.py` touches shared macOS transport code and `setup/` touches core setup/launcher modules. Mitigation: run `tools/select-tests.py` against all changed files, verify all selected unit suites across host Python and Python 3.9, run `tools/render_docs.py --check`, and record real Apple Silicon and Windows PowerShell 5.1 NTFS ACL checks as explicit post-closure validations.

## Migration Plan

1. **No automatic credential migration**: Existing macOS/Windows users whose current Podman Machine already has a guest `setup.json` pointing to `~/.config/<wrapper>` inside the guest keep working on rerun until they choose host-backed paths in `--container-advanced-setup` or recreate the machine.
2. **Fresh machine or explicit move**: Document in `docs/state-migration.md`, `docs/macos.md`, and `docs/windows.md` how an operator can stop sessions, optionally copy existing credentials from inside the old machine to `${HOME}/.config/sandboxes/<wrapper>/config/`, verify permissions (`chmod 700` on macOS, user-only NTFS ACL on Windows), and rerun `--container-setup`.
3. **Rollback**: Because `setup.json` remains schema 3 and native Linux paths are untouched, reverting to an earlier release leaves native Linux unaffected and keeps any existing guest installation selectable; host files under `${HOME}/.config/sandboxes/` remain intact on disk.
