# Design

## Context

`tools/powershell.sh` builds a local image containing the pinned PSScriptAnalyzer package and uses it to run lint and the Windows shim fixtures. The version of Windows PowerShell supported by the shim is a separate constraint. See `proposal.md` for the affected input.

## Goals / Non-Goals

**Goals**

- Select and verify an admitted release of the local PowerShell lint image.
- Preserve the existing acceptance contracts that the updated input serves.

**Non-Goals**

- Unrelated pin changes or publication outside the existing release procedure.

## Decisions

1. **Admission and evidence.** Use the family update admission policy in `hull-core/docs/propagation.md` before editing the pin. The December 19 availability check is a baseline for review. Record the check time, source publication times, any exclusions, package and advisory findings, and the decision in the owning repository's `docs/validation.md`. Resolve a vendor-published stable LTS image and confirm its supported architectures. If an official digest for the existing route is unavailable, use the maintained 7.6 LTS archive and compatible base packaging pattern already exercised by `powershell-toolchain`.
2. **Update scope.** Prefer an immutable official image from the 7.6 LTS line. Reuse the kit's existing vendor archive and integrity checks if the stable image route is unavailable. Keep analyzer inputs verified and the final module install network-free.
3. **Integration and rollout.** Use `tools/select-tests.py` for the actual files and record the selected checks with the map SHA-256. Shared copies move through the relevant reference or kit-reference release and adoption procedures.

## Risks / Trade-offs

- PowerShell runtime differences can mask Windows PowerShell 5.1 problems → retain ASCII compatibility and exercise the existing shim fixtures with their fake `wsl.exe`.

## Migration Plan

1. Verify the source and artifact identity before selecting the candidate.
2. Stage the scoped changes and run the applicable session checks before treating the candidate as usable.
3. If validation finds a regression, retain the previous pin and record the failure. If a candidate image or kit was already installed for a smoke run, revert to the last verified installation through its existing rollback or registration procedure.

## Upstream Sources

- [Microsoft support lifecycle](https://learn.microsoft.com/lifecycle/products/powershell) and [PowerShell 7.6.11 release](https://github.com/PowerShell/PowerShell/releases/tag/v7.6.11)
