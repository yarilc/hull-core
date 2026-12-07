# Proposal: Harden session container engine, qualification, and mirror/proxy

## Why

Wave 3 of the adversarial security and architecture review closes the remaining operational and containment gaps in the session container engine, qualification gate, and egress proxy/mirror while preserving 100% compatibility with `rocky9-systemd-toolchain` and `al2023-systemd-toolchain`:

1. **Session engine defaults & reconcile safety (`[C1, M8a]`):**
   - `launcher/engine/containers.conf` sets no default `pids_limit` or explicit private namespace defaults (`utsns`, `ipcns`, `pidns`) for nested containers.
   - `launcher/core.sh:engine_reconcile()` lists only running engines (`ps` without `--all`), leaking stopped/crashed engine containers and their anonymous `/var/lib/hull-engine` volumes, and compares `<pid>-<starttime>` without PID-namespace binding (risking killing a live engine belonging to another PID namespace).
2. **Qualification locking and LSM observation (`[H10]`):**
   - `network/qualify.py` acquires `bootstrap_lock` only for `bootstrap`, leaving concurrent `check` runs on SELinux/AppArmor hosts (`reusable=False`) racing on qualification and `records.publish()`.
   - `network/platform_check.py` relies solely on Podman booleans without an explicit helper to inspect kernel LSM enforcement state (`/sys/fs/selinux/enforce`, `/sys/module/apparmor/parameters/enabled`).
3. **Egress proxy & mirror resilience (`[L1, L2, L3]`):**
   - `network/mirror.py` allows up to 48 concurrent 4 MiB metadata rewrites without a global concurrency semaphore (proxy OOM DoS), drops duplicate `Cache-Control` headers, accepts `..@v1.0.0` in `go_route()`, and treats any `.tgz` suffix as an npm artifact even when not under `/-/`.
   - `network/proxy.py:retry_gate()` does not cancel `relay` on rejection/timeout when `state['reading'] == False`, stalling teardown up to 300 seconds.

## What Changes

- **`launcher/engine/containers.conf`:** Set `pids_limit = 512` and explicit `utsns = "private"`, `ipcns = "private"`, `pidns = "private"` for nested containers (keeping `--systemd=always`, `--network=host`, and `--network=none` intact for `rocky9-systemd-toolchain` and `al2023-systemd-toolchain`).
- **`launcher/core.sh`:** Include the PID namespace inode in `launcher_identity()` (`<pid>-<starttime>-<pidns>`), skip cross-namespace owners in `engine_reconcile()`, and pass `--all` to `engine ps` so stopped/crashed engine containers and their volumes are cleaned up.
- **`network/qualify.py` & `network/platform_check.py`:** Acquire `bootstrap_lock` for both `bootstrap` and `check` when `needs_gate` is true, and add `platform_check.lsm_mode()` to observe kernel SELinux/AppArmor enforcement state.
- **`network/mirror.py` & `network/proxy.py`:** Add `MAX_CONCURRENT_REWRITES = 8` semaphore around `index_data()`, combine duplicate `Cache-Control` headers, reject `.`/`..` module segments in `go_route()`, tighten npm tarball matching in `cache_key()`, and cancel `relay` promptly on `retry_gate()` failure/timeout.

## Capabilities

### Modified Capabilities
- `session-container-engine`: Nested default `pids_limit`/private namespaces and PID-namespace-safe `--all` engine reconciliation.
- `network-egress`: Locked concurrent `qualify.py check`, kernel `lsm_mode()` observation, and prompt `retry_gate()` teardown.
- `dependency-mirror`: Bounded concurrent metadata rewrites, combined `Cache-Control` headers, strict `go_route()` segment checks, and `/-/*.tgz` npm artifact detection.

## Impact

- Shared files in `hull-core` propagate cleanly to all five wrappers via `hull-ref-5`.
- Preserves 100% compatibility with `rocky9-systemd-toolchain` and `al2023-systemd-toolchain` (`--systemd=always`, `--network=host` to `127.0.0.1:18081`, `--network=none`).
