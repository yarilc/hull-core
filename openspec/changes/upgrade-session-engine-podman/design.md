# Design

## Context

The engine already uses native kernel overlay, its protected read-only library, and session-owned writable storage. Its Containerfile declares the engine capabilities setup reads. See `proposal.md` for the affected input.

## Goals / Non-Goals

**Goals**

- Select and verify an admitted release of the Podman session engine.
- Preserve the existing acceptance contracts that the updated input serves.

**Non-Goals**

- Unrelated pin changes or publication outside the existing release procedure.

## Decisions

1. **Admission and evidence.** Use the family update admission policy in `hull-core/docs/propagation.md` before editing the pin. The December 19 availability check is a baseline for review. Record the check time, source publication times, any exclusions, package and advisory findings, and the decision in the owning repository's `docs/validation.md`. Verify the immutable index, its architecture children and Quay publication time. Check Podman release notes and advisories affecting rootless nested engines.
2. **Update scope.** Select the immutable build rather than tracking rebuilds of the mutable `v6.2.1` tag. Preserve capability labels, storage configuration, Unix endpoint, ownership and budgets.
3. **Integration and rollout.** Use `tools/select-tests.py` for the actual files and record the selected checks with the map SHA-256. Shared copies move through the relevant reference or kit-reference release and adoption procedures.

## Risks / Trade-offs

- An engine patch can affect migration or nested systemd startup → test fresh and reused session stores with existing qualification and fixture paths.

## Migration Plan

1. Verify the source and artifact identity before selecting the candidate.
2. Stage the scoped changes and run the applicable session checks before treating the candidate as usable.
3. If validation finds a regression, retain the previous pin and record the failure. If a candidate image or kit was already installed for a smoke run, revert to the last verified installation through its existing rollback or registration procedure.

## Upstream Sources

- [Podman 6.2.1 notes](https://github.com/podman-container-tools/podman/releases/tag/v6.2.1) and [Quay image tags](https://quay.io/repository/podman/stable?tab=tags)
