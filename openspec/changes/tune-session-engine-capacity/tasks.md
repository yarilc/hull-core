# Tasks

Session scratch goes under `.scratch/tune-session-engine-capacity/` in the workspace root, with one directory and one log per subagent run. `HULL_TEST_TMPDIR` points at a new `0700` directory there, and `PATH` leaves out `/usr/local/bin`. Host unit checks run in parallel Claude Haiku subagents, each with a prepared script that runs under `timeout 590`. Every report is checked against its log. At most two containers run at once.

## 1. Exec cleanup delay in the engine image

- [x] 1.1 On a branch `tune-session-engine-capacity` from `hull-core` `main`, extend `configuration_violations()` in `tests/test_engine.py` (design D3). It requires `exit_command_delay = 15` inside the `[engine]` table, and the parser reads tables as well as keys, without `tomllib`. Add cases where the key is missing, has another value, or sits in `[containers]`.

  Verify that the recipe test fails against the current `launcher/engine/containers.conf`, and that each of the three cases reports a violation.
- [x] 1.2 Add the `[engine]` setting and its comment of design D1 to `launcher/engine/containers.conf`.

  Verify:
  - `python3 -B tools/parallel_tests.py test_engine test_image_pins test_update_check` passes;
  - `podman build --pull=never --tag localhost/hull-core-engine:latest launcher/engine` succeeds;
  - `podman run --rm --entrypoint grep localhost/hull-core-engine:latest -A4 '^\[engine\]' /etc/containers/containers.conf` shows the line.
- [x] 1.3 Add `test_exec_sessions_release_their_engine_tasks` to `SessionEngineTests` in `tests/test_runtime.py`, as design D3 describes:
  - a detached sample container;
  - a `conmon` count through a nested `--pid=host` helper;
  - `exit 3` forwarded to the client;
  - 40 execs, then up to 30 s of polling until the count is back to its first value;
  - cleanup.

  The case holds at most two nested containers at once. Verify, with the scratch runner of D5 and `-k test_exec_sessions_release_their_engine_tasks`:
  - the case fails with an engine image built from `main` (`git stash` of the `containers.conf` edit, or a `git archive` export), because the count stays above its first value;
  - the case passes with the image of 1.2;
  - both logs are kept for the record.

  Session result: both images stopped in fixture setup at `newuidmap`. The
  before-and-after `conmon` measurements remain pending on a host with a
  working nested engine. See the change record in `docs/validation.md`.
- [x] 1.4 Document the delay:
  - in `docs/templates/toolchains.md.tmpl`, the "Exec sessions" bullet of design D4: the 15 s cleanup, the two engine tasks each exec holds until then, and about 30 × N tasks for N execs per second;
  - render it with `python3 -I tools/render_docs.py`;
  - add "Prompt cleanup of finished exec sessions" to the `SessionEngineTests` row of `docs/launcher-test-map.md`;
  - add a `CHANGELOG.md` `[Unreleased]` "Changed" entry for the delay.

  Commit group 1 with the co-author trailer, without the change directory. Verify that `python3 -I tools/render_docs.py --check`, `python3 -I tools/legacy-names.py` and `git diff --check` pass, and that the rendered bullet matches the scenario "Exec cleanup documented".

## 2. Engine CPU budget equal to the session's

- [x] 2.1 In `tests/test_launcher.py`, change the engine budget expectations (design D3):
  - the default case expects `--cpus=4` and `selected budgets are 4 CPUs, 4294967296 bytes of memory and 921 tasks`;
  - in `test_engine_budgets_scale_with_the_sandbox_and_warn_when_adjusted`, the engine CPU equals the sandbox CPU in every case (`8`, `3.250`, `3`, `2.500`, `0.500`), and only the memory and PID warnings remain;
  - an assertion that no `CPU budget adjusted` text appears in any case.

  Verify that the changed cases fail against the current `launcher/core.sh`.
- [x] 2.2 In `core_engine_start()` in `launcher/core.sh`, set `engine_cpu` to `cpu_nano`, and remove `derived_cpu`, the CPU floor and its `warn_engine_budget` call (design D2). Leave the memory and task rules, `container_budget_args` and `budgets_applied` unchanged.

  Verify:
  - `python3 -B tools/parallel_tests.py -k Engine test_launcher` passes, then the whole of `test_launcher`;
  - `bash -n launcher/core.sh` and `bash tools/shellcheck.sh .` pass;
  - `grep -n "derived_cpu\|warn_engine_budget CPU" launcher/core.sh` finds nothing.
- [x] 2.3 Document the CPU rule:
  - in `docs/templates/toolchains.md.tmpl`, the Budgets bullet and the defaults paragraph of design D4: the session CPU limit shared with the agent by equal weights; 4 CPUs, 4 GiB and 921 tasks by default; 8 CPUs, 10 GiB and 1843 tasks for 8 CPUs, 12 GiB and 2048 tasks;
  - render it;
  - add a `CHANGELOG.md` `[Unreleased]` "Changed" entry for the CPU budget.

  Commit group 2 with the co-author trailer. Verify that `render_docs.py --check`, `legacy-names.py` and `git diff --check` pass, and that `grep -n "Subtract 2 CPUs\|yield 2 CPUs" docs/toolchains.md docs/templates/toolchains.md.tmpl` finds nothing.

## 3. Verification and records

- [x] 3.1 Run `python3 -I tools/select-tests.py main HEAD` and run everything it prints. Keep the output and its `map sha256`. Expected from the areas map:
  - **unit:** `test_alignment`, `test_engine`, `test_image_pins`, `test_launcher`, `test_macos_launcher`, `test_release_packaging`, `test_render_docs`, `test_setup`, `test_update_check`, `test_verify_published_release` and `test_wrapper`, through `tools/parallel_tests.py` in Haiku subagents;
  - **compile:** the Python 3.9 compile in the Rocky 9 image of the changed Python files;
  - **checks:** `git diff --check`, `render_docs.py --check`, `legacy-names.py` and `openspec validate tune-session-engine-capacity --strict`;
  - **runtime:** the engine image preparation and the runtime modes.

  Run the runtime modes as the "Release `hull-ref-20`" record describes for this `aarch64` host: a scratch copy of `tests/run-runtime.sh` with `--user 1000:1000`, as `-k` selections that fit two containers. That means `-k SessionEngineTests`, the engine budget cases and `-k test_offline_session_engine_has_no_external_path` in `--network`. Record the full modes that need three containers as unavailable.

  Verify that every check passes, or is kept for the record as unavailable in the session with its reason, and that `python3 -I .github/scripts/privacy.py check --ref refs/heads/tune-session-engine-capacity` passes.
- [x] 3.2 In `docs/validation.md`, add "Change `tune-session-engine-capacity` (<date>)":
  - the spike results of the design, S1 to S4;
  - the two decisions;
  - the selector output with its `map sha256`, the results, and the failing and passing runs of 1.3;
  - the unavailable checks;
  - the pending follow-up.

  Commit. Verify that `git diff --check`, `legacy-names.py` and `privacy.py staged` pass.
- [x] 3.3 Update the shared memory on the same branch:
  - `open-items.md`: replace "Session engine performance" with the change's follow-up, pointing to the new record. Keep the S4 finding as a candidate change: the engine's nested `pids_limit = 512` does not apply, against the requirement "Nested engine defaults and PID-namespace-safe reconciliation";
  - `README.md`: the `Updated:` lines of the file and the index.

  Commit, then merge the branch into `main` with `--no-ff`. Verify that the entries name their record, and that `privacy.py check --ref refs/heads/main` passes.
- [x] 3.4 Check the contents of `.scratch/tune-session-engine-capacity/`, then remove it. Verify that the directory no longer exists, that `git worktree list` shows only the main checkout, and that `git status` is clean in `hull-core`.

## Workflow follow-up

- Archive `tune-session-engine-capacity`, syncing `session-container-engine`, on a branch merged into `main` with `--no-ff`, when the user asks.
- Delete the merged branch on request, with `git branch -d`.
- Include the change in the next `hull-ref-*` and propagate `launcher/core.sh` and `launcher/engine/containers.conf` to the six wrappers with `tools/propagate.py` (dry run first), in a separate adoption change.

## Follow-up after closure

- On a host where nested user namespaces work, `test_exec_sessions_release_their_engine_tasks` against the engine images of `main` before the change and of the change. Both must forward exit status 3. With the `main` image the `conmon` count must stay above its first value; with the change's image it must return to that value within 30 s. In the session, both runs stopped at `newuidmap` (see the change record in `docs/validation.md`).
- On the macOS host, the canary benchmark of "macOS upgrade with hull-core as the canary", with one, two and four targets, on a session with the new engine. The write step at four targets should stay near its two-target time, instead of doubling.
- On the macOS host, a run of six or more parallel `al2023-systemd` targets with a sustained exec load, such as a Molecule scenario. The engine API must keep answering, and the engine's task count must stay below its budget.
- The runner modes on WSL and on the native Linux host, with the next product release.
- A Docker-compatible client, such as Testcontainers, running `exec` through `DOCKER_HOST` against the new engine: it must read the exit status.
