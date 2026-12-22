# Proposal

## Why

The `network-egress` requirement "Trusted bootstrap and descriptor hygiene"
states that the relay runs non-dumpable and not as a direct child of the
untrusted application, so that `/proc/<pid>/mem` cannot hijack its
descriptor. Its scenario "Relay channel for mirror or provider mode" adds that
the confined application cannot open `/proc/<relay_pid>/mem`.
`harden-launcher-egress-and-governance` (`d86e0c6`, 2026-12-07) implemented
this in `network/relay.py`, but no test in `tests/` checks it: a relay worker
that stayed dumpable, or that became the application's child again, would
pass every runner mode. The record "Native Linux release run of `hull-ref-19`"
and the change `fix-non-dumpable-guard-tests` both leave this test to a
separate change.

## What Changes

- A new `--guard` case in `tests/test_guard.py` runs the shipped
  `network/relay.py` in front of a test application, in a provider-mode
  container under the production guard. A test-side peer on the provider
  socket completes only the multiplex handshake, so the case needs no proxy
  image and no third container.
- From inside the application, the case asserts the relay's contract:
  - exactly one relay worker exists, its parent is the guard (PID 1) and its
    user is the application's own;
  - descriptor 3 is closed in the application;
  - listing `/proc/<relay_pid>/fd` and opening `/proc/<relay_pid>/mem` both
    fail with `EACCES`.
- From outside the guard's confinement, the observer of
  `fix-non-dumpable-guard-tests` reads the relay worker's descriptor 3 as a
  socket. The refused process is thus shown to hold the egress channel. The
  same case also checks that the waiting guard keeps only standard error in a
  session with a relay.
- `network/README.md` (shared), `docs/network-contract.md` and
  `docs/launcher-test-map.md` state that the relay worker is non-dumpable and
  a child of the guard, and name the test.
- No change to the relay, the guard, the launcher, the images or any runtime
  behavior. No requirement changes: the change declares `skip_specs: true`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The requirement "Trusted bootstrap and descriptor hygiene" of
`network-egress` and its scenario "Relay channel for mirror or provider mode"
already state every property the new test asserts. The change adds evidence,
not behavior.

## Impact

- Code: `tests/test_guard.py` only, a shared test copied unchanged to the six
  wrappers. It reaches them through the next reference release and its
  adoptions, not through this change.
- Documentation: `network/README.md`, `docs/network-contract.md`,
  `docs/launcher-test-map.md`, and the change's record in
  `docs/validation.md`. The records "Native Linux release run of
  `hull-ref-19`" and "Change `fix-non-dumpable-guard-tests`" point their relay
  follow-up to this change, and so does the shared memory's open items.
- Verification: `--guard` runs in the session if the guard toolchain and the
  runtime image can be built on the session engine, as on 2026-12-18 and
  2026-12-19. Otherwise the record names it unavailable. The whole mode on
  WSL, on the native Linux host and in the macOS and Windows Podman machines
  is follow-up after closure, with the pending `--guard` runs of
  `fix-non-dumpable-guard-tests`.
- Out of scope: `ptrace` attach and `pidfd_getfd` against the relay (the guard
  filter already denies `pidfd_getfd`), a mirror-mode run of the case (the
  relay worker's code path is the same; mirror mode only adds a listener), and
  any change to the relay's own descriptors.
