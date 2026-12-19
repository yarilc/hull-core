# Proposal

## Why

Podman 6.2.1 publishes a bug-fix build on the immutable image line used by the session engine.

## What Changes

- Move the Podman session engine from `v6.2.0-immutable` at `e0da0a3aba6b` to `v6.2.1-immutable` at `1e0371fee6f5`, subject to the update admission policy.
- Update the `FROM` tag and digest together in `launcher/engine/Containerfile` and refresh any expected version derived by its tests.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. Existing requirements cover the maintenance change.

## Impact

- Affected repository — `hull-core`. The engine already uses native kernel overlay, its protected read-only library, and session-owned writable storage. Its Containerfile declares the engine capabilities setup reads.
- Use the normal reference release and wrapper adoption path for the shared engine file. Repeat the engine modes during the host release runs.
