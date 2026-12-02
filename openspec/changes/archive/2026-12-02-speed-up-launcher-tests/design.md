# Design

## Context

See proposal.md for the motivation. All measurements below ran in `docgen:1.0.0` (Python 3.12.3, 4 CPUs) in the working session on 2026-12-02.

**Unit discovery:** `python3 -B -m unittest discover -s tests --durations 0` took 974 s for 733 tests.

| Share of the run | Time |
| --- | --- |
| `test_launcher` | 763 s |
| 25 tests of 10 s or more | 585 s |
| 518 tests under 1 s | 53 s |

The 42 errors were `git` missing from the image, in `test_propagate`, `test_adoption_run` and `test_alignment.LineEndings`, as recorded before.

**One fixture launch:** a probe fed on stdin instantiated `LauncherTests`, timed `run_wrapper()`, and traced one launch with `bash -x` and a timestamped `PS4`. One launch takes about 1.35 s and makes 13 fake engine calls:

| Part of a launch | Time |
| --- | --- |
| 13 fake engine calls | about 1.0 s |
| `setup/toolchains.py launch-env` | 0.22 s |
| Bash | the rest |

**One fake engine call:** about 71 ms, against 25 ms for a bare `python3 -c pass`. Most of the difference is imports: `json` takes 42 ms (it imports `re`) and `pathlib` 27 ms (`-X importtime`).

**Spike.** The same probe replaced the fake's import line with:
- a small path helper;
- a JSON encoder for its records;
- a lazy `json` used only for reading.

Median of 5 launches: 1.38 s with the current fake, 1.07 s with the lighter one. Both made the same 13 calls with the same records.

**Slowest launcher tests** (seconds, today):

| Test | s | Cause |
| --- | --- | --- |
| `test_budget_rules_match_shared_python_module` | 112 | 78 full launches for value tables |
| `test_healthy_build_and_session_outlive_shutdown_budget` | 43 | 21 s build delay + 21 s start delay |
| `test_ignored_budgets_stop_before_start_and_remove_owned_container` | 42 | 29 launches, one per fail-closed branch |
| `test_budgets_follow_delegated_controllers` | 40 | kernel × controllers product |
| `test_signal_matrix_is_bounded_in_creation_and_attachment` | 35 | 3 × (5 s grace + stalled `rm` bound) |
| `test_engine_process_rlimit_is_verified_before_the_session` | 21 | engine launches, one per branch |
| `test_lifetime_notice_preserves_status` | 20 | 11 launches, 8 of them boundary attempts |
| `test_ignored_signals_force_owned_removal` | 18 | 3 × 5 s grace |
| `test_cleanup_failure_or_stall_preserves_application_status` | 17 | 3 stalled `rm` bounds |
| `test_process_rlimit_step_wraps_the_entry_program` | 17 | mode × mechanism |
| `test_engine_cgroup_delegation_state_is_reported` | 16 | engine launches, one per branch |
| `test_interrupted_creation_recovery_calls_are_bounded` | 14 | 2 stalled query bounds |
| `test_boolean_forms_and_invalid_values` | 14 | 11 full launches |
| `test_hardening_and_budgets_in_every_mode` | 14 | mode × state × flag |
| `test_stalled_controls_and_repeated_signal_are_bounded` | 13 | stalled `kill` and `rm` |
| `test_composition_and_independence_in_both_state_modes` | 12 | state × shell × inert variable |
| `test_leftover_delegation_opt_in_is_refused` | 11 | inert loops |
| `test_stalled_read_only_query_is_bounded` | 11 | 10 s + 1 s bound |
| `test_agent_dev_layout_attaches_terminals_in_every_mode` | 11 | mode × flag |

**Bounds in the core.** Read-only engine queries run under `timeout --kill-after=1s 10s` (`engine()`, `launcher/core.sh:34`). Shutdown controls run under `timeout --kill-after=1s "${duration}s"`, at most 2 s (`control()`, `:1391`). The grace after a forwarded signal (5 s), the reap (1 s), the creation lookup (10 s) and the 20 s shutdown deadline are loops over `SECONDS` inside the core.

`process_budget_rule` (`:538`) is a standalone function. The cgroup-manager delegation rule is inline in `core_engine_session`.

## Goals / Non-Goals

**Goals:**
- At least halve the serial `test_launcher` time and bring the unit discovery under 5 minutes through the runner, without losing a behavior the tests verify today.
- Keep every shared test runnable alone and in the serial `unittest` form the wrappers use.

**Non-Goals:**
- Changing production code to make it faster or more testable, for example a sourceable `core.sh` or a test hook in the core. `setup/toolchains.py launch-env` costs 0.22 s per launch and stays as it is.
- Shortening the core's `SECONDS` loops in tests.
- Changing the wrappers' runners. They receive the faster shared tests with the tag. Their perimeter is a separate change.

## Decisions

### D1. A fake engine that starts with the standard minimum

`tests/fake_podman.py` imports only `os`, `sys`, `time` and `signal` at start:
- Its paths use a small `str` subclass with the methods it calls today: `exists`, `read_text`, `write_text`, `open`, `stat`, `touch` and `unlink`.
- Its records use its own encoder, with the same output as `json.dumps` with default settings (`ensure_ascii`, `', '` and `': '` separators). Non-ASCII and lone surrogates are escaped as `\uXXXX`, and characters outside the BMP as surrogate pairs.
- It imports `json` only inside the paths that read a JSON control or record (`FAKE_AGENT_COMMAND`, `FAKE_ENGINE_COMMAND`, `report_command`, the engine command record).

A new fake-engine class in `tests/test_launcher.py` compares the encoder with `json.dumps` over a table with quotes, backslashes, control characters, non-ASCII text, a lone surrogate and a non-BMP character.

Alternatives considered:
- **A long-lived fake engine reached over a socket:** rejected. Agent sessions refuse AF_UNIX binds, and a daemon complicates cleanup after a killed test.
- **`python3 -S`/`-I` in the shebang:** rejected. `env` cannot pass flags portably, and the saving was about 5 ms.
- **A Bash fake:** rejected. It would rewrite 323 lines of logic and JSON handling.

### D2. A test `timeout` that shortens only stalled calls

A helper installs a Python `timeout` in the test's `bin`, before the system one on `PATH`:
- **Version check:** `--version` runs the real GNU `timeout`, so the core's GNU check still passes.
- **Logging:** for any other call, the shim appends the nominal kill delay, the nominal duration and the command to `FAKE_LOG.timeout`.
- **Shortening:** it divides the duration and kill delay by `FAKE_TIMEOUT_SCALE` only when the wrapped `podman` subcommand is listed in `FAKE_STALL`. Calls that are not stalled keep their full bounds, so parallel load cannot make them time out.
- **Real `timeout`:** it then runs the real `timeout`, found later on `PATH` while skipping itself, as the SELinux `stat` shim does.
- **Unknown forms:** it accepts only the argument forms the core uses (`--kill-after=<n>s <n>s`). Any other form fails with status 99, like an unknown fake engine command.

Only the tests that stall a bounded call install the helper. A Python shim on every launch would add about 25 ms to each of the 13 bounded calls.

The tests assert the nominal bounds from the log: 10 s and 1 s for queries, 2 s or less and 1 s for shutdown controls. They keep their wall-time upper bounds as a second check.

**Healthy-session test.** It installs the shim without scaling, and asserts that no `build`, `create` or `start` call appears in the log. Then a single 21 s start delay shows that a session outlives the 20 s shutdown budget. This replaces the 21 s build delay plus 21 s start delay.

Alternative considered: an environment variable read by the core to shorten its bounds. Rejected, because it is a production change and a way to weaken a bound in the field.

### D3. Budget rules as tables

**Python side.** A table test in the arguments class compares `network/agent_budgets.py` over every value of the existing tables: `normalize`, `process_mechanism`, `fallback_reason`, `delegated` and `cgroup_reason`. It needs no launches.

**Core side, process rule.** The test reads the text of `process_budget_rule` from `launcher/core.sh`: from its header line to the first line that is exactly `}`. It runs that text in one `bash` process over every kernel × controllers pair and prints the mechanism and reason of each pair, then compares the result with Python. The test fails with a message naming the expected layout if:
- the function is not found;
- the extracted text does not set `process_budget`.

**Full launches that remain:**
- three, one for each mechanism (`cgroup`, `rlimit`, `none`), for the created command and the messages;
- four for the manager rule (systemd with every controller, systemd with some, `cgroupfs`, another manager), because that rule is inline;
- six for the accepted values, each setting all four variables, cycling through each list.

The malformed-manager launches move out: `test_budgets_follow_delegated_controllers` already covers them as manager responses.

**`test_budgets_follow_delegated_controllers`.** It runs the kernels only where they matter:
- the controller lists with `pids` run with one kernel;
- the lists without `pids` run with all three kernels.

Alternative considered: make `core.sh` sourceable and call the rules directly. Rejected for this change, because it changes the entry contract of a shared production file.

### D4. Each-choice matrices and early-exit probes

A matrix keeps every value of every option at least once. It keeps the full product only where options interact. The evidence that the shell option and the state mode do not change hardening or created options is `test_shell_option_is_equivalent` and the composition test, which keeps both state modes.

| Test | Today | After |
| --- | --- | --- |
| `test_hardening_and_budgets_in_every_mode` | 8 | 2: offline + isolated + shell; unrestricted + shared + default |
| `test_agent_dev_layout_attaches_terminals_in_every_mode` | 6 | 3: each flag once, both modes |
| `test_composition_and_independence_in_both_state_modes` | 8 | 2: the inert variable goes; shared + default and isolated + shell |
| `test_ca_mount_and_security_policy` | 6 | 3: trust `0`, `1`, `TrUe`, alternating state modes |
| `test_leftover_delegation_opt_in_is_refused` | 12 launches | 2 accepted values (`''` and `true`) plus the 4 pre-engine refusals; the inert loop goes |
| `test_signal_matrix_is_bounded_in_creation_and_attachment` | 3 + 3 | creation: all three signals; attached: `TERM` with a scaled `rm` stall. `test_int_and_hup_forwarding` covers the other signals while attached |
| `test_ignored_signals_force_owned_removal` | 3 | `TERM`. The ignored-signal path does not depend on the signal name, and the name and status mapping are covered by the forwarding tests |

These keep their full product:
- `test_process_rlimit_step_wraps_the_entry_program` (mode × mechanism);
- the engine rlimit and cgroup tests and `test_ignored_budgets_stop_before_start_and_remove_owned_container`, because each row is its own fail-closed branch;
- the Windows folder and sensitive workspace lists, which are a security boundary and stop before the engine.

**Early-exit probe.** `test_boolean_forms_and_invalid_values` checks each accepted form together with an invalid budget value that the core validates later (`MEMORY_LIMIT=0`). The launch must stop with the budget's message and no engine call. In the same kind of launch, a rejected boolean (`maybe`) must stop with the boolean's own message. That proves the boolean is checked before the budget. If the order changes, the control fails instead of the test passing without checking anything.

### D5. Removals and deadlines

**Removed:**
- the AF_UNIX socket in `setUp` and `test_former_socket_override_is_ignored`. No code reads the variable since host Podman delegation was removed; the refusal of the exact old opt-in stays covered;
- `OTHER_AGENT_YOLO`, wherever it is an input;
- the unused helpers and tables of `tests/test_wrapper.py` (`wait_marker`, `start_waiting_wrapper`, `assert_no_fake_client`, `restricted_fixture`, `assert_agent_dev_layout`, the budget tables). Its six cases stay: they are the only checks of the reference's own profile.

**Deadlines:**
- `wait_marker` allows 20 s instead of 5 s. That is a deadline, not a wait.
- `test_int_and_hup_forwarding` waits for `.started` with that deadline instead of polling for 2 s and signalling anyway.
- `communicate(timeout=5)` in the forwarding tests becomes 25 s.

**Lifetime boundary.** `test_lifetime_notice_preserves_status` moves to a phase 6 lifetime class marked to run alone. Its boundary attempts use a session of about 0.5 s instead of 0.3 s, and 4 attempts instead of 8, which keeps the chance of catching a whole-second regression at about 99 %. Running alone keeps parallel load from pushing a short session past 1 s.

**Setup PTY helper.** The first 8-worker pass of task 7.2 had one PTY completion timeout in `test_setup_wrapper` (32.6 s against the helper's 30 s deadline), where the test usually takes about 2 s. A 60 s deadline gave the same hang at 62 s.

The cause is `input()`. A SIGTERM that arrives between its prompt and its read only sets Python's signal flag, and the read then blocks until input arrives.

A probe in `docgen:1.0.0` measured this. A child installed setup's handler and called `input()` on a PTY, and the parent sent SIGTERM as soon as the prompt appeared:

| CPUs kept busy | Child hung |
| --- | --- |
| 0 | 0 of 60 runs |
| 8 | 24 of 60 runs |

`pty_run` now repeats the SIGTERM every 0.5 s while the child neither exits nor writes, and keeps its 30 s deadline. With 8 busy CPUs, the test failed 8 times out of 12 with the old helper and passed 12 times out of 12 with the new one.

Setup itself has the same window, when a real SIGTERM arrives right after a prompt. That is a product question for a later change.

### D6. Phase classes

A base class holds `setUp` and the helpers. The cases move, unchanged apart from D2–D5, into classes named after the phases of `docs/launcher-contract.md`:

| Class | Phase |
| --- | --- |
| `LauncherArgumentTests` | 1-2 |
| `LauncherHostStateTests` | 3-4, the SELinux state and label checks included |
| `LauncherMountImageTests` | 5 |
| `LauncherEngineTests` | the session container engine |
| `LauncherCreationTests` | 6 |
| `LauncherShutdownTests` | 7 |
| `LauncherCreationLifetimeTests` | 6, the lifetime notice, run alone; `-k LauncherCreation` selects it with phase 6 |
| `AgentProfileSettingsTests` | agent-profile cases, unchanged |
| `FakeEngineTests` | the fake engine's own checks |

The `Phase` column of `docs/launcher-test-map.md` assigns each case. A case that spans phases goes to the phase of its first assertion.

The move is the last code step and happens in one edit, after `git log` shows no other change to the file since this change started.

`LauncherEngineTests` does not clash with the runtime `SessionEngineTests` selection: `-k SessionEngineTests` in the default runtime mode only runs `test_runtime.py`.

### D7. The parallel runner

`tools/parallel_tests.py [-j N] [-s DIR] [-p PATTERN] [-k PATTERN] [--durations N] [NAME ...]` runs from the repository root. `-s` defaults to the checkout's `tests`, and `-p` to `test_*.py`.

1. **Collection.** The runner loads the selection with `unittest`'s loader, applying `-k` through `testNamePatterns`, and flattens it into test IDs. Import failures become errors, as in `unittest`.
2. **Grouping.** A test whose class overrides `setUpClass` or `tearDownClass`, or whose module defines `setUpModule` or `tearDownModule`, is grouped with its class. Other tests are single units.
3. **Run-alone classes.** A class with `run_alone = True` is held back.
4. **Parallel phase.** Units go to a `concurrent.futures.ProcessPoolExecutor` with the `spawn` context. Groups go first, then single tests in discovery order.
   - Spawned workers import the test modules themselves, so each has its own fixture roots and its own `atexit` cleanup. A forked worker would share the parent's roots and remove them when it exits.
   - `multiprocessing` passes the interpreter flags on, so `-B` reaches the workers.
5. **Run-alone phase.** Held-back classes run one at a time in a fresh worker after the parallel phase.
6. **Workers.** Each worker runs its unit with a result class that records:
   - each test's duration;
   - each outcome: success, failure, error, skip, expected failure, unexpected success;
   - failed subtests with their parameters.

   It returns a picklable summary.
7. **Broken pool.** A broken pool marks every unit that had not reported as unfinished.
8. **Report.** One line per finished test as results arrive. At the end come the failures and errors with tracebacks, the slowest tests (10 by default), the totals, the wall time and the exit status.

The runner's own tests in `tests/test_parallel_tests.py` build a synthetic `tests` directory with:
- passing, failing-subtest, skipped and unexpected-success cases;
- a `setUpClass` class and a module with `setUpModule`;
- a run-alone class that records timestamps, to prove no overlap;
- a test that kills its worker.

They compare the counts with `python3 -m unittest discover` on the same directory, and run in a few seconds.

Alternatives considered:
- **`xargs -P` over modules:** rejected. Module granularity leaves `test_launcher` in one process.
- **A worker per test:** rejected. Re-importing modules per test costs too much.
- **Forked workers:** rejected, because of the fixture-root cleanup above.
- **Recorded durations for balancing:** not needed. Dynamic scheduling balances well once the longest test is about 22 s.

### D8. Documentation, record and tag

- **`AGENTS.md`:** "Testing Guidelines" names the runner, phase selection with `-k`, and the serial form, which stays valid.
- **`docs/launcher-test-map.md`:** the shared case of `test_socket_only_required_when_enabled` becomes "removed: the variable is read nowhere since host Podman delegation was removed", and the map states that the shared cases are grouped by phase class.
- **`docs/launcher-contract.md`:** the removed name leaves the covering tests of phase 3-4.
- **`docs/validation.md`:** records the times before and after:
  - the serial `test_launcher`;
  - the unit discovery, serial and through the runner with 4 workers;
  - one runner pass with 8 workers on 4 CPUs, as a load check.

The changed shared files need the next free reference tag. For those files `docs/propagation.md` asks for:
- the unit entry, which here is the unit discovery;
- `--wrapper`, which runs `test_launcher` and `test_wrapper`;
- `--setup`, which runs `test_setup`.

Both are synthetic and run in the session. No runtime mode is affected, because no production file changes.

## Risks / Trade-offs

- **[The encoder differs from `json.dumps` on an unusual argument]** → The fake-engine class compares them over a table that includes surrogates and non-BMP text. Readers keep using `json.loads`.
- **[The extracted `process_budget_rule` text breaks when the core is reformatted]** → The test fails loudly, names the layout it expects and never passes vacuously. The Python table still runs.
- **[A reduced matrix misses an interaction]** → Each reduction keeps every value once, and relies on an existing invariance test. The full product stays where mode or mechanism interact. The runtime suites still run both state modes.
- **[Parallel load breaks timing assertions]**:
  - deadlines replace short fixed waits;
  - only stalled calls are shortened;
  - the lifetime boundary runs alone;
  - acceptance asks for three consecutive 4-worker passes and one 8-worker pass with no failure.
- **[Another session edits `tests/test_launcher.py` meanwhile]** → The class move is the last step, done in one edit after checking the file's history.
- **[The probe in D4 depends on validation order]** → The negative control fails if the order changes.
- **[Fewer launches per budget rule weaken wiring coverage]** → One launch per outcome checks the created command and the messages. Every value is still compared, by the table.
- **[Wrappers keep running `test_launcher` serially until their perimeter changes]** → They still gain the faster suite with the tag.

## Migration Plan

None beyond the tag. The wrappers receive `tests/test_launcher.py` and `tests/fake_podman.py` with their next adoption. The runner and its tests stay in the reference, like the other tools. Rollback is a revert of the change's commit before the tag.
