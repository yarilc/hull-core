# Tasks

Scratch for this change goes under `.scratch/drop-unguarded-vsock-control/`
in the workspace root, and is removed once its results are in
`docs/validation.md`.

## 1. Preparation

- [x] 1.1 Prepare the session and the branch:
  - the user chose an unrestricted session for this change (design D3).
    Check that the session engine can pull the digest-pinned bases of
    `Containerfile` and `network/guard-build.Containerfile`. If it cannot,
    stop and ask the user for an unrestricted session;
  - create the branch `drop-unguarded-vsock-control` from a clean local
    `main` in `hull-core`;
  - create the scratch directory with a `logs/` subdirectory.

  Verify that `git status --short` on the new branch lists only
  `openspec/changes/drop-unguarded-vsock-control/`.

## 2. Control without `AF_VSOCK`

- [x] 2.1 In `test_existing_late_sockets_and_aliases_across_bind_roots` of
  `tests/test_guard.py`, drop `socket.socket(40,socket.SOCK_STREAM).close()`
  from the unguarded control's program. Extend the comment above it with the
  reason of design D1. Change nothing else.

  Verify that:
  - `python3 -B tools/parallel_tests.py test_guard` passes on the host: the
    source checks pass, and the runtime cases skip without
    `HULL_GUARD_TESTS=1`;
  - `git grep -n "socket(40" -- tests/test_guard.py` finds nothing;
  - `git diff` shows only the control's program and its comment changed;
  - `git diff -- tests/guard_runtime_fixture.py` is empty.
- [x] 2.2 Run the test under `--guard` on the session engine, as design D3
  describes:
  - build the guard toolchain image and `localhost/hull-core:latest`. Follow
    `network/README.md` and the shared memory's `session-environment.md`:
    `podman build` with the `build-ca` secret, and on `aarch64` a scratch
    copy of `tests/run-runtime.sh` that runs its runner with
    `--user 1000:1000`;
  - with `-k test_existing_late_sockets_and_aliases_across_bind_roots`, run
    the test from a scratch clone of `main`, then from the branch;
  - keep one log per run.

  Verify in the logs that the `main` run fails in the control with
  `PermissionError` (errno 1), and that the branch run passes. If the branch
  run fails in the guarded half, find the cause before going on:
  - a test defect that would also affect the release hosts is fixed in this
    change, after telling the user;
  - a cause specific to the session is recorded as unavailable there, with
    its reason.

  Remove the clone afterwards.

## 3. Validation and records

- [x] 3.1 Commit the work on the branch, without the change directory. Run
  `python3 -I tools/select-tests.py main HEAD --checklist`, and keep its
  output and `map sha256` for the record.
  - Write one script per independent check under the scratch directory. Each
    script has its own log, a `PATH` without `/usr/local/bin`, its own
    `HULL_TEST_TMPDIR` and `timeout 590`. Run the scripts in parallel through
    subagents on a cheaper, faster model, and check each report against its
    log.
  - Reuse the branch run of 2.2 for the selected test. Run the rest of
    `--guard` as far as two containers allow. Record the three
    `test_guarded_multiplex_*` cases as unavailable, because they need a third
    container.
  - Fix every failure that the change causes.

  Verify that every selected check passes or is recorded as unavailable.
  Verify also that `openspec validate drop-unguarded-vsock-control --strict`
  passes.
- [x] 3.2 Write the records of design D2:
  - add the change's record to `docs/validation.md`: the selection and its
    `map sha256`, each check with its result, naming the checks that shared
    an engine, the runs of 2.2, the checks unavailable in the session with
    their reasons, and the follow-up after closure;
  - in "Windows Podman Machine `--guard` run (2026-12-23)", point the fix to
    this change;
  - in "Host run follow-ups review (2026-12-23)", note that the user dropped
    the `curl` runtime case on 2026-12-23, and why;
  - in `openspec/workspace-history/memory/open-items.md`, drop the entries
    "`AF_VSOCK` control of `test_guard`" and "Exec exit status through the
    Docker-compatible API". Add this change's `--guard` follow-up to the next
    product release's host runs;
  - in `openspec/workspace-history/memory/working-practices.md`, add the
    Scope entry for Docker-API clients of the session engine, with its Why
    and How to apply;
  - update the `Updated:` lines of both memory files and their index lines in
    the memory `README.md`.

  Verify that `python3 -I tools/legacy-names.py` and `git diff --check` pass,
  and that
  `grep -n "Exec exit status through the Docker-compatible API" openspec/workspace-history/memory/open-items.md`
  finds nothing. Commit, and verify that `git status --short` is empty.
- [x] 3.3 Remove `.scratch/drop-unguarded-vsock-control/` after checking its
  contents. Verify that the directory no longer exists.

## Workflow follow-up

- Archive the change after the user asks. Its delta updates "Test harness
  runs on both release hosts" in `release-cycles`. Then merge the branch into
  the local `main` with `--no-ff`. Push only when the user asks.
- Tag the merge as the next `hull-ref` after the reference's pre-tag checks,
  when the user asks. The tag carries `tests/test_guard.py` to the six
  wrappers through their adoptions.

## Follow-up after closure

- `bash tests/run-runtime.sh --guard` on WSL and on the macOS Podman Machine,
  in the next product release's host runs.
  `test_existing_late_sockets_and_aliases_across_bind_roots` must pass. On the
  macOS Podman Machine this is its first run under SELinux past the control.
