# Design

## Context

See `proposal.md` for motivation and non-goals. All nine hardening and governance items live entirely inside shared `hull-core` components (`launcher/`, `network/`, `setup/`, `tests/test_alignment.py`, `tools/legacy-names.py`) and flow to all five wrappers via normal `hull-ref-*` propagation. Special care is taken to preserve full compatibility with `rocky9-systemd-toolchain` and `al2023-systemd-toolchain` (their `build.sh` scripts write `0o644` recipes outside the repo, `smoke-dnf-mirror.sh` uses `http://127.0.0.1:18081/mirror` over the shared loopback namespace, and `al2023-systemd-toolchain/tools/machine_lease.py` relies on `~/.local/state/hull/machines/<machine>/`).

## Goals / Non-Goals

**Goals:**
- Close every verified host-to-guest env injection, Windows entry flag/path traversal, `TMPDIR` option/overlap injection, macOS workspace probe residue, `relay.py` `/proc/<pid>/mem` FD 3 hijacking, IPv6 `fec0::/10`, toolchain env/recipe validation, setup lockout, and alignment/legacy-name governance gap in one cohesive `hull-core` change.
- Keep `rocky9-systemd-toolchain` and `al2023-systemd-toolchain` working unchanged.

**Non-Goals:**
- Redesigning the session container engine (`tcp://127.0.0.1:2375`) or adding LSM/engine qualification checks (deferred to a dedicated follow-up wave).
- Modifying `agent_profile.py` host/env cap limits (`32`) or per-wrapper `Containerfile` / egress policies.

## Decisions

### D1. Unified host-to-guest environment blocklist (`entry.py`, `guest.py`, `core.ps1`)
Align macOS (`launcher/macos/entry.py`, `launcher/macos/guest.py`) and Windows (`launcher/windows/core.ps1`) so both block `SHELLOPTS`, `BASHOPTS`, `PS4`, `CDPATH`, `GLOBIGNORE`, `CONTAINERS_*`, `PODMAN_*`, `TMPDIR`, `LD_*`, and `DYLD_*` (in addition to existing `CONTAINER_*`, `BASH_ENV`, `ENV`, `SSH_AUTH_SOCK`, `PATH`, etc.). Blocking these at both the host entry and guest handoff prevents shell execution during `launch.py -> /bin/bash`, Podman config/hook injection via `CONTAINERS_CONF` / `PODMAN_CONNECTIONS_CONF`, and `TMPDIR` redirection into shared mounts.

### D2. Windows entry name & `WSL_INSTALLATION` hardening (`core.ps1`, `machine.ps1`)
Tighten `<P>_WINDOWS_MACHINE`, `<P>_WSL_DISTRO`, and `<P>_WSL_USER` validation in `core.ps1` to `^[A-Za-z0-9][A-Za-z0-9._-]*\z` and explicitly reject `..` substrings so values cannot inject CLI flags into `podman.exe`/`wsl.exe` or traverse out of `machines/` in `Get-MachineLockFolder`. Validate `<P>_WSL_INSTALLATION` against `..` segments and `/mnt/` prefixes on the Windows side, and verify in the WSL bootstrap command (before executing `<installation>/current/launcher/windows/bootstrap.sh`) that the resolved path is on a native Linux filesystem (`stat -f`, not `drvfs`/`9p`/`v9fs`) and caller/root-owned without group/other write bits.

### D3. Immediate cleanup of `.hull-macos-share-<token>` (`entry.py`, `guest.py`)
Today `entry.py` leaves `.hull-macos-share-<token>` in the workspace root until the entire session exits, dirtying `git status`, leaking the token, and exposing concurrent launches to deletion races. Instead, `guest.py` removes the verified probe file immediately after confirming the host-to-guest share identity (before `launch.py` starts the container), while `entry.py`'s `finally:` block keeps a best-effort `unlink(missing_ok=True)` fallback for pre-handoff failures.

### D4. Safe temporary staging directories (`core.sh`, `setup.py`)
Add a helper in `launcher/core.sh` and `setup/setup.py` for `session_dir` and `build_ca_stage` that rejects `TMPDIR` values containing `:`, `,`, CR, or LF, and rejects any resolved staging path overlapping `$workspace_mount` or agent-writable state directories (failing fast with an actionable diagnostic before creating staging files or mounting `--volume` / `--secret`).

### D5. Relay process isolation (`guard.c`, `relay.py`)
Set `prctl(PR_SET_DUMPABLE, 0)` in `guard.c` before `execv`ing `relay.py` and in the `relay.py` worker process, and invert/double-fork the relay worker so PID 1 (`hull-egress-guard`) reparents `relay.py` while `guard` waits on the application PID as before. Because the untrusted application is no longer the parent of `relay.py` and `relay.py` is non-dumpable, `/proc/<relay_pid>/mem` is denied even under `yama.ptrace_scope = 1` (and `0` for non-root). Loopback listeners `127.0.0.1:18080` and `127.0.0.1:18081` remain unchanged, preserving `rocky9-systemd` and `al2023-systemd` DNF mirror smoke tests.

### D6. IPv6 site-local denial (`network/policy.py`)
Add `'fec0::/10'` to `SPECIAL_NETWORKS` and `and not getattr(address, 'is_site_local', False)` to `public_address()` so deprecated IPv6 site-local addresses are denied identically to RFC 1918 and ULA ranges.

### D7. `NEUTRAL_ENV` and `toolchains.py` recipe hardening (preserving `0o644` recipes)
- Add `NODE_TLS_REJECT_UNAUTHORIZED`, `OPENSSL_CONF`, `GIT_EXEC_PATH`, `GIT_SSH_COMMAND`, `GIT_CONFIG_PARAMETERS`, `GIT_CONFIG_COUNT`, `PYTHONUSERBASE`, `PYTHONINSPECT`, `PROMPT_COMMAND`, and `CDPATH` to `NEUTRAL_ENV` in `network/agent_profile.py`.
- In `setup/toolchains.py`, update `check_recipe_location()` to use `common.same_or_inside()` (case-insensitive on WSL drvfs), harden `load_recipe()` with `O_NOFOLLOW | O_NONBLOCK`, `RECIPE_MAX_BYTES` (`131072`), `st_nlink == 1`, `unique_object` duplicate-key rejection, and owner + non-group/other-writable (`!(mode & 0o022)`) checks — explicitly allowing `0o644` regular files written by `rocky9-systemd-toolchain/build.sh` and `al2023-systemd-toolchain/build.sh`. Include `Path.cwd()` in `avoid` for management commands (`add`, `remove`, `restore`, `verify`, `listing`).

### D8. Graceful setup migration for removed `auth` / `yolo` settings (`setup/common.py`)
When `common.load(..., migrate=True)` or `common.load_host_preferences()` encounters a saved `auth` method no longer present in `PROFILE.auth`, or `yolo=True` when `PROFILE.approval_bypass_env` is absent, reset `auth` to `next(iter(PROFILE.auth), 'none')` (or `'none'` when `network` is `offline`/`mirror`) and `yolo` to `False` with a concise stderr migration notice before running `validate()`. Strict `load(..., migrate=False)` used at ordinary launch time stays strict so unmanaged stale launches still fail closed with setup guidance.

### D9. Alignment and legacy-name governance fixes (`tests/test_alignment.py`, `tools/legacy-names.py`)
Update `NEUTRAL_NAME` in `tests/test_alignment.py` from `SANDBOX_` to `HULL_` (and its self-test from `SANDBOX_COLLIDING` to `HULL_COLLIDING`), update `(?!sandbox-)` to `(?!hull-)` at line 357, and add pre-rename label prefixes (`io.(opencode|claude|codex|antigravity|pi)`) and `*_RUNTIME_TESTS` / `*_TEST_TOOLS_IMAGE` / `*_TEST_STATE_ROOT` patterns to `tools/legacy-names.py`.

## Risks / Trade-offs

- **[`guard.c` change triggers guard binary rebuild & qualification invalidation]** → Expected; update `GUARD_REVISION` only if the ABI/contract requires it (or keep `abi3-seccomp-mux-v2` since `guard.sha256` already invalidates stale qualification automatically) and re-run guard/qualification tests.
- **[`relay.py` double-fork signal/exit handling]** → Ensure PID 1 (`guard.c`) tracks the application PID (not the detached relay helper) for exit status forwarding and signal delivery, and reaps the relay worker on application exit.
- **[Expanding `legacy-names.py` will flag live legacy symbols in downstream wrappers upon adoption]** → Intentional: surfaces real bugs like `hull-slate/tests/test_runtime.py:590` (`io.opencode`) so they are fixed cleanly during adoption.
- **[`0o022` check on input recipes]** → Compatible with `0o644` recipes produced by `rocky9-systemd-toolchain/build.sh` and `al2023-systemd-toolchain/build.sh`, while rejecting group/world-writable recipes and hardlinks from the workspace.
