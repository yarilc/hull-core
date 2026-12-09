# Tasks

## 1. Fix Unused Variable in Windows Shim

- [x] 1.1 Remove the unused `$stoppedText` assignment in `launcher/windows/core.ps1` (lines 305-306) and update the stale comment on line 410 so it refers only to setup running Bash from `drvfs`. Verify no reference to `stoppedText` remains in `hull-core` and confirm `launcher/windows/core.ps1` stays ASCII-only with LF line endings.

## 2. Integrate `tools/powershell.sh` with `powershell-toolchain`

- [x] 2.1 Update `tools/powershell.sh` to select the container image in order: explicit `HULL_POWERSHELL_IMAGE` override (fail closed if absent in `podman`), registered `powershell` toolchain image discovered from `${HULL_TOOLCHAINS_INDEX:-/toolchains/index.json}` when present in `podman`, or the existing `tools/powershell.Containerfile` fallback; pass `--pull=never --network=none` and `--env "PSSA_VERSION=$pssa_version"`, and enforce `Import-Module PSScriptAnalyzer -RequiredVersion $env:PSSA_VERSION`. Verify Bash syntax with `bash -n tools/powershell.sh`.
- [x] 2.2 Add `tests/test_powershell_tool.py` covering `HULL_POWERSHELL_IMAGE` present/missing, `/toolchains/index.json` discovery present/missing/malformed, `--pull=never` and `PSSA_VERSION` forwarding, and offline host-fallback failure with fake `podman`/`curl` stubs, and register the test module in `tools/test-areas.json` under `lint-tools`. Verify with `python3 -B tools/parallel_tests.py test_powershell_tool test_areas`.

## 3. Update Toolchain Documentation

- [x] 3.1 Add `powershell-toolchain` to the standalone toolchain repositories table in `docs/templates/toolchains.md.tmpl` (updating the repository count to eleven) and re-render `docs/toolchains.md` via `python3 -I tools/render_docs.py`. Verify with `python3 -I tools/render_docs.py --check`.

## 4. Verification and Validation Record

- [x] 4.1 Run `python3 -I tools/select-tests.py` and execute every unit test module, lint check, and repository check it selects (plus `openspec validate use-powershell-toolchain-and-fix-pssa --strict`), then record the selector output, `map sha256`, per-command results, unavailable checks, and follow-ups in `docs/validation.md`.

## Follow-up after closure

- After building and registering `powershell-toolchain` on the host, run `bash tools/powershell.sh .` in an offline Hull session and confirm PSScriptAnalyzer (zero warnings) and all 78 cases of `tests/windows/shim_tests.ps1` pass.
- On a Windows host (Windows PowerShell 5.1), run `.\tools\windows-validate.ps1 -Checkout <the Windows checkout>` on the next reference tag that carries the `launcher/windows/core.ps1` change.
