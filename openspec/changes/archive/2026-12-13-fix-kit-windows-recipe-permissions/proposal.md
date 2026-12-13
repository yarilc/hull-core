# Proposal

## Why

On Windows, `build.ps1` in nine toolchain kits writes the recipe under `%LOCALAPPDATA%` as an ordinary file. WSL DrvFS shows that file as group- and world-writable, so `--hull-toolchain add` refuses it ("Toolchain recipe must be owned by caller or root and not group/other writable"). The operator's x86_64 Windows run on 2026-12-11 failed this way for every kit except openspec-toolchain. openspec-toolchain fixed the same defect on 2026-12-09 (its change `fix-windows-recipe-permissions`), but the fix never reached the other kits. Windows is the main x86_64 environment, so the kits cannot be smoke-tested or released for x86_64 until this is fixed.

## What Changes

- In go, node, python, rust, jvm and rocky9-systemd, `build.ps1` writes each toolchain recipe atomically and sets the Windows read-only attribute after publication. A rebuild clears the attribute only to replace the file, and restores it if the replacement fails. Mirror profiles are unchanged, because Hull does not check their permissions.
- In al2023-systemd, powershell and docgen, the recipe is written by `build.sh` inside the Podman machine. `build.ps1` clears an existing read-only attribute before the machine build, sets it after a successful build, and restores it when the build fails.
- PowerShell tests in the six native kits cover first publication and a rebuild over a read-only recipe. On Windows they also check the attribute. README and CHANGELOG 1.0.0 describe the behavior.
- The kits are not yet released, so the fix ships in 1.0.0. The aarch64 smoke records taken before the fix are void for the changed kits and must be taken again.

## Capabilities

### New Capabilities

- `toolchain-kit-windows-recipes`: Windows builds of the toolchain kits publish recipes that Hull accepts as generated.

### Modified Capabilities

## Impact

`build.ps1`, `tests/build_ps1_tests.ps1`, `README.md` and `CHANGELOG.md` in nine kit repositories. openspec-toolchain already complies and is unchanged. No change to hull-core code or to the shared kit release files (`kit-ref-1`).
