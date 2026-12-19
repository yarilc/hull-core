# Proposal

## Why

The temporary `validate-node24` toolchain recipe embedded in the Windows validation script predates the 24.24.0 security release.

## What Changes

- Move the Windows validation Node.js recipe from Node.js 24.22.3 to Node.js 24.24.0 or a newer admitted 24.x security patch, subject to the update admission policy.
- Update the embedded recipe's version, Linux x64 archive URL and SHA-256 in `tools/windows-validate.ps1`, and keep registration and restore using the same version.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. Existing requirements cover the maintenance change.

## Impact

- Affected repository — `hull-core`. This recipe is created by the Windows validation harness inside the validation flow. It has a different purpose from the runtime base and the optional Node kit.
- On Windows PowerShell 5.1, run `tools/windows-validate.ps1` against an authorized disposable checkout and confirm the embedded recipe is added, launched and restored.
