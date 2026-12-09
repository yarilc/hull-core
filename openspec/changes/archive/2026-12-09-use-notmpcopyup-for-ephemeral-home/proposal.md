# Proposal

## Why

In shared-state and read-only-state modes, `launcher/core.sh` mounts the ephemeral session home (`$AGENT_HOME`) with `--tmpfs` without `notmpcopyup`. Because Podman defaults to `tmpcopyup`, any files or directories accidentally left under `/hull-home` in a wrapper's runtime image layer during build are copied into the runtime tmpfs with their image-layer ownership and permissions (for example, `drwx------ root:root` `/hull-home/.config` created by build-time CLI checks). Under `--userns=keep-id`, non-root sessions then fail with `Permission denied` when traversing that directory to reach nested writable bind mounts such as `/hull-home/.config/acli` or `/hull-home/.config/hull-core`.

## What Changes

- Add `notmpcopyup` to the ephemeral home `--tmpfs` mount in `launcher/core.sh` so the ephemeral home always starts empty instead of copying image-layer content into the runtime tmpfs.
- Update the `container-isolation` specification (`Ephemeral constrained temporary storage`) and `docs/launcher-contract.md` to require `notmpcopyup` on the ephemeral home mount.
- Update launcher unit tests (`tests/test_launcher.py`) and add real-engine runtime verification (`tests/test_runtime.py`) covering empty ephemeral home startup and traversal to nested mounts under `$AGENT_HOME`.

## Capabilities

### New Capabilities

### Modified Capabilities

- `container-isolation`: Require the ephemeral home tmpfs mount to disable Podman copy-up (`notmpcopyup`) so image-layer files or root-owned directories under `$AGENT_HOME` are never copied into the runtime session home.

## Impact

- **Shared launcher code:** `launcher/core.sh` (`core_mounts_image` -> `home_mount`). Because `launcher/core.sh` is part of the shared launcher core propagated to sibling wrappers, downstream wrappers inherit the fix on their next reference adoption.
- **Documentation & specs:** `openspec/specs/container-isolation/spec.md`, `docs/launcher-contract.md`, and `docs/validation.md`.
- **Tests:** `tests/test_launcher.py` (exact `--tmpfs` mount option assertions for both `noexec` and `exec_tmp` profiles) and `tests/test_runtime.py` (real-engine verification).
- **Compatibility:** `notmpcopyup` is already used by `tests/test_guard.py` and supported across rootless Podman 4/5/6; no wrapper relies on image-layer files being copied into `/hull-home` (isolated-state mode replaces `/hull-home` with a host bind mount anyway).
- **Out of scope:** Propagating this change to sibling wrappers (handled by a separate reference tag/propagation step) and wrapper-specific `Containerfile` cleanups (handled in each wrapper repository, such as `hull-opal`).
