# Tasks

## 1. Ephemeral Home `notmpcopyup` Mount

- [x] 1.1 Add `notmpcopyup` to `home_mount` in `launcher/core.sh` (`--tmpfs "$AGENT_HOME:rw,nosuid,nodev,$temporary_exec,notmpcopyup,size=512m,mode=1777"`) and update `docs/launcher-contract.md` (temporary mount modes L7) to record `notmpcopyup` on the ephemeral home; verify syntax and shellcheck pass (`bash -n launcher/core.sh && bash tools/shellcheck.sh .`).
- [x] 1.2 Update `tests/test_launcher.py` ephemeral home `--tmpfs` assertions for both default `noexec` and `native.exec_tmp=true` profiles to require `notmpcopyup`, and verify `HULL_TEST_TMPDIR="$PWD/.test-state" python3 -B -m unittest discover -s tests -p 'test_launcher.py' -v` passes.
- [x] 1.3 Add a real-engine regression check in `tests/test_runtime.py` confirming that in shared-state mode an ephemeral `$AGENT_HOME` starts without image-layer leftovers and a nested writable mount below `$AGENT_HOME` (such as `/hull-home/.config/hull-core`) is traversable and writable by the non-root caller; verify with `HULL_RUNTIME_TESTS=1` where a same-host rootless engine is available, or record the environment limitation in `docs/validation.md`.

## 2. Integration Verification and Validation Record

- [x] 2.1 Run `python3 -I tools/select-tests.py` (or the selected unit suites including `test_launcher.py`, `test_alignment.py`, `test_qualification.py`, `test_guard.py`) plus `git diff --check`, and record the verification outcome in `docs/validation.md`.

## Workflow follow-up

- Archive the change once implementation and verification are complete.
- Tag the next `hull-ref-*` release and propagate `launcher/core.sh` and updated shared tests across sibling wrappers via `tools/propagate.py`.
