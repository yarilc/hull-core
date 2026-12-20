# Design

## Context

Each runtime image owns its root Containerfile. The shared runtime capability requires all seven to resolve the same multi-architecture base and keeps toolchain verification bound to the runtime image identity. See `proposal.md` for the affected input.

## Goals / Non-Goals

**Goals**

- Select and verify an admitted release of the shared Hull runtime Node.js line.
- Preserve the existing acceptance contracts that the updated input serves.

**Non-Goals**

- Unrelated pin changes or publication outside the existing release procedure.

## Decisions

1. **Admission and evidence.** Use the family update admission policy in `hull-core/docs/propagation.md` before editing the pin. The December 19 availability check is a baseline for review. Record the check time, source publication times, any exclusions, package and advisory findings, and the decision in the owning repository's `docs/validation.md`. Compare the Node 22 to 24 migration and security notes, check the exact Bookworm index and installed package versions, and verify Node engine constraints for the six CLI pins. Check separately for Debian glibc fixes.
2. **Update scope.** Keep Debian Bookworm while moving one Node LTS major to limit package changes. Verify the same index on both platforms and the existing verified HTTPS/host CA bootstrap. Treat any incompatible CLI as a dependency on its own upgrade change.
3. **Integration and rollout.** Use `tools/select-tests.py` for the actual files and record the selected checks with the map SHA-256. Shared copies move through the relevant reference or kit-reference release and adoption procedures.

## Risks / Trade-offs

- A Node major can change native npm dependency compatibility or image identity → build every wrapper, check actual CLI startup, and refresh setup and qualification through explicit maintenance.

## Migration Plan

1. Verify the source and artifact identity before selecting the candidate.
2. Stage the scoped changes and run the applicable session checks before treating the candidate as usable.
3. If validation finds a regression, retain the previous pin and record the failure. If a candidate image or kit was already installed for a smoke run, revert to the last verified installation through its existing rollback or registration procedure.

## Upstream Sources

- [Node.js release schedule](https://github.com/nodejs/Release) and [Docker Hub Node images](https://hub.docker.com/_/node/tags?name=24-bookworm-slim)
