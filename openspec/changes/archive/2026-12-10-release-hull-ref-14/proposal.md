# Proposal

## Why

The archived `harden-github-publication` change is on `hull-core` `main` at merge `6f2b960`. All six wrappers still adopt `hull-ref-13`, so their shared CI checkout has yet to receive the full-history and tag fetch.

## What Changes

- Prepare the reference release record and create an annotated `hull-ref-14` tag on `hull-core` `main` with the archived CI change.
- Adopt `hull-ref-14` from `hull-ref-13` in `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz`, and `hull-slate` with `tools/propagate.py`.
- Validate the manifest and workflow in each wrapper, record the adoption evidence, and synchronize the family parity tables.

## Capabilities

### New Capabilities

### Modified Capabilities

This rollout applies the existing `reference-propagation` and `github-releases` requirements. The CI behavior is already specified by the archived change.

## Impact

- A local reference tag and release evidence in `hull-core`.
- One shared workflow change, `.github/workflows/ci.yml`, plus the generated adoption manifests and applicable documentation in the six wrapper repositories.
- GitHub publication and hosted checks follow the maintainer's release procedure after the local rollout.
