# Design

## Context

See `proposal.md` for motivation and scope, and `specs/` for the normative requirements.

After `storage-classes-foundation` and `trusted-mirror-cache`, every Hull session places non-persistent working data in four native Linux guest buckets:

1. **Agent-writable project caches**: `${XDG_CACHE_HOME:-$HOME/.cache}/hull/projects/<project-hash>/<state-scope>/{shared,home-cache,home-npm,dirs/<key>}` (cross-session, unbounded across projects).
2. **Trusted cross-session mirror cache**: `${XDG_CACHE_HOME:-$HOME/.cache}/hull/mirror/{entries/<shard>/<sha256>.obj,.gc.lock}` (cross-session, auto-bounded to 2 GiB / 4096 entries / 7-day TTL on write).
3. **Per-session guest scratch**: `${XDG_STATE_HOME:-$HOME/.local/state}/hull/scratch/session.<token>/{owner,work,home,scratch-dirs,readonly-cache}` (removed on normal/signal exit; crash-reconciled on launch).
4. **Retained egress traffic logs**: `${<P>_NETWORK_RUNTIME_DIR:-$HOME/.local/state/<state_name>}/netlog/<project-hash>/{<timestamp>-session.<token>.jsonl,active/session.<token>}` (auto-capped to 10 sessions × 5 MiB per project).

Constraints that shape this design:
- `launcher/core.sh` must remain pure Bash + GNU coreutils for unrestricted sessions without host Python 3 (`shared-launcher` spec).
- Shared modules (`setup/`, `network/`, `launcher/`) must contain zero agent identifiers and pass `tests/test_alignment.py`, Python 3.9+ compatibility, ShellCheck, and PSScriptAnalyzer (ASCII + LF for `.ps1`).
- Agent containers must never be able to forge project metadata, escape cache deletion via symlinks, or poison cross-project state.
- On SELinux-enforcing guests (such as Apple Silicon Podman Machine), top-level roots (`hull/projects`, `hull/mirror`, `hull/scratch`) carry `container_file_t:s0` labels and `0700` permissions that must survive pruning without relabeling drift.
- Go module caches and similar tools create read-only files (`0444`) and read-only directories (`0555`) inside agent-writable project caches.

## Goals / Non-Goals

**Goals:**
- Provide one shared host management command (`--hull-cache`) across Linux, macOS, and Windows that inspects (`list [--json]`) and manually prunes (`prune ...`) all four Hull-managed guest storage buckets.
- Require explicit prune targets (fail-safe on bare `prune`), support `--dry-run` and `--json`, and protect live sessions across all buckets (`projects`, `mirror`, `scratch`, `netlog`).
- Keep metadata completely outside container mounts and keep `launcher/core.sh` breadcrumb writes pure Bash/coreutils.
- Support read-only tool caches (such as `0555` Go module directories) and untrusted symlinks inside project caches during accounting and deletion without TOCTOU traversal.
- Serve `--hull-cache help` / `--hull-cache --help` offline on all platforms without Python, Podman, WSL, or starting a Podman Machine.

**Non-Goals:**
- Automatic launch-time eviction of warm project caches (mirror, scratch, and netlog retain their existing automatic bounds; project cache pruning is strictly manual).
- Managing or pruning Podman container images, layers, volumes, or builder cache (owned by setup, toolchains, and operator `podman` commands).
- Modifying `network/guard.c`, `guard_landlock.h`, `guard_seccomp.h`, or container mount topology.
- Propagating changes to sibling wrapper repositories (deferred to Change 4).

## Decisions

### D1. Launcher-only metadata outside container mounts (pure Bash in `launcher/core.sh`)

To let `--hull-cache list` show readable project paths, detect deleted workspaces (`--orphaned`), report last-used age (`--older-than`), and skip project caches mounted by live sessions without trusting any container-writable data:

- Inside `core_guest_storage_prepare()` (only when `readonly_state == 0`):
  - **Project breadcrumb**: write `${XDG_CACHE_HOME:-$HOME/.cache}/hull/projects/<project-hash>/.project` atomically (`umask 077`, write `.project.tmp.$$`, `mv -f` to `.project`) with two LF-terminated lines:
    1. UTC epoch seconds (`$(date +%s)`)
    2. `$canonical_project` (canonical workspace path; already validated to contain no `\n` or `\r`)
  - **Active cache reference**: write `${XDG_STATE_HOME:-$HOME/.local/state}/hull/scratch/session.<token>/cache-ref` atomically (`umask 077`, `.cache-ref.tmp` -> `cache-ref`) containing one line: `<project_hash> <state_scope>`.
- **Isolation guarantee**: Containers only ever bind-mount subdirectories (`<project-hash>/<state-scope>/{shared,home-cache,home-npm,dirs/<key>}` and `session.<token>/{work,home,scratch-dirs,readonly-cache}`). Neither `<project-hash>/` nor `session.<token>/` is mounted into any container, so untrusted session code can neither read `.project` nor forge `.project` or `cache-ref`.
- **Read-only state guarantee**: Under `<P>_READONLY_STATE=1`, persistent project caches are not mounted, so neither `.project` nor `cache-ref` is written or touched.
- **Backward compatibility**: Pre-existing `hull/projects/<hash>/` directories without `.project` remain valid; `list` displays `(unknown)` for their path, falls back to directory `mtime` for age, and `--orphaned` never deletes entries without a verified `.project` path.
- *Alternative considered*: Recording project paths in a central SQLite/JSON index file under `~/.cache/hull/index.json`. Rejected because concurrent session launches in pure Bash would need cross-process file locking and JSON escaping without Python 3, violating `shared-launcher`'s pure Bash/coreutils requirement. Per-project atomic `.project` files and per-session `cache-ref` files are lock-free and trivial in Bash.

### D2. Shared host module (`setup/cache.py`) and explicit-target CLI grammar

Add `setup/cache.py` following the exact module structure of `setup/acl.py` and `setup/netlog.py` (no agent identifiers, `SetupError` -> exit 1 with `PROFILE.message_prefix`, `USAGE` mentioning `help`):

```text
--hull-cache list [--json]
--hull-cache prune <target...> [--older-than <days>] [--dry-run] [--json]
--hull-cache help | --help
```

- **Target selectors** (combinable):
  - `--project`: current project's agent-writable cache (`hull/projects/<current-hash>/`), using `project_key(project_path(Path.cwd()))` reused from `setup/acl.py` (resolves linked Git worktrees without running `git`).
  - `--all-projects`: all projects' agent-writable caches (`hull/projects/*`).
  - `--orphaned`: project caches with a valid `.project` breadcrumb whose recorded path no longer exists on disk (`not os.path.exists(path)`).
  - `--mirror`: trusted cross-session dependency mirror cache (`hull/mirror/`).
  - `--scratch`: orphaned per-session guest scratch (`hull/scratch/session.*`).
  - `--netlog`: retained `*.jsonl` session traffic logs under the invoking wrapper's `runtime_dir(env) / 'netlog'`. When combined with `--project` (and without `--all-projects` or `--all`), scopes retained log pruning to the current project only; otherwise covers all projects under that wrapper's `netlog/`.
  - `--all`: selects `--all-projects`, `--mirror`, `--scratch`, and `--netlog`.
- **Filters and modifiers**:
  - `--older-than <days>`: positive integer (`>= 1` whole days, cutoff `now - days * 86400`). When used without any target flag, defaults to `--all-projects`. Applies to `projects` (via `last_used < cutoff`), `mirror` (expired/corrupt/unlocked partials plus live entries with `st_mtime < cutoff`), and `netlog` (retained files with `st_mtime < cutoff`). Does not restrict `--scratch` (orphaned scratch is already dead).
  - `--dry-run`: computes and reports planned removals and estimated bytes without acquiring write locks or deleting files.
  - `--json`: emits a single structured JSON object (`schema: 1`) on stdout for both `list` and `prune`.
- **Fail-closed validation**:
  - Bare `--hull-cache prune` fails with `USAGE`.
  - `--all` combined with `--project`, `--all-projects`, or `--orphaned` is rejected to prevent operators from writing `--all --project` expecting single-project scoping.
  - Non-positive or non-integer `--older-than` values are rejected before touching storage.
- *Alternative considered*: Allowing bare `--hull-cache prune` to perform a default "safe cleanup". Rejected per operator decision to prevent accidental or surprising cache removal; every prune requires an explicit target.

### D3. Live-session protection and mirror lock coordination

- **Scratch liveness parity**: `setup/cache.py` mirrors `launcher/core.sh`'s `scratch_reconcile()` logic in Python:
  - Reads `/proc/self/ns/pid` (when available) to get current PID namespace inode.
  - Opens `session.<token>/owner` with `O_RDONLY | O_NOFOLLOW` and checks regular file + caller UID.
  - Parses `<pid>-<start-time>[-<pidns>]`:
    - If `<pidns>` differs from current PID namespace, classifies session as `foreign` (never deleted).
    - Reads `/proc/<pid>/stat` (field 20 after last `)`) and `/proc/<pid>/ns/pid` to verify exact `(pid, start_time[, pidns])` match; if matching, classifies as `live`, otherwise `orphaned`.
    - Ownerless `session.*` directories follow `launcher/core.sh`'s 60-second grace window (`mtime > now - 60` -> `live`, older -> `orphaned`).
- **Active project cache protection**:
  - For every `live` or `foreign` scratch directory, `setup/cache.py` reads `session.<token>/cache-ref` via `O_NOFOLLOW` (regular file, caller UID, strict regex `^[0-9a-f]{64} (shared|isolated-[0-9a-f]{64})$`).
  - All referenced `(project_hash, state_scope)` pairs enter `active_refs`.
  - During `prune`, any scope in `active_refs` is skipped, recorded in `skipped_active`, and reported clearly; if a project still has any skipped scope, its `<project-hash>` directory and `.project` breadcrumb stay intact.
- **Mirror cache coordination (`network/mirror_cache.py`)**:
  - Add two focused methods to `network/mirror_cache.Cache`:
    - `inspect()`: read-only `O_NOFOLLOW` scan returning live count/bytes, expired/corrupt count/bytes, partial count/bytes, and entry list (`path`, `mtime`, `size`, `expired`) without creating directories or acquiring locks.
    - `prune(*, older_than_seconds=None, dry_run=False)`: in non-dry-run mode, acquires `flock(LOCK_EX | LOCK_NB)` on `.gc.lock` (bounded retry up to 2.0 s at 50 ms intervals; raises `BlockingIOError` -> surfaced as actionable busy `SetupError` if still locked). Removes matching `.obj` files and unlocked `.partial-*` files (checking per-file `flock(LOCK_EX | LOCK_NB)` just like `Cache.collect()`), cleans empty shard directories under `entries/`, and preserves `hull/mirror` and `.gc.lock`.
- **Netlog protection**:
  - Only files matching `netlog.RETAINED` (regular, non-symlink, caller-owned) are eligible for removal. `active/` pointers and live session directories are never removed; an empty `<project-hash>` directory is removed only when no `active/` directory and no remaining files exist.

### D4. Native-storage validation, `dir_fd` symlink-proof traversal, and read-only cache files

- **Native-storage verification**:
  - Validates `XDG_CACHE_HOME` and `XDG_STATE_HOME` (absolute, no `:`, `\n`, `\r`, `\0`).
  - Checks filesystem type of the deepest existing ancestor of `hull/projects`, `hull/mirror`, and `hull/scratch` via `findmnt --json --list --target <path> --output FSTYPE` with a pure-Python `/proc/self/mountinfo` fallback (handling mountinfo unescaping) so unit tests and minimal Linux environments without `findmnt` work reliably. Refuses host-share types `virtiofs`, `drvfs`, `9p`, `vboxsf`, and `fuse.osxfs`.
  - Checks that existing `base`, `base/hull`, and managed roots (`projects`, `mirror`, `scratch`, `netlog`) are not symlinks, belong to `os.getuid()`, and deny group/other access (`st_mode & 0o077 == 0`). Never repairs unsafe permissions.
- **FD-safe size accounting and recursive deletion**:
  - Accounting uses `os.open(..., os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)` + `os.scandir(fd)` (or `os.listdir(fd)` + `os.lstat(name, dir_fd=fd)` for Python 3.9+ portability — note `os.scandir(fd)` accepts an integer `dir_fd` on Linux in Python 3.7+!). Symlinks are counted via `lstat` size (or 0 bytes of target) and NEVER traversed. Hard-linked files within a bucket can be deduplicated by `(st_dev, st_ino)` for accurate disk reporting.
  - Deletion uses a recursive `dir_fd` helper `_safe_rmtree_fd(parent_fd, name)`:
    1. `os.lstat(name, dir_fd=parent_fd)`: if not a directory (regular file, symlink, FIFO, etc.), call `os.unlink(name, dir_fd=parent_fd)` directly.
    2. If a directory, open `child_fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent_fd)`.
    3. If `child_fd` lacks owner `rwx` (for example `0555` Go module cache directories), call `os.fchmod(child_fd, mode | 0o700)` safely on the opened descriptor before listing and unlinking children!
    4. Recursively remove all children inside `child_fd`, close `child_fd`, then call `os.rmdir(name, dir_fd=parent_fd)`.
  - Top-level roots (`hull/projects`, `hull/mirror`, `hull/scratch`, `netlog`) are never unlinked or recreated, preserving their `0700` mode and SELinux `container_file_t:s0` labels.

### D5. Integration across launcher, setup, qualification, macOS/Windows entries, docs, and tests

- **`launcher/core.sh`**:
  - Offline help fast-path: `--hull-cache) print_help cache; exit 0 ;;` when `$# == 2` and `$2` is `help` or `--help`.
  - First-argument dispatch: `--hull-cache` -> `exec python3 -I "$wrapper_dir/setup/cache.py" "${@:2}"`.
  - Non-first rejection: `--hull-cache)` -> `die '--hull-cache must be the first argument'`.
- **`setup/launch.py`**:
  - Add `'--hull-cache'` to `HOST_COMMANDS`.
  - Set `env.setdefault(PROFILE.env('NETWORK_RUNTIME_DIR'), value['runtime_dir'])` for both `'--hull-netlog'` and `'--hull-cache'` when `value['runtime_dir']` is present, so `--hull-cache` inspects/prunes retained netlogs even when saved mode is `offline` or `unrestricted`.
- **Installation & qualification**:
  - `setup/common.py`: add `'help/cache.txt'` and `'setup/cache.py'` to `MANIFEST` (automatically picked up by Linux setup, macOS staging, and Windows `--hull-install`).
  - `network/control.py`: add `'setup/cache.py'` to the optional `trusted_path()` verification list.
  - `network/qualification_records.py`: add `'setup/cache.py'` to `SHARED_CODE`.
- **macOS & Windows offline help**:
  - `launcher/macos/entry.py`: add `'--hull-cache': 'cache'` to `HELP_TOPICS`.
  - `launcher/windows/core.ps1`: add `'--hull-cache' = 'cache'` to `$helpTopics`.
  - Ordinary `--hull-cache list` / `--hull-cache prune` invocations flow through the existing macOS (`entry.py` -> `guest.py` -> managed launcher) and Windows (`core.ps1` -> `bootstrap.sh` -> `enter.sh` -> managed launcher) paths automatically, acquiring/releasing the machine lease and running inside the Linux guest where the caches live.
- **Rendered docs, help, alignment & test selection**:
  - Add `docs/templates/help/cache.txt.tmpl` (ASCII, LF-only), update `docs/templates/help/main.txt.tmpl`, `tools/render_docs.py` (`_everyday_usage_table`), `docs/templates/{linux,macos,windows,mirrors,security}.md.tmpl`, and `docs/launcher-contract.md`; render `help/*.txt`, `README.md`, `docs/*.md`, and fixture help files (`tests/fixtures/{agent,shell-agent}/help/`).
  - Register `tests/test_cache.py` and `tests/fixtures/{agent,shell-agent}/help/cache.txt` in `tests/test_alignment.py` (`SHARED_TESTS`) and add the `guest-cache` area in `tools/test-areas.json`.

## Risks / Trade-offs

- **[Risk] Race between session startup and `--hull-cache prune`** — A new session could start creating `hull/projects/<hash>/<scope>` immediately before writing `scratch/session.<token>/cache-ref`. → **Mitigation**: Write `cache-ref` in `launcher/core.sh` immediately after creating `scratch_dir/owner` and BEFORE preparing/mounting `project_cache_dir`, so any concurrent `prune` sees the active `cache-ref` before container mounts use the project cache.
- **[Risk] Host-path visibility inside macOS/Windows guest for `--orphaned`** — On macOS and Windows, projects live on host shares (`/Users/...`, `/Volumes/...`, `/mnt/<drive>/...`). If a user's external volume is temporarily unmounted, `os.path.exists(path)` inside the guest returns `False` and `--orphaned` could consider that project orphaned. → **Mitigation**: `--orphaned` is strictly manual opt-in (never automatic), `--dry-run` lets operators preview exact paths before deletion, and `help/cache.txt` documents that caches on unmounted volumes appear orphaned until mounted.
- **[Risk] Stale `netlog` in another wrapper's `runtime_dir`** — Because `netlog/` lives per wrapper under `~/.local/state/<state_name>/netlog/`, running `hull-core --hull-cache` inspects/prunes `hull-core`'s own `netlog/` while sharing `projects`, `mirror`, and `scratch` across all wrappers. → **Mitigation**: Document this clearly in `help/cache.txt` and `list` output (label the netlog path explicitly) rather than scanning arbitrary sibling directories outside the invoking wrapper's configured `runtime_dir`.
- **[Risk] Permission denied on read-only files/dirs (`0444`/`0555`) inside project caches** — Go (`GOMODCACHE`) and similar tools leave read-only directories inside `/hull-cache`. → **Mitigation**: `_safe_rmtree_fd` uses `os.fchmod(child_fd, mode | 0o700)` on `O_NOFOLLOW`-opened directory FDs before descending and removing children.
- **[Risk] Adding `setup/cache.py` to `SHARED_CODE` invalidates existing qualification reports** — Adding a file to `qualification_records.SHARED_CODE` changes the installation code digest. → **Mitigation**: Expected behavior for managed releases; `--hull-setup` and managed launches automatically re-qualify cleanly on upgrade.

## Migration Plan

1. Implement and test in `hull-core` (Change 3), keeping all changes backward compatible with existing project caches lacking `.project` metadata.
2. Validate with unit tests (Python 3.9 + Python 3.12), alignment/docs/lint guardrails (`render_docs.py --check`, `legacy-names.py`, ShellCheck, `powershell.sh`), and real macOS + Windows smoke runs (`tests/smoke-macos.sh`, `tests/smoke-windows.ps1`).
3. Rollout to sibling wrappers occurs in Change 4 via `tools/propagate.py`, which automatically copies `setup/cache.py`, `tests/test_cache.py`, rendered `help/cache.txt` / `help/main.txt`, and updated launcher/entry files.
4. Rollback: reverting the merge commit restores previous behavior cleanly; `.project` and `cache-ref` metadata files are ignored by older launcher versions and cleaned up on session exit / manual removal.
