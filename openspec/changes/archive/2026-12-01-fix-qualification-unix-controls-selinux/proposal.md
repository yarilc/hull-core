# Proposal

## Why

On the Apple Silicon Podman Machine with SELinux `Enforcing`, `sandbox-ref-41` reached peer readiness and passed the TCP and UDP positive controls. Offline setup then stopped at the Unix positive controls. The confined control client cannot connect or send to sockets owned by the gate process on the host, because the guest policy denies `container_t` access to `unconfined_t` sockets.

## What Changes

- Serve the connected Unix positive-control endpoints (stream, seqpacket and datagram) from a disposable fixture container that SELinux keeps confined. It runs at the shared `s0` level and sees only the gate-owned synthetic project. Use the same flow in every mode and with SELinux enabled or disabled.
- Keep the host-created path aliases and the late socket, and keep the guarded probe's existing denial checks unchanged.
- Read the positive-control evidence from the fixture's bounded, sanitized output. Report a bounded diagnostic when the fixture exits or misses readiness. Remove the fixture through the gate's owned cleanup.
- Record the working-session checks for closure as `sandbox-ref-42`, and the Apple Silicon run with SELinux `Enforcing` as follow-up after closure.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `network-egress`: the offline qualification requirement for enforcing SELinux covers Unix positive controls served by a confined fixture endpoint, and includes that fixture in the startup failure diagnostics.

## Impact

Affected areas are the fixed qualification gate (`network/qualify.py`), the fixed peer program (`network/qualification_peer.py`), the qualification tests, `network/README.md` and the validation record. The launcher, the session helper and the guard are not changed. Mirror and provider qualification share the new Unix control flow and need regression coverage. Their full acceptance with SELinux enforcing remains a separate scope, because their guarded probes still bind release files directly. Changing qualification code invalidates existing reports through the code fingerprint, so installations requalify after the update.
