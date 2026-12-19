# Design

## Context

The proxy is built and identified by the protected setup. Changing its image changes the restricted qualification identity. See `proposal.md` for the affected input.

## Goals / Non-Goals

**Goals**

- Select and verify an admitted release of the CONNECT proxy Python base.
- Preserve the existing acceptance contracts that the updated input serves.

**Non-Goals**

- Unrelated pin changes or publication outside the existing release procedure.

## Decisions

1. **Admission and evidence.** Use the family update admission policy in `hull-core/docs/propagation.md` before editing the pin. The December 19 availability check is a baseline for review. Record the check time, source publication times, any exclusions, package and advisory findings, and the decision in the owning repository's `docs/validation.md`. Recheck both platform manifests and compare their installed Debian package versions. Evaluate an image carrying glibc `2.36-9+deb12u15` through the policy's emergency path if it has appeared. The `ef56ae98435c` build still carried `deb12u14` at the recorded check.
2. **Update scope.** Use the same Python 3.11 Bookworm line and an immutable multi-architecture index. Compare package versions against the pinned image and Debian advisories, including glibc, zlib, and util-linux.
3. **Integration and rollout.** Use `tools/select-tests.py` for the actual files and record the selected checks with the map SHA-256. Shared copies move through the relevant reference or kit-reference release and adoption procedures.

## Risks / Trade-offs

- The new image can change proxy startup or TLS behavior → exercise the production CONNECT path and readiness under the existing policy.

## Migration Plan

1. Verify the source and artifact identity before selecting the candidate.
2. Stage the scoped changes and run the applicable session checks before treating the candidate as usable.
3. If validation finds a regression, retain the previous pin and record the failure. If a candidate image or kit was already installed for a smoke run, revert to the last verified installation through its existing rollback or registration procedure.

## Upstream Sources

- [Docker Hub tag](https://hub.docker.com/_/python/tags?name=3.11-slim-bookworm) and [Debian DLA-4975-1](https://security-tracker.debian.org/tracker/DLA-4975-1)
