# Design: Storage Classes Foundation

## Context

See `proposal.md` for motivation and scope, and `specs/storage-classes/spec.md` plus the eight modified capability specs for normative requirements. Several existing invariants in `hull-core` constrain how the four storage classes (`persistent`, `cache`, `scratch`, `memory`) can be realized without weakening confinement or breaking cross-platform contracts:

1. **Unchanged `hull-egress-guard` (`network/guard.c`)**: Restricted sessions run a static C guard that verifies via `fstatfs` (`GUARD_TMPFS_MAGIC = 0x01021994`) and `/proc/self/mountinfo` that `/tmp`, `/run`, and `/var/tmp` are `tmpfs` with no nested mounts other than `/run/.containerenv`, `/run/hull-egress`, and read-only `tmpfs` `/run/secrets`. Landlock grants `MAKE_SOCK` exclusively on those three hierarchies (`network/guard_landlock.h`). Moving `/tmp` or `/var/tmp` off `tmpfs` would break guard invariants and alter the threat model.
2. **Python-free unrestricted mode (`shared-launcher`)**: `launcher/core.sh` MUST launch unrestricted sessions with `<P>_TOOLCHAINS=0` using only Bash, Podman, and GNU coreutils (`readlink`, `sha256sum`, `stat`, `findmnt`, `mktemp`, `sort`). All cache keying, worktree resolution, scratch allocation, mount sorting, and crash reconciliation must therefore live in pure Bash.
3. **Egress `session_dir` and `release_stage` invariants**:
   - `network/control.py` (`snapshot`) and `setup/netlog.py` (`running` / `retain`) require an active mirror/provider `session_dir` to reside directly under `<P>_NETWORK_RUNTIME_DIR/session.<token>` so proxy artifacts stay outside agent mounts and `os.rename()` moves `logs/traffic.jsonl` atomically into `<runtime>/netlog/<key>/`.
   - `network/session.py` (`release_stage`) requires `release_stage` to reside beside `args.installation` (`.<name>-session.<12>`) on the installation's verified executable filesystem so the staged guard binary executes even if `$HOME` or `$XDG_STATE_HOME` is mounted `noexec`.
4. **Qualification probe isolation (`network/qualify.py`, `network/session.py`)**: Qualification invokes the wrapper with a stripped environment where `HOME` is set to `<phase>/home` and `XDG_CACHE_HOME` / `XDG_STATE_HOME` are unset, and `network/session.py:offline_fixture_state()` validates that every `--writable` path passed to offline probe preparation belongs strictly to the disposable fixture phase.
5. **Shared-code neutrality (`tests/test_alignment.py`)**: Shared directories (`launcher/`, `network/`, `setup/`) and shared tests must never contain agent identifiers, except `setup/family-paths.json`, which `FamilyTableAlignment` compares against every sibling checkout present beside `hull-core`.

## Goals / Non-Goals

**Goals:**
- Realize the four storage classes (`persistent`, `cache`, `scratch`, `memory`) cleanly in `hull-core`'s shared launcher, profile schema, setup, and qualification code without changing `network/guard.c`.
- Prevent cross-project and cross-state-profile cache poisoning for all agent-writable guest caches (`/hull-cache`, isolated `.cache`/`.npm`, and profile `cache_dirs`).
- Replace the 512 MiB `tmpfs` ephemeral `/hull-home` and host `/tmp` non-egress `session_dir` with crash-reconciled native Linux guest scratch, and provide an executable `/hull-scratch` mount (`HULL_SCRATCH_DIR`) off the host workspace.
- Shrink `MEMORY` `tmpfs` caps to `/tmp` 128 MiB, `/var/tmp` 64 MiB, `/run` 32 MiB.
- Provide declarative `native.cache_dirs`, `native.scratch_dirs`, mount-depth sorting, and centralized read-only `<P>_AGENTS_DIR=1` so downstream hulls can drop ad-hoc hooks and slow host mounts on adoption.
- Fix `network/qualify.py:writable(env)` host-sandbox resolution and `setup/setup.py:container_labels()` SELinux coverage.

**Non-Goals:**
- Moving `network/mirror_cache.py` to a cross-session shared proxy cache `[2A]` (deferred to follow-up Change 2: `trusted-mirror-cache`).
- Adding guest VM disk pruning, `--hull-cache list|prune`, or macOS per-VM `known_hosts` hygiene (deferred to follow-up Change 3: `guest-storage-hygiene`).
- Editing sibling wrapper repositories (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz`, `hull-slate`) or toolchain kit recipes (`go`, `jvm`, `node`, `python`, `rust`) (deferred to follow-up Changes 4 and 5).
- Modifying `network/guard.c`, `network/guard_landlock.h`, or `network/guard_seccomp.h`.

## Decisions

### D1: Four-class storage layout, native guest roots, and pure-Bash project keying

```
Storage class   Backing location (Podman Machine / native Linux)        Container target(s)            Lifetime
-------------   ------------------------------------------------------  -----------------------------  -------------------------
persistent      <host_root>/<wrapper>/{config,state} (or ~/.config/..)  /hull-home/.config/.. or home  Host; survives VM reset
                <host_root>/shared/{<dir>,mirrors,acl,toolchains}       /hull-home/<dir>               Host; survives VM reset
                <host_root>/shared/.agents (or ~/.agents)               /hull-home/.agents (:ro)       Host; survives VM reset
                <workspace>                                             <workspace> (:rw)              Host; survives VM reset

cache [2A]      ~/.local/share/hull-toolchains/                         /toolchains (:ro,nosuid,nodev) Guest; survives session
cache [2B]      ${XDG_CACHE_HOME:-$HOME/.cache}/hull/projects/          /hull-cache (:rw,noexec)       Guest; survives session
                  <proj-hash>/<state-scope>/
                    shared/                                             /hull-cache
                    home-cache/  (isolated mode)                        /hull-home/.cache (:rw,noexec)
                    home-npm/    (isolated mode)                        /hull-home/.npm (:rw,noexec)
                    dirs/<escaped-rel>/ (profile cache_dirs)            /hull-home/<rel> (:rw,[no]exec)

scratch         ${XDG_STATE_HOME:-$HOME/.local/state}/hull/scratch/     (removed on exit / reconciled) Guest; per-session
                  session.<token>/
                    owner                                               (host launcher identity file)
                    home/        (shared & readonly modes)              /hull-home (:rw,[no]exec,Z)
                    work/                                               /hull-scratch (:rw,exec,Z)
                    scratch-dirs/<escaped-rel>/                         /hull-home/<rel> (:rw,noexec,Z)
                    readonly-cache/{shared,dirs/...}/ (READONLY_STATE)  /hull-cache, cache_dirs (:Z)
                    session/     (when egress_enabled == 0)             (host staging only)

memory          kernel tmpfs                                            /tmp (128m), /var/tmp (64m),   RAM; per-session
                                                                        /run (32m), /dev/shm:ro,
                                                                        /run/secrets:ro
```

**Native-storage enforcement**: Both guest roots (`${XDG_CACHE_HOME:-$HOME/.cache}/hull/projects` and `${XDG_STATE_HOME:-$HOME/.local/state}/hull/scratch`) are validated in `launcher/core.sh` via `path_fstype` (reading `findmnt -n -o FSTYPE -T`) and rejected before container creation if their resolved mount fstype is a host-share filesystem (`virtiofs`, `drvfs`, `9p`, `vboxsf`, `fuse.osxfs`) or if they overlap `workspace_mount`, any `writable_state`, or `script_dir`. Every directory from the `hull/` root downward is created with `umask 077`, checked non-symlink, caller-owned, and mode `0700`.

**Pure-Bash canonical project key**: `launcher/core.sh` implements `canonical_project_path()` mirroring `setup/acl.py:70-108` without calling `git` or `python3`:
- Start from physical `workspace` (already resolved via `pwd -P`).
- Walk upward checking `.git`: skip symlinks; stop on a `.git` directory (main repo); on a regular `.git` file (<= 4096 bytes), read the first line, require `gitdir: <path>`, resolve `admin` via `readlink -f`, read regular files `$admin/gitdir` and `$admin/commondir` (<= 4096 bytes, non-symlink), resolve `common`, and verify `readlink -f "$back" == "$marker"`, `common` ends in `/.git`, and `admin`'s parent equals `$common/worktrees`. Only when all checks hold does it rewrite the canonical path to `${common%/.git}${relative:+/$relative}`.
- Compute `project_hash=$(printf '%s' "$canonical_project" | sha256sum | cut -d' ' -f1)`.
- Compute `state_scope`: `"shared"` when `state_dir` is empty; otherwise `"isolated-$(printf '%s' "$state_dir" | sha256sum | cut -d' ' -f1)"`.
- A shared unit test compares `launcher/core.sh`'s `canonical_project_path` + `project_hash` directly against `setup/acl.py:project_path` + `project_key` across normal repos, linked worktrees, subdirectories of linked worktrees, symlinked `.git`, forged one-way `.git`, and non-Git directories so the two implementations can never drift.

*Alternative considered*: Invoking `python3 -I setup/acl.py` for project hashing. Rejected because `shared-launcher` requires unrestricted mode with `<P>_TOOLCHAINS=0` to work with no host Python 3.

### D2: Keeping `guard.c` unchanged while shrinking `tmpfs` and adding `/hull-scratch`

- Container `tmpfs` mounts shrink from `/tmp` 512m + `/var/tmp` 512m + `/hull-home` 512m + `/run` 32m (up to 1568 MiB RAM exposure) to `/tmp` 128m + `/var/tmp` 64m + `/run` 32m (224 MiB ceiling, an 85%+ reduction in tmpfs exposure).
- `TMPDIR` remains unset (defaulting to `/tmp`) so tools creating Unix sockets or pipes in `TMPDIR` stay inside Landlock's `MAKE_SOCK`-permitted `tmpfs` hierarchy.
- Ephemeral `/hull-home` (in shared and read-only state modes) moves from `--tmpfs` to `--volume "$scratch_dir/home:$AGENT_HOME:rw,nosuid,nodev,$temporary_exec[,Z]"`. Because `$scratch_dir/home` is a freshly created empty directory, bind-mounting it over `$AGENT_HOME` guarantees zero image copy-up without needing `notmpcopyup`, and preserves `AGENT_EXEC_TMP` semantics.
- `/hull-scratch` is mounted from `$scratch_dir/work` with `rw,nosuid,nodev[,Z]` (explicitly omitting `noexec` so compiled Go/test binaries execute cleanly off the host workspace — Option B1) and exported as `HULL_SCRATCH_DIR=/hull-scratch`.
- Because Linux bind mounts inherit `noexec` from their underlying mount when the host filesystem itself is mounted `noexec`, `launcher/core.sh` inspects `findmnt -n -o OPTIONS -T "$scratch_dir/work"`; if `,noexec,` is present, it emits a single clear warning naming `/hull-scratch` and continues rather than failing startup.
- `/hull-cache` is mounted with `rw,nosuid,nodev,noexec` (exported as `HULL_CACHE_DIR=/hull-cache`), ensuring downloaded archives/packages cached in `/hull-cache` can never be executed directly.

*Alternatives considered*:
- Replacing `/tmp` or `/var/tmp` with guest bind mounts and modifying `guard.c` (`GUARD_TMPFS_MAGIC`). Rejected because `guard.c` enforces `tmpfs` specifically for Landlock `MAKE_SOCK` containment and avoids widening Landlock socket permissions onto persistent guest filesystems.
- Mounting `/hull-scratch` `noexec`. Rejected because Go compilation (`GOTMPDIR`), Rust build scripts, and Hull's own stub-based tests (`HULL_TEST_TMPDIR`) require executing ephemeral binaries off the host workspace.

### D3: Anti-cache-poisoning isolation, isolated home overlays, and `READONLY_STATE=1`

- **Cross-project and cross-state isolation**: Agent-writable cache (`[2B]`) is strictly scoped to `<project-hash>/<state-scope>/`. Two different projects never share `/hull-cache` or profile `cache_dirs`; two different `<P>_STATE_DIR` profiles on the same project never share cache with each other or with shared mode.
- **Same-project sharing across hulls**: Different Hull wrappers running in the same canonical project and `shared` state scope share `<project-hash>/shared/shared/` (`/hull-cache`), which intentionally lets toolchains (`go`, `maven`, `npm`, `pip`, `cargo`) reuse warm downloads across hulls within the same trust boundary (same project). Profile-declared `cache_dirs` live under `<project-hash>/<state-scope>/dirs/<escaped-path>/` (or per-wrapper when needed; keying by `<escaped-path>` inside `<project-hash>/<state-scope>/dirs/` is already unique per tool path such as `.local/share/acli` vs `.cache/opencode` and still strictly isolated by project and state scope).
- **Isolated-mode overlays**: When `<P>_STATE_DIR` is active and `<P>_READONLY_STATE=0`, `launcher/core.sh` mounts:
  - `<cache_root>/home-cache` -> `/hull-home/.cache:rw,nosuid,nodev,noexec`
  - `<cache_root>/home-npm` -> `/hull-home/.npm:rw,nosuid,nodev,noexec`
  Because mount ordering places `/hull-home` (depth 1) before `/hull-home/.cache` and `/hull-home/.npm` (depth 2), writes to `~/.cache` and `~/.npm` land on native guest cache storage instead of host `<P>_STATE_DIR`. Note: pre-existing `.cache` / `.npm` subdirectories under `<P>_STATE_DIR` are safely shadowed (not deleted), while mountpoint directories `.cache` and `.npm` are created privately inside `$state_dir` if absent (with the same symlink-escape check used for `$AGENT_CONFIG_HOME` and `AGENT_SHARED_DIRS`).
- **`READONLY_STATE=1` substitution**: When `<P>_READONLY_STATE=1`, the launcher MUST NOT touch or expose persistent project cache as writable. Instead, `/hull-cache` binds `$scratch_dir/readonly-cache/shared` (`rw,nosuid,nodev,noexec[,Z]`) and each profile `cache_dirs` entry binds `$scratch_dir/readonly-cache/dirs/<escaped-path>` (`rw,nosuid,nodev,[no]exec[,Z]`).

### D4: Declarative `native.cache_dirs`, `native.scratch_dirs`, and mount-depth sorting

- **Profile schema (`network/agent_profile.py`)**:
  - `native.cache_dirs` (optional list, default `[]`): each item is an object `{"path": "<rel>", "exec": <bool>}` (`exec` optional, default `false`, no unknown keys).
  - `native.scratch_dirs` (optional list, default `[]`): each item is a `<rel>` string.
  - Validation rules for `<rel>`: normalized home-relative path (`^[A-Za-z0-9._+-]+(?:/[A-Za-z0-9._+-]+)*$`), no leading `/`, no empty/`.`/`..` segments, no `:`, CR, LF, NUL; cannot be `.agents` or equal to `native.config_home` or any `native.shared_dirs` entry; no duplicate paths within `cache_dirs`, within `scratch_dirs`, or between `cache_dirs` and `scratch_dirs`. (Parent/child nesting such as `shared_dirs: [".local/share/opencode"]` with `scratch_dirs: [".local/share/opencode/log"]` IS explicitly allowed!)
- **Launcher part (`agent/launcher.sh`)**:
  - `AGENT_CACHE_DIRS=()` encodes entries as `<path>:exec` or `<path>:noexec` (plain Bash array, easy to parse without Python and strictly checked by `tests/test_alignment.py:expected_agent_part()`).
  - `AGENT_SCRATCH_DIRS=()` encodes `<path>` entries as a plain Bash array.
- **Mount-depth sorting (`launcher/core.sh`)**:
  - Collect all bind/tmpfs mounts targeting `$AGENT_HOME` and paths below `$AGENT_HOME/` (ephemeral or isolated `/hull-home`, `config_dir`, `shared_dirs`, isolated `.cache`/`.npm`, `cache_dirs`, `scratch_dirs`, toolchain `state`, `<P>_AGENTS_DIR`, staged CA bundle, and `agent_mounts`) into an indexed list of `(depth, kind, spec)` where `depth` is the count of `/` separators in the normalized destination path (e.g., `/hull-home` = 1, `/hull-home/.cache` = 2, `/hull-home/.cache/opencode` = 3, `/hull-home/.local/share/opencode/log` = 4).
  - Sort stably by ascending `depth` (pure Bash or `LC_ALL=C sort -t$'\t' -k1,1n -s`) before appending `--volume` / `--tmpfs` options to `container_args`.
  - Detect duplicate destination targets across core mounts, `cache_dirs`, `scratch_dirs`, toolchain `state`, and `agent_mounts` and fail closed before container creation.
- **Read-only parent + child `scratch_dirs` edge case**:
  - In `READONLY_STATE=1`, suppose a parent mount (e.g., `/hull-home/.local/share/agent`) is mounted `:ro`, and `AGENT_SCRATCH_DIRS` declares `.local/share/agent/log`. If `<parent_source>/log` does not exist on the read-only source, OCI runtimes (`crun`/`runc`) fail trying to `mkdir` the mountpoint on a read-only bind. Before emitting a `scratch_dirs` (or `cache_dirs`) mount whose target is strictly inside a read-only state mount, `launcher/core.sh` checks `[[ -d "$parent_source/$rel_tail" ]]`: if absent, it skips mounting that child (and logs a notice) without modifying the read-only source!
  - In writable shared/isolated modes, `launcher/core.sh` ensures the child mountpoint exists privately inside the writable parent (after symlink-escape validation) or inside `$scratch_dir/home` when the parent is ephemeral `/hull-home`.

### D5: Centralized `<P>_AGENTS_DIR=1` and host-sandbox exclusions

- Add `'AGENTS_DIR'` to `agent_profile.SUFFIXES` so every wrapper automatically derives `<P>_AGENTS_DIR`, validates reading `cfg_AGENTS_DIR` in `tests/test_alignment.py`, forwards it across macOS (`launcher/macos/entry.py`) and Windows (`launcher/windows/core.ps1`), and documents it in rendered `help/main.txt`.
- Strict activation contract in `launcher/core.sh`:
  - Only exact `cfg_AGENTS_DIR == "1"` activates the mount; unset, empty, `0`, `true`, `yes`, or any other value leaves `/hull-home/.agents` unmounted.
  - Source resolution:
    - If `WRAPPER_HOST_SANDBOX_DIR` is set: `$WRAPPER_HOST_SANDBOX_DIR/shared/.agents`
    - Else (native Linux): `$HOME/.agents`
  - Validation when `cfg_AGENTS_DIR == "1"`:
    - Must exist as an accessible directory (`-d`, `-r`, `-x`); never auto-created.
    - Under `WRAPPER_HOST_SANDBOX_DRVFS=1`, reject if it or any ancestor below `WRAPPER_HOST_SANDBOX_DIR` is a symlink.
    - Resolve physical path (`pwd -P`), check no colon/CR/LF, check SELinux `require_container_label` if `container_labels == 1` (note: on macOS `virtiofs` / Windows `drvfs` with fixed context, `container_accessible` returns true automatically).
    - Mount strictly read-only: `--volume "$agents_source:$AGENT_HOME/.agents:ro,nosuid,nodev"`.
    - Register `/hull-home/.agents` as a core mount target (and in `--mount-target` for restricted preflight) so `agent_mounts` hooks cannot collide with it.
- Host-sandbox writable exclusion:
  - `setup/common.py:allowed_host_sandbox_mount()` already blocks `shared/mirrors`, `shared/toolchains`, and `shared/acl`; add `and not _overlaps_case_aware(target, shared_root / '.agents')`.
  - Mirror the exact same `shared/acl` and `shared/.agents` exclusions in `launcher/macos/guest.py` and `launcher/windows/core.ps1` (`protect_host_sandbox` / PowerShell state-mount overlap checks).

### D6: Scratch reconciliation, `session_dir`/`release_stage` placement, and SELinux policy

- **Owner-tagged scratch root (`scratch_reconcile`)**:
  - `scratch_root=${XDG_STATE_HOME:-$HOME/.local/state}/hull/scratch`
  - Before allocating the current session's scratch dir, `scratch_reconcile()` iterates `$scratch_root/session.*` (skipping symlinks and non-directories):
    - Reads `$entry/owner` (regular non-symlink file containing `<pid>-<start-time>[-<pidns>]`, matching `launcher_identity()` at `launcher/core.sh:1706`).
    - Applies the exact same PID-namespace and live-process check as `engine_reconcile()` (`launcher/core.sh:1721-1751`): if the owner record names a different PID namespace, skip; if `launcher_identity "$owner_pid"` matches the owner record, skip (live session); otherwise `rm -rf -- "$entry"`.
    - If `owner` is absent (crash between `mktemp -d` and writing `owner`), skip directories with mtime < 60s to avoid racing a concurrent launch currently initializing its `owner` file, and reclaim older ownerless directories.
  - Allocate `scratch_dir=$(umask 077; mktemp -d -- "$scratch_root/session.XXXXXXXXXXXX")` and immediately write `launcher_identity "$$"` atomically (`owner.tmp` -> `mv`) to `$scratch_dir/owner`.
  - Register `scratch_dir` removal in `shutdown()` alongside `session_dir` and `release_stage` cleanup.
- **Preserving `session_dir` and `release_stage`**:
  - When `egress_enabled == 1`: `session_dir` stays at `$cfg_NETWORK_RUNTIME_DIR/session.XXXXXXXXXXXX` (unchanged, preserving `control.py` parent verification and `netlog.py` atomic rename onto `runtime/netlog/`).
  - When `egress_enabled == 0`: `session_dir=$scratch_dir/session` (private `0700` dir inside native guest scratch, replacing host `mktemp -d` on `/tmp` `tmpfs` and getting automatic crash reconciliation!).
  - `release_stage` remains beside `args.installation` (`.<name>-session.<12>`), preserving `network/session.py`'s executable filesystem guarantee for the staged guard binary.
- **SELinux policy**:
  - Agent-exclusive scratch bind mounts (`$scratch_dir/home`, `$scratch_dir/work`, `$scratch_dir/scratch-dirs/*`, `$scratch_dir/readonly-cache/*`): append `,Z` when `selinux_enabled == 1` so each container gets private MCS label isolation without touching any host or shared files.
  - Project cache (`$project_cache_dir` and its subdirectories `shared/`, `home-cache/`, `home-npm/`, `dirs/*`): shared across concurrent sessions of the same project/state-scope, so it uses the shared container label (`container_file_t:s0`):
    - On newly created directories (when `container_labels == 1`), `create_private_directory` calls `label_new_directory` before anything is written inside.
    - On pre-existing project cache directories (when `container_labels == 1`), `require_container_label` fails closed without relabeling.
    - During `qualification_probe == 1` (`container_labels == 0`), the probe's cache lies inside disposable `phase/home/.cache/hull/projects/...` exclusive to the probe container, so appending `,Z` when `selinux_enabled == 1` keeps qualification working cleanly on SELinux enforcing hosts.
  - Guided setup (`setup/setup.py:container_labels()`): include existing toolchain state subdirectories under `<shared_dirs_base>/.config/hull-toolchain-state` (when present) and the guest project cache root `${XDG_CACHE_HOME:-$HOME/.cache}/hull/projects` (when present) so `setup --hull-setup` labels them with operator consent alongside state directories and the toolchain library.

### D7: `toolchain-state` Schema-3 breaking change & `family-paths.json`

- In `setup/toolchains.py`:
  - Change `STATE_PREFIXES` from `('.config/', '.local/share/', '.local/state/', '.cache/')` to `('.config/', '.local/share/', '.local/state/')`.
  - When a Schema-3 recipe declares a path starting with `.cache/`, raise a targeted `SetupError` explaining that `.cache/` is excluded from host persistent `state` and caches belong under `HULL_CACHE_DIR` (`/hull-cache`).
  - Explicitly reserve `.agents`, `.cache`, `.npm`, the running profile's `cache_dirs` and `scratch_dirs`, and all `cache_dirs` / `scratch_dirs` from `setup/family-paths.json` in `reserved_paths()`.
- In `setup/family-paths.json` and `tests/test_alignment.py`:
  - Add `"cache_dirs": []` and `"scratch_dirs": []` to each product object in `setup/family-paths.json` (kept empty for all products in Change 1 so `FamilyTableAlignment` stays green against all un-migrated sibling checkouts; Change 4 will populate them alongside sibling adoption).
  - Update `tests/test_alignment.py:product_paths()` and `family_differences()` to read `native.cache_dirs` (`.path`) and `native.scratch_dirs` from every checkout's `agent/profile.json` and verify exact match with `setup/family-paths.json`.

### D8: Fixing `network/qualify.py:writable(env)` and preflight `--writable` / `--mount-target`

- `network/qualify.py:writable(env)` currently hardcodes `Path.home() / PROFILE.config_home` and `Path.home() / shared`, ignoring `WRAPPER_HOST_SANDBOX_DIR`. Refactor it to use `setup/common.py`'s `default_config_dir(env)` and `shared_dirs_base(env)` (the same source of truth already used by `setup/common.py:writable_mounts()`), and never include `shared/.agents`.
- In `launcher/core.sh` restricted preparation (`network_inputs`):
  - Pass `--mount-target /hull-cache`, `--mount-target /hull-scratch`, plus `/hull-home/.agents` (when active), `/hull-home/.cache` and `/hull-home/.npm` (in isolated mode), and every `cache_dirs` / `scratch_dirs` target.
  - Pass all agent-writable guest cache and scratch bind sources (`$scratch_dir/home`, `$scratch_dir/work`, `$project_cache_dir`, `cache_dirs` and `scratch_dirs` sources) via `--writable` so `control.py` verifies none of them overlaps the installation, policy, egress runtime, or qualification report directory.
- In `network/session.py:offline_fixture_state(phase, writable)`:
  - Allow the probe's disposable guest cache and scratch bind directories strictly inside `phase / 'home' / '.cache' / 'hull' / 'projects'` and `phase / 'home' / '.local' / 'state' / 'hull' / 'scratch'` (verifying each is a canonical, fresh, caller-owned `0700` directory with no symlinks), while still rejecting any unexpected path outside `phase`.

## Risks / Trade-offs

- **Unbounded guest disk usage from `/hull-scratch` and `/hull-cache`** -> Moving caches and scratch off `tmpfs` eliminates RAM pressure and cgroup OOMs, at the cost of guest VM disk usage if a session writes gigabytes of scratch or accumulates caches across many projects. *Mitigation*: `scratch_reconcile()` guarantees crash-orphaned scratch directories are reclaimed automatically; follow-up Change 3 (`guest-storage-hygiene`) will add cache inspection/pruning (`--hull-cache list|prune`) and size hygiene.
- **Linux hosts with `noexec` on `$HOME` or `$XDG_STATE_HOME`** -> Linux bind mounts inherit `noexec` from their source mount, so `/hull-scratch` cannot override a `noexec` parent filesystem. *Mitigation*: `launcher/core.sh` detects `noexec` via `findmnt` and prints a clear warning (pointing to `XDG_STATE_HOME` on an executable native filesystem) without blocking sessions that do not execute from `/hull-scratch`; `release_stage` remains beside the installation so restricted guard execution is unaffected.
- **Podman `--volume ...:noexec` / `exec` option portability across Podman 4.3, 4.9, and 5.x/6.x** -> Older Podman versions or `tests/fake_podman.py` might parse `--volume` option lists strictly. *Mitigation*: Verify option handling in `tests/fake_podman.py` and in real rootless Podman runtime tests (`--wrapper`, `""`, `--network`, `--qualification`) during validation; avoid passing bare `exec` on `--volume` (omit `noexec` when executable, matching OCI/Podman defaults, while passing explicit `noexec` when non-executable).
- **`READONLY_STATE=1` with `scratch_dirs` nested under a read-only parent bind** -> If the child directory does not exist inside the read-only source, container creation would fail on `mkdir`. *Mitigation*: Explicitly check existence on the read-only parent before emitting the child mount and skip cleanly with a notice rather than mutating the read-only source.
- **Breaking Schema-3 `toolchain-state` `.cache/` removal** -> Any custom Schema-3 toolchain recipe currently listing `.cache/...` in `state` will fail `add`/`check`. *Mitigation*: No official Hull toolchain kit currently puts `.cache/` in `state` (only `openspec` uses Schema 3, with `.config/openspec`, `.local/share/openspec`, `.local/state/openspec`); the error message explicitly directs authors to `HULL_CACHE_DIR` (`/hull-cache`), and upgrade documentation already notes shared-store compatibility.
- **Sibling transition window (`hull-quartz` `.agents`)** -> Until sibling hulls adopt the new reference tag in Change 4, `hull-quartz` still lists `.agents` in its own `shared_dirs`. *Mitigation*: `setup/family-paths.json` keeps current sibling entries intact in Change 1 so `FamilyTableAlignment` remains green; when `hull-quartz` adopts the tag in Change 4, it drops `.agents` from `shared_dirs` and uses centralized `<P>_AGENTS_DIR=1` read-only instead.

## Migration Plan

1. **Change 1 (`hull-core`, this change)**: Implement and validate the four-class storage foundation, profile schema extensions, pure-Bash project cache/scratch lifecycle, centralized `<P>_AGENTS_DIR=1`, Schema-3 `.cache/` restriction, `qualify.py` + `setup.py` fixes, docs templates, and tests entirely inside `hull-core`. Publish a new reference tag once validated.
2. **Follow-up Changes 2 & 3 (`hull-core`)**: Independently build `[2]` cross-session trusted mirror cache (`[2A]`) and `[3]` guest storage hygiene/pruning commands on top of this foundation.
3. **Follow-up Change 4 (6 sibling hulls)**: Propagate the reference tag to `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz`, and `hull-slate`, migrating `.local/share/acli` (`hull-opal`) and `.cache/opencode` (`hull-slate`) to `cache_dirs` (`exec: true`), `.local/share/opencode/log` (`hull-slate`) to `scratch_dirs`, and replacing per-hull `.agents` hooks (and `hull-quartz` RW `.agents` + `HULL_QUARTZ_GITCONFIG`) with centralized `<P>_AGENTS_DIR=1`.
4. **Follow-up Change 5 (5 language toolchain kits)**: Update `go`, `jvm` (`maven3.9`), `node`, `python`, and `rust` recipes to target `HULL_CACHE_DIR` (`/hull-cache`) and `HULL_SCRATCH_DIR` (`/hull-scratch`).
5. **Rollback**: Because managed installations retain previous releases atomically (`~/.local/lib/<name>/releases/`), reverting to a prior release restores prior mount behavior immediately without touching host persistent data under `<host_root>` or workspace files. Any guest directories created under `~/.cache/hull/projects/` and `~/.local/state/hull/scratch/` are harmlessly ignored by older releases and can be removed directly.
