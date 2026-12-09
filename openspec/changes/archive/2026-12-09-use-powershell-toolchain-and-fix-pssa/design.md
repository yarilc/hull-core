# Design

## Context

See `proposal.md` for motivation and scope. Two concrete facts constrain this change:
1. `launcher/windows/core.ps1` is a shared file copied to sibling wrappers at reference tags; removing unused `$stoppedText` (lines 305-306) and fixing the stale comment on line 410 preserves all runtime behavior while restoring green PSScriptAnalyzer checks in CI.
2. `tools/powershell.sh` is reference-only (never copied to wrappers). Inside a Hull session, `/toolchains/index.json` lists installed toolchains (each image toolchain carries `images: [{"reference": "...", "image_id": "..."}]`) and `/toolchains/.images` is mounted read-only into the session container engine, where `podman image exists <reference>` returns 0 without network access.

## Goals / Non-Goals

**Goals:**
- Fix the `PSUseDeclaredVarsMoreThanAssignments` warning on `$stoppedText` in `launcher/windows/core.ps1`.
- Enable `bash tools/powershell.sh <checkout>` to run completely offline inside Hull sessions when `powershell-toolchain` (`name: "powershell"`) is registered in `/toolchains`.
- Fail closed if the selected image does not provide the exact pinned `PSScriptAnalyzer` version (`1.24.0`).
- Document `powershell-toolchain` in `docs/templates/toolchains.md.tmpl` and re-render `docs/toolchains.md`.

**Non-Goals:**
- Changing the CI workflow `.github/workflows/ci.yml` (GitHub Actions `ubuntu-24.04` already has `pwsh` natively and pins `PSScriptAnalyzer` `1.24.0`).
- Cutting a reference release tag or propagating to sibling wrappers in this change (sibling wrappers on `hull-ref-12` still use `$stoppedText` and will adopt the cleaned shim at the next release tag).
- Replacing `tools/powershell.Containerfile` (kept as the host-side fallback when no `powershell` toolchain image is registered).

## Decisions

### 1. Image selection precedence in `tools/powershell.sh`
Resolve the container image in three explicit tiers:
1. **`HULL_POWERSHELL_IMAGE` environment variable (explicit override)**: validate non-empty, require `podman image exists "$image"` (fail closed if missing — never pull or build), and run with `--pull=never --network=none`.
2. **Registered `powershell` toolchain image**: if `${HULL_TOOLCHAINS_INDEX:-/toolchains/index.json}` is a readable regular file and `python3` is available, read the `images[0].reference` of the toolchain entry with `"name": "powershell"` (ignoring unreadable/malformed index gracefully). If a non-empty reference is found and `podman image exists "$ref"` succeeds, use it with `--pull=never --network=none`.
3. **Host-built fallback (`localhost/hull-tools-powershell:<hash>`)**: unchanged behavior when neither tier 1 nor tier 2 applies, building from `tools/powershell.Containerfile` if absent and running with `--pull=never --network=none`.

- **Why**: Works offline out of the box in Hull sessions with zero configuration, gives operators/tests an explicit deterministic override (`HULL_POWERSHELL_IMAGE`), and preserves existing host-outside-session behavior for contributors who have not registered `powershell-toolchain`.
- **Note on `HULL_TOOLCHAINS_INDEX`**: Allowing an internal/test override path (defaulting to `/toolchains/index.json`) lets `tests/test_powershell_tool.py` verify toolchain discovery offline with synthetic index files and fake `podman` stubs without root or `/toolchains` writes.

### 2. Exact `PSScriptAnalyzer` version enforcement
Change `Import-Module PSScriptAnalyzer` inside `tools/powershell.sh`'s PowerShell script block to:
```powershell
Import-Module PSScriptAnalyzer -RequiredVersion $env:PSSA_VERSION
```
passing `--env "PSSA_VERSION=$pssa_version"` (`1.24.0`).
- **Why**: Decouples the toolchain image tag (`localhost/powershell:1.0.0`, `1.1.0`, ...) from `tools/powershell.sh` while guaranteeing fail-closed parity with `.github/workflows/ci.yml` if `pssa_version` ever bumps.

### 3. Minimal shim cleanup in `launcher/windows/core.ps1`
Delete lines 305-306 (`$stoppedText = ...`) and update line 410 from `# Setup and help run Bash from a folder on drvfs...` to `# Setup runs Bash from a folder on drvfs...`. No behavioral or error-message change.

### 4. Test coverage and `tools/test-areas.json`
Add `tests/test_powershell_tool.py` testing `tools/powershell.sh` with fake `podman` and `curl` stubs (explicit override present/missing, `/toolchains/index.json` discovery present/missing, `--pull=never` and `PSSA_VERSION` forwarding, host fallback error when offline). Register `tests/test_powershell_tool.py` in `tools/test-areas.json` under the `lint-tools` area so `tests/test_areas.py` and `tools/select-tests.py` cover it.

## Risks / Trade-offs

- **[`tools/powershell.sh` uses `python3` to parse `/toolchains/index.json`]** → Mitigation: `python3` is already a core requirement of `hull-core` and present in every runtime image and host; if `python3` is absent on a bare host, tier 2 cleanly skips to tier 3.
- **[`powershell-toolchain` not yet installed in the current session when this change is applied]** → Mitigation: `tests/test_powershell_tool.py` validates `tools/powershell.sh` offline with stubs; if `powershell-toolchain` is registered before closure, `bash tools/powershell.sh .` runs live in-session, otherwise it is recorded per `change-validation` and run immediately after operator registration (or on GitHub CI push).
