# Design

## Context

See [proposal.md](proposal.md) for motivation and capability scope.

Today, `network/proxy.py` instantiates `Cache(Path('/logs/cache'))` inside the per-session egress directory (`$session_dir/logs`), which is removed when the session exits. `network/mirror_cache.py` tracks entries in an in-memory `OrderedDict` keyed by `(profile, revision, url, accept)` using `time.monotonic()` with 128 MiB / 32 MiB / 256-entry / 300 s defaults. Meanwhile, `network/mirror.py`'s `cacheable()` rejects any upstream response carrying `Cache-Control: max-age=...`, `s-maxage=...`, or `Vary: ...`, preventing almost all real package registries from caching at all, while `cache_key()` does not bind `manifest['ca']` or exclude Maven `-SNAPSHOT` artifacts.

Constraints that govern this design:
- **Proxy budgets**: Every egress proxy container runs rootless, `--read-only`, `--cap-drop=all`, `--security-opt=no-new-privileges`, capped at **256 MiB memory** and **128 PIDs** (`network/session.py`).
- **Trust boundary**: The agent container and any session container engine are untrusted; the egress proxy is operator-trusted. Agents must never read or write the shared mirror cache directly.
- **Native guest storage**: On macOS (`libkrun`) and Windows (WSL2), host shares (`virtiofs`, `drvfs`, `9p`) carry heavy I/O overhead and weak/emulated POSIX locking semantics; cache storage must live exclusively on native Linux guest filesystems and wipe cleanly when the Podman Machine is recreated.
- **Guard invariance**: `network/guard.c`, `network/guard_landlock.h`, and `network/guard_seccomp.h` must remain untouched.
- **Python compatibility**: Host-side Python modules must work on Python 3.9+ (Rocky Linux 9 baseline); container-side proxy modules run in the proxy container's Python 3.11+ environment while remaining Python 3.9+ unit-testable on the host.

## Goals / Non-Goals

**Goals:**
- Persist validated, complete upstream artifact downloads across sessions, projects, and wrappers on native Linux guest storage (`${XDG_CACHE_HOME:-$HOME/.cache}/hull/mirror/`).
- Support safe concurrent multi-proxy access (reads, writes, crash recovery, and bounded LRU eviction) with O(1) per-proxy RAM usage and zero background daemon.
- Eliminate cross-CA cache poisoning, Maven `-SNAPSHOT` staleness, and `Vary`-header bypasses while enabling real-world HTTP `max-age`/`s-maxage` and `Vary: Accept-Encoding`/`Accept` caching.
- Preserve hermetic qualification probes (`--probe`), non-mutating `<P>_READONLY_STATE=1` launches, and SELinux fail-closed labeling.

**Non-Goals:**
- Operator cache inspection and manual pruning CLI (`--hull-cache list|prune`) — deferred to Change 3 (`guest-storage-hygiene`).
- Propagating changes to sibling Hull wrappers or updating language toolchain kits — deferred to Changes 4 and 5.
- Caching mutable repository indexes (`repodata/*`, `maven-metadata.xml`, PyPI simple, npm packuments, Cargo `config.json`, Go `@v/list`/`@latest`/`sumdb/*`), `Range`/conditional responses, or `/acl/...` web routes.
- Introducing a shared persistent proxy daemon or database dependency (such as SQLite).

## Decisions

### D1: Single-file atomic on-disk cache format (`network/mirror_cache.py`)

Store each cached artifact as a single self-contained regular file under the cache root:
- Layout:
  - `entries/<key_id[:2]>/<key_id>.obj` (256 two-hex-character shards `00`..`ff`, created `0o700` on demand, avoiding flat directory scans).
  - Staging files: `entries/<key_id[:2]>/.partial-<pid>-<rand>` in the same shard directory so `os.replace()` is guaranteed same-filesystem atomic.
  - Garbage-collection lock file: `.gc.lock` (mode `0o600`).
- Key hash: `key_id = sha256(json.dumps([SCHEMA_VERSION, profile, revision, ca_identity, url, accept], separators=(',', ':')).encode('utf-8')).hexdigest()`, producing pure lowercase hex `[a-f0-9]{64}` with zero path-traversal surface.
- File framing:
  - One UTF-8 JSON header line terminated by `\n` (strictly bounded to `MAX_HEADER_BYTES = 16384`), containing `schema` (`1`), exact `key` tuple list (verified on read to eliminate hash-collision or file-corruption ambiguity), `status` (`200`), filtered response `headers` (subset of `mirror.RESPONSE_HEADERS`, ASCII-printable validated), `content_length` (int), and `expires_at` (UTC wall-clock epoch float `time.time() + effective_ttl`).
  - Immediately followed by exact `content_length` raw body bytes.
- Atomic publication (`write(key, response, *, ttl=None)`):
  - Reject immediately (yield `None`) if `read_only`, `size is None`, `size < 0`, `size > min(object_limit, capacity)`, `effective_ttl <= 0`, or `key in self.pending` (bounded in-process set deduplicating concurrent in-flight writes to the same key within one proxy).
  - Open `.partial-*` with `O_CREAT | O_EXCL | O_RDWR | O_NOFOLLOW` (`0o600`) and acquire an exclusive non-blocking `fcntl.flock(fd, LOCK_EX | LOCK_NB)`.
  - Write the bounded JSON header line, yield a body writer for streaming chunks from upstream, verify `written == content_length`, flush, and atomically publish via `os.replace(partial, final)` **before** closing the descriptor and releasing the flock.
  - On exception, cancellation, or short write, close and `unlink(missing_ok=True)` the partial file without publishing.
- Safe concurrent reads (`read(key)`):
  - Open `entries/<shard>/<key_id>.obj` with `os.open(..., O_RDONLY | O_NOFOLLOW)`, `fstat` to require a regular file (`S_ISREG`) owned by `os.getuid()`, parse the bounded header line, verify `schema == 1`, exact `key` match, `status == 200`, valid headers, `expires_at > time.time()`, and `st_size == header_bytes + content_length`.
  - If corrupt or expired: unlink when `not read_only` and treat as a miss (`yield None`).
  - If valid: update `mtime` (`os.utime` ignoring `OSError`) when `not read_only` for cross-process LRU ordering, seek to `header_bytes`, and stream directly from the open file descriptor. POSIX unlink semantics guarantee active readers complete safely even if another proxy evicts `final` mid-stream.

**Alternatives considered:**
- *SQLite metadata index + blob files*: Adds WAL/SHM lock-file coordination across containerized UID namespaces, crash-recovery complexity, and extra memory overhead inside the 256 MiB proxy budget.
- *Separate `.meta` + `.body` files*: Creates a two-file publication/eviction race window where readers could observe mismatched headers and bodies.
- *Shared persistent proxy daemon*: Breaks per-session egress isolation, session-owned cleanup, and independent per-session policy/CA snapshotting.

### D2: Cross-process bounded LRU garbage collection and capacity defaults

- Persistent `/cache` defaults: `capacity = 2 GiB` (`2 << 30`), `object_limit = 128 MiB` (`128 << 20`), `entries = 4096`, `ttl = 7 days` (`7 * 86400`).
- Ephemeral `/logs/cache` fallback defaults (qualification probes, `READONLY_STATE=1` with absent host cache, or explicit small-budget test instances): `capacity = 128 MiB` (`128 << 20`), `object_limit = 32 MiB` (`32 << 20`), `entries = 256`, `ttl = 300`.
- Non-blocking cross-process GC (`collect()`), invoked after successful publication (skipped in `read_only` mode):
  1. Open `.gc.lock` (`O_CREAT | O_RDWR | O_NOFOLLOW`, `0o600`) and attempt `fcntl.flock(fd, LOCK_EX | LOCK_NB)`. If `BlockingIOError`, another proxy is already collecting — return immediately so request handling never blocks.
  2. Scan `entries/<shard>/` with `os.scandir` (never following symlinks; unexpected symlinks are unlinked).
  3. For each `.partial-*` file, try `O_RDWR | O_NOFOLLOW` + `flock(LOCK_EX | LOCK_NB)`: if acquired, the original writer died (`SIGKILL` / proxy crash) and the stale partial is unlinked; if `BlockingIOError`, a live writer holds it and it is left alone.
  4. For each `.obj` file, inspect `stat` and bounded header: unlink corrupt or expired (`expires_at <= now`) entries; accumulate live `(st_mtime_ns, st_size, path)` tuples.
  5. While `total_bytes > capacity` or `len(live) > entry_limit`, pop the lowest `st_mtime_ns` (least recently used) and unlink it.

**Alternatives considered:**
- *Blocking global lock around every read/write*: Would serialize concurrent downloads across sessions and risk head-of-line blocking when streaming large artifacts.
- *Periodic background GC thread/task*: Adds thread/task lifecycle complexity and fails to bound capacity deterministically right after large writes.

### D3: CA-bound cache keys and HTTP caching correctness (`network/mirror.py`)

- **Cache key (`cache_key(request, destination, *, ca_identity='')`)**:
  - Key tuple: `(destination.profile, destination.revision, ca_identity, destination.url, request.headers.get('accept', ''))`.
  - Including `ca_identity` (verified SHA-256 of `/config/ca.pem`, or `''` for system trust store) ensures an artifact fetched under a custom interception CA is never served to a session trusting a different CA or the default system store, while allowing sessions and sibling wrappers with identical profile and trust store to share warm hits.
  - Excluded routes (always return `None`):
    - `ecosystem == 'web'` (`/acl/...` project ACL routes).
    - Non-`GET` methods and any request carrying headers other than `accept` (`Range`, `If-None-Match`, `If-Modified-Since`, `If-Range`).
    - Mutable Maven `-SNAPSHOT` paths: any Maven path where a path segment ends with `-SNAPSHOT` (covering both `1.0-SNAPSHOT/foo-1.0-SNAPSHOT.jar` and timestamped `1.0-SNAPSHOT/foo-1.0-20261215.120000-1.jar`), filename contains `-SNAPSHOT`, or filename matches `MAVEN_INDEX`.
    - Mutable repository indexes (`repodata/*`, `maven-metadata.xml*`, PyPI simple HTML/JSON, npm packuments, Cargo `config.json`, Go `@v/list`, `@latest`, and `sumdb/*`).
  - Eligible immutable artifact routes:
    - Split/explicit artifact origins (`destination.upstream.get('artifact')`: PyPI `artifacts/<n>/...`, Cargo `artifacts/<n>/...`, split-CDN RPM, npm `artifacts/<n>/...`).
    - Primary npm tarballs (`is_npm_tarball(destination)`: `'/-/' in suffix` and `suffix.endswith('.tgz')`).
    - Primary RPM packages (`ecosystem == 'rpm'` and `suffix.endswith('.rpm')`).
    - Non-SNAPSHOT Maven release files (`ecosystem == 'maven'`, non-index, non-SNAPSHOT: `.jar`, `.pom`, `.module`, `.aar`, `.war`, `.zip`, and release checksum/signature files `.sha1`, `.sha256`, `.sha512`, `.md5`, `.asc`).
    - Immutable Go module proxy files (`ecosystem == 'go'`, non-`sumdb_origin`, `parts[-2] == '@v'`, and `parts[-1].endswith(('.info', '.mod', '.zip'))`).
- **Duplicate `Vary` header combination (`header_lines()`)**:
  - Combine duplicate `vary` headers with `', '` exactly as `header_lines()` already does for `cache-control`, preventing a secondary `Vary: Cookie` or `Vary: *` from being silently dropped after `Vary: Accept-Encoding`.
- **RFC 9111 `Cache-Control` and `Vary` evaluation (`cache_ttl(response, default_ttl)` & `cacheable(response)`)**:
  - Require `status == 200`, `length is not None`, and `not chunked`.
  - If `Vary` is present, split on `,`, strip whitespace, lowercase, and require every token to be non-empty and in `{'accept-encoding', 'accept'}` (safe because `upstream_request()` hardcodes `Accept-Encoding: identity` and `accept` is part of the cache key; `Vary: *` or any other header rejects caching).
  - Parse `Cache-Control` directives (supporting optional RFC 9111 quoted parameter values): reject `no-store`, `private`, `no-cache`, `must-revalidate`.
  - For every `max-age` and `s-maxage` directive, require an explicit non-negative decimal integer (`^[0-9]+$`); reject missing, negative, zero, or malformed values. Clamp `effective_ttl = min(effective_ttl, value)` conservatively across all parsed `max-age`/`s-maxage` values so conflicting directives always choose the shortest lifetime and never exceed `default_ttl`.
  - Keep `cacheable(response)` as `cache_ttl(response, 1) is not None` for backward compatibility, and have `Client.transfer()` pass the computed `ttl` into `cache.write(key, response, ttl=effective_ttl)`.

### D4: Host wiring, manifest verification, `READONLY_STATE=1`, and probe isolation

- **`launcher/core.sh`**:
  - In `prepare_guest_storage()`, when `egress_enabled == 1` and `qualification_probe == 0`:
    - Resolve `mirror_cache_dir=${guest_cache_base%/}/hull/mirror` and run `require_native_guest_path "$mirror_cache_dir" 'trusted mirror cache directory'`.
    - When `readonly_state == 0`: create/validate privately via `ensure_guest_dir_chain "$guest_cache_base" 'trusted mirror cache directory' 1 hull mirror` (symlink-free, `0700`, labels newly created `mirror` leaf `container_file_t:s0` on SELinux, fails closed without relabeling if existing leaf lacks a container label).
    - When `readonly_state == 1`: never create `$mirror_cache_dir`. If it already exists (or is a symlink), validate non-symlink chain, caller ownership, `0700` permissions, accessibility, and SELinux container label (failing closed without relabeling if invalid), then mark `mirror_cache_readonly=1`; if absent, leave `mirror_cache_dir=''`.
  - Forward `--mirror-cache "$mirror_cache_dir"` (and `--mirror-cache-readonly` when `mirror_cache_readonly == 1`) strictly in `network_inputs` for `session.py prepare` and `session.py start`. Never include `mirror_cache_dir` in `guest_writable_paths`, `container_args`, or session container engine mounts.
- **`network/control.py`**:
  - Accept optional `--mirror-cache` and `--mirror-cache-readonly` in `preflight` and `snapshot`.
  - Validate `--mirror-cache` via `trusted_path(args.mirror_cache, args.writable, directory=True)`, require caller ownership and `0700` mode (`st_mode & 0o077 == 0`), and reject any overlap with `installation`, `runtime`, `policy`, or `ca_bundle`.
  - Record `identity['mirror_cache'] = 'ro' if args.mirror_cache_readonly else ('rw' if args.mirror_cache else '')` in `/config/manifest.json`.
- **`network/session.py`**:
  - Accept `--mirror-cache` and `--mirror-cache-readonly` on `prepare` and `start`, forwarding them to `control.py`.
  - Reject `--mirror-cache` with `--probe`, reject `--mirror-cache` with `--mode offline`, and reject `--mirror-cache-readonly` without `--mirror-cache`.
  - In `start()`, when `not args.probe` and `args.mirror_cache`, mount `--volume f'{args.mirror_cache}:/cache:{mode},nosuid,nodev,noexec'` (`mode` is `ro` or `rw`) and pass `--env EGRESS_MIRROR_CACHE=/cache` (plus `--env EGRESS_MIRROR_CACHE_RO=1` when read-only) into the **proxy container only**.
- **`network/proxy.py`**:
  - Cross-check `manifest.get('mirror_cache', '')` against `EGRESS_MIRROR_CACHE` and `EGRESS_MIRROR_CACHE_RO`:
    - `'rw'` or `'ro'` requires `EGRESS_MIRROR_CACHE == '/cache'`, matching `EGRESS_MIRROR_CACHE_RO`, existing non-symlink `/cache` directory, and instantiates `Cache(Path('/cache'), read_only=(mode == 'ro'))` with persistent defaults.
    - `''` requires both env vars unset and falls back to `Path('/logs/cache')` (`mkdir(mode=0o700)`) with ephemeral defaults (preserving qualification probes, `READONLY_STATE=1` cold fallback, and unit tests).
    - Any discrepancy raises `ValueError` before `/transport/ready` is written.
  - Pass verified `ca_identity` into `mirror.Client(ca if ca_identity else None, ca_identity=ca_identity, ...)`.

### D5: Native guest storage checks, SELinux setup, and automatic rebuilds

- **`launcher/macos/guest.py`**: Add `guest_cache_base / 'hull' / 'mirror'` to the `native_path` validation loop alongside `hull/projects` and `hull/scratch` so `XDG_CACHE_HOME` redirected onto `virtiofs` is rejected in both the guest handoff and `core.sh`.
- **`setup/setup.py`**: Extend `container_labels()` to include existing `${XDG_CACHE_HOME:-$HOME/.cache}/hull/mirror` (non-symlink directory) alongside `hull/projects`, so guided setup labels pre-existing mirror cache directories with `container_file_t:s0` on SELinux hosts.
- **Automatic rebuild & requalification**: `setup/setup.py`'s `PROXY_INPUTS` already tracks `network/mirror_cache.py`, `network/mirror.py`, and `network/proxy.py`, and `network/qualification_records.py` already hashes all `network/mirror*.py` and `network/proxy.py` files. Rerunning `--hull-setup` automatically rebuilds the egress proxy image and re-qualifies restricted modes.

## Risks / Trade-offs

- **[Clock skew on wall-clock expiration]** -> Switching from `time.monotonic()` to UTC wall-clock `time.time()` is necessary so expiration survives across proxy container restarts and Podman Machine sleep/resume. If the system clock jumps backward, an entry's lifetime could stretch temporarily until bounded LRU eviction or the 7-day cap; if a stored `expires_at` is implausibly far in the future (`expires_at > now + max_ttl`), treat it as expired/corrupt on read and refetch.
- **[GC scan latency at 4096 entries]** -> Scanning up to 4096 files in `entries/00..ff` on native Linux ext4/xfs takes a few milliseconds and runs under a non-blocking `.gc.lock` after `os.replace()` (so concurrent requests never block on GC). Capping `entries` at 4096 keeps worst-case GC time and inode consumption strictly bounded.
- **[Proxy container upgrade mismatch]** -> An older proxy image lacking `EGRESS_MIRROR_CACHE` / `manifest['mirror_cache']` support would ignore `/cache` or fail manifest expectations. Because `PROXY_INPUTS` and `qualification_records.py` include `network/proxy.py`, `network/mirror.py`, and `network/mirror_cache.py`, managed setup rebuilds the proxy image and invalidates prior qualification reports automatically; `proxy.py` also fails closed if manifest and environment disagree.
- **[Disk space growth inside Podman Machine VM]** -> Persistent mirror caching uses up to 2 GiB on the guest VM disk (shared across all projects and wrappers, far less than duplicating packages into per-project caches). Explicit operator inspection and pruning (`--hull-cache list|prune`) will follow in Change 3 (`guest-storage-hygiene`), and VM recreation clears `~/.cache/hull/mirror/` automatically.

## Migration Plan

1. No host data migration is required: `${XDG_CACHE_HOME:-$HOME/.cache}/hull/mirror/` is created lazily on the first non-read-only mirror/provider launch after upgrading.
2. Operators upgrading an existing installation rerun `--hull-setup`; setup automatically rebuilds the egress proxy image (due to `PROXY_INPUTS` changes), labels any existing `~/.cache/hull/mirror/` on SELinux hosts, and refreshes the qualification report.
3. Rollback: switching back to the prior release leaves `${XDG_CACHE_HOME:-$HOME/.cache}/hull/mirror/` unused on disk (safe to delete with `rm -rf ~/.cache/hull/mirror`) and reverts immediately to per-session `/logs/cache`.
