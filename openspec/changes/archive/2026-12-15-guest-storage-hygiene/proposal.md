# Proposal

## Why

After establishing the four-class storage model (`storage-classes-foundation`) and moving cross-session dependency mirror caching onto native guest storage (`trusted-mirror-cache`), project-scoped agent caches (`~/.cache/hull/projects/`), trusted mirror objects (`~/.cache/hull/mirror/`), orphaned crash scratch (`~/.local/state/hull/scratch/`), and retained egress traffic logs (`netlog/`) now reside on the Linux guest filesystem rather than host shares or `tmpfs`. While mirror, scratch, and netlog each enforce automatic size or retention bounds, project caches accumulate across workspaces over time, and operators have no built-in way to inspect guest disk usage or safely reclaim space without risking symlink traversal, SELinux relabeling drift, or deleting storage mounted by a running session.

## What Changes

- Add a new host management command `--hull-cache` (must be the first argument) implemented in shared `setup/cache.py` and dispatched by `launcher/core.sh`:
  - `--hull-cache list [--json]`: Read-only disk-usage breakdown across all four Hull-managed guest storage buckets (`projects`, `mirror`, `scratch`, and the invoking wrapper's retained `netlog`), identifying the current project, active sessions, orphaned project caches whose workspace no longer exists, and totals.
  - `--hull-cache prune <targets...> [--older-than <days>] [--dry-run] [--json]`: Explicit-target, manual-only pruning requiring at least one target selector (`--project`, `--all-projects`, `--orphaned`, `--mirror`, `--scratch`, `--netlog`, `--all`) or `--older-than <days>` (which defaults to `--all-projects` when used alone). Bare `--hull-cache prune` fails closed with usage guidance. Never touches Podman images, layers, or builder cache.
  - `--hull-cache help` / `--hull-cache --help`: Offline detailed help rendered from `docs/templates/help/cache.txt.tmpl` into `help/cache.txt` and served without Python, Podman, WSL, or starting a Podman Machine on Linux, macOS, and Windows.
- Record non-secret launcher-only metadata outside container mounts in pure Bash/coreutils inside `launcher/core.sh`:
  - `hull/projects/<project-hash>/.project` (`0600`, written only when `<P>_READONLY_STATE` is disabled) recording last-used UTC epoch seconds and the canonical project path, outside container-mounted subdirectories so untrusted sessions can neither read nor forge it.
  - `hull/scratch/session.<token>/cache-ref` (`0600`, written only when `<P>_READONLY_STATE` is disabled) recording the active `<project-hash>` and `<state-scope>` outside `work/` and `home/`, enabling `--hull-cache prune` to skip any project cache mounted by a live session.
- Enforce strict safety invariants in `--hull-cache`: native-guest filesystem verification (refusing host shares `virtiofs`, `drvfs`, `9p`, `vboxsf`, `fuse.osxfs`), non-symlink private-directory validation, `O_NOFOLLOW`/no-follow-symlink traversal and deletion, live-session protection for both `scratch` (PID/start-time/PID-namespace check) and `projects` (`cache-ref`), `.gc.lock` and active-partial `flock` coordination for `mirror`, preservation of active `netlog` pointers, and preservation of top-level guest roots and their SELinux labels.
- Register `--hull-cache` across the managed launcher (`setup/launch.py`), release manifest (`setup/common.py`), trusted path verification (`network/control.py`), qualification inputs (`network/qualification_records.py`), macOS/Windows offline help (`launcher/macos/entry.py`, `launcher/windows/core.ps1`), rendered docs and help (`tools/render_docs.py`, `docs/templates/`, `help/`, `tests/fixtures/`), shared test inventory (`tests/test_alignment.py`, `tools/test-areas.json`), and host smoke tests (`tests/smoke-macos.sh`, `tests/smoke-windows.ps1`).

## Capabilities

### New Capabilities
- `guest-cache-management`: Operator inspection (`--hull-cache list`) and explicit-target, live-session-safe pruning (`--hull-cache prune`) of Hull-managed native Linux guest storage (`projects`, `mirror`, orphaned `scratch`, and retained `netlog`).

### Modified Capabilities
- `storage-classes`: Add non-secret launcher-only metadata breadcrumbs (`hull/projects/<hash>/.project` and `hull/scratch/session.<token>/cache-ref`) outside container mounts for safe project identification, age reporting, orphan detection, and live-session cache protection.
- `wrapper-help`: Add `--hull-cache` to `--hull-help` and render offline detailed help (`help/cache.txt`) for `--hull-cache help` and `--hull-cache --help`.
- `container-setup`: Include `--hull-cache` in managed launcher host management commands (bypassing saved worktree prepending and supplying saved `runtime_dir` for `netlog` inspection), and include `setup/cache.py` and `help/cache.txt` in release installation inputs and qualification digests.
- `macos-launcher`: Serve `--hull-cache help` and `--hull-cache --help` locally offline on macOS without querying or starting the Podman Machine.
- `windows-launcher`: Serve `--hull-cache help` and `--hull-cache --help` locally offline on Windows without running `wsl.exe` or starting the Podman Machine.

## Impact

- **Launcher & Setup**: `launcher/core.sh`, `setup/cache.py` (new), `setup/launch.py`, `setup/common.py`, `launcher/macos/entry.py`, `launcher/windows/core.ps1`.
- **Network / Qualification**: `network/control.py` (optional trusted-path list), `network/qualification_records.py` (`SHARED_CODE`), `network/mirror_cache.py` (shared cache inspection/pruning helpers or lock coordination).
- **Documentation & Help**: `docs/templates/help/cache.txt.tmpl` (new), `docs/templates/help/main.txt.tmpl`, `docs/templates/{README,linux,macos,windows,mirrors,security}.md.tmpl`, `tools/render_docs.py`, rendered `help/*.txt`, `README.md`, `docs/*.md`, `docs/launcher-contract.md`, `tests/fixtures/{agent,shell-agent}/help/`.
- **Tests & Tooling**: `tests/test_cache.py` (new), `tests/test_launcher.py`, `tests/test_wrapper.py`, `tests/test_setup.py`, `tests/test_macos_launcher.py`, `tests/windows/shim_tests.ps1`, `tests/test_render_docs.py`, `tests/test_alignment.py`, `tools/test-areas.json`, `tests/smoke-macos.sh`, `tests/smoke-windows.ps1`.
- **Compatibility**: Purely additive CLI; no breaking changes to existing sessions, storage layouts, or automatic retention bounds. Existing project caches without `.project` breadcrumbs remain valid and are reported as unknown-path entries (never auto-deleted by `--orphaned`).
