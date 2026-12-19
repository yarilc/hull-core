# Proposal

## Why

GitHub-hosted runners removed Node.js 20. This approved successor line publishes an action that runs on Node.js 24.

## What Changes

- Move `actions/checkout` in family workflows from v4.2.2 (`11bd71901bbe5b1630ceea73d27597364c9af683`) to v7.0.1 (`3d3c42e5aac5ba805825da76410c181273ba90b1`), subject to the update admission policy.
- Change the full SHA and version comment of `actions/checkout` in ci.yml and release.yml under `.github/workflows/` and `toolchain-kit/.github/workflows/` in `hull-core`. Propagate through the respective reference workflows.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. Existing requirements cover the maintenance change.

## Impact

- Affected repository — `hull-core`. Hull workflows and kit workflow templates are controlled copies. The kit reference uses its independent `kit-ref-N` tags.
- After an authorized push, read the first affected hosted CI and, when applicable, the next authorized release run. Coordinate the remaining Node 24 Actions changes before the rollout.
