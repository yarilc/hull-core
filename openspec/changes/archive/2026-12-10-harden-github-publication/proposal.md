# Proposal

## Why

On commit `2353e88`, GitHub Actions checked out `hull-core` without tags, so the historical inventory test could not read `hull-ref-12`. The failure stopped CI before the packaging dry-run, and the same checkout policy also applies when a product release calls CI.

## What Changes

- Fetch the Git history and published tags in the shared CI checkout for pull requests, pushes to `main`, and tagged release verification.
- Keep the historical inventory regression test mandatory in `hull-core` and report a missing or unreadable reference tag with recovery guidance.
- Document the publication sequence. Verify the historical tag on `origin`, require the GitHub Actions `verify` check for merges into `main`, and create product release tags from commits on `main` whose CI passed, including the archive and checksum dry-run.
- Roll out the shared CI change to the six wrapper repositories through normal reference-tag adoption. Verify the hosted checks and the next planned product release after closure.

## Capabilities

### New Capabilities

### Modified Capabilities

- `github-releases` makes published Git tags available to the reusable CI gate, requires a diagnostic when the historical inventory input is unavailable, and defines the pre-tag publication checks.

## Impact

- Reference implementation in `.github/workflows/ci.yml` and `tests/test_propagate.py`.
- Maintainer procedure in `docs/propagation.md` and evidence in `docs/validation.md`.
- GitHub branch rules and wrapper CI rollouts follow the repository's existing publication and adoption procedures.
