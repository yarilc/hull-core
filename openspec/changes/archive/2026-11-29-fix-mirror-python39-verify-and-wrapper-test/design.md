# Design

## Context

See `proposal.md` for motivation and real-host Rocky Linux 9 reproduction details.

On native Linux hosts such as Rocky Linux 9 (`Python 3.9.25`), the managed launcher and host management subcommands (`setup/setup.py`, `setup/toolchains.py`, `setup/mirrors.py`, `network/session.py`, `network/qualify.py`) run directly on host Python, whereas `network/proxy.py` and `network/mux.py` run exclusively inside the Alpine proxy container (`Python 3.12+`) and Debian runtime container (`Python 3.11`).

`network/mirror.py` is the only async module executed in both contexts: inside the proxy container during `mirror` sessions and directly on host Python when `setup/mirrors.py` runs `--container-mirror verify`. Three Python 3.9 incompatibilities exist in this shared path:

1. `network/mirror.py` calls `asyncio.timeout(...)` (added in Python 3.11) in `forward_response` (line 381), `index_data` (line 456), and `Client.connect` (line 507).
2. `network/mirror.py` passes `ssl_shutdown_timeout=1` (added in Python 3.11) to `asyncio.open_connection(...)` in `Client.connect` (line 518).
3. `setup/mirrors.py:verify_profiles` (line 175) catches `(OSError, asyncio.IncompleteReadError, asyncio.LimitOverrunError)` without `asyncio.TimeoutError`; on Python 3.11+ `asyncio.TimeoutError` aliases builtin `TimeoutError` (an `OSError` subclass), whereas on Python 3.9 it inherits directly from `Exception`.

Separately, full unit discovery in `tests/test_setup_wrapper.py:277` still asserts `'must be offline or unrestricted'` for an invalid `SANDBOX_CONTAINER_NETWORK` override after `add-read-only-dependency-mirror` updated the error message to `'must be offline, mirror or unrestricted'`.

## Goals / Non-Goals

**Goals:**
- Run `network/mirror.py` and `setup/mirrors.py --container-mirror verify` cleanly on host Python 3.9+ without changing timeout durations, TLS verification, socket cleanup, or fail-closed denial reasons on Python 3.11+.
- Report `asyncio.TimeoutError` cleanly as `failed upstream unavailable` with exit status `1` in `setup/mirrors.py:verify_profiles` across Python 3.9+.
- Keep `tests/test_setup_wrapper.py` aligned with `mirror` mode admission and error diagnostics.
- Add automated regression coverage that verifies these paths directly on both Python 3.9.25 (via the offline Rocky Linux 9 container image in the working session) and Python 3.11/3.12.

**Non-Goals:**
- Backporting `network/mux.py` or `network/proxy.py` to Python 3.9: those modules execute solely inside the pinned runtime and proxy container images (`Python 3.11+`), and `tools/adoption-run.sh` already runs unit tests in the runtime image when host Python is older than 3.11.
- Changing any mirror routing, caching, TLS policy, or CLI interface.

## Decisions

### D1: Replace `asyncio.timeout(...)` in `network/mirror.py` with `asyncio.wait_for(...)`

- **Decision:** Wrap the bounded bodies of `forward_response` (300 s), `index_data` (20 s), and `Client.connect` (15 s) in small local coroutines awaited via `asyncio.wait_for(..., timeout)`.
- **Rationale:** `asyncio.wait_for` has been standard since Python 3.7 and applies the same total wall-clock budget over the whole loop/transfer. When the outer timeout fires inside `Client.connect`, `asyncio.wait_for` cancels the inner coroutine, which triggers `except BaseException: peer.close(); raise` so any open socket is closed immediately, and then surfaces `asyncio.TimeoutError`—matching `asyncio.timeout` behavior on Python 3.11+.
- **Alternative considered:** Writing a custom `asyncio.timeout` backport context manager. Rejected because `asyncio.wait_for` over a short nested coroutine is simpler, uses only stdlib primitives, and avoids subtleties around task cancellation counting on Python 3.9.

### D2: Gate `ssl_shutdown_timeout=1` on `sys.version_info >= (3, 11)`

- **Decision:** Pass `ssl_shutdown_timeout=1` to `asyncio.open_connection(...)` in `Client.connect` only when `sys.version_info >= (3, 11)`. Keep `ssl_handshake_timeout=5` (available since Python 3.7) unconditionally.
- **Rationale:** Preserves exact proxy-container shutdown behavior on Python 3.11/3.12+ while avoiding `TypeError: create_connection() got an unexpected keyword argument 'ssl_shutdown_timeout'` on host Python 3.9/3.10.
- **Alternative considered:** Dropping `ssl_shutdown_timeout=1` everywhere. Rejected because keeping bounded TLS shutdown in the long-lived proxy container (Python 3.12+) avoids slowing down connection teardown under misbehaving upstreams.

### D3: Catch `asyncio.TimeoutError` explicitly in `setup/mirrors.py:verify_profiles`

- **Decision:** Change line 175 of `setup/mirrors.py` to `except (OSError, asyncio.TimeoutError, asyncio.IncompleteReadError, asyncio.LimitOverrunError):`.
- **Rationale:** On Python 3.9, `asyncio.TimeoutError` is not an `OSError`, so DNS/connect/drain/index timeouts during `--container-mirror verify` would otherwise abort with a traceback instead of printing `<profile> <upstream> failed upstream unavailable` and continuing to report remaining upstreams. On Python 3.11+, listing both `OSError` and `asyncio.TimeoutError` is harmless and explicit.

### D4: Align `tests/test_setup_wrapper.py` with `mirror` mode

- **Decision:** Update `test_managed_real_wrapper_applies_saved_modes_and_the_offline_default` in `tests/test_setup_wrapper.py` to assert `'must be offline, mirror or unrestricted'` for an invalid override, and include `'mirror'` (with a valid `runtime_dir` and `proxy_image` in saved preferences) in the tested saved modes.
- **Rationale:** Matches the current reference shell launcher behavior (`offline`, `mirror`, `unrestricted`) and closes the failure observed during pre-tag unit discovery.

## Risks / Trade-offs

- [Python 3.9 `asyncio.wait_for` cancellation on slow upstream close] -> In `Client.connect`, `except BaseException: peer.close(); raise` guarantees the socket is closed before `CancelledError` unwinds; in `Client.fetch`, `finally: writer.close()` closes the stream writer if `index_data` or `forward_response` times out.
- [Shared code changes invalidate qualification records on existing installations] -> `network/mirror.py` and `setup/mirrors.py` are digested by `network/qualification_records.py` (`SHARED_CODE`), so installed releases cleanly trigger requalification / `--container-setup` after upgrading, as intended.
- [Proxy image and runtime containers are unaffected on Python 3.11+] -> Verified by running both Python 3.9.25 (Rocky 9 offline image) and Python 3.11/3.12 test suites in the working session.
