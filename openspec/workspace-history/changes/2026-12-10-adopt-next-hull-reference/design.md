# Design

## Context

The initial candidate is `hull-core/main` at `b64eba9325c878920e871a63f256f40b013513d4`. Amber, Cobalt, Jade, Opal, Quartz and Slate all pin `hull-ref-14` at `c0888449eae94fa1eeb156a25b47fef3805bf1b2`. Read-only `tools/propagate.py` runs from that tag to the candidate succeeded in all six clean checkouts. Each plan updated `.github/scripts/package_release.py`, `setup/netlog.py`, `tests/test_netlog.py` and `tests/test_release_packaging.py`, with no shared additions, removals or omissions. The runs listed the two archived fixes. Neither corresponding capability has a wrapper-local main spec.

## Goals / Non-Goals

**Goals**

- Use one immutable reference commit and make each wrapper's manifest and validation evidence traceable to it.
- Keep wrapper-owned link fixes on adoption branches and prove both archives from the final adopted trees.

**Non-Goals**

- Leave product version and publication decisions to release preparation. The adoption uses the current product versions for packaging checks.

## Decisions

### Validate the final reference before creating the tag

Reconfirm the candidate includes both merged fixes and record the clean baseline for each wrapper. Resolve the new `hull-ref-N` from local and published refs. `hull-ref-15` is the next local number. The planning session could not query `origin` because `ssh` is unavailable. Recheck the published refs and the historical `hull-ref-12` inventory tag through the normal release procedure, and record any access limitation.

Use the full commands from `tools/select-tests.py --tag hull-ref-14` for the final candidate and record the selector digest, commands, results and unavailable checks in the reference release entry. Keep the two fixes' existing test evidence linked from that entry. Commit the new reference parity cell and validation record, review the dry runs from all six wrappers to that exact commit, then create the annotated tag and repeat the dry runs against it. This records the actual archive and runtime behavior behind the tag and checks that every target can receive it.

### Keep the shared files and wrapper source changes traceable

Use `tools/propagate.py --apply` and its checklist in each target. Keep the shared traffic-log and packaging specs in `hull-core` and cite the relevant requirements in the wrapper adoption records. Review any local requirements affected by the rollout. Apply the link corrections from the [archive preview](../../../../hull-core/docs/validation.md#wrapper-adoption-preview) to the owning files. Point Cobalt to its authentication guide and Slate to its desktop setup heading. Fix Opal's validation, setup, network and mirror links, using the existing local wrapper spec and revision-pinned Core specs where appropriate. Keep the OpenSpec guides aligned with the standalone kit migration.

### Verify the final adoption commits

Run the working-session checklist for each wrapper and record the exact shared tag, map digest, available results and pending native host commands. Keep earlier runtime results attached to their original tags when synchronizing the seven parity tables. Run the packager's CI-equivalent dry-run against the resulting committed revisions using commit-derived `SOURCE_DATE_EPOCH`. Verify `SHA256SUMS`, guide contents and archive links in both formats. Record the final checked revision and result in the workspace adoption evidence so the checked commit stays identifiable. Repeat the check if final reconciliation changes a candidate. The GitHub `verify` job for a published product candidate remains part of product release preparation.

## Risks / Trade-offs

- A newer tag, an unclean target or a forked shared file can invalidate a dry run. Recheck refs and manifests before tagging and stop on mismatches reported by the propagation tool.
- The working session may lack prepared runtime images or native socket support. Record unavailable checks with their reasons and the host follow-up. Resolve failures caused by the adoption before closing it.
- Regenerated guides can affect link targets, and stale parity evidence can break an archive. Apply documentation corrections after propagation, then check archives after the final parity synchronization.

## Migration Plan

Prepare the reference and the six adoption branches from clean baselines. Review and verify each branch before merging it. Synchronize parity once the wrapper results are known. If a shared defect is found after creating the tag, fix it in the reference and use a new annotated tag. A published bad adoption can be reverted through the normal wrapper history while preserving the original tag and validation evidence.
