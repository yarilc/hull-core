# Design

## Context

Hull workflows and kit workflow templates are controlled copies. The kit reference uses its independent `kit-ref-N` tags. See `proposal.md` for the affected input.

## Goals / Non-Goals

**Goals**

- Select and verify an admitted release of `actions/checkout` in family workflows.
- Preserve the existing acceptance contracts that the updated input serves.

**Non-Goals**

- Unrelated pin changes or publication outside the existing release procedure.

## Decisions

1. **Admission and evidence.** Use the family update admission policy in `hull-core/docs/propagation.md` before editing the pin. The December 19 availability check is a baseline for review. Record the check time, source publication times, any exclusions, package and advisory findings, and the decision in the owning repository's `docs/validation.md`. Read the v5, v6 and v7 changes, confirm `runs.using: node24`, and review the safer fork checkout defaults and authenticated Git handling.
2. **Update scope.** Preserve full Git history, tags, event-selected commit and the existing credential setting. Keep the upstream protections for untrusted refs. Propagate from the two reference sources and compare the copies against their adopted tags.
3. **Integration and rollout.** Use `tools/select-tests.py` for the actual files and record the selected checks with the map SHA-256. Shared copies move through the relevant reference or kit-reference release and adoption procedures.

## Risks / Trade-offs

- The checkout runtime or safer defaults could change event behavior → verify push, pull-request and tag workflow contracts, including the historical inventory tag. Keep the existing default credential input and review v7's temporary runner storage and post-job cleanup.

## Migration Plan

1. Verify the source and artifact identity before selecting the candidate.
2. Stage the scoped changes and run the applicable session checks before treating the candidate as usable.
3. Restore the prior reviewed action pin only where its runtime is still supported. If the hosted runtime cannot execute it, correct the affected Node 24 pin and rerun the gates before publication.

## Upstream Sources

- [Action release](https://github.com/actions/checkout/releases/tag/v7.0.1) and [GitHub runner retirement notice](https://blog.github.com/changelog/2026-09-23-node-20-is-no-longer-available-in-github-actions/)
