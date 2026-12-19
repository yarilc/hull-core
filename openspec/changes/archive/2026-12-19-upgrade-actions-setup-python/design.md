# Design

## Context

Hull workflows and kit workflow templates are controlled copies. The kit reference uses its independent `kit-ref-N` tags. See `proposal.md` for the affected input.

## Goals / Non-Goals

**Goals**

- Select and verify an admitted release of `actions/setup-python` in family workflows.
- Preserve the existing acceptance contracts that the updated input serves.

**Non-Goals**

- Unrelated pin changes or publication outside the existing release procedure.

## Decisions

1. **Admission and evidence.** Use the family update admission policy in `hull-core/docs/propagation.md` before editing the pin. The December 19 availability check is a baseline for review. Record the check time, source publication times, any exclusions, package and advisory findings, and the decision in the owning repository's `docs/validation.md`. Read the v6 and v7 notes and verify the immutable action sets `runs.using` to `node24`. Check its runner, tool cache and download requirements.
2. **Update scope.** Preserve `python-version: '3.12'`, existing cache settings and job permissions on every workflow. Propagate from the two reference sources and compare the copies against their adopted tags.
3. **Integration and rollout.** Use `tools/select-tests.py` for the actual files and record the selected checks with the map SHA-256. Shared copies move through the relevant reference or kit-reference release and adoption procedures.

## Risks / Trade-offs

- A new setup action can change the selected interpreter or tool-cache behavior → verify CI and release jobs both run the intended Python 3.12 executable.

## Migration Plan

1. Verify the source and artifact identity before selecting the candidate.
2. Stage the scoped changes and run the applicable session checks before treating the candidate as usable.
3. Restore the prior reviewed action pin only where its runtime is still supported. If the hosted runtime cannot execute it, correct the affected Node 24 pin and rerun the gates before publication.

## Upstream Sources

- [Action release](https://github.com/actions/setup-python/releases/tag/v7.1.0) and [GitHub runner retirement notice](https://blog.github.com/changelog/2026-09-23-node-20-is-no-longer-available-in-github-actions/)
