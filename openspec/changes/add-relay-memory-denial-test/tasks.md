# Tasks

Scratch for this change goes under `.scratch/add-relay-memory-denial-test/`
in the workspace root, and is removed once its results are in
`docs/validation.md`. The design records the spike's commands and results;
its scripts are not kept.

## 1. Preparation

- [x] 1.1 Create the branch `add-relay-memory-denial-test` from a clean local
  `main` in `hull-core`. Create the scratch directory with a `logs/`
  subdirectory. Verify that `git status --short` on the new branch lists only
  `openspec/changes/add-relay-memory-denial-test/`.

## 2. Relay test and its documentation

- [x] 2.1 Prepare the shared pieces of `tests/test_guard.py`, without changing
  what the existing cases assert:
  - the in-app denial snippet becomes a function of the PID, and the two
    observer cases call it for PID 1 (design D3);
  - the provider socket setup of
    `test_real_provider_preconnect_and_descriptor_contract` moves into a
    helper that the new case will share (design D1);
  - `observed_container()` accepts words after `ready` and takes an optional
    callback, called with the container name and those words after the guard
    check (design D4).

  Verify that `python3 -B tools/parallel_tests.py test_guard` passes on the
  host: the source checks pass and the runtime cases skip without
  `HULL_GUARD_TESTS=1`. Verify with `git diff` that the two observer cases
  still check `/proc/1/fd`, `/proc/1/mem`, `comm`, `/proc/1/status` and, in
  provider mode, the exchange on descriptor 3.
- [x] 2.2 Add `test_relay_is_non_dumpable_and_not_a_child_of_the_application`
  as designs D1 to D5 describe:
  - provider mode, the program `session.RELAY` followed by the application,
    and the three relay modules mounted read-only under `session.EGRESS`;
  - a peer thread that completes the `mux.MAGIC` handshake and reads until
    end of file, with the bounds of design D5;
  - an application that asserts `EBADF` on descriptor 3, finds exactly one
    relay worker by its command line, and checks its `PPid` and `Uid`. It
    then asserts `EACCES` on listing `/proc/<relay_pid>/fd` and on opening
    `/proc/<relay_pid>/mem`, prints `ready <relay_pid>`, waits for one line
    and prints `relay-protected`;
  - a callback that reads the worker's descriptor 3 through the privileged
    observer and asserts that it starts with `socket:`;
  - final assertions on exit status 0, `relay-protected`, the recorded
    handshake and the peer thread's end.

  Verify that `python3 -B tools/parallel_tests.py test_guard` passes on the
  host, and that `git grep -n "relay_pid" -- tests/test_guard.py` finds the
  new case.
- [x] 2.3 Run the case under the production guard on the session engine.
  - Prepare the guard toolchain image and `localhost/hull-core:latest` as
    `network/README.md` and the shared memory's `session-environment.md`
    describe: `podman build` with the `build-ca` secret, and on `aarch64` a
    scratch copy of `tests/run-runtime.sh` that runs its runner with
    `--user 1000:1000`.
  - Run, with `HULL_GUARD_TESTS=1`, the new case and the two observer cases
    of 2.1, at most two containers at a time.
  - Then run the new case from a disposable clone under the scratch directory
    whose `network/relay.py` lacks the `PR_SET_DUMPABLE` call. It must fail on
    the `/proc/<relay_pid>/fd` assertion.
  - If the images cannot be built, record the run as unavailable in the
    session, with the reason, and skip the mutation run.

  Verify that the three cases pass on the shipped relay and that the mutation
  run fails at the listing assertion, or that the record names the reason the
  run was unavailable. Remove the clone afterwards.
- [x] 2.4 Update the documentation as design D6 describes:
  - `network/README.md`: the relay worker is non-dumpable and a child of the
    guard, not of the application, so the application can neither list its
    descriptors nor open its memory;
  - `docs/network-contract.md`: the sentence "The relay is confined" adds the
    same property;
  - `docs/launcher-test-map.md`: a new `tests/test_guard.py` (`--guard`) row
    names the case and "Trusted bootstrap and descriptor hygiene
    (`network-egress`)".

  Verify that `grep -n "relay worker" network/README.md
  docs/network-contract.md` finds both files and that
  `grep -n "test_relay_is_non_dumpable" docs/launcher-test-map.md` finds the
  row. Also verify that `python3 -I tools/render_docs.py --check`,
  `python3 -I tools/legacy-names.py` and
  `python3 -B tools/parallel_tests.py test_alignment` pass.

## 3. Validation and records

- [x] 3.1 Commit the work on the branch. Run
  `python3 -I tools/select-tests.py main HEAD --checklist`, and keep its
  output and `map sha256` for the record.
  - Write one script per independent check under the scratch directory, each
    with its own log, a `PATH` without `/usr/local/bin`, its own
    `HULL_TEST_TMPDIR` and `timeout 590`. Run them in parallel through Haiku
    subagents, and check each report against its log.
  - Reuse the `--guard` results of 2.3 for the selected `--guard` mode. Run
    the rest of the mode that fits two containers. Record the three
    `test_guarded_multiplex_*` cases as unavailable, because they need a
    third container.
  - Fix every failure the change causes.

  Verify that every selected check passes or is recorded as unavailable.
  Verify also that `openspec validate add-relay-memory-denial-test --strict`
  passes.
- [x] 3.2 Add the change's record to `docs/validation.md`:
  - the selection and its `map sha256`;
  - each check with its result, naming the checks that shared an engine;
  - the mutation run of 2.3 and the spike, by reference to the design;
  - the checks unavailable in the session, with their reasons.

  In the records "Native Linux release run of `hull-ref-19`" and "Change
  `fix-non-dumpable-guard-tests`", point the relay follow-up to this change.
  In `openspec/workspace-history/memory/open-items.md`, replace "Separate
  changes: a test of the relay's `/proc/<pid>/mem` denial" with this change's
  follow-up, and update the file's `Updated:` line and its index line in the
  memory `README.md`. Commit, and verify that `git status --short` is empty.
- [x] 3.3 Remove `.scratch/add-relay-memory-denial-test/` after checking its
  contents. Verify that the directory no longer exists.

## Workflow follow-up

- Archive the change. It has no delta spec (`skip_specs: true`), so no main
  spec changes. Then merge the branch into the local `main` with `--no-ff`.
  Push only when the user asks.
- The next reference release carries `tests/test_guard.py`,
  `network/README.md` and the documentation to the six wrappers, through its
  own adoption change.

## Follow-up after closure

- `bash tests/run-runtime.sh --guard` on WSL, on the native Linux host and in
  the macOS and Windows Podman machines, the whole mode. The new case must
  pass, and the observer must work in the SELinux-enabled macOS machine. These
  runs join the pending `--guard` runs of `fix-non-dumpable-guard-tests` and
  the release runs of the next product release.
