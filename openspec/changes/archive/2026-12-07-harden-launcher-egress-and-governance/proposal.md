# Proposal

## Why

An adversarial security and architecture review of `hull-core`, its five wrappers, and the companion toolchain kits surfaced nine concrete, high-leverage security and governance gaps in shared `hull-core` components: incomplete host-to-guest environment blocklists on macOS and Windows, missing input validation on Windows entry variables and `TMPDIR`, persistent `.hull-macos-share-*` workspace probe files, parent-to-child `/proc/<relay_pid>/mem` access to FD 3 in `relay.py`, acceptance of deprecated IPv6 site-local `fec0::/10` addresses, gaps in `NEUTRAL_ENV` and `setup/toolchains.py` recipe hardening, setup lockout when a wrapper removes an `auth` method, and broken pre-rename `SANDBOX_` patterns in `tests/test_alignment.py` / `tools/legacy-names.py`. Fixing these nine items together in `hull-core` hardens all five downstream wrappers in a single propagation wave with zero breaking changes to the `rocky9-systemd-toolchain` and `al2023-systemd-toolchain` kits.

## What Changes

- **Host-to-guest environment blocklist parity (`launcher/macos/entry.py`, `launcher/macos/guest.py`, `launcher/windows/core.ps1`):** Block shell/interpreter/Podman hijack variables (`SHELLOPTS`, `BASHOPTS`, `PS4`, `CDPATH`, `GLOBIGNORE`, `CONTAINERS_*`, `PODMAN_*`, `TMPDIR`, `LD_*`, `DYLD_*`) uniformly across macOS and Windows host shims.
- **Windows entry validation (`launcher/windows/core.ps1`, `launcher/windows/machine.ps1`):** Require machine, distro, and user names to start with an alphanumeric character and reject `..` segments; validate `<P>_WSL_INSTALLATION` against traversal and non-native `/mnt/...` paths before executing `bootstrap.sh`, and verify native filesystem and ownership inside WSL.
- **Immediate macOS share probe cleanup (`launcher/macos/entry.py`, `launcher/macos/guest.py`):** Remove `.hull-macos-share-<token>` immediately after `guest.py` verifies the mount (before the agent container starts), eliminating untracked leftovers in workspace roots and concurrent-session probe deletion races.
- **Safe temporary staging (`launcher/core.sh`, `setup/setup.py`):** Validate `session_dir` and `build_ca_stage` (derived from `TMPDIR`) so they never overlap the workspace or agent-writable state and never contain `:`, `,`, CR, or LF characters that could split `--volume` or `--secret` options.
- **Relay descriptor isolation (`network/guard.c`, `network/relay.py`):** Set `prctl(PR_SET_DUMPABLE, 0)` and invert/double-fork the relay worker so the untrusted agent is never the direct parent of `relay.py` and cannot open `/proc/<relay_pid>/mem` to seize FD 3 while keeping `127.0.0.1:18080` and `127.0.0.1:18081` unchanged (preserving `rocky9-systemd` and `al2023-systemd` DNF mirror compatibility).
- **IPv6 site-local denial (`network/policy.py`):** Add `fec0::/10` to `SPECIAL_NETWORKS` and check `is_site_local` in `public_address()`.
- **Toolchain env & recipe hardening (`network/agent_profile.py`, `setup/toolchains.py`):** Extend `NEUTRAL_ENV` with `NODE_TLS_REJECT_UNAUTHORIZED`, `OPENSSL_CONF`, `GIT_EXEC_PATH`, `GIT_SSH_COMMAND`, `GIT_CONFIG_PARAMETERS`, `GIT_CONFIG_COUNT`, `PYTHONUSERBASE`, `PYTHONINSPECT`, `PROMPT_COMMAND`, and `CDPATH`; harden `load_recipe()` and `check_recipe_location()` (case-insensitive `same_or_inside`, `RECIPE_MAX_BYTES`, `O_NOFOLLOW | O_NONBLOCK`, `st_nlink == 1`, `unique_object`, non-group/world-writable `0o022` check preserving `0o644` recipes from `rocky9-systemd-toolchain` and `al2023-systemd-toolchain`, and `Path.cwd()` in management command `avoid` lists).
- **Graceful setup preference migration (`setup/common.py`):** Reset removed/renamed `auth` methods (and `yolo` when `approval_bypass_env` is absent) with a clear notice during `load(..., migrate=True)` and `load_host_preferences()` so `--hull-setup` and `--hull-advanced-setup` never lock out users after a wrapper profile change.
- **Alignment and legacy-name governance (`tests/test_alignment.py`, `tools/legacy-names.py`):** Fix `NEUTRAL_NAME` from `SANDBOX_` to `HULL_` and the guard regex from `(?!sandbox-)` to `(?!hull-)`, and add pre-rename label prefixes (`io.opencode`, `io.claude`, `io.codex`, `io.antigravity`, `io.pi`) and `*_RUNTIME_TESTS` variables to `tools/legacy-names.py`.

## Non-Goals

- Architectural redesign of the session container engine (`tcp://127.0.0.1:2375`) or qualification LSM/engine coverage (tracked for a separate follow-up wave).
- Changes to `agent_profile.py` host/env cap limits (`32` hosts, `32` `protected_env`, `credential_env`) or per-wrapper `Containerfile` / egress policy choices.
- Changes to the macOS Podman Machine lease directory contract (`~/.local/state/hull/machines/<machine>/`) used by `al2023-systemd-toolchain/tools/machine_lease.py`.

## Capabilities

### New Capabilities

### Modified Capabilities
- `macos-launcher`: Extend guest environment blocklist and require immediate removal of `.hull-macos-share-*` probe files after mount verification before agent launch.
- `windows-launcher`: Tighten machine/distro/user name patterns against leading `-` and `..`, validate `<P>_WSL_INSTALLATION` before executing `bootstrap.sh`, and block `PODMAN_*` forwarding.
- `container-launcher`: Require temporary staging directories (`session_dir`, `build_ca_stage`) to avoid workspace/state overlap and option-delimiter characters (`:`, `,`, CR, LF).
- `network-egress`: Prevent the confined agent from inspecting `relay.py` via `/proc/<pid>/mem` (`PR_SET_DUMPABLE=0` + non-child relay topology) and deny IPv6 site-local `fec0::/10` addresses as public.
- `toolchain-library`: Expand `NEUTRAL_ENV` with high-impact TLS/Git/Python/Bash variables and harden recipe input validation (`same_or_inside`, `O_NOFOLLOW`, `st_nlink == 1`, `RECIPE_MAX_BYTES`, `unique_object`, `0o022`, `cwd` in `avoid`).
- `container-setup`: Migrate removed/obsolete saved `auth` and `yolo` values gracefully during setup loading so `--hull-setup` never locks out operators.
- `reference-propagation`: Fix `tests/test_alignment.py` neutral `HULL_` collision and `hull-egress-guard` checks, and expand `tools/legacy-names.py` to detect pre-rename label prefixes and runtime-test env names.

## Impact

- Shared `hull-core` files only: `launcher/core.sh`, `launcher/macos/entry.py`, `launcher/macos/guest.py`, `launcher/windows/core.ps1`, `launcher/windows/machine.ps1`, `network/guard.c`, `network/relay.py`, `network/policy.py`, `network/agent_profile.py`, `setup/common.py`, `setup/setup.py`, `setup/toolchains.py`, `tests/test_alignment.py`, `tools/legacy-names.py`, and their corresponding shared unit/runtime tests.
- Compatible with `rocky9-systemd-toolchain` and `al2023-systemd-toolchain` (0o644 recipes, `127.0.0.1:18081` DNF mirror, and `machine_lease.py` preserved).
- Propagated to all five wrappers (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, `hull-slate`) after closure under the next reference tag.
