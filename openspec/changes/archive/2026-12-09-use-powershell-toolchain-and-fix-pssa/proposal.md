# Proposal

## Why

GitHub Actions CI on `hull-core` failed in `PSScriptAnalyzer and PowerShell shim tests` with `launcher/windows/core.ps1:305:1: PSUseDeclaredVarsMoreThanAssignments: The variable 'stoppedText' is assigned but never used`, a leftover from `expand-hull-help` (`ab7f596`) when `--hull-help` switched to static rendered help files. That defect escaped local validation because `tools/powershell.sh` could not fetch PSScriptAnalyzer offline and did not look up a registered `powershell` toolchain image in `/toolchains`.

## What Changes

- Remove the unused `$stoppedText` assignment in `launcher/windows/core.ps1` (and update the stale comment on line 410 that still says help runs Bash from `drvfs`).
- Update `tools/powershell.sh` to discover and run an offline registered `powershell` toolchain image from `/toolchains/index.json` (or an explicit `HULL_POWERSHELL_IMAGE` override) with `--pull=never --network=none`, falling back to the existing host-side `tools/powershell.Containerfile` build only when no toolchain image is available.
- Enforce `Import-Module PSScriptAnalyzer -RequiredVersion 1.24.0` inside `tools/powershell.sh` so an outdated toolchain image fails closed rather than silently linting with a mismatched analyzer version.
- Add `powershell-toolchain` to the standalone toolchain repositories table in `docs/templates/toolchains.md.tmpl` and re-render `docs/toolchains.md`.
- Add unit tests covering `tools/powershell.sh` toolchain image selection, `HULL_POWERSHELL_IMAGE` override, missing-image refusal, and host fallback behavior.

## Capabilities

### New Capabilities

### Modified Capabilities
- `shared-launcher`: Extend the `PowerShell files pass PSScriptAnalyzer and logic tests` requirement so the reference PowerShell check uses a registered offline `powershell` toolchain image (or explicit image override) with exact pinned `PSScriptAnalyzer` version enforcement before falling back to a host-built image.

## Impact

- `launcher/windows/core.ps1`: Shared Windows shim (unblocks CI immediately; propagated to sibling wrappers on the next reference tag).
- `tools/powershell.sh`: Reference-only lint/test runner (never copied to wrappers); gains offline execution in sandbox sessions when `powershell-toolchain` is installed.
- `docs/templates/toolchains.md.tmpl` and rendered `docs/toolchains.md`: Documents the eleventh standalone toolchain repository (`powershell-toolchain`).
- `tests/`: New unit test module (plus `tools/test-areas.json` entry if a new test file is added) verifying `tools/powershell.sh` selection logic offline.
