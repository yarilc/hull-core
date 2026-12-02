# Proposal

## Why

The reference's unit discovery takes 974 s for 733 tests (Python 3.12, `docgen:1.0.0`, measured on 2026-12-02 with `--durations`). `tests/test_launcher.py` alone takes 763 s of that, 78 %. It runs:
- in every change that touches the launcher core or the setup modules it calls;
- in every adoption of a wrapper, which runs it twice in Codex, Pi and Antigravity.

An independent review of the test suites and measurements of one launch found six causes. None needs a change to production code:

1. **The fake engine is slow to start.** One fixture launch takes about 1.35 s and makes 13 calls to `tests/fake_podman.py`. Each call takes about 71 ms, against 25 ms for a bare `python3`, because the fake imports `json`, `re` and `pathlib` at every start. A spike with lighter imports cut a launch to 1.07 s with the same log.
2. **Tests wait out production bounds.** Tests that stall a bounded engine call wait out the real `timeout(1)` bounds of 10 s and 2 s. Several tests repeat the 5 s signal grace for every signal.
3. **Value tables run as full launches.** `test_budget_rules_match_shared_python_module` makes 78 full launches and takes 112 s. Its 22 kernels × `[cpu memory pids]` leg can never differ: `process_budget_rule` answers `cgroup` before it reads the kernel.
4. **Option matrices run their full product** where one option does not change the result of another. `test_shell_option_is_equivalent` already proves that the shell flag does not change the created command.
5. **Some tests can never fail:**
   - an AF_UNIX socket bound in every `setUp`, used only by a test of a variable the core no longer reads;
   - loops over `OTHER_AGENT_YOLO`, which no code reads;
   - helpers in `tests/test_wrapper.py` that no test calls.

   The socket is also the reason for the 94 errors that `test_launcher` reports in agent sessions, which refuse AF_UNIX binds.
6. **Everything runs in one process,** on hosts with 4 CPUs.

## What Changes

- **Lighter fake engine.** `tests/fake_podman.py` keeps its commands, `FAKE_*` controls and JSON-lines log, but starts with only `os`, `sys`, `time` and `signal`. It encodes its records itself and imports `json` only to read a JSON control.
- **Scaled bounds in tests.** A test that stalls an engine call bounded by `timeout(1)` installs a test `timeout` that shortens the bound and logs the nominal one. The test then asserts the nominal bound instead of waiting for it. The healthy-session test also uses the log, to prove that `build`, `create` and `start` are never bounded. With the log as proof, one 21 s session replaces a 21 s build plus a 21 s session.
- **Budget rule tables without launches:**
  - The Python rules of `network/agent_budgets.py` get a table test.
  - The core's `process_budget_rule` is compared with them over every kernel in one Bash process, which runs the function's text from `launcher/core.sh`.
  - Full launches remain only to show how each outcome is wired into the created command.
- **Each-choice matrices.** A launch matrix covers each value of each option at least once. The full product remains only where options interact, for example the network mode and the process-budget mechanism.
- **Value tables through an early-exit probe.** Accepted values of a validated variable are checked through a launch that a later validation stops before any engine query. A rejected value in the same probe proves the order.
- **Removed:**
  - the `setUp` socket;
  - `test_former_socket_override_is_ignored`;
  - the inert `OTHER_AGENT_YOLO` inputs;
  - four non-`1` values of the removed delegation variable;
  - the dead helpers of `tests/test_wrapper.py`.
- **Deadlines instead of fixed short waits** where a test waits for the fake to start the session. Parallel load then cannot make the test signal too early.
- **A repeated SIGTERM in the setup PTY helper.** `pty_run` in `tests/test_setup.py` repeats its SIGTERM while the child neither exits nor writes. Python's `input()` loses a signal that arrives between its prompt and its read. A loaded host makes that likely, and the parallel runner exposed it in `test_setup_wrapper`.
- **One test class per launcher contract phase** (arguments, host and state, mounts and image, session engine, creation, shutdown), plus the existing agent-profile class.
- **A parallel unit runner,** `tools/parallel_tests.py`:
  - It runs the unit modules in spawned worker processes, one test at a time, with the slowest tests reported.
  - A class with class or module fixtures runs whole in one worker.
  - A class marked to run alone runs after the parallel phase.
  - It works on Python 3.9 and later.
- **Documentation and record:**
  - `AGENTS.md` names the runner in its testing guidelines.
  - `docs/launcher-test-map.md` and `docs/launcher-contract.md` drop the removed case.
  - `docs/validation.md` records the measured times before and after.
  - The shared test files change, so the change closes with the next reference tag.

Not in this change:
- production code (`launcher/`, `setup/`, `network/`);
- the other slow modules (`test_session`, `test_mux`, `test_setup_wrapper`);
- selection of tests by area;
- the wrappers' adoption perimeter.

## Capabilities

### New Capabilities

- `unit-test-runner`: the reference's parallel runner for the unit modules, with its scheduling, isolation and report rules.

### Modified Capabilities

- `shared-launcher`: the requirement "Shared launcher tests" gains the rules that keep the shared launcher tests fast:
  - phase classes;
  - no test waits out a production bound;
  - shared rule tables compared without launches;
  - each-choice matrices.

## Impact

**Changed:**
- `tests/test_launcher.py`, `tests/fake_podman.py` and the PTY helper in `tests/test_setup.py`, all shared, so the wrappers receive them with the tag;
- `tests/test_wrapper.py` (reference only);
- new `tools/parallel_tests.py` with its tests in `tests/test_parallel_tests.py`, reference only like the other tools;
- `AGENTS.md`, `docs/launcher-test-map.md`, `docs/launcher-contract.md` and `docs/validation.md`.

**Unchanged:**
- every behavior the launcher tests verify;
- the fake engine's log format and controls, so test helpers and `tools/propagate.py` checklist rules keep working;
- the list of shared files in `tests/test_alignment.py`;
- the runtime suites.

**Target:** in `docgen:1.0.0` on 4 CPUs:
- the serial `test_launcher` run at most half of today's 763 s;
- the unit discovery through the runner under 5 minutes, against 974 s today.
