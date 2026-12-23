# Design

## Context

See `proposal.md` for the motivation and `specs/` for the scenario added.

- **The control.** `test_existing_late_sockets_and_aliases_across_bind_roots`
  starts an unguarded `--network=none` container of the runtime image. Its
  Python program sends through three `AF_UNIX` sockets bound in the test
  fixture, then runs `socket.socket(40, socket.SOCK_STREAM).close()`. The
  test's guarded half, `tests/guard_bind_fixture.py`, checks only `AF_UNIX`
  connections.
- **Why the control fails on the release hosts.** On the Windows Podman
  Machine, `/usr/share/containers/seccomp.json` admits `socket` only when the
  family differs from 40 (`SCMP_CMP_NE`). An earlier probe on the macOS Podman
  Machine had already shown that the profile, not the kernel, refuses the
  socket: it was created with `--security-opt seccomp=unconfined` and outside
  containers. The probe is in `docs/validation.md`, "The AF_VSOCK control
  (round 4) points at the machine's seccomp profile". A session engine runs
  under a profile derived from its host engine's default (`launcher/core.sh`,
  the engine's `seccomp` option), so sessions on both machines deny the family
  too.
- **The guard's own denial.** The guard's socket filter in
  `network/guard_seccomp.h` is an allowlist. `socket` passes only for
  `AF_INET` and `AF_INET6`; every other family takes the same `EPERM` return.
  `tests/guard_runtime_fixture.py` checks that return for families `AF_UNIX`,
  `AF_NETLINK`, 40, 17, 16 and `0x100000001`. The engine profile admits
  `AF_UNIX` and `AF_NETLINK`, so their denial proves the guard's branch on
  every engine.
- **The qualification gate.** Its positive controls (`network/qualification_probe.py`,
  `control`) cover IP and `AF_UNIX` only. It has no `AF_VSOCK` positive
  control, and its guarded check on family 40 is unchanged. The
  `network-egress` requirement "Full platform support requires transport
  evidence" is unaffected.
- **The guarded half has not run on these engines.** In every recorded run on
  the Windows and macOS Podman Machines and in sessions, the test stopped in
  the control. The last recorded runs past it were on the native Linux host,
  whose profile predates the rule.

## Goals / Non-Goals

**Goals:**

- `--guard` passes on engines whose standard profile denies `AF_VSOCK`, with
  the control's three `AF_UNIX` sends and the guarded half unchanged.
- The guarded half runs once on such an engine before the reference tag.

**Non-Goals:**

- Changing the guard, its filter, the qualification gate or any image.
- Keeping an `AF_VSOCK` positive control for engines whose profile admits the
  family. Neither release host has one.

## Decisions

### D1. The control drops its `AF_VSOCK` step

The control's program ends after the `AF_UNIX` loop. The comment above it
gains one sentence: the control makes no `AF_VSOCK` step, because the release
hosts' standard seccomp profile denies that family without the guard, and
the guard's denial of it is the branch that `tests/guard_runtime_fixture.py`
checks with families the engine admits. Nothing else in the test changes.

Alternatives considered:

- **Reporting the step as not applicable on `EPERM`.** This would keep a
  `created` branch that neither release host would ever run, plus the code
  and checks to tell the two branches apart. The user chose to drop the step
  on 2026-12-23.
- **Running the control with `--security-opt seccomp=unconfined`.** The
  control would then run under a different profile from the guarded
  containers that it vouches for. The test suite also keeps the standard
  seccomp and SELinux policy on every container it starts, except the
  runner's. On a nested engine, such as a session's, the option would not
  even lift the denial, because seccomp filters stack.
- **Skipping the test when the step fails.** This would drop the `AF_UNIX`
  bind-root checks, which are the point of the test.

### D2. Records and shared memory

- **The change's record** in `docs/validation.md` holds the selection, the
  runs of D3 and the follow-up.
- **"Windows Podman Machine `--guard` run (2026-12-23)"** points its fix to
  this change.
- **"Host run follow-ups review (2026-12-23)"** notes that the user dropped
  the `curl` runtime case on 2026-12-23. The decision closes the manual check
  with a Docker-compatible client without a test, because nothing in the
  family uses `curl` or a Docker-API client against the session engine:
  - the launcher reaches the engine with `podman --remote`;
  - the kits' build scripts unset `DOCKER_HOST` for their engine commands;
  - `DOCKER_HOST` appears only in user-facing text.
- **`open-items.md`** drops both candidate-change entries: "`AF_VSOCK`
  control of `test_guard`" and "Exec exit status through the
  Docker-compatible API". The AF_VSOCK follow-up of this change joins the
  next product release's host runs.
- **`working-practices.md`** gains a Scope entry for Docker-API clients of
  the session engine, with its Why and How to apply. Like the `gemini-api`
  entry, it stops later sessions from proposing the check again.
- **No changelog entry**, because only a test changes, as in
  `add-relay-memory-denial-test`.

### D3. Checks in the working session

The user chose on 2026-12-23 to apply the change in an unrestricted session.

- **Images.** Build the guard toolchain and `localhost/hull-core:latest` on
  the session engine, as the shared memory's `session-environment.md`
  describes. On `aarch64`, run a scratch copy of `tests/run-runtime.sh` with
  `--user 1000:1000`.
- **The test, before and after.** Run
  `--guard -k test_existing_late_sockets_and_aliases_across_bind_roots`:
  - from a scratch clone of `main`: it must fail in the control with
    `PermissionError` (errno 1), reproducing the release host failure;
  - from the branch: it must pass, guarded half included.
- **Selection.** A probe commit that touched `tests/test_guard.py`,
  `docs/validation.md` and `open-items.md` selected:
  - images: `localhost/hull-core:latest` and
    `localhost/hull-core-guard-toolchain:development`;
  - unit tests: `test_guard`;
  - Python 3.9 compilation of `tests/test_guard.py`;
  - checks: `git diff --check` and `legacy-names.py`;
  - runner mode: `--guard`.

  The rest of `--guard` runs as far as two containers allow. The three
  `test_guarded_multiplex_*` cases need a third container and are recorded as
  unavailable.

## Risks / Trade-offs

- [The guarded half fails on an engine that denies `AF_VSOCK`, now that the
  control no longer stops the test] → D3 runs it before the tag. A test
  defect that also affects the release hosts is fixed in this change, after
  telling the user. A cause specific to the session is recorded as
  unavailable there, with its reason.
- [The session engine has no SELinux, unlike the macOS Podman Machine] → The
  product release host run on that machine is the first run of the guarded
  half under SELinux. Its record names the result.
- [The guard's family-40 denial is never shown apart from the engine's
  denial] → It was already masked on these engines: the guarded fixture's
  family-40 check passes on the engine's denial alone. The guard's branch is
  the allowlist's single deny return, which `AF_UNIX` and `AF_NETLINK`
  exercise under the guard on every engine.

## Migration Plan

Test-only change. After closure, a new `hull-ref` tag carries
`tests/test_guard.py` to the six wrappers through their adoptions. Rollback
reverts the merge.
