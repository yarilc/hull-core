# Design

## Context

The same image family is used by a systemd sample, the RPM proxy runner and a Molecule target. The separately released Rocky kit has its own recipes and publication path. See `proposal.md` for the affected input.

## Goals / Non-Goals

**Goals**

- Select and verify an admitted release of the Rocky Linux 9 runtime-test fixture.
- Preserve the existing acceptance contracts that the updated input serves.

**Non-Goals**

- Unrelated pin changes or publication outside the existing release procedure.

## Decisions

1. **Admission and evidence.** Use the family update admission policy in `hull-core/docs/propagation.md` before editing the pin. The December 19 availability check is a baseline for review. Record the check time, source publication times, any exclusions, package and advisory findings, and the decision in the owning repository's `docs/validation.md`. Check the current tag index and platform digests, then review RLSA and package differences for the fixture. The December 13 index observed in Explore was `64a737ce96c4`.
2. **Update scope.** Resolve the new image per consumer using its existing target architecture. Verify the selected platform before running the fixture and retain the existing explicit sample override for hosts that need it.
3. **Integration and rollout.** Use `tools/select-tests.py` for the actual files and record the selected checks with the map SHA-256. Shared copies move through the relevant reference or kit-reference release and adoption procedures.

## Risks / Trade-offs

- An amd64 child cannot run natively on arm64 → identify the architecture in the validation record and use the matching child whenever the path already selects an architecture.

## Migration Plan

1. Verify the source and artifact identity before selecting the candidate.
2. Stage the scoped changes and run the applicable session checks before treating the candidate as usable.
3. If validation finds a regression, retain the previous pin and record the failure. If a candidate image or kit was already installed for a smoke run, revert to the last verified installation through its existing rollback or registration procedure.

## Upstream Sources

- [Rocky Linux images](https://hub.docker.com/r/rockylinux/rockylinux/tags?name=9-ubi-init) and [Rocky Linux errata](https://errata.rockylinux.org/)
