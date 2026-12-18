# Tasks

Scratch for this change goes under `.scratch/fix-non-dumpable-guard-tests/` in
the workspace root, and is removed once its results are in
`docs/validation.md`. The design records the spikes' commands and results;
their scripts are not kept.

## 1. Preparation

- [x] 1.1 Create the branch `fix-non-dumpable-guard-tests` from a clean local
  `main` in `hull-core`. Create the scratch directory with a `logs/`
  subdirectory. Verify that `git status --short` on the new branch lists only
  `openspec/changes/fix-non-dumpable-guard-tests/`.

## 2. Guard tests

- [x] 2.1 Add a module-level helper to `tests/test_guard.py` that returns the
  waiting guard's descriptor list through the observer of design D1. It runs
  `podman exec --privileged --user 0 <name> /usr/bin/python3 -I -c …` and
  repeats the listing every 0.1 seconds for at most 5 seconds, until it reads
  `['2']` (design D2). It returns the last listing with the observer's
  standard error.
  - Verify the helper on the session engine with a scratch script. The script
    imports it and runs it against a stand-in container started as spike 2
    starts it: its non-dumpable PID 1 keeps only standard error.
  - The helper must return `['2']`. With a stand-in that also keeps standard
    output, it must return the longer list after the deadline.
- [x] 2.2 Rewrite `test_waiting_guard_is_confined_and_keeps_only_standard_error`
  as designs D2 and D3 describe.
  - The container gets `--name` and starts through `subprocess.Popen`.
  - The application asserts `EACCES` on listing `/proc/1/fd` and on opening
    `/proc/1/mem`, keeps the `comm` and `/proc/1/status` checks, prints
    `ready`, waits for one line on standard input, and prints
    `supervisor-confined`.
  - The test reads `ready` and asserts that the helper returns `['2']`. It
    then writes the line, closes standard input, and asserts exit status 0
    and `supervisor-confined`.
  - A `finally` block removes the container with `podman rm --force --time 0`.

  Verify that `python3 -B tools/parallel_tests.py test_guard` passes on the
  host: the source checks pass and the runtime cases skip without
  `HULL_GUARD_TESTS=1`.
- [x] 2.3 Rewrite `test_real_provider_preconnect_and_descriptor_contract` the
  same way, in provider mode.
  - The application asserts the two denials, prints `ready`, and waits for one
    line. Only then does it send `approved-channel` on descriptor 3 and expect
    `policy-channel-only`.
  - The test asserts that the helper returns `['2']` before it writes the
    line.
  - The peer's accept and receive timeouts become 20 seconds, and the thread
    join 25 seconds.

  Verify that `python3 -B tools/parallel_tests.py test_guard` passes on the
  host, and that no test in `tests/` still lists `/proc/1/fd` from inside a
  guarded application (`git grep -n "/proc/1/fd" -- tests`).

## 3. Documentation

- [x] 3.1 Update the documentation as design D5 describes:
  - `network/README.md`: the waiting guard is non-dumpable, so the
    application cannot list its descriptors or open its memory;
  - `docs/network-contract.md`: the guard sentence adds the same property;
  - `docs/launcher-test-map.md`: the `tests/test_guard.py` row notes the
    observer.

  Verify that `grep -n -i "non-dumpable" network/README.md
  docs/network-contract.md docs/launcher-test-map.md` finds each file. Also
  verify that `python3 -I tools/render_docs.py --check`,
  `python3 -I tools/legacy-names.py` and
  `python3 -B tools/parallel_tests.py test_alignment` pass.

## 4. Validation

- [x] 4.1 Commit the work on the branch. Run
  `python3 -I tools/select-tests.py main HEAD --checklist`, and keep its
  output and `map sha256` for the record.
  - Write one script per independent check under the scratch directory, each
    with its own log. Run them in parallel through Haiku subagents, and check
    each report against its log.
  - For `--guard`, try to prepare the guard toolchain and runtime images on
    the session engine. If they build, run the two rewritten tests with
    `HULL_GUARD_TESTS=1` against the session engine. Otherwise record
    `--guard` as unavailable in the session, with the reason.
  - Fix every failure the change causes.

  Verify that every selected check passes or is recorded as unavailable.
  Verify also that `openspec validate fix-non-dumpable-guard-tests --strict`
  passes.
- [x] 4.2 Add the change's record to `docs/validation.md`:
  - the selection and its `map sha256`;
  - each check with its result, naming the checks that shared an engine;
  - the spikes, by reference to the design;
  - the checks unavailable in the session, with their reasons.

  In the record "Native Linux release run of `hull-ref-19`", point the guard
  follow-up to this change. In
  `openspec/workspace-history/memory/open-items.md`, replace the guard item
  with this change's follow-up. Commit, and verify that `git status --short`
  is empty.
- [ ] 4.3 Remove `.scratch/fix-non-dumpable-guard-tests/` after checking its
  contents. Verify that the directory no longer exists.

## Workflow follow-up

- Archive the change, syncing its delta spec into `network-egress`, then merge
  the branch into the local `main` with `--no-ff`. Push only when the user
  asks.
- The next reference release carries `tests/test_guard.py`,
  `network/README.md` and the `network-egress` delta to the six wrappers,
  through its own adoption change.
- Separate changes: a test of the relay's `/proc/<pid>/mem` denial, and the
  preparation of the nested systemd sample on the native Linux host.

## Follow-up after closure

- `bash tests/run-runtime.sh --guard` on WSL, on the native Linux host and in
  the macOS and Windows Podman machines. The two rewritten tests must pass,
  and the observer must work in the SELinux-enabled macOS machine.
