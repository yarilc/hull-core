# Proposal

## Why

PowerShell 7.4 lost support on 2026-11-10. The immutable local lint image still starts from that line.

## What Changes

- Move the local PowerShell lint image from PowerShell 7.4.7 on Ubuntu 22.04 to an admitted immutable PowerShell 7.6 LTS image, starting with 7.6.11, subject to the update admission policy.
- Update `tools/powershell.Containerfile` and only the helper setup necessary for the new base. Keep PSScriptAnalyzer pinned to 1.25.0 and verify its offline installation.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. Existing requirements cover the maintenance change.

## Impact

- Affected repository — `hull-core`. `tools/powershell.sh` builds a local image containing the pinned PSScriptAnalyzer package and uses it to run lint and the Windows shim fixtures. The version of Windows PowerShell supported by the shim is a separate constraint.
- Run the Windows PowerShell 5.1 validation on a Windows host after closure.
