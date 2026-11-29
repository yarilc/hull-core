# Tasks

## 1. Python 3.9 compatibility in `network/mirror.py` and `setup/mirrors.py`

- [x] 1.1 Update `network/mirror.py` (`forward_response`, `index_data`, and `Client.connect`) to enforce the 300 s, 20 s, and 15 s timeouts using `asyncio.wait_for` instead of `asyncio.timeout`, and pass `ssl_shutdown_timeout=1` to `asyncio.open_connection` only when `sys.version_info >= (3, 11)`. Verify with `test_dependency_mirror` on host Python 3.11 and with real HTTPS `Client.verify` / `connect` / `index_data` / `forward_response` tests on Python 3.9.25 inside the local offline Rocky Linux 9 image (`c7307cfbcff9`).
- [x] 1.2 Update `setup/mirrors.py:verify_profiles` to catch `asyncio.TimeoutError` alongside `(OSError, asyncio.IncompleteReadError, asyncio.LimitOverrunError)`, and add unit tests in `tests/test_mirror_profiles.py` and `tests/test_dependency_mirror.py` verifying that `asyncio.TimeoutError` reports `<profile> <upstream> failed upstream unavailable` with exit status `1` and that `Client.verify` succeeds over TLS on Python 3.9 without `asyncio.timeout` or `ssl_shutdown_timeout`. Verify both suites pass on Python 3.9.25 (`c7307cfbcff9`) and Python 3.11/3.12.

## 2. Align `tests/test_setup_wrapper.py` with `mirror` mode

- [x] 2.1 Update `tests/test_setup_wrapper.py:test_managed_real_wrapper_applies_saved_modes_and_the_offline_default` to assert `'must be offline, mirror or unrestricted'` for invalid `SANDBOX_CONTAINER_NETWORK` overrides and cover saved `mirror` mode admission (`runtime_dir` + `proxy_image`). Verify `test_setup_wrapper` passes in full inside offline `localhost/docgen:1.0.0` (non-root private `0700` tmpfs) and on Python 3.9.25 (`c7307cfbcff9`).

## 3. Integration verification and validation record

- [x] 3.1 Run full unit discovery in offline `localhost/docgen:1.0.0` (non-root private `0700` tmpfs, verifying 0 failures across all non-git tests), host unit tests (`tests.test_agent_profile`, `tests.test_alignment`, `tests.test_image_pins`, `tests.test_dependency_mirror`, `tests.test_propagate`, `tests.test_adoption_run`), Python 3.9.25 host-module sweep in `c7307cfbcff9`, `py_compile`, `git diff --check`, and `openspec validate fix-mirror-python39-verify-and-wrapper-test --strict`, and record the results in `docs/validation.md`.

## Follow-up after closure

- On the native Rocky Linux 9 host (`Python 3.9.25`): pull `main`, refresh setup, and re-run `sandbox-container --container-mirror verify` against `rocky9`, `al2023`, and `langs-public`.
- Tag `sandbox-ref-37` after updating the reference parity row in `docs/network-contract.md` and recording the tag section in `docs/validation.md`, then run full runner modes on WSL and native Linux as follow-up.
