# Proposal

## Why

GitHub-hosted runners removed Node.js 20. This approved successor line publishes an action that runs on Node.js 24.

## What Changes

- Move `actions/setup-python` in family workflows from v5.6.0 (`a26af69be951a213d495a4c3e4e4022e16d87065`) to v7.1.0 (`6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`), subject to the update admission policy.
- Change the full SHA and version comment of `actions/setup-python` in ci.yml and release.yml under `.github/workflows/` and `toolchain-kit/.github/workflows/` in `hull-core`. Propagate through the respective reference workflows.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. Existing requirements cover the maintenance change.

## Impact

- Affected repository — `hull-core`. Hull workflows and kit workflow templates are controlled copies. The kit reference uses its independent `kit-ref-N` tags.
- After an authorized push, read the first affected hosted CI and, when applicable, the next authorized release run. Coordinate the remaining Node 24 Actions changes before the rollout.
