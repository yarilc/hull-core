# Proposal

## Why

The `verify` CI job on `hull-core` failed during the parallel `Host unit tests` step (`logs_129674284033.zip`) due to two pre-existing race conditions under 4-worker parallel load: a bind-before-listen race on `late.sock` in the qualification gate and a `/proc/<pid>/stat` TOCTOU race in session process-termination checks. Separately, a recent CI fix on `hull-cobalt` (`86104cd`) worked around an `AF_UNIX` 108-byte `sun_path` limit hit under `HULL_TEST_TMPDIR` by shortening a wrapper test directory prefix; the underlying cause lives in shared test fixtures in `hull-core` that bind Unix sockets using full absolute paths instead of directory file descriptors. Fixing all three issues structurally in `hull-core` stabilizes CI across `hull-core` and, upon propagation, all sibling wrappers.

## What Changes

- Publish the qualification gate's late Unix positive-control socket (`late.sock`) atomically after `listen()` in `network/qualify.py` (bind a hidden temporary sibling, call `listen()`, then `os.rename()` onto `late.sock`, with cleanup on failure), eliminating the window where `late.sock` is visible on disk before the kernel accepts connections (`ECONNREFUSED`). Apply the same listen-before-publish ordering in `tests/test_guard.py` for consistency.
- Replace racy `stat.exists()` + `stat.read_text()` checks on `/proc/<pid>/stat` with TOCTOU-safe helpers in `tests/test_session.py` and `tests/test_qualification.py` that handle `FileNotFoundError` / `ProcessLookupError` as process exit and parse the state field after the closing `)` of the process name.
- Bind synthetic `AF_UNIX` sockets through `/proc/self/fd/<dir_fd>/<name>` in shared test fixtures (`tests/test_launcher.py`'s `synthetic_install`, `tests/test_session.py`'s `FAKE_CONTROL`, and `tests/test_setup.py`) so host unit tests never hit Linux's 108-byte `sun_path` limit regardless of `HULL_TEST_TMPDIR` length or wrapper temporary-directory prefixes (addressing the root cause behind `hull-cobalt` commit `86104cd`), and align `tests/test_wrapper.py` temporary-directory prefix hygiene.
- Add regression unit tests covering atomic `late.sock` readiness, `/proc/<pid>/stat` disappearance during polling, and `AF_UNIX` socket binding under a deep temporary directory exceeding 108 bytes.

## Capabilities

### New Capabilities

### Modified Capabilities
- `network-egress`: Require the qualification gate's late Unix positive-control socket (`late.sock`) to be listening before it becomes visible at its final path.
- `unit-test-runner`: Require shared host unit test fixtures to tolerate arbitrary `HULL_TEST_TMPDIR` path lengths beyond the 108-byte `AF_UNIX` limit and to avoid `/proc/<pid>/stat` TOCTOU races under parallel execution.

## Impact

- **Production shared code (qualified)**: `network/qualify.py` (in `SHARED_CODE` in `network/qualification_records.py`; changes qualification code identity and will be propagated to sibling wrappers on the next `hull-ref-*` tag).
- **Shared tests**: `tests/test_launcher.py`, `tests/test_session.py`, `tests/test_qualification.py`, `tests/test_setup.py`, `tests/test_guard.py`.
- **Per-wrapper reference test**: `tests/test_wrapper.py`.
- **Sibling wrappers**: Once tagged and propagated via `tools/propagate.py`, all five wrappers (`hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, `hull-slate`) inherit the structural `AF_UNIX` directory-descriptor fix, the `late.sock` fix, and the `/proc/<pid>/stat` race fix.
