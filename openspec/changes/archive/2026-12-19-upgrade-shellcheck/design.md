# Design

## Context

The local helper checks tracked shell scripts at warning severity. Hosted workflows have their own lint entry points and runner packages. See `proposal.md` for the affected input.

## Goals / Non-Goals

**Goals**

- Select and verify an admitted release of the local ShellCheck image.
- Preserve the existing acceptance contracts that the updated input serves.

**Non-Goals**

- Unrelated pin changes or publication outside the existing release procedure.

## Decisions

1. **Admission and evidence.** Use the family update admission policy in `hull-core/docs/propagation.md` before editing the pin. The December 19 availability check is a baseline for review. Record the check time, source publication times, any exclusions, package and advisory findings, and the decision in the owning repository's `docs/validation.md`. Compare GitHub publication and Docker Hub push times and verify the amd64 digest against the v0.12.0 index. Review the extra warning-level checks.
2. **Update scope.** Keep the helper's current architecture contract and warning level. Verify the selected image architecture before using its platform digest. Use narrow suppressions only where a documented false positive remains.
3. **Integration and rollout.** Use `tools/select-tests.py` for the actual files and record the selected checks with the map SHA-256. Shared copies move through the relevant reference or kit-reference release and adoption procedures.

## Risks / Trade-offs

- New diagnostics may span shared scripts → fix shared files in the reference or kit template that owns them and use the normal copy workflow.

## Migration Plan

1. Verify the source and artifact identity before selecting the candidate.
2. Stage the scoped changes and run the applicable session checks before treating the candidate as usable.
3. If validation finds a regression, retain the previous pin and record the failure. If a candidate image or kit was already installed for a smoke run, revert to the last verified installation through its existing rollback or registration procedure.

## Upstream Sources

- [ShellCheck 0.12.0 notes](https://github.com/koalaman/shellcheck/releases/tag/v0.12.0) and [Docker Hub tags](https://hub.docker.com/r/koalaman/shellcheck/tags?name=v0.12.0)
