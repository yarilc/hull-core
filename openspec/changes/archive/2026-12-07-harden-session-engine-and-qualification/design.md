# Design: Harden session container engine, qualification, and mirror/proxy

## Decisions

### D1: Session engine nested defaults & PID-namespace-safe reconciliation
- `launcher/engine/containers.conf` adds `pids_limit = 512`, `utsns = "private"`, `ipcns = "private"`, and `pidns = "private"` under `[containers]`. Nested systemd containers (`rocky9-systemd-toolchain`, `al2023-systemd-toolchain`) continue to run cleanly with `--systemd=always` and `--network=host`/`--network=none`.
- `launcher/core.sh:launcher_identity()` formats `<pid>-<starttime>-<pidns>` (using the inode of `/proc/self/ns/pid`, falling back to `<pid>-<starttime>` if `/proc/self/ns/pid` is unreadable).
- `engine_reconcile()` queries `engine ps --all --filter "label=hull-engine.owner"` so stopped/crashed engines and their anonymous volumes are reclaimed, and skips any engine whose `<pidns>` differs from the current launcher's PID namespace.

### D2: Qualification locking on `check` and kernel LSM observation
- `network/qualify.py:main()` acquires `bootstrap_lock(identity, paths, gate.deadline)` whenever `needs_gate` is True and `args[0] in ('bootstrap', 'check')`, re-checking fingerprint and `reusable_report()` after waiting.
- `network/platform_check.py` adds `lsm_mode()` returning `{'selinux': 'enforcing'|'permissive'|'disabled'|'unknown', 'apparmor': 'enabled'|'disabled'|'unknown'}` by reading `/sys/fs/selinux/enforce` and `/sys/module/apparmor/parameters/enabled` when accessible.

### D3: Proxy `retry_gate()` teardown & mirror parser/memory hardening
- `network/proxy.py:retry_gate()` tracks `succeeded = False`, sets `succeeded = True` only on clean exit from the `async with` block, and cancels `relay` in `finally:` whenever `state['reading'] or not succeeded`.
- `network/mirror.py` guards `index_data()` with a per-`Mirror` `asyncio.Semaphore(MAX_CONCURRENT_REWRITES)` (`MAX_CONCURRENT_REWRITES = 8`), combines duplicate `cache-control` headers with `, `, rejects `module in ('.', '..')` in `go_route()`, and checks `'/-/' in destination.suffix and destination.suffix.endswith('.tgz')` for npm artifacts in `cache_key()`.
