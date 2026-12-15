# Proposal

## Why

The trusted dependency mirror proxy currently stores cached artifacts in an in-memory-indexed, per-session `/logs/cache` directory (128 MiB / 300 s) that is destroyed on every session exit, forcing every new session and every project to re-download identical upstream packages. In addition, `mirror.cacheable()` currently rejects any response carrying HTTP `max-age`, `s-maxage`, or `Vary` headers—disabling caching in practice for almost all real public registries (PyPI, npm, crates.io, Maven Central, Go proxy, and Rocky/AL2023 CDNs).

## What Changes

- **Persistent cross-session trusted mirror cache (`[2A]`)**: Back the egress proxy's dependency mirror cache on a private (`0700`), native Linux guest directory `${XDG_CACHE_HOME:-$HOME/.cache}/hull/mirror/` mounted exclusively into the egress proxy container at `/cache:rw,nosuid,nodev,noexec` (never into the agent or session container engine), surviving session exits and shared across projects and wrappers while staying clear of host shares (`virtiofs`/`drvfs`/`9p`) and resetting cleanly on Podman Machine recreation.
- **Disk-backed multi-process cache engine**: Replace the in-memory `OrderedDict` index in `network/mirror_cache.py` with an O(1)-RAM, single-file atomic on-disk cache (`entries/<shard>/<sha256>.obj`) using `flock`-guarded `.partial-*` staging, atomic `os.replace`, UTC wall-clock expiration, POSIX unlink-safe concurrent reads, and non-blocking bounded cross-process LRU garbage collection with persistent defaults (`2 GiB` capacity, `128 MiB` object limit, `4096` entries, `7 days` default TTL).
- **CA-bound cache keys and HTTP caching correctness**:
  - Bind the mirror cache key to `(schema_version, profile, profile_revision_hash, ca_identity, upstream_url, accept)` so entries fetched under one CA bundle or policy revision are never served under another.
  - Fix `mirror.cacheable()` to honor RFC 9111 `Cache-Control` `max-age` / `s-maxage` clamping (still rejecting `no-store`, `private`, `no-cache`, `must-revalidate`, zero/negative/malformed max-age) and safe `Vary` values (`Accept-Encoding`, `Accept`, combining duplicate `Vary` headers in `header_lines()` so unsafe secondary `Vary` headers cannot slip through).
  - Exclude mutable Maven `-SNAPSHOT` paths from caching, allow immutable Go `@v/<version>.{info,mod,zip}` module artifacts to be cached, and keep mutable repository indexes (`repodata/*`, `maven-metadata.xml`, PyPI simple, npm packuments, Cargo `config.json`, Go `@v/list`/`@latest`/`sumdb/*`), `Range`/conditional requests, and `/acl/...` web routes strictly uncached.
- **Strict isolation, `READONLY_STATE=1`, qualification hygiene, and SELinux**:
  - Validate `--mirror-cache` in `network/control.py` and `network/session.py` against all agent-writable mounts, workspace, state, installation, policy, and egress runtime paths, and forbid `--mirror-cache` during qualification probes (`--probe`), which keep disposable per-session `/logs/cache`.
  - Under `<P>_READONLY_STATE=1`, never create `${XDG_CACHE_HOME:-$HOME/.cache}/hull/mirror/`; if it already exists and passes validation, mount it read-only (`/cache:ro,nosuid,nodev,noexec`) so warm hits still work without mutating guest cache storage, otherwise fall back to disposable `/logs/cache`.
  - Apply native guest path enforcement (`launcher/core.sh`, `launcher/macos/guest.py`) and SELinux shared container labeling (`ensure_guest_dir_chain`, `setup/setup.py` `container_labels()`) to `${XDG_CACHE_HOME:-$HOME/.cache}/hull/mirror/` without touching `network/guard.c`, `network/guard_landlock.h`, or `network/guard_seccomp.h`.

## Capabilities

### New Capabilities
<!-- None — this change extends existing storage, mirror, egress, isolation, setup, and platform launcher capabilities. -->

### Modified Capabilities
- `dependency-mirror`: Persistent cross-session bounded mirror cache with multi-process atomic storage, CA-bound keys, RFC 9111 `max-age`/`s-maxage` TTL clamping, safe `Vary` handling, Maven `-SNAPSHOT` exclusion, Go immutable module artifact caching, `READONLY_STATE=1` read-only cache support, and qualification probe isolation.
- `storage-classes`: Define the trusted operator-side mirror cache (`${XDG_CACHE_HOME:-$HOME/.cache}/hull/mirror/`) under the `cache` storage class as proxy-only, never agent-mounted, native Linux guest storage.
- `network-egress`: Validate optional `--mirror-cache` in restricted preflight against all agent-writable and protected paths, bind mirror cache mode into the protected proxy manifest, and isolate qualification probes from the persistent mirror cache.
- `container-isolation`: Extend SELinux launch input labeling and fail-closed checks to the trusted mirror cache directory (`~/.cache/hull/mirror/`).
- `container-setup`: Include existing `${XDG_CACHE_HOME:-$HOME/.cache}/hull/mirror/` in guided setup SELinux shared container labeling (`container_labels()`).
- `macos-launcher`: Enforce native guest storage (refusing `virtiofs`) for `~/.cache/hull/mirror/` alongside `~/.cache/hull/projects/` and `~/.local/state/hull/scratch/`, with clean reset on Podman Machine recreation.
- `windows-launcher`: Enforce native WSL Linux storage (refusing `drvfs`/`9p`) for `~/.cache/hull/mirror/` alongside guest project cache and scratch roots.

## Impact

- **Affected code**: `network/mirror_cache.py`, `network/mirror.py`, `network/proxy.py`, `network/control.py`, `network/session.py`, `launcher/core.sh`, `launcher/macos/guest.py`, `setup/setup.py`.
- **Untouched invariants**: `network/guard.c`, `network/guard_landlock.h`, `network/guard_seccomp.h` remain untouched; `setup/setup.py` `PROXY_INPUTS` and `network/qualification_records.py` already cover `network/mirror*.py` and `network/proxy.py`, so setup automatically rebuilds the egress proxy image and invalidates stale qualification reports.
- **Docs & tests**: Rendered documentation templates (`docs/templates/mirrors.md.tmpl`, `docs/templates/security.md.tmpl`, `docs/templates/macos.md.tmpl`, `docs/templates/windows.md.tmpl`, `docs/templates/linux.md.tmpl`), `docs/setup.md`, `docs/launcher-contract.md`, unit/runtime tests (`tests/test_dependency_mirror.py`, `tests/test_network_policy.py`, `tests/test_session.py`, `tests/test_launcher.py`, `tests/test_macos_launcher.py`, `tests/test_setup.py`, `tests/test_render_docs.py`, `tests/fake_podman.py`), and host smoke scripts (`tests/smoke-macos.sh`, `tests/smoke-windows.ps1`).
- **Out of scope (later changes)**: Guest disk inspection/pruning commands (`--hull-cache list|prune`, planned for Change 3 `guest-storage-hygiene`), sibling wrapper propagation (Change 4), and language toolchain kit redirection (Change 5).
