# Tasks

## 1. Session container engine defaults and reconciliation (`hull-core`)

- [x] 1.1 Update `launcher/engine/containers.conf` to set `pids_limit = 512` and explicit private namespace defaults (`utsns`, `ipcns`, `pidns`).
- [x] 1.2 Update `launcher/core.sh` `launcher_identity()` and `engine_reconcile()` to include the PID namespace inode, skip cross-namespace owners, and pass `--all` to `engine ps` so stopped engines and their volumes are cleaned up. Verify with `bash -n launcher/core.sh` and unit tests.

## 2. Qualification locking and LSM observation (`hull-core`)

- [x] 2.1 Update `network/qualify.py` to acquire `bootstrap_lock` for both `bootstrap` and `check` when `needs_gate` is true, and add `lsm_mode()` in `network/platform_check.py`. Add unit tests in `tests/test_platform.py` and verify `tests.test_platform` and `tests.test_qualification` pass.

## 3. Proxy teardown and mirror hardening (`hull-core`)

- [x] 3.1 Update `network/proxy.py` (`retry_gate()` cancellation on failure/timeout) and `network/mirror.py` (`MAX_CONCURRENT_REWRITES = 8` semaphore, combined `Cache-Control` headers, `go_route()` `.`/`..` rejection, `/-/*.tgz` npm artifact detection). Add unit tests in `tests/test_dependency_mirror.py` and verify with `python3 -B -m unittest tests.test_dependency_mirror tests.test_network_policy tests.test_mux`.

## 4. Verification and validation record

- [x] 4.1 Run `tools/select-tests.py`, unit tests, static checks (`bash -n`, `legacy-names.py`, `render_docs.py --check`, `git diff --check`, `openspec validate --strict`), and Python 3.9 compilation via parallel Gemini Hydrogen subagents; record results in `docs/validation.md`.
