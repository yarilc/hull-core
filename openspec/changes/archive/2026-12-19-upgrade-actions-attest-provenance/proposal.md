# Proposal

## Why

GitHub-hosted runners removed Node.js 20. This approved successor line publishes an action that runs on Node.js 24.

## What Changes

- Move `actions/attest-build-provenance` in family workflows from v2.4.0 (`e8998f949152b193b063cb0ec769d69d929409be`) to v4.2.2 (`4d101475d8b20a2381f78447822ac1eab6504dd8`), subject to the update admission policy.
- Change the full SHA and version comment of `actions/attest-build-provenance` in release.yml under `.github/workflows/` and `toolchain-kit/.github/workflows/` in `hull-core`. Propagate through the respective reference workflows.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. Existing requirements cover the maintenance change.

## Impact

- Affected repository — `hull-core`. Hull workflows and kit workflow templates are controlled copies. The kit reference uses its independent `kit-ref-N` tags.
- After an authorized push, read the first affected hosted CI and, when applicable, the next authorized release run. Coordinate the remaining Node 24 Actions changes before the rollout.
