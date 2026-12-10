# Tasks

## 1. Shared CI checkout and historical inventory

- [x] 1.1 Set `fetch-depth: 0` on the existing checkout in `.github/workflows/ci.yml`. Verify the setting applies through all three CI entry points by inspecting the shared `verify` job and the `release.yml` call. Reproduce the full fetch from a local origin in an empty scratch repository and verify that the event commit is checked out and `refs/tags/hull-ref-12^{tree}` resolves.
- [x] 1.2 In `tests/test_propagate.py`, resolve the historical inventory input as an exact tag ref and give an actionable test failure when its tree is unavailable. In scratch checkouts of the candidate tree, run `python3 -B -m unittest tests.test_propagate.RealSharedInventory.test_old_tag_inventory_is_readable` with and without the reference tag. Verify the inventory assertions pass with the tag and the missing-tag failure names the ref and describes how to check and fetch it.

## 2. Maintainer publication procedure

- [x] 2.1 Update `docs/propagation.md` with the historical tag check, the GitHub Actions `verify` requirement for `main`, and the procedure to confirm a successful `main` CI run on the exact product tag candidate, including the archive and checksum dry-run. Verify the documented Git commands against a scratch origin and check that the documented job name, dry-run step, and tag verification match the workflows.

## 3. Reference change validation

- [x] 3.1 Run `python3 -I tools/select-tests.py` for the change and execute the checks it prints in the working session. Record the selector output with `map sha256`, the results, and any environment limitations in `docs/validation.md`. Record the GitHub and wrapper follow-up checks as pending.

## Follow-up after closure

- Confirm the annotated historical tag on the `hull-core` GitHub remote and compare the peeled commit with the trusted local reference. If the tag is absent, publish that verified tag through the maintainer's normal procedure. Investigate a mismatch before proceeding.
- Verify that the repaired `verify` job passes on a GitHub pull request and on `main`, including the packaging dry-run. Confirm or configure the GitHub Actions `verify` check as required for `main` in each repository once its repaired workflow has run.
- Publish the next reference adoption tag through the normal procedure and use `tools/propagate.py` to adopt it in the six wrappers. Start with dry runs, run the normal adoption checklists, and verify the hosted CI after adoption.
- On the next planned product release, verify successful CI for the exact tag candidate on `main` and confirm that the tag-triggered release runs `verify` before publication. Verify the published archives, `SHA256SUMS`, provenance attestations, and release notes. Record the GitHub results in `docs/validation.md`.
