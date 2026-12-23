# Proposal

## Why

The unguarded positive control of
`test_existing_late_sockets_and_aliases_across_bind_roots` in
`tests/test_guard.py` creates an `AF_VSOCK` socket. The standard OCI seccomp
profile of current engines denies that family with `EPERM`, so the control
fails before any guard runs. "Windows Podman Machine `--guard` run
(2026-12-23)" in `docs/validation.md` found the cause. Sessions on the Mac and
on the Windows Podman Machine show the same failure.

`--guard` therefore fails on both release hosts, WSL and the macOS Podman
Machine. This breaks "Test harness runs on both release hosts" of
`release-cycles`. Neither host will ever create the socket. The fix must land
under a new `hull-ref` tag before the next product release.

## What Changes

- The unguarded control of `test_existing_late_sockets_and_aliases_across_bind_roots`
  drops its `AF_VSOCK` step. It keeps its three `AF_UNIX` sends, which its
  guarded half then checks as denied.
- A comment in the test states why the control has no `AF_VSOCK` step, so
  that it is not added back.
- No product change. The guard and its filter, the qualification gate, the
  launcher and the images are unchanged. The guarded fixture
  `tests/guard_runtime_fixture.py` keeps its check that the guard denies
  family 40.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `release-cycles`: "Test harness runs on both release hosts" adds the
  seccomp profile to the assumptions that the tests must not make, with a
  scenario for the control on an engine that denies `AF_VSOCK`.

## Impact

- **Code:** `tests/test_guard.py` only. It is a shared test, copied unchanged
  to the six wrappers. It reaches them through the next reference tag and its
  adoptions, not through this change.
- **Documentation:** the change's record in `docs/validation.md`.
  - The record "Windows Podman Machine `--guard` run (2026-12-23)" points its
    follow-up to this change.
  - The record "Host run follow-ups review (2026-12-23)" notes that the user
    dropped its `curl` runtime case on 2026-12-23. Nothing in the family uses
    `curl` or a Docker-API client against the session engine.
  - The shared memory's `open-items.md` drops both candidate-change entries.
    `working-practices.md` records the scope decision on Docker-API clients.
- **Verification in the session:**
  - the user chose to apply the change in an unrestricted session, which can
    build the runtime and guard toolchain images;
  - the test then runs under `--guard` on the session engine, which denies
    `AF_VSOCK` like the release hosts. On `main` it must fail in the control,
    and on the branch it must pass;
  - this is the first run of the test's guarded half on such an engine.
- **Follow-up after closure:** `--guard` on WSL and on the macOS Podman
  Machine, in the next product release's host runs.
- **Out of scope:**
  - any test or check of a Docker-API client against the session engine (see
    the review record above);
  - reporting the `AF_VSOCK` step as not applicable instead of dropping it
    (see design);
  - changes to the guard, its filter or `tests/guard_runtime_fixture.py`.
