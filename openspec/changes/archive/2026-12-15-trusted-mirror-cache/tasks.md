# Tasks

## 1. Persistent Multi-Process Mirror Cache Engine

- [x] 1.1 Replace the in-memory `OrderedDict` cache in `network/mirror_cache.py` with the single-file atomic on-disk format (`entries/<shard>/<sha256>.obj`, bounded JSON header <= 16 KiB + raw body, `O_NOFOLLOW`, `flock`-guarded `.partial-*` staging, atomic `os.replace`, UTC wall-clock `expires_at` with clock-skew cap, `read_only` mode, non-blocking `.gc.lock` LRU garbage collection and dead-partial reclamation, persistent defaults `2 GiB` / `128 MiB` / `4096` entries / `7 days`) and update `CacheTests` in `tests/test_dependency_mirror.py` to verify cross-instance reuse, concurrent reads across eviction, abandoned `.partial-*` reclamation, corrupt/expired cleanup, `read_only` non-mutation, and capacity/entry enforcement.

## 2. CA-Bound Cache Keys and HTTP Cacheability

- [x] 2.1 Update `network/mirror.py` to combine duplicate `Vary` response headers in `header_lines()`, bind `ca_identity` into `Client` and `cache_key()`, exclude Maven `-SNAPSHOT` paths, admit immutable Maven release artifacts and Go `@v/<version>.{info,mod,zip}` objects while keeping `/acl/...`, `Range`/conditional requests, and mutable indexes uncached, implement RFC 9111 `cache_ttl()`/`cacheable()` (`max-age`/`s-maxage` clamping and safe `Vary: Accept-Encoding`/`Accept`), and pass effective TTL to `cache.write()`; add unit tests in `tests/test_dependency_mirror.py` verifying all directives, duplicate `Vary`, CA isolation, Maven `-SNAPSHOT`, Go `@v`, and ACL exclusion.

## 3. Proxy Manifest Binding, Session Wiring, and Preflight

- [x] 3.1 Extend `network/control.py` with optional `--mirror-cache` and `--mirror-cache-readonly` validation (`trusted_path`, caller-owned `0700`, disjoint from `--writable`, installation, policy, CA bundle, and egress runtime) and record `mirror_cache` (`rw`/`ro`/`''`) in `/config/manifest.json`; add tests in `tests/test_network_policy.py` and `tests/test_session.py` verifying overlap, permission, and symlink refusals.
- [x] 3.2 Extend `network/session.py` to accept and forward `--mirror-cache` and `--mirror-cache-readonly`, refuse `--mirror-cache` with `--probe` or `--mode offline` and refuse `--mirror-cache-readonly` without `--mirror-cache`, and bind-mount `/cache:<rw|ro>,nosuid,nodev,noexec` with `EGRESS_MIRROR_CACHE=/cache` (plus `EGRESS_MIRROR_CACHE_RO=1` when read-only) into the egress proxy container only (never into `agent-args`); verify with `tests/test_session.py` (updating `tests/fake_podman.py` if needed).
- [x] 3.3 Update `network/proxy.py` to verify `manifest['mirror_cache']` against `EGRESS_MIRROR_CACHE` / `EGRESS_MIRROR_CACHE_RO` (failing closed on mismatch), instantiate persistent `Cache(Path('/cache'), read_only=...)` when active or ephemeral `/logs/cache` fallback when unset, and pass verified `ca_identity` to `mirror.Client`; verify with proxy manifest mismatch and warm-cache tests in `tests/test_dependency_mirror.py` and `tests/test_session.py`.

## 4. Launcher Wiring, Native Guest Checks, and SELinux Setup

- [x] 4.1 Wire `${XDG_CACHE_HOME:-$HOME/.cache}/hull/mirror` in `launcher/core.sh` `prepare_guest_storage()` (native guest check via `require_native_guest_path`, private `0700` creation and SELinux `container_file_t:s0` labeling via `ensure_guest_dir_chain`, fail-closed without relabeling on existing unlabeled directory, non-creating read-only validation under `<P>_READONLY_STATE=1`, passing `--mirror-cache` strictly to `session.py` outside `--probe` and never mounting it into the agent or session engine); verify with `tests/test_launcher.py` covering mirror/provider/offline launches, `READONLY_STATE=1` (existing and absent), host-share/symlink refusal, SELinux checks, and agent mount exclusion.
- [x] 4.2 Extend `launcher/macos/guest.py` (`native_path` validation for `hull/mirror`) and `setup/setup.py` (`container_labels()` for existing `hull/mirror`); verify with `tests/test_macos_launcher.py` and `tests/test_setup.py`.

## 5. Documentation and Host Smoke Scripts

- [x] 5.1 Update `docs/templates/mirrors.md.tmpl`, `docs/templates/security.md.tmpl`, `docs/templates/macos.md.tmpl`, `docs/templates/windows.md.tmpl`, `docs/templates/linux.md.tmpl`, `docs/setup.md`, and `docs/launcher-contract.md` to document `${XDG_CACHE_HOME:-$HOME/.cache}/hull/mirror/`, its bounds, CA/policy keying, proxy-only isolation, `READONLY_STATE=1` behavior, and VM recreation reset; regenerate rendered docs via `python3 tools/render_docs.py` and verify `python3 tools/render_docs.py --check` and `tests/test_render_docs.py` pass.
- [x] 5.2 Extend `tests/smoke-macos.sh` and `tests/smoke-windows.ps1` with non-destructive checks confirming the trusted mirror cache lives on native guest storage (`~/.cache/hull/mirror`), is never mounted inside the agent container, and is not mutated under `<P>_READONLY_STATE=1`; verify `bash -n`, `shellcheck`, `tools/powershell.sh .`, and `tests/test_areas.py` pass.

## 6. Cross-Cutting Integration and Verification

- [x] 6.1 Run the affected and guardrail test suites (`tools/parallel_tests.py`, Python 3.9 compatibility checks, `tools/legacy-names.py`, `tools/render_docs.py --check`, `tools/powershell.sh .`, `git diff --check`) and verify `git diff network/guard.c network/guard_landlock.h network/guard_seccomp.h` is empty.
- [x] 6.2 Validate setup proxy image rebuild, requalification, and real-host smoke runs on macOS and Windows, recording observed outcomes in `docs/validation.md`.

## Workflow follow-up

- Archive the change (`openspec-archive-change`), sync delta specs into `openspec/specs/`, commit, and merge after review and host validation succeed.
