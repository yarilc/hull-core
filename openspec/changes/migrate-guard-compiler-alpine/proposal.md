# Proposal

## Why

The Alpine 3.20 line used by the static guard compiler has lost upstream support. Alpine 3.25 has stable images for both supported architectures.

## What Changes

- Move the guard compiler Alpine line from Alpine 3.20 at `d9e853e87e55`, out of support since 2026-04-01 to Alpine 3.25, starting with 3.25.1 at `deacde40308b` after admission, subject to the update admission policy.
- Move `network/guard-build.Containerfile` to the admitted multi-architecture index. Refresh the Alpine 3.20 children used by the Windows and runtime smoke fixtures with verified replacement artifacts.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. Existing requirements cover the maintenance change.

## Impact

- Affected repository — `hull-core`. The build image compiles the static native bootstrap. Its identity is a setup input, and setup and fixture tests contain Alpine digest expectations.
- At the reference release, verify production guard runs and the Windows validation fixture on operator hosts, then follow normal wrapper adoption.
