# Proposal

## Why

ShellCheck 0.12.0 is a published stable update with new and widened checks that can affect tracked scripts across the family.

## What Changes

- Move the local ShellCheck image from `v0.11.0` amd64 digest `b9389b73c8f2` to `v0.12.0` amd64 digest `f619045892a0`, subject to the update admission policy.
- Update the image reference in `tools/shellcheck.sh`. Address findings introduced by the upgrade while preserving script behavior.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. Existing requirements cover the maintenance change.

## Impact

- Affected repository — `hull-core`. The local helper checks tracked shell scripts at warning severity. Hosted workflows have their own lint entry points and runner packages.
- Record any runtime smoke checks deferred to the next reference or kit release.
