# Proposal

## Why

Real-host testing on native Rocky Linux 9 (`Python 3.9.25`) revealed that `--container-mirror verify` crashes with `AttributeError: module 'asyncio' has no attribute 'timeout'` because `setup/mirrors.py` runs on host Python and calls `network/mirror.py`, which uses Python 3.11+ `asyncio` APIs (`asyncio.timeout` and `ssl_shutdown_timeout=1`), while `setup/mirrors.py` does not catch `asyncio.TimeoutError` (which is not an `OSError` subclass on Python 3.9). In addition, full unit test discovery before tagging `sandbox-ref-37` surfaced a stale mode-error assertion in `tests/test_setup_wrapper.py` that still expects `'must be offline or unrestricted'` instead of `'must be offline, mirror or unrestricted'`.

## What Changes

- Make `network/mirror.py` compatible with host Python 3.9+ while preserving identical timeouts, TLS verification, and cleanup semantics on Python 3.11+:
  - Replace `asyncio.timeout(...)` calls in `forward_response`, `index_data`, and `Client.connect` with Python 3.9-compatible timeout enforcement (`asyncio.wait_for` and monotonic deadline bounding).
  - Pass `ssl_shutdown_timeout=1` to `asyncio.open_connection(...)` in `Client.connect` only on Python 3.11+ (`sys.version_info >= (3, 11)`).
- Catch `asyncio.TimeoutError` alongside `(OSError, asyncio.IncompleteReadError, asyncio.LimitOverrunError)` in `setup/mirrors.py:verify_profiles` so probe timeouts report `<profile> <upstream> failed upstream unavailable` and exit `1` on Python 3.9 as well as Python 3.11+.
- Update `tests/test_setup_wrapper.py` to expect `'must be offline, mirror or unrestricted'` for invalid `SANDBOX_CONTAINER_NETWORK` overrides (and cover saved `mirror` mode admission).
- Add unit tests in `tests/test_mirror_profiles.py` and `tests/test_dependency_mirror.py` covering `verify_profiles` timeout handling and `Client.connect` / `Client.verify` / `index_data` / `forward_response` timeout enforcement without relying on Python 3.11-only APIs.

## Capabilities

### New Capabilities
<!-- None -->

### Modified Capabilities
- `dependency-mirror`: Require host `--container-mirror verify` to operate on supported host Python 3.9+ runtimes without Python 3.11-only asyncio APIs and to report upstream probe timeouts as failures rather than uncaught exceptions.

## Impact

- Shared code: `network/mirror.py`, `setup/mirrors.py` (propagated to sibling wrappers via `sandbox-ref-37`).
- Shared tests: `tests/test_mirror_profiles.py`, `tests/test_dependency_mirror.py`.
- Reference-only test: `tests/test_setup_wrapper.py`.
- Validation record: `docs/validation.md` (working-session verification on both Python 3.9.25 and Python 3.12/3.11).
- No breaking CLI, configuration, or security policy changes.
