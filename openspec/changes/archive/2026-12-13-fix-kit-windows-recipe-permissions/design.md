# Design

## Context

Hull's `--hull-toolchain add` refuses a recipe whose mode has group or other write bits. WSL DrvFS with default mount options maps a Windows file to mode 0777, or to 0555 when the file has the read-only attribute. openspec-toolchain therefore sets the attribute after publishing the recipe (change `fix-windows-recipe-permissions`, 2026-12-09). The other nine kits use one of two patterns:

- **Native writers** (go, node, python, rust, jvm, rocky9-systemd): `build.ps1` writes files through an identical `Write-AtomicFile` helper (staged file, then `File.Replace` or `File.Move`).
- **Machine writers** (al2023-systemd, powershell, docgen): `build.ps1` runs `build.sh` inside the Podman machine through `podman machine ssh`, and `build.sh` writes the recipe on `/mnt/<drive>`.

## Decisions

- **Native writers:** `Write-AtomicFile` gains a `-ReadOnly` switch, which only recipe writes pass. On Windows it clears an existing read-only attribute just before `File.Replace`, which cannot overwrite a read-only destination. It sets the attribute after publication and restores it if replacement fails. This is the openspec logic moved into the shared helper.
- **Machine writers:** before the machine build, `build.ps1` clears the attribute on an existing recipe so that `build.sh` can replace it through DrvFS. After a successful build it sets the attribute; failing to do so ends the build with a diagnostic. If the build fails, the `finally` block that releases the machine lease restores the attribute.
- **Mirror profiles stay writable.** Hull does not check their permissions, and keeping them out of scope keeps the change small.
- **No shared code in hull-core.** Each kit owns its `build.ps1`; the change only coordinates the same fix across repositories.

## Risks / Trade-offs

- The attribute is a Windows-only behavior. CI and the local tests run PowerShell 7 on Linux, where the checks are skipped. The fake `podman.exe` used by the machine-writer tests runs only outside Windows. The real check is therefore the operator's Windows run of `--hull-toolchain add` and the x86_64 smoke test.
- Changing nine kits voids the aarch64 smoke records taken on the previous commits. The operator repeats them on the new commits.
