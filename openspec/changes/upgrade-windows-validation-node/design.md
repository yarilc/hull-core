# Design

## Context

This recipe is created by the Windows validation harness inside the validation flow. It has a different purpose from the runtime base and the optional Node kit. See `proposal.md` for the affected input.

## Goals / Non-Goals

**Goals**

- Select and verify an admitted release of the Windows validation Node.js recipe.
- Preserve the existing acceptance contracts that the updated input serves.

**Non-Goals**

- Unrelated pin changes or publication outside the existing release procedure.

## Decisions

1. **Admission and evidence.** Use the family update admission policy in `hull-core/docs/propagation.md` before editing the pin. The December 19 availability check is a baseline for review. Record the check time, source publication times, any exclusions, package and advisory findings, and the decision in the owning repository's `docs/validation.md`. Review the official Node.js 24 release notes and signed archive checksums. Confirm that the selected Linux x64 package is the same release used by the standalone Node kit if its pin remains current.
2. **Update scope.** Use the vendor's Linux x64 archive because the toolchain runs inside the existing machine. Keep recipe shape, name and existing cleanup behavior.
3. **Integration and rollout.** Use `tools/select-tests.py` for the actual files and record the selected checks with the map SHA-256. Shared copies move through the relevant reference or kit-reference release and adoption procedures.

## Risks / Trade-offs

- A stale generated path or checksum can break restore → check that URL, reported version and registration all use the same release.

## Migration Plan

1. Verify the source and artifact identity before selecting the candidate.
2. Stage the scoped changes and run the applicable session checks before treating the candidate as usable.
3. If validation finds a regression, retain the previous pin and record the failure. If a candidate image or kit was already installed for a smoke run, revert to the last verified installation through its existing rollback or registration procedure.

## Upstream Sources

- [Node.js 24.24.0 release](https://nodejs.org/en/blog/release/v24.24.0) and [official release archive](https://nodejs.org/dist/v24.24.0/)
