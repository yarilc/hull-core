# Tasks

All test runs use `docgen:1.0.0` with a private executable tmpfs as `SANDBOX_TEST_TMPDIR`, as in the design's measurements, unless a task names the Rocky 9 image (`c7307cfbcff9`, Python 3.9).

A mutation check runs on a copy of the checkout in the container's tmpfs, never in the working tree.

## 1. Parallel runner

- [x] 1.1 Add `tools/parallel_tests.py` as in design D7:
  - the options `-j`, `-s`, `-p`, `-k` and `--durations`, plus names;
  - spawned workers;
  - class groups for class and module fixtures;
  - `run_alone` classes after the parallel phase;
  - per-test durations, subtest failures and unfinished tests when the pool breaks;
  - the report and the exit status.

  Add `tests/test_parallel_tests.py` with the synthetic `tests` directory of D7.

  Verify:
  - the new tests pass under Python 3.12 (Docgen) and Python 3.9 (Rocky image);
  - `python3 -B tools/parallel_tests.py` on the reference reports the same run and skip counts as `python3 -B -m unittest discover -s tests`, today's 733 run and 85 skipped, with the same 42 `git` errors in Docgen.

## 2. Fake engine startup

- [x] 2.1 Rewrite the start of `tests/fake_podman.py` as in design D1: the minimal imports, the path helper, the record encoder and lazy `json` for reading. Add `FakeEngineTests` to `tests/test_launcher.py`, comparing the encoder with `json.dumps` over the D1 table.

  Verify:
  - `test_launcher`, `test_wrapper`, `test_alignment` and `test_propagate` pass;
  - the alignment scan finds no agent identifier;
  - the probe of the design's Context shows one fixture launch at about 1.1 s or less, with the same 13 records as before.

## 3. Bounded calls without production waits

- [x] 3.1 Add the test `timeout` helper of design D2. Use it in:
  - `test_stalled_read_only_query_is_bounded`;
  - `test_cleanup_failure_or_stall_preserves_application_status`;
  - `test_interrupted_creation_recovery_calls_are_bounded`;
  - `test_stalled_controls_and_repeated_signal_are_bounded`;
  - the attached phase of `test_signal_matrix_is_bounded_in_creation_and_attachment`.

  Each asserts the nominal bounds from the log. Rewrite `test_healthy_build_and_session_outlive_shutdown_budget` with the log-only shim and a single 21 s start delay.

  Verify:
  - the tests pass;
  - their durations drop in the `--durations` output;
  - on a mutated copy where `engine()` uses `30s` instead of `10s`, the stalled-query test fails on the nominal bound;
  - on a mutated copy where `start` runs under `timeout`, the healthy-session test fails.

## 4. Budget rules as tables

- [x] 4.1 Implement design D3 in `tests/test_launcher.py`:
  - the Python table test of `network/agent_budgets.py`;
  - the one-process comparison of the core's `process_budget_rule` over every kernel × controllers pair;
  - the remaining 13 launches (3 mechanisms, 4 manager cases, 6 accepted-value rows);
  - the reduced kernel × controllers loop of `test_budgets_follow_delegated_controllers`.

  Verify:
  - the tests pass;
  - on a mutated copy where the kernel threshold reads `>= 15`, the table comparison fails naming `5.14`;
  - on a mutated copy where the function is renamed, the test fails with the layout message. An indented closing
    brace is not a failure: the extracted text then ends at the next function's brace and still holds the whole
    function.

## 5. Matrices, probes, removals and deadlines

- [x] 5.1 Reduce the matrices listed in design D4 and keep the full products it names. Verify that the tests pass, and that each reduced test still runs every value of every option once, by reading its cases.

- [x] 5.2 Rewrite `test_boolean_forms_and_invalid_values` as the early-exit probe with its negative control (design D4).

  Verify:
  - every accepted form stops with the `MEMORY_LIMIT` message and no engine call;
  - `maybe` stops with the boolean's own message;
  - the test takes under 2 s.

- [x] 5.3 Remove what design D5 lists:
  - the `setUp` socket and `test_former_socket_override_is_ignored`;
  - every `OTHER_AGENT_YOLO` input;
  - the four non-`1` delegation values;
  - the dead helpers and tables of `tests/test_wrapper.py`.

  In the same task, update:
  - the `test_socket_only_required_when_enabled` row of `docs/launcher-test-map.md`;
  - the phase 3-4 covering tests in `docs/launcher-contract.md`.

  Verify:
  - `grep` finds no `OTHER_AGENT_YOLO` or the removed test name in the two test files or in those documents, and the only
    `socket.socket` left is the synthetic control helper's proxy socket, which `network/session.py` waits for;
  - `test_wrapper` passes;
  - under a seccomp profile that refuses `AF_UNIX` sockets, `test_launcher` reports no `setUp` error, where it reported
    one for every launcher case before. The working session refuses `AF_UNIX` but its workspace has no POSIX
    permissions, so the whole module cannot pass there.

- [x] 5.4 Apply the deadlines of design D5:
  - `wait_marker` at 20 s;
  - `test_int_and_hup_forwarding` waits for `.started`;
  - the forwarding tests use `communicate` timeouts of 25 s.

  Move `test_lifetime_notice_preserves_status` into a `run_alone` lifetime class, with 4 boundary attempts and a session of about 0.5 s.

  Verify that the lifetime test passes alone and through the runner.

- [x] 5.5 Make `pty_run` in `tests/test_setup.py` repeat its SIGTERM while the child neither exits nor writes, keeping its 30 s deadline (design D5, setup PTY helper). Added during task 7.2 with the operator's approval.

  Verify:
  - `test_setup` and `test_setup_wrapper` pass under Python 3.12 and 3.9;
  - with 8 busy CPUs, 12 runs of `test_managed_rerun_reviews_saved_defaults_without_inheriting_launch_values` pass with the new helper, where the old helper failed some of them.

## 6. Phase classes

- [x] 6.1 After `git log -- tests/test_launcher.py` shows no change by another session since this change started, move the cases into the classes of design D6, with a shared base class. Add a note to `docs/launcher-test-map.md` that the shared cases are grouped by phase class.

  Verify:
  - the number of tests equals the count after group 5;
  - each class's `-k` pattern selects only its own cases;
  - `test_launcher` and `test_wrapper` pass serially and through the runner.

## 7. Guidelines, measurements and record

- [x] 7.1 Update "Testing Guidelines" in `AGENTS.md`: the runner, phase selection with `-k`, and the serial form. Check that every command written there runs as written.

- [x] 7.2 Measure and check stability:
  - the serial `test_launcher` with `--durations`;
  - the unit discovery, serially and through the runner with 4 workers three times in a row;
  - one runner pass with 8 workers;
  - one runner pass of `test_launcher` and `test_wrapper` under Python 3.9 in the Rocky image.

  Targets:
  - the serial `test_launcher` at most 380 s;
  - the 4-worker unit discovery under 300 s;
  - no failure in any pass.

  Also run:
  - `git diff --check`;
  - `openspec validate speed-up-launcher-tests --strict`;
  - a Python 3.9 compile of `tools/parallel_tests.py` and `tests/fake_podman.py`.

  `tools/shellcheck.sh` is not required, because no `*.sh` file changes.

  Record in `docs/validation.md`, under a section for the next free `sandbox-ref-N`:
  - the times before (design Context) and after;
  - the checks;
  - the follow-up as pending.

  Update the reference row of `docs/network-contract.md`.

## Follow-up after closure

- On WSL and on the native Linux host (Rocky 9), run the unit discovery serially and through `tools/parallel_tests.py`, and `bash tests/run-runtime.sh --wrapper`. Record the times and results in the tag's section of `docs/validation.md`.

## Workflow follow-up

- Archive the change with its spec sync, commit on a branch, merge into `main` and tag the next free `sandbox-ref-N` when the operator asks.
- Wrappers adopt the tag in a later release batch, once their adoption perimeter is settled by its own change.
