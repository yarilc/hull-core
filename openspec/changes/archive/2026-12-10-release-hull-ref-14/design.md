# Design

## Context

`hull-core` `main` contains the CI fix in merge `6f2b9606ff84d296c1bf1e8c6e452303a796dc0a`. The local reference tag is still `hull-ref-13`, which all six wrapper manifests pin. The six dry runs from that tag to the merge SHA reported `.github/workflows/ci.yml` as the sole changed shared file, with zero additions and removals. The historical inventory check and reference publication evidence live in `hull-core`.

## Goals / Non-Goals

**Goals**

- Establish one annotated reference tag with a recorded verification result and a reproducible shared inventory.
- Adopt the same workflow bytes in all six wrappers, with independently verified manifest pins and one family parity table.

**Non-Goals**

- Product version bumps, `vX.Y.Z` tags, and changes to existing propagation or CI behavior.

## Decisions

### Tag the verified release commit on reference main

Use the archived merge as the shared-code baseline. Prepare the release record and reference parity cell on `main`, and tag that commit once a diff confirms its shared inventory matches the verified merge. Verify that `hull-ref-14` is an annotated tag and peels to that exact commit. The dry run against the merge SHA established the proposed payload. The annotated tag supplies the stable ref used by manifests and future adoptions.

Use `python3 -I tools/select-tests.py --tag hull-ref-13` to enumerate the pre-tag checks. Record the selector and map digest in the release section of `docs/validation.md`. Cite prior evidence when it covers the same command and inputs, and record working-session limitations with their causes. A regression attributable to the release blocks tagging.

### Use the normal adoption tool in each wrapper

Rerun the dry run for each of the six clean wrapper checkouts against the actual annotated tag. Apply from `hull-core` with `tools/propagate.py --apply` and perform each adoption on its wrapper's `adopt-hull-ref-14` branch. The tool updates the manifest, rewrites the current-state tag references, and renders target documentation where applicable. It also reports reference OpenSpec changes, which the wrapper adoption records can cite. Verify the applied workflow against the tagged blob and run the tool's target checklist. A direct workflow copy would leave the manifest digest and tagged provenance out of sync.

### Record adoption and synchronize parity after verification

Save each wrapper's checklist digest and result in its validation record. Review the generated manifest, workflow and documentation before committing and merging the adoption branch. Synchronize the reference row and all six wrapper rows after the local adoptions are verified. Preserve historical enforcement entries and mark new native and hosted checks pending until evidence is available.

## Risks / Trade-offs

- A later change on `main` could alter the release payload. Recheck ancestry and the shared-file diff before tagging and rerun the wrapper dry runs against the tag.
- If a tag or adoption branch already exists, verify its commit and state before proceeding. Preserve the existing pointer and investigate a mismatch. A failed apply in one wrapper can be diagnosed on its own without invalidating the tag or successful sibling adoptions.
- The historical tag was verified locally during `harden-github-publication`. The hosted lookup returned HTTP 502 in that session. Confirm the remote `hull-ref-12` peeled commit before the hosted rollout. Record any unavailable remote check with the other pending follow-up evidence.

## Migration Plan

1. Select the reference checks, record the release evidence and parity cell, and create the local annotated tag.
2. Dry-run, apply, validate, and merge each wrapper adoption locally. Compare the manifest tag and commit, workflow SHA-256, and normalized parity rows across the family.
3. Use the documented maintainer push procedure and native-host follow-up to confirm the published reference and all six wrapper checks.
