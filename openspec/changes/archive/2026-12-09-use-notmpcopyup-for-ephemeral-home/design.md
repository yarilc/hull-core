# Design

## Context

See `proposal.md` for motivation. In `launcher/core.sh` (`core_mounts_image`), whenever a session uses shared state or read-only state (`[[ -z "$state_dir" ]] || ((readonly_state))`), the launcher constructs:

```bash
home_mount=(--tmpfs "$AGENT_HOME:rw,nosuid,nodev,$temporary_exec,size=512m,mode=1777")
```

Podman enables `tmpcopyup` by default on `--tmpfs` mounts. If an image layer contains directories or files under `/hull-home` (for instance, `drwx------ root:root /hull-home/.config` created by build-time CLI checks running as `root` with `HOME=/hull-home`), Podman copies them into the runtime tmpfs before mounting nested state binds (such as `/hull-home/.config/acli` or `/hull-home/.config/hull-core`). Under `--userns=keep-id --user "$caller_uid:$caller_gid"`, the non-root session user cannot traverse a `0700 root:root` parent directory, causing `Permission denied` on the nested writable bind mount.

`tests/test_guard.py` already mounts the ephemeral home with `notmpcopyup` (`--tmpfs <AGENT_HOME>:rw,nosuid,nodev,exec,notmpcopyup,size=64m,mode=1777`) specifically to prevent image-layer caches from being copied up.

## Goals / Non-Goals

**Goals:**
- Ensure every ephemeral home tmpfs created by `launcher/core.sh` starts empty (`notmpcopyup`) regardless of what files or directories exist under `$AGENT_HOME` in the container image layer.
- Preserve all existing security and isolation controls (`rw`, `nosuid`, `nodev`, `$temporary_exec`, `size=512m`, `mode=1777`, Landlock/seccomp guard compatibility).
- Update contract documentation and automated tests (unit and real-engine runtime) to lock in the option.

**Non-Goals:**
- Modifying `/tmp`, `/run`, or `/var/tmp` tmpfs mounts (those paths are standard system directories; only the ephemeral `$AGENT_HOME` carries nested user state mounts and image-build `$HOME` leftovers).
- Changing how `crun` sets ownership/mode on newly synthesized intermediate mount-point directories (`0755 root:root`): `0755` is already traversable by the non-root caller to reach nested writable mounts, and making intermediate directories world-writable is unnecessary.
- Propagating the updated `launcher/core.sh` to sibling wrappers in this change (handled by reference tagging and `tools/propagate.py`).

## Decisions

### Decision 1: Add `notmpcopyup` to `home_mount` in `launcher/core.sh`

Change `home_mount` in `launcher/core.sh` (`core_mounts_image`) to:

```bash
home_mount=(--tmpfs "$AGENT_HOME:rw,nosuid,nodev,$temporary_exec,notmpcopyup,size=512m,mode=1777")
```

**Rationale:**
- `notmpcopyup` is a Podman-level option consumed when preparing the tmpfs; it is not passed to the kernel `mount(2)` syscall, so `/proc/self/mountinfo` and the restricted-mode Landlock/seccomp guard (`network/guard.c`) remain unaffected.
- Verified with rootless Podman (`crun`): with `notmpcopyup`, `/hull-home` starts empty and `crun` creates missing intermediate mount-point directories such as `/hull-home/.config` as `0755 root:root`, allowing `uid=1000` to traverse into nested bind mounts like `/hull-home/.config/acli`.
- Matches the exact option ordering already established in `tests/test_guard.py` (`rw,nosuid,nodev,<exec|noexec>,notmpcopyup,size=...,mode=1777`).

**Alternatives considered:**
- *Rely solely on every wrapper's `Containerfile` cleaning `/hull-home`*: Brittle. Any future build step running a tool with `HOME=/hull-home` (e.g. `acli`, `npm`, `opencode`) silently reintroduces the failure. Cleaning `/hull-home` in wrapper Containerfiles remains good hygiene, while `notmpcopyup` enforces the boundary in the shared launcher for every wrapper.
- *Use `--mount type=tmpfs,...,tmpcopyup=false`*: Podman's `--tmpfs` flag already supports `notmpcopyup` directly and keeps the existing `launcher/core.sh` and `tests/test_launcher.py` structure uniform.

### Decision 2: Keep `notmpcopyup` scoped to `home_mount` and update exact launcher tests

Update `docs/launcher-contract.md` (temporary mount modes L7) and `tests/test_launcher.py` (`expected` `--tmpfs` assertions for both default `noexec` and `native.exec_tmp=true` profiles). Add a real-engine check in `tests/test_runtime.py` confirming that in shared-state mode the ephemeral `/hull-home` contains only expected session mounts/directories and that nested configuration under `/hull-home/.config/hull-core` is accessible and writable by the non-root caller.

## Risks / Trade-offs

- **Risk: Downstream wrappers relying on image-baked files in `/hull-home`** -> Mitigation: Isolated-state mode (`HULL_*_STATE_DIR`) already bind-mounts a host directory over `/hull-home`, hiding any image-layer content; therefore no wrapper can depend on image-baked files under `/hull-home`. All inspected wrappers (`hull-core`, `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz`, `hull-slate`) expect an empty `/hull-home`.
- **Risk: Guard or qualification regression** -> Mitigation: `notmpcopyup` is handled by Podman before container execution and does not alter kernel mount flags inspected by `network/guard.c`; existing `tests/test_guard.py` already runs with `notmpcopyup`. Qualification code digest is unchanged because `launcher/core.sh` is outside `network/` guard code (verify with `tests/test_launcher.py` and `tests/test_qualification.py`).
- **Trade-off: Synthesized intermediate parent directories remain `0755 root:root`** -> Acceptable: `crun` creates `/hull-home/.config` as `0755 root:root` when mounting a nested path such as `/hull-home/.config/acli`, which grants traversal (`r-x`) to the declared nested bind mount while preventing undeclared writes directly to `.config` unless explicitly mounted.
