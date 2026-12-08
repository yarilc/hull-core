# Tasks

## 1. Atomic `late.sock` Publication in Qualification

- [x] 1.1 Update `network/qualify.py`'s `endpoints()` (`late()` thread) to bind `.late.sock.tmp` via `/proc/self/fd/{directory}`, call `server.listen(8)`, and atomically publish `late.sock` with `os.rename(..., src_dir_fd=directory, dst_dir_fd=directory)` (unlinking `.late.sock.tmp` on error), and apply the same bind-listen-rename order in `tests/test_guard.py`'s `create_late()`; verify by adding unit tests in `tests/test_qualification.py` confirming `late.sock` is absent while `listen()` has not returned, accepts immediate connection once published, and cleans up `.late.sock.tmp` on failure, then running `tests/test_qualification.py`.

## 2. TOCTOU-Safe `/proc/<pid>/stat` Termination Checks

- [x] 2.1 Add a TOCTOU-safe `process_gone_or_zombie(pid)` helper (catching `FileNotFoundError` / `ProcessLookupError` and parsing state after `rpartition(')')`) and replace the four racy `stat.exists()` + `stat.read_text()` checks in `tests/test_session.py` (`test_interrupted_start_group_is_terminated_and_stop_recovers_ownership`, `test_stop_respects_the_remaining_deadline`) and `tests/test_qualification.py` (`test_bounded_subprocess_group_cleanup`, `test_ordinary_report_check_interruption_preserves_shutdown_budget`); verify with unit tests covering a vanishing `/proc/<pid>/stat` and a zombie `comm` containing spaces, then running `tests/test_session.py` and `tests/test_qualification.py`.

## 3. Length-Independent `AF_UNIX` Binding in Shared Test Fixtures

- [x] 3.1 Update `tests/test_launcher.py` (`synthetic_install`'s embedded `network/control.py`), `tests/test_session.py` (`FAKE_CONTROL`), and `tests/test_setup.py` (`test_socket_validation_rejects_rootful_and_cr_responses`) to bind `AF_UNIX` sockets through `/proc/self/fd/<dir_fd>/<name>` instead of full absolute paths, and shorten `tests/test_wrapper.py`'s temporary directory prefix to `'core-'` to align with `hull-cobalt` (`86104cd`); verify by adding a regression test in `tests/test_launcher.py` and `tests/test_session.py` exercising `synthetic_install` / `FAKE_CONTROL` under a temporary directory whose `transport/proxy.sock` path exceeds 108 bytes, then running `tests/test_launcher.py`, `tests/test_session.py`, `tests/test_setup.py`, and `tests/test_wrapper.py`.

## 4. Full Verification

- [x] 4.1 Run `git diff --check`, `python3 -I tools/render_docs.py --check`, `python3 -I tools/legacy-names.py .`, `python3 -B -m unittest discover -s tests -p 'test_alignment.py'`, and the full host unit test suite via `python3 -B tools/parallel_tests.py` (with `HULL_TEST_TMPDIR` set to a deep directory path); record any environment-unavailable checks in `docs/validation.md` if needed and confirm zero failures or errors.

## Workflow follow-up

- Archive the change in `hull-core` once implemented and verified.
- Tag a new `hull-ref-*` release in `hull-core` and propagate the shared files (`network/qualify.py` and shared tests) to `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-quartz`, and `hull-slate` via `tools/propagate.py`.
