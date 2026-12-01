# Design

## Context

The Apple Silicon guest booted with SELinux `Enforcing`. After the guard built successfully and setup reached local qualification, the guest journal recorded `python3` in `container_t` denied `{ read }` on `qualification_peer.py` with type `default_t` and `permissive=0`. The gate had already reached the peer stage, which follows security fingerprinting. The peer never printed readiness. The positive-control client and guarded probes have additional bind mounts that the failed run did not reach.

## Goals / Non-Goals

**Goals**

- Keep qualification evidence representative of the production offline guard and launcher, including the IPv4/IPv6 paths, Unix socket controls and both state layouts.
- Keep diagnostics useful when a controlled container fails during startup.

**Non-Goals**

- The compatibility target in this change is offline qualification. Mirror and provider use the shared gate components and need regression coverage. Their full enforcing-mode acceptance is a separate scope.

## Decisions

1. **Stage fixed files in native scratch storage.** Copy the peer script into the gate's existing private temporary directory and give its container a private read-only mount (`ro,Z`). Use the same approach for `qualification_probe.py`, `qualification_runtime.py`, and the guarded leg's guard binary and resolver configuration where they currently come from the release. Stage only validated release files, keep executable modes where required, and bind the staged guard to the digest checked by preflight. Existing trust checks and server-side security fingerprinting stay authoritative. Giving the peer its own copy keeps Podman's relabel operation away from installed source files.
2. **Match the label lifetime to the fixture.** Track qualification-owned files separately from ordinary workspace and state mounts. Use private labels for disposable data consumed by one container. The control client and the guarded launch share the synthetic project and Unix socket fixtures, so give that exact gate-owned subtree a label usable by both. Keep each gate's scratch tree unique and private to its caller, and retain the existing file modes and mount access. Scope the shared label to the synthetic subtree, including the socket lifecycle, so the positive controls still prove endpoints are reachable and guard denials still measure the intended paths. Use the existing trusted qualification input and owned resource lifecycle. Relabel targets must come from scratch the gate or launch created, with verified ownership, containment and symlink handling. A caller-supplied path alone cannot authorize relabeling.
3. **Keep the production execution boundary.** Continue to execute the verified static guard through the production launcher. Keep the existing identity probe and session-engine containment case in the offline test matrix. Preserve the engine's existing security options and qualify every control that already applies. The SELinux rework covers the gate's generated inputs. Ordinary operator-provided workspace and state mounts continue to be governed by the host policy and existing launch contract.
4. **Report peer failures at the source.** Keep the readiness deadline and check for early peer exit. Capture only bounded, sanitized output from the fixed peer and use the existing cleanup and fail-closed report flow. Validate successful readiness, failure and timeout, including cleanup and report publication behavior.

## Risks / Trade-offs

- A private `:Z` label belongs to one container. Applying it successively to a directory used by two consumers would make the first consumer's access depend on launch order. Exercise sequential and concurrent gates against separate scratch trees.
- The guard can deny access for its own reasons. Keep each unconfined positive control and require actual byte exchange before relying on the corresponding guarded denial.
- The Windows/WSL working session can test the launcher contract, fixture scopes and failure paths. A complete run under the guest's enforcing policy is follow-up evidence on Apple Silicon.

## Migration Plan

Rerun offline setup from a checkout carrying the fix, or rerun `--container-qualify` on an updated managed installation. Changes to the qualification code invalidate reports through the existing code fingerprint. A failed gate leaves the prior active release in place.
