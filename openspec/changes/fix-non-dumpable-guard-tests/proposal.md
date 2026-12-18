# Proposal

## Why

The native Linux release run of `hull-ref-19` failed in `--guard`. The cause
is two tests, `test_waiting_guard_is_confined_and_keeps_only_standard_error`
and `test_real_provider_preconnect_and_descriptor_contract`. They list
`/proc/1/fd` from inside the guarded application. Since `d86e0c6`
(`harden-launcher-egress-and-governance`, 2026-12-07), the guard makes itself
non-dumpable (`PR_SET_DUMPABLE=0`), so the kernel refuses that listing to an
application without capabilities. The two tests therefore cannot pass on any
host, in `hull-core` or in the six wrappers that carry the shared
`tests/test_guard.py`.

The descriptor contract they protect has had no host evidence since then: the
waiting guard keeps only standard error, and descriptor 3 carries the approved
proxy channel to the application. The record "Native Linux release run of
`hull-ref-19`" in `docs/validation.md` leaves this change as its follow-up.

## What Changes

- `test_waiting_guard_is_confined_and_keeps_only_standard_error` and
  `test_real_provider_preconnect_and_descriptor_contract` read the waiting
  guard's descriptors through an observer outside the guard's confinement.
  The observer is a process started in the running guarded container with
  `podman exec --privileged --user 0`. It must see exactly descriptor 2, in
  offline and in provider mode.
- From inside the application, both tests assert the opposite: listing
  `/proc/1/fd` and opening `/proc/1/mem` fail with `EACCES`. The other checks
  stay: the guard's name, the matching `NoNewPrivs` and seccomp state, and the
  provider channel exchange on descriptor 3.
- The `network-egress` spec states that the waiting guard is non-dumpable, so
  the application cannot list its descriptors or open its memory. The guard
  has behaved this way since `d86e0c6`, but no requirement recorded it.
- `network/README.md` (shared), `docs/network-contract.md` and
  `docs/launcher-test-map.md` mention the non-dumpable guard and how the tests
  observe it.
- No change to the guard, the launcher, the images or any runtime behavior.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `network-egress`: the requirement "Restricted sessions run the application
  under a confined init" adds that the waiting guard is non-dumpable. Its
  "Confined supervisor" scenario adds that the application cannot list the
  guard's descriptors or open its memory.

## Impact

- Code: `tests/test_guard.py` only, a shared test copied unchanged to the
  wrappers. The fix reaches them, with the spec delta for their
  `network-egress` copy, through the next reference release and its
  adoptions, not through this change.
- Documentation: `network/README.md`, `docs/network-contract.md`,
  `docs/launcher-test-map.md`, and the change's record in
  `docs/validation.md`.
- Verification: the session has no guard toolchain or runtime image, so
  `--guard` is unavailable there. The real `--guard` run on WSL, on the native
  Linux host and in the macOS and Windows Podman machines is follow-up after
  closure.
- Out of scope: a test of the relay's `/proc/<pid>/mem` denial, which the
  release run record also notes as missing; the separate preparation of the
  nested systemd sample on the native Linux host.
